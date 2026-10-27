# ADR 0044 · Carbon estimate: operational part only, with sources
Date: 2026-10-27 · Phase: P08 · Status: accepted (prototype)

## Decision
`orchestrator/sentinel/carbon.py` computes E x I (energy in kWh times grams of CO2 per kWh), the operational part of the Software Carbon Intensity idea. Intensities live in `docs/data/grid-intensity.json` with region, year, source, URL and retrieval date: Great Britain 2024, 125 g/kWh (NESO's 2024 review page); United States 2023, 348.0 g/kWh (EPA eGRID2023, 767.209 lb/MWh converted). Every result is labelled "estimate"; a projection (1000 W for 24 h) is labelled as a projection.

## Consequences
Embodied carbon, hour-by-hour grid intensity and cooling-plant losses are not included; the energy comes from an emulated model. The NESO page gave the figure without a unit; it is read as g CO2/kWh (the usual unit for that publication).
