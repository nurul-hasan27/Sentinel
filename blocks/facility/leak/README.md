# Block · facility/leak
Status: built · Features: F1 · Since: P05

## In plain words
Trips (or resets) one of three leak sensors on the emulated board. You only flip the sensor line; the BMC's own leak-detection program has to notice by itself, exactly as on real hardware. Like spilling water on the sensor strip under the server.

## What happens inside (step by step)
1. operator → emulator: QMP `qom-set` on the emulated GPIO controller changes one input pin.
2. The BMC kernel sees a real edge on that line (`gpiomon` proved this in the spike, ADR 0019).
3. The BMC's `leakdetector` (dbus-sensors) reads the edge, records a Critical or Warning leak, and starts a handler unit that tells the Coordinator.
```mermaid
sequenceDiagram
  participant Q as QMP (host)
  participant G as GPIO line (BMC)
  participant L as leakdetector (BMC)
  participant H as handler unit
  Q->>G: qom-set gpioV4 = 1
  G->>L: edge (libgpiod)
  L->>H: leakdetector.critical.assert@tray
```

## Parameters
| Name | Type | Default | Effect |
|---|---|---|---|
| location | tray, manifold, drip_pan | tray | which sensor: V4 / V5 / V6 (line names LEAK_TRAY / LEAK_MANIFOLD / LEAK_DRIP_PAN). tray and manifold are Critical, drip_pan is Warning |
| action | assert, clear | assert | line active / inactive |
| settle_s | integer | 30 | before an assert, wait until the leak detector is on D-Bus and this many seconds have passed since Redfish came up (the emulated BMC is still busy starting services right after boot; measured 14 s reaction instead of 1 s) |

## Requires / provides
Requires `bmc.running`. Provides `leak.injected`.

## Engineering detail
`LocalBench.qmp_set_gpio` runs `qom-set /machine/soc/gpio gpioV4 true|false` on the QMP socket. Kernel side: DTS patch `patches/linux/0002-ast2600-evb-sentinel-leak-lines.patch` names the lines. BMC side: entity-manager configuration `sentinel-rack-leak.json` (GPIOLeakDetector x3).

## Reused vs new code
Reuse: QEMU's aspeed GPIO properties, dbus-sensors `leakdetector` (with two small unmerged fixes 83809/92317), entity-manager. New: configuration, DTS line names, handler units.

## How it is verified
`blocks/facility/leak/tests`; stories E12, E12b, E14 (edge -> journal -> ledger).

## Known limits
Edge timing is emulator timing, not sensor timing.

## History
LOG.md entry "T4 GPIO spike passed on attempt 1".
