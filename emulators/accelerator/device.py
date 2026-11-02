"""device.py — the emulated accelerator endpoint: reads MCTP packets from a lane, answers the BMC,
and sends error reports. Plain English: the fake GPU's brain. Every raw frame in or out is reported to
a `tap` callback so the wire probe can record the exact bytes. Emulated, not real hardware."""
from __future__ import annotations
import asyncio, hashlib, struct, time
from typing import Callable
from . import mctp, pldm
from .spdm_bridge import SpdmBridge

Tap = Callable[[dict], None]


class Lane:
    """One transport. kind:
       serial - MCTP packets in DSP0253 frames over a UART socket (we fragment/reassemble);
       i2c    - whole MCTP messages in records over a socket to the QEMU mctp-i2c-bridge (QEMU does the I2C framing);
       usb    - MCTP packets wrapped in DSP0283 transfers [id 0x1ab4, rsvd, len] over a socket to the QEMU usb-mctp device."""
    def __init__(self, name: str, reader: asyncio.StreamReader, writer: asyncio.StreamWriter, tap: Tap, kind: str = "serial"):
        self.pldm_requests: list[tuple[int, int]] = []     # PLDM (type, command) the BMC asked on THIS lane: tells when it finished discovering the device here
        self.name, self.reader, self.writer, self.tap, self.kind = name, reader, writer, tap, kind
        self.dec = mctp.FrameDecoder(); self.cut = False
        self.rate_bps = 0                                  # 0 = as fast as the socket goes; else the emulated link rate in bytes per second (P07a timing)
        self.tx_frames = 0; self.rx_frames = 0
        self._buf = bytearray()

    def _write(self, raw_for_tap: bytes, wire: bytes):
        self.tx_frames += 1
        self.tap({"dir": "tx", "lane": self.name, "kind": self.kind, "t": time.time(), "bytes": raw_for_tap.hex(), "cut": self.cut})
        if not self.cut:                              # cable cut: bytes go nowhere
            self.writer.write(wire)

    def send_packet(self, p: mctp.Packet):
        pkt = p.encode()
        if self.kind == "serial":
            raw = mctp.encode_frame(pkt); self._write(raw, raw)
        elif self.kind == "usb":
            xfer = bytes([0x1A, 0xB4, 0x00, len(pkt) + 4]) + pkt
            self._write(pkt, struct.pack(">H", len(xfer)) + xfer)
        else:
            raise RuntimeError("i2c lanes send whole messages: use send_message")

    def send_message(self, dest: int, src: int, to: bool, tag: int, message: bytes):
        """i2c lane: one record per MCTP message; the QEMU model fragments it and adds I2C framing/PEC."""
        flags = (0x08 if to else 0) | (tag & 7)
        rec = bytes([0xA5]) + struct.pack(">H", 3 + len(message)) + bytes([dest, src, flags]) + message
        self._write(mctp.Packet(dest, src, True, True, 0, to, tag, message).encode(), rec)

    async def read_packets(self):
        while True:
            data = await self.reader.read(1024)
            if not data:
                return
            if self.rate_bps:                         # P07a: a slow link. The bytes the BMC sends take len/rate seconds to arrive (emulated link rate, not a real wire)
                await asyncio.sleep(len(data) / self.rate_bps)
            if self.cut:
                continue                              # cable cut: bytes are lost
            if self.kind == "serial":
                # one tap per decoded MCTP packet (re-framed), so the wire trace and the pcap show what the BMC sent, not raw chunks
                for b in self.dec.feed(data):
                    self.rx_frames += 1
                    self.tap({"dir": "rx", "lane": self.name, "kind": self.kind, "t": time.time(), "bytes": mctp.encode_frame(b).hex(), "cut": False})
                    yield mctp.Packet.decode(b)
                continue
            self._buf += data
            while True:
                if self.kind == "i2c":
                    if len(self._buf) < 3: break
                    if self._buf[0] != 0xA5: del self._buf[0]; continue
                    rl = (self._buf[1] << 8) | self._buf[2]
                    if len(self._buf) < 3 + rl: break
                    peer, own, flags = self._buf[3], self._buf[4], self._buf[5]
                    msg = bytes(self._buf[6:3 + rl]); del self._buf[:3 + rl]
                    pkt = mctp.Packet(own, peer, True, True, 0, bool(flags & 0x08), flags & 7, msg)
                    self.tap({"dir": "rx", "lane": self.name, "kind": self.kind, "t": time.time(), "bytes": pkt.encode().hex(), "cut": False})
                    self.rx_frames += 1
                    yield pkt
                else:                                   # usb: [len16][transfer]; a transfer may carry several packets
                    if len(self._buf) < 2: break
                    ln = (self._buf[0] << 8) | self._buf[1]
                    if len(self._buf) < 2 + ln: break
                    xfer = bytes(self._buf[2:2 + ln]); del self._buf[:2 + ln]
                    while len(xfer) >= 4 and xfer[0] == 0x1A and xfer[1] == 0xB4:
                        plen = xfer[3] - 4
                        if plen < 4 or plen > len(xfer) - 4: break
                        raw = xfer[4:4 + plen]; xfer = xfer[4 + plen:]
                        self.tap({"dir": "rx", "lane": self.name, "kind": self.kind, "t": time.time(), "bytes": raw.hex(), "cut": False})
                        self.rx_frames += 1
                        yield mctp.Packet.decode(raw)


class Accelerator:
    def __init__(self, eid: int, bmc_eid: int, tap: Tap, tid: int = 0x20, spdm: SpdmBridge | None = None):
        self.eid, self.bmc_eid, self.tap = eid, bmc_eid, tap
        self.spdm = spdm                      # when set, the device also answers SPDM (MCTP message type 5) through this bridge
        self.terminus = pldm.Terminus(tid)
        self.controls: dict[str, mctp.ControlResponder] = {}   # per lane: mctpd numbers each link separately
        self.lanes: dict[str, Lane] = {}
        self.reasm: dict[str, mctp.Reassembler] = {}
        self.instance = 0
        self.pending: dict[int, asyncio.Future] = {}
        self.tasks: list[asyncio.Task] = []
        self.fw = None                         # P07: PLDM firmware device (fd.FirmwareDevice) when firmware is enabled
        self.banks = None
        self.fw_lane: Lane | None = None       # the lane the update agent is using
        self.dark_until = 0.0                  # while rebooting the device answers nothing
        self.fw_events: list[dict] = []        # device-side facts for the blocks: boots, activations, healing
        self.on_restart = None                 # async callable(info): lets the bench restart the SPDM side with the new firmware
        self.unconfigured: set[str] = set()   # P09: lanes where the device was reset and has no endpoint id yet: it answers only MCTP control messages until it is given one
        self.fw_listener = None                # optional callable(dict): told about each device-side firmware event as it happens

    def set_rate(self, bps: int):
        """Emulate a slow management link: every lane delivers the BMC's bytes at about this rate (bytes per second; 0 = unlimited). Existing and future lanes."""
        self.rate_bps = int(bps)
        for l in self.lanes.values(): l.rate_bps = self.rate_bps

    def add_lane(self, lane: Lane):
        lane.rate_bps = getattr(self, 'rate_bps', 0)
        self.lanes[lane.name] = lane; self.reasm[lane.name] = mctp.Reassembler(); self.controls[lane.name] = mctp.ControlResponder(uuid_bytes=bytes.fromhex(hashlib.sha256(("sentinel-accelerator/" + lane.name).encode()).hexdigest()[:32]), msg_types=(mctp.MSG_CONTROL, mctp.MSG_PLDM) + ((mctp.MSG_SPDM,) if self.spdm else ()))
        self.tasks.append(asyncio.create_task(self._serve(lane)))

    async def _serve(self, lane: Lane):
        async for p in lane.read_packets():
            if time.monotonic() < self.dark_until:
                continue                                  # rebooting after a firmware activation: no answer on any lane
            done = self.reasm[lane.name].add(p)
            if not done:
                continue
            src, tag, to, msg = done
            if msg and msg[0] & 0x7F == mctp.MSG_CONTROL:
                ctl = self.controls[lane.name]
                resp = ctl.handle(msg)
                if lane.name in self.unconfigured and ctl.eid:
                    self.unconfigured.discard(lane.name)       # given an endpoint id again: back in service
                if resp is not None:
                    self._send(lane, src, False, tag, resp)
                continue
            if lane.name in self.unconfigured:
                continue                                      # P09: a device that lost its endpoint id ignores everything but control messages
            if msg and msg[0] & 0x7F == mctp.MSG_SPDM and self.spdm is not None:
                if to:                                    # a request from the BMC: ask the pretend device, send its answer back
                    asyncio.create_task(self._answer_spdm(lane, src, tag, msg))
                continue
            if not msg or msg[0] & 0x7F != mctp.MSG_PLDM:
                continue
            body = msg[1:]
            h = pldm.Header.decode(body)
            if h.pldm_type == pldm.TYPE_OEM and h.request:
                # the BMC hands over an activation permit (OEM command 0x01): 0 = accepted, 0x81.. = refused (see PERMIT_CC); the answer tells the sender why
                lane.pldm_requests.append((h.pldm_type, h.command))
                ok, why = self.banks.receive_permit(body[3:]) if (self.banks is not None and h.command == pldm.CMD_OEM_PERMIT) else (False, "no-policy" if self.banks is None else "command")
                resp = pldm.Header(False, h.instance, h.pldm_type, h.command).encode() + bytes([0 if ok else pldm.PERMIT_CC.get(why, 0x80)])
                self._send(lane, src, False, tag, pldm.mctp_msg(resp))
                continue
            if h.pldm_type == pldm.TYPE_FWUP and self.fw is not None:
                self.fw_lane = lane
                lane.pldm_requests.append((h.pldm_type, h.command)) if h.request else None
                out = self.fw.handle(body, src)
                if out:
                    self._send(lane, src, False, tag, pldm.mctp_msg(out)) if h.request else self._send(lane, self.bmc_eid, True, self.instance & 7, pldm.mctp_msg(out))
                self._fw_flush(lane)
                continue
            if h.request:
                lane.pldm_requests.append((h.pldm_type, h.command))
                resp = self.terminus.handle(body)
                if resp is not None:
                    self._send(lane, src, False, tag, pldm.mctp_msg(resp))
            else:
                fut = self.pending.pop(h.instance, None)
                if fut and not fut.done():
                    fut.set_result((lane.name, body))

    # ---- P07: firmware device ----
    def enable_firmware(self, state_dir=None, version: str = "1.0.0", meas_xor: int = 0, activation_s: int = 3, dark_s: float = 3.0, max_xfer: int = 0, lane_cut_on_activate_s: float = 0.0):
        """Make this device a PLDM firmware device with two banks (banks.py, fd.py). dark_s = how long it is silent while it restarts."""
        from .banks import Banks
        from .fd import FirmwareDevice
        self.banks = Banks(state_dir, version=version, meas_xor=meas_xor)
        self.banks.listener = lambda ev: self._fw_note({"t": time.time(), **ev})
        self.dark_s = dark_s
        self.lane_cut_on_activate_s = lane_cut_on_activate_s     # P07h R3 fault injection: the cable carrying the update session is cut for this long when activation starts
        self.fw = FirmwareDevice(self.banks, hashlib.sha256(b"sentinel-accelerator-uuid").digest()[:16], on_activate=self._fw_activate,
                                 log=lambda kind, text, **kw: self._fw_note({"t": time.time(), "kind": kind, "text": text, **kw}),
                                 max_xfer=max_xfer, activation_s=activation_s)
        self.terminus.fwup = True
        self.tasks.append(asyncio.create_task(self._fw_ticker()))
        return self.fw

    def _fw_note(self, ev: dict):
        self.fw_events.append(ev)
        if self.fw_listener is not None:
            try: self.fw_listener(ev)
            except Exception: pass

    def _fw_flush(self, lane: Lane):
        """Send whatever the firmware device wants to ask the update agent next (data requests, completion notices)."""
        for _ in range(4):
            nxt = self.fw.progress() if self.fw else None
            if not nxt:
                return
            self.instance = (self.instance + 1) & 0x1F
            self._send(lane, self.bmc_eid, True, self.instance & 7, pldm.mctp_msg(nxt[1]))

    async def _fw_ticker(self):
        while True:
            await asyncio.sleep(0.25)
            if self.fw is not None and self.fw_lane is not None and time.monotonic() >= self.dark_until:
                self._fw_flush(self.fw_lane)

    # ---- P07 fault injection (fault/corrupt-image) ----
    def corrupt_in_flight(self, offset: int = 4000):
        """One bit of the image the update agent sends is flipped when it reaches the device (once)."""
        self.fw.flip_at = offset

    def corrupt_bank(self, which: str = "inactive"):
        """Damage the stored image in the running ('active') or the spare ('inactive') bank, as a flash error at rest."""
        bank = self.banks.active if which == "active" else self.banks.other()
        self.banks.corrupt(bank)
        self._fw_note({"t": time.time(), "kind": "fault", "text": f"bank {bank} ({which}) was damaged at rest", "bank": bank})

    def cut_power_after(self, chunks: int = 8, dark_s: float | None = None):
        """Power fails after this many data chunks of the next transfer: the device loses its update state and restarts."""
        self.fw.cut_after_chunks = chunks
        def cut():
            asyncio.get_running_loop().call_soon(lambda: asyncio.create_task(self._power_cycle(dark_s)))
        self.fw.on_cut = cut

    async def _power_cycle(self, dark_s: float | None):
        from .fd import FirmwareDevice
        self.banks.power_loss()
        old = self.fw
        self.fw = FirmwareDevice(self.banks, hashlib.sha256(b"sentinel-accelerator-uuid").digest()[:16], on_activate=self._fw_activate,
                                 log=lambda kind, text, **kw: self._fw_note({"t": time.time(), "kind": kind, "text": text, **kw}), max_xfer=0, activation_s=old.activation_s)
        old.close()
        await self.reboot(dark_s=dark_s, activate_pending=False, reason="power failed during an update")

    def _fw_activate(self, info: dict):
        loop = asyncio.get_running_loop()
        loop.call_later(0.3, lambda: asyncio.create_task(self.reboot(activate_pending=True, reason="activation requested by the update agent")))
        n = getattr(self, "lane_cut_on_activate_s", 0.0)
        lane = self.fw_lane
        if n and lane is not None:
            def cut():
                lane.cut = True
                self._fw_note({"t": time.time(), "kind": "lane-cut", "text": f"cable {lane.name} cut for {n} s (fault injection, P07h)", "cut_s": n})
            def restore():
                lane.cut = False
                self._fw_note({"t": time.time(), "kind": "lane-restored", "text": f"cable {lane.name} restored"})
            loop.call_later(0.3, cut); loop.call_later(0.3 + n, restore)

    async def power_cycle(self, dark_s: float | None = None):
        """A power cycle at the bench (front panel, host power event, the tray's AC power): the device restarts and would start a stored image if it may.
        The emulator has no real board, so this is only the bench's way to model that a restart can come from outside the BMC (reset-paths.md P10)."""
        await self.reboot(dark_s=dark_s, activate_pending=True, reason="power cycle at the bench (not from the BMC)")

    async def reboot(self, dark_s: float | None = None, activate_pending: bool = True, reason: str = "reset"):
        """The device restarts: silent for dark_s, then it boots the pending bank (if any) or heals from the other bank."""
        d = self.dark_s if dark_s is None else dark_s
        t0 = time.monotonic(); self.dark_until = t0 + d
        before = self.banks.version
        info = self.banks.boot(activate_pending=activate_pending)
        self.fw.sync()
        self._fw_note({"t": time.time(), "kind": "reboot", "text": f"device restarted ({reason}); running {info['version']} from bank {info['active']}", "dark_s": d,
                               "from": before, "to": info["version"], **{k: info[k] for k in ("active", "healed", "switched")}})
        if self.on_restart is not None:
            await self.on_restart(info)
        left = self.dark_until - time.monotonic()
        if left > 0:
            await asyncio.sleep(left)
        self.recovery = bool(info.get("recovery"))
        if not self.recovery:
            gen = self.boot_gen = getattr(self, "boot_gen", 0) + 1
            if self.banks.active_info().get("hangs"):
                hang_after = getattr(self, "hang_after_s", 20.0)
                def hang():
                    if gen != self.boot_gen: return
                    self.dark_until = float("inf")                       # stays silent until the next reset
                    self._fw_note({"t": time.time(), "kind": "firmware-hang", "text": f"firmware {self.banks.version} stopped responding {hang_after:g} s after it started"})
                asyncio.get_running_loop().call_later(hang_after, hang)
            def confirm():
                if gen == self.boot_gen and time.monotonic() >= self.dark_until: self.banks.confirm_boot()       # answering (not hung, not restarting) for the whole time
            asyncio.get_running_loop().call_later(getattr(self, "confirm_after_s", 24.0), confirm)
        self._fw_note({"t": time.time(), "kind": "ready", "text": f"device answering again on {info['version']}", "version": info["version"], "dark_measured_s": round(time.monotonic() - t0, 3)})

    async def _answer_spdm(self, lane: Lane, src: int, tag: int, msg: bytes):
        resp = await self.spdm.request(msg)
        if resp is not None:
            self._send(lane, src, False, tag, resp)

    def reset_endpoint(self, lane_name: str | None = None):
        """P09: the device lost its MCTP endpoint id (a reset, or a cable put back with the device powered off meanwhile). It answers only control messages
        (Get Endpoint ID reports 0) until the bus owner gives it an id again; everything else is ignored."""
        names = [lane_name] if lane_name else list(self.controls)
        for n in names:
            if n in self.controls:
                self.controls[n].eid = 0
                self.unconfigured.add(n)

    def eid_on(self, lane: Lane) -> int:
        """Our endpoint ID on this lane: the one mctpd assigned there, else the default."""
        return self.controls[lane.name].eid or self.eid

    def _send(self, lane: Lane, dest: int, to: bool, tag: int, message: bytes):
        if lane.kind == "i2c":
            lane.send_message(dest, self.eid_on(lane), to, tag, message); return
        for p in mctp.fragment(dest, self.eid_on(lane), tag, to, message):
            lane.send_packet(p)

    async def send_cper(self, lane_name: str, cper: bytes, timeout: float = 2.0) -> dict:
        """Send one CPER event on a lane and wait for the PLDM response. Returns outcome details."""
        lane = self.lanes[lane_name]
        self.instance = (self.instance + 1) & 0x1F
        inst = self.instance
        fut = asyncio.get_running_loop().create_future(); self.pending[inst] = fut
        msg = pldm.mctp_msg(pldm.platform_event_request(inst, self.terminus.tid, cper))
        t0 = time.monotonic()
        self._send(lane, self.bmc_eid, True, inst & 7, msg)
        try:
            _, body = await asyncio.wait_for(fut, timeout)
        except asyncio.TimeoutError:
            self.pending.pop(inst, None)
            return {"ok": False, "lane": lane_name, "instance": inst, "reason": "timeout", "ms": int((time.monotonic() - t0) * 1000)}
        r = pldm.decode_platform_event_response(body)
        return {"ok": r["completion_code"] == pldm.CC_OK, "lane": lane_name, "instance": inst, "completion_code": r["completion_code"],
                "ms": int((time.monotonic() - t0) * 1000)}

    def close(self):
        for t in self.tasks: t.cancel()
