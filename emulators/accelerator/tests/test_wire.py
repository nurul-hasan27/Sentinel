"""The byte ranges we show next to decoded fields must point at the right bytes."""
from accelerator import cper, mctp, pldm, wire

def test_cper_field_ranges_point_at_the_right_bytes():
    rec = cper.build_record("hbm_uncorrectable", seq=5)
    msg = pldm.platform_event_request(3, 0x20, rec)                 # PLDM message (no MCTP type byte), as shown in the console
    fields = {f["name"]: f for f in wire.decode_message_cper(msg)}
    def raw(name):
        a, z = fields[name]["byte_range"]; return msg[a:z + 1]
    assert raw("cper.signature") == b"CPER"
    assert raw("pldm.event_class") == bytes([0x07])
    assert raw("pldm.cper_format_type") == bytes([0])
    assert int.from_bytes(raw("pldm.cper_length"), "little") == len(rec)
    assert int.from_bytes(raw("cper.record_id"), "little") == 5
    assert int.from_bytes(raw("cper.section[0].aca_status"), "little") >> 61 & 1 == 1       # the UC bit really is in those bytes
    assert raw("cper.section[0].firmware_id").rstrip(b"\0") == b"SIM-ACCEL-FW-1.0"
