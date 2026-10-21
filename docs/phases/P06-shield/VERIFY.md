# P06 · VERIFY (real commands, real output)

Images: **default** = the P05 image, rebuilt bit for bit from the same layer (sha256 prefix 281d3b24bf02); **hardened** = 920585e33936 (final build) · QEMU 11.x (Homebrew; patched fork for I²C/USB lanes) · Date: 2026-10-21/22 · Emulated, not real hardware. Test certificates and a throw-away test signing key only. Findings about open-source gaps are described, never exploited; security-relevant details are in docs/private (not published).
Evidence runs come from a clean tree (the script refuses a dirty tree and, since this phase, refuses when `sentinel run` produced no new bundle). Summary lines: `/tmp/p06-final-summary.txt` (batch 1) and `/tmp/p06-final2-summary.txt` (batch 2), copied into evidence/P06/.

| # | Check | Story / command | Result | Evidence |
|---|---|---|---|---|
| 1 | H1 sweep (E15, E15b) | `e15-route-sweep.yaml` (default), `e15b-route-sweep-hardened.yaml` | PASS both: 1,123 requests (every route/method as Anonymous, ReadOnly, Operator, Administrator; authorized writes not exercised: 137; websocket routes not probed), **0 routes open to a stranger, 0 unexplained differences**, 2 explained (own-account-only rule inside the handler), 9 routes absent in the build. Identical on both images. Sweep ≈ 5 min (limit 15) | evidence/P06/final/e15-*, route-sweep.txt in the run bundles |
| 2 | H1 CI gate | `make shield` | PASS: the mock BMC with one deliberately broken route (`/redfish/v1/Systems/`, stranger gets 200) makes the sweep report exactly that route as OPEN; the clean mock has no findings; 5 parser tests | below |
| 3 | H2/H5 IPMI (E16, E16b) | `e16-ipmi-default-key.yaml`, `e16b-ipmi-hardened.yaml` | PASS: default image: the IPMI daemon carries the constant from CVE-2026-16141 (fingerprint only), UDP 623 listening; after stopping and disabling the units the port is closed. Hardened: daemon absent, port closed. **No RAKP traffic is sent.** The Redfish switch is read-only on this build (HTTP 405 PropertyNotWritable): documented, not hidden | evidence/P06/final/e16*, e16b* |
| 4 | H3 forced password change (E17a) | `e17a-first-login-default.yaml`, `e17a-first-login-hardened.yaml` | PASS: default: `PasswordChangeRequired false`, full access, never asked (finding, shown as such). Hardened: true; normal pages answer 403 until the new password is set (204); then 200; SSH refuses the expired factory password until then | evidence/P06/final/e17a-* |
| 5 | H4/H5 posture (E17) | `e17-posture-default.yaml`, `e17-posture-hardened.yaml` | PASS: **default 30/100, hardened 85/100** (stated margin 55 points); every one of the ten items shows its evidence and a public source (kind public/ours); remaining failures on hardened: mDNS (5353/udp) open, no account lockout threshold. Our checklist, not a certification | posture.txt in each run bundle |
| 6 | H6 bad packages (E18 x4) | `e18-bad-image-hardened.yaml`, `e18-bad-image-default.yaml`, `e18b-default-unsigned.yaml`, `e18c-default-wrongkey.yaml` | PASS. Hardened: good package (signed with the test key) accepted and staged; bit-flipped, unsigned, wrong-key (signed with the public upstream key) refused (activation Failed); truncated and garbage-manifest dropped. **Default: bit-flipped, unsigned and wrong-key packages are ACCEPTED and staged**; truncated and garbage-manifest are dropped. Nothing is flashed or activated. In some runs the update manager aborted after an accepted package (private finding) and was restarted by systemd; the story allows that only where stated | evidence/P06/final/e18*, signature-advisory.txt |
| 7 | H6 fuzz | `bench/fuzz/run-fuzz.sh 1800` | PASS (no crash): libpldm package decoder 163,243,287 executions, coverage 1,130, 0 crashes; pldm package parser 118,944,572 executions, coverage 705, 0 crashes (30 min each, Mac idle). Third planned target cut (ADR 0026). A clean run is not proof of absence | evidence/P06/fuzz/ |
| 8 | H7 CVE watch (E19) | `e19-cve-watch.yaml`, `make cve-watch` | PASS: 123 advisories mention parts of the hardened image's SBOM (37 at CVSS 7.0 or higher), listed as new events; second run with the same list: 0 new. "Mentions" is not "exploitable"; not triaged | evidence/P06/final/e19-cve-watch, evidence/P06/cve-first.csv |
| 9 | H2 secret scan | `shield/secrets.py` over both exported rootfs | PASS: default: factory root password (not forced to change), no image signing key installed, the IPMI constant; hardened: factory password only as "must be changed at first login" (info); no baked host keys, no private keys in either (dropbear host keys are generated at first boot) | evidence/P06/secrets-*.txt |
| 10 | Carried: event stream after restart | `bench/sse-restart-loop.py 10` | **Reproduced and fixed.** Before: 8/10 restarts delivered the leak event; in the 2 failures the bench's stream request never connected (no events at all, not even the HTTP status). Fix: the stream probe reconnects every 3 s until it connects (also re-subscribes after a BMC restart by itself). After: **10/10**, latencies 0.5-3.7 s | evidence/P06/sse-restart.jsonl, sse-restart-after-fix.jsonl |
| 11 | Carried: E01 timeout default | E01 x3 at 1.0 s and x3 at 2.0 s, 1,000 reports each, quiet Mac | Unconfirmed reports per 1,000: **8, 8, 4 at 1.0 s; 2, 1, 1 at 2.0 s**. Default raised to 2.0 s; one E01 at the new default: **0 unconfirmed**, 1,000 acknowledged (evidence/P06-regression/final/e01-lane-a-default-2s). (A first attempt at this experiment was invalid: `--set` passed numbers as text, the run never started, and the evidence script copied the previous bundle six times; found by the identical timestamps; script and `--set` fixed) | evidence/P06-e01-timeout/final |
| 12 | Regression P01-P05 on the default image | 32 stories | **31 of 32 pass.** `three-lane-failover` failed (see check 13). All trust stories (E06-E11, forged part), error stories (E04-E05d, E27), E12-E14 and the flagship pass | evidence/P06-regression/final |
| 13 | **I²C lane in `three-lane-failover` (open)** | six runs after the first bench fix, six after a second experiment | **NOT FIXED.** Counts: P05, before any fix: 4 of 6. After the discovery-wait fix: 6 of 6, then 1 failure in the regression run, then 3 of 6 in a repeat: **9 of 13**. A second experiment (restart pldmd after the endpoints exist) gave 3 of 6 and was reverted. In every failure the first report on the I²C lane gets no acknowledgement and the story falls through to USB. Narrowed cause (evidence from the captures): in failing runs pldmd never sends a PLDM request on the I²C endpoint (only the four MCTP control packets appear), so reports from that lane are not acknowledged; the journal shows pldmd holding stale endpoints after the bench restarts mctpd ("DEGRADED endpoint", "Failed to query device identifiers"). Hot-plug and re-discovery belong to P08 | evidence/P06-failover/final, evidence/P06-failover-pldmd-restart/final |
| 14 | Wire cross-check | `bench/crosscheck-pcaps.py` | PASS: P06-regression 16,389 of 16,389 packets agree (34 captures), P06-failover 2,445 of 2,445 (18 captures); the shield stories have no lane captures | below |
| 15 | Unit and gate tests | `make test`, `make cpp-sanitize` | PASS: 295 passed, 2 skipped; C++ 55 tests under ASan+UBSan | below |
| 16 | Honesty labels | contract tests, READMEs, story notes | "our checklist, not a certification", "no exploit", "emulated", "prototype/built" labels present; the Redfish switch read-only and the signature check advisory stated as measured | tests |
| 17 | Cost | docs/COST-LEDGER.md | VM ≈ 2.5 h ≈ $0.48 of the $1.2 cap (session B was left running about 2 h while debugging: noted) | ledger |

## Raw outputs
```
$ make test            -> 295 passed, 2 skipped, 1 warning in 119.72s
$ make shield          -> 7 passed in 1.35s
$ make cpp-sanitize    -> [  PASSED  ] 55 tests.
$ bench/fuzz/run-fuzz.sh 1800
fuzz-libpldm-package seconds=1800 exit=0 execs=163243287 cov: 1130 crashes=0 corpus=233
fuzz-pldm-package-parser seconds=1800 exit=0 execs=118944572 cov: 705 crashes=0 corpus=117
$ crosscheck-pcaps.py evidence/P06-regression/final -> TOTAL 16389 packets from 34 captures: ... agree on 16389; disagree on 0
$ posture: default score 30/100, hardened score 85/100
```

## Differences from the plan (all in LOG.md)
- gitleaks was not installed; OpenBMC-specific rules written in-house (ADR 0025).
- The Redfish IPMI switch does not exist on this build (read-only); E16 stops the units instead.
- Hardened needed three things the plan did not know: a PAM edit, a stale-key-directory guard, and a one-hunk patch so a failed signature refuses activation (stock code-mgmt is advisory outside field mode). ADR 0023.
- Third fuzz target (manifest reader) cut; reported (ADR 0026).
- Hardened smoke subset (E01, E12, flagship) was not run: those stories open SSH at boot and the hardened image refuses it until the first-login step; hardened is covered by its own stories (E15b, E16b, E17, E17a, E18).
- The update manager abort (private) limits E18 to one accepted package per boot.
- The default ack-timeout changed from 1.0 to 2.0 s after the batch-1 evidence runs (E01 at the new default: 0 unconfirmed).
- **Open: I²C failover (check 13).**
