# Block · observe/carbon-report
Status: prototype · Features: F7 · Since: P08 · **ESTIMATE, emulated energy**

## In plain words
Turns the energy the pretend rack used into grams of CO2: energy (kWh) times how much CO2 an average kWh of a chosen country's grid emits. The result is always labelled "estimate" and shows its source, plus a projection for a 1000 W rack over a day so the size of the numbers can be felt.

## What happens inside
Reads the energy counter that `observe/metrics-check` left in this run (or the `energy_joules` parameter), divides by 3.6 million, multiplies by the intensity in `docs/data/grid-intensity.json` (Great Britain 2024: 125 g/kWh, NESO; United States 2023: 348.0 g/kWh from EPA eGRID2023, 767.209 lb/MWh converted). Code: `orchestrator/sentinel/carbon.py`.

## Honest limits
Operational part of the Software Carbon Intensity idea only (E x I). Not included: embodied carbon of hardware, cooling plant and power-supply losses, the time of day (real grids vary hour by hour), real measured power. The energy is a model's; the intensity is a yearly national average. Use it to compare scenarios, not to report emissions.

## Requires / provides
Requires nothing (needs a metrics read or a number); provides `carbon.estimated`.

## How it is verified
Story E40; `orchestrator/tests/test_carbon.py`; unit test in `tests/`.
