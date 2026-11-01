"""bench.py — the local emulated bench (QEMU on this Mac) as seen by blocks.
Plain English: starts/stops the emulated BMC, opens the watchers (probes) and gives blocks
a way to ask the BMC questions. Every probe record is saved raw in the run bundle and,
when a mapping rule matches, also becomes a trace event.
See docs/phases/P01-demo-spine/PLAN.md section 4."""
from __future__ import annotations
import asyncio, hashlib, json, os, subprocess, sys
from pathlib import Path
import asyncssh, yaml
from .blocks import ROOT
from .normalizer import Normalizer
from .probes import QmpProbe, RedfishProbe, RedfishSseProbe, SerialProbe, dbus_probe, journal_probe

RUN = Path("/tmp/sentinel")
RAW_FILES = {"emulator": "serial.jsonl", "journal": "journal.jsonl", "dbus": "dbus.jsonl",
             "redfish": "redfish.jsonl", "qmp": "qmp.jsonl", "wire": "wire.jsonl", "ssh": "ssh.jsonl"}
LANE_NODE = {"serial-a": "lane-a", "serial-b": "lane-b", "i2c": "lane-i2c", "i2c-b": "lane-i2c", "usb": "lane-usb"}


def bmc_time_us(rec: dict):
    """The BMC's own timestamp carried by journal (__REALTIME_TIMESTAMP) and D-Bus (timestamp-realtime) records, else None."""
    raw = rec.get("raw") or {}
    for k in ("__REALTIME_TIMESTAMP", "timestamp-realtime"):
        v = raw.get(k)
        try:
            if v is not None: return int(v)
        except (TypeError, ValueError):
            pass
    return None


IMAGES = {"default": "evb-ast2600-p07.static.mtd", "hardened": "evb-ast2600-p07-hardened.static.mtd",       # P07 images (default has the lifecycle units)
          "p06-default": "evb-ast2600-p05.static.mtd", "p06-hardened": "evb-ast2600-p06-hardened.static.mtd"}   # the P06 images, kept for comparison   # named images; any other name N means bench/.cache/N.static.mtd


def image_file(name: str):
    """File name (inside bench/.cache) of the flash image for an image name, or None for 'current' (the symlink).
    The environment variable SENTINEL_IMAGE_DEFAULT / SENTINEL_IMAGE_HARDENED (an image name) replaces what the names "default" and "hardened" mean, so older stories that pin
    those names can be run on a newer image (found in the P07a review: the evidence runner's image argument was ignored by such stories)."""
    import os
    over = os.environ.get("SENTINEL_IMAGE_" + str(name).upper()) if name in ("default", "hardened") else None
    if over and (ROOT / "bench/.cache" / f"{over}.static.mtd").exists(): return f"{over}.static.mtd"
    if name in IMAGES: return IMAGES[name]
    if name and name != "current" and (ROOT / "bench/.cache" / f"{name}.static.mtd").exists(): return f"{name}.static.mtd"
    return None


class LocalBench:
    def __init__(self, creds: dict | None = None):
        self.c = creds or yaml.safe_load((ROOT / "bench/dev-credentials.yaml").read_text())
        self.norm = Normalizer()
        self.em = None; self.run_dir: Path | None = None
        self.conn = None; self.probes = []; self.redfish: RedfishProbe | None = None
        self._raw = {}; self._ids = {}

    # --- lifecycle -------------------------------------------------------
    async def attach(self, em, run_dir: Path):
        self.em, self.run_dir = em, run_dir

    async def detach(self):
        for sat in list(getattr(self, "satellites", {}).values()):       # P08: the other emulated BMCs end with the run
            try: await sat.stop()
            except Exception: pass
        self.satellites = {}
        self.stop_thermal()
        self.stop_witness()
        self.stop_cdu()
        self.stop_power()
        await self.stop_accelerator()
        for p in self.probes:
            try: await p.stop()
            except Exception: pass
        self.probes = []
        if self.redfish: await self.redfish.close(); self.redfish = None
        if self.conn: self.conn.close(); self.conn = None
        for f in self._raw.values(): f.close()
        self._raw = {}

    def sink(self, rec: dict):
        """Every raw record is kept; mapped ones also become trace events."""
        name = RAW_FILES[rec["probe"]]
        if name not in self._raw: self._raw[name] = (self.run_dir / name).open("w")
        self._raw[name].write(json.dumps(rec, default=str) + "\n"); self._raw[name].flush()
        ev = rec.get("event") or self.norm.to_event(rec)
        if ev:
            t = bmc_time_us(rec)
            if t is not None and "source_time_us" not in ev: ev = {**ev, "source_time_us": t}
            self.em.emit(**ev)

    def _sh(self, *args: str) -> str:
        return subprocess.run([str(ROOT / "bench/qemu-local.sh"), *args], capture_output=True, text=True).stdout.strip()

    # --- bench control -----------------------------------------------------
    async def start_qemu(self, xip: str = "off", lanes: bool = False, tpm: bool = False) -> None:
        self._lanes_env = {True: "1", False: "0", "off": "0", "serial": "1", "all": "all"}[lanes]
        self._tpm_env = "1" if tpm else "0"       # P09: a software TPM (swtpm) as a tpm-tis-i2c device
        for p in (SerialProbe(RUN / "serial.log"),):
            self.probes.append(p)
        # the serial log is recreated by qemu-local.sh up; watcher polls until it exists
        await self.probes[-1].start(self.sink)
        self._sh_env(xip)
        deadline = asyncio.get_running_loop().time() + 20
        while not (RUN / "qmp.sock").exists() and asyncio.get_running_loop().time() < deadline:
            await asyncio.sleep(0.2)
        q = QmpProbe(str(RUN / "qmp.sock")); await q.start(self.sink); self.probes.append(q)

    def _sh_env(self, xip: str):
        import os
        img = image_file(getattr(self, "image_name", "current"))
        env = {**os.environ, "XIP": xip, "LANES": getattr(self, "_lanes_env", "0"), "TPM": getattr(self, "_tpm_env", "0"), **({"IMG": str(ROOT / "bench/.cache" / img)} if img else {})}
        r = subprocess.run([str(ROOT / "bench/qemu-local.sh"), "up"], capture_output=True, text=True, env=env)
        if r.returncode != 0: raise RuntimeError(f"qemu-local.sh up failed: {r.stderr or r.stdout}")

    async def wait_redfish(self, timeout_s: int = 300) -> int:
        base = f"https://127.0.0.1:{self.c['https_port']}"
        self.redfish = RedfishProbe(base, self.c["bmc_user"], self.c["bmc_password"])
        deadline = asyncio.get_running_loop().time() + timeout_s
        t0 = asyncio.get_running_loop().time()
        while asyncio.get_running_loop().time() < deadline:
            try:
                r = await self.redfish.client.get("/redfish/v1")
                if r.status_code == 200:
                    self.redfish.sink = self.sink
                    sse = RedfishSseProbe(base, self.c["bmc_user"], self.c["bmc_password"]); await sse.start(self.sink); self.probes.append(sse)
                    self._ready_at = asyncio.get_running_loop().time()
                    return int(asyncio.get_running_loop().time() - t0)
            except Exception:
                pass
            await asyncio.sleep(2)
        raise TimeoutError(f"Redfish not up after {timeout_s}s")

    async def open_ssh_probes(self):
        deadline = asyncio.get_running_loop().time() + 120
        while True:
            try:
                self.conn = await asyncssh.connect("127.0.0.1", self.c["ssh_port"], username=self.c["bmc_user"],
                                                   password=self.c["bmc_password"], known_hosts=None)
                break
            except Exception:
                if asyncio.get_running_loop().time() > deadline: raise
                await asyncio.sleep(3)
        import time
        # The emulated BMC has no real-time clock and starts from the date its image was built; a real BMC has an RTC and network time. The emulated device (this machine's clock)
        # judges permit lifetimes, so the BMC's clock is set to this machine's before anything else (found in the P07a regression: images older than a day had every permit "expired").
        await self.ssh(f"date -u -s @{int(time.time())} >/dev/null 2>&1")
        t0 = time.time(); code, out = await self.ssh("date +%s"); t1 = time.time()
        if code == 0 and out.strip().isdigit(): self.clock_offset_s = int(out.strip()) - round((t0 + t1) / 2)
        for p in (journal_probe(self.conn), dbus_probe(self.conn)):
            await p.start(self.sink); self.probes.append(p)

    async def settle(self, seconds: float):
        """Wait until `seconds` have passed since Redfish came up: late services (remote console, mDNS) open their doors after the web interface."""
        loop = asyncio.get_running_loop()
        wait = seconds - (loop.time() - getattr(self, "_ready_at", loop.time()))
        if wait > 0: await asyncio.sleep(wait)

    async def listening_ports(self) -> list[dict]:
        """Sockets the BMC listens on, read from /proc/net over SSH: [{proto, port, addr, loopback}] (tcp LISTEN, udp bound)."""
        out = []
        for proto, st in (("tcp", "0A"), ("tcp6", "0A"), ("udp", "07"), ("udp6", "07")):
            code, text = await self.ssh(f"cat /proc/net/{proto}")
            for line in text.splitlines()[1:]:
                f = line.split()
                if len(f) > 3 and f[3] == st:
                    addr_hex, port_hex = f[1].split(":")
                    loop = addr_hex in ("0100007F", "00000000000000000000000001000000") or addr_hex.startswith("0000000000000000FFFF00000100007F") or addr_hex.endswith("35007F") and False
                    # systemd-resolved listens on 127.0.0.53 / 127.0.0.54: first byte 0x7F in the little-endian IPv4 address
                    if proto in ("tcp", "udp") and addr_hex.endswith("7F"):
                        loop = True
                    out.append({"proto": "tcp" if proto.startswith("tcp") else "udp", "port": int(port_hex, 16), "addr": addr_hex, "loopback": loop})
        uniq = {(d["proto"], d["port"], d["loopback"]): d for d in out}
        return sorted(uniq.values(), key=lambda d: (d["proto"], d["port"]))

    def use_password(self, new: str):
        """After a forced first-login change: every later request (Redfish, SSH) uses the new password."""
        import httpx
        self.c["bmc_password"] = new
        if self.redfish: self.redfish.client.auth = httpx.BasicAuth(self.c["bmc_user"], new)

    async def ssh(self, cmd: str) -> tuple[int, str]:
        r = await self.conn.run(cmd, check=False)
        return r.exit_status, (r.stdout or r.stderr or "")

    async def read_metric(self, metric: str) -> float:
        path = f"/xyz/openbmc_project/metric/bmc/{metric}"
        code, out = await self.ssh(f"busctl --json=short get-property xyz.openbmc_project.HealthMon {path} xyz.openbmc_project.Metric.Value Value")
        if code != 0: raise RuntimeError(f"busctl failed: {out.strip()}")
        val = json.loads(out)["data"]
        self._dbus_n = getattr(self, "_dbus_n", 0) + 1
        self.sink({"probe": "dbus", "ref": f"dbus:get:{self._dbus_n}", "text": f"GET Metric {metric} = {val}", "raw": {"path": path, "value": val}})
        return val

    async def reboot(self, mode: str, timeout_s: int = 300):
        loop = asyncio.get_running_loop()
        for p in [p for p in self.probes if p.name in ("journal", "dbus")]:
            await p.stop(); self.probes.remove(p)
        if self.conn is not None and mode == "graceful":
            try: await self.conn.run("systemctl reboot", check=False, timeout=5)
            except Exception: pass
        elif mode == "hard":
            q = next(p for p in self.probes if p.name == "qmp")
            await q.client.execute("system_reset")
        if self.conn: self.conn.close(); self.conn = None
        deadline = loop.time() + timeout_s
        went_down = False
        while loop.time() < deadline:
            try:
                r = await self.redfish.client.get("/redfish/v1", timeout=3)
                up = r.status_code == 200
            except Exception:
                up = False
            if not up: went_down = True
            elif went_down: break
            await asyncio.sleep(2)
        else:
            raise TimeoutError("BMC did not come back")
        # bmcweb restarted: the old event stream is dead, subscribe again (found in P05: a story after a reboot saw no pushed events)
        for old in [x for x in self.probes if isinstance(x, RedfishSseProbe)]:
            await old.stop(); self.probes.remove(old)
        sse = RedfishSseProbe(f"https://127.0.0.1:{self.c['https_port']}", self.c["bmc_user"], self.c["bmc_password"]); await sse.start(self.sink); self.probes.append(sse)
        self._ready_at = loop.time()
        await self.open_ssh_probes()

    async def redfish_post(self, uri: str, body: dict) -> dict:
        """A POST to Redfish that is recorded as a real probe exchange."""
        r = await self.redfish.client.post(uri, json=body)
        self.redfish.n += 1
        self.sink({"probe": "redfish", "ref": f"redfish.jsonl:post:{self.redfish.n}", "text": f"POST {uri} {body} -> {r.status_code}",
                   "raw": {"uri": uri, "request": body, "status": r.status_code, "body": r.text[:500]}})
        return {"status": r.status_code, "text": r.text[:500]}

    async def submit_test_event(self) -> dict:
        """POST the standard Redfish SubmitTestEvent (a clearly labelled TEST event, not a fault)."""
        r = await self.redfish.client.post("/redfish/v1/EventService/Actions/EventService.SubmitTestEvent",
                                           json={"MessageId": "Base.1.19.Success", "Message": "sentinel TEST event (not a fault)", "MessageArgs": [], "Severity": "OK"})
        self.sink({"probe": "redfish", "ref": f"redfish.jsonl:post:{self.redfish.n}", "text": f"POST SubmitTestEvent -> {r.status_code}",
                   "raw": {"status": r.status_code, "body": r.text[:300]}})
        return {"status": r.status_code}

    # --- emulated accelerator on the lanes (P02) --------------------------------------------------
    def _lanes(self) -> dict:
        """Every lane with a device on it: the single-accelerator lanes plus the P04 SPDM devices (one per lane)."""
        d = dict(self.accel.lanes) if getattr(self, "accel", None) else {}
        for a in getattr(self, "devices", {}).values():
            d.update(a.lanes)
        return d

    def _init_wire(self, W, trace_first: int = 3, trace_every: int = 100):
        if getattr(self, "_W", None) is not None and getattr(self, "_pcaps", None) is not None and self.__dict__.get("_wire_ready"):
            return
        (self.run_dir / "wire").mkdir(exist_ok=True)
        self._W, self._pcaps, self._wire_n, self._msg_n = W, {}, 0, 0
        self._reasm, self._cper_n, self._disc_n, self._lost_shown = {}, 0, 0, 0
        self._trace_first, self._trace_every = trace_first, trace_every
        self._spdm_seen: set = set()
        self._wire_ready = True

    async def start_spdm_device(self, identity: str, lane_name: str, eid: int = 9) -> object:
        """P04: an emulated device that ALSO answers SPDM. Starts DMTF's responder with the identity's test certificates
        and a bridge to it, and attaches a device (own MCTP endpoint) to the lane. Emulated, not real hardware."""
        import os, sys
        sys.path.insert(0, str(ROOT / "emulators"))
        from accelerator import wire as W
        from accelerator.device import Accelerator, Lane
        from accelerator.spdm_bridge import SpdmBridge
        from spdm import identities as I
        if not I.available():
            raise RuntimeError("the SPDM emulator is not built: run bench/build-spdm-emu.sh and emulators/spdm/make-identities.sh")
        self._init_wire(W)
        port = I.free_port()
        if identity != "silent":                 # 'silent' = a device that never answers SPDM: nothing listens, the bridge gets no reply
            cmd, env, cwd = I.responder_cmd(identity, port, trans="MCTP")
            logf = open(self.run_dir / f"spdm-responder-{lane_name}-{identity}.log", "w")      # the pretend device's own log, kept in the run bundle
            proc = subprocess.Popen(cmd, cwd=cwd, env={**os.environ, **env}, stdout=logf, stderr=subprocess.STDOUT, start_new_session=True)
            self.__dict__.setdefault("_spdm_procs", []).append(proc)
            await asyncio.sleep(1.0)
        else:
            proc = None
        n = len(self.__dict__.setdefault("_spdm_procs", [])) + len(getattr(self, "devices", {}))
        def spdm_tap(t: dict):
            self.sink({"probe": "emulator", "ref": f"spdm-bridge:{lane_name}:{n}:{self._wire_n}", "text": f"spdm {identity} {t['outcome']} {t['ms']} ms",
                       "raw": {**t, "lane": lane_name}})
        bridge = SpdmBridge("127.0.0.1", port, identity, tap=spdm_tap)
        acc = Accelerator(eid=eid, bmc_eid=8, tap=self._wire_tap, spdm=bridge)
        acc.vendor, acc.identity = "amd", identity
        acc.spdm_proc, acc.spdm_port, acc.spdm_lane = proc, port, lane_name
        path = RUN / f"lane-{lane_name}.sock"
        deadline = asyncio.get_running_loop().time() + 30
        while not path.exists() and asyncio.get_running_loop().time() < deadline:
            await asyncio.sleep(0.2)
        reader, writer = await asyncio.open_unix_connection(str(path))
        self._pcaps[lane_name] = W.PcapWriter(self.run_dir / "wire" / f"{lane_name}.pcap")
        acc.add_lane(Lane(lane_name, reader, writer, self._wire_tap, kind="serial"))
        self.__dict__.setdefault("devices", {})[lane_name] = acc
        return acc

    def enable_device_firmware(self, acc, version: str = "1.0.0", meas_xor: int = 0, dark_s: float = 3.0, **kw):
        """P07: give a device (from start_spdm_device or start_accelerator) two firmware banks and the PLDM firmware-device role. When the device
        restarts (after an activation or a reset) its pretend SPDM side is restarted with the measurements the running firmware produces."""
        acc.enable_firmware(self.run_dir / f"device-{getattr(acc, 'spdm_lane', 'a')}", version=version, meas_xor=meas_xor, dark_s=dark_s, **kw)
        async def restart(info):
            if getattr(acc, "spdm_proc", None) is None and getattr(acc, "spdm", None) is None:
                return
            await self._restart_spdm_responder(acc, info["meas_xor"])
        acc.on_restart = restart
        acc.fw_listener = lambda ev: self._fw_event(acc, ev)
        asyncio.get_running_loop().create_task(self.arm_permit_policy(acc))
        self.__dict__["_reset_watch"] = asyncio.get_running_loop().create_task(self._reset_line_watcher(acc))
        if meas_xor:
            asyncio.get_running_loop().create_task(self._restart_spdm_responder(acc, meas_xor))
        return acc

    async def arm_permit_policy(self, acc, tries: int = 20):
        """If the BMC's Coordinator can issue activation permits (images from P07a on), tell the pretend device its public key: from then on the device starts
        a stored image only on a valid permit. An older image has no such method and the device keeps its P07 behaviour. The key is public data."""
        for _ in range(tries):
            try:
                code, out = await self.ssh("o=$(busctl introspect xyz.openbmc_project.Sentinel.Coordinator /xyz/openbmc_project/sentinel/coordinator 2>&1); "
                                           "if echo \"$o\" | grep -q CheckRelease; then if echo \"$o\" | grep -q IssuePermit; then echo yes; else echo no; fi; else echo down; fi")
                if out.strip() == "no": return False                              # an older Coordinator without permits
                if out.strip() == "yes":
                    key = (await self.coord_call("PublicKey"))[0]
                    acc.banks.permit_pub = bytes.fromhex(key)
                    self.sink({"probe": "emulator", "ref": "fw:permit-policy", "text": f"activation permit policy on: the device trusts the Coordinator key {key[:16]}...", "raw": {"permit_key": key, "emulated": True}})
                    return True
            except Exception:
                pass
            await asyncio.sleep(3)
        return False

    FW_TEXT = {   # device-side firmware event kind -> (title, plain words)
        "update-start": ("The accelerator starts receiving a firmware image", "The device accepted the update and is copying the new image into the bank that is not running."),
        "refused": ("The accelerator refuses an update", "The device checked the image and says no; the firmware it is running was not touched."),
        "staged": ("New firmware is stored in the spare bank", "The image passed its checks and sits in the other bank. The device still runs the old firmware."),
        "waiting-for-reset": ("The accelerator waits for a reset to switch firmware", "This firmware only takes effect after the device restarts; until then the old one keeps running."),
        "reboot": ("The accelerator restarts", "The device is restarting. For a moment it answers nothing; then it starts the bank that holds the chosen firmware."),
        "ready": ("The accelerator answers again", "The device is back and reports the firmware it now runs."),
        "healed": ("The accelerator repaired itself", "The running bank failed its self-check at start-up, so the device switched to the other, good bank."),
        "power-loss": ("Power fails during an update (device side)", "A transfer was cut off half way. The half-written data is thrown away; the running firmware was never touched."),
        "cancel": ("The update was cancelled", "The update agent cancelled; nothing changed on the running firmware."),
        "firmware-hang": ("The new firmware stops responding", "The firmware started, then hung. The device no longer answers."),
        "permit-received": ("The accelerator accepts an activation permit", "The Safety Coordinator's signed, single-use permit arrived; the device will use it at its next start-up."),
        "permit-used": ("The permit allowed the switch to the stored firmware", "The device started the stored image because a valid permit was waiting. The permit is now used up."),
        "permit-missing": ("The device restarted without a permit: the stored firmware is NOT started", "Something restarted the device without the Coordinator's permit. It boots the old firmware and keeps the new image waiting, unchanged."),
        "permit-refused": ("The accelerator refuses a permit", "The permit was forged, expired, used before or malformed. It is ignored."),
        "heal-refused": ("The device will not start an image nobody allowed", "The running bank is damaged, but the other bank holds an image that was never started and has no permit. The device goes to recovery mode instead."),
    }

    def _fw_event(self, acc, ev: dict):
        """A device-side firmware fact becomes a trace event (probe 'emulator': it is our emulated device, labelled so)."""
        self._fw_n = getattr(self, "_fw_n", 0) + 1
        title, plain = self.FW_TEXT.get(ev["kind"], (ev["kind"], ev.get("text", "")))
        bank = acc.banks.active if getattr(acc, "banks", None) else "?"
        ref = f"fw:{self._fw_n}"
        bad = ev["kind"] in ("refused", "firmware-hang", "power-loss", "permit-refused", "permit-missing", "heal-refused")
        self.sink({"probe": "emulator", "ref": ref, "text": f"fw {ev['kind']}: {ev.get('text', '')}", "raw": {**ev, "emulated": True},
                   "event": {"plane": "lifecycle", "block_id": "lifecycle/stage-update", "from": "fw-device", "to": "bank-a" if bank == "A" else "bank-b", "kind": "process",
                             "title_plain": title, "result": ev.get("text", ev["kind"])[:200], "status": "fail" if bad else "ok", "plain": plain,
                             "detail_eng": "emulators/accelerator (emulated device, not real hardware): " + json.dumps({a: b for a, b in ev.items() if a != "t"}, default=str),
                             "source": {"probe": "emulator", "ref": ref}, "sample": False}})

    async def _reset_line_watcher(self, acc):
        """The BMC's device-reset line is a GPIO output (gpioV7). On the real board it would hold the accelerator in reset; here the bench watches
        the emulated pin and restarts the pretend device when the BMC raises it. The BMC decides (Coordinator gate); this only carries it out."""
        q = None; prev = False; err_seen = False
        while True:
            try:
                q = q or next((p for p in self.probes if p.name == "qmp"), None)
                # the pin the BMC drives is an OUTPUT: the model's qom property shows only inputs, so read the GPIO data register of group U-X
                # (0x1e780088) through the monitor; bit 15 = V7 (the BMC's device-reset line; bits 8-11 are the boards' straps)
                r = await q.client.execute("human-monitor-command", {"command-line": "xp /1wx 0x1e780088"}) if q else ""
                cur = bool(int(r.strip().rsplit("0x", 1)[-1], 16) & (1 << 15)) if r.strip() else False
                if os.environ.get("SENTINEL_DEBUG_WATCH") and cur != prev: print("reset-watch:", r.strip(), flush=True)
            except Exception as e:
                cur = prev
                if not err_seen:                       # say it once, in the raw QMP record: a silent watcher would look like "the BMC never asked"
                    err_seen = True
                    self.sink({"probe": "qmp", "ref": "qmp:reset-watch-error", "text": f"reset-line watcher could not read the GPIO register: {e!r}", "raw": {"error": repr(e)}})
            if cur and not prev:
                self._fw_n = getattr(self, "_fw_n", 0) + 1; ref = f"qmp:reset:{self._fw_n}"
                self.sink({"probe": "qmp", "ref": ref, "text": "xp 0x1e780088 bit 15 (V7) = 1 (device reset line raised by the BMC)", "raw": {"register": "0x1e780088", "bit": 15, "value": True},
                           "event": {"plane": "lifecycle", "block_id": "lifecycle/activate", "from": "update-gate", "to": "fw-device", "kind": "send",
                                     "title_plain": "The BMC raises the device's reset line", "result": "V7 = 1", "status": "ok",
                                     "plain": "The BMC decided the activation may go ahead and asked the accelerator to restart. On a real board this pin would hold the device in reset.",
                                     "detail_eng": "QMP human-monitor-command xp /1wx 0x1e780088, bit 15 = GPIO V7 output (emulated pin; the bench restarts the pretend device)", "source": {"probe": "qmp", "ref": ref}}})
                asyncio.get_running_loop().create_task(acc.reboot(reason="reset line raised by the BMC"))
            prev = cur
            self._watch_polls = getattr(self, "_watch_polls", 0) + 1
            await asyncio.sleep(0.2)

    async def _restart_spdm_responder(self, acc, meas_xor: int):
        """Stop the pretend SPDM device and start it again as the running firmware makes it measure (same port; the BMC must start a fresh session)."""
        import os, signal
        from spdm import identities as I
        old = getattr(acc, "spdm_proc", None)
        if old is not None:
            try: os.killpg(old.pid, signal.SIGTERM)
            except (ProcessLookupError, PermissionError): pass
            try: old.wait(5)
            except Exception: pass
            procs = self.__dict__.setdefault("_spdm_procs", [])
            if old in procs: procs.remove(old)
        cmd, env, cwd = I.responder_cmd(acc.identity, acc.spdm_port, trans="MCTP", meas_xor=meas_xor)
        logf = open(self.run_dir / f"spdm-responder-{acc.spdm_lane}-{acc.identity}-fw{meas_xor:02x}.log", "w")
        acc.spdm_proc = subprocess.Popen(cmd, cwd=cwd, env={**os.environ, **env}, stdout=logf, stderr=subprocess.STDOUT, start_new_session=True)
        self.__dict__.setdefault("_spdm_procs", []).append(acc.spdm_proc)
        await asyncio.sleep(0.8)
        if getattr(acc, "spdm", None) is not None:
            await acc.spdm.close()          # the old connection died with the old responder: the next BMC question must open a new one at once

    def _warn_if_host_busy(self):
        """Measured in P05 (docs/phases/P05-facility/LATENCY.md): a busy host makes the emulated BMC answer late, which looks like a lane problem."""
        import os
        load = os.getloadavg()[0] / (os.cpu_count() or 1)
        if load > 0.7:
            ref = f"host-load:{load:.2f}"
            self.sink({"probe": "emulator", "ref": ref, "text": f"host busy {load:.2f}", "raw": {"load_per_core": round(load, 2)},
                       "event": {"plane": "system", "block_id": "signal/accelerator", "from": "qemu-host", "to": "qemu-host", "kind": "process", "status": "ok",
                                 "title_plain": "Warning: this computer is busy", "result": f"load {load:.2f} per core",
                                 "plain": "The emulated BMC only runs when this computer gives it time. A busy computer makes answers late, which can look like a cable problem. Close other heavy programs for a clean run.",
                                 "source": {"probe": "emulator", "ref": ref}}})

    async def start_accelerator(self, lane_names: list[str], vendor: str = "amd", trace_first: int = 3, trace_every: int = 100):
        import sys
        sys.path.insert(0, str(ROOT / "emulators"))
        from accelerator import wire as W
        from accelerator.device import Accelerator, Lane
        self._init_wire(W, trace_first, trace_every)
        self._warn_if_host_busy()
        self.accel = Accelerator(eid=9, bmc_eid=8, tap=self._wire_tap)
        self.accel.vendor = vendor
        for name in lane_names:
            path = RUN / f"lane-{name}.sock"
            deadline = asyncio.get_running_loop().time() + 30
            while not path.exists() and asyncio.get_running_loop().time() < deadline:
                await asyncio.sleep(0.2)
            reader, writer = await asyncio.open_unix_connection(str(path))
            self._pcaps[name] = W.PcapWriter(self.run_dir / "wire" / f"{name}.pcap")
            self.accel.add_lane(Lane(name, reader, writer, self._wire_tap, kind="serial" if name.startswith("serial-") else ("i2c" if name.startswith("i2c") else name)))
        return self.accel

    # --- P05: facility (cooling unit simulator, leak lines) ------------------------------------------------------
    GPIO_LINES = {"tray": "gpioV4", "manifold": "gpioV5", "drip_pan": "gpioV6"}   # line names LEAK_TRAY/LEAK_MANIFOLD/LEAK_DRIP_PAN, ADR 0019

    def start_cdu(self, pumps: int = 2, port: int = 8070):
        """Starts the pretend cooling unit on this host (the BMC reaches it at 10.0.2.2:<port>). SIMULATOR, ADR 0022."""
        sys.path.insert(0, str(ROOT / "emulators"))
        from cdu.cdu import Cdu, CduServer
        loop = asyncio.get_running_loop()
        self.cdu = CduServer(Cdu(pumps=pumps, on_change=lambda ev: loop.call_soon_threadsafe(self._cdu_event, ev)), host="0.0.0.0", port=port).start()
        return self.cdu

    def start_power(self, budget_w: float = 1000.0, load_pct: float = 60.0, port: int = 8072):
        """P08 (F6): the pretend rack power model on this host (the BMC reaches it at 10.0.2.2:<port>). MODEL of ours, not real hardware."""
        sys.path.insert(0, str(ROOT / "emulators"))
        from power.power import PowerRack, PowerServer
        self.stop_power()
        self.power = PowerServer(PowerRack(budget_w=budget_w, load_pct=load_pct), host="0.0.0.0", port=port).start()
        return self.power

    def stop_power(self):
        srv = getattr(self, "power", None)
        if srv is not None:
            try: srv.stop()
            except Exception: pass
            self.power = None

    async def start_witness(self, port: int = 8071, interval_s: int = 5, silence_limit_s: float = 25.0):
        """P07a: start the off-box ledger witness (a Python process on this machine) and tell the Coordinator on the BMC where it is (10.0.2.2 is this machine
        as the emulated BMC sees it). The witness pins the Coordinator's ledger key as read from the BMC now. Returns the Witness object."""
        import sys
        if str(ROOT / "emulators") not in sys.path: sys.path.insert(0, str(ROOT / "emulators"))
        from witness.witness import Witness, WitnessServer
        self.stop_witness()
        pub = (await self.coord_call("PublicKey"))[0]
        def listener(ev):
            self._wit_n = getattr(self, "_wit_n", 0) + 1; ref = f"witness:{self._wit_n}"
            bad = ev["kind"] == "alarm"
            self.sink({"probe": "emulator", "ref": ref, "text": f"witness {ev['kind']}: {ev['detail']}", "raw": {**ev, "emulated": True},
                       "event": {"plane": "core", "block_id": "core/witness-check", "from": "witness", "to": "ledger", "kind": "process",
                                 "title_plain": ("The off-box witness raises an alarm" if bad else "The off-box witness confirms the ledger") if ev["kind"] != "ack" else "A person acknowledges the witness alarms",
                                 "result": ev["detail"][:200], "status": "fail" if bad else "ok",
                                 "plain": ("The independent copy of the evidence ledger no longer agrees with the BMC's ledger." if bad else "The witness holds its own copy of the ledger and it matches the BMC's."),
                                 "detail_eng": "emulators/witness (an emulator of an independent machine, not real hardware): " + json.dumps(ev, default=str),
                                 "source": {"probe": "emulator", "ref": ref}, "sample": False}})
        w = Witness(pub, silence_limit_s=silence_limit_s, listener=listener)
        self.witness_server = WitnessServer(w, port=port).start()
        self.witness = w
        code, out = await self.ssh(f"printf 'witness=10.0.2.2:{port}\\ninterval_s={interval_s}\\n' > /etc/sentinel/witness.conf && cat /etc/sentinel/witness.conf")
        if code != 0: raise RuntimeError("could not write the witness address on the BMC: " + out.strip())
        return w

    def start_thermal(self, on_bmc_loss: str = "stop", port: int = 8072, step_s: float = 0.5):
        """P07a H1: start the thermal plant and pretend host (a MODEL of ours) on this machine. The host watches the BMC through its web interface (the way a host-side agent
        could); the BMC reaches the service at 10.0.2.2:<port>. Returns the ThermalService."""
        import sys, httpx
        if str(ROOT / "emulators") not in sys.path: sys.path.insert(0, str(ROOT / "emulators"))
        from thermal.server import ThermalService
        self.stop_thermal()
        probe_client = httpx.Client(verify=False, timeout=1.5)
        base = f"https://127.0.0.1:{self.c['https_port']}/redfish/v1"
        def bmc_probe():
            try: return probe_client.get(base).status_code == 200
            except Exception: return False
        def listener(ev):
            self._th_n = getattr(self, "_th_n", 0) + 1; ref = f"thermal:{self._th_n}"
            bad = ev["kind"] in ("alarm", "limit", "thermal-trip", "bmc-lost")
            self.sink({"probe": "emulator", "ref": ref, "text": f"thermal {ev['kind']}: {ev['text']}", "raw": {**ev, "emulated": True, "model": True},
                       "event": {"plane": "facility", "block_id": "facility/thermal-plant", "from": "thermal-plant", "to": "host-emu", "kind": "process",
                                 "title_plain": ev["text"][:90], "result": f"{ev.get('temp_c', '?')} C", "status": "fail" if bad else "ok",
                                 "plain": "A model of the rack's temperature and the pretend host (not real hardware): " + ev["text"],
                                 "detail_eng": "emulators/thermal (a model of ours): " + json.dumps(ev, default=str), "source": {"probe": "emulator", "ref": ref}, "sample": False}})
        from thermal.plant import ThermalPlant
        svc = ThermalService(plant=ThermalPlant(on_bmc_loss=on_bmc_loss, listener=listener), bmc_probe=bmc_probe, step_s=step_s, port=port, listener=listener).start()
        self.thermal = svc; self._thermal_client = probe_client
        return svc

    def stop_thermal(self):
        svc = self.__dict__.pop("thermal", None)
        if svc:
            try: svc.stop()
            except Exception: pass
        c = self.__dict__.pop("_thermal_client", None)
        if c:
            try: c.close()
            except Exception: pass

    def stop_witness(self):
        srv = self.__dict__.pop("witness_server", None)
        self.__dict__.pop("witness", None)
        if srv:
            try: srv.stop()
            except Exception: pass

    def stop_cdu(self):
        srv = self.__dict__.pop("cdu", None)
        if srv:
            try: srv.stop()
            except Exception: pass

    def _cdu_event(self, ev: dict):
        """A change inside the cooling unit simulator becomes a trace event (probe 'emulator': it is our simulator, labelled so)."""
        self._cdu_n = getattr(self, "_cdu_n", 0) + 1
        k = ev["kind"]
        if k == "valve":
            title, res, node, plain = (f"Cooling valve set to {ev['setpoint']} % open (simulator)", "closed" if ev["setpoint"] == 0 else "open", "valve",
                                       "The pretend cooling unit received the command and moved its valve." if ev["setpoint"] == 0 else "The pretend cooling valve was opened.")
        elif k == "pump":
            title, res, node, plain = (f"Cooling pump {ev['pump']} {ev['state']} (simulator)", ev["state"], "pump",
                                       "A pump in the pretend cooling unit stopped working." if ev["state"] == "failed" else "The pump runs again.")
        else:
            title, res, node, plain = (f"Cooling unit leak detector {ev['detector']} is {ev['state']} (simulator)", ev["state"], "cdu-sim", "A leak sensor inside the pretend cooling unit changed state.")
        ref = f"cdu:{self._cdu_n}"
        self.sink({"probe": "emulator", "ref": ref, "text": f"cdu {k} {ev}", "raw": {**ev, "simulator": True},
                   "event": {"plane": "facility", "block_id": f"facility/{'pump-fail' if k == 'pump' else 'cdu'}", "from": "cdu-sim", "to": node, "kind": "process",
                             "title_plain": title, "result": res, "status": "fail" if res in ("failed",) else "ok", "plain": plain,
                             "detail_eng": "emulators/cdu (simulator, not real hardware): " + json.dumps({a: b for a, b in ev.items() if a != 't'}),
                             "source": {"probe": "emulator", "ref": ref}, "sample": False}})

    async def wait_facility_ready(self, name: str, settle_s: float):
        """Leak detector object present on D-Bus, and `settle_s` seconds since Redfish came up: the emulated BMC is still busy
        starting services for a while after Redfish answers, which would show up as a slow reaction (measured: 14 s vs 1 s)."""
        loop = asyncio.get_running_loop(); t0 = loop.time()
        while loop.time() - t0 < 120:
            code, _ = await self.ssh(f"busctl introspect xyz.openbmc_project.leakdetector /xyz/openbmc_project/state/leak/detector/{name} >/dev/null 2>&1")
            if code == 0: break
            await asyncio.sleep(2)
        wait = settle_s - (loop.time() - getattr(self, "_ready_at", loop.time()))
        if wait > 0: await asyncio.sleep(wait)

    async def qmp_set_gpio(self, prop: str, value: bool):
        """Drives one input pin of the emulated AST2600 GPIO controller from the host (ADR 0019). The BMC kernel and daemons see a real edge."""
        q = next(p for p in self.probes if p.name == "qmp")
        r = await q.client.execute("qom-set", {"path": "/machine/soc/gpio", "property": prop, "value": value})
        self._gpio_n = getattr(self, "_gpio_n", 0) + 1
        ref = f"qmp:qom-set:{self._gpio_n}"
        self.sink({"probe": "qmp", "ref": ref, "text": f"qom-set /machine/soc/gpio {prop}={value}", "raw": {"property": prop, "value": value, "reply": r},
                   "event": {"plane": "facility", "block_id": "facility/leak", "from": "operator", "to": "gpio-leak", "kind": "send",
                             "title_plain": f"Sensor line {prop} driven {'active' if value else 'inactive'}", "result": f"{prop} = {int(value)}", "status": "ok",
                             "plain": "The emulated board's pin changes level, exactly as a real leak sensor would change it.",
                             "detail_eng": f"QMP qom-set path=/machine/soc/gpio property={prop} value={str(value).lower()}", "source": {"probe": "qmp", "ref": ref}}})

    # --- P03: coordinator, ledger and Redfish log entries -----------------------------------------------------
    def ssh_event(self, ref: str, title: str, result: str, *, plain: str = "", eng: str = "", status: str = "ok", kind: str = "result",
                  frm: str = "bmc-ssh", to: str = "operator", plane: str = "core", block: str = "core/coordinator-decision", corr: dict | None = None, raw: dict | None = None, probe: str = "ssh"):
        """Something read from the BMC over SSH (dev only) becomes a trace event with probe 'ssh' and the raw record kept."""
        ev = {"plane": plane, "block_id": block, "from": frm, "to": to, "kind": kind, "title_plain": title, "result": result, "status": status,
              "source": {"probe": probe, "ref": f"{RAW_FILES[probe]}:{ref}"}}
        if plain: ev["plain"] = plain
        if eng: ev["detail_eng"] = eng
        if corr: ev["correlation"] = corr
        self.sink({"probe": probe, "ref": f"{RAW_FILES[probe]}:{ref}", "text": f"{title}: {result}"[:300], "raw": raw or {}, "event": ev})

    COORD = ("busctl --json=short call xyz.openbmc_project.Sentinel.Coordinator /xyz/openbmc_project/sentinel/coordinator "
             "xyz.openbmc_project.Sentinel.Coordinator1")

    async def coord_call(self, method: str, sig: str = "", *args: str) -> list:
        quoted = " ".join("'" + a.replace("'", "'\\''") + "'" for a in args)
        code, out = await self.ssh(f"{self.COORD} {method} {sig} {quoted}")
        if code != 0:
            raise RuntimeError(f"Coordinator {method} failed: {out.strip()}")
        return json.loads(out)["data"]

    async def ledger_lines(self) -> list[str]:
        code, out = await self.ssh("cat /var/lib/sentinel/ledger.jsonl")
        if code != 0:
            raise RuntimeError("cannot read the ledger: " + out.strip())
        return [l for l in out.splitlines() if l.strip()]

    def lane_notify(self, kind: str, info: dict):
        """Lane-manager decisions (made by our device emulator) become trace events, probe 'emulator'."""
        self._lm_n = getattr(self, "_lm_n", 0) + 1
        titles = {"no_answer": ("No answer from the BMC", "fail"), "switch": ("Switching to the other cable", "ok"),
                  "resumed": ("Traffic resumed on the new cable", "ok"), "all_lanes_down": ("Every cable is down: report not delivered", "fail"),
                  "lane_restored": ("Lane manager: cable available again", "ok")}
        title, status = titles.get(kind, (kind, "ok"))
        plain = {"switch": "The accelerator gave up on the dead cable and resends the same report on the other one.",
                 "no_answer": "The BMC did not confirm the report in time; the accelerator tries again."}.get(kind, "")
        detail = ", ".join(f"{k}={v}" for k, v in info.items())
        self.sink({"probe": "emulator", "ref": f"lanemanager:{self._lm_n}", "text": f"{kind} {detail}", "raw": {"kind": kind, **info},
                   "event": {"plane": "signal", "block_id": "signal/cper-replay", "from": "emu-gpu", "to": LANE_NODE.get(info.get("to") or info.get("lane", ""), "emu-gpu"),
                             "kind": "decision" if kind in ("switch", "all_lanes_down") else "process", "title_plain": title, "result": detail, "status": status,
                             "source": {"probe": "emulator", "ref": f"lanemanager:{self._lm_n}"}, **({"plain": plain} if plain else {}),
                             "detail_eng": "Device-side lane manager (emulators/accelerator/lanemanager.py): retry, then switch lane and resend."}})

    async def bring_up_lanes(self, lane_names: list[str]) -> dict:
        """BMC side of the lanes: links up, local address, restart mctpd so it sees them, then ask mctpd to set up the
        remote endpoint on each interface. Serial interface numbering depends on boot order, so the serial lane <->
        interface mapping is learned from which socket receives the discovery traffic. I2C uses mctpi2c9 (device at 0x20),
        USB uses mctpusb0. Returns {lane: {iface, eid}}."""
        import re
        if all(l.startswith("serial-") for l in lane_names):
            code, _ = await self.ssh("systemctl is-enabled sentinel-mctp-auto 2>&1")
            if code == 0:                                   # P04 image: the BMC brings up and discovers serial lanes by itself (ADR 0018)
                return await self._wait_for_auto_lanes(lane_names)
        want_serial = [l for l in lane_names if l.startswith("serial-")]
        deadline = asyncio.get_running_loop().time() + 90           # the lane units start late in boot (about when Redfish comes up)
        while True:
            code, out = await self.ssh("mctp link")
            serial_ifs = sorted(re.findall(r"dev (mctpserial\d+)", out))
            if len(serial_ifs) >= len(want_serial) or asyncio.get_running_loop().time() > deadline:
                break
            await asyncio.sleep(2)
        if len(serial_ifs) < len(want_serial):
            raise RuntimeError(f"BMC has {serial_ifs} but {len(want_serial)} serial lanes were requested: is the new image (UART1/UART2, sentinel-mctp-lanes) installed?")
        fixed = {"i2c": ("mctpi2c9", ["0x20"]), "i2c-b": ("mctpi2c9", ["0x21"]), "usb": ("mctpusb0", [])}
        for l in lane_names:
            if l in fixed and f"dev {fixed[l][0]} " not in out:
                raise RuntimeError(f"BMC has no {fixed[l][0]} for lane {l}: needs the I2C/USB-capable QEMU (LANES=all) and the P02 kernel")
        # Link up + local address are done here for every lane (the image only attaches the serial line discipline);
        # the I2C and USB lanes exist only on demand. (No I2C unit is enabled in the image since rebuild #2.)
        ifaces = serial_ifs + sorted({fixed[l][0] for l in lane_names if l in fixed})
        for ifc in ifaces:
            await self.ssh(f"mctp link set {ifc} up; mctp addr add 8 dev {ifc} 2>/dev/null; true")
        # The stock mctpd unit lacks CAP_NET_RAW, which the kernel requires for direct-addressed MCTP sends
        # (SetupEndpoint fails with "Request failed"). Images since rebuild #2 carry the drop-in (meta-sentinel); this
        # fallback only fires on the older images and says so in the trace.
        code, caps = await self.ssh("systemctl show mctpd -p AmbientCapabilities")
        if "cap_net_raw" not in caps.lower() and "CAP_NET_RAW" not in caps:
            await self.ssh("mkdir -p /etc/systemd/system/mctpd.service.d; printf '[Service]\\nAmbientCapabilities=CAP_NET_BIND_SERVICE CAP_NET_ADMIN CAP_NET_RAW\\n' > /etc/systemd/system/mctpd.service.d/sentinel-cap.conf; systemctl daemon-reload")
            self.sink({"probe": "ssh", "ref": "ssh.jsonl:mctpd-cap", "text": "installed mctpd CAP_NET_RAW drop-in (image fix pending)", "raw": {"before": caps.strip()},
                       "event": {"plane": "signal", "block_id": "signal/accelerator", "from": "operator", "to": "mctpd", "kind": "process", "status": "ok",
                                 "title_plain": "Bench fix: allow the BMC's network service to talk to the accelerator", "result": "mctpd gets CAP_NET_RAW (will be built into the next image)",
                                 "plain": "The stock BMC service lacked one permission needed to introduce itself to a new device; the bench adds it now.",
                                 "source": {"probe": "ssh", "ref": "ssh.jsonl:mctpd-cap"}}})
        await self.ssh("systemctl restart mctpd")
        await asyncio.sleep(3)

        async def setup(ifc: str, phys: list[str]):
            args = f"ay {len(phys)} " + " ".join(phys) if phys else "ay 0"
            code, out = await self.ssh(f"busctl call au.com.codeconstruct.MCTP1 /au/com/codeconstruct/mctp1/interfaces/{ifc} "
                                       f"au.com.codeconstruct.MCTP.BusOwner1 SetupEndpoint {args} 2>&1")
            m = re.match(r"yisb (\d+)", out.strip())
            eid = int(m.group(1)) if m else None
            ev = None
            if code == 0:
                ev = {"plane": "signal", "block_id": "signal/accelerator", "from": "mctpd", "to": "emu-gpu", "kind": "process", "status": "ok",
                      "title_plain": f"The BMC set up the accelerator's endpoint on {ifc}", "result": f"EID {eid}",
                      "plain": "The BMC's network service asked the device who it is, gave it an address and published it. (Triggered over SSH by the bench: dev only.)",
                      "detail_eng": f"busctl call au.com.codeconstruct.MCTP1 …/interfaces/{ifc} BusOwner1.SetupEndpoint {' '.join(phys) or '(no physical address)'} -> EID {eid}",
                      "source": {"probe": "ssh", "ref": f"ssh.jsonl:setup:{ifc}"}}
            self.sink({"probe": "ssh", "ref": f"ssh.jsonl:setup:{ifc}", "text": f"SetupEndpoint {ifc} -> {out.strip()[:120]}", "raw": {"iface": ifc, "rc": code, "out": out}, **({"event": ev} if ev else {})})
            return code, eid

        mapping: dict = {}
        for l in lane_names:                                   # fixed-interface lanes first
            if l in fixed:
                ifc, phys = fixed[l]
                before = self._lanes()[l].rx_frames
                code, eid = await setup(ifc, phys)
                async def discovered() -> bool:
                    # A lane is only really up when the BMC goes on asking after it has given the address: message types, UUID and PLDM discovery arrive within
                    # a fraction of a second on a good bring-up (about 40 frames). On the I2C lane the BMC sometimes stops after the first two exchanges (found in
                    # the P07a three-lane-failover investigation: the wire capture shows Get/Set Endpoint ID and then silence), and the lane then drops every report.
                    for _ in range(30):
                        if self._lanes()[l].rx_frames >= before + 6: return True
                        await asyncio.sleep(0.5)
                    return False
                import os as _os
                retries = int(_os.environ.get("SENTINEL_LANE_RETRIES", "4"))             # 0 = one full attempt (with the normal wait) and no repeat: used to count how often the lane stalls
                for _try in range(max(retries, 1)):    # the first SetupEndpoint right after the mctpd restart sometimes fails ("Request failed", seen in 1 of 6 P05 runs): retry
                    if code == 0 and await discovered(): break
                    self.lane_setup_retries = getattr(self, "lane_setup_retries", 0) + 1
                    if _try == 0: await self._lane_stall_diagnostics(l, ifc, before)       # P09 (A3): what the BMC's side looked like at the moment of the stall, kept in the bundle
                    if retries == 0: break
                    self.sink({"probe": "ssh", "ref": f"ssh.jsonl:lane-retry:{l}:{_try}", "text": f"lane {l}: the BMC did not finish setting up {ifc}; asking again",
                               "event": {"plane": "signal", "block_id": "signal/accelerator", "from": "operator", "to": "mctpd", "kind": "process", "status": "ok",
                                         "title_plain": f"The BMC stopped half way when setting up lane {l}: the bench asks again", "result": f"try {_try + 1}",
                                         "plain": "The BMC gave the device an address but then asked nothing more. Without the follow-up questions the cable would drop every report, so the bench repeats the set-up.",
                                         "detail_eng": f"{self._lanes()[l].rx_frames - before} frames from the BMC on {l} after SetupEndpoint {ifc}; need 6",
                                         "source": {"probe": "ssh", "ref": f"ssh.jsonl:lane-retry:{l}:{_try}"}}})
                    # Asking again for an endpoint mctpd already holds makes no new traffic: forget the half-set-up endpoint first (mctpd's Endpoint1.Remove), and from the second
                    # repeat on also take the link down and up.
                    if eid:
                        await self.ssh(f"busctl call au.com.codeconstruct.MCTP1 /au/com/codeconstruct/mctp1/networks/1/endpoints/{eid} au.com.codeconstruct.MCTP.Endpoint1 Remove 2>&1; true")
                    if _try >= 1:
                        await self.ssh(f"mctp link set {ifc} down; mctp link set {ifc} up; mctp addr add 8 dev {ifc} 2>/dev/null; true")
                    await asyncio.sleep(4)
                    code, eid = await setup(ifc, phys)
                if code != 0 or self._lanes()[l].rx_frames < before + 6:
                    raise RuntimeError(f"lane {l} via {ifc}: the BMC did not finish discovering the device (only {self._lanes()[l].rx_frames - before} frames seen; see ssh.jsonl)")
                mapping[l] = {"iface": ifc, "eid": eid}
        free = list(want_serial)
        for ifc in serial_ifs:                                 # serial lanes: learn the mapping by observation
            if not free: break
            before = {n: self._lanes()[n].rx_frames for n in free}
            code, eid = await setup(ifc, [])
            lane = next((n for n in free if self._lanes()[n].rx_frames > before[n]), None)
            if not (code == 0 and lane):
                # P09 deviation 11: serial lane "no discovery traffic". Was the frame not sent by the BMC, lost on the line, or counted late on the device side?
                await asyncio.sleep(3)
                late = {n: self._lanes()[n].rx_frames - before[n] for n in free}
                await self._serial_setup_diagnostics(ifc, code, before, late)
            if code == 0 and lane:
                mapping[lane] = {"iface": ifc, "eid": eid}; free.remove(lane)
        if free:
            raise RuntimeError(f"no discovery traffic seen on lane(s) {free}; mctpd could not set up the endpoint (see ssh.jsonl)")
        return mapping

    async def _serial_setup_diagnostics(self, ifc: str, code: int, before: dict, late: dict):
        """P09 deviation 11: a serial SetupEndpoint that got no answer. Facts only, nothing is changed: the interface's own counters (did the BMC send?),
        the UART and line-discipline state, kernel and mctpd messages, and the device-side frame counts right after the call and 3 s later."""
        tty = {"mctpserial0": "ttyS1", "mctpserial1": "ttyS2"}.get(ifc, "")
        cmds = {
            "sysfs": f"for f in tx_errors tx_dropped tx_packets tx_bytes rx_errors rx_dropped rx_packets; do echo $f=$(cat /sys/class/net/{ifc}/statistics/$f 2>&1); done",
            "link": f"ip -d link show {ifc} 2>&1; mctp link 2>&1 | grep -A1 {ifc}",
            "uart": f"cat /proc/tty/driver/serial 2>&1 | head -8; ps | grep -i ldattach | grep -v grep",
            "dmesg": "dmesg | grep -i 'mctp\\|serial\\|tty\\|uart' | tail -20",
            "mctpd_journal": "journalctl -u mctpd --no-pager | tail -15",
            "routes": "mctp route 2>&1; mctp neigh 2>&1; mctp addr 2>&1",
        }
        raw = {"iface": ifc, "tty_guess": tty, "setup_rc": code, "device_frames_right_after": {n: 0 for n in before}, "device_frames_3s_later": late}
        for k, c in cmds.items():
            try: raw[k] = (await self.ssh(c))[1][-1500:]
            except Exception as e: raw[k] = f"(could not read: {e})"
        self.sink({"probe": "ssh", "ref": f"ssh.jsonl:serial-diag:{ifc}", "text": f"serial setup {ifc}: no answer (rc {code}); device frames 3 s later {late}", "raw": raw,
                   "event": {"plane": "signal", "block_id": "signal/accelerator", "from": "bmc-linux", "to": "operator", "kind": "result", "status": "ok",
                             "title_plain": f"Serial interface {ifc} got no answer: facts taken (device frames 3 s later: {late})", "result": "kept in ssh.jsonl",
                             "plain": "When the BMC's introduction on a serial cable gets no answer, the bench writes down what the BMC sent and what the device received, to find where it was lost. Nothing is changed.",
                             "source": {"probe": "ssh", "ref": f"ssh.jsonl:serial-diag:{ifc}"}}})

    async def _lane_stall_diagnostics(self, lane: str, ifc: str, before: int):
        """P09 (A3): the I2C lane stall (the BMC stops after Set Endpoint ID). Take the facts that tell where the frame was lost, once per stall: the interface counters
        (a frame that never reached the bus shows as a TX error or drop, or not at all), kernel messages about the I2C controller or the MCTP interface, mctpd's journal
        lines, and the frames the device side has seen. Saved in ssh.jsonl so a series of runs can be compared. Never changes anything."""
        cmds = {
            "link_stats": f"ip -s link show {ifc} 2>&1",
            "sysfs_tx": f"for f in tx_errors tx_dropped tx_packets rx_errors rx_dropped rx_packets; do echo $f=$(cat /sys/class/net/{ifc}/statistics/$f 2>&1); done",
            "dmesg_i2c_mctp": "dmesg | grep -i 'i2c\\|mctp\\|aspeed' | tail -25",
            "mctpd_journal": "journalctl -u mctpd --no-pager | tail -15",
            "mctp_routes": "mctp route 2>&1; mctp neigh 2>&1",
        }
        raw = {}
        for k, c in cmds.items():
            try: raw[k] = (await self.ssh(c))[1][-1500:]
            except Exception as e: raw[k] = f"(could not read: {e})"
        frames = self._lanes()[lane].rx_frames - before
        self.sink({"probe": "ssh", "ref": f"ssh.jsonl:stall-diag:{lane}", "text": f"lane {lane} stall diagnostics: {frames} frames from the BMC since the set-up", "raw": {"lane": lane, "iface": ifc, "frames_since_setup": frames, **raw},
                   "event": {"plane": "signal", "block_id": "signal/accelerator", "from": "bmc-linux", "to": "operator", "kind": "result", "status": "ok",
                             "title_plain": f"Lane {lane} stalled: facts taken from the BMC's side ({frames} frames seen)", "result": "kept in ssh.jsonl",
                             "plain": "When the BMC stops half way through setting up a lane, the bench writes down the BMC's interface counters and kernel messages so the cause can be studied. Nothing is changed.",
                             "source": {"probe": "ssh", "ref": f"ssh.jsonl:stall-diag:{lane}"}}})

    # kept for older callers
    async def _wait_for_auto_lanes(self, lane_names: list[str], timeout: float = 120.0) -> dict:
        """The image's sentinel-mctp-auto unit does link up, address and SetupEndpoint. We only watch: a lane is up when the BMC
        has sent its MCTP SetEndpointID to the device on it (the device records the EID it was given). No SSH, no mctpd restart."""
        import time
        owners = {}
        for acc in ([self.accel] if getattr(self, "accel", None) else []) + list(getattr(self, "devices", {}).values()):
            for name in acc.lanes:
                owners[name] = acc
        t0 = time.monotonic(); mapping: dict = {}
        while time.monotonic() - t0 < timeout and len(mapping) < len(lane_names):
            for l in lane_names:
                acc = owners.get(l)
                eid = acc.controls[l].eid if acc else 0
                if eid and l not in mapping:
                    mapping[l] = {"iface": "set up by the BMC itself (sentinel-mctp-auto)", "eid": eid}
                    self.sink({"probe": "emulator", "ref": f"auto-lane:{l}", "text": f"BMC gave the device on {l} EID {eid}", "raw": mapping[l],
                               "event": {"plane": "signal", "block_id": "signal/accelerator", "from": "mctpd", "to": "emu-gpu", "kind": "process", "status": "ok",
                                         "title_plain": f"The BMC set up the device's endpoint on {l} by itself", "result": f"EID {eid}",
                                         "plain": "The BMC found the device and gave it an address without anyone logging in: the lane starts at boot.",
                                         "detail_eng": "sentinel-mctp-auto.service: link up, local EID 8, mctpd SetupEndpoint; seen here as the MCTP SetEndpointID the device received.",
                                         "source": {"probe": "emulator", "ref": f"auto-lane:{l}"}}})
            await asyncio.sleep(0.5)
        if len(mapping) < len(lane_names):
            raise RuntimeError(f"the BMC did not set up lane(s) {[l for l in lane_names if l not in mapping]} by itself within {int(timeout)} s (journal: sentinel-mctp-auto)")
        return mapping

    async def bring_up_serial_lanes(self, lane_names: list[str]) -> dict:
        return await self.bring_up_lanes(lane_names)

    SPDM_NAMES = {0x84: "GET_VERSION", 0x04: "VERSION", 0xE1: "GET_CAPABILITIES", 0x61: "CAPABILITIES", 0xE3: "NEGOTIATE_ALGORITHMS", 0x63: "ALGORITHMS",
                  0x81: "GET_DIGESTS", 0x01: "DIGESTS", 0x82: "GET_CERTIFICATE", 0x02: "CERTIFICATE", 0x83: "CHALLENGE", 0x03: "CHALLENGE_AUTH",
                  0xE0: "GET_MEASUREMENTS", 0x60: "MEASUREMENTS", 0x7F: "ERROR"}
    SPDM_PLAIN = {0x84: "The BMC starts the conversation: which SPDM versions do you speak?", 0xE1: "The BMC asks what the device can do.",
                  0xE3: "They agree on the cryptography to use.", 0x81: "The BMC asks for fingerprints of the device's certificates.",
                  0x82: "The BMC asks for the device's certificate chain, to check who made it.",
                  0x83: "The BMC sends a fresh random number and asks the device to sign it: only the real device can.",
                  0xE0: "The BMC asks for measurements (fingerprints) of the device's firmware.",
                  0x03: "The device signed the fresh random number.", 0x02: "The device sends its certificate chain.",
                  0x60: "The device reports measurements of its firmware, signed.", 0x7F: "The device refused or could not answer."}

    def _wire_tap(self, rec: dict):
        """Every raw frame -> wire.jsonl (always) + pcap; selected frames -> trace events with decoded fields."""
        W = self._W
        self._wire_n += 1
        raw = bytes.fromhex(rec["bytes"]); lane = rec["lane"]
        out = {"probe": "wire", "ref": f"wire.jsonl:{self._wire_n}", "text": f"{rec['dir']} {lane} {len(raw)} bytes", "raw": {**rec, "decoded_ok": None}}
        decoded = None
        try:
            decoded = W.decode_frame(raw, rec.get("kind", "serial"))
        except Exception as e:                      # garbage on the wire is data, not a crash
            out["raw"]["decode_error"] = str(e)
        if decoded and decoded.get("ok"):
            pkt = decoded["packet"]; out["raw"]["decoded_ok"] = True
            if lane in self._pcaps:
                self._pcaps[lane].write(pkt.encode(), rec["t"], rec["dir"] == "tx")
            s = decoded["summary"]; node = LANE_NODE.get(lane, lane); tx = rec["dir"] == "tx"
            key = (lane, rec["dir"], pkt.src, pkt.tag)
            reasm = self._reasm.setdefault(key[:2], W.mctp.Reassembler())
            whole = reasm.add(pkt)                                   # (src, tag, to, message) when the last piece arrives
            ev = None
            if whole:
                msg = whole[3]
                if tx and len(msg) > 6 and msg[0] & 0x7F == 1 and msg[1] & 0x80 and msg[2] & 0x3F == 2 and msg[3] == 0x0A and msg[6] == 7:
                    self._cper_n += 1                                # a CPER error report, fully reassembled
                    if self._cper_n <= self._trace_first or self._cper_n % self._trace_every == 0 or rec.get("cut"):
                        try:
                            cf = W.decode_message_cper(msg[1:])
                            hdr = {f["name"]: f["value"] for f in cf}
                            ev = {"plane": "signal", "block_id": "signal/cper-replay", "from": "emu-gpu", "to": node, "kind": "send",
                                  "title_plain": f"Error report #{self._cper_n} sent on {lane}", "status": "fail" if rec.get("cut") else "ok",
                                  "result": f"{hdr.get('cper.severity', '?')} · {hdr.get('cper.section[0].type', '?')} · {len(msg) - 10} bytes" + (" (LOST: cable cut)" if rec.get("cut") else ""),
                                  "plain": "The accelerator reports a hardware error as a standard CPER incident record; the bytes below are decoded field by field.",
                                  "detail_eng": "PLDM PlatformEventMessage, event class 0x07 (CPER), carried in 64-byte MCTP packets over MCTP-serial (DSP0253).",
                                  "bytes_hex": msg[1:].hex(), "fields": cf, "source": {"probe": "wire", "ref": out["ref"]},
                                  "correlation": {"pldm_instance": msg[1] & 0x1F, "mctp_tag": pkt.tag}}
                        except Exception as e:
                            out["raw"]["cper_decode_error"] = str(e)
                elif not tx and len(msg) >= 5 and msg[0] & 0x7F == 1 and not msg[1] & 0x80 and msg[2] & 0x3F == 2 and msg[3] == 0x0A:
                    if self._cper_n <= self._trace_first or self._cper_n % self._trace_every == 0:
                        ev = {"plane": "signal", "block_id": "signal/cper-replay", "from": node, "to": "emu-gpu", "kind": "result", "status": "ok",
                              "title_plain": f"The BMC confirmed the error report on {lane}", "result": f"PLDM completion code 0x{msg[4]:02x}",
                              "plain": "The BMC acknowledged that it received the report.", "source": {"probe": "wire", "ref": out["ref"]},
                              "correlation": {"pldm_instance": msg[1] & 0x1F, "mctp_tag": pkt.tag}}
                elif msg and msg[0] & 0x7F == 5 and len(msg) >= 3:
                    code = msg[2]; name = self.SPDM_NAMES.get(code)
                    first = (lane, tx, code) not in self._spdm_seen
                    self._spdm_seen.add((lane, tx, code))
                    if name and first:
                        asks = not tx
                        ev = {"plane": "trust", "block_id": "trust/attach-device", "from": node if asks else "emu-gpu", "to": "emu-gpu" if asks else node,
                              "kind": "send" if asks else "result", "status": "ok" if code != 0x7F else "fail",
                              "title_plain": (f"The BMC asks the device: {name}" if asks else f"The device answers: {name}"), "result": f"SPDM {name}, {len(msg) - 1} bytes",
                              "plain": self.SPDM_PLAIN.get(code, ""), "detail_eng": f"SPDM {msg[1] >> 4}.{msg[1] & 0xF} message (code 0x{code:02x}) in MCTP message type 5 on {lane}.",
                              "bytes_hex": msg.hex(), "source": {"probe": "wire", "ref": out["ref"]}, "correlation": {"mctp_tag": pkt.tag}}
                elif self._disc_n < self._trace_first:
                    self._disc_n += 1
                    ev = {"plane": "signal", "block_id": "signal/accelerator", "from": "emu-gpu" if tx else node, "to": node if tx else "emu-gpu",
                          "kind": "send" if tx else "result", "title_plain": ("Accelerator answers the BMC on " if tx else "BMC asks the accelerator on ") + lane,
                          "result": f"{len(msg)}-byte {'MCTP control' if msg[0] & 0x7F == 0 else 'PLDM'} message", "status": "ok", "source": {"probe": "wire", "ref": out["ref"]},
                          "plain": "Introductions between the BMC and the accelerator: who are you, what can you do.", "bytes_hex": rec["bytes"], "fields": decoded["fields"]}
            if rec.get("cut") and tx and pkt.som and ev is None and self._lost_shown < 3:
                self._lost_shown += 1
                ev = {"plane": "signal", "block_id": "signal/cper-replay", "from": "emu-gpu", "to": node, "kind": "send", "status": "fail",
                      "title_plain": f"Frame sent on {lane} but the cable is cut", "result": f"{len(raw)} bytes on the wire (LOST: cable cut)",
                      "plain": "The bytes left the accelerator but never reached the BMC.", "source": {"probe": "wire", "ref": out["ref"]},
                      "bytes_hex": rec["bytes"], "fields": decoded["fields"]}
            if ev: out["event"] = ev
        elif rec["dir"] == "rx":
            out["raw"]["decoded_ok"] = False
        self.sink(out)

    async def stop_spdm_devices(self):
        import os, signal
        w = self.__dict__.pop("_reset_watch", None)
        if w: w.cancel()
        for acc in list(getattr(self, "devices", {}).values()):
            acc.close()
            for lane in acc.lanes.values():
                try: lane.writer.close()
                except Exception: pass
            if acc.spdm: await acc.spdm.close()
        self.devices = {}
        for pc in getattr(self, "_pcaps", {}).values():
            try: pc.close()
            except Exception: pass      # flush the capture files: SPDM-only runs have no single accelerator that would do it
        for p in getattr(self, "_spdm_procs", []):
            try: os.killpg(p.pid, signal.SIGTERM)
            except (ProcessLookupError, PermissionError): pass
            try: p.wait(5)
            except Exception: pass
        self._spdm_procs = []

    async def stop_accelerator(self):
        await self.stop_spdm_devices()
        if getattr(self, "accel", None):
            self.accel.close()
            for lane in self.accel.lanes.values():
                try: lane.writer.close()
                except Exception: pass
            for p in getattr(self, "_pcaps", {}).values(): p.close()
            self.accel = None

    async def stop_qemu(self):
        import os
        subprocess.run([str(ROOT / "bench/qemu-local.sh"), "down"], capture_output=True, text=True, env={**os.environ, "INSTANCE": "0"})   # only the main BMC (instance 0)

    # --- P08: more emulated BMCs ---------------------------------------------------------------------------------------
    def add_satellite(self, n: int, image: str = "current"):
        """Create (not start) instance n; stories start it with start() and wait_redfish(). Kept in self.satellites so the run's end stops it."""
        from .satellite import Satellite
        self.satellites = getattr(self, "satellites", {})
        if n in self.satellites: return self.satellites[n]
        self.satellites[n] = Satellite(n, self.c, bench=self, image=image)
        return self.satellites[n]

    # --- facts for env.json --------------------------------------------------
    def env(self) -> dict:
        named = image_file(getattr(self, "image_name", "current"))
        img = (ROOT / "bench/.cache" / named).resolve() if named else (ROOT / "bench/.cache/current.mtd").resolve()
        # which QEMU actually ran: the patched OpenBMC fork when the I2C/USB lanes were requested, else Homebrew's
        binary = str(ROOT / "bench/.cache/qemu-build/out/qemu-system-arm") if getattr(self, "_lanes_env", "0") == "all" else "qemu-system-arm"
        try: qv = subprocess.run([binary, "--version"], capture_output=True, text=True).stdout.splitlines()[0] + (" (OpenBMC fork + Sentinel patches)" if getattr(self, "_lanes_env", "0") == "all" else " (Homebrew)")
        except Exception: qv = "unknown"
        out = {"image": img.name, "image_note": getattr(self, "image_name", "current") + " image", "image_sha256": hashlib.sha256(img.read_bytes()).hexdigest() if img.exists() else None,
               "qemu": qv, "bench": "local (QEMU -M ast2600-evb, TCG)", "clock_offset_s": getattr(self, "clock_offset_s", None)}
        booted = getattr(self, "_images_booted", None)          # stories that swap images (E39b) list every image they booted, in order
        if booted:
            out["images_booted"] = [{"image": f.name, "sha256": hashlib.sha256(f.read_bytes()).hexdigest()} for f in ((ROOT / "bench/.cache" / image_file(n)).resolve() for n in booted) if f.exists()]
        return out
