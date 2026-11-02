# Block · observe/footprint
Status: prototype · Features: L7 · Since: P09

## In plain words
Reads the build's own list of installed package sizes (Yocto buildhistory, saved with the evidence) and reports the total, the Sentinel packages and their share. Like reading the packing list of a moving truck to see how many boxes are yours.

## What happens inside (step by step)
1. operator → operator · reads `installed-package-sizes.txt` and `image-info.txt` from the saved buildhistory folder · produces the footprint numbers.

## Parameters
| Name | Type | Default | Effect |
|---|---|---|---|
| buildhistory_dir | string | evidence/P09/footprint/buildhistory-s19/default/buildhistory-image | folder copied from the VM build (`buildhistory/images/<machine>/<libc>/<image>`) |
| image | string | evb-ast2600-p09-s19 | label only |
| prefix | string | sentinel- | package name prefix counted as Sentinel |

## Requires / provides
Requires nothing (no BMC). Provides `footprint.recorded`.

## Engineering detail
Line format `N KiB pkg` (buildhistory image feature). The build switch is `SENTINEL_FOOTPRINT=1 bench/rebuild-and-fetch.sh <name>` (adds `INHERIT += "buildhistory vex"` to local.conf between markers; image contents unchanged).

## Reused vs new code
Reuses oe-core `buildhistory.bbclass`; the parser is new (a few lines).

## How it is verified
`tests/test_footprint_block.py` (fixture in a temp folder). A real run needs the saved buildhistory folder from a VM build.

## Known limits
Emulated image, not real hardware: the build is the same one the emulated BMC runs; no real board was measured.
Installed sizes are uncompressed; the flash image is compressed (squashfs/xz). Not a delta against a stock image by itself.

## What this block is and is not (recorded 2026-11-02, independent review)
- Its kind is `check`. It is **not used in any story yet** and has **no run bundle**; it is verified by its unit test only.
- Idle RAM and CPU are **not** measured by this block. They come from `bench/idle-footprint.sh` (run on the VM, outside the block) and `bench/idle-summary.py`; the console reads `evidence/P09/footprint/idle-s19/summary.json`.
- PLAN section 5 listed this block as kind `observe` with a parameter `image` and `requires: image.built`. As built it is kind `check`, `image` is a label only, and it requires nothing. This differs from the plan; the lead records the deviation. block.yaml semantics were not changed.

## History
P09 deviation 27: the earlier footprint.json was written by hand from the VM's deploy folder.
