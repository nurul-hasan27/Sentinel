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
    m = re.search(r"take[s]?(?: up)? ([\d.]+)\s*([KMGT]?)", line)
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


# P09 dev. 30: the journal is judged against the image's own cap (journald RuntimeMaxUse, else SystemMaxUse, read from the BMC at stop), and file handles
# per program must not climb: inside a judged boot the median of the last 10 % of samples may exceed the first 10 % by at most FD_SLACK handles, and from the
# first boot's start to the last boot's start likewise. PLAN.md names no number for handles; FD_SLACK = 5 is our choice (handle counts are small integers).
FD_SLACK = 5
JOURNAL_CAP = ("grep -hs '^RuntimeMaxUse\\|^SystemMaxUse' /usr/lib/systemd/journald.conf.d/*.conf /etc/systemd/journald.conf "
               "/etc/systemd/journald.conf.d/*.conf /run/systemd/journald.conf.d/*.conf 2>/dev/null")


def parse_size(v: str) -> int | None:
    """journald size ("64M", "1G", "512K", "1048576") to bytes; None if absent or not a plain size (a percentage, say)."""
    m = re.fullmatch(r"\s*(\d+(?:\.\d+)?)\s*([KMGTPE]?)i?B?\s*", v or "", re.I)
    if not m: return None
    return int(float(m.group(1)) * 1024 ** "_KMGTPE".index((m.group(2) or "_").upper()))


def journal_cap(conf_lines: str) -> int | None:
    """The last RuntimeMaxUse wins (the BMC's journal lives in /run, RAM-backed); SystemMaxUse only when no RuntimeMaxUse is set."""
    rt = [l.split("=", 1)[1] for l in conf_lines.splitlines() if l.startswith("RuntimeMaxUse=")]
    sy = [l.split("=", 1)[1] for l in conf_lines.splitlines() if l.startswith("SystemMaxUse=")]
    return parse_size((rt or sy or [""])[-1])


def _fd_rise(series: list[int]) -> float:
    k = max(3, len(series) // 10)
    return statistics.median(series[-k:]) - statistics.median(series[:k])


def _growth(series: list[float]) -> float:
    k = max(3, len(series) // 10)
    first = statistics.median(series[:k]); last = statistics.median(series[-k:])
    return (last - first) / first * 100.0 if first else 0.0


def summarise(samples: list[dict], max_growth_pct=5.0, min_hours=4.0, allow_restarts: set | None = None, journal_cap_bytes: int | None = None, fd_slack: int = FD_SLACK) -> dict:
    """Per-service numbers and the verdicts. A BMC restart starts a new memory history, so growth is judged inside one boot (only boots that lasted at least min_hours),
    and, when there were 3 or more boots, also from the first boot's start to the last boot's start (what builds up across restarts). Short-lived per-connection units (dropbear@...) are left out."""
    allow_restarts = allow_restarts or set()
    if not samples: return {"samples": 0, "hours": 0, "units": {}, "restarts": {}, "oom_lines": 0, "journal_bytes": None, "worst_growth_pct": 0.0, "growth_judged": False, "boot_changes": 0}
    hours = (samples[-1]["t"] - samples[0]["t"]) / 3600.0
    boots: list[list[dict]] = []
    for smp in samples:
        if not boots or (smp["boot_id"] and boots[-1][-1]["boot_id"] and smp["boot_id"] != boots[-1][-1]["boot_id"]): boots.append([])
        boots[-1].append(smp)
    long_boots = [g for g in boots if (g[-1]["t"] - g[0]["t"]) / 3600.0 >= min_hours and len(g) >= 6]
    judged = bool(long_boots); across = len(boots) >= 3
    units, restarts, worst, worst_across = {}, {}, 0.0, 0.0
    worst_fd, worst_fd_across = 0.0, 0
    names = sorted({u for s in samples for u in s["units"] if not u.startswith("dropbear@")})
    for u in names:
        series = [s["units"][u]["pss_kb"] for s in samples if u in s["units"]]
        g = _growth(series) if len(series) >= 6 else 0.0
        e = {"first_median_kb": statistics.median(series[:max(3, len(series) // 10)]), "last_median_kb": statistics.median(series[-max(3, len(series) // 10):]), "growth_pct": round(g, 2), "samples": len(series),
             "max_fds": max(s["units"][u]["fds"] for s in samples if u in s["units"])}
        per_boot = [_growth([s["units"][u]["pss_kb"] for s in g if u in s["units"]]) for g in long_boots if sum(u in s["units"] for s in g) >= 6]
        if per_boot: e["worst_in_boot_growth_pct"] = round(max(per_boot), 2); worst = max(worst, max(per_boot))
        starts = [g[0]["units"][u]["pss_kb"] for g in boots if u in g[0]["units"]]
        if across and len(starts) >= 3:
            e["boot_start_first_kb"], e["boot_start_last_kb"] = starts[0], starts[-1]; e["across_boots_growth_pct"] = round((starts[-1] - starts[0]) / starts[0] * 100.0, 2) if starts[0] else 0.0
            worst_across = max(worst_across, e["across_boots_growth_pct"])
        fd_in = [_fd_rise([s["units"][u]["fds"] for s in g if u in s["units"]]) for g in long_boots if sum(u in s["units"] for s in g) >= 6]
        if fd_in: e["worst_in_boot_fd_rise"] = max(fd_in); worst_fd = max(worst_fd, max(fd_in))
        fd_starts = [g[0]["units"][u]["fds"] for g in boots if u in g[0]["units"]]
        if across and len(fd_starts) >= 3:
            e["fd_start_first"], e["fd_start_last"] = fd_starts[0], fd_starts[-1]; worst_fd_across = max(worst_fd_across, fd_starts[-1] - fd_starts[0])
        units[u] = e
        # restarts: the counter starts again at 0 in each boot, so count the rise inside each boot
        rise = sum(max(r) - r[0] for r in ([s["units"][u]["restarts"] for s in g if u in s["units"]] for g in boots) if r)
        if rise and u not in allow_restarts: restarts[u] = rise
    return {"samples": len(samples), "hours": round(hours, 2), "units": units, "restarts": restarts, "oom_lines": max(s["oom"] for s in samples),
            "journal_bytes": samples[-1]["journal_bytes"], "journal_bytes_max": max([s["journal_bytes"] or 0 for s in samples]),
            "worst_growth_pct": round(worst, 2), "growth_judged": judged, "max_growth_pct": max_growth_pct, "boots": len(boots), "across_boots_judged": across,
            "worst_across_boots_growth_pct": round(worst_across, 2), "boot_changes": len({s["boot_id"] for s in samples if s["boot_id"]}) - 1,
            "journal_cap_bytes": journal_cap_bytes, "journal_under_cap": (max([s["journal_bytes"] or 0 for s in samples]) <= journal_cap_bytes) if journal_cap_bytes else None,
            "fd_slack": fd_slack, "worst_in_boot_fd_rise": worst_fd, "worst_across_boots_fd_rise": worst_fd_across}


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
        _, conf = await b.ssh(JOURNAL_CAP)
        cap = parse_size(p["journal_cap"]) if p.get("journal_cap", "auto") != "auto" else journal_cap(conf)
        sm = summarise(st["samples"], p["max_growth_pct"], p["min_hours_for_growth"], {x for x in p["allow_restarts"].split(",") if x}, journal_cap_bytes=cap)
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
        else: a.append(Assertion("growth inside one boot not judged: no boot lasted the minimum", True, f"{o['hours']} h in all; minimum {p['min_hours_for_growth']} h in one boot"))
        cap = sm.get("journal_cap_bytes")
        a.append(Assertion("the journal stayed under its cap", sm.get("journal_under_cap") is True, f"largest {sm.get('journal_bytes_max')} B, cap {cap} B" if cap else "no journald cap found on the image: not judged, so not passed"))
        if o["growth_judged"]: a.append(Assertion(f"no program's open file handles climbed by more than {sm.get('fd_slack')} inside one boot", sm.get("worst_in_boot_fd_rise", 0) <= sm.get("fd_slack", FD_SLACK), f"worst rise {sm.get('worst_in_boot_fd_rise')}"))
        if sm.get("across_boots_judged"): a.append(Assertion(f"no program started with more than {sm.get('fd_slack')} extra file handles at the last boot than at the first", sm.get("worst_across_boots_fd_rise", 0) <= sm.get("fd_slack", FD_SLACK), f"worst rise {sm.get('worst_across_boots_fd_rise')} over {sm.get('boots')} boots"))
        if sm.get("across_boots_judged"): a.append(Assertion(f"no program's memory at boot grew more than {p['max_growth_pct']} % from the first boot to the last", sm["worst_across_boots_growth_pct"] <= p["max_growth_pct"], f"worst {sm['worst_across_boots_growth_pct']} % over {sm['boots']} boots"))
        return a
