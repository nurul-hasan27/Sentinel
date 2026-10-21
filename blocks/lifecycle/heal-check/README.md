# Block · lifecycle/heal-check
Status: prototype · Features: L6 · Since: P07 · Emulated BMC

## In plain words
Breaks something on the BMC and checks that it repairs itself: the Safety Coordinator comes back, a damaged configuration file is put back from a read-only golden copy, and each repair is written into the evidence ledger. Like a building that notices a dead lamp or a bent door frame, fixes it from the spare-parts room and writes it in the maintenance log.

## What happens inside (step by step)
1. `coordinator-killed`: SIGKILL; systemd `Restart=on-failure` restarts it in about 2 s; the Coordinator rebuilds its holds from the ledger and writes `daemon_started`.
2. `coordinator-stopped`: a clean stop is not restarted by systemd; `sentinel-heal` (every 5 s) sees it inactive, restarts it, writes `service_healed`.
3. `rules-file` / `trust-file`: the file is damaged; `sentinel-heal` compares SHA-256 with the golden manifest (`/usr/share/sentinel/golden/MANIFEST.sha256`, made from the final image), restores the file, restarts the Coordinator, writes `config_restored` (path and fingerprints only, never contents).
4. The ledger is not repaired: other stories verify its hash chain afterwards.

## Parameters
| Name | Type | Default | Effect |
|---|---|---|---|
| target | enum | rules-file | which fault |
| wait_s | int | 60 | time allowed to recover |

## Requires / provides
Requires `bmc.running`; provides `bmc.healed`.

## Engineering detail
`sentinel-heal` (shell, one loop), `meta-sentinel` image step `sentinel_golden_config`; Coordinator `Record` accepts `service_healed` / `config_restored` / `firmware_drift`. If the Coordinator is down when a repair happens, the fact is kept in a spool file and sent when it is back.

## Reused vs new code
systemd restart policy reused; the rest is new.

## How it is verified
Story E23b (three targets), unit tests with stub commands (`orchestrator/tests/test_lifecycle_scripts.py`).

## Known limits
Scope is Sentinel's own services and files. The BMC image itself (rootfs, kernel) cannot be repaired here: no second flash bank in QEMU. Editing a golden file on purpose needs a new image; that is the intended behavior of a safety rule set.

## History
See LOG.md.
