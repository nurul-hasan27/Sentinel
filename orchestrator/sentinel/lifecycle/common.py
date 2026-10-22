"""common.py — helpers shared by the lifecycle blocks (find the device, read the ledger, hand packages to the BMC).
Plain English: the small chores every update block needs, kept in one place and tested without a BMC."""
from __future__ import annotations
import asyncio, json, time

STORE = "/var/lib/sentinel/packages"
UPDATE_TYPES = ("update_staged", "update_activated", "update_confirmed", "update_rolled_back", "update_failed", "service_healed", "config_restored")


def device_of(bench):
    """The emulated device that has firmware banks (from trust/attach-device with `firmware`)."""
    for acc in list(getattr(bench, "devices", {}).values()) + ([bench.accel] if getattr(bench, "accel", None) else []):
        if getattr(acc, "banks", None) is not None:
            return acc
    raise RuntimeError("no device with firmware banks is attached: use trust/attach-device with firmware set (for example firmware: \"1.0.0\")")


async def ledger(bench) -> list[dict]:
    return [json.loads(l) for l in await bench.ledger_lines()]


async def ledger_size(bench) -> int:
    return len(await bench.ledger_lines())


def since(entries: list[dict], start: int, *types: str) -> list[dict]:
    return [e for e in entries if e["index"] >= start and (not types or e["type"] in types)]


async def wait_for(bench, start: int, pred, timeout_s: float, every_s: float = 2.0):
    """Poll the ledger until pred(entries_since_start) is truthy; returns (result, entries_since_start). result is None on timeout."""
    t0 = time.monotonic(); mine: list[dict] = []
    while True:
        mine = since(await ledger(bench), start)
        r = pred(mine)
        if r or time.monotonic() - t0 >= timeout_s:
            return (r or None), mine
        await asyncio.sleep(every_s)


async def put_file(bench, path: str, data: bytes):
    """Write a file on the BMC over SSH (dev channel), binary-safe (the BMC's busybox has no base64)."""
    r = await bench.conn.run(f"cat > {path}", input=data, encoding=None, check=False)
    if r.exit_status != 0:
        raise RuntimeError(f"upload of {path} failed: {(r.stderr or b'').decode(errors='replace').strip()}")


async def store_packages(bench, files: dict[str, bytes]):
    await bench.ssh(f"mkdir -p {STORE}")
    for name, data in files.items():
        await put_file(bench, f"{STORE}/{name}", data)


RELEASE_FORMS = ("signed", "unsigned", "wrong-key", "expired", "revoked", "modified-package", "below-minimum", "changed-list", "none")
RELEASE_DIR = "/etc/sentinel/trust"
DEVICE_CLASS = "sentinel-sample-accelerator"


async def publish_release(bench, entries: list[dict], form: str = "signed", min_version: str = "1.0.0") -> dict:
    """Act as the release signer: sign a list of the packages that may be installed (entries: [{version, sha256, rollback_of?}]) and put it on the BMC
    (the Coordinator reads it again at every check). `form` produces the wrong lists of story E30. Returns what was published (for the trace).
    The BMC's own clock is used for the validity times, so a bench clock that differs from the BMC's cannot fake an expiry."""
    from . import release as R
    if form not in RELEASE_FORMS:
        raise ValueError(f"unknown release form {form!r}")
    if form == "none":
        await bench.ssh(f"rm -f {RELEASE_DIR}/release.json")
        return {"form": form, "published": False}
    seed, _ = R.make_keys()
    other, _ = R.make_keys(R.TRUST / "wrongkey", "release")
    _, now_s = await bench.ssh("date +%s")
    now = int(now_s.strip())
    kw = dict(device_class=DEVICE_CLASS, releases=entries, min_version=min_version, issued=now - 60, valid_s=30 * 24 * 3600)
    key = seed
    if form == "expired": kw.update(issued=now - 7200, valid_s=3600)
    if form == "revoked": kw["revoked"] = [entries[0]["sha256"]]
    if form == "below-minimum": kw["min_version"] = "9.0.0"
    if form == "unsigned": kw["sign"] = False
    if form == "wrong-key": key = other
    doc = R.build(key, **kw)
    if form == "changed-list":                     # an attacker lowers the minimum after the signer signed
        doc["min_version"] = "0.0.1"
    await put_file(bench, f"{RELEASE_DIR}/release.json", json.dumps(doc, indent=2).encode())
    return {"form": form, "published": True, "entries": entries, "min_version": doc["min_version"], "signed": "signature" in doc}


def outcome_from(entries: list[dict]) -> str | None:
    """What happened to the update, from the ledger entries written since it started (None = not decided yet).
    'activated' needs the new firmware's trusted attestation: the post-update check can still fail the update after it was activated."""
    failed = [e for e in entries if e["type"] == "update_failed"]
    if failed:
        stage = failed[0]["body"].get("stage")
        return "refused_release" if stage == "release" else "refused_gate" if stage == "gate" else "failed"
    if any(e["type"] == "update_rolled_back" for e in entries): return "rolled_back"
    if any(e["type"] == "update_staged" for e in entries): return "staged"
    act = [e for e in entries if e["type"] == "update_activated"]
    if act:
        trusted = [e for e in entries if e["index"] > act[0]["index"] and e["type"] == "verdict" and e["body"].get("kind") == "attestation" and e["body"].get("recommendation") == "trusted"]
        return "activated" if trusted else None
    return None
