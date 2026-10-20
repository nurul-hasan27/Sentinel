"""wire.py — the wire probe: raw bytes on a lane -> named fields with byte ranges, and a pcap for tshark.
Plain English: every byte that crosses a cable is recorded, then explained ("these 2 bytes are the sender
address"). The same bytes are written to a capture file so Wireshark/tshark can independently confirm our reading.
Emulated lanes only. See docs/phases/P02-signal-lanes/PLAN.md task 4."""
from __future__ import annotations
import struct
from . import cper, mctp, pldm

PCAP_LINKTYPE_LINUX_SLL = 113
ETH_P_MCTP = 0x00FA


def decode_frame(raw: bytes, lane_kind: str = "serial") -> dict:
    """Decode one lane frame (serial frame or bare MCTP packet) to a trace-event-ready dict.
    byte_range values are offsets into `raw` (what was really on the wire)."""
    fields: list[dict] = []
    base = 0
    pkt_bytes = raw
    if lane_kind == "serial":
        dec = mctp.FrameDecoder(); got = dec.feed(raw)
        fields += [{"name": "serial.flag_start", "value": "0x7e", "byte_range": [0, 0]},
                   {"name": "serial.revision", "value": raw[1], "byte_range": [1, 1]},
                   {"name": "serial.length", "value": raw[2], "byte_range": [2, 2]},
                   {"name": "serial.fcs", "value": f"0x{raw[-3]:02x}{raw[-2]:02x}", "byte_range": [len(raw) - 3, len(raw) - 2]},
                   {"name": "serial.fcs_ok", "value": bool(got), "byte_range": [len(raw) - 3, len(raw) - 2]},
                   {"name": "serial.flag_end", "value": "0x7e", "byte_range": [len(raw) - 1, len(raw) - 1]}]
        if not got:
            return {"ok": False, "fields": fields, "problem": "bad frame or checksum"}
        pkt_bytes = got[0]; base = 3        # approximate offset of the payload start (escapes shift later bytes)
    p = mctp.Packet.decode(pkt_bytes)
    fields += [{"name": "mctp.dest_eid", "value": p.dest, "byte_range": [base + 1, base + 1]},
               {"name": "mctp.src_eid", "value": p.src, "byte_range": [base + 2, base + 2]},
               {"name": "mctp.som", "value": p.som, "byte_range": [base + 3, base + 3]},
               {"name": "mctp.eom", "value": p.eom, "byte_range": [base + 3, base + 3]},
               {"name": "mctp.seq", "value": p.seq, "byte_range": [base + 3, base + 3]},
               {"name": "mctp.tag_owner", "value": p.to, "byte_range": [base + 3, base + 3]},
               {"name": "mctp.tag", "value": p.tag, "byte_range": [base + 3, base + 3]}]
    summary = {"title": "MCTP packet", "plain": f"A {len(p.payload)}-byte piece of a message from endpoint {p.src} to endpoint {p.dest}.",
               "frag": "single" if p.som and p.eom else ("first" if p.som else ("last" if p.eom else "middle"))}
    if p.som and p.payload:
        body = p.payload; o = base + 4
        fields.append({"name": "mctp.msg_type", "value": f"0x{body[0] & 0x7f:02x}", "byte_range": [o, o]})
        if body[0] & 0x7F == mctp.MSG_PLDM and len(body) >= 4:
            h = pldm.Header.decode(body[1:4])
            fields += [{"name": "pldm.request", "value": h.request, "byte_range": [o + 1, o + 1]},
                       {"name": "pldm.instance", "value": h.instance, "byte_range": [o + 1, o + 1]},
                       {"name": "pldm.type", "value": h.pldm_type, "byte_range": [o + 2, o + 2]},
                       {"name": "pldm.command", "value": f"0x{h.command:02x}", "byte_range": [o + 3, o + 3]}]
            summary["pldm"] = {"request": h.request, "type": h.pldm_type, "command": h.command, "instance": h.instance}
            if h.request and h.pldm_type == 2 and h.command == 0x0A and len(body) >= 7:
                fields.append({"name": "pldm.event_class", "value": f"0x{body[6]:02x}", "byte_range": [o + 6, o + 6]})
                summary["title"] = "PLDM event message (CPER) — first piece"
                summary["plain"] = "The accelerator is reporting a hardware error (a CPER incident record) to the BMC."
    return {"ok": True, "fields": fields, "summary": summary, "packet": p}


def decode_message_cper(message: bytes) -> list[dict]:
    """Decode a fully reassembled PLDM CPER event message (after the MCTP type byte) into CPER fields."""
    ev = pldm.decode_platform_event_request(message)
    # offsets are into `message` (PLDM header 0-2, event header 3-5, CPER event: version 6, format type 7, length 8-9, CPER from 10)
    out = [{"name": "pldm.event_class", "value": f"0x{message[5]:02x} (CPER)", "byte_range": [5, 5]},
           {"name": "pldm.cper_format_type", "value": ev["cper_format_type"], "byte_range": [7, 7]},
           {"name": "pldm.cper_length", "value": ev["cper_length"], "byte_range": [8, 9]}]
    for f in cper.decode_record(ev["cper"]):
        out.append({"name": f"cper.{f.name}", "value": f.value, "byte_range": [10 + f.byte_range[0], 10 + f.byte_range[1]]})
    return out


class PcapWriter:
    """Classic pcap, LINKTYPE_LINUX_SLL: MCTP packets with ltype 0x00FA, which Wireshark's MCTP dissector claims."""
    def __init__(self, path):
        self.f = open(path, "wb")
        self.f.write(struct.pack("<IHHiIII", 0xA1B2C3D4, 2, 4, 0, 0, 65535, PCAP_LINKTYPE_LINUX_SLL))

    def write(self, mctp_packet: bytes, t: float, outgoing: bool):
        sll = struct.pack(">HHH8sH", 4 if outgoing else 0, 0xFFFF if False else 0, 0, bytes(8), ETH_P_MCTP)
        data = sll + mctp_packet
        sec = int(t); usec = int((t - sec) * 1_000_000)
        self.f.write(struct.pack("<IIII", sec, usec, len(data), len(data)) + data)

    def close(self): self.f.close()
