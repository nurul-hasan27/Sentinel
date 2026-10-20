"""fault/ledger-tamper — damage the evidence file. Plain English: change a page of the logbook."""
from sentinel.sdk import Assertion, Block

F = "/var/lib/sentinel/ledger.jsonl"


class Impl(Block):
    async def run(self, ctx, p):
        b = ctx.bench
        lines0 = await b.ledger_lines(); before = len(lines0); n = p["index"] + 1            # sed/head count lines from 1
        if p["index"] >= before: raise RuntimeError(f"ledger has only {before} entries")
        cmd = {"edit_entry": f"sed -i '{n}s/\"ts\":\"2026-/\"ts\":\"2025-/' {F}",
               "delete_entry": f"sed -i '{n}d' {F}",
               "truncate": f"head -n {p['index']} {F} > {F}.new && mv {F}.new {F}"}[p["mode"]]
        code, out = await b.ssh(cmd)
        if code != 0: raise RuntimeError(f"tamper command failed: {out.strip()}")
        b.ledger_tampered = True
        lines1 = await b.ledger_lines(); after = len(lines1)
        if lines1 == lines0: raise RuntimeError("tamper command changed nothing (pattern did not match)")
        b.ssh_event(f"tamper:{p['mode']}:{p['index']}", f"Ledger tampered: {p['mode'].replace('_', ' ')} at entry {p['index']}", f"{before} entries before, {after} after",
                    plain="Someone quietly changed the stored evidence file. The BMC itself was not told.", eng=cmd, status="fail", kind="process", frm="operator", to="ledger",
                    block="fault/ledger-tamper", corr={"ledger_index": p["index"]}, raw={"cmd": cmd})
        return {"mode": p["mode"], "index": p["index"], "entries_before": before, "entries_after": after, "changed": True}

    async def verify(self, ctx, p):
        o = ctx.outputs
        return [Assertion("the file really changed", o["changed"])]
