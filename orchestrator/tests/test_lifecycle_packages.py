"""test_lifecycle_packages.py — the update packages built for the emulated accelerator (header format, forms, rollback package). Docs: docs/adr/0028-device-side-firmware-and-banks.md."""
import sys, pytest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "emulators"))
from sentinel.lifecycle import packages as P
from accelerator import banks

pytestmark = pytest.mark.skipif(not P.TOOL.exists(), reason="pldm tools not cloned")


def test_good_package_carries_a_valid_image_and_the_header_uuid():
    p = P.make("1.1.0")
    assert p.data[:16] == bytes.fromhex("F018878CCB7D49439800A02F059ACA02")      # format revision 1: the only one the agent's legacy decoder accepts
    assert p.image in p.data and banks.parse_image(p.image)["version"] == "1.1.0" and P.DEVICE_UUID in p.data


def test_forms_differ_as_intended():
    good, bad, corrupt, staged = P.make("1.1.0"), P.make("1.1.0", "bad-firmware"), P.make("1.1.0", "corrupt"), P.make("1.1.0", staged=True)
    assert banks.parse_image(good.image)["meas_xor"] == 0x11 and banks.parse_image(bad.image)["meas_xor"] == 0x5A
    assert banks.parse_image(corrupt.image) is None and len(corrupt.image) == len(good.image)
    assert banks.parse_image(staged.image)["needs_reset"] and not banks.parse_image(good.image)["needs_reset"]
    assert len({good.sha256, bad.sha256, corrupt.sha256, staged.sha256}) == 4


def test_rollback_package_is_older_and_forced():
    old = P.make("1.0.0", force=True)
    assert old.meta["force"] and banks.parse_image(old.image)["meas_xor"] == 0
