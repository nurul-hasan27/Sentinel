# P07h · 02 Prior art (R1 synthesis, 2026-10-22)
Plain English: what others have already done about firmware that updates without stopping. Details and links: `01a-source-log-bmc.md` (BMC layer) and `01b-source-log-device.md` (device side). Both were written by scouts and are not yet re-verified by the lead; claims below carry the scouts' labels.

## What exists (all with a pause or a precondition)
- **Specs promise a capability and a time, not continuity.** DSP0267 lets a device stop answering while it activates and tells the update agent how long to wait (01b §2). NVMe separates "no reset" from "no pause": a controller may stop processing commands for a declared maximum time (01b S2). The OCP GPU specification says copy can be non-disruptive but activation usually resets and can mean minutes of downtime (01b S7, S20).
- **Runtime activation in the field always quiesces something.** CPU microcode late loading uses stop_machine; Intel TDX runtime update pauses guests; AMD SEV firmware hotload needs no running SEV guests; Google live migration has a sub-second blackout; Caliptra "impactless" update resets only its core while the bus keeps answering (01b S9–S14).
- **Control-plane switchover patterns:** dual routing engines (Juniper ISSU), graceful restart (RFC 3623), IBM's redundant-BMC work in OpenBMC (open design, interfaces merged, failover needs matching code versions) (01a S27–S29, 01b S5, S6).
- **Drain before maintenance** is the standard way to make an interruption invisible to a workload (Kubernetes drain, live migration) (01b S4, S24).
- **Research on live update** with state transfer and checks (LISA'13, Retcon, Orthus, warm-VM reboot) (01b S26–S29).
- **On the BMC itself:** soft-reboot (systemd 254+) keeps the kernel but restarts D-Bus; kexec is blocked on a 2-CPU AST2600 (no CPU hot-unplug, a 2021 attempt not merged); kernel live patching is not offered on 32-bit ARM (agrees with our own ADR 0032); CRIU builds for armv7 but the OpenBMC kernel lacks the option and no recipe exists (01a S1–S17).
- **Fans while the BMC resets:** pid-control's offline failsafe is off by default; the default watchdog reset also resets the PWM block; one public board's fans stop, another sets pins so they run at full speed. QEMU does not model PWM/tach (01a S19, S20, S31–S35).
- **In the OpenBMC update agent:** pldm never requests self-contained activation or uses the estimated time (01b L2). Gerrit 90954 (open) addresses the request bit.

## What the sources say about each approach (labels per the scouts; ranking is R2's job)
| ID | One line |
|---|---|
| A1 | standard practice; the control, not hitless |
| A2 | precedent in the form of core-only reset (Caliptra) and bounded pause; no PLDM concept; emulator shows orchestration only |
| A3 | MCTP has no lane-failover protocol; helps control-dark only if the terminus survives activation |
| A4 | known pattern where spare capacity and drain exist; GPUs are the known exception to migration |
| A5 | OpenBMC re-learns host state after BMC reboot but nothing catches up missed events; fans depend on the board; only a model plant can test it here |
| A6 | IBM's work is active: reuse, do not duplicate; versions must match |
| A7 | building blocks exist (fd store, socket activation, D-Bus name queue); no OpenBMC daemon uses them; per-daemon new code |
| A8 | soft-reboot with a next root exists; all services including D-Bus restart, so still dark |
| A9 | kexec blocked on SMP AST2600; soft-reboot available (our P07 number was `systemctl soft-reboot`: answered from ADR 0032) |
| A10 | not feasible on arm32 (reading only; also in ADR 0032) |
| A11 | low value per cost |
| A12 | not hitless by spec; at best bounded by the estimated time; test 90954 instead of a parallel patch |
| A13 | every precedent has a pause or a precondition: "hitless" in practice means "bounded and declared", not zero |

## Corrections to our own earlier wording
- The earlier scope page (AI-written) listed some precedents as hitless; the sources show each has a pause or a precondition. Do not reuse that page's table.
