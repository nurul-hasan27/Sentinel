#!/usr/bin/env python3
"""crosscheck-pcaps.py — compare tshark's reading of the CAPTURED lane traffic with ours (MCTP header fields per packet).
Plain English: every run writes a capture of the packets that crossed each lane (including the BMC's own requests from
mctpd and pldmd). tshark independently reads those captures; we confirm both readings agree packet by packet.
Scope: MCTP headers per packet; and (P07) the PLDM header of every reassembled message: direction, instance id and PLDM type, including type 5
(firmware update; tshark does not decode its commands, only the header). tshark cannot decode MCTP-serial framing or CPER. Usage: crosscheck-pcaps.py <dir-or-pcap>..."""
import struct, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "emulators"))
from accelerator import mctp, pldm

def read_pcap(path):
    b = Path(path).read_bytes(); off = 24; out = []
    while off + 16 <= len(b):
        sec, usec, cl, ol = struct.unpack_from("<IIII", b, off); off += 16
        out.append(b[off + 16: off + cl]); off += cl           # strip the 16-byte Linux cooked header
    return out

def check(path):
    pk = [mctp.Packet.decode(p) for p in read_pcap(path)]
    t = subprocess.run(["tshark", "-r", str(path), "-T", "fields", "-E", "separator=|", "-e", "mctp.src", "-e", "mctp.dst", "-e", "mctp.seq",
                        "-e", "mctp.tag.value", "-e", "mctp.flags.som", "-e", "mctp.flags.eom", "-e", "mctp.tag.to"],
                       capture_output=True, text=True, check=True).stdout.splitlines()
    bad = 0
    if len(t) != len(pk): return len(pk), len(pk), f"packet count differs (ours {len(pk)}, tshark {len(t)})"
    for p, line in zip(pk, t):
        s, d, q, tag, som, eom, to = (line.split("|") + [""] * 7)[:7]
        ok = (int(s, 0), int(d, 0), int(q, 0), int(tag, 0)) == (p.src, p.dest, p.seq, p.tag) and (som in ("1", "True")) == p.som and (eom in ("1", "True")) == p.eom
        bad += 0 if ok else 1
    return len(pk), bad, ""

def pldm_ours(path):
    """PLDM messages as we reassemble them from the captured packets: (frame number of the last packet, is request, instance id, PLDM type)."""
    re, out = {}, []
    for n, raw in enumerate(read_pcap(path), 1):
        p = mctp.Packet.decode(raw)
        done = re.setdefault((p.src, p.dest), mctp.Reassembler()).add(p)
        if done:
            _src, _tag, _to, msg = done
            if msg and msg[0] & 0x7F == mctp.MSG_PLDM and len(msg) >= 4:
                h = pldm.Header.decode(msg[1:]); out.append((n, h.request, h.instance, h.pldm_type))
    return out

def pldm_tshark(path):
    t = subprocess.run(["tshark", "-r", str(path), "-Y", "pldm", "-T", "fields", "-e", "frame.number", "-e", "pldm.direction", "-e", "pldm.instanceID", "-e", "pldm.type"],
                       capture_output=True, text=True, check=True).stdout.splitlines()
    out = []
    for line in t:
        f, d, i, ty = (line.split("\t") + ["", "", "", ""])[:4]
        out.append((int(f), d == "2", int(i), int(ty, 0)))
    return out

def check_pldm(path):
    a, b = pldm_ours(path), pldm_tshark(path)
    if len(a) != len(b): return len(a), len(a), f"PLDM message count differs (ours {len(a)}, tshark {len(b)})", 0
    bad = sum(1 for x, y in zip(a, b) if x != y)
    return len(a), bad, "", sum(1 for x in a if x[3] == 5)

if __name__ == "__main__":
    files = []
    for a in sys.argv[1:]:
        p = Path(a); files += sorted(p.rglob("*.pcap")) if p.is_dir() else [p]
    tot = badtot = 0
    for f in files:
        n, bad, note = check(f); tot += n; badtot += bad
        if n == 0: badtot += 1; note = (note + "; " if note else "") + "EMPTY capture (a lost or unflushed file counts as a failure)"
        print(f"{f}: {n} packets, {n - bad} agree{(' — ' + note) if note else ''}")
    print(f"TOTAL {tot} packets from {len(files)} captures: tshark and our decoder agree on {tot - badtot}; disagree on {badtot}")
    mt = mb = m5 = 0
    for f in files:
        n, bad, note, t5 = check_pldm(f); mt += n; mb += bad; m5 += t5
        if bad or note: print(f"{f}: PLDM {n} messages, {n - bad} agree {note}")
    print(f"PLDM headers: {mt} reassembled messages ({m5} of type 5, firmware update): tshark and our decoder agree on {mt - mb}; disagree on {mb}")
    badtot += mb
    sys.exit(1 if badtot else 0)
