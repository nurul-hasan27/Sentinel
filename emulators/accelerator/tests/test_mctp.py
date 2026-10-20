"""Framing tests. Oracle: pymctp (independent library) for the FCS, and hand-computed kernel semantics for
escaping (kernel mctp-serial.c: escape 0x7E/0x7D as 0x7D, c & ~0x20)."""
import pytest, scapy.all as sc
from pymctp.layers.mctp.transport import UartTransportPacket
from accelerator import mctp as M

def test_fcs_matches_pymctp_oracle():
    for data in (bytes.fromhex("010809c8"), bytes(range(1, 40)), b"\x01\x02\x03"):
        ref = bytes(UartTransportPacket(protocol_rev=1, byte_count=len(data), load=sc.Raw(data)))
        # ref layout: 7e 01 len data fcs(2) 7e (no escaping in pymctp, so use data without 7e/7d)
        assert M.encode_frame(data) == ref

def test_escaping_like_kernel():
    f = M.encode_frame(bytes([0x01, 0x7E, 0x7D, 0x10]))
    assert f[3:3 + 6] == bytes([0x01, 0x7D, 0x5E, 0x7D, 0x5D, 0x10])   # 7e->7d 5e, 7d->7d 5d
    assert f[0] == 0x7E and f[-1] == 0x7E and f[2] == 4              # length counts UNescaped bytes

@pytest.mark.parametrize("data", [b"\x01\x08\x09\xc8", bytes([0x7E, 0x7D, 0x7E, 0x00]), bytes(range(68))[:68]])
def test_roundtrip(data):
    d = M.FrameDecoder()
    assert d.feed(M.encode_frame(data)) == [data] and d.errors == 0

def test_decoder_byte_at_a_time_and_resync_after_garbage():
    f = M.encode_frame(b"\x01\x02\x03\x04")
    d = M.FrameDecoder(); got = []
    for b in b"\x00\x55" + f + b"\x7e\x7e" + f:
        got += d.feed(bytes([b]))
    assert got == [b"\x01\x02\x03\x04"] * 2

def test_bad_fcs_counted_and_dropped():
    f = bytearray(M.encode_frame(b"\x01\x02\x03\x04")); f[-2] ^= 0xFF
    d = M.FrameDecoder()
    assert d.feed(bytes(f)) == [] and d.errors == 1

def test_header_roundtrip_and_fragmentation():
    msg = bytes(range(200))
    pkts = M.fragment(8, 9, 3, True, msg)
    assert [p.som for p in pkts] == [True, False, False, False] and pkts[-1].eom and len(pkts) == 4
    assert [p.seq for p in pkts] == [0, 1, 2, 3]
    r = M.Reassembler(); out = None
    for p in pkts:
        out = r.add(M.Packet.decode(p.encode())) or out
    assert out == (9, 3, True, msg)

def test_reassembly_drops_lost_fragment():
    pkts = M.fragment(8, 9, 1, True, bytes(150))
    r = M.Reassembler()
    assert r.add(pkts[0]) is None and r.add(pkts[2]) is None and r.dropped == 1


def test_control_responder_set_get_eid_types():
    c = M.ControlResponder()
    r = c.handle(bytes([0x00, 0x80 | 3, M.CTRL_SET_EID, 0x00, 0x0A]))      # Set Endpoint ID 10
    assert r == bytes([0x00, 3, 0x01, 0x00, 0x00, 0x0A, 0x00]) and c.eid == 10
    assert c.handle(bytes([0x00, 0x80 | 4, M.CTRL_GET_EID])) == bytes([0x00, 4, 0x02, 0x00, 0x0A, 0x00, 0x00])
    t = c.handle(bytes([0x00, 0x80 | 5, M.CTRL_GET_MSG_TYPES]))
    assert t[-3:] == bytes([0x02, 0x00, 0x01])                               # control + PLDM
    assert c.handle(bytes([0x00, 0x80 | 6, 0x7F]))[-1] == 0x05               # unknown -> unsupported
    assert c.handle(bytes([0x00, 0x00 | 6, 0x02])) is None                   # responses are ignored
    assert c.seen == [1, 2, 5, 0x7F]


def test_each_lane_has_its_own_uuid():
    import asyncio
    from accelerator.device import Accelerator
    acc = Accelerator(9, 8, lambda r: None)
    class P:
        r = None
        def write(self, d): pass
    async def go():
        from accelerator.device import Lane
        for n in ("a", "b"): acc.add_lane(Lane(n, asyncio.StreamReader(), P(), lambda r: None))
        assert acc.controls["a"].uuid != acc.controls["b"].uuid and len(acc.controls["a"].uuid) == 16
        acc.close()
    asyncio.run(go())
