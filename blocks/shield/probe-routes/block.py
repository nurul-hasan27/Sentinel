"""shield/probe-routes — auth-boundary sweep. Plain English: try every door with every badge.
README: blocks/shield/probe-routes/README.md"""
import asyncio, json, subprocess
from pathlib import Path
from sentinel.sdk import Assertion, Block
from sentinel.shield import prober, routetable

ROOT = Path(__file__).resolve().parents[3]
KNOWN = json.loads((ROOT / "orchestrator/sentinel/shield/known.json").read_text())


def source_dir() -> Path:
    d = ROOT / "bench/.cache/p06/bmcweb-src"
    if not (d / ".sentinel-sha").exists():
        subprocess.run([str(ROOT / "bench/fetch-bmcweb-src.sh")], check=True, capture_output=True)
    return d


class Impl(Block):
    async def run(self, ctx, p):
        b = ctx.bench
        table = await asyncio.to_thread(lambda: routetable.build(source_dir()))
        (ctx.run_dir / "route-table.json").write_text(json.dumps(table, indent=1))
        pairs = sum(len(r["methods"]) for r in table["routes"])
        ctx.emit(title_plain="Read the web server's own list of who may open which page", result=f"{len(table['routes'])} routes, {pairs} route/method pairs, {table['registry_symbols']} privilege symbols",
                 frm="route-table", to="prober", kind="process", ref="probe-routes:table",
                 plain="The web server's source code states, next to every page, which login level is needed. That list is now the plan the prober checks against.",
                 detail_eng="bench/fetch-bmcweb-src.sh -> bmcweb at the image pin with patches 0001-0006; parsed by sentinel/shield/routetable.py (privilege_registry.hpp + .privileges() overrides).")
        base = f"https://127.0.0.1:{b.c['https_port']}"
        rep = await prober.sweep(base, b.c["bmc_user"], b.c["bmc_password"], table, concurrency=p["concurrency"], only=p["only"], known=KNOWN)
        (ctx.run_dir / "route-sweep.json").write_text(json.dumps(rep.as_dict(), indent=1))
        (ctx.run_dir / "route-sweep.txt").write_text(prober.format_report(rep) + "\n")
        for ident in prober.IDENTITIES:
            st = rep.by_identity.get(ident, {})
            ref = f"sweep:{ident}"
            b.sink({"probe": "redfish", "ref": ref, "text": f"sweep {ident}: {st}", "raw": st,
                    "event": {"plane": "shield", "block_id": "shield/probe-routes", "from": "prober", "to": "bmcweb", "kind": "result", "status": "ok",
                              "title_plain": f"Tried the pages as {ident}", "result": f"{st.get('denied', 0)} refused as expected, {st.get('allowed', 0)} allowed as expected, {st.get('findings', 0)} surprises",
                              "plain": {"Anonymous": "A stranger with no login: only the front page and the login page may answer.", "ReadOnly": "A read-only user: may read, must be refused changes.",
                                        "Operator": "An operator: may change components but not users or the manager.", "Administrator": "The administrator: allowed everywhere."}[ident],
                              "source": {"probe": "redfish", "ref": ref}}})
        for i, f in enumerate(rep.findings):
            ref = f"sweep:finding:{i}"
            b.sink({"probe": "redfish", "ref": ref, "text": f"{f.kind} {f.identity} {f.method} {f.route} -> {f.status}", "raw": f.__dict__,
                    "event": {"plane": "shield", "block_id": "shield/probe-routes", "from": "prober", "to": "bmcweb", "kind": "decision", "status": "ok" if f.known else "fail",
                              "title_plain": ("Explained difference" if f.known else "SURPRISE") + f": {f.identity} {f.method} {f.route}", "result": f"expected {f.expected}, got {f.status}",
                              "plain": f.known or "The running BMC answered differently from what its own code promises.", "detail_eng": f"{f.kind} at {f.source}",
                              "source": {"probe": "redfish", "ref": ref}}})
        opens = [f for f in rep.findings if f.kind == "OPEN"]
        unexpected = [f for f in rep.findings if not f.known]
        return {"requests": rep.checked, "open_routes": len(opens), "unexpected": len(unexpected), "explained": len(rep.findings) - len(unexpected), "absent": rep.absent,
                "writes_not_exercised": rep.skipped_writes, "report": "route-sweep.txt"}

    async def verify(self, ctx, p):
        o = ctx.outputs
        return [Assertion("no refused call was answered with success (OPEN)", o["open_routes"] <= p["max_open"], f"{o['open_routes']} open (limit {p['max_open']})"),
                Assertion("every other difference is explained", o["unexpected"] <= p["max_unexpected"], f"{o['unexpected']} unexplained (limit {p['max_unexpected']}); see route-sweep.txt"),
                Assertion("the sweep really ran", o["requests"] > 500 or bool(p["only"]), f"{o['requests']} requests")]
