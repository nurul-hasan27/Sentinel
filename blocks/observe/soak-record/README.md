# Block · observe/soak-record
Status: prototype · Features: B4 · Since: P09 · EMULATED BMC (QEMU), emulated timing

## In plain words
A flight data recorder for the BMC's programs. Every minute it asks the running emulated BMC how much memory each program uses, whether any program restarted, whether the kernel ran out of memory and how big the log is. At the end it writes a summary that says what grew, what restarted and what it could not judge. Like the recorder in a plane: boring until something goes wrong.

## What happens inside
1. `start`: one sample, then a background task samples every `interval_s` over the bench's SSH.
2. `wait`: the story idles for `idle_s` while the recorder keeps sampling.
3. `stop`: a last sample, `soak.jsonl` (all samples) and `soak-summary.json` (per program first and last median memory, growth, restarts above the first sample; OOM lines; journal size).

## Parameters
| Name | Type | Default | Effect |
|---|---|---|---|
| action | start / wait / stop | start | which step |
| interval_s | int | 60 | seconds between samples |
| idle_s | int | 300 | seconds to idle (action wait) |
| max_growth_pct | number | 5 | worst allowed growth of one program's memory |
| min_hours_for_growth | number | 4 | shorter runs are not judged for growth (said so in the result) |
| allow_restarts | string | "" | comma list of services whose restarts are expected |

## Requires / provides
Requires `bmc.running`, provides `soak.recorded`.

## Engineering detail
`systemctl show -p Id -p MainPID -p NRestarts` for every running service; `/proc/<pid>/smaps_rollup` Pss and fd count; `/proc/meminfo`; `dmesg | grep -ci 'out of memory\|oom-kill'`; `journalctl --disk-usage`; boot id (a reboot shows as a change). Growth = median of the first 10 % of samples against the last 10 %.

## Reused vs new code
Reuses systemd and /proc interfaces; no OpenBMC soak framework exists for 24-72 h (P09 scout). New: the sampler and the summary.

## How it is verified
Six unit tests of parsing and summary (`tests/`). The 24 h run itself is the check; its numbers are in evidence/P09/soak.

## Known limits
QEMU timing is not real hardware timing: memory growth over 24 h in the emulator says nothing about real flash wear, power or heat. Since P09 deviation 30 the stop step also judges two more things: the journal against the image's own journald cap (RuntimeMaxUse, else SystemMaxUse, read from the BMC at stop; `journal_cap` can name a size instead; no cap found = not judged, so not passed), and open file handles per program (inside a judged boot the median of the last 10 % of samples may exceed the first 10 % by at most 5 handles, and the same from the first boot's start to the last; PLAN.md gives no number, 5 is our choice because handle counts are small integers). Re-scoring the saved 22-hour soak (`bench/rescore-soak.py`, evidence/P09/deviations/track-A/30-saved-soak-rescore.log): journal 20.5 MB under 64 MiB (the cap read from the P06 rootfs export, not from s17), worst handle rise 4 in a boot and 1 across boots; the soak's recorded verdict is not changed.

## History
New in P09 Stage B. See docs/phases/P09-closure-polish-soak/LOG.md.
