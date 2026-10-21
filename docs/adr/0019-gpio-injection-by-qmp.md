# ADR 0019 · Leak sensor lines are driven from the host with QMP `qom-set` on the emulated GPIO controller
Date: 2026-10-21 · Phase: P05 · Status: accepted (spike passed on attempt 1 of 3)

## Context
P05 needs a "leak" the BMC's own daemon notices, without faking events. The image's kernel has no `GPIO_SIM` (so no software-made GPIO chip), and the QEMU AST2600 ADC has no settable value.
## Options considered
1. QMP `qom-set` of the bool property of one pin on `/machine/soc/gpio` (the way QEMU's own qtests drive pins). No kernel change for injection; the pin is a real input line of the Linux gpiochip.
2. `GPIO_SIM` kernel fragment plus configfs on the BMC: a kernel rebuild, and the edge would be produced by BMC-side commands (weaker "the world changed, the BMC noticed").
## Decision
Option 1. Spike on the patched OpenBMC QEMU fork, image `p04-fixed`: `gpiomon gpiochip0 172` on the BMC, then `qom-set gpioV4 true` then `false` from the Mac. The BMC printed `RISING EDGE offset: 172` then `FALLING EDGE offset: 172` one second apart. Mapping: line = 8 x (port letter index) + bit, so V4 = 172 (V0-V3 are left alone: boot straps). Planned pins: V4 leak "pan", V5 leak "tray". The `gpio-line-names` DTS patch (task 7) only gives the lines names so the leak daemon and EM config can find them.
## Consequences
The leak block (`facility/leak`) needs only the QMP socket the bench already has. Only the patched fork or stock QEMU's `qom-set` is needed (it also works on Homebrew QEMU: the property is in upstream). Emulated, not real hardware; edge timing is QEMU timing, never presented as sensor timing.
## Evidence and links
docs/phases/P05-facility/LOG.md (spike output), PLAN.md task 4.
