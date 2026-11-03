# A1 control (P07h R3), 5 runs each, emulated, not real hardware
Image: s17 (bench/.cache/evb-ast2600-p09-s17.static.mtd, sha 714deda597c4; pldm pin 71b1b2b, the same pin as s19). These stories name no image, so they booted the bench's current.mtd link, which pointed to s17. (Earlier text called it s19: corrected 2026-11-03.)
Dark time = ADR 0032 (device-side events).

- e20b-update-one-pass: n=5 window_s median 22.88 max 42.38 | device_dark_s median 3.001 max 3.001 | transfer_s median 19.54
- e20-update-staged: n=5 window_s median 3.0 max 3.0 | device_dark_s median 3.001 max 3.002 | transfer_s median 17.59
