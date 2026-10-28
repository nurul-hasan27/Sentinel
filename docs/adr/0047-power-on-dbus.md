# ADR 0047 · The model rack's power is published as standard OpenBMC sensors
Date: 2026-10-28 · Phase: P09 · Status: accepted (prototype, model power)

## Context
In P08 the Coordinator and the exporter read the rack power model over HTTP (deviation 6); nothing on the BMC's D-Bus, so Redfish `EnvironmentMetrics` showed nothing and E40 could not be compared with Redfish (deviation 14). bmcweb fills `PowerWatts` from the single sensor under `/xyz/openbmc_project/sensors/power` that implements `Sensor.Purpose` = `TotalPower` and is associated (`chassis`/`all_sensors`) with an `Inventory.Item.Chassis` object, and `PowerLimitWatts` from a `Control.Power.Cap` object associated by `controls`/`controlled_by` (scout 2026-10-28, bmcweb c846fb5).

## Decision
A small daemon `sentinel-power-sensors` reads the model through the same function as the Coordinator (`readPower`) once a second and publishes: the chassis (`/xyz/openbmc_project/inventory/system/chassis`), the total-power sensor (`Sensor.Value` in watts, `Sensor.Purpose` TotalPower, `OperationalStatus`), and the cap object (`Control.Power.Cap`: PowerCap, PowerCapEnable, Min/Max/Default). Read-only: the Coordinator still sets the cap through the model; Redfish cannot change it. The unit only starts when `/etc/sentinel/power-sensors.conf` exists (the bench writes it), because publishing a chassis changes what the default image's Redfish lists.

## Alternatives
- Move the whole power model onto the BMC as dbus-sensors: a real BMC has a meter, not a model; rejected.
- Let bmcweb read the model directly: not how OpenBMC does it.

## Consequences
E40b can compare the exporter with Redfish (5 % margin). The values are model values: agreement proves plumbing, not accuracy. A real board would replace this daemon with its power-supply sensors. Tests: 3 unit tests; live proof: E40b.
