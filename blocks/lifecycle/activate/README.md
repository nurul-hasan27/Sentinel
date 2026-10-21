# Block · lifecycle/activate
Status: prototype · Features: L2, L3 · Since: P07 · Emulated reset line

## In plain words
Pass two of a staged update. The new firmware is already in the spare bank; to make it run, the device must restart. Only the BMC may restart it, and only when the Coordinator says it is safe (no leak, no open hold, device not quarantined). Like switching a hospital to a new records system: at a quiet moment, with the duty manager's say-so.

## What happens inside (step by step)
1. Block → BMC: runs `sentinel-device-reset`.
2. BMC → Coordinator: `Decide(firmware.activate)`; ledger entry. `defer`/`deny` → `update_failed` (stage "activate"), exit 3, nothing else happens.
3. `allow`: the BMC drives GPIO output V7 (line 175) high for 2 s (libgpiod; v1 needs `-m time -s 2`).
4. Bench: reads the emulated GPIO data register 0x1e780088, bit 15, through the QMP monitor (`xp`), restarts the pretend device; it is silent for `firmware_dark_s`, boots the pending bank and answers again.
5. BMC: the health window notices the new version, restarts the trust session, compares with the signed values and watches the device (see `lifecycle/rollback-check`).

## Parameters
| Name | Type | Default | Effect |
|---|---|---|---|
| expect | enum | reset | `reset` (device switches), `refused` (the Coordinator said no), `stays` (reset, but the damaged pending image is ignored), `heals` (reset, the damaged running bank makes the device start the other one) |
| wait_s | int | 90 | time allowed for the device to come back |

## Requires / provides
Requires `update.started`; provides `update.activated`.

## Engineering detail
`bench._reset_line_watcher` (QMP monitor read of the GPIO data register every 0.2 s; the model's `qom-get gpioV7` shows only inputs), `Accelerator.reboot()`; BMC side `sentinel-device-reset`. The pin carries the BMC's decision; the bench only carries it out.

## Reused vs new code
libgpiod tools (reused), QEMU Aspeed GPIO model (reused). New: the script, the watcher, the device reboot.

## How it is verified
Stories E20 (activation allowed), E21 (refused during a leak and while a hold is open).

## Known limits
The reset line is an emulated pin. On real hardware this is the point where the board design decides what a reset does.

## History
See LOG.md.
