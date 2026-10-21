# P05 · Patch fit check (task 2, 2026-10-21, Mac only, no cloud cost)

Method as in P04: read-only Gerrit REST, `git fetch refs/changes/…` of the current patchsets, applied with `git cherry-pick` on a branch of our pinned source. "Applies" is not "builds": that is proven by the VM build (task 8) and the live stories.

| Change | Pinned base | Patchset | Result | Notes |
|---|---|---|---|---|
| 94207 bmcweb: LeakDetection and detectors (Eric Liu, NVIDIA) | bmcweb bb6b9eb **with our 93952 and 88828 patches applied** | 8 | **applies** | adds routes + schema symlinks (mode 120000); the recipe sets `PATCHTOOL = "git"` so symlinks apply |
| 94266 bmcweb: test for leak detection handlers | same, after 94207 | 6 | **applies** | test files only (tests are not built in the image) |
| 83809 dbus-sensors leakdetector: check event before event_read() | dbus-sensors 393c0f7 (2026-10-15) | 5 | **applies** | stops a libgpiod read on a spurious wake-up |
| 92317 dbus-sensors leakdetector: guard leak event D-Bus calls | same, after 83809 | 2 | **applies** | |
| 82574 dbus-sensors valve monitor | – | 16 | **not carried** (watch) | avoids duplicating; our CDU is a simulator |
Stored in `patches/bmcweb/0003`, `0004` and `patches/dbus-sensors/0001`, `0002`, each with `Upstream-Status: Submitted [<Gerrit link>]`. Nothing was posted or commented upstream.
The dbus-sensors pin of the VM's OpenBMC checkout (SRCREV in `dbus-sensors_git.bb`) is compared with 393c0f7 in task 7; a different pin means a re-check.
