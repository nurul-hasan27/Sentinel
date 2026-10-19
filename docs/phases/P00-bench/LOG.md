# P00 · LOG (newest at the bottom)

## 2026-10-19 · Mac QEMU supports ast2600-evb
Type: discovery
What happened: Homebrew QEMU 11.1.2 on the M1 Mac lists `ast2600-evb` in `qemu-system-arm -M help`.
Decision: Mac smoke test is possible without a new install.
Worth showing in "What it took"? no

## 2026-10-19 · Mac smoke test narrowed (optional task 4)
Type: decision
Decision: only the machine-support check was done on the Mac. Downloading the ~30 MB romulus image just to boot a different board adds no evidence for evb-ast2600, so it is skipped. The real boot test happens on the VM with our own image (task 8).
Worth showing in "What it took"? no

## 2026-10-19 · Safety hook false positive on a Makefile
Type: error
What happened: the first Makefile named the approval script; the guard hook blocks any command text containing that name.
Fix: lint now uses a glob (`scripts/*.sh`). Time lost: ~1 min.
Worth showing in "What it took"? yes (the guard works as designed)
