#!/usr/bin/env python3
"""crosscheck-pcaps.py — compare tshark's reading of the CAPTURED lane traffic with ours (MCTP header fields per packet).
Plain English: every run writes a capture of the packets that crossed each lane (including the BMC's own requests from
mctpd and pldmd). tshark independently reads those captures; we confirm both readings agree packet by packet.
Scope: MCTP headers only (tshark cannot decode MCTP-serial framing or CPER). Usage: crosscheck-pcaps.py <dir-or-pcap>..."""
import struct, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "emulators"))
from accelerator import mctp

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
    sys.exit(1 if badtot else 0)
