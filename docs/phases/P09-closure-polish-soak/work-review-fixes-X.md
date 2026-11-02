# Review fixes X (Mac bench), 2026-11-02

Evidence: evidence/P09/deviations/review-fixes/ (story-runs.log, final/<story>-rN bundles, cpp-sanitize.log, pytest-*.log). Images: s17 / s17-hardened. current.mtd restored to evb-ast2600-p09-s17.static.mtd.

1. Hardened stories, 3 runs each, all passed first attempt (no retries): e42-tpm-ledger-key-hardened 3/3, e32b-hold-release-redfish-hardened 3/3, e41b-lane-reset-rediscovery-hardened 3/3 (validate-run VALID each).
2. scale/hold-watch: each poll is now a probe-sourced trace event (probe ssh, ref holdwatch:poll:N, raw record in ssh.jsonl with active BMC and holds). 5 unit tests pass. E39b on s17: 3/3 pass, same assertions. Per-poll records in bundles: 142 / 143 / 142 (trace and ssh.jsonl equal); BMC 1 in charge ~62, BMC 2 ~63, none 16-17 polls (takeover window).
3. make cpp-sanitize: rc 0. amd-decode-tests 4 passed; coordinator-tests 156 passed (29 suites), ASan+UBSan.
4. pytest orchestrator hwkit: 302 passed, 2 skipped (test_live_hello, test_tui_live: need SENTINEL_LIVE=1). Full `pytest -rs` (what make test runs): 690 passed, 5 skipped; the 3 extra are blocks/observe/metrics-check/tests/test_metrics_check_block.py lines 114, 123, 129: promtool and bench/build-om-validator.sh output needed (not installed here).
5. 20 three-lane-failover bundles curated (trace/result/env/ssh.jsonl, 3.1 MB) in evidence/P09/deviations/track-C/11-bundles/. No source for the "load average about 4" claim was saved anywhere in the repo (no uptime/loadavg capture); it stays unmeasured.
6. make-test-rerun.log committed.
