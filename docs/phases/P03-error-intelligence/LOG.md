# P03 · LOG (newest at the bottom)

## 2026-10-20 · T1 patch fit: all five upstream chains apply to our pinned commits
Type: discovery
- Downloaded the current patchsets from Gerrit REST and applied them with `git apply --check` to clones at the exact commits of our image (details: PATCH-FIT.md). Everything applies; libcper 94085 needs its `tests/ir-tests.c` hunk dropped (conflict in a test file that is not built). pldm 94552 applies on top of our local PDR fix.
- Learned: libcper's default branch is `main` (HEAD), not `master`; short commit ids cannot be fetched from GitHub, so clones fetch a depth of history and resolve the id; a script containing `rm -rf` is refused by the safety layer, so clones go into fresh folders.
- Cost: none (Mac only; ~0.4 GB of clones in bench/.cache/p03/).
Worth showing in "What it took"? no
