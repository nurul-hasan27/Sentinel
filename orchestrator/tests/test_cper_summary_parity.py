"""What the BMC's Coordinator sees for a report (C++ summary of the raw bytes) must agree with our Python decoder."""
import hashlib, json, subprocess, sys
from pathlib import Path
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "emulators"))
from accelerator import cper

TOOL = Path(__file__).resolve().parents[2] / "bench/.cache/daemons-build/sentinel-coordinator/sentinel-cper-summary"
pytestmark = pytest.mark.skipif(not TOOL.exists(), reason="build the C++ code first: make cpp-build")


@pytest.mark.parametrize("name,sev,sec,note", [("hbm_uncorrectable", "fatal", "AMD GPU non-standard error", "MCE"),
                                              ("pcie_aer", "recoverable", "PCI Express error", "MCE"),
                                              ("cache_corrected", "corrected", "AMD GPU non-standard error", "CMC")])
def test_summary_matches_python(name, sev, sec, note, tmp_path):
    rec = cper.build_record(name, seq=42)
    f = tmp_path / "r.cper"; f.write_bytes(rec)
    s = json.loads(subprocess.run([str(TOOL), str(f)], capture_output=True, text=True, check=True).stdout)
    py = {x.name: x.value for x in cper.decode_record(rec)}
    assert (s["severity"], s["section_type"], s["notification"], s["record_id"]) == (sev, sec, note, 42)
    assert s["raw_sha256"] == hashlib.sha256(rec).hexdigest() and s["raw_bytes"] == len(rec)
    assert s["severity"] == {"fatal": "fatal", "corrected": "corrected", "non-fatal uncorrected": "recoverable"}[py["severity"]]
    assert ("fields" in s) == (sec.startswith("AMD"))
    if "fields" in s:
        assert s["fields"]["Address"] == py["section[0].address"]


def test_malformed_input_is_refused(tmp_path):
    f = tmp_path / "x"; f.write_bytes(b"CPER" + bytes(300))        # signature ok, descriptors say 0 sections: allowed
    assert subprocess.run([str(TOOL), str(f)], capture_output=True).returncode == 0
    g = tmp_path / "y"; g.write_bytes(b"junk")
    assert subprocess.run([str(TOOL), str(g)], capture_output=True).returncode == 1
