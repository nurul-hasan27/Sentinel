"""corim.py — reference values for device firmware: build a CoRIM, verify it, and compile it for the BMC.
Plain English: a CoRIM (IETF "Concise Reference Integrity Manifest") is a signed list of "what this device's firmware
should measure as". We use Veraison's `cocli` to make and check it, then turn it into a tiny file signed with the BMC's
provisioning key, because the BMC's flash is too small to run a CoRIM toolchain (docs/adr/0017). Test keys only.

  create   measurements.json  -> signed CoRIM (.cbor)           (what the device maker would publish)
  compile  signed CoRIM       -> refvals.json (BMC format)      (what the operator provisions on the BMC)
"""
from __future__ import annotations
import base64, hashlib, json, shutil, subprocess, tempfile, uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
COCLI = ROOT / "bench/.cache/go/bin/cocli"
TRUST = ROOT / "bench/.cache/trust"
DEVICE_CLASS_UUID = "3f6d5a52-6f1c-4d57-9a43-5e3c1d2b7a10"      # one fixed class id for the sample accelerator (test value)
MODEL = "sentinel-sample-accelerator"


def available() -> bool:
    return COCLI.exists()


def _run(*args: str, cwd: Path | None = None) -> str:
    r = subprocess.run([str(COCLI), *args], capture_output=True, text=True, cwd=cwd)
    if r.returncode != 0:
        raise RuntimeError(f"cocli {' '.join(args[:2])} failed: {(r.stderr or r.stdout).strip()}")
    return r.stdout


def init_keys(force: bool = False) -> dict:
    """Test keys, created once in the git-ignored cache: the CoRIM issuer (EC P-256, JWK) and the BMC provisioning key (Ed25519)."""
    from cryptography.hazmat.primitives.asymmetric import ec, ed25519
    from cryptography.hazmat.primitives import serialization as S
    TRUST.mkdir(parents=True, exist_ok=True)
    jwk, prov = TRUST / "corim-issuer.jwk", TRUST / "provisioning.seed"
    b64 = lambda n: base64.urlsafe_b64encode(n).rstrip(b"=").decode()
    if force or not jwk.exists():
        k = ec.generate_private_key(ec.SECP256R1()); nums = k.private_numbers(); pub = nums.public_numbers
        d = {"kty": "EC", "crv": "P-256", "x": b64(pub.x.to_bytes(32, "big")), "y": b64(pub.y.to_bytes(32, "big")), "d": b64(nums.private_value.to_bytes(32, "big")), "use": "sig", "kid": "sentinel-test-issuer"}
        jwk.write_text(json.dumps(d)); jwk.chmod(0o600)
        (TRUST / "corim-issuer.pub.jwk").write_text(json.dumps({k2: v for k2, v in d.items() if k2 != "d"}))
    if force or not prov.exists():
        seed = ed25519.Ed25519PrivateKey.generate().private_bytes(S.Encoding.Raw, S.PrivateFormat.Raw, S.NoEncryption())
        prov.write_text(seed.hex() + "\n"); prov.chmod(0o600)
    seed = bytes.fromhex(prov.read_text().strip())
    pk = ed25519.Ed25519PrivateKey.from_private_bytes(seed).public_key().public_bytes(S.Encoding.Raw, S.PublicFormat.Raw)
    (TRUST / "provisioning.pub").write_text(pk.hex() + "\n")
    return {"corim_issuer_jwk": str(jwk), "provisioning_pub": pk.hex()}


def canonical(obj) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def create_corim(measurements: dict[int, str], out: Path, corim_id: str | None = None) -> Path:
    """measurements: {block index: sha-512 hex}. Returns the path of the signed CoRIM."""
    init_keys()
    out = Path(out); out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        comid = {"tag-identity": {"id": str(uuid.uuid5(uuid.NAMESPACE_URL, "sentinel/" + MODEL))},
                 "triples": {"reference-values": [{"environment": {"class": {"id": {"type": "uuid", "value": DEVICE_CLASS_UUID.upper()}, "vendor": "Sentinel test", "model": MODEL}},
                                                   "measurements": [{"key": {"type": "uint", "value": int(i)}, "value": {"digests": [[8, base64.urlsafe_b64encode(bytes.fromhex(h)).rstrip(b"=").decode()]]}}
                                                                    for i, h in sorted(measurements.items())]}]}}
        (t / "comid.json").write_text(json.dumps(comid)); (t / "comids").mkdir()
        _run("comid", "create", "--template", str(t / "comid.json"), "--output-dir", str(t / "comids"))
        (t / "corim.json").write_text(json.dumps({"corim-id": corim_id or str(uuid.uuid5(uuid.NAMESPACE_URL, "sentinel/corim/" + MODEL)),
                                                 "entities": [{"name": "Sentinel test device maker", "regid": "sentinel.invalid", "roles": ["manifestCreator"]}]}))
        (t / "meta.json").write_text(json.dumps({"signer": {"name": "Sentinel test issuer"}}))
        cbor = next((t / "comids").glob("*.cbor"))
        _run("corim", "create", "--template", str(t / "corim.json"), "--comid", str(cbor), "--output", str(t / "unsigned.cbor"))
        _run("corim", "sign", "--file", str(t / "unsigned.cbor"), "--key", str(TRUST / "corim-issuer.jwk"), "--meta", str(t / "meta.json"), "--output", str(out))
    return out


def verify_corim(path: Path) -> None:
    """Raises if the CoRIM is not signed by the provisioned issuer key."""
    init_keys()
    _run("corim", "verify", "--file", str(path), "--key", str(TRUST / "corim-issuer.jwk"))   # cocli 0.1.0 cannot load a public-only JWK; test host only


def display(path: Path) -> dict:
    """cocli prints 'Meta:', 'CoRIM:' and 'Tags:' sections, each followed by JSON; returns {"tags": [CoMID JSON, ...]}."""
    out = _run("corim", "display", "--file", str(path), "--show-tags")
    tags, dec, i = [], json.JSONDecoder(), out.index("Tags:") + 5
    while True:
        j = out.find("{", i)
        if j < 0:
            break
        obj, i = dec.raw_decode(out, j)
        tags.append(obj)
    return {"tags": tags}


def compile_refvals(corim: Path, out: Path, firmware_version: str | None = None) -> dict:
    """Verify the CoRIM (issuer signature), read its reference values, sign them for the BMC. Returns the bundle."""
    from cryptography.hazmat.primitives.asymmetric import ed25519
    verify_corim(corim)
    doc = display(corim)
    meas: dict[str, str] = {}
    for tag in doc["tags"]:
        t = tag if isinstance(tag, dict) else {}
        for rv in (t.get("triples", {}) or {}).get("reference-values", []) or []:
            for m in rv.get("measurements", []):
                digests = (m.get("value") or {}).get("digests") or []
                if digests and m.get("key", {}).get("type") == "uint":
                    alg, b64 = digests[0]
                    if alg != 8: raise ValueError(f"unsupported digest algorithm id {alg} (this tool understands 8 = sha-512)")
                    meas[str(m["key"]["value"])] = base64.urlsafe_b64decode(b64 + "=" * (-len(b64) % 4)).hex()
    if not meas:
        raise ValueError("the CoRIM holds no reference measurements I understand")
    seed = bytes.fromhex((TRUST / "provisioning.seed").read_text().strip())
    key = ed25519.Ed25519PrivateKey.from_private_bytes(seed)
    body = {"format": "sentinel.refvals/v1", "device_class": MODEL, "source": "corim:" + hashlib.sha256(Path(corim).read_bytes()).hexdigest(),
            "measurements": meas, "key_id": (TRUST / "provisioning.pub").read_text().strip()[:16]}
    if firmware_version:
        body["firmware_version"] = firmware_version        # P07: which firmware these known-good values describe (signed with the rest)
    body["signature"] = base64.b64encode(key.sign(canonical(body))).decode()
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(json.dumps(body, indent=2))
    return body
