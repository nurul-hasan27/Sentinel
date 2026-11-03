# P07h · 08 Recommended design (R4, 2026-11-03)
Plain English: how the pieces that worked fit together into one update procedure, and what is still missing. Emulated, not real hardware.

## The layered design
1. **Device layer (accelerator firmware):** package asks for self-contained activation; the BMC's update agent sends ActivateFirmware, reads the device's estimated time, then polls GetStatus until the device is back in IDLE or a deadline passes (open pldm series 96364-96367). Result so far: silent 3.0 s, confirmed back at about 6.3 s; a device that does not return is reported as failed (E20d, with our watcher rule).
2. **Safety gate around the device update (already built in P07/P07a, reused):** signed release list, Coordinator permit, attestation after the update, 30 s health window, automatic rollback. No new block.
3. **BMC layer, planned update:** use the **peer BMC** (A6 / E39b): update the standby first, check it, take over (18 s measured), keep the hold and all records, then update the old active BMC.
4. **BMC layer, single BMC (no peer):** **prepare the blind window** (A5 / E38): Coordinator decides, host and rack get a safe state, the missed events are caught up afterwards. The BMC stays dark about 2.6 to 3.4 minutes (web interface 155 to 191 s, shell 170 to 204 s), but the damage during it is removed in the model.
5. **Measurement:** `lifecycle/dark-time` reports the silent time per run, so every claim in the brief comes from a probe.

## Blocks
No new block was needed. The only additions are small: `lifecycle/stage-update` got an `activation` option (self-contained), `trust/attach-device` got `firmware_lane_cut_s` (a fault for tests), the emulated device advertises the self-contained method, and the update watcher recognises pldmd's timeout line. `lifecycle/handover` (the candidate block for A2/A4) was **not built** because A2 was not run.

## Where the code lives
Research branch `p07h-r3-pldm-series` (not merged into main): pldm `dfb79e8` + the four Gerrit changes + our four re-ported patches (0005-0008). Main and the s17/s19 evidence images still use the old pldm. Merging is a separate decision for Nurul.

## What is still missing
- A real device: all device timing is a software model. Real devices may be silent longer, reset, or fail to return.
- A third BMC, hardened-image runs of E39b, and a real fan/pump plant.
- A2 (hand-over), A4 (spare device), A7 (daemon replace).
- Upstream status: the pldm series is unmerged and may change; our test names the patch set read on 2026-11-02.

## Next steps (suggested, Nurul decides)
1. Share the brief (09-brief.md) with the manager.
2. Optional, after the clean-room check and his explicit yes: post a test note on Gerrit 96364-96367 and mention the overlap with 93800.
3. Hardware: ask a lab with a PLDM firmware device whether the same stories can run there.
