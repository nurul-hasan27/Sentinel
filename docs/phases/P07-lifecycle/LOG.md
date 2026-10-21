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

## 2026-10-22 · Cost
VM session A 22:06:51Z to 22:18Z (first builds, about 0.2 h), session B 22:35:41Z to 22:41Z (0.1 h), session C from 22:51:06Z (in progress).
