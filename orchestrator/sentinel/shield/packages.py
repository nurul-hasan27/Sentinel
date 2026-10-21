"""packages.py — build small firmware update packages, good and bad, to test that the BMC refuses the bad ones.
Plain English: a firmware package is a tar file with the image, a manifest, a public key and signatures. These helpers make a tiny
correctly signed one (signed with the bench's TEST key) and damaged copies. Nothing here is a real firmware image and nothing is flashed.
Docs: docs/adr/0026 (scope), blocks/shield/bad-image/README.md"""
from __future__ import annotations
import io, os, subprocess, tarfile, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUR_PRIV = ROOT / "bench/.cache/p06/p06-signing.pem"
OUR_PUB = ROOT / "bench/keys/p06-signing.pub"
UPSTREAM_PRIV = ROOT / "bench/.cache/p06/OpenBMC.priv"      # the PUBLIC "insecure" signing key of meta-phosphor (a public file)
UPSTREAM_PUB = ROOT / "bench/.cache/p06/OpenBMC.pub"
FORMS = ["good", "truncated", "bitflip", "unsigned", "wrongkey", "garbage-manifest"]


def _sign(priv: Path, data: bytes) -> bytes:
    with tempfile.NamedTemporaryFile() as f:
        f.write(data); f.flush()
        return subprocess.run(["openssl", "dgst", "-sha256", "-sign", str(priv), f.name], capture_output=True, check=True).stdout


def manifest(version: str = "sentinel-test-1", key_type: str = "p06-signing") -> bytes:
    return (f"purpose=xyz.openbmc_project.Software.Version.VersionPurpose.BMC\nversion={version}\nBuildId=sentinel-p06\nExtendedVersion=\"None\"\n"
            f"KeyType={key_type}\nHashType=RSA-SHA256\nMachineName=evb-ast2600\n").encode()


def _tar(files: dict[str, bytes]) -> bytes:
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w") as tf:
        for name in sorted(files):
            ti = tarfile.TarInfo(name); ti.size = len(files[name]); ti.mtime = 0; ti.uid = ti.gid = 0
            tf.addfile(ti, io.BytesIO(files[name]))
    return buf.getvalue()


def build(form: str, version: str = "sentinel-test-1", image_bytes: int = 64 * 1024) -> bytes:
    """Return the package as bytes. 'good' is signed with our test key; the other forms are damaged in one way each."""
    if form not in FORMS:
        raise ValueError(f"unknown form {form!r}; one of {FORMS}")
    image = (b"SENTINEL-P06-TEST-IMAGE-NOT-FIRMWARE\n" * (image_bytes // 37 + 1))[:image_bytes]
    man, pub = manifest(version), OUR_PUB.read_bytes()
    priv = OUR_PRIV
    if form == "wrongkey":                                          # the attacker signs with the public insecure key and ships its public half
        priv, pub = UPSTREAM_PRIV, UPSTREAM_PUB.read_bytes()
    if form == "garbage-manifest":
        man = b"\x00\xff not a manifest \x00" * 8
    files = {"image-bmc": image, "MANIFEST": man, "publickey": pub}
    if form != "unsigned":
        for n in ("image-bmc", "MANIFEST", "publickey"):
            files[n + ".sig"] = _sign(priv, files[n])
        # the verifier also checks one signature over the three signatures, concatenated in this fixed order (bmc/image_verify.cpp verifyFullImage)
        files["image-full.sig"] = _sign(priv, files["image-bmc.sig"] + files["MANIFEST.sig"] + files["publickey.sig"])
    data = _tar(files)
    if form == "bitflip":
        # flip one bit inside the image after signing: the image signature no longer matches
        pos = data.find(image[:64]) + 100
        data = data[:pos] + bytes([data[pos] ^ 0x01]) + data[pos + 1:]
    if form == "truncated":
        data = data[: len(data) // 2]
    return data


def describe(form: str) -> str:
    return {"good": "correctly signed with the bench test key", "truncated": "cut in half", "bitflip": "one bit of the image flipped after signing",
            "unsigned": "no signature files at all", "wrongkey": "signed with the public 'insecure' upstream key and carrying its public half",
            "garbage-manifest": "the manifest is garbage"}[form]


def verify_ours(package: bytes) -> bool:
    """Self-check used by the tests: the 'good' package verifies against our public key."""
    with tarfile.open(fileobj=io.BytesIO(package)) as tf:
        files = {m.name: tf.extractfile(m).read() for m in tf if m.isfile()}
    full = files["image-bmc.sig"] + files["MANIFEST.sig"] + files["publickey.sig"]
    for n, content, sig in (("image-bmc", files["image-bmc"], files["image-bmc.sig"]), ("MANIFEST", files["MANIFEST"], files["MANIFEST.sig"]),
                            ("publickey", files["publickey"], files["publickey.sig"]), ("image-full", full, files["image-full.sig"])):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "m").write_bytes(content); (Path(d) / "s").write_bytes(sig)
            r = subprocess.run(["openssl", "dgst", "-sha256", "-verify", str(OUR_PUB), "-signature", str(Path(d) / "s"), str(Path(d) / "m")], capture_output=True)
            if r.returncode != 0:
                return False
    return True
