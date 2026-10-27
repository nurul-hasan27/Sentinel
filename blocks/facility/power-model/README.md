# Block · facility/power-model
Status: prototype · Features: F6 (also read by F5 and F7) · Since: P08 · **MODEL, not real hardware**

## In plain words
Puts a pretend electricity meter and limiter next to the emulated BMC: a rack whose workload draws some watts, a power budget, a cap the BMC can set, and an energy counter. It lets the stories show a power surge and the BMC's response without any real power equipment.

## What happens inside
Starts `emulators/power` on the host (default port 8072). The BMC reaches it at `10.0.2.2:8072` and reads `PowerControl[0]` (draw, budget, limit, demand, energy) shaped like the public DMTF Redfish Power resource. A PATCH of `PowerLimit.LimitInWatts` sets or (with null) removes the cap; with the model's `cap_fail` switch on, the PATCH is accepted but ignored, so only a read-back notices.

## Honest limits
Fixed numbers: budget 1000 W, load ramps, a cap pulls the draw down at 500 W/s. No power supplies, phases, voltage, breaker or battery behaviour. Real capping controllers (host firmware, node managers) are not modelled. The energy counter is an integral of the model's own draw.

## Requires / provides
Requires nothing; provides `power.model`.

## How it is verified
Story E26 and E40; model tests in `emulators/power/tests/`; unit test in `tests/`.
