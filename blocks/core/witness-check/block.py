"""core/witness-check — attack the BMC's ledger and see whether the independent witness notices. Plain English: tear pages out at the branch, head office keeps them.
README: blocks/core/witness-check/README.md"""
import asyncio, json, time
from sentinel.sdk import Assertion, Block

LEDGER = "/var/lib/sentinel/ledger.jsonl"
KEY = "/var/lib/sentinel/ledger.key"
UNIT = "sentinel-coordinator.service"


class Impl(Block):
    async def _ledger_size(self, b):
        code, out = await b.ssh(f"wc -l < {LEDGER} 2>/dev/null || echo 0")
        try: return int(out.strip().split()[-1])
        except Exception: return 0

    async def run(self, ctx, p):
        b = ctx.bench; a = p["action"]; w = getattr(b, "witness", None)
        ctx.emit(title_plain=f"Action on the BMC's ledger: {a}", result=a, frm="operator", to="ledger", kind="send", ref=f"witness-check:{a}",
                 plain="Someone with root on the BMC does this to the evidence ledger; the independent witness holds its own copy and should notice.",
                 detail_eng={"start": "witness started, address written to /etc/sentinel/witness.conf", "restart": "systemctl restart sentinel-coordinator",
                             "stop": "systemctl stop sentinel-coordinator (the healer restarts it later)", "delete-ledger": f"stop, rm {LEDGER} (+ .checkpoint), start",
                             "delete-ledger-and-key": f"stop, rm {LEDGER} {KEY}, start", "truncate": f"stop, drop the last 10 lines of {LEDGER}, start", "acknowledge": "a person acknowledges the witness alarms"}[a])
        if a == "start":
            w = await b.start_witness(silence_limit_s=p["silence_s"])
        elif w is None:
            raise RuntimeError("the witness is not running: use action start first")
        elif a == "restart":
            await b.ssh(f"systemctl restart {UNIT}")
        elif a == "stop":
            await b.ssh(f"systemctl stop {UNIT}")
        elif a == "delete-ledger":
            await b.ssh(f"systemctl stop {UNIT}; rm -f {LEDGER} {LEDGER}.checkpoint; systemctl start {UNIT}")
        elif a == "delete-ledger-and-key":
            await b.ssh(f"systemctl stop {UNIT}; rm -f {LEDGER} {LEDGER}.checkpoint {KEY}; systemctl start {UNIT}")
        elif a == "truncate":
            before = await self._ledger_size(b)
            # BusyBox head has no negative counts: work out the number of lines to keep first
            await b.ssh(f"systemctl stop {UNIT}; n=$(wc -l < {LEDGER}); head -n $((n-10)) {LEDGER} > {LEDGER}.cut && mv {LEDGER}.cut {LEDGER}; rm -f {LEDGER}.checkpoint; systemctl start {UNIT}")
            if await self._ledger_size(b) >= before:       # the cut must really have happened, or the test proves nothing
                raise RuntimeError(f"the ledger was not shortened ({before} lines before)")
        elif a == "acknowledge":
            w.ack()
        want = p["expect"]; t0 = time.monotonic(); matched = False; st = w.state(); latency = None
        while time.monotonic() - t0 < p["wait_s"]:
            st = w.state()
            kinds = [x["kind"] for x in st["alarms"]]
            if want == "ok": matched = (not st["tamper"]) and (not st["silent"]) and st["size"] >= 1 and (a != "start" or st["size"] >= await self._ledger_size(b) - 3)
            elif want == "silent": matched = st["silent"] and not st["tamper"]
            elif want == "clear": matched = not st["tamper"]
            elif want.startswith("tamper:"): matched = want[7:] in kinds
            elif want == "tamper": matched = st["tamper"]
            if matched:
                latency = round(time.monotonic() - t0, 1); break
            await asyncio.sleep(1)
        # the witness's own copy must still be a valid ledger (every line, link and signed checkpoint verifies): that is what it is for. It is saved next to the run.
        copy_ok, copy_n = None, len(w.entries)
        if w.entries:
            from sentinel import ledger_verify as LV
            lines = [json.dumps(e, sort_keys=True, separators=(",", ":")) for e in w.entries]
            try: (ctx.run_dir / "witness-copy.jsonl").write_text("\n".join(lines) + "\n")
            except Exception: pass
            res = LV.verify(lines, w.pub_hex)
            copy_ok = bool(res.ok)
        return {"action": a, "seconds_to_match": latency, "copy_verifies": copy_ok, "copy_entries": copy_n, "witness_size": st["size"], "ledger_size": await self._ledger_size(b), "alarms": [x["kind"] for x in st["alarms"]], "silent": st["silent"], "tamper": st["tamper"], "matched": matched}

    async def verify(self, ctx, p):
        o = ctx.outputs
        a = [Assertion(f"the witness shows '{p['expect']}'", o["matched"], f"witness holds {o['witness_size']} entries, BMC ledger has {o['ledger_size']}; alarms {o['alarms']}; silent={o['silent']}")]
        if p["expect"].startswith("tamper"):
            a.append(Assertion("the witness kept its copy of the history (it did not shrink)", o["witness_size"] >= 5, f"witness holds {o['witness_size']}"))
            a.append(Assertion("the witness's copy is itself a valid ledger (every line, link and signed checkpoint verifies)", o["copy_verifies"] is True, f"{o['copy_entries']} entries; verifies={o['copy_verifies']}"))
        return a
