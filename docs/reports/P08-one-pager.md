# Sentinel P08 · one page for the manager
**Banner for every slide: emulated, not real hardware; model power and estimated carbon.**

**The question:** what changes when one BMC becomes a rack of them, with a power budget and a monitoring system watching?

| Capability | What we showed (live, emulator) | Number |
|---|---|---|
| Rack in one view | main BMC lists two others; forwarded answers equal the originals; a frozen BMC is reported, the main one keeps working | E24, 3 of 3 |
| Backup BMC | the partner takes over with the leak hold still on and answers a new leak; a woken old BMC steps down | takeover 18-19 s (limit 20); step-down 0.7-5.9 s; both in charge at most 0.6 s |
| Surge capping | 1300 W demand vs 1000 W budget is capped to 950 W, read back, lifted later; a refused cap is escalated | under budget in 0.3-5.4 s, 6 of 6 |
| Monitoring + carbon | OpenMetrics page checked by the reference parser; carbon = energy x grid intensity, labelled estimate | 21 metric families; 1.26 g for 0.0101 kWh |
| Safety net from earlier phases | the full P07a evidence set re-run on the new images | 135 saved runs, all pass |

**Honest limits:** emulator timings; our own failover prototype (not the upstream design); model power; carbon is an estimate; no hardware yet; the drain advisor is a reading study only.
**Ask:** accept the evidence per item, then hardware validation and the upstream posting (D-014) are the next real steps.
