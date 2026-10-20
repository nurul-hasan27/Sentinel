# P03 · Patch fit check (task 1, 2026-10-20, Mac only, no cloud cost)

Each upstream change was downloaded from Gerrit (current patchset) and applied with `git apply --check` to the exact commit our image uses.

| Change | Repo @ our pinned commit | Patchset | Applies? | Notes |
|---|---|---|---|---|
| 94825 cper: add trivial processing daemon | phosphor-logging ea99e22 (2026-10-14) | 6 | yes | adds `cper/` and meson option `cper-processor` |
| 94826 cper: read CPER binary | " | 6 | yes (after 94825) | |
| 94827 cper: decode: add libcper decoding | " | 10 | yes | dependency `libcper-cxx` (pkg-config) |
| 94828 cper: add OEM registration API | " | 10 | yes | `<phosphor-logging/cper.hpp>` v1 |
| 94911 cper: implement oem parser registry | " | 6 | yes | plugin dir `/usr/lib/phosphor-logging/cper-decoders` |
| 94085 libcper: bindings-cxx | libcper 3a81ccb (2026-10-06) | 3 | **yes, without the `tests/ir-tests.c` hunk** (conflicts with our pinned version; tests are not built in the image) | needs `-Dbindings-cxx=enabled` and `nlohmann-json` in DEPENDS |
| 94552 pldm: submit events for processing | pldm 71b1b2b (2026-10-15) | 2 | yes, and **together with our local PDR fix** (patches/pldm/0001) | |
| 93952 bmcweb: LogEntry CPER interfaces | bmcweb bb6b9eb (2026-10-16) | 6 | yes | Ed Tanous requested route renames (CPERRawLog → CPER); we pin patchset 6 |

Stored in `patches/{phosphor-logging,libcper,pldm,bmcweb}/` with an added `Upstream-Status: Submitted [<gerrit url>]` line (Yocto requires it). All are Apache-2.0 and unmerged as of 2026-10-20; we follow them as they merge and drop each patch when its SRCREV contains it.
"Applies" does not mean "builds and works": that is proven in VM session A (task 7) and the live tests.
