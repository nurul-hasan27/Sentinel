# P08 · Scale and power — REPORT

**Classification: PROTOTYPE, demonstrated in the emulator only.** Emulated BMCs (QEMU), a model rack, model power, estimated carbon. Nothing here is real hardware. Evidence: [VERIFY.md](VERIFY.md); errors and decisions: [LOG.md](LOG.md); where I left the plan: [DEVIATIONS.md](DEVIATIONS.md) (17 items); demo: [../../DEMO-P08.md](../../DEMO-P08.md).

## For a manager (plain words)
One BMC is the easy case. A rack has many, loses power budget during surges, and has to be watched with ordinary monitoring tools. This phase shows four things, each with a story and a saved run:
1. **One view of the rack.** The main BMC lists two other BMCs next to itself; a question about one of them is forwarded and the answer equals what that BMC says itself. A frozen BMC is reported as not answering while the main one keeps working (E24).
2. **A second BMC that takes over.** When the BMC in charge dies, its partner warns after about 6 s and is in charge after 18-19 s with the open leak hold still on and its origin written in the ledger; a new leak is answered at once. A frozen BMC that wakes up steps down and the one that took over wins (E25, E25b).
3. **Surge capping.** The model rack asks for 1300 W against a 1000 W budget; the BMC sets a 950 W cap, reads it back, and the rack is under budget again within seconds; the cap is lifted after demand stays low. If the limiter ignores the cap, the failure is ledgered and escalated (E26).
4. **Standard monitoring and a carbon line.** The BMC publishes its facts in the OpenMetrics format on its loopback address (accepted by the reference parser), and a carbon estimate (energy x published grid intensity, GB 2024) is printed with its source and label "estimate" (E40).
Also: the cable-cut recovery story (E41, 6 of 6) and a reading study for a drain advisor (stretch, not run).

## What this does not show
- Real hardware: all timings are emulated and load-sensitive; failover margin is thin (18-19 s of 20 s).
- The failover is our prototype over the bench network, not the upstream redundant-BMC design (watched, not carried). A network split between two healthy BMCs is not tested; "0.6 s both in charge" holds for a frozen BMC that wakes up.
- Power is a model with fixed numbers; there are no D-Bus power sensors and no ramp-rate limit. Carbon is an estimate from a static table.
- True re-discovery of a reset device (E41), a restart-and-re-register story, rack-level holds read by the aggregator, power values compared with Redfish: not built (DEVIATIONS 5, 12-15).
- The drain advisor (S8) is reading only.
- One local patch (bmcweb aggregator use-after-free, 0007) is kept in `patches/`; not posted upstream (D-014 waits for project completion).
- Unchanged from P07a: root on the BMC, TPM key, finding F4, E39b, real-hardware validation.

## Results against the plan
See the table in [VERIFY.md](VERIFY.md). Short form: A1, A2, F5, F6, F7 and E41 demonstrated in the emulator within the limits above; S8 reading only; regression of the P07a set on the new images passes (135 kept bundles, all ok, all on s15 / s15-hardened).

## Problems found and fixed during the phase
bmcweb aggregator crashed on every forwarded resource (use-after-free; local patch); the peer daemon held a lock across network calls so two BMCs stalled each other; the power poller retried only every 30 s; a stale QEMU was reused by the boot block; the E25/E25b bundles named the wrong image; E24 failed 2 of 3 on a dropped first request. Details in LOG.md.

## Cost
Cloud host about 4.7 h (estimate from session times, check the Azure bill) = about $0.94 of the $1.2 cap; the VM is deallocated. Remind: do not leave it running.

## Decisions waiting for Nurul
Accept the evidence per item (VERIFY.md table and DEVIATIONS 1-17); whether to create the tag `phase-08-done` and close P08 (I have not); P07h stage R2 and the upstream posting (D-014) stay your own steps.
