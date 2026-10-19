import json, os, shutil, subprocess, pytest
from accelerator import cper

@pytest.mark.parametrize("name", cper.RECORDS)
def test_sizes_and_roundtrip(name):
    b = cper.build_record(name)
    assert b[:4] == b"CPER" and int.from_bytes(b[20:24], "little") == len(b)
    fields = {f.name: f for f in cper.decode_record(b)}
    assert fields["section_count"].value == 1 and fields["signature"].byte_range == (0, 3)
    assert fields["section[0].offset"].value == cper.HDR_LEN + cper.DESC_LEN
    assert len(b) == 128 + 72 + (272 if name != "pcie_aer" else 208)

def test_hbm_fields_have_expected_values_and_ranges():
    b = cper.build_record("hbm_uncorrectable", seq=7)
    f = {x.name: x for x in cper.decode_record(b)}
    assert f["severity"].value == "fatal" and f["notification_type"].value == "MCE" and f["record_id"].value == 7
    assert f["section[0].type"].value == "AMD GPU non-standard error"
    assert f["section[0].status.valid"].value is True and f["section[0].status.uncorrected"].value is True
    assert f["section[0].address"].value == "0x11f400000"
    a, z = f["section[0].aca_status"].byte_range
    assert int.from_bytes(b[a:z + 1], "little") >> 61 & 1 == 1          # the decoded range really holds the bits

def test_corrected_is_not_uncorrected():
    f = {x.name: x for x in cper.decode_record(cper.build_record("cache_corrected"))}
    assert f["severity"].value == "corrected" and f["section[0].status.uncorrected"].value is False

def test_bad_signature():
    with pytest.raises(ValueError):
        cper.decode_record(b"XXXX" + bytes(200))

LIBCPER = os.environ.get("LIBCPER_CONVERT")
needs_oracle = pytest.mark.skipif(not LIBCPER or not os.path.exists(LIBCPER), reason="run bench/build-libcper.sh (upstream libcper oracle)")

def convert(name, tmp_path):
    p = tmp_path / "r.cper"; p.write_bytes(cper.build_record(name, ts=(2026, 10, 20, 12, 0, 0)))
    r = subprocess.run([LIBCPER, "to-json", str(p)], capture_output=True, text=True, check=True)
    return json.loads(r.stdout), r.stderr

@needs_oracle
@pytest.mark.parametrize("name,sev", [("hbm_uncorrectable", "Fatal"), ("pcie_aer", "Recoverable"), ("cache_corrected", "Corrected")])
def test_libcper_agrees_on_header(name, sev, tmp_path):
    j, _ = convert(name, tmp_path)
    h = j["header"]
    assert h["sectionCount"] == 1 and h["severity"]["name"] == sev and h["timestamp"].startswith("2026-10-20T12:00:00")
    assert h["recordLength"] == len(cper.build_record(name))
    assert j["sectionDescriptors"][0]["sectionLength"] == (208 if name == "pcie_aer" else 272)

@needs_oracle
def test_libcper_agrees_on_pcie_fields(tmp_path):
    j, _ = convert("pcie_aer", tmp_path)
    p = j["sections"][0]["Pcie"]
    ours = {f.name: f.value for f in cper.decode_record(cper.build_record("pcie_aer"))}
    assert p["deviceID"]["vendorID_Hex"].lower() == ours["section[0].pcie_vendor_id"]
    assert p["deviceID"]["deviceID_Hex"].lower() == ours["section[0].pcie_device_id"]
    assert p["commandStatus"]["statusRegister"] == 16

@needs_oracle
def test_libcper_has_no_amd_decoder_yet(tmp_path):
    """Documents the upstream gap this project fills: libcper reports the AMD section as unknown."""
    j, err = convert("hbm_uncorrectable", tmp_path)
    assert "Unknown section type" in err and "Unknown" in j["sections"][0]
