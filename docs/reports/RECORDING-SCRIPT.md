# Demo recording script (about 12 minutes). Banner on screen throughout: EMULATED · NOT REAL HARDWARE
Setup: `make console`, open the console; default image `s17`. Use presenter mode (`#/presenter`) and `sentinel run <story> --speed 4` where a step waits.
| # | Show | Say (plain words) | Story / screen |
|---|---|---|---|
| 1 | Scenarios page | "Every feature is a block. A story is blocks in a row, run live." | `#/` |
| 2 | A leak, a hold, the answer | "Water is reported. The cooling valve closes and a safety hold opens. Nothing restarts until two people agree." | `stories/bad-night-in-the-rack.yaml` |
| 3 | Two-person release | "A read-only login is refused. The same person twice counts once. A root shell calling the service directly is refused." | `stories/e32b-hold-release-redfish.yaml` |
| 4 | Update under fire | "A firmware update runs while a device lies. The BMC rolls it back and quarantines the device." | `stories/flagship-update-under-fire.yaml` |
| 5 | The BMC reboots mid-update | "The update waits and resumes. Nothing is lost." | `stories/e31e-staged-update-survives-bmc-reboot.yaml` |
| 6 | Rack day | "A second BMC takes over with the hold still open." | `stories/flagship-rack-day.yaml` |
| 7 | Break it | "Pick a story, change an input, watch it fail on purpose." | `#/break-it` |
| 8 | Soak and CVE boxes | "About 22 hours, 120 cycles, all pass. The memory check failed, and the screen says so." | `#/soak` |
| 9 | Replay | "Every run is saved. Replay shows the same journey." | `#/run/replay/<run-id>` |
Close: "Emulator only. Next: real hardware, then OpenBMC's security process." Do not show: any unlabelled number.
