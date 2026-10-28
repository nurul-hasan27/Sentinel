"""observe/metrics-vs-redfish — compare the monitoring page with Redfish EnvironmentMetrics (P09). MODEL power, EMULATED BMC.
Plain English: the wall display and the printed report must show the same reading. README: blocks/observe/metrics-vs-redfish/README.md"""
import asyncio, time
import httpx
from sentinel.sdk import Assertion, Block


def compare(redfish_w, metrics_w, tolerance_pct, abs_tol_w):
    """(diff, tolerance) in watts; the tolerance is the larger of the percentage and the absolute margin."""
    tol = max(abs(metrics_w) * tolerance_pct / 100.0, abs_tol_w)
    return abs(redfish_w - metrics_w), tol


class Impl(Block):
    async def run(self, ctx, p):
        b = ctx.bench
        await b.ssh("touch /etc/sentinel/power-sensors.conf && systemctl restart sentinel-power-sensors 2>&1")
        base = dict(base_url=str(b.redfish.client.base_url), auth=b.redfish.client.auth, verify=False, timeout=30)
        got = None; t0 = time.monotonic(); last = ""
        async with httpx.AsyncClient(**base) as c:
            while time.monotonic() - t0 < p["wait_s"]:
                r = await c.get(f"/redfish/v1/Chassis/{p['chassis']}/EnvironmentMetrics")
                last = f"HTTP {r.status_code}"
                if r.status_code == 200 and (r.json().get("PowerWatts") or {}).get("Reading") is not None: got = r.json(); break
                await asyncio.sleep(3)
        if got is None: raise RuntimeError(f"Redfish shows no PowerWatts for chassis '{p['chassis']}' within {p['wait_s']} s ({last}): are the power sensors on D-Bus and associated with the chassis?")
        metrics = (getattr(b, "last_metrics", None) or {}).get("power_watts")
        if metrics is None: raise RuntimeError("no monitoring-page reading in this run: use observe/metrics-check first")
        # re-read Redfish right away so both readings are as close in time as possible
        async with httpx.AsyncClient(**base) as c:
            r = await c.get(f"/redfish/v1/Chassis/{p['chassis']}/EnvironmentMetrics"); got = r.json()
        rw = float(got["PowerWatts"]["Reading"]); diff, tol = compare(rw, float(metrics), p["tolerance_pct"], p["abs_tol_w"])
        pl = got.get("PowerLimitWatts") or {}
        ctx.emit(title_plain=f"Redfish says {rw:g} W, the monitoring page says {float(metrics):g} W", result=f"difference {diff:.1f} W (allowed {tol:.1f} W); limit {pl.get('SetPoint')}",
                 frm="bmcweb", to="operator", kind="result", ref="power:redfish",
                 plain="The same rack power, asked two ways. They should agree. The power limit Redfish shows should be the cap the BMC set during the surge.")
        return {"redfish_watts": rw, "metrics_watts": float(metrics), "diff_w": round(diff, 2), "tolerance_w": round(tol, 2), "set_point_w": pl.get("SetPoint"), "power_limit_mode": pl.get("ControlMode")}

    async def verify(self, ctx, p):
        o = ctx.outputs
        a = [Assertion("Redfish and the monitoring page agree", o["diff_w"] <= o["tolerance_w"], f"{o['redfish_watts']:g} W vs {o['metrics_watts']:g} W (diff {o['diff_w']} W, allowed {o['tolerance_w']} W)")]
        if p["expect_cap_w"]:
            a.append(Assertion(f"Redfish shows the power limit {p['expect_cap_w']:g} W", o["set_point_w"] is not None and abs(float(o["set_point_w"]) - p["expect_cap_w"]) <= 1, f"SetPoint {o['set_point_w']}, mode {o['power_limit_mode']}"))
        return a
