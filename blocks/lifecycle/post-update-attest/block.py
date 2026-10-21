"""lifecycle/post-update-attest — read the BMC's verdict on the new firmware. Plain English: did the new firmware show a valid ID?
README: blocks/lifecycle/post-update-attest/README.md"""
from sentinel.sdk import Assertion, Block
from sentinel.lifecycle import common as C


def attestations(entries: list[dict]) -> list[dict]:
    """Pure: every attestation in `entries`, oldest first: the received entry paired with the verdict that is about it (verdict None until it exists)."""
    out = []
    for r in (e for e in entries if e["type"] == "attestation_received"):
        v = next((e for e in entries if e["type"] == "verdict" and e["body"].get("about") == r["index"] and e["body"].get("kind") == "attestation"), None)
        out.append({"found": v is not None, "verdict": v["body"]["recommendation"] if v else None, "measurements": r["body"].get("measurements"),
                    "matched_version": r["body"].get("matched_firmware_version") or "", "mismatched_blocks": r["body"].get("mismatched_blocks", []),
                    "indexes": [r["index"]] + ([v["index"]] if v else [])})
    return out


def latest_attestation(entries: list[dict]) -> dict:
    """The newest attestation (kept for callers that only want the latest)."""
    a = attestations(entries)
    return a[-1] if a else {"found": False}


def pick(entries: list[dict], expect: str) -> dict | None:
    """The first finished attestation with the expected verdict; for 'any' the newest finished one."""
    done = [a for a in attestations(entries) if a["found"]]
    if expect == "any": return done[-1] if done else None
    return next((a for a in done if a["verdict"] == expect), None)


class Impl(Block):
    async def setup(self, ctx, p):
        # the attestation we want comes after the update started; remember where the ledger stood when this block's story began
        ctx.bench.__dict__.setdefault("_lc_mark", 0)

    async def run(self, ctx, p):
        b = ctx.bench
        mark = b._lc_mark
        res, mine = await C.wait_for(b, mark, lambda es: pick(es, p["expect"]), p["wait_s"])
        a = res or latest_attestation(mine)
        return {"verdict": a.get("verdict"), "measurements": a.get("measurements"), "matched_version": a.get("matched_version", ""), "mismatched_blocks": a.get("mismatched_blocks", []), "ledger_indexes": a.get("indexes", [])}

    async def verify(self, ctx, p):
        o = ctx.outputs; a = []
        if p["expect"] != "any":
            a.append(Assertion(f"the new firmware was judged {p['expect']}", o["verdict"] == p["expect"], f"verdict {o['verdict']!r}, measurements {o['measurements']!r}"))
        if p["expect_version"]:
            a.append(Assertion(f"its measurements match the known-good values of version {p['expect_version']}", o["matched_version"] == p["expect_version"], f"matched {o['matched_version']!r}"))
        return a
