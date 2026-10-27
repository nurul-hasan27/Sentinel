# Block · fault/kill-bmc
Status: prototype · Features: A1, A2 · Since: P08 · **EMULATED**

## In plain words
Makes one emulated BMC stop answering the way a hung or dead BMC would, so that the rest of the rack can be watched reacting. Modes: `pause` (frozen; it keeps its memory and continues when released), `resume`, `kill` (the process is gone).

## What happens inside
`pause` and `resume` use QEMU's monitor (`stop` and `cont`); `kill` ends the instance's QEMU process. Instance 0 (the main BMC) is refused: use `lifecycle/bmc-recover` or the bench for it.

## Honest limits
A frozen emulated BMC is a clean, total stop; real BMCs fail in messier ways (partial hangs, slow answers, reboot loops). The emulator keeps no flash state between runs, so `kill` followed by a start is a cold boot of the image.

## Requires / provides
Requires `bmc.running`; provides `bmc.faulted`.

## How it is verified
Story E24 (pause and resume), E25 (kill); unit tests in `tests/`.
