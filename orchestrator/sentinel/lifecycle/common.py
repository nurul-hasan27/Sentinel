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
    """The BMC's ledger as parsed entries. The file is read over SSH while the Coordinator may be appending, so a half-written LAST line is possible (seen in the P07a
    final run: "Unterminated string"): read again once, and if the last line is still unreadable leave only that line out. A bad line anywhere else is an error."""
    for attempt in (1, 2):
        lines = await bench.ledger_lines()
        try:
            return [json.loads(l) for l in lines]
        except json.JSONDecodeError:
            if attempt == 1:
                await asyncio.sleep(1)
                continue
            return [json.loads(l) for l in lines[:-1]]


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


RELEASE_HOLD_FORMS = ("valid", "no-approvals", "typed-name", "one-approval", "same-person", "wrong-roles", "wrong-hold", "expired", "reuse-last")


async def hold_set_at(bench, hold: str) -> int | None:
    """The ledger index at which the named hold was last set (what the approvals must name)."""
    for e in reversed(await ledger(bench)):
        if e["type"] == "hold_set" and e["body"].get("hold") == hold:
            return e["index"]
    return None


async def release_hold(bench, hold: str, form: str = "valid") -> dict:
    """Act as the people on the approver roster: sign approvals for releasing `hold` and ask the Coordinator. `form` makes the wrong requests of story E32.
    Returns {released, reason, detail, ledger_index, approvers, form}. The private keys of the people are on this machine only (approvals.py)."""
    from . import approvals as A
    if form not in RELEASE_HOLD_FORMS:
        raise ValueError(f"unknown hold-release form {form!r}")
    if form == "typed-name":                                   # the old way: a name typed in. The method no longer exists.
        code, out = await bench.ssh(f"busctl call xyz.openbmc_project.Sentinel.Coordinator /xyz/openbmc_project/sentinel/coordinator xyz.openbmc_project.Sentinel.Coordinator1 Release ss '{hold}' 'operator' 2>&1")
        return {"form": form, "released": code == 0 and " true" in out, "reason": "no-such-method" if code != 0 else "accepted", "detail": out.strip()[:160], "ledger_index": 0, "approvers": []}
    set_at = await hold_set_at(bench, hold)
    if set_at is None:
        raise RuntimeError(f"hold {hold!r} is not open: there is nothing to release")
    _, now_s = await bench.ssh("date +%s")
    now = int(now_s.strip())
    need = A.roles_for(hold)
    bmc = (await bench.coord_call("PublicKey"))[0]            # the approvals name this BMC (its ledger public key), so they do not work on another one
    if form == "valid": apps = A.approvals_for(hold, set_at, now=now, bmc=bmc)
    elif form == "no-approvals": apps = []
    elif form == "one-approval": apps = A.approvals_for(hold, set_at, now=now, bmc=bmc)[:1]
    elif form == "same-person":
        first = A.approvals_for(hold, set_at, now=now, bmc=bmc)[0]["approver"]; apps = [A.approval(hold, set_at, first, now=now, bmc=bmc), A.approval(hold, set_at, first, now=now, bmc=bmc)]
    elif form == "wrong-roles":                                # two valid people, but not in the roles this hold needs
        wrong = [i for i, r in A.PEOPLE if r not in need][:2]
        apps = [A.approval(hold, set_at, w, now=now, bmc=bmc) for w in wrong]
    elif form == "wrong-hold": apps = [A.approval("some-other-hold", set_at, i, now=now, bmc=bmc) for i, _ in A.PEOPLE[:2]]
    elif form == "expired": apps = [A.approval(hold, set_at, i, now=now - 7200, ttl_s=900, bmc=bmc) for i in [p for p, r in A.PEOPLE if r in need]]
    else: apps = getattr(bench, "_last_hold_approvals", [])  # reuse-last: the approvals of the previous successful release, sent again
    reply = (await bench.coord_call("ReleaseHold", "ss", hold, json.dumps(apps)))[0]
    released, reason, detail, idx = reply
    if released: bench._last_hold_approvals = apps
    return {"form": form, "released": bool(released), "reason": reason, "detail": detail, "ledger_index": idx, "approvers": [a["approver"] for a in apps]}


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
