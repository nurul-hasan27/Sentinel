# A12: applying pldm Gerrit 96364-96367 (read 2026-11-02, current patch sets)
| # | Base | Result |
|---|---|---|
| 1 | our pin 71b1b2b + our patches 0001-0004 | 96364 applies; 96365 fails (device_updater.hpp, test/meson.build); 96366/96367 not reached |
| 2 | stock 71b1b2b, no local patches | 96364 applies; 96365 fails again |
| 3 | the series' own parent dfb79e8 ("platform-mc: add InstanceNo to terminus name") | all four apply cleanly with `git am -3` |
Cause: the series is based on pldm dfb79e8, newer than our pin by 27 files / +1163 / -106 lines. Using it on our image means moving the pldm pin and re-porting patches 0001-0004 (0003 touches the same fw-update code). Not done: that is a change to the approved plan, waiting for Nurul.
Files: 96364.patch ... 96367.patch (public Gerrit patches, downloaded 2026-11-02).
