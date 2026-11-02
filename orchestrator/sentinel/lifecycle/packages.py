"""packages.py — build PLDM firmware-update packages for the emulated accelerator.
Plain English: makes the "firmware file" the BMC sends to the device: a good new version, a version that must be staged
(needs a device reset), a damaged one, a good-looking one whose firmware measures wrongly, and an old one for rollback.
Package header format 1 (DSP0267 1.0.0): the update agent in the image reads packages through libpldm's legacy decoder, which accepts only that format revision (found in P07).
Uses pldm's own package tool (tools/fw-update/pldm_fwup_pkg_creator.py, Apache-2.0) so the packages are valid DSP0267.
Docs: docs/adr/0028-device-side-firmware-and-banks.md. Test firmware only; emulated, not real hardware."""
from __future__ import annotations
import hashlib, json, subprocess, sys, tempfile
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
TOOL = ROOT / "bench/.cache/pldm-src/tools/fw-update/pldm_fwup_pkg_creator.py"
DEVICE_UUID = hashlib.sha256(b"sentinel-accelerator-uuid").digest()[:16]
METHOD = {"automatic": 0, "self-contained": 1, "medium-reset": 2}
GOOD_XOR = {"1.0.0": 0x00, "1.1.0": 0x11, "1.2.0": 0x12}          # what each good version makes the device's measurements look like
BAD_XOR = 0x5A                                                   # "tampered" firmware: same measurement change as the P04 tampered-fw identity


@dataclass
class Package:
    form: str
    version: str
    data: bytes                                   # the PLDM package file
    image: bytes                                  # the component image inside it
    meta: dict = field(default_factory=dict)
    @property
    def sha256(self) -> str: return hashlib.sha256(self.data).hexdigest()


def stamp_of(version: str) -> int:
    from accelerator.banks import stamp_of as s
    return s(version)


def _emulators_on_path():
    p = str(ROOT / "emulators")
    if p not in sys.path: sys.path.insert(0, p)


def make(version: str = "1.1.0", form: str = "good", staged: bool = False, force: bool = False, python: str | None = None, payload_kib: int = 16, method: str | None = None) -> Package:
    """form: good | corrupt (image fails its own integrity check) | bad-firmware (valid, but measures wrongly) | hangs (valid and attests, then stops responding 5 s after it starts) | bad-package-crc is not offered:
    the BMC's own parser already rejects those (P06 E18).  staged=True builds an image that needs a device reset and asks for that method."""
    _emulators_on_path()
    from accelerator import banks
    xor = BAD_XOR if form == "bad-firmware" else GOOD_XOR.get(version, 0x20)
    img = banks.build_image(version, meas_xor=xor, payload_size=payload_kib * 1024, needs_reset=staged, hangs=(form == "hangs"))
    if form == "corrupt":
        b = bytearray(img); b[120] ^= 0xFF; img = bytes(b)            # still the right size and header; the trailing digest no longer matches
    meta = {
        "PackageHeaderInformation": {"PackageHeaderIdentifier": "F018878CCB7D49439800A02F059ACA02", "PackageHeaderFormatVersion": 1,
                                     "PackageReleaseDateTime": "2026-10-22 00:00:00", "PackageVersionString": f"sentinel-accelerator-{version}"},
        "FirmwareDeviceIdentificationArea": [{"DeviceUpdateOptionFlags": [], "ComponentImageSetVersionString": version, "ApplicableComponents": [0],
                                              "Descriptors": [{"DescriptorType": 2, "DescriptorData": DEVICE_UUID.hex().upper()}]}],
        "ComponentImageInformationArea": [{"ComponentClassification": 10, "ComponentIdentifier": 1, "ComponentComparisonStamp": f"0x{stamp_of(version):08X}",
                                           "ComponentOptions": ([0] if force else []) + [1],
                                           "RequestedComponentActivationMethod": [METHOD[method or ("medium-reset" if staged else "automatic")]],
                                           "ComponentVersionString": version}],
    }
    with tempfile.TemporaryDirectory() as d:
        d = Path(d); (d / "meta.json").write_text(json.dumps(meta)); (d / "fw.bin").write_bytes(img)
        py = python or str(ROOT / ".venv/bin/python")
        r = subprocess.run([py, str(TOOL), str(d / "pkg.bin"), str(d / "meta.json"), str(d / "fw.bin")], capture_output=True, text=True)
        if r.returncode != 0 or not (d / "pkg.bin").exists():
            raise RuntimeError(f"package tool failed: {r.stdout[-300:]} {r.stderr[-300:]}")
        data = (d / "pkg.bin").read_bytes()
    return Package(form, version, data, img, {"staged": staged, "force": force, "meas_xor": xor, "size": len(data)})
