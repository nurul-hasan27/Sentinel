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
