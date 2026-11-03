# e20b-update-one-pass — engineering view (PASSED)

image sha256 714deda597c42f7d30c92ee082a91f1cb9fe222e6ada7414a6ec9b9e9aca8983 · git 88abba95ff0a007fa2e532a037aeb7a24e91392f · emulated, not real hardware

## 1. system/bmc-boot [ok]
Starts QEMU -M ast2600-evb with the built OpenBMC image, attaches serial/QMP probes, waits for Redfish ServiceRoot 200, then opens SSH journal and D-Bus probes. Emulated, not real hardware.
- ok: redfish ready 
- outputs: {"boot_seconds": 75.2, "redfish_ready": true}
## 2. trust/provision-anchors [ok]
Reads /etc/sentinel/trust over SSH (dev only): anchors/*.der (SHA-256 each), provisioning.pub, and the Coordinator's ledger entries refvals_loaded / refvals_rejected. Provisioning itself happens at image build time (meta-sentinel sentinel-trust); a production system would provision per device over a secure channel.
- ok: at least one trust anchor is provisioned 
- ok: signed reference values are loaded 
- outputs: {"anchors": ["63edf8c86bfb4982  test-dmtf-sample-ca.der"], "provisioning_key": "96636c3919f41cbc", "refvals_loaded": true, "refvals_sha256": "5e8489e696e12983"}
## 3. trust/attach-device [ok]
Starts DMTF's spdm_responder_emu with the identity's test certificates (emulators/spdm/identities.py), bridges MCTP message type 5 from the serial lane to it (emulators/accelerator/spdm_bridge.py), brings up the BMC side of the lane, and waits until the BMC's spdmd sends its first SPDM request. The BMC (not this block) then verifies the device: VCA, certificate chain against the provisioned anchor, CHALLENGE, measurements. Test certificates only; emulated, not real hardware.
- ok: the BMC started asking identity questions the BMC never sent an SPDM request: is spdmd running and does mctpd list the device as supporting SPDM?
- outputs: {"devices": [{"identity": "genuine", "lane": "serial-a"}], "firmware": "1.0.0", "lane_map": {"serial-a": {"eid": 9, "iface": "set up by the BMC itself (sentinel-mctp-auto)"}}, "spdm_requests": {"serial-a": 4}}
## 4. trust/attestation-verdict [ok]
Polls the evidence ledger over SSH for attestation_received / verdict / hold_set entries written by the Coordinator (which fed on spdmd's ComponentIntegrity IdentityAuthentication status and signed measurements, compared with signed reference values). The failed step is taken from spdmd's own journal lines (they name the step: certificate not anchored, challenge failed, VCA failed, transport not initialised); the wire (a CHALLENGE_AUTH answer seen or not) is only the fallback when the journal says nothing. expect_verdict none = no verdict arrived (the unfixed BMC cannot judge).
- ok: 1 verdict(s) arrived got 1
- ok: verdict is trusted verdicts: ['trusted']
- outputs: {"failed_step": "", "hold": null, "journal_hit": null, "ledger_index": 6, "mismatched_blocks": [], "rule": "attest-trusted", "verdicts": [{"device": "1_9", "identity": "success", "measurements": "match", "rule": "attest-trusted", "verdict": "trusted"}]}
## 6. lifecycle/stage-update [ok]
Builds a PLDM firmware update package with pldm's own tool (header format 1, UUID + OpenBMC.Name descriptors, one component) plus a forced rollback package for the version now running; stores both on the BMC (/var/lib/sentinel/packages); starts the update through the pldmd D-Bus API (Software.Update.StartUpdate on the component object, ApplyTime Immediate or OnReset). The pre-update unit sentinel-update-gate asks the Coordinator (firmware.activate, or firmware.stage for OnReset); pldmd then runs UpdateComponent / RequestFirmwareData / TransferComplete / VerifyComplete / ApplyComplete against the emulated device (libpldm firmware-device responder, two banks). Staged = the image needs a device reset (Gerrit 93800, unmerged: PROTOTYPE). The outcome is read from the signed ledger (update_staged / update_activated / update_failed).
- ok: update outcome is activated got 'activated'; ledger entries [8, 10]; device events ['permit-received', 'update-start', 'staged', 'permit-used', 'reboot', 'ready']
- ok: the device received and verified the image device events: ['permit-received', 'update-start', 'staged', 'permit-used', 'reboot', 'ready']
- outputs: {"apply_time": "Immediate", "device_events": ["permit-received", "update-start", "staged", "permit-used", "reboot", "ready"], "ledger_indexes": [8, 10], "outcome": "activated", "package": {"bytes": 16581, "form": "good", "sha256": "0644fa4530bc206d3e78d2022c151fbd2d1bbe27153c77f71f0aaab4a8acd3f8", "staged": false, "version": "1.1.0"}, "previous_version": "1.0.0", "rollback_package": {"sha256": "42
## 7. lifecycle/post-update-attest [ok]
Reads the signed ledger after the update started: attestation_received (matched_firmware_version, measurements match|mismatch, mismatched blocks) and the attestation verdict (trusted|quarantine) that follow the post-update unit's restart of spdmd and ForgetAttestation. Known-good sets: /etc/sentinel/trust/refvals.json (1.0.0) and refvals.d/*.json, each signed with the provisioning key. The comparison is made by the Coordinator on the BMC; this block only reads it.
- ok: the new firmware was judged trusted verdict 'trusted', measurements 'match'
- ok: its measurements match the known-good values of version 1.1.0 matched '1.1.0'
- outputs: {"ledger_indexes": [11, 12], "matched_version": "1.1.0", "measurements": "match", "mismatched_blocks": [], "verdict": "trusted"}
## 8. lifecycle/rollback-check [ok]
Reads the signed ledger for update_confirmed or update_rolled_back after the update started, and the device's real state (bank, version) from the emulator. The window itself runs on the BMC (sentinel-update-window: device answers PLDM GetTID, last attestation trusted for the expected version, no new hold; two bad polls in a row = unhealthy). Rollback re-sends the stored rollback package (force flag) through the same update agent; the gate asks firmware.rollback.
- ok: the update was confirmed outcome 'confirmed'; update records [10, 13]
- ok: the device runs 1.1.0 device runs 1.1.0 from bank B
- outputs: {"active_bank": "B", "holds": [], "ledger_indexes": [10, 13], "outcome": "confirmed", "time_to_settle_s": 37.7, "version": "1.1.0", "window_s": 30}
## 9. lifecycle/dark-time [ok]
target device: from the emulated device's events since the update started: transfer time, maintenance window (one-step: update start to ready on the new firmware; staged: reset to ready), device dark time (silent to answering). target bmc: polls Redfish and SSH from the host every 0.5 s around `systemctl reboot` or `systemctl soft-reboot` and reports last-answer-before to first-answer-after. Emulated timings (QEMU TCG on a laptop); they show the method and the ratio, not hardware numbers.
- ok: a window and a silent time were measured {'target': 'device', 'kind': 'one-step', 'transfer_s': 38.9, 'window_s': 42.38, 'device_dark_s': 3.001, 'method': None, 'runs': 1, 'redfish_dark_s': None, 'ssh_dark_s': None, 'median_redfish_dark_s': None, 'note': 'emulated timings'}
- outputs: {"device_dark_s": 3.001, "kind": "one-step", "median_redfish_dark_s": null, "method": null, "note": "emulated timings", "redfish_dark_s": null, "runs": 1, "ssh_dark_s": null, "target": "device", "transfer_s": 38.9, "window_s": 42.38}
## 10. core/ledger-verify [ok]
Asks the Coordinator for a fresh signed checkpoint (D-Bus Checkpoint), reads /var/lib/sentinel/ledger.jsonl and the public key over SSH, and verifies with orchestrator/sentinel/ledger_verify.py (independent of the C++ writer): index continuity, prev_hash links, entry hashes, RFC 9162 Merkle root vs every signed C2SP checkpoint (Ed25519). The first successful check pins a witness (entry hashes) in the run folder; later checks compare against it, which also detects truncation and consistent rewrites.
- ok: ledger verifies ledger broken at entry None: 
- outputs: {"checkpoints_ok": 1, "entries": 15, "first_bad_index": null, "ok": true, "reason": "", "root": "11ca9c446b1b3ba22073a6d9488d6726dc3bc34523018e5766fdafe137e9d889"}
