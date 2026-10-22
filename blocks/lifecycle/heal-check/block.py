"""lifecycle/heal-check — break it, watch it repair itself. Plain English: knock a lamp out and see the building replace it.
README: blocks/lifecycle/heal-check/README.md"""
import asyncio, json, time
from sentinel.sdk import Assertion, Block
from sentinel.lifecycle import common as C

BREAK = {
    "coordinator-killed": "systemctl kill -s KILL sentinel-coordinator.service",
    "coordinator-stopped": "systemctl stop sentinel-coordinator.service",
    "rules-file": "printf 'not json {{' > /etc/sentinel/rules.json && systemctl restart sentinel-coordinator.service",
    "trust-file": "sed -i '1s/^/ /' /etc/sentinel/trust/refvals.json",
}
FILE = {"rules-file": "/etc/sentinel/rules.json", "trust-file": "/etc/sentinel/trust/refvals.json"}


class Impl(Block):
    async def run(self, ctx, p):
        b = ctx.bench; t = p["target"]
        code, out = await b.ssh("wc -l < /var/lib/sentinel/ledger.jsonl")
        before = int(out.strip() or 0)
        ctx.emit(title_plain=f"Fault on the BMC: {t.replace('-', ' ')}", result=t, frm="operator", to="heal", kind="send", ref=f"heal-check:{t}",
                 plain={"coordinator-killed": "The Safety Coordinator process is killed.", "coordinator-stopped": "The Safety Coordinator is stopped cleanly.",
                        "rules-file": "The Coordinator's rule file is overwritten with garbage and the Coordinator is restarted, so it cannot start.",
                        "trust-file": "A character is added to the signed known-good values file."}[t],
                 detail_eng=BREAK[t])
        t0 = time.monotonic()
        code, out = await b.ssh(BREAK[t])
        recovered = False
        while time.monotonic() - t0 < p["wait_s"]:
            await asyncio.sleep(2)
            c1, o1 = await b.ssh("systemctl is-active sentinel-coordinator.service")
            ok = o1.strip() == "active"
            if ok and t in FILE:
                c2, o2 = await b.ssh(f"cd /; sha256sum -c /usr/share/sentinel/golden/MANIFEST.sha256 2>&1 | grep -c ': OK'; sha256sum -c /usr/share/sentinel/golden/MANIFEST.sha256 2>&1 | grep -c FAILED")
                good, bad = (o2.split() + ["0", "0"])[:2]
                ok = int(bad) == 0
            if ok and t in ("coordinator-stopped",):
                c3, o3 = await b.ssh("grep -c service_healed /var/lib/sentinel/ledger.jsonl"); ok = int(o3.strip() or 0) > 0
            if ok and t in FILE:
                c3, o3 = await b.ssh(f"tail -n +{before + 1} /var/lib/sentinel/ledger.jsonl | grep config_restored | grep -c '{FILE[t]}'"); ok = int(o3.strip() or 0) > 0
            if ok:
                recovered = True; break
        elapsed = round(time.monotonic() - t0, 1)
        await asyncio.sleep(1)
        lines = [json.loads(l) for l in await b.ledger_lines()]
        types = [e["type"] for e in lines if e["type"] in ("daemon_started", "service_healed", "config_restored", "refvals_rejected")]
        # the repair must be about THIS file: an earlier repair of another file does not count
        if t in FILE:
            mine = [e for e in lines[before:] if e["type"] == "config_restored" and e["body"].get("file") == FILE[t]]
            types = [x for x in types if x != "config_restored"] + (["config_restored"] if mine else [])
        return {"target": t, "recovered": recovered, "recovery_s": elapsed, "record_types": types[-6:], "ledger_before": before, "ledger_after": len(lines), "file": FILE.get(t)}

    async def verify(self, ctx, p):
        o = ctx.outputs; t = p["target"]; a = [Assertion("the BMC repaired itself", o["recovered"], f"not repaired within {p['wait_s']} s")]
        a.append(Assertion("the earlier evidence is still there (the ledger only grew)", o["ledger_after"] >= o["ledger_before"], f"{o['ledger_before']} -> {o['ledger_after']} entries"))
        if t in FILE:
            a.append(Assertion("the repair is in the ledger as config_restored", "config_restored" in o["record_types"], f"records: {o['record_types']}"))
        if t == "coordinator-stopped":
            a.append(Assertion("the repair is in the ledger as service_healed", "service_healed" in o["record_types"], f"records: {o['record_types']}"))
        if t == "coordinator-killed":
            a.append(Assertion("the Coordinator started again and said so in the ledger", "daemon_started" in o["record_types"], f"records: {o['record_types']}"))
        return a
