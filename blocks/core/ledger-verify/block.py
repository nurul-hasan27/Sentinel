"""core/ledger-verify — independent verification of the BMC's evidence ledger. Plain English: audit the black box."""
import json
from sentinel import ledger_verify as LV
from sentinel.sdk import Assertion, Block


class Impl(Block):
    async def run(self, ctx, p):
        b = ctx.bench
        pub = (await b.coord_call("PublicKey"))[0]
        if p["checkpoint"] and not getattr(b, "ledger_tampered", False):
            await b.coord_call("Checkpoint")                      # a fresh signed checkpoint over everything so far
        lines = await b.ledger_lines()
        (ctx.run_dir / "ledger.jsonl").write_text("\n".join(lines) + "\n")
        (ctx.run_dir / "ledger.pub").write_text(pub + "\n")
        wpath = ctx.run_dir / "ledger.witness.json"
        witness = json.loads(wpath.read_text()) if wpath.exists() else None
        r = LV.verify(lines, pub, witness)
        if r.ok and p["expect"] == "ok" and witness is None:
            wpath.write_text(json.dumps(LV.make_witness(lines)))   # first good check pins the witness on the laptop
        out = {"ok": r.ok, "entries": r.entries, "first_bad_index": r.first_bad_index, "reason": r.reason, "checkpoints_ok": r.checkpoints_ok, "root": r.root}
        b.ssh_event(f"ledger-verify:{r.entries}", "Ledger verified" if r.ok else f"LEDGER TAMPERING FOUND at entry {r.first_bad_index}", r.summary(),
                    plain=("Every fingerprint, link and signed checkpoint checks out: nothing was changed." if r.ok else
                           f"The independent checker found that entry {r.first_bad_index} is not what was originally recorded: {r.reason}"),
                    eng="(files read over SSH, checked on this computer) verifier: hash chain + RFC 9162 Merkle root + Ed25519 signed checkpoints" + ("; witness compared" if witness else "; first check, witness pinned" if r.ok else ""),
                    status="ok" if r.ok else "fail", frm="verifier", to="operator", kind="result" if r.ok else "error", block="core/ledger-verify",
                    corr={"ledger_index": r.first_bad_index} if r.first_bad_index is not None else {"ledger_hash": r.root[:16]}, raw=out)
        return out

    async def verify(self, ctx, p):
        o = ctx.outputs
        if p["expect"] == "ok":
            return [Assertion("ledger verifies", o["ok"], f"ledger broken at entry {o['first_bad_index']}: {o['reason']}")]
        a = [Assertion("tampering is detected", not o["ok"], "the verifier accepted a tampered ledger")]
        if p["expect_index"] >= 0:
            a.append(Assertion("the exact entry is named", o["first_bad_index"] == p["expect_index"], f"named entry {o['first_bad_index']}, expected {p['expect_index']}"))
        return a
