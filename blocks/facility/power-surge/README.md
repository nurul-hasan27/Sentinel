# Block · facility/power-surge
Status: prototype · Features: F6 · Since: P08 · **MODEL power, emulated BMC, not real hardware**

## In plain words
The pretend rack suddenly wants more power than its budget (60 % to 130 % within 2 seconds). Does the BMC notice, set a power cap just under the budget, confirm it by reading it back, and lift the cap again when demand is gone? With `cap_fail` the limiter ignores the cap, and the BMC must write the failure in its ledger and raise an escalation. The block writes `power.json` (the model's own 0.25 s curve) into the run so the console can draw it.

## What happens inside
Sets the model's workload (`rack.set_load`), watches the model's own series for `observe_s`, then reads the Coordinator's ledger lines written since the start over SSH (`facility_received`, `verdict`, `actuation`, `escalation`). Measures: first sample over budget, time to first sample at or under budget, whether every later sample stays under, peak, cap value, and (with `release`) the time until the model reports no cap after the load is set back. The function `analyse` does the arithmetic and is unit-tested.

## Honest limits
Power is a model with fixed numbers (budget 1000 W, shares in `facility.json`), not a real supply. The Coordinator polls the model over HTTP every second; there are no D-Bus power sensors and no ramp-rate limit (DEVIATIONS 6, 7). "Back under budget in a second or so" says nothing about real power electronics.

## Requires / provides
Requires `power.model`, `bmc.running`; provides `power.surge.handled`.

## How it is verified
Story E26 (3 of 3, and 3 of 3 with `cap_fail=true`) and E40; unit tests in `tests/`.
