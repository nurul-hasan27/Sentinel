# P05 · LOG (append as you go; newest at the bottom)

## 2026-10-21 · T1+T3 tests/ for every block, BMC timestamps
Type: decision
What happened: every block now has `tests/`; the contract test requires it (211 tests pass). Trace events carry `source_time_us` (BMC clock) and the console shows it.
Exact error / evidence: pytest "import file mismatch" for same-basename test files; fixed with unique module names.
Time lost: ~20 min. Worth showing in "What it took"? no

## 2026-10-21 · T2 patch fit
Type: discovery
What happened: bmcweb 94207 ps8 + 94266 ps6 and dbus-sensors 83809 ps5 + 92317 ps2 apply cleanly on our pins. Stored as patches. 94207 has symlink-mode files, so the recipe must use `PATCHTOOL = "git"`. See PATCH-FIT.md.
Worth showing in "What it took"? no

## 2026-10-21 · T4 GPIO spike passed on attempt 1
Type: discovery
What happened: `qom-set gpioV4 true/false` on `/machine/soc/gpio` (QMP, from the Mac) gave `RISING EDGE offset: 172` / `FALLING EDGE offset: 172` in `gpiomon gpiochip0 172` on the running p04-fixed image. gpiochip0 has 208 lines; line = 8 x letter index + bit.
Decision: ADR 0019. Fallback (GPIO_SIM) not needed.
Time lost: 0.
Worth showing in "What it took"? yes (the host can make the BMC see a pin change)
