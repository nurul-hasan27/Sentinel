"""Reference values end to end: device measurements → CoRIM (cocli) → signed BMC file (Python) → accepted/refused by the C++ loader.
Needs: the SPDM emulator + identities, cocli (go install, see ADR 0017) and `make cpp-build`."""
import json, subprocess, sys
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "emulators"))
from spdm import identities as I
from sentinel import corim

TOOL = ROOT / "bench/.cache/coord-build/sentinel-refvals-tool"
pytestmark = pytest.mark.skipif(not (I.available() and corim.available() and TOOL.exists()), reason="needs the SPDM emulator, cocli and the C++ tools (make cpp-build)")


@pytest.fixture(scope="module")
def genuine():
    return {i: v for i, v in I.probe("genuine").measurements.items() if i in (1, 2, 3, 4)}


@pytest.fixture(scope="module")
def bundle(genuine, tmp_path_factory):
    d = tmp_path_factory.mktemp("rv")
    c = corim.create_corim(genuine, d / "genuine.corim.cbor")
    corim.compile_refvals(c, d / "refvals.json")
    return d / "refvals.json"


def run_tool(path, pub):
    return subprocess.run([str(TOOL), str(path), pub], capture_output=True, text=True)


def test_reference_values_equal_what_the_genuine_device_reports(genuine, bundle):
    b = json.loads(bundle.read_text())
    assert {int(k): v for k, v in b["measurements"].items()} == genuine
    assert b["source"].startswith("corim:")


def test_cpp_loader_accepts_the_python_signed_bundle(bundle):
    pub = (corim.TRUST / "provisioning.pub").read_text().strip()
    r = run_tool(bundle, pub)
    assert r.returncode == 0, r.stderr
    assert "device_class sentinel-sample-accelerator" in r.stdout and "\n1 " in r.stdout


def test_cpp_loader_refuses_wrong_key_and_edited_values(bundle, tmp_path):
    pub = (corim.TRUST / "provisioning.pub").read_text().strip()
    other = "00" * 32
    assert run_tool(bundle, other).returncode == 1
    text = bundle.read_text()
    edited = tmp_path / "edited.json"
    edited.write_text(text.replace('"1": "', '"1": "ff', 1).replace('"1": "ff' + text.split('"1": "')[1][:2], '"1": "' + text.split('"1": "')[1][:2], 0))
    d = json.loads(text); d["measurements"]["1"] = "ff" * 64; edited.write_text(json.dumps(d))
    r = run_tool(edited, pub)
    assert r.returncode == 1 and "signature" in r.stderr


def test_a_corim_signed_by_someone_else_is_not_compiled(genuine, tmp_path, monkeypatch):
    c = corim.create_corim(genuine, tmp_path / "x.cbor")
    other = tmp_path / "other"; other.mkdir()
    monkeypatch.setattr(corim, "TRUST", other)         # a different issuer key
    corim.init_keys()
    with pytest.raises(RuntimeError):
        corim.compile_refvals(c, tmp_path / "out.json")
