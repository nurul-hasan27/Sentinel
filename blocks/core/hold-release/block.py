"""core/hold-release — try to release a safety hold, rightly or wrongly. Plain English: two keyholders, or nothing. README: blocks/core/hold-release/README.md"""
import json
from sentinel.sdk import Assertion, Block
from sentinel.lifecycle import common as C


class Impl(Block):
    async def run(self, ctx, p):
        b = ctx.bench
        ctx.emit(title_plain=f"Someone tries to release the hold '{p['hold']}' ({p['form']})", result=p["form"], frm="operator", to="coord", kind="send", ref=f"hold-release:{p['form']}",
                 plain="A release request for a safety hold. The Coordinator accepts it only with signed approvals from different people in the roles the roster requires.")
        rel = await C.release_hold(b, p["hold"], p["form"])
        holds = (await b.coord_call("Holds"))[0]
        ok = rel["released"]
        b.ssh_event(f"hold-release:{p['form']}", f"Hold release {'ACCEPTED' if ok else 'REFUSED'}: {p['hold']}", ("by " + " and ".join(rel["approvers"])) if ok else f"{rel['reason']}: {rel['detail'][:120]}",
                    plain=("Two different people in the right roles signed; the hold is released and the ledger names them." if ok else "The Coordinator refused: " + rel["detail"][:200]),
                    status="ok" if (ok == (p["expect"] == "released")) else "fail", frm="operator", to="coord", kind="decision", block="core/hold-release",
                    corr={"ledger_index": rel["ledger_index"]} if rel["ledger_index"] else None, raw={k: rel[k] for k in ("form", "released", "reason", "approvers")})
        return {"hold": p["hold"], "form": p["form"], "released": ok, "reason": rel["reason"], "detail": rel["detail"], "approvers": rel["approvers"], "holds_after": holds}

    async def verify(self, ctx, p):
        o = ctx.outputs
        a = [Assertion(f"the release was {p['expect']}", o["released"] == (p["expect"] == "released"), f"reason {o['reason']!r}: {o['detail'][:160]}")]
        if p["expect"] == "refused":
            a.append(Assertion("the hold is still open", p["hold"] in o["holds_after"], f"open holds: {o['holds_after']}"))
        else:
            a.append(Assertion("the hold is gone", p["hold"] not in o["holds_after"], f"open holds: {o['holds_after']}"))
        if p["expect_reason"]:
            a.append(Assertion(f"the reason is {p['expect_reason']}", o["reason"] == p["expect_reason"], f"got {o['reason']!r}"))
        return a
