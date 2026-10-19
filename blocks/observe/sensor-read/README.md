# Block · observe/sensor-read
Status: built · Features: C4 · Since: P01

## In plain words
Reads one live health number the BMC keeps about itself, such as free memory. Like glancing at the gauges of the guard desk's computer.

## What happens inside
1. bmc-ssh → dbus: `busctl get-property` on `xyz.openbmc_project.HealthMon` — probe: dbus
2. The value returns and is recorded raw

## Parameters
| Name | Type | Default | Effect |
|---|---|---|---|
| metric | enum | memory/free | Which BMC metric (memory/free, available, total; cpu/total, user, kernel) |

## Requires / provides
Requires `bmc.running`; provides `sensor.value`. Output: `value`.

## Engineering detail
Path `/xyz/openbmc_project/metric/bmc/<metric>`, interface `xyz.openbmc_project.Metric.Value`, property `Value` (double). Via `bench.read_metric` over SSH (dev only).

## Reused vs new code
Reuses phosphor HealthMon and busctl. New: small wrapper.

## How it is verified
`hello-bmc` expects `value >= 1`.

## Known limits
The stock evb-ast2600 image has no hardware sensors (Redfish Chassis list is empty), so this block reads the BMC's own metrics, not temperatures or voltages.

## History
Discovered while building: Chassis collection empty on the emulated board.
