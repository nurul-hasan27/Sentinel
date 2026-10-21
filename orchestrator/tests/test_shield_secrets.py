"""secrets scanner on small synthetic rootfs tarballs (the real images are scanned by story E16)."""
import io, subprocess, sys, tarfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sentinel.shield import secrets as sc


def make_tar(tmp_path, files: dict) -> str:
    p = tmp_path / "rootfs.tar"
    with tarfile.open(p, "w") as tf:
        for name, data in files.items():
            ti = tarfile.TarInfo(name); ti.size = len(data); tf.addfile(ti, io.BytesIO(data))
    return str(p)


def pw(lastchg="15069"):
    h = subprocess.run(["openssl", "passwd", "-6", "-salt", "abcdefgh", "0penBmc"], capture_output=True, text=True).stdout.strip()
    return f"root:{h}:{lastchg}:0:99999:7:::\n".encode()


def rules(hits): return {h.rule for h in hits}


def test_factory_password_is_found_and_the_forced_change_is_recognised(tmp_path):
    h1 = sc.scan_rootfs(make_tar(tmp_path, {"./etc/shadow": pw("15069")}))
    assert "factory-root-password" in rules(h1) and "not forced" in [h for h in h1 if h.rule == "factory-root-password"][0].detail
    h0 = sc.scan_rootfs(make_tar(tmp_path, {"./etc/shadow": pw("0")}))
    assert "must be changed" in [h for h in h0 if h.rule == "factory-root-password"][0].detail


def test_a_changed_password_is_not_reported(tmp_path):
    other = subprocess.run(["openssl", "passwd", "-6", "-salt", "abcdefgh", "something-else"], capture_output=True, text=True).stdout.strip()
    hits = sc.scan_rootfs(make_tar(tmp_path, {"./etc/shadow": f"root:{other}:0:0:99999:7:::\n".encode()}))
    assert "factory-root-password" not in rules(hits)


def test_missing_signing_key_baked_host_key_private_key_and_ipmi_constant(tmp_path):
    hits = sc.scan_rootfs(make_tar(tmp_path, {"./etc/dropbear/dropbear_rsa_host_key": b"x", "./etc/x.pem": b"-----BEGIN PRIVATE KEY-----\nabc", "./usr/bin/netipmid": b"..0penBmc.."}))
    assert {"baked-host-key", "private-key-in-image", "ipmi-default-key-constant", "no-image-signing-key"} <= rules(hits)


def test_public_insecure_signing_key_is_flagged_but_our_own_is_not(tmp_path):
    root = Path(__file__).resolve().parents[2]
    ours = (root / "bench/keys/p06-signing.pub").read_bytes()
    hits = sc.scan_rootfs(make_tar(tmp_path, {"./etc/activationdata/p06-signing/publickey": ours}))
    assert "signing-key-is-public" not in rules(hits) and "no-image-signing-key" not in rules(hits)
    up = root / "bench/.cache/p06/OpenBMC.pub"
    if up.exists():
        hits = sc.scan_rootfs(make_tar(tmp_path, {"./etc/activationdata/OpenBMC/publickey": up.read_bytes()}))
        assert "signing-key-is-public" in rules(hits)


def test_output_never_contains_the_secret_material(tmp_path):
    hits = sc.scan_rootfs(make_tar(tmp_path, {"./etc/shadow": pw(), "./etc/k": b"-----BEGIN PRIVATE KEY-----\nTOPSECRETBODY"}))
    text = sc.format_hits(hits)
    assert "TOPSECRETBODY" not in text and "$6$" not in text


def test_a_program_that_only_contains_the_marker_text_is_not_a_key(tmp_path):
    hits = sc.scan_rootfs(make_tar(tmp_path, {"./usr/sbin/tool": b"\x7fELF.....-----BEGIN PRIVATE KEY-----....."}))
    assert "private-key-in-image" not in rules(hits)
