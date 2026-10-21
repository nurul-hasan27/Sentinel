"""lifecycle/post-update-attest — read the BMC's verdict on the new firmware. Plain English: did the new firmware show a valid ID?
README: blocks/lifecycle/post-update-attest/README.md"""
from sentinel.sdk import Assertion, Block
from sentinel.lifecycle import common as C


def latest_attestation(entries: list[dict]) -> dict:
    """Pure: the newest attestation in `entries` (a received entry and the verdict that is about it)."""
    recv = [e for e in entries if e["type"] == "attestation_received"]
    if not recv: return {"found": False}
    r = recv[-1]
    v = next((e for e in entries if e["type"] == "verdict" and e["body"].get("about") == r["index"] and e["body"].get("kind") == "attestation"), None)
    out = {"found": v is not None, "verdict": v["body"]["recommendation"] if v else None, "measurements": r["body"].get("measurements"),
           "matched_version": r["body"].get("matched_firmware_version") or "", "mismatched_blocks": r["body"].get("mismatched_blocks", []), "indexes": [r["index"]] + ([v["index"]] if v else [])}
    return out


class Impl(Block):
    async def setup(self, ctx, p):
        # the attestation we want comes after the update started; remember where the ledger stood when this block's story began
        ctx.bench.__dict__.setdefault("_lc_mark", 0)

    async def run(self, ctx, p):
        b = ctx.bench
        mark = b._lc_mark
        res, mine = await C.wait_for(b, mark, lambda es: (latest_attestation(es) if latest_attestation(es)["found"] and (p["expect"] == "any" or latest_attestation(es)["verdict"] == p["expect"]) else None), p["wait_s"])
        a = latest_attestation(mine)
        return {"verdict": a.get("verdict"), "measurements": a.get("measurements"), "matched_version": a.get("matched_version", ""), "mismatched_blocks": a.get("mismatched_blocks", []), "ledger_indexes": a.get("indexes", [])}

    async def verify(self, ctx, p):
        o = ctx.outputs; a = []
        if p["expect"] != "any":
            a.append(Assertion(f"the new firmware was judged {p['expect']}", o["verdict"] == p["expect"], f"verdict {o['verdict']!r}, measurements {o['measurements']!r}"))
        if p["expect_version"]:
            a.append(Assertion(f"its measurements match the known-good values of version {p['expect_version']}", o["matched_version"] == p["expect_version"], f"matched {o['matched_version']!r}"))
        return a
