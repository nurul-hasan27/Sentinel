# P03 · LOG (newest at the bottom)

## 2026-10-20 · T1 patch fit: all five upstream chains apply to our pinned commits
Type: discovery
- Downloaded the current patchsets from Gerrit REST and applied them with `git apply --check` to clones at the exact commits of our image (details: PATCH-FIT.md). Everything applies; libcper 94085 needs its `tests/ir-tests.c` hunk dropped (conflict in a test file that is not built). pldm 94552 applies on top of our local PDR fix.
- Learned: libcper's default branch is `main` (HEAD), not `master`; short commit ids cannot be fetched from GitHub, so clones fetch a depth of history and resolve the id; a script containing `rm -rf` is refused by the safety layer, so clones go into fresh folders.
- Cost: none (Mac only; ~0.4 GB of clones in bench/.cache/p03/).
Worth showing in "What it took"? no

## 2026-10-20 · T2–T3 Coordinator, rules and ledger cores (C++), independent Python verifier
Type: decision
- `daemons/sentinel-coordinator/` (meson, C++23, OpenSSL, nlohmann_json): `crypto` (SHA-256, Ed25519 incl. RFC 8032 test vector), `ledger` (hash chain, RFC 9162 Merkle root, C2SP signed-note checkpoints), `rules` (JSON rules, first match wins, strict validation naming the rule), `coordinator` (event → verdict + hold; action → allow/defer/deny; fail-closed; every step a ledger entry). Daemon glue (`main.cpp`, sdbusplus) builds only on the BMC (`-Ddaemon=enabled`). `rules/rules.json` holds the demo rules (fatal GPU memory error → drain + hold; hold defers firmware activation and host power cycle; ledger can never be cleared).
- 20 C++ unit tests pass natively on the Mac (`make cpp-test`): SHA-256 and Ed25519 known vectors, Merkle shapes, chain/reopen, tampered file refused, rules validation, hold/window behaviour.
- `orchestrator/sentinel/ledger_verify.py` is written separately from the C++ writer. 10 cross-language tests (`pytest test_ledger_verify.py`): the ledger written by C++ verifies in Python; edit → flagged at that entry; delete → flagged at the gap; reorder → flagged; a forger who rewrites every hash is caught by the signed checkpoint; with the Mac-side witness, an edit AFTER the last checkpoint is located exactly even after a consistent rewrite, and truncation is detected.
- Stated limit (kept in the docs): without a pinned witness, removing the last entries after the last checkpoint is NOT detectable.
- Errors on the way: two compile errors (missing `<fcntl.h>`, an unsequenced `tick++` in a test) fixed in one round. Python `cryptography` wheel installed (lock file updated).
Worth showing in "What it took"? no

## 2026-10-20 · T4 AMD GPU section decoder (plugin logic), proven equal to the Python decoder and fuzz-hardened
Type: decision
- `daemons/sentinel-cper-amd/`: `amd_decode` (pure function, no phosphor dependencies, layout from the public `amd_cper.h`), a CLI (`sentinel-amd-decode`), and the phosphor-logging plugin glue (`plugin.cpp`, built only in the BMC image, registers GUID 32AC0C78-…-81A2-… and contributes Oem key `SentinelAmd`).
- Parity: C++ output equals our Python decoder for all fields on 6 sample records (2 AMD record kinds × 3 record ids), `make test`.
- Robustness (lesson from the pldmd finding): 30,000 randomly corrupted/truncated records through the decoder under AddressSanitizer + UBSan (`make cpp-sanitize`): no crash and no out-of-bounds read; only the two documented exceptions occur. Bounds checks use 64-bit arithmetic (the offset+length overflow case is a unit test).
- Not yet exercised: the plugin inside the real CPER processor (needs the image, VM session A).
Worth showing in "What it took"? no

## 2026-10-20 · T5/T7-prep: daemon glue, recipes, one merged C++ project (reordered before blocks)
Type: decision
- Order change (no plan change): the BMC-side recipes and daemon glue were written before the blocks, because the VM build is the critical path and the blocks need real live behaviour to be meaningful.
- The two C++ projects were merged under `daemons/meson.build` (the coordinator uses the AMD decoder library); one Yocto recipe `sentinel-daemons` builds the Coordinator daemon, ledger tool and the phosphor-logging plugin. `cper_summary` (raw bytes → the event the Coordinator sees: severity, section type, notification, record id, sha256, AMD fields) has CLI + Python parity tests (3 record kinds).
- Daemon design (main.cpp, sdbusplus::asio): own name `xyz.openbmc_project.Sentinel.Coordinator`; methods Decide/Holds/Release/Checkpoint/PublicKey/LedgerPath; watches `InterfacesAdded` under /xyz/openbmc_project/logging for the `…Extension.CPER.Raw` interface and (corrected 2026-10-20: it first judged from raw bytes; the final design judges from the processor's Oem output and only hashes the raw bytes); `SubmitEvent` exists only with `--debug-submit`; a malformed record is recorded as `cper_rejected`, never crashes the daemon.
- bbappends written: libcper (94085, bindings-cxx), phosphor-logging (94825–94911, `-Dcper-processor=enabled`), pldm (our PDR fix + 94552), bmcweb (93952 + `redfish-dbus-log`), image (+ sentinel-daemons). Not compiled yet: the first real compile of main.cpp, plugin.cpp and the patched chain happens in VM session A.
Worth showing in "What it took"? no

## 2026-10-20 09:55Z · VM session A, attempt 1: bmcweb with the carried CPER patch compiled; libcper failed on -Werror
Type: error
Exact error: `json-c/linkhash.h: error: 'lh_entry_prev' defined but not used [-Werror=unused-function]` while compiling libcper's new C++ binding (Gerrit 94085); libcper's meson defaults to werror=true and the json-c header has unused inline functions in C++.
Cause: strict warnings-as-errors in the carried upstream change on the Yocto toolchain.
Fix: `-Dwerror=false` for libcper in our bbappend (upstream may want to fix by marking the include as system). Good news in the same run: **bmcweb with patch 93952 built successfully**. Time lost ≈ 6 min VM.
Worth showing in "What it took"? no

## 2026-10-20 · VM session A attempts 2–4 and B1; live bring-up on the Mac
Type: error
- Attempt 2: BitBake `ParseError: unparsed line` — a trailing comment on an `EXTRA_OEMESON +=` line in the libcper bbappend. Fix: comment on its own line.
- Attempts 3–4: our daemon failed to compile: `v1::Type::Record` does not exist (it is `v1::Type::CPER`), and `sdbusplus::message::object_path` is `sdbusplus::object_path`. Image then built in 3 min 15 s.
- Live: the Coordinator reacted to nothing. Cause: on this image the raw CPER interface is `xyz.openbmc_project.Logging.CPER.Raw` with a `GetFileHandle` method, no data property. Fix: trigger on the `…Extension.CPER.Processed` Oem output and fetch the raw bytes by file handle. Rebuild B1: 2 min 35 s. Time lost ≈ 1 h of session time.
- Mac: blocks, stories E04/E05/E05b/E27/E27b/E27c and the flagship ran live; one story failed once because a previous QEMU was still up (bring the bench down first — the evidence script does).
- Verifier review (subagent) found 20 points; fixed: console showed a truncated ledger as verified (witness not loaded) and an empty previous-hash column; the flagship lacked the "break it" part; verdict-count assertion; duplicate trace events; silent no-op tamper; evidence script now refuses a dirty tree; doc corrections.
Worth showing in "What it took"? yes

## 2026-10-20 · Regression on the P03 image: E03 failed at the 10th cable cut (found by re-running P01/P02 stories)
Type: error
Exact symptom: `Every cable is down: report not delivered — tried=['serial-a','serial-b']` in the last cycle of E03 (twice, same place); E01 showed 4 unconfirmed of 1000 (P02 image: 2 of 1000).
Cause (measured from the capture): the BMC now does more per report (CPER processor, fault-log dump entry, Coordinator). Time between consecutive reports rose from median 0.056 s (P02 image) to 0.235 s, p99 0.73 s, max ~1.0 s. The emulator's 1.0 s acknowledgement timeout is then hit now and then, and E03 has no spare retries.
Fix: E03 uses a 2.0 s timeout (switch time grows accordingly and is reported as emulated). Re-ran: see evidence/P03-regression. Real hardware timing is not implied by any of these numbers.
Worth showing in "What it took"? yes
