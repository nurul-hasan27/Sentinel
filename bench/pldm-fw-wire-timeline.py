"""pldm-fw-wire-timeline.py <serial-a.pcap> — P07h R3. Plain English: shows when the BMC asked the device to activate (ActivateFirmware) and when the device answered a GetStatus, relative to that moment."""
import sys,struct
sys.path.insert(0,'emulators')
from accelerator import mctp
def rd(path):
    b=open(path,'rb').read(); off=24; out=[]
    while off+16<=len(b):
        s,u,cl,ol=struct.unpack_from("<IIII",b,off); off+=16; out.append((s+u/1e6,b[off+16:off+cl])); off+=cl
    return out
ev=[]
for ts,raw in rd(sys.argv[1]):
    p=mctp.Packet.decode(raw)
    if not p.som or len(p.payload)<5 or p.payload[0]&0x7f!=1 or p.payload[2]&0x3f!=5: continue
    pl=p.payload; ev.append((ts,'rq' if pl[1]>>7 else 'rs',pl[3],pl[4:8].hex()))
act=[e for e in ev if e[2]==0x1a and e[1]=='rq'][0][0]
for ts,d,c,x in ev:
    if c in (0x1a,0x1b) or (c in (0x17,0x18) ): print(f"{ts-act:+8.2f}s {d} cmd=0x{c:02x} data={x}")
