# P07h · 05 Experiments run in R3 (2026-11-02/03)
Plain English: what was run, on which image, how many times, where the files are. Results and numbers: 06-results.md. All emulated, not real hardware.

| ID | Story | Image | Runs | Passed | Evidence |
|---|---|---|---|---|---|
| A1 control | e20b-update-one-pass, e20-update-staged | s17 (sha 714deda597c4; pldm 71b1b2b, same as s19) | 5 + 5 | 10/10 | evidence/P07h-A1 |
| A12 | e20c-update-self-contained | s20 (series) / s19 | 5 / 3 | 8/8 | evidence/P07h-A12 |
| A12 regression | e20b, e20 | s20 | 3 + 3 | 6/6 | evidence/P07h-A12 |
| A12 failure case | e20d-self-contained-device-silent | s19 / s20 / s21 | 3 / 3 / 3 | asserts "failed": 0/3, 0/3, 3/3 | evidence/P07h-A12 |
| A3 | e20e-self-contained-lane-cut | s20 / s19 | 3 / 3 | 6/6 | evidence/P07h-A12 |
| A12 regression | e20c | s21 | 1 | 1/1 | evidence/P07h-A12 |
Images: s19 4f58488f44cc (pldm 71b1b2b), s20 9a102a5abe99 (pldm dfb79e8 + series + re-ported patches), s21 50154fca6de2 (s20 + update-watcher rule). Not run: A2, A4, A7. A5 and A6 were taken from earlier runs (E37, E38, E39b), not rerun.
