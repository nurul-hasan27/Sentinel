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


def outcome_from(entries: list[dict]) -> str | None:
    """What happened to the update, from the ledger entries written since it started (None = not decided yet).
    'activated' needs the new firmware's trusted attestation: the post-update check can still fail the update after it was activated."""
    failed = [e for e in entries if e["type"] == "update_failed"]
    if failed:
        return "refused_gate" if failed[0]["body"].get("stage") == "gate" else "failed"
    if any(e["type"] == "update_rolled_back" for e in entries): return "rolled_back"
    if any(e["type"] == "update_staged" for e in entries): return "staged"
    act = [e for e in entries if e["type"] == "update_activated"]
    if act:
        trusted = [e for e in entries if e["index"] > act[0]["index"] and e["type"] == "verdict" and e["body"].get("kind") == "attestation" and e["body"].get("recommendation") == "trusted"]
        return "activated" if trusted else None
    return None
