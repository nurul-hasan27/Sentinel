# P07 · LOG (append as you go; newest at the bottom)

## 2026-10-22 · T1 facts pass: what the plan could not confirm
Type: discovery.
- Gerrit 93800 (staged update) does **not** apply to our pin 71b1b2b675 as posted (three hunks: two `classificationIndex` uses in device_updater.cpp, and the new function/declaration in update_manager.cpp/.hpp, because our pin has an extra commit "abort on missing component index"). Moved by hand, author kept, carried as `patches/pldm/0003`. It compiled on the VM first time.
- `pldm_fd` (libpldm firmware-device responder) builds on macOS with `-DLIBPLDM_API_TESTING` once a tiny `endian.h` stand-in exists (`bench/fuzz/shim/endian.h`). Its GetFirmwareParameters answered `PLDM_ERROR` until the pending-version string type was UNKNOWN (an ASCII string of length 0 is invalid).
- `QueryDeviceIdentifiers` is command 0x01 (I had 0x04). Fixed in `FWUP_COMMANDS`.
- QEMU: ast2600-evb has one flash chip (num_cs 1) and the watchdog/SMC models keep only the enable bit of WDT2_CTRL: no alternate-boot swap. Confirms the scope decision (BMC image A/B is out).

## 2026-10-22 · T2-T5 first contact with the real update agent
Type: error + discovery (each cost minutes, not hours).
1. `StartUpdate` accepted but pldmd logged "Failed to decode PLDM package header information, response code '1'". Cause: at our pin the update agent reads packages through libpldm's **legacy** decoder, which accepts only package header format revision 1 (identifier F018878C-CB7D-4943-9800-A02F059ACA02). The pldm tool's default example uses format 4. Fix: header format 1 in `packages.py`. Checked with pldm's own parser built on the Mac (`PARSED OK`).
2. Then "Failed to find component classification '10' and identifier '1' for endpoint ID '9'". Cause: pldm's inventory manager creates the **device-level** software object before it parses the component table, so that object's table is empty. Updates must go to the `..._Component_1_<id>` object. After a device restart pldmd creates a new component object and leaves the old one, so the code picks the object whose Version equals what the device reports now.
3. asyncssh `run(input=bytes)` raised `TypeError: utf_8_encode() argument 1 must be str, not bytes` and the BMC's busybox has no `base64`: uploads use `encoding=None`.
4. First "it works": 16,448-byte image, transfer 955 ms (unthrottled lane), device dark 3.0 s measured by the device model; pldmd log "apply complete".

## 2026-10-22 · T6 the gate got an empty answer
Type: error. `sentinel-update-gate` logged `Coordinator: firmware.activate ->  ():` and refused every update. Cause: busctl prints replies as `(ssst) "allow" ...`; my parser expected the signature without parentheses. The shell helpers are now tested with stub commands (`orchestrator/tests/test_lifecycle_scripts.py`) and live. Time lost: about 25 min (one image rebuild cycle was spent before the live bench existed).

## 2026-10-22 · T8 re-attestation after a restart needs a fresh session
Type: discovery. After the pretend SPDM device restarts, `SPDMGetSignedMeasurements` on the old session fails ("libspdm_get_digest failed ... Failed to get certificate digests"), as a real restarted device would behave. A fresh session needs spdmd to start again (`systemctl restart spdmd`, which rediscovers the endpoint with "Found SPDM device"). The Coordinator deduplicates attestations by object path and status, so `ForgetAttestation(device)` is called first. Side effect: every SPDM device on the BMC is re-attested. Also: the bench's SPDM bridge kept a dead connection to the killed responder; it is closed when the responder restarts.

## 2026-10-22 · The healer broke the BMC's start-up
Type: error (my own design). The first `sentinel-heal` restarted `mctpd.service` while the system was still starting ("mctpd.service is active: starting it again"), which tore down the lane set-up; the post-update trust check then found "No SPDM devices found" and a good update was rolled back (E20b run 20261021T224152). Cause: `systemctl is-active --quiet` is false for "activating". Fix: 60 s start-up grace, units that are activating / reloading / deactivating are left alone, and a unit must be down at two looks in a row before it is touched (unit tests added). Lesson: a healer must know what "starting" looks like.

## 2026-10-22 · Rollback of a hung device
Type: design finding. A hung firmware cannot receive its own rollback. Added the standard A/B pattern: a start that never confirms itself (24 s healthy) makes the next start a **recovery mode** where the device answers firmware updates only; the BMC resets the hung device through its reset line first. An applied update clears the flag. The hang is placed 20 s after start so the trust check passes and the window (not the post-update check) catches it.



## 2026-10-22 · A rollback started its own window; releasing a hold looked like a fault
Type: error. E22b: after "rolled back to 1.0.0" the rollback's post-update check started a second health window (the first had already removed its rollback marker), and when the story released the `update-rolled-back` hold the new window saw "a new hold appeared" (any change of the hold list) and rolled back again; the next stage-update got "temporarily unavailable". Fix: the post-update check decides once, at its start, whether it belongs to a rollback and then starts no window; windows count only trouble holds (`drain-recommended`, `device-untrusted:<device>`), a hold that goes away or an unrelated hold (leak) is not a fault. The rollback marker now also needs the window lock and a time stamp younger than 15 min, so a stale marker cannot weaken the gate.

## 2026-10-22 · The boot confirmation counted a hung device as healthy
Type: error. E23: the hung firmware (hangs 20 s after start) never confirmed its start, but the next start was still not in recovery mode, so the rollback hit the same hung firmware again. Cause: `time.monotonic() < dark_until` in the confirm timer (inverted: a hung device has dark_until = infinity). Fix: confirm only while the device is answering; unit tests for hung and healthy firmware.

## 2026-10-22 · The first reset pulse after boot is lost (QEMU GPIO model)
Type: error + discovery. The BMC's reset line (GPIO V7, line 175) is an output the bench reads through the monitor. Three things: (1) libgpiod in the image is v1.6.5 whose `gpioset` releases the line at once unless `-m time -s 2`; (2) the model's `qom-get gpioV7` shows only inputs, so the bench reads the data register `0x1e780088` (bit 15) with `xp`; (3) the very first pulse after a boot did nothing, later ones worked: the model ignores a data write while the pin is still an input (the kernel writes data, then direction). The script now makes the line an output at a low level first, and drives it low again after the pulse (a released output keeps its last value in the register, so a second pulse would not look like an edge). Time lost: about 1 h. Possible upstream observation (QEMU Aspeed GPIO), nothing posted.

## 2026-10-22 · The update agent after a failed verify
Type: discovery (details in docs/private/pldm-fwupdate-failure-path.md, not here). After a device refuses an image, the agent's cancel request goes to a wrong endpoint and the device stays in update mode, refusing the next update ("already in update mode", completion code 129) until its own timer. The BMC side now sends `CancelUpdate` after it has recorded the failure. Also: the agent deletes its task object right after a failure, so the task watcher decides from the agent's log (an update that ended without "apply complete" failed).

## 2026-10-22 · Evidence batch
`bench/run-p07-final.sh` from a clean tree on the final images: 14/14 P07 runs, 5/5 hardened smoke, 39/40 regression. The one failure, E05c (HTTP 404 from bmcweb at the moment the story asked for a host restart), is a start-up race of the test step (the host state manager is not on the bus yet); reruns on the new image: 2 of 3 passed before the fix, the previous image passed 4 of 4 (its story ran later in the boot, 77-102 s against 71 s). The enforcement check now repeats the request while bmcweb answers 404; 5/5 after. Evidence of the failed run is kept (evidence/P07-e05c-before-fix). Not a product defect, but the product (state manager start-up) is slower to publish than the story assumed: worth remembering for P08.

## 2026-10-22 · Cost
VM sessions (UTC): 22:06-22:18, 22:35-22:41, 22:51-22:55, 23:05-23:08, 23:28-23:31, 00:25-00:28, 00:39-00:42, 00:52-00:55, 00:59-01:10: nine sessions, about 0.8 h in total (most builds were incremental, 2-3 minutes), about $0.16. The VM was deallocated after every build.

## 2026-10-22 · Independent review (verifier subagent): what it found and what changed
Type: review. Confirmed: all 64 bundles ok on the stated images with a clean tree, numbers recomputed from the bundles agree, the wire cross-check agrees, the approval hash matches the plan. Findings acted on: (1) a rollback announcement let any update through the gate as `firmware.rollback` (default-allow): now one-shot, needs the window lock, explicit visible rule; (2) a window lock left by a killed window or a soft reboot switched all later windows off: the lock records its owner and a dead owner's lock is taken over; (3) the gate trusts the requested apply time: a staging request whose package activates itself is now detected by the post-update unit and checked as an activation; (4) claims that were stronger than the facts were reworded (REPORT, ADR 0029, ADR 0030); (5) heal-check counted any `config_restored`: now the damaged file's own; (6) hold-release steps now assert the hold is gone; (7) three test files got purpose headers; (8) E05c counts corrected (2 failures of the first 4 runs on the new image). Left for the owner: restated criteria, health window placement, evidence housekeeping (REPORT, "Decisions for Nurul").

## 2026-10-22 · Re-run after the review
Both images rebuilt from commit 3ceb6c0 (VM session 04:41-04:46Z, 0.09 h) and the whole batch run again: 14/14, 5/5, 39/40; the one miss was the flagship `bad-night-in-the-rack` (the live event came after 6.1 s against a 5 s limit; the known sensitivity to a busy host, P05 LATENCY.md); 3 of 3 reruns pass, and a fourth run replaced its evidence; the failing bundle is kept in evidence/P07-flagship-before-rerun. Total P07 cloud time about 0.9 h, about $0.17.

