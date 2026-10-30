"""observe/soak-record — a long recorder of the BMC's programs (P09, B4). EMULATED BMC.
Plain English: a flight data recorder for the BMC's programs. README: blocks/observe/soak-record/README.md"""
import asyncio, json, re, statistics, time
from sentinel.sdk import Assertion, Block

SHOW = "systemctl show -p Id -p MainPID -p NRestarts $(systemctl list-units --type=service --state=running --no-legend --plain | awk '{print $1}') 2>&1"
PSS = ("for p in {pids}; do echo \"PSS $p $(awk '/^Pss:/{{s+=$2}} END{{print s+0}}' /proc/$p/smaps_rollup 2>/dev/null) $(ls /proc/$p/fd 2>/dev/null | wc -l)\"; done; "
       "echo \"MEM $(awk '/MemAvailable/{{print $2}}' /proc/meminfo) $(awk '/MemTotal/{{print $2}}' /proc/meminfo)\"; "
       "echo \"OOM $(dmesg 2>/dev/null | grep -ci 'out of memory\\|oom-kill')\"; echo \"JOURNAL $(journalctl --disk-usage 2>/dev/null)\"; echo \"BOOT $(cat /proc/sys/kernel/random/boot_id)\"")


def parse_show(text: str) -> dict:
    """{unit: (pid, restarts)} from `systemctl show -p Id -p MainPID -p NRestarts` output (blocks separated by blank lines)."""
    out = {}
    for blk in re.split(r"\n\s*\n", text.strip()):
        kv = dict(l.split("=", 1) for l in blk.splitlines() if "=" in l)
        if kv.get("Id") and kv.get("MainPID", "0").isdigit() and int(kv["MainPID"]) > 0:
            out[kv["Id"]] = (int(kv["MainPID"]), int(kv.get("NRestarts", "0") or 0))
    return out


def journal_bytes(line: str) -> int | None:
    m = re.search(r"take[s]? ([\d.]+)\s*([KMGT]?)", line)
    if not m: return None
    return int(float(m.group(1)) * {"": 1, "K": 1024, "M": 1024 ** 2, "G": 1024 ** 3, "T": 1024 ** 4}[m.group(2)])


def parse_sample(show_text: str, extra_text: str, t: float) -> dict:
    units = parse_show(show_text); s = {"t": round(t, 1), "units": {}, "mem_avail_kb": None, "mem_total_kb": None, "oom": 0, "journal_bytes": None, "boot_id": ""}
    pid_to_unit = {pid: u for u, (pid, _) in units.items()}
    for l in extra_text.splitlines():
        w = l.split()
        if not w: continue
        if w[0] == "PSS" and len(w) >= 4 and w[1].isdigit() and int(w[1]) in pid_to_unit:
            u = pid_to_unit[int(w[1])]; s["units"][u] = {"pid": int(w[1]), "restarts": units[u][1], "pss_kb": int(w[2]), "fds": int(w[3])}
        elif w[0] == "MEM" and len(w) >= 3: s["mem_avail_kb"], s["mem_total_kb"] = int(w[1]), int(w[2])
        elif w[0] == "OOM" and len(w) >= 2 and w[1].isdigit(): s["oom"] = int(w[1])
        elif w[0] == "JOURNAL": s["journal_bytes"] = journal_bytes(l)
        elif w[0] == "BOOT" and len(w) >= 2: s["boot_id"] = w[1]
    return s


def summarise(samples: list[dict], max_growth_pct=5.0, min_hours=4.0, allow_restarts: set | None = None) -> dict:
    """Per-service numbers and the verdicts. Growth is judged only if the run was at least min_hours long."""
    allow_restarts = allow_restarts or set()
    if not samples: return {"samples": 0, "hours": 0, "units": {}, "restarts": {}, "oom_lines": 0, "journal_bytes": None, "worst_growth_pct": 0.0, "growth_judged": False, "boot_changes": 0}
    hours = (samples[-1]["t"] - samples[0]["t"]) / 3600.0
    k = max(3, len(samples) // 10); judged = hours >= min_hours and len(samples) >= 2 * k
    units, restarts, worst = {}, {}, 0.0
    names = sorted({u for s in samples for u in s["units"]})
    for u in names:
        series = [s["units"][u]["pss_kb"] for s in samples if u in s["units"]]
        rs = [s["units"][u]["restarts"] for s in samples if u in s["units"]]
        first = statistics.median(series[:k]); last = statistics.median(series[-k:])
        g = (last - first) / first * 100.0 if first else 0.0
        units[u] = {"first_median_kb": first, "last_median_kb": last, "growth_pct": round(g, 2), "samples": len(series), "max_fds": max(s["units"][u]["fds"] for s in samples if u in s["units"])}
        if judged: worst = max(worst, g)
        if max(rs) > rs[0] and u not in allow_restarts: restarts[u] = max(rs) - rs[0]
    return {"samples": len(samples), "hours": round(hours, 2), "units": units, "restarts": restarts, "oom_lines": max(s["oom"] for s in samples),
            "journal_bytes": samples[-1]["journal_bytes"], "journal_bytes_max": max([s["journal_bytes"] or 0 for s in samples]),
            "worst_growth_pct": round(worst, 2), "growth_judged": judged, "max_growth_pct": max_growth_pct,
            "boot_changes": len({s["boot_id"] for s in samples if s["boot_id"]}) - 1}


async def take(b, t0: float) -> dict:
    _, show = await b.ssh(SHOW)
    pids = " ".join(str(p) for p, _ in parse_show(show).values()) or "1"
    _, extra = await b.ssh(PSS.format(pids=pids))
    return parse_sample(show, extra, time.monotonic() - t0)


class Impl(Block):
    async def run(self, ctx, p):
        b = ctx.bench
        if p["action"] == "start":
            t0 = time.monotonic(); f = ctx.run_dir / "soak.jsonl"; f.parent.mkdir(parents=True, exist_ok=True)
            st = {"t0": t0, "samples": [], "file": f, "errors": 0}
            async def loop():
                while True:
                    try:
                        s = await take(b, t0); st["samples"].append(s)
                        with f.open("a") as fh: fh.write(json.dumps(s) + "\n")
                    except asyncio.CancelledError: raise
                    except Exception: st["errors"] += 1
                    await asyncio.sleep(p["interval_s"])
            first = await take(b, t0); st["samples"].append(first); f.write_text(json.dumps(first) + "\n")
            st["task"] = asyncio.get_running_loop().create_task(loop()); b.__dict__["_soak"] = st
            ctx.emit(title_plain="The soak recorder is running", result=f"{len(first['units'])} programs, every {p['interval_s']} s", ref="soak:start", plain="From now on the BMC's programs are measured every minute, until the stop step.")
            return {"samples": 1, "hours": 0, "restarts": 0, "oom_lines": first["oom"], "journal_bytes": first["journal_bytes"] or 0, "worst_growth_pct": 0.0, "growth_judged": False}
        st = b.__dict__.get("_soak")
        if not st: raise RuntimeError(f"observe/soak-record {p['action']} without a start in this run")
        if p["action"] == "wait":
            await asyncio.sleep(p["idle_s"])
            return {"samples": len(st["samples"]), "hours": 0, "restarts": 0, "oom_lines": 0, "journal_bytes": 0, "worst_growth_pct": 0.0, "growth_judged": False}
        st["task"].cancel()
        try: await st["task"]
        except asyncio.CancelledError: pass
        s = await take(b, st["t0"]); st["samples"].append(s)
        with st["file"].open("a") as fh: fh.write(json.dumps(s) + "\n")
        sm = summarise(st["samples"], p["max_growth_pct"], p["min_hours_for_growth"], {x for x in p["allow_restarts"].split(",") if x})
        sm["sample_errors"] = st["errors"]
        (ctx.run_dir / "soak-summary.json").write_text(json.dumps(sm, indent=1))
        b.__dict__["_soak"] = None
        ctx.emit(title_plain="The soak recorder stopped", result=f"{sm['samples']} samples over {sm['hours']} h; restarts {sm['restarts'] or 'none'}; OOM lines {sm['oom_lines']}", ref="soak:stop", plain="The record is saved with a summary of what grew, what restarted and what could not be judged.")
        ctx.__dict__["_sm"] = sm
        return {"samples": sm["samples"], "hours": sm["hours"], "restarts": sum(sm["restarts"].values()), "oom_lines": sm["oom_lines"], "journal_bytes": sm["journal_bytes"] or 0, "worst_growth_pct": sm["worst_growth_pct"], "growth_judged": sm["growth_judged"]}

    async def verify(self, ctx, p):
        if p["action"] in ("start", "wait"): return [Assertion("the recorder has samples", ctx.outputs["samples"] >= 1, "")]
        o = ctx.outputs; sm = ctx.__dict__.get("_sm", {})
        a = [Assertion("no program restarted that was not expected", o["restarts"] == 0, f"restarts {sm.get('restarts')}"),
             Assertion("no out-of-memory line in the kernel log", o["oom_lines"] == 0, f"{o['oom_lines']} lines")]
        if o["growth_judged"]: a.append(Assertion(f"no program's memory grew more than {p['max_growth_pct']} %", o["worst_growth_pct"] <= p["max_growth_pct"], f"worst {o['worst_growth_pct']} %"))
        else: a.append(Assertion("growth not judged: the run was shorter than the minimum", True, f"{o['hours']} h of {p['min_hours_for_growth']} h"))
        return a
