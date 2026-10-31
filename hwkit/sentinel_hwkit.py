"""hwkit/sentinel_hwkit.py — hardware validation kit for a Sentinel BMC image (P09 Stage C). Dry-run proven on the EMULATOR only.
Plain English: a checklist you can run from a laptop against a BMC board: is it the right image, does the Redfish tree validate, do the power
numbers agree, does it stay up for a while, does it survive power cuts. It refuses to call a result "real hardware" unless a person says which
board it was and nothing shows an emulator. Docs: docs/hardware-kit/README.md. ADR: docs/adr/0052-hardware-kit.md.

Usage: python3 hwkit/sentinel_hwkit.py <preflight|redfish-validate|power-diff|soak|power-cycle|report|all> --target HOST [options]
Every command writes JSON into --out (default runs/hwkit-<time>/). Nothing here changes the BMC except `power-cycle` (it cuts power through YOUR commands).
"""
import argparse, asyncio, importlib.util, json, os, pathlib, shutil, subprocess, sys, time

ROOT = pathlib.Path(__file__).resolve().parent.parent
BANNER_EMU = "EMULATOR DRY RUN. NOT A HARDWARE RESULT. Nothing here shows the image works on a real board."
BANNER_UNVERIFIED = "NOT A HARDWARE RESULT: no board name, operator and serial were given (or the target looks like an emulator)."
EMU_SIGNS = ("qemu",)      # the only word used as a sign. Found in the dry run: QEMU's AST2600 EVB model shows the SAME device-tree name as a real EVB and its boot log has no "qemu", so software on the BMC cannot tell the two apart. The proof of real hardware is therefore human (see the README).


def load_soak_module():
    p = ROOT / "blocks" / "observe" / "soak-record" / "block.py"
    spec = importlib.util.spec_from_file_location("soak_record_block", p)
    sys.path.insert(0, str(ROOT / "orchestrator"))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


class Target:
    """SSH and Redfish access to one BMC."""
    def __init__(self, a):
        self.host, self.ssh_port, self.https_port = a.target, a.ssh_port, a.https_port
        self.user = a.user
        self.password = os.environ.get("HWKIT_PASSWORD") or (pathlib.Path(a.password_file).read_text().strip() if a.password_file else None)
        if self.password is None: raise SystemExit("give the BMC password in HWKIT_PASSWORD or --password-file (the kit never stores it)")
        self.conn = None

    async def open(self, timeout=30):
        import asyncssh
        self.conn = await asyncssh.connect(self.host, port=self.ssh_port, username=self.user, password=self.password, known_hosts=None, login_timeout=timeout, connect_timeout=timeout)

    async def ssh(self, cmd, timeout=60):
        if self.conn is None: await self.open()
        r = await asyncio.wait_for(self.conn.run(cmd, check=False), timeout)
        return r.exit_status, (r.stdout or "") + (r.stderr or "")

    async def close(self):
        if self.conn: self.conn.close(); self.conn = None

    def client(self):
        import httpx
        return httpx.AsyncClient(base_url=f"https://{self.host}:{self.https_port}", auth=(self.user, self.password), verify=False, timeout=60)

    def is_loopback(self): return self.host in ("127.0.0.1", "localhost", "::1")


def stamp(r, a):
    """Every result says what kind of evidence it is."""
    r["kind"] = "emulator-dry-run" if a.dry_run else "unverified-target"
    r["banner"] = BANNER_EMU if a.dry_run else BANNER_UNVERIFIED
    r["time"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    return r


def hardware_claim(a, emu_signs, loopback):
    """The only way a result may say 'real hardware': a person names the board, themselves and the serial, it is not a dry run, the target is not loopback, and no emulator sign was seen.
    Even then the wording is 'claimed by the operator': the kit cannot prove a machine is real."""
    if a.dry_run or loopback or emu_signs: return None
    if a.board and a.operator and a.serial: return {"board": a.board, "operator": a.operator, "serial": a.serial, "wording": "real hardware, claimed by the operator; not proven by the kit"}
    return None


async def cmd_preflight(a, t, out):
    r = {"step": "preflight", "checks": []}
    def add(name, ok, detail): r["checks"].append({"name": name, "ok": bool(ok), "detail": detail})
    code, osr = await t.ssh("cat /etc/os-release; md5sum /usr/bin/sentinel-coordinator 2>&1; uname -a; cat /proc/device-tree/model 2>/dev/null; echo; cat /proc/device-tree/compatible 2>/dev/null | tr '\\0' ' '")
    add("ssh login works", code == 0, osr.splitlines()[0] if osr else "")
    md5 = next((l.split()[0] for l in osr.splitlines() if "sentinel-coordinator" in l and len(l.split()[0]) == 32), None)
    r["coordinator_md5"] = md5
    if a.expect_md5: add("Coordinator program matches the expected build", md5 is not None and md5.startswith(a.expect_md5), f"found {md5}, expected prefix {a.expect_md5}")
    else: add("Coordinator program present", md5 is not None, f"md5 {md5}; no --expect-md5 given, so the build is not checked")
    code, dm = await t.ssh("dmesg 2>/dev/null | head -n 400; cat /proc/cpuinfo 2>/dev/null | head -n 30")
    low = (osr + dm).lower()
    signs = sorted({w for w in EMU_SIGNS if w in low})
    r["emulator_signs_seen"] = signs
    add("no 'qemu' in the boot log or device tree (weak: see note)", not signs, "saw: " + (", ".join(signs) or "none"))
    async with t.client() as c:
        resp = await c.get("/redfish/v1/")
        add("Redfish service root answers", resp.status_code == 200, f"HTTP {resp.status_code}")
        r["redfish_version"] = (resp.json().get("RedfishVersion") if resp.status_code == 200 else None)
    code, df = await t.ssh("df -k /var /tmp 2>&1 | tail -n 3; systemctl --failed --no-legend 2>&1 | head -n 20")
    r["df_and_failed_units"] = df
    add("no failed systemd units", "failed" not in df.split("\n", 3)[-1].lower() and ".service" not in df.split("\n", 3)[-1], df.strip()[-200:])
    code, tm = await t.ssh("date -u +%s")
    try: skew = abs(int(tm.strip().splitlines()[-1]) - int(time.time()))
    except Exception: skew = None
    add("BMC clock within 120 s of this computer", skew is not None and skew <= 120, f"skew {skew} s")
    r["hardware_claim"] = hardware_claim(a, signs, t.is_loopback())
    r["hardware_claim_refused_because"] = None if r["hardware_claim"] else ("dry run" if a.dry_run else "loopback target" if t.is_loopback() else "emulator sign seen" if signs else "board, operator and serial not all given")
    r["ok"] = all(c["ok"] for c in r["checks"])
    r["note"] = "the kit cannot tell QEMU's AST2600 EVB from a real one by looking inside the BMC (dry-run finding), so a passing 'no emulator sign' check is NOT evidence of real hardware"
    return r


async def cmd_redfish_validate(a, t, out):
    """DMTF Redfish-Service-Validator, if installed. Not installed = SKIPPED, never a pass."""
    exe = shutil.which("rf_service_validator") or shutil.which("RedfishServiceValidator.py") or a.validator
    r = {"step": "redfish-validate", "validator": exe}
    if not exe:
        r.update(status="SKIPPED", ok=False, reason="DMTF Redfish-Service-Validator is not installed here (pip install redfish_service_validator). Install it on the laptop that runs the kit; a skipped step is not a pass.")
        return r
    d = out / "redfish-validator"; d.mkdir(exist_ok=True)
    cmd = [exe, "--ip", f"https://{t.host}:{t.https_port}", "--user", t.user, "--password", t.password, "--logdir", str(d), "--nochkcert"] if exe.endswith(("rf_service_validator", "RedfishServiceValidator.py")) else [exe]
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=1800)
    r.update(status="RAN", exit_code=p.returncode, ok=p.returncode == 0, tail=(p.stdout + p.stderr)[-1500:].replace(t.password, "***"))
    return r


async def cmd_power_diff(a, t, out):
    """Monitoring page (OpenMetrics on the BMC's loopback port 9101) against Redfish PowerWatts, within --tolerance-pct."""
    r = {"step": "power-diff"}
    code, raw = await t.ssh("bash -c 'exec 3<>/dev/tcp/127.0.0.1/9101; printf \"GET /metrics HTTP/1.1\\r\\nHost: bmc\\r\\nConnection: close\\r\\n\\r\\n\" >&3; cat <&3' 2>&1")
    body = raw.replace("\r", "").split("\n\n", 1)[-1]
    from prometheus_client.openmetrics.parser import text_string_to_metric_families
    watts = None; parse_error = None
    try:
        for fam in text_string_to_metric_families(body):
            for s in fam.samples:
                if "power" in s.name and "watt" in s.name and watts is None: watts = float(s.value)
    except Exception as e: parse_error = str(e)[:200]
    rf = None
    async with t.client() as c:
        for chassis in a.chassis:
            resp = await c.get(f"/redfish/v1/Chassis/{chassis}/EnvironmentMetrics")
            if resp.status_code == 200 and (resp.json().get("PowerWatts") or {}).get("Reading") is not None:
                rf = float(resp.json()["PowerWatts"]["Reading"]); r["chassis"] = chassis; break
    r.update(metrics_watts=watts, redfish_watts=rf, parse_error=parse_error)
    if watts is None or rf is None:
        r.update(status="NOT AVAILABLE", ok=False, reason="no power reading on one side. On real hardware this needs real power sensors on D-Bus; the emulator uses a MODEL, so a pass here says nothing about real power.")
        return r
    tol = max(abs(watts) * a.tolerance_pct / 100.0, 1.0)
    r.update(status="COMPARED", diff_w=round(abs(rf - watts), 2), tolerance_w=round(tol, 2), ok=abs(rf - watts) <= tol, power_source=("MODEL (emulator)" if a.dry_run else "sensor reading as reported by the BMC"))
    return r


class _Bench:
    def __init__(self, t): self.t = t
    async def ssh(self, cmd): return await self.t.ssh(cmd)


async def cmd_soak(a, t, out):
    """Sample the BMC for --minutes and judge growth with the same recorder logic as the 24 h soak. Short runs are labelled: growth is only judged from 4 h on."""
    m = load_soak_module()
    samples = []; t0 = time.monotonic(); b = _Bench(t)
    while time.monotonic() - t0 < a.minutes * 60:
        try: samples.append(await m.take(b, time.monotonic() - t0))
        except Exception as e: samples.append({"t": time.monotonic() - t0, "error": str(e)[:150]})
        await asyncio.sleep(a.interval_s)
    good = [s for s in samples if "error" not in s]
    (out / "soak.jsonl").write_text("\n".join(json.dumps(s) for s in samples))
    r = {"step": "soak", "minutes": a.minutes, "samples": len(samples), "samples_ok": len(good)}
    if len(good) >= 2:
        s = m.summarise(good, max_growth_pct=5.0, min_hours=4.0)
        r["summary"] = {k: s[k] for k in s if k in ("restarts", "oom_lines", "boots", "growth_judged", "worst_growth_pct", "assertions", "failures") or k.startswith("worst")}
        r["summary_full_keys"] = sorted(s.keys())
    r["growth_judged"] = a.minutes >= 240
    r["ok"] = len(good) >= 2 and not any("OOM" in json.dumps(s) for s in good[-1:])
    r["note"] = "growth is NOT judged below 4 h (a short run only shows the recorder works)" if not r["growth_judged"] else "growth judged per boot as in the 24 h soak"
    return r


async def wait_up(t, timeout):
    t0 = time.monotonic()
    while time.monotonic() - t0 < timeout:
        try:
            await t.close(); await t.open(timeout=15)
            async with t.client() as c:
                if (await c.get("/redfish/v1/")).status_code == 200: return round(time.monotonic() - t0, 1)
        except Exception: pass
        await asyncio.sleep(5)
    return None


async def cmd_power_cycle(a, t, out):
    """Cut and restore power --cycles times through YOUR commands (--off-cmd, --on-cmd: a PDU, a smart plug, or bench/qemu-local.sh in a dry run).
    Per cycle: time until SSH and Redfish answer, failed units, and whether the evidence ledger kept at least its earlier number of lines (a cut that loses evidence fails). Chain verification is done off the BMC (see the checklist)."""
    r = {"step": "power-cycle", "cycles": []}
    if not (a.off_cmd and a.on_cmd):
        r.update(status="NOT RUN", ok=False, reason="give --off-cmd and --on-cmd (for example your PDU or smart-plug commands). The kit never guesses how to cut power."); return r
    code, lc0 = await t.ssh("wc -l < /var/lib/sentinel/ledger.jsonl 2>/dev/null || echo 0")
    try: ledger_before = int(lc0.strip())
    except ValueError: ledger_before = 0
    r["ledger_lines_before"] = ledger_before
    for i in range(a.cycles):
        c = {"n": i + 1}
        subprocess.run(a.off_cmd, shell=True, check=False, capture_output=True, timeout=120); await t.close(); time.sleep(a.off_s)
        subprocess.run(a.on_cmd, shell=True, check=False, capture_output=True, timeout=120)
        c["up_after_s"] = await wait_up(t, a.boot_timeout_s)
        if c["up_after_s"] is not None:
            code, f = await t.ssh("systemctl --failed --no-legend 2>&1 | head -n 10")
            c["failed_units"] = f.strip()
            code, lc = await t.ssh("wc -l < /var/lib/sentinel/ledger.jsonl 2>/dev/null || echo none")
            c["ledger_lines"] = lc.strip()
            try: c["ledger_kept"] = int(c["ledger_lines"]) >= ledger_before
            except ValueError: c["ledger_kept"] = None
        r["cycles"].append(c)
    ok = all(c.get("up_after_s") is not None and not c.get("failed_units") and c.get("ledger_kept") is not False for c in r["cycles"])
    r.update(ok=ok, status="RAN")
    return r


def write_report(out, a):
    res = {p.stem: json.loads(p.read_text()) for p in sorted(out.glob("step-*.json"))}
    pre = res.get("step-preflight", {})
    claim = pre.get("hardware_claim")
    lines = ["# Sentinel hardware kit result", "", "**" + (BANNER_EMU if a.dry_run else (claim["wording"] if claim else BANNER_UNVERIFIED)) + "**", ""]
    if claim: lines += [f"Board: {claim['board']} · operator: {claim['operator']} · serial: {claim['serial']}", ""]
    lines += ["| Step | Result | Detail |", "|---|---|---|"]
    for k, v in res.items():
        st = v.get("status") or ("PASS" if v.get("ok") else "FAIL")
        if v.get("status") in ("COMPARED", "RAN"): st = "PASS" if v.get("ok") else "FAIL"
        lines.append(f"| {v.get('step', k)} | {st} | {json.dumps({x: v[x] for x in v if x in ('reason', 'note', 'diff_w', 'tolerance_w', 'samples_ok', 'minutes', 'power_source')})[:200]} |")
    lines += ["", "Manual items (flash and restore, photos of the board, serial number, wiring) are in docs/hardware-kit/CHECKLIST.md and are NOT checked by this script.", ""]
    lines += ["Rule: a step that was skipped, not run or not available is shown as such and never as PASS."]
    (out / "REPORT.md").write_text("\n".join(lines))
    allres = {"kind": "emulator-dry-run" if a.dry_run else ("hardware-claimed" if claim else "unverified-target"), "hardware_claim": claim, "steps": {k: {x: v.get(x) for x in ("step", "ok", "status")} for k, v in res.items()}}
    (out / "result.json").write_text(json.dumps(allres, indent=1))
    return allres


COMMANDS = {"preflight": cmd_preflight, "redfish-validate": cmd_redfish_validate, "power-diff": cmd_power_diff, "soak": cmd_soak, "power-cycle": cmd_power_cycle}


async def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("command", choices=list(COMMANDS) + ["report", "all"])
    ap.add_argument("--target", required=True, help="BMC address (for the emulator: 127.0.0.1)")
    ap.add_argument("--ssh-port", type=int, default=22); ap.add_argument("--https-port", type=int, default=443)
    ap.add_argument("--user", default="root"); ap.add_argument("--password-file")
    ap.add_argument("--out"); ap.add_argument("--dry-run", action="store_true", help="the target is the emulator: results are labelled EMULATOR DRY RUN")
    ap.add_argument("--board"); ap.add_argument("--operator"); ap.add_argument("--serial")
    ap.add_argument("--expect-md5", help="first digits of the Coordinator program's md5 for the build under test")
    ap.add_argument("--chassis", nargs="*", default=["chassis", "AI_Tray", "Tray", "1"]); ap.add_argument("--tolerance-pct", type=float, default=5.0)
    ap.add_argument("--validator"); ap.add_argument("--minutes", type=float, default=2.0); ap.add_argument("--interval-s", type=float, default=20.0)
    ap.add_argument("--cycles", type=int, default=3); ap.add_argument("--off-cmd"); ap.add_argument("--on-cmd"); ap.add_argument("--off-s", type=float, default=5.0); ap.add_argument("--boot-timeout-s", type=float, default=600.0)
    a = ap.parse_args()
    out = pathlib.Path(a.out or ROOT / "runs" / time.strftime("hwkit-%Y%m%dT%H%M%S")); out.mkdir(parents=True, exist_ok=True)
    t = Target(a)
    names = list(COMMANDS) if a.command == "all" else ([] if a.command == "report" else [a.command])
    try:
        for n in names:
            print(f"== {n}", flush=True)
            try: r = await COMMANDS[n](a, t, out)
            except Exception as e: r = {"step": n, "ok": False, "status": "ERROR", "error": f"{type(e).__name__}: {e}"[:300]}
            stamp(r, a)
            (out / f"step-{n}.json").write_text(json.dumps(r, indent=1, default=str))
            print(f"   -> {r.get('status') or ('PASS' if r.get('ok') else 'FAIL')}", flush=True)
    finally:
        await t.close()
    allres = write_report(out, a)
    print(f"\n{allres['kind'].upper()}: report in {out}/REPORT.md")


if __name__ == "__main__":
    asyncio.run(main())
