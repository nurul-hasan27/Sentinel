"""carbon.py — a carbon ESTIMATE for the energy a rack used (P08, F7). Operational part of the Software Carbon Intensity idea only: E x I.
Plain English: energy in kilowatt-hours times how dirty the grid's electricity is (grams of CO2 per kWh) gives grams of CO2. This is an estimate from a public annual
average, not a measurement; embodied carbon, cooling plant losses and the time-of-day of the load are NOT included. The energy fed in here comes from an emulated model.
Data: docs/data/grid-intensity.json (sources and dates inside). Docs: docs/adr/0044-carbon-estimate.md."""
from __future__ import annotations
import json
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "docs" / "data" / "grid-intensity.json"
J_PER_KWH = 3_600_000.0


def load_regions(path: Path = DATA) -> dict:
    d = json.loads(path.read_text())
    out = {}
    for r in d["regions"]:
        for k in ("id", "g_co2_per_kwh", "year", "source", "url", "retrieved"):
            if k not in r: raise ValueError(f"region entry misses '{k}': {r}")
        if not isinstance(r["g_co2_per_kwh"], (int, float)) or r["g_co2_per_kwh"] <= 0: raise ValueError(f"bad intensity in {r['id']}")
        out[r["id"]] = r
    return out


def estimate(energy_joules: float, region_id: str, regions: dict | None = None) -> dict:
    """E x I for the given energy. Returns the numbers and the source so a report can show where they came from."""
    if energy_joules < 0: raise ValueError("energy cannot be negative")
    regions = regions or load_regions()
    if region_id not in regions: raise KeyError(f"unknown region '{region_id}'; known: {sorted(regions)}")
    r = regions[region_id]
    kwh = energy_joules / J_PER_KWH
    return {"energy_kwh": kwh, "g_co2_per_kwh": r["g_co2_per_kwh"], "g_co2e": kwh * r["g_co2_per_kwh"], "region": r["region"], "year": r["year"], "source": r["source"], "url": r["url"],
            "label": "estimate: operational part only (E x I), public annual average, emulated energy"}


def project(watts: float, hours: float, region_id: str, regions: dict | None = None) -> dict:
    """What a constant draw would emit over a period: a labelled PROJECTION, not something the emulator measured."""
    if watts < 0 or hours < 0: raise ValueError("watts and hours must not be negative")
    e = estimate(watts * hours * 3600.0, region_id, regions)
    e["label"] = f"projection: {watts:g} W constant for {hours:g} h; " + e["label"]
    return e
