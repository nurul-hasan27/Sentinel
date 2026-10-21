"""refvals.py — known-good firmware fingerprints for each firmware version of the emulated accelerator.
Plain English: when a new firmware is released, the device maker publishes a signed list of what it should measure as. This
makes those lists for the test versions: it asks the pretend device (running that firmware) what it measures, builds the signed
CoRIM, and compiles it into the small signed file the BMC reads. Test keys only; emulated, not real hardware."""
from __future__ import annotations
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT / "emulators") not in sys.path:
    sys.path.insert(0, str(ROOT / "emulators"))
from sentinel import corim
from spdm import identities
from sentinel.lifecycle.packages import GOOD_XOR


DIGEST_BLOCKS = (1, 2, 3, 4)


def measure(meas_xor: int) -> dict[int, str]:
    r = identities.probe("genuine", meas_xor=meas_xor or None)
    if not r.measurements_ok or not r.measurements:
        raise RuntimeError(f"could not measure the pretend device (xor {meas_xor:#x}): {r.error or 'no measurements'}")
    return {i: v for i, v in r.measurements.items() if i in DIGEST_BLOCKS and len(v) == 128}      # the four SHA-512 firmware digests, as in P04


def build(version: str, out_dir: Path, meas_xor: int | None = None) -> Path:
    """Writes <out_dir>/refvals-<version>.json (signed, BMC format) and returns its path."""
    out_dir = Path(out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    xor = GOOD_XOR[version] if meas_xor is None else meas_xor
    cbor = out_dir / f"corim-{version}.cbor"
    corim.create_corim(measure(xor), cbor, corim_id=f"sentinel-accelerator-{version}")
    out = out_dir / f"refvals-{version}.json"
    corim.compile_refvals(cbor, out, firmware_version=version)
    return out


if __name__ == "__main__":
    d = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "bench/.cache/p07/refvals"
    for v in ("1.0.0", "1.1.0"):
        print(build(v, d))
