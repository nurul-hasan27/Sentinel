"""lifecycle/dark-time — measure out-of-service time. Plain English: time how long the shop's door was locked.
README: blocks/lifecycle/dark-time/README.md"""
import asyncio, statistics, time
from sentinel.sdk import Assertion, Block
from sentinel.lifecycle import common as C


def device_times(events: list[dict]) -> dict:
    """Pure: from device events of one update (and its activation) work out the numbers. Events carry 't' (epoch s) and 'kind'."""
    start = next((e for e in events if e["kind"] == "update-start"), None)
    waiting = next((e for e in events if e["kind"] == "waiting-for-reset"), None)
    staged = next((e for e in events if e["kind"] == "staged"), None)
    reboot = next((e for e in events if e["kind"] == "reboot"), None)
    ready = next((e for e in events if e["kind"] == "ready"), None)
    out = {"kind": "staged" if waiting else "one-step", "transfer_s": None, "window_s": None, "device_dark_s": ready.get("dark_measured_s") if ready else None}
    if start and staged: out["transfer_s"] = round(staged["t"] - start["t"], 2)
    if ready:
        begin = reboot["t"] if (waiting and reboot) else (start["t"] if start else (reboot["t"] if reboot else None))
        if begin is not None: out["window_s"] = round(ready["t"] - begin, 2)
    return out


class Impl(Block):
    async def run(self, ctx, p):
        b = ctx.bench
        if p["target"] == "device":
            acc = C.device_of(b)
            o = device_times(acc.fw_events[getattr(b, "_lc_dev_mark", 0):])
            ctx.emit(title_plain=f"Out-of-service time of a {o['kind']} update", result=f"window {o['window_s']} s, device silent {o['device_dark_s']} s", frm="fw-device", to="operator", kind="result", ref="dark-time:device",
                     plain=("The device had to be taken out of service only from its reset until it answered on the new firmware. The long transfer ran while it kept working." if o["kind"] == "staged"
                            else "The device was committed to the update from the first byte until it answered on the new firmware."),
                     detail_eng=str(o))
            return {"target": "device", **o, "method": None, "runs": 1, "redfish_dark_s": None, "ssh_dark_s": None, "median_redfish_dark_s": None, "note": "emulated timings"}
        rf, sh = [], []
        for i in range(p["runs"]):
            r, s = await self._one_bmc_restart(ctx, p)
            rf.append(r); sh.append(s)
        ctx.emit(title_plain=f"BMC {p['method']} x{p['runs']}: web interface unreachable {statistics.median(rf):.1f} s (median)", result=f"redfish {rf}, ssh {sh}", frm="bmc-systemd", to="operator", kind="result", ref=f"dark-time:{p['method']}",
                 plain="How long the BMC's web interface and shell did not answer. 'soft-reboot' restarts only the user-space services and keeps the kernel; a full reboot restarts everything.",
                 detail_eng=f"method {p['method']}; Redfish dark {rf}; ssh dark {sh} (host-side polling every 0.5 s; emulated)")
        return {"target": "bmc", "kind": None, "transfer_s": None, "window_s": None, "device_dark_s": None, "method": p["method"], "runs": p["runs"], "redfish_dark_s": rf, "ssh_dark_s": sh,
                "median_redfish_dark_s": round(statistics.median(rf), 1), "note": "soft-reboot cannot apply a kernel or bootloader update; no kernel live-patching exists for the 32-bit ARM AST2600"}

    async def _one_bmc_restart(self, ctx, p):
        b = ctx.bench; loop = asyncio.get_running_loop()
        last_ok = {"redfish": time.monotonic(), "ssh": time.monotonic()}
        down = {"redfish": None, "ssh": None}; up = {"redfish": None, "ssh": None}
        cmd = "systemctl reboot" if p["method"] == "reboot" else "systemctl soft-reboot"
        for pr in [x for x in b.probes if x.name in ("journal", "dbus")]:
            await pr.stop(); b.probes.remove(pr)
        try: await b.conn.run(cmd, check=False, timeout=5)
        except Exception: pass
        t_cmd = time.monotonic(); deadline = t_cmd + p["timeout_s"]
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
            for name, fn in (("redfish", probe_redfish), ("ssh", probe_ssh)):
                if up[name]: continue
                ok = await fn()
                if ok and down[name] is None and now - t_cmd < 4: ok = False          # still the old instance shutting down
                if not ok and down[name] is None: down[name] = now
                elif ok and down[name] is not None: up[name] = time.monotonic()
                elif ok: last_ok[name] = time.monotonic()
            await asyncio.sleep(0.5)
        if not (up["redfish"] and up["ssh"]): raise TimeoutError("the BMC did not come back")
        # bmcweb restarted: subscribe again and reopen the SSH probes so the following blocks keep working
        from sentinel.probes import RedfishSseProbe
        for old in [x for x in b.probes if isinstance(x, RedfishSseProbe)]:
            await old.stop(); b.probes.remove(old)
        sse = RedfishSseProbe(f"https://127.0.0.1:{b.c['https_port']}", b.c["bmc_user"], b.c["bmc_password"]); await sse.start(b.sink); b.probes.append(sse)
        if b.conn: b.conn.close(); b.conn = None
        await b.open_ssh_probes()
        return round(up["redfish"] - down["redfish"], 1), round(up["ssh"] - down["ssh"], 1)

    async def verify(self, ctx, p):
        o = ctx.outputs
        if p["target"] == "device":
            return [Assertion("a window and a silent time were measured", o["window_s"] is not None and o["device_dark_s"] is not None, f"{o}")]
        return [Assertion("the BMC came back after every run", len(o["redfish_dark_s"]) == p["runs"])]
