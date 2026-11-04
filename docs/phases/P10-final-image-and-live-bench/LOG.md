# P10 LOG
- 2026-11-03 queue run 1: make test had 25 pytest temp-dir errors + 1 failure (`No space left on device`, Mac disk 98 %). Cause: disk. Fix: free space, rerun green (696, later 701).
- Wrong image booted through current.mtd; fixed with symlink switch + sha check in the queue.
- Dirty tree made attempts fail; fixed with preflight + wait loop. Possible leftover: 2 runs (bad-night-in-the-rack, e33-ledger-witness attempt-1) carry `sentinel_git_dirty: true` (queue check ignores `evidence/`); not rerun, flagged.
- rsync uploaded .claude/worktrees to the VM; excludes added.
- VM Python 3.12: needed --ignore-requires-python and a lock file. ProtectHome blocked ssh: fixed with HOME=/srv/sentinel-demo/home.
- Hardened: 3 flagships failed 3/3 (setup mistake and root SSH refused by design). Dropped, see PLAN Amendment 2.
- e24b: 3 timing failures (satellite boot 92-175 s vs 120 s) on a loaded Mac; attempt 4 on an idle Mac passed.
- Live check: 85 of 100 stories fail on the stock VM (Ubuntu QEMU 8.2.2, no lane devices / SPDM emulator). Per-story cause not captured (error field null).
- `bench/check-records.py` crashes without a folder argument (use `evidence/P10/runs`).
