"""lifecycle/bmc-self-update — restart the BMC as a self-update would and measure the blind window (BENCH-EMULATED, MODEL rack).
Plain English: the night-watchman shift swap, with and without a handover note. README: blocks/lifecycle/bmc-self-update/README.md"""
import asyncio, json, time
from sentinel.sdk import Assertion, Block
from sentinel import bench as B
from sentinel.thermal_record import write_thermal

LABEL = "bench-emulated restart (same image) and model rack: not a real update-manager test; fan behaviour during a real reset is unverified"


def parse_ts(s):
    import calendar
    return calendar.timegm(time.strptime(s[:19], "%Y-%m-%dT%H:%M:%S"))


class Impl(Block):
    async def run(self, ctx, p):
        b = ctx.bench
        svc = getattr(b, "thermal", None); cdu = getattr(b, "cdu", None)
        if svc is None or cdu is None: raise RuntimeError("start facility/thermal-plant and facility/cdu first")
        out = {"prepared": False, "prepare_verdict": None, "rack_armed": False, "leak_injected": False, "leak_seq": None, "model": True}
        seq_before = len(cdu.cdu.log)
        if p["prepare"]:
            r = (await b.coord_call("PrepareBlindWindow", "s", p["reason"]))[0]   # busctl returns the reply as one row
            verdict, rule, text, cursor, armed, detail, idx = r[0], r[1], r[2], r[3], r[4], r[5], r[6]
            out.update(prepared=(verdict == "allow" and bool(armed)), prepare_verdict=verdict, rack_armed=bool(armed))
            ctx.emit(title_plain=f"The Coordinator prepares for the restart: {verdict}" + (", rack armed" if armed else ""), result=f"cursor {cursor}", frm="coord", to="thermal-plant", kind="decision",
                     ref="bmc-self-update:prepare", plain="Before the restart the Coordinator asks its rules whether it may, notes where the cooling unit's log has got, and tells the rack to hold a safe fan setting and watch for silence. " + LABEL,
                     detail_eng=f"rule {rule}: {text}; {detail}".strip(), status="ok" if verdict == "allow" and armed else "fail")
            if verdict != "allow":
                out.update(self._empty(svc)); return out
        else:
            ctx.emit(title_plain="No preparation: the BMC is simply restarted (the classic way)", result="no handover", frm="operator", to="bmc", kind="send", ref="bmc-self-update:classic",
                     plain="The BMC is restarted without telling the rack or noting the log position. " + LABEL)
        for pr in [x for x in b.probes if x.name in ("journal", "dbus")]:
            await pr.stop(); b.probes.remove(pr)
        t_cmd = time.monotonic()
        marks = {"restart_s": svc.state()["plant"]["model_time_s"]}
        if out["prepared"]: marks["prepared_s"] = marks["restart_s"]
        try: await b.conn.run("systemctl reboot", check=False, timeout=5)
        except Exception: pass
        ctx.emit(title_plain="The BMC restart begins (same image; a real self-update would also write the new image first)", result="reboot", frm="operator", to="bmc", kind="send", ref="bmc-self-update:reboot",
                 plain="From here until the web interface answers again nobody is watching the fans, pumps or leak sensors. " + LABEL)
        down = {"redfish": None, "ssh": None}; up = {"redfish": None, "ssh": None}
        deadline = t_cmd + p["timeout_s"]
        async def probe_redfish():
            try: r = await b.redfish.client.get("/redfish/v1", timeout=2); return r.status_code == 200
            except Exception: return False
        async def probe_ssh():
            try:
                import asyncssh
                c = await asyncio.wait_for(asyncssh.connect("127.0.0.1", port=b.c["ssh_port"], username=b.c["bmc_user"], password=b.c["bmc_password"], known_hosts=None), 3); c.close(); return True
            except Exception: return False
        while time.monotonic() < deadline and not (up["redfish"] and up["ssh"]):
            now = time.monotonic()
            if p["leak_at_s"] and not out["leak_injected"] and now - t_cmd >= p["leak_at_s"]:
                cdu.cdu.set_leak("Moisture", "Critical"); out["leak_injected"] = True; out["leak_seq"] = len(cdu.cdu.log)
                ctx.emit(title_plain="A leak starts in the cooling unit while the BMC is away (simulator)", result="Moisture: Critical", frm="cdu-sim", to="operator", kind="process", ref="bmc-self-update:leak",
                         plain="The leak is recorded in the cooling unit's own event log, which is what the Coordinator reads afterwards. " + LABEL, status="fail")
            for name, fn in (("redfish", probe_redfish), ("ssh", probe_ssh)):
                if up[name]: continue
                ok = await fn()
                if ok and down[name] is None and now - t_cmd < 4: ok = False        # still the old instance shutting down
                if not ok and down[name] is None: down[name] = now
                elif ok and down[name] is not None and now - down[name] > 15: up[name] = time.monotonic()   # bmcweb can answer once while the BMC is shutting down (seen in E37): a real restart lasts far longer than 15 s
            await asyncio.sleep(0.5)
        if not (up["redfish"] and up["ssh"]): raise TimeoutError("the BMC did not come back")
        from sentinel.probes import RedfishSseProbe
        for old in [x for x in b.probes if isinstance(x, RedfishSseProbe)]:
            await old.stop(); b.probes.remove(old)
        sse = RedfishSseProbe(f"https://127.0.0.1:{b.c['https_port']}", b.c["bmc_user"], b.c["bmc_password"]); await sse.start(b.sink); b.probes.append(sse)
        if b.conn: b.conn.close(); b.conn = None
        await b.open_ssh_probes()
        marks["back_s"] = svc.state()["plant"]["model_time_s"]
        out["blind_window_model_s"] = round(marks["back_s"] - marks["restart_s"], 1)   # the model host's own view: time from the restart command until it saw the BMC answering for good
        out["redfish_dark_s"] = round(up["redfish"] - down["redfish"], 1); out["ssh_dark_s"] = round(up["ssh"] - down["ssh"], 1)
        # give the Coordinator its catch-up and the plant its settling time (the BMC commands the fans again)
        end = time.monotonic() + p["settle_s"]; led = []
        while time.monotonic() < end:
            try: led = [json.loads(l) for l in await b.ledger_lines()]
            except Exception: led = []
            done = (not p["prepare"]) or any(e["type"] == "blind_window_caught_up" and e["body"].get("ok") for e in led)
            starts = [e["index"] for e in led if e["type"] == "daemon_started"]
            po_ok = any(e["type"] == "actuation" and e["body"].get("step") == "request_power_off" and e["body"].get("ok") and e["index"] > (starts[-1] if starts else 0) for e in led)
            if done and (not out["leak_injected"] or (any(e["type"] == "hold_set" for e in led) and po_ok)): break
            await asyncio.sleep(1)
        try:   # keep the BMC's ledger and its public key with the run so the numbers can be checked from the bundle
            (ctx.run_dir / "ledger.jsonl").write_text("\n".join(await b.ledger_lines()) + "\n")
            (ctx.run_dir / "ledger.pub").write_text((await b.coord_call("PublicKey"))[0][0] + "\n")
        except Exception: pass
        write_thermal(ctx.run_dir, svc, marks)
        st = svc.state(); pl, ho = st["plant"], st["host"]
        started = [e for e in led if e["type"] == "daemon_started"]
        cu = [e for e in led if e["type"] == "blind_window_caught_up"]
        holds = [e for e in led if e["type"] == "hold_set" and e["body"].get("hold") == "leak-critical"]
        leak_resp = None
        if started and holds: leak_resp = max(0, parse_ts(holds[-1]["ts"]) - parse_ts(started[-1]["ts"]))
        # events from a persistent source (the cooling unit's log: leak and pump changes) that happened after the restart began, against the ones the Coordinator
        # answered after it came back (facility reports in the ledger after its last start): the difference is what was lost
        persistent = [e for e in cdu.cdu.log[seq_before:] if e.get("kind") in ("leak", "pump")]
        last_start = max([e["index"] for e in started] or [0])
        answered = [e for e in led if e["type"] == "facility_received" and e["index"] > last_start]
        out.update(max_temp_c=pl["max_temp_c"], host_tripped=ho["tripped"], limit_reached=pl["limit_reached_at"] is not None, work_done_s=ho["work_done_s"], alarms=ho["alarms"],
                   alarm_after_s=(ho["alarms"][0]["after_s"] if ho["alarms"] else None), caught_up=bool(cu and cu[-1]["body"].get("ok")), caught_up_events=(cu[-1]["body"].get("events") if cu else None),
                   leak_response_s=leak_resp, hold_set=bool(holds), power_off_delivered=po_ok, power_off_tries=len([e for e in led if e["type"] == "actuation" and e["body"].get("step") == "request_power_off" and e["index"] > last_start]), events_lost=max(0, len(persistent) - len(answered)), persistent_events=len(persistent), answered_events=len(answered))
        ctx.emit(title_plain=f"The BMC is back after {out['redfish_dark_s']} s; the rack peaked at {out['max_temp_c']} C", result=f"host work {'LOST (thermal trip)' if out['host_tripped'] else 'kept'}",
                 frm="bmc", to="operator", kind="result", ref="bmc-self-update:result", status="fail" if out["host_tripped"] else "ok",
                 plain="The numbers come from the model rack and from the BMC's own ledger. " + LABEL, detail_eng=json.dumps({k: out[k] for k in out if k != "alarms"}, default=str))
        return out

    @staticmethod
    def _empty(svc):
        st = svc.state()
        return {"redfish_dark_s": None, "ssh_dark_s": None, "max_temp_c": st["plant"]["max_temp_c"], "host_tripped": st["host"]["tripped"], "limit_reached": False, "work_done_s": st["host"]["work_done_s"],
                "alarms": [], "blind_window_model_s": None, "alarm_after_s": None, "caught_up": False, "caught_up_events": None, "leak_response_s": None, "hold_set": False, "events_lost": None}

    async def verify(self, ctx, p):
        o = ctx.outputs
        a = [Assertion("the result is labelled as a model and a bench-emulated restart", o["model"] is True)]
        if p["prepare"]:
            a += [Assertion("the Coordinator allowed the restart and the rack confirmed it was armed", o["prepared"], f"verdict {o['prepare_verdict']}, armed {o['rack_armed']}"),
                  Assertion("the rack stayed below 70 C for the whole window", o["max_temp_c"] < 70, f"peak {o['max_temp_c']} C"),
                  Assertion("the host's work was not lost", not o["host_tripped"], f"work done {o['work_done_s']} s"),
                  Assertion("the host watchdog raised its alarm within 35 s of BMC silence", o["alarm_after_s"] is not None and o["alarm_after_s"] <= 35, f"alarm after {o['alarm_after_s']} s"),
                  Assertion("the Coordinator caught up after the restart", o["caught_up"], f"events read {o['caught_up_events']}")]
            if o["leak_injected"]:
                a += [Assertion("the leak that started during the window was answered (hold set)", o["hold_set"]),
                      Assertion("the response came within 10 s of the Coordinator being ready", o["leak_response_s"] is not None and o["leak_response_s"] <= 10, f"{o['leak_response_s']} s"),
                      Assertion("the power-off request reached the state manager (at the first try or in a ledgered retry)", o.get("power_off_delivered") is True, f"tries {o.get('power_off_tries')}"),
                      Assertion("no event from a persistent source was lost", o["events_lost"] == 0, f"lost {o['events_lost']}")]
        else:
            a.append(Assertion("the classic restart is measured (contrast run: a thermal trip is the expected harm)", o["redfish_dark_s"] is not None, f"dark {o['redfish_dark_s']} s, peak {o['max_temp_c']} C, host tripped {o['host_tripped']}"))
        return a
