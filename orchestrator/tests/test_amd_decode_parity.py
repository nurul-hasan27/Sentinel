"""The C++ AMD decoder (the BMC plugin's logic) must give exactly the same values as our Python decoder on every sample
record, so what the Redfish entry shows equals what the console decoded from the same bytes."""
import json, subprocess, sys
from pathlib import Path
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "emulators"))
from accelerator import cper

ROOT = Path(__file__).resolve().parents[2]
TOOL = ROOT / "bench/.cache/daemons-build/sentinel-cper-amd/sentinel-amd-decode"
pytestmark = pytest.mark.skipif(not TOOL.exists(), reason="build the C++ decoder first: make cpp-build")

MAP = {"firmware_id": "FirmwareId", "aca_status": "AcaStatus", "status.valid": "StatusValid", "status.uncorrected": "StatusUncorrected",
       "address": "Address", "ipid": "Ipid", "syndrome": "Syndrome"}


@pytest.mark.parametrize("name", ["hbm_uncorrectable", "cache_corrected"])
@pytest.mark.parametrize("seq", [0, 7, 123456])
def test_cpp_equals_python_on_amd_records(name, seq, tmp_path):
    rec = cper.build_record(name, seq=seq)
    f = tmp_path / "r.cper"; f.write_bytes(rec)
    out = json.loads(subprocess.run([str(TOOL), str(f)], capture_output=True, text=True, check=True).stdout)
    py = {x.name: x.value for x in cper.decode_record(rec)}
    s = out["Sections"][0]
    for pk, ck in MAP.items():
        assert s[ck] == py[f"section[0].{pk}"], (pk, s[ck], py[f"section[0].{pk}"])
    assert s["SectionType"] == py["section[0].type"]


def test_pcie_record_has_no_amd_section(tmp_path):
    f = tmp_path / "p.cper"; f.write_bytes(cper.build_record("pcie_aer"))
    out = json.loads(subprocess.run([str(TOOL), str(f)], capture_output=True, text=True, check=True).stdout)
    assert out["Sections"] == []


def test_garbage_is_rejected_with_exit_code_1(tmp_path):
    f = tmp_path / "g.cper"; f.write_bytes(b"not a cper record" * 20)
    r = subprocess.run([str(TOOL), str(f)], capture_output=True, text=True)
    assert r.returncode == 1 and "not a CPER" in r.stderr
