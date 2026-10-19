"""Cross-check: our reading of MCTP/PLDM header fields vs Wireshark's (tshark). Scope (honest): tshark has no
MCTP-serial framing and no CPER-class decode, so the check covers MCTP and PLDM headers only."""
import shutil, subprocess, pytest
from accelerator import cper, mctp, pldm, wire

pytestmark = pytest.mark.skipif(not shutil.which("tshark"), reason="tshark not installed (brew install wireshark)")

def make_traffic():
    """>= 20 packets: discovery requests/responses and fragmented CPER events. Returns (packet, t, msg_header_or_None):
    msg_header is set on the LAST fragment of each message (tshark reports PLDM fields when it has reassembled)."""
    out = []
    t = 1.0
    msgs = [(9, 8, True, 1, pldm.mctp_msg(pldm.request(i, 0, c))) for i, c in enumerate([0x02, 0x04, 0x05, 0x03])]
    msgs += [(8, 9, False, 1, pldm.mctp_msg(pldm.Terminus().handle(pldm.request(1, 0, 0x02))))]
    for rec in cper.RECORDS:
        msgs.append((8, 9, True, 3, pldm.mctp_msg(pldm.platform_event_request(7, 0x20, cper.build_record(rec)))))
    for dest, src, to, tag, m in msgs:
        h = pldm.Header.decode(m[1:4])
        frags = mctp.fragment(dest, src, tag, to, m)
        for i, p in enumerate(frags):
            out.append((p, t, h if i == len(frags) - 1 else None)); t += 0.01
    return out


def test_tshark_agrees_on_mctp_and_pldm_headers(tmp_path):
    pkts = make_traffic()
    assert len(pkts) >= 20
    pc = tmp_path / "t.pcap"; w = wire.PcapWriter(pc)
    for p, t, _ in pkts: w.write(p.encode(), t, True)
    w.close()
    out = subprocess.run(["tshark", "-r", str(pc), "-T", "fields", "-E", "separator=|", "-e", "mctp.src", "-e", "mctp.dst", "-e", "mctp.seq",
                          "-e", "mctp.tag.value", "-e", "mctp.flags.som", "-e", "mctp.flags.eom", "-e", "pldm.type", "-e", "pldm.instanceID",
                          "-e", "pldm.direction"],
                         capture_output=True, text=True, check=True).stdout.splitlines()
    assert len(out) == len(pkts)
    compared_pldm = 0
    for (p, _, h), line in zip(pkts, out):
        src, dst, seq, tag, som, eom, ptype, inst, direction = (line.split("|") + [""] * 9)[:9]
        assert int(src, 0) == p.src and int(dst, 0) == p.dest and int(seq, 0) == p.seq and int(tag, 0) == p.tag
        assert (som in ("1", "True")) == p.som and (eom in ("1", "True")) == p.eom
        if h is not None:                                # reassembled message: PLDM header fields must agree
            assert int(ptype, 0) == h.pldm_type and int(inst, 0) == h.instance
            compared_pldm += 1
    assert compared_pldm == 8                            # every message's PLDM header was cross-checked


def test_tshark_does_not_decode_cper_class_so_our_decoder_owns_it(tmp_path):
    """Documents the verified limit: tshark flags PLDM event class 0x07 as invalid; the CPER payload is decoded by us
    (and by libcper, see test_cper.py)."""
    p = tmp_path / "c.pcap"; w = wire.PcapWriter(p)
    for i, pk in enumerate(mctp.fragment(8, 9, 3, True, pldm.mctp_msg(pldm.platform_event_request(7, 0x20, cper.build_record("pcie_aer"))))):
        w.write(pk.encode(), 1 + i * 0.01, True)
    w.close()
    info = subprocess.run(["tshark", "-r", str(p), "-T", "fields", "-e", "_ws.col.info"], capture_output=True, text=True).stdout
    assert "Invalid platform message type" in info


def test_our_decoder_reads_serial_frame_with_ranges():
    p = mctp.fragment(8, 9, 3, True, pldm.mctp_msg(pldm.platform_event_request(7, 0x20, cper.build_record("hbm_uncorrectable"))))[0]
    raw = mctp.encode_frame(p.encode())
    d = wire.decode_frame(raw)
    f = {x["name"]: x for x in d["fields"]}
    assert f["serial.fcs_ok"]["value"] is True and f["mctp.src_eid"]["value"] == 9 and f["pldm.command"]["value"] == "0x0a"
    assert f["mctp.src_eid"]["byte_range"] == [6, 6] or raw[f["mctp.src_eid"]["byte_range"][0]] == 9
