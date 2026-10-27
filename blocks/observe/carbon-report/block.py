"""observe/carbon-report — carbon ESTIMATE from the energy on the metrics page (P08, F7). Plain English: energy times the grid's dirtiness. README: blocks/observe/carbon-report/README.md"""
from sentinel import carbon
from sentinel.sdk import Assertion, Block


class Impl(Block):
    async def run(self, ctx, p):
        j = p["energy_joules"]
        if j < 0:
            j = (getattr(ctx.bench, "last_metrics", None) or {}).get("energy_joules")      # left by observe/metrics-check in this run
        if j is None: raise RuntimeError("no energy figure: run observe/metrics-check first (with the power model attached) or pass energy_joules")
        e = carbon.estimate(j, p["region"])
        pr = carbon.project(1000, 24, p["region"])
        ctx.emit(title_plain=f"Carbon estimate: {e['g_co2e']:.2f} g CO2e for {e['energy_kwh']*1000:.2f} Wh ({e['region']} {e['year']}, {e['g_co2_per_kwh']:g} g/kWh)", result="ESTIMATE, emulated energy",
                 frm="operator", to="operator", kind="result", ref="carbon:estimate",
                 plain=f"Energy times the grid's average emissions. Source: {e['source']}. A 1000 W rack for a day would be about {pr['g_co2e']/1000:.1f} kg CO2e (projection). Operational part only; an estimate, not a measurement.")
        return {"energy_kwh": e["energy_kwh"], "g_co2e": e["g_co2e"], "g_co2_per_kwh": e["g_co2_per_kwh"], "region": e["region"], "year": e["year"], "source": e["source"], "label": e["label"],
                "projection_g_co2e_1kw_24h": pr["g_co2e"]}

    async def verify(self, ctx, p):
        o = ctx.outputs
        return [Assertion("the result is labelled as an estimate with a source", "estimate" in o["label"] and o["source"] != "", o["source"]),
                Assertion("carbon equals energy times intensity", abs(o["g_co2e"] - o["energy_kwh"] * o["g_co2_per_kwh"]) < 1e-9, f"{o['energy_kwh']:.6f} kWh x {o['g_co2_per_kwh']} g/kWh = {o['g_co2e']:.4f} g"),
                Assertion("the day projection for 1000 W is 24 kWh times the intensity", abs(o["projection_g_co2e_1kw_24h"] - 24 * o["g_co2_per_kwh"]) < 1e-6, f"{o['projection_g_co2e_1kw_24h']:.0f} g")]
