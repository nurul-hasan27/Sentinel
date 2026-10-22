# P07h · R0 proposal (DRAFT, nothing here is research yet; waits for the owner's approval)
Labels used from here on: **[fact]** verified with a link, **[reading]** my reading of a source, **[assumption]**, **[unknown]**. Emulated results are always labelled "emulated, not real hardware". Public sources only; nothing about Dell iDRAC internals.

## Where this starts
The earlier scope page (artifact U66aCgaQFT5Ux4zkWpgGSZ, written by me earlier in this project) is a **weak source**: it is AI-written, and it says itself that two sources were not opened. Its three meanings and its landscape table are reused only as a list of leads for R1, each of them still to be verified. Already verified in this project [fact, our own code and evidence]: pldm fw-update with DSP0267 activation-method bits (automatic, self-contained, medium-specific reset, system reboot, DC and AC power cycle) in pldm and libpldm sources; the staged flow open as pldm Gerrit 93800; our emulator results in docs/phases/P07-lifecycle/.

## Question tree (draft)
Root: **What would have to be true for a component to take new firmware with no interruption?**
1. Definition. What counts as "interruption"? component dark (it stops serving its job), control dark (the BMC cannot talk to it), monitoring dark (nobody watches fans, leaks, errors), host-visible (the OS sees a device change). Which of these must be zero for a hitless claim, per component type?
2. BMC software layer. Can one daemon be replaced while the others run (systemd re-exec, socket activation, fd passing, state hand-off)? What state must survive (D-Bus objects, ledger, holds, timers)? Can an A/B userspace switch atomically? Can a process be checkpointed and restored (CRIU on 32-bit ARM)?
3. BMC kernel layer. Is kernel live-patching available for this architecture and kernel? Can a fast restart (kexec or soft-reboot) shorten the blind window? What does the hardware watchdog do during it?
4. BMC as a whole. Can a second BMC (A2) or a standby monitor cover the blind window, and who decides when to take over? How are missed events caught up afterwards?
5. Device firmware. What do the activation methods in DSP0267 promise and not promise? Which devices apply firmware at runtime in practice (precedents: CPU microcode late load, confidential-computing firmware hot update, NIC or storage firmware that activates live), and what exactly do they cover?
6. Device architecture. Two banks with a hand-over, hot-standby pair, or redundant devices: what must the device do for the switch to be invisible to its workload?
7. Transport. Can management traffic (MCTP lanes) stay up during an activation (redundant lanes, endpoint stability)? What does the BMC see when the endpoint re-registers?
8. Workload and host. Can the component be drained or migrated so it is idle at switch time? What does the host OS see?
9. Safety and proof. What gate makes a hand-over safe: attestation before and after, a health window, automatic rollback, a Coordinator hold, an independent approval? What is the failure mode if the new image misbehaves after the hand-over, and how quick is the undo?
10. Novelty. Who has already done each of this, and what is missing in the combination? If nothing is new, say so.

## Success criteria
- **Research success** = every approach has a statement, an experiment or a reason it cannot be tested here, a result and a verdict on the scale (works in the emulator / works with conditions / partly / not feasible with evidence / needs real hardware). A well-proven "it works here and cannot work there" is a success; a result that cannot be reproduced from a run bundle is not.
- **Dark time** is measured the same way for every approach, from probes, never typed: for each of component, control and monitoring dark: last good answer before the event to first good answer after, at a fixed poll interval of 100 ms (BMC-side) and 500 ms (host-side), 5 runs per approach, median and worst case, plus a count of events lost versus kept.
- **Controls:** a negative control (classic update, expected dark) and one deliberate failure per promising approach (corrupt image, health regression), each ending in a correct rollback.
- **Emulator honesty:** our "device" is software we wrote, so a hitless hand-over in it proves the orchestration and the safety gate, not the physics. Every such result states what it does not prove.

## Approaches proposed for testing (starting points, to verify, ranked by expected value per cost)
| ID | Approach | Layer | Disproved if | Cost / timebox |
|---|---|---|---|---|
| A1 | Staged update plus fast rollback (the baseline from P07) measured with the common dark-time method | device | - (control) | exists; 0.5 day to re-measure |
| A2 | Device hand-over: two banks, new image started beside the old one, hand-over on a message boundary, instant undo | device, emulator | the hand-over loses or duplicates a message, or undo is slower than the poll interval | 1.5 days Mac, no VM |
| A3 | Redundant lanes: management traffic moves to lane B during activation, back afterwards | transport | endpoint re-registration breaks CPER delivery (P05 I²C flakiness is a known risk) | 1 day, reuse failover |
| A4 | Device pair (hot standby): workload moves to the standby, primary updates, checks, takes over | device + system | workload drain cannot be detected from outside | 1.5 days |
| A5 | BMC blind-window shortening: fixed safe fan/pump state, host-side watchdog, catch-up of missed events after restart; measured for classic reboot and soft-reboot | BMC | events lost in the window cannot be re-read after restart | 2 days Mac + 1 VM image |
| A6 | Peer BMC covers the blind window (simulated second BMC, A2 of the inventory) | BMC | takeover needs state the peer cannot get | 2 days, QEMU twice |
| A7 | Single-daemon replace with state hand-off (systemd re-exec, socket activation, fd passing) for the Coordinator and pldmd | BMC userspace | the daemon cannot keep its D-Bus name or state across the swap | 2 days, VM images |
| A8 | A/B userspace with an atomic switch (overlay or pivot) | BMC userspace | the switch needs a reboot of the services anyway | 2 days, VM |
| A9 | Fast restart of the BMC kernel (kexec) and soft-reboot | BMC kernel | kexec is unsupported on this SoC/kernel in QEMU | 1 day (soft-reboot already measured: 67 s against 103 s, emulated) |
| A10 | Kernel live-patching | BMC kernel | not offered for 32-bit ARM [reading, to verify in R1] | reading only; test only if R1 finds a path |
| A11 | Process checkpoint/restore (CRIU) of a BMC daemon | BMC userspace | CRIU unavailable on this architecture or kernel config | reading first; test only if feasible |
| A12 | Runtime firmware load that the device applies itself (DSP0267 automatic or self-contained activation) used as a hitless path | device spec | spec or code says activation implies a reset | reading + emulator behaviour test |
| A13 | Precedent study: CPU microcode late loading, confidential-computing firmware hot update, NIC/storage live activation | precedents | the precedent needs the workload to stop | reading only, no cost |
Dropped without a test unless R1 changes the picture: anything needing real silicon (true in-place patching of a running accelerator core).

## Stages, effort and cloud cost (rough)
| Stage | Content | Effort | Cloud |
|---|---|---|---|
| R0 | this frame, approved by you | 1 day | none |
| R1 | source log, prior art and novelty (web search and the upstream scout in parallel threads) | 3 days | none |
| R2 | rank and choose, ADR | 1 day | none |
| R3 | experiments cheapest first (A1, A2, A3, A12 first; A5-A9 as chosen) | 6-9 days | 1-3 VM hours (image rebuilds are 2-4 minutes each) |
| R4 | verdicts, recommended design, build the best survivor as blocks, manager brief | 3-4 days | 0.5-1 VM hour |
Expected cloud cost for P07h: **2-4 VM hours, about $0.4-0.8**, cap 6 h / $1.2 as before.
For comparison, P07a: closure (S) 8-10 days, H1 5-7 days, **2-4 VM hours, about $0.4-0.8**, cap 6 h / $1.2.
