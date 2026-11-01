"""observe/metrics-vs-redfish — compare the monitoring page with Redfish EnvironmentMetrics (P09). MODEL power, EMULATED BMC.
Plain English: the wall display and the printed report must show the same reading. README: blocks/observe/metrics-vs-redfish/README.md"""
import asyncio, re, time
import httpx
from sentinel.sdk import Assertion, Block


def energy_check(page_j, model_before_j, model_after_j, tolerance_pct):
    """(ok, low, high): the page's energy must lie between the model's energy read just before and just after the scrape, widened by tolerance_pct (P09 deviation 13)."""
    low, high = model_before_j * (1 - tolerance_pct / 100.0), model_after_j * (1 + tolerance_pct / 100.0)
    return low <= page_j <= high, low, high


SCRAPE = "bash -c 'exec 3<>/dev/tcp/127.0.0.1/9101; printf \"GET /metrics HTTP/1.1\\r\\nHost: bmc\\r\\nConnection: close\\r\\n\\r\\n\" >&3; cat <&3' 2>&1"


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
        # energy: the exporter reads the model's counter at scrape time, so bracket a fresh scrape with two direct reads of the model
        energy = {"page_j": None, "model_before_j": None, "model_after_j": None}
        rack = getattr(getattr(b, "power", None), "rack", None)
        if rack is not None:
            e0 = rack.reading()["energy_j"]; code, raw = await b.ssh(SCRAPE); e1 = rack.reading()["energy_j"]
            m = re.search(r"^sentinel_power_energy_joules_total\s+(\S+)", raw.replace("\r", ""), re.M)
            energy = {"page_j": float(m.group(1)) if m else None, "model_before_j": e0, "model_after_j": e1}
            if m:
                ctx.emit(title_plain=f"Energy: the monitoring page says {float(m.group(1)):,.0f} J, the model counted {e0:,.0f} to {e1:,.0f} J during the read",
                         result="page energy read against the model's counter", frm="exporter", to="operator", kind="result", ref="power:energy",
                         plain="The rack's energy so far, as the monitoring page reports it, against the model's own counter read just before and just after.")
        ctx.emit(title_plain=f"Redfish says {rw:g} W, the monitoring page says {float(metrics):g} W", result=f"difference {diff:.1f} W (allowed {tol:.1f} W); limit {pl.get('SetPoint')}",
                 frm="bmcweb", to="operator", kind="result", ref="power:redfish",
                 plain="The same rack power, asked two ways. They should agree. The power limit Redfish shows should be the cap the BMC set during the surge.")
        return {"redfish_watts": rw, "metrics_watts": float(metrics), "diff_w": round(diff, 2), "tolerance_w": round(tol, 2), "set_point_w": pl.get("SetPoint"), "power_limit_mode": pl.get("ControlMode"), **{f"energy_{k}": v for k, v in energy.items()}}

    async def verify(self, ctx, p):
        o = ctx.outputs
        a = [Assertion("Redfish and the monitoring page agree", o["diff_w"] <= o["tolerance_w"], f"{o['redfish_watts']:g} W vs {o['metrics_watts']:g} W (diff {o['diff_w']} W, allowed {o['tolerance_w']} W)")]
        if p.get("check_energy"):
            if o.get("energy_page_j") is None:
                a.append(Assertion("The monitoring page reports energy and it matches the model", False, "no energy reading (power model not attached to this run, or no sentinel_power_energy_joules_total on the page)"))
            else:
                ok, low, high = energy_check(o["energy_page_j"], o["energy_model_before_j"], o["energy_model_after_j"], p["tolerance_pct"])
                a.append(Assertion(f"Monitoring-page energy within {p['tolerance_pct']:g} % of the model's energy", ok, f"page {o['energy_page_j']:,.1f} J; model {o['energy_model_before_j']:,.1f}..{o['energy_model_after_j']:,.1f} J (allowed {low:,.1f}..{high:,.1f} J)"))
        if p["expect_cap_w"]:
            a.append(Assertion(f"Redfish shows the power limit {p['expect_cap_w']:g} W", o["set_point_w"] is not None and abs(float(o["set_point_w"]) - p["expect_cap_w"]) <= 1, f"SetPoint {o['set_point_w']}, mode {o['power_limit_mode']}"))
        return a
