"""lifecycle/pending-activation-check — is the staged-update note still there? Plain English: look at the sticky note on the duty desk.
README: blocks/lifecycle/pending-activation-check/README.md"""
import asyncio, re, time
from sentinel.sdk import Assertion, Block

MARKER = "/var/lib/sentinel/packages/pending-activation.json"


class Impl(Block):
    async def read(self, b):
        code, out = await b.ssh(f"cat {MARKER} 2>/dev/null; echo ---; grep -c '\"type\":\"update_wait_resumed\"' /var/lib/sentinel/ledger.jsonl; true")
        text, _, tail = out.partition("---")
        m = re.search(r'"version":"([^"]*)"', text)
        n = re.search(r"\d+", tail)
        return ("present" if m else "absent"), (m.group(1) if m else ""), (int(n.group(0)) if n else 0)

    def ok(self, p, marker, version, resumed):
        return ((p["expect_marker"] == "any" or marker == p["expect_marker"]) and (not p["expect_version"] or version == p["expect_version"]) and
                (p["expect_resumed"] == "any" or (resumed > 0) == (p["expect_resumed"] == "yes")))

    async def run(self, ctx, p):
        b = ctx.bench; t0 = time.monotonic()
        while True:
            marker, version, resumed = await self.read(b)
            if self.ok(p, marker, version, resumed) or time.monotonic() - t0 >= p["wait_s"]: break
            await asyncio.sleep(3)
        ctx.emit(title_plain=f"The BMC's note about the waiting update: {marker}" + (f" ({version})" if version else ""), result=f"{resumed} 'waiting again' entries in the ledger",
                 frm="bmc-linux", to="operator", kind="result", ref="pending-activation",
                 plain="The small file the BMC keeps about an update that is staged and waiting for its switch-over, and whether the BMC started waiting again after a reboot.")
        return {"marker": marker, "marker_version": version, "resumed_entries": resumed}

    async def verify(self, ctx, p):
        o = ctx.outputs; a = []
        if p["expect_marker"] != "any": a.append(Assertion(f"the note is {p['expect_marker']}", o["marker"] == p["expect_marker"], f"it is {o['marker']}"))
        if p["expect_version"]: a.append(Assertion(f"the note names {p['expect_version']}", o["marker_version"] == p["expect_version"], f"it names {o['marker_version'] or 'nothing'}"))
        if p["expect_resumed"] != "any": a.append(Assertion("the BMC started waiting again after a reboot" if p["expect_resumed"] == "yes" else "no 'waiting again' entry yet",
                                                            (o["resumed_entries"] > 0) == (p["expect_resumed"] == "yes"), f"{o['resumed_entries']} entries"))
        return a
