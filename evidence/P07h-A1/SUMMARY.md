# A1 control (P07h R3), 5 runs each, emulated, not real hardware
Image: s19 default (sha 714deda597c4, pldm pin 71b1b2b; stories resolved 'default' to s19, not s17)
Dark time = ADR 0032 (device-side events).

- e20b-update-one-pass: n=5 window_s median 22.88 max 42.38 | device_dark_s median 3.001 max 3.001 | transfer_s median 19.54
- e20-update-staged: n=5 window_s median 3.0 max 3.0 | device_dark_s median 3.001 max 3.002 | transfer_s median 17.59
