"""signal/cper-stored — verify reports landed in /var/cper on the BMC. Plain English: check the logbook."""
import asyncio, time
from sentinel.sdk import Assertion, Block


class Impl(Block):
    async def run(self, ctx, p):
        b = ctx.bench; want = set(b.sent_hashes.values()); t0 = time.monotonic(); files = {}
        while True:
            code, out = await b.ssh("cd /var/cper 2>/dev/null && for f in *; do [ -f \"$f\" ] && sha256sum \"$f\"; done")
            files = {}
            for line in out.splitlines():
                parts = line.split()
                if len(parts) == 2: files[parts[1]] = parts[0]
            have = set(files.values())
            if want <= have or time.monotonic() - t0 > p["within_s"]: break
            await asyncio.sleep(1)
        have = set(files.values()); matching = want & have
        b.sink({"probe": "ssh", "ref": f"ssh.jsonl:cper:{len(files)}", "text": f"ls /var/cper -> {len(files)} files", "raw": {"files": files}})
        return {"sent_unique": len(want), "stored_files": len(files), "stored_unique_matching": len(matching),
                "missing": len(want - have), "duplicates": len(files) - len(have)}

    async def verify(self, ctx, p):
        o = ctx.outputs
        a = [Assertion("no report missing on the BMC", o["missing"] == 0, f"{o['missing']} of {o['sent_unique']} reports not found in /var/cper")]
        if not p["allow_duplicates"]: a.append(Assertion("no duplicates", o["duplicates"] == 0, f"{o['duplicates']} duplicate file(s)"))
        return a
