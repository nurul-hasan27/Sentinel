# P07h R1 · Source log, part 1a: BMC layer (question-tree branches 2, 3, 4; approaches A5-A11)
Stage: R1 (reading only). Accessed: 2026-10-22 (all entries). Public sources only; nothing about Dell iDRAC internals.
Labels: [fact] = the researcher opened the source and it says this; [reading] = interpretation; [unknown] = not found or could not open.
Weak sources are marked WEAK. **Provenance: written by an upstream-scout subagent; saved by the lead without re-opening every source. The lead has not independently re-verified these entries; treat each [fact] as "reported by the scout" until R2 re-checks the ones a decision depends on.**
Snapshots used for "HEAD" reads (shallow clones, 2026-10-22): openbmc/docs 912f28c (2026-10-14), phosphor-bmc-code-mgmt f066bd2 (2026-10-20), phosphor-pid-control b2a20e3 (2026-10-21), phosphor-state-manager f10b56e (2026-10-19), openbmc/openbmc d70781a (2026-10-22), torvalds/linux master (head commit 2026-10-22).

## Branch 2 - BMC software layer (A7 daemon swap, A8 A/B userspace, A11 CRIU)

S1. systemd-soft-reboot.service(8). https://www.freedesktop.org/software/systemd/man/latest/systemd-soft-reboot.service.html
- [fact] Restarts userspace only. Firmware, boot loader, kernel and initrd are skipped. If /run/nextroot/ exists, systemd switches root to it before re-executing.
- [fact] Kept: fd-store contents of units that stay up (or have FileDescriptorStorePreserve=), open .socket fds, /run, and services marked SurviveFinalKillSignal=yes.
- [fact] Not kept: the D-Bus broker is stopped and restarted, so D-Bus clients must reconnect. The kernel and its /proc/sys and /sys settings stay as they are.
- [fact] The page advises using this sparingly. Page header shows systemd 262.
- [reading] /run/nextroot is a ready-made "switch to a new root" for A8. Because D-Bus restarts, every OpenBMC daemon's D-Bus objects go away and come back.

S2. systemd NEWS. https://raw.githubusercontent.com/systemd/systemd/main/NEWS
- [fact] The "soft-reboot" mechanism appears in the CHANGES WITH 254 section.

S3. OpenBMC tree, systemd recipe. upstream-layers/openembedded-core/meta/recipes-core/systemd/systemd_261.2.bb (openbmc/openbmc d70781a)
- [fact] systemd 261.2 is in the tree. [reading] So soft-reboot and the fd store are available to an OpenBMC build. Whether evb-ast2600 enables anything needed is [unknown].

S4. systemd File Descriptor Store. https://systemd.io/FILE_DESCRIPTOR_STORE/
- [fact] A service hands fds to systemd with sd_pid_notify_with_fds and FDSTORE=1, and gets them back on its next start. Off by default (FileDescriptorStoreMax=0).
- [fact] A restart job for a service leaves the fdstore intact. A separate stop followed by start likely does not keep it. The store survives soft-reboot with FileDescriptorStorePreserve=.
- [unknown] The page does not cover daemon-reexec.

S5. systemctl(1). https://www.freedesktop.org/software/systemd/man/latest/systemctl.html
- [fact] daemon-reexec saves systemd's own state, re-executes and restores it. Sockets systemd listens on stay reachable.
- [reading] This replaces PID 1 only, not our daemons, so for A7 it is not a daemon-swap tool by itself.

S6. D-Bus specification, RequestName. https://dbus.freedesktop.org/doc/dbus-specification.html
- [fact] Each bus name has a queue of would-be owners. A new owner can take a name only if the current owner allowed replacement (ALLOW_REPLACEMENT) and the new one asks for it (REPLACE_EXISTING). The old owner then gets NameLost.
- [fact] When the owner releases the name or disconnects, the next owner in the queue becomes the owner.
- [reading] A new daemon could wait in the queue and take the name the moment the old one exits. That gives name hand-over, not object or state hand-over. Whether sdbusplus daemons in OpenBMC set these flags is [unknown].

S7. bmcweb socket unit. https://raw.githubusercontent.com/openbmc/bmcweb/master/config/bmcweb.socket.in
- [fact] bmcweb is socket-activated: a systemd .socket unit holds the listening port for bmcweb.service.
- [reading] OpenBMC already uses socket activation, so new connections queue in the kernel while bmcweb restarts. A GitHub code search for "FDSTORE" or "FileDescriptorStoreMax" in org:openbmc returned 0 hits. [reading, WEAK: that search index is not exhaustive.]

S8. OpenBMC flash layout. openbmc/docs architecture/code-update/flash-layout.md (912f28c)
- [fact] The root filesystem is read-only squashfs. The initramfs merges it with a writable layer using overlayfs.
- [fact] obmc-init.sh mounts that overlay on /root and ends with `exec switch_root /root $init` (meta-phosphor/recipes-phosphor/initrdscripts/files/obmc-init.sh).
- [reading] The A/B root switch happens today only at boot, in the initramfs. A runtime switch (A8) would need /run/nextroot plus soft-reboot (S1), which no OpenBMC source found uses. [unknown] whether any public OpenBMC platform does.

S9. CRIU source tree and CI. https://github.com/checkpoint-restore/criu (compel/arch/, .github/workflows/)
- [fact] compel/arch has an "arm" directory next to aarch64, x86 and others. Latest tag: v4.3.
- [fact] The daily cross-compile CI builds the armv7-stable-cross target.
- [reading] This shows CRIU builds for armv7. It does not show that checkpoint/restore runs on armv7.
- [fact] criu.org Main_Page lists no architectures.

S10. CRIU on ARM32, older evidence.
- Search snippets only, not opened [WEAK]: lists.openvz.org/pipermail/criu/2016-April/027415.html and 2017-April/037029.html, plus an LKML thread on ARM32 vDSO mremap (2017). They suggest ARM32 support was fragile around 2016-2017. Current relevance [unknown].
- Buildroot criu Config.in lists ARMv7 [WEAK: third-party packaging, seen in a snippet only].

S11. OpenBMC AST2600 kernel config. meta-aspeed/recipes-kernel/linux/linux-aspeed/aspeed-g6/defconfig (last change 2025-01-15). Kernel recipe: linux-aspeed_git.bb, dev-6.18, 6.18.57.
- [fact] CONFIG_SMP=y and CONFIG_KEXEC=y are set. CONFIG_NAMESPACES=y and CONFIG_USER_NS=y are set. CONFIG_CHECKPOINT_RESTORE and CONFIG_LIVEPATCH do not appear.
- [reading] CRIU would need a kernel rebuilt with CHECKPOINT_RESTORE (default off).
- [fact] No CRIU recipe exists anywhere in the openbmc/openbmc tree (no file name contains "criu").

## Branch 3 - BMC kernel layer (A9 kexec/soft-reboot, A10 live patch)

S12. Linux kernel/livepatch/Kconfig and arch Kconfigs (torvalds/linux master)
- [fact] LIVEPATCH depends on HAVE_LIVEPATCH plus dynamic ftrace with regs or args.
- [fact] arch/arm64/Kconfig selects HAVE_LIVEPATCH. arch/arm/Kconfig does not mention LIVEPATCH at all.
- [reading] Upstream Linux offers no kernel live patching on 32-bit ARM (AST2600 is Cortex-A7).

S13. kpatch recipe in OpenBMC. upstream-layers/meta-openembedded/meta-oe/recipes-kernel/kpatch/kpatch.inc
- [fact] COMPATIBLE_HOST = "(x86_64).*-linux". [reading] The Yocto kpatch tooling is x86_64 only.

S14. ARM kexec code. torvalds/linux arch/arm/kernel/machine_kexec.c and arch/arm/Kconfig
- [fact] kexec prepare fails with -EINVAL when there is more than one possible CPU, secondary boot is supported, and the platform cannot hot-unplug CPUs. A code comment says kexec will not work reliably without hotplug.
- [fact] ARCH_SUPPORTS_KEXEC is (!SMP || PM_SLEEP_SMP) && MMU.
- [reading] On ARMv7 with default SUSPEND the Kconfig condition holds, so CONFIG_KEXEC=y survives. Checking the built .config is still open.

S15. Aspeed SMP code. arch/arm/mach-aspeed/platsmp.c in torvalds/linux master and in openbmc/linux dev-6.18
- [fact] Only smp_prepare_cpus and smp_boot_secondary are defined. There is no cpu_die or cpu_kill.
- [reading] By S14, kexec should refuse to load on a 2-CPU AST2600 unless booted with one possible CPU. Not tested by us.

S16. OpenBMC list thread "My kexec test patches for OpenBMC", Feb-Mar 2021. (fetched with curl; WebFetch got HTTP 403)
- https://lists.ozlabs.org/pipermail/openbmc/2021-February/025081.html [fact] Bruce Mitchell (IBM) tested kexec in QEMU -M tacoma-bmc (an AST2600 machine) with maxcpus=1. The patch adds aspeed_g6_cpu_die and aspeed_g6_cpu_kill.
- https://lists.ozlabs.org/pipermail/openbmc/2021-February/025140.html [fact] Joel Stanley tested a branch, github.com/shenki/linux ast2600-kexec. After kexec, "CPU1: failed to come online". The next step is to leave the second CPU ready for the new kernel.
- https://lists.ozlabs.org/pipermail/openbmc/2021-March/025374.html [fact] Mitchell suggests Joel submit the changes upstream.
- [reading] By S15, it was not merged. Nothing newer was found [unknown beyond that].

S17. OpenBMC Gerrit, query message:kexec (https://gerrit.openbmc.org/changes/?q=message:kexec)
- [fact] Only subtree bumps and unrelated changes came back. No kexec feature change is open or merged. [fact] message:soft-reboot returned nothing.

S18. kexec-tools in the OpenBMC tree. upstream-layers/openembedded-core/meta/recipes-kernel/kexec/kexec-tools_2.0.32.bb
- [fact] The recipe is present. [unknown] Whether it is in the evb-ast2600 image.

S19. QEMU Aspeed docs. https://www.qemu.org/docs/master/system/arm/aspeed.html
- [fact] ast2600-evb is listed (Cortex-A7). The watchdog is listed as supported. "PWM and Fan Controller" is listed as missing. Nothing on kexec.

S20. QEMU source. gitlab.com/qemu-project/qemu hw/watchdog/wdt_aspeed.c and hw/misc/aspeed_pwm.c
- [fact] The watchdog model stores the reset-mask registers. On expiry it calls watchdog_perform_action(). [reading] That resets the whole machine; the masks do not seem to be applied.
- [fact] aspeed_pwm.c is a small register model (about 2.9 kB, last commit 2026-06-07). [reading] Fan behaviour during a reset cannot be observed in QEMU, which matches the P07h risk table.

## Branch 4 - BMC as a whole (A5 blind window, A6 peer BMC; code update; fans)

S21. Design "BMC Reset with Host Booted" (Geissler, created 2020-06-23). openbmc/docs designs/bmc-reset-with-host-up.md
- [fact] On a BMC reboot it checks whether the host is up, using IPMI SMS_ATN or a PLDM GetTID. If so it writes /run/openbmc/host@0-on, and power-on units are skipped by a ConditionPathExists check.
- [fact] Service files exist in phosphor-state-manager HEAD: phosphor-reset-host-running@, phosphor-reset-host-recovery@, phosphor-reset-host-reboot-attempts@.
- [reading] OpenBMC already supports "BMC reboots while the host keeps running". It re-learns state after the reboot; it does not cover the window itself.

S22. Design "BMC Boot Ready" (Geissler, created 2022-05-12). designs/bmc-boot-ready.md
- [fact] Power and boot requests made before the BMC reaches Ready are queued and run once Ready is reached. Ready means multi-user.target has started.
- [reading] This is a catch-up for requests, not for missed sensor or error events (A5's "catch-up of missed events" is not covered).

S23. Design "BMC Service Failure Debug and Recovery" (Jeffery, created 2021-05-06). designs/bmc-service-failure-debug-and-recovery.md
- [fact] It maps failure types to recovery actions, with BMC reboot as the last resort when a service fails repeatedly. [reading] Relevant to A7 because restart policy is where a swap would plug in.

S24. Code Update design (Gill, created 2023-08-04, last updated 2025-08-29). designs/code-update.md
- [fact] Update flow: StartUpdate(Image, ApplyTime) and Activation states NotReady, Ready, Activating, Active. ActivationBlocksTransition blocks state changes during an update.
- [fact] With ApplyTime == Immediate the device or BMC is reset after activation.

S25. phosphor-bmc-code-mgmt at HEAD. bmc/activation.cpp
- [fact] Reboots are blocked while activating (reboot-guard-enable.service).
- [fact] If ApplyTime is Immediate, the BMC reboots through force-reboot.service. Otherwise it logs that a reboot is needed to activate.
- [reading] At HEAD, a new BMC image always takes effect through a full BMC reboot. There is no in-place or soft-reboot path.

S26. phosphor-state-manager at HEAD. bmc_state_manager.cpp
- [fact] Transition::Reboot maps to reboot.target. HardReboot "does not shutdown any services".
- [reading] There is no soft-reboot transition in the BMC state interface.

S27. Redundant BMC design, OPEN. Gerrit 70233, designs/redundant-bmc.md (Spinler; created 2024-03-22; updated 2025-11-11; status NEW, no Code-Review votes). https://gerrit.openbmc.org/c/openbmc/docs/+/70233
- [fact] Roles: one active BMC and one passive. Fan control does not run on the passive. Heartbeat between the two. D-Bus properties FailoversAllowed, FailoverImminent, FailoverInProgress, and a StartFailover method.
- [fact] Failover is not required when the active BMC just reboots. The host or a management console decides on failover.
- [fact] Failover requires matching code versions and the passive BMC at Ready. The flow includes a 10 s "imminent" pause and putting the old active BMC in reset.

S28. Redundant BMC data sync design, OPEN. Gerrit 71039 (Iyyar; created 2024-04-26; status NEW). https://gerrit.openbmc.org/c/openbmc/docs/+/71039
- [fact] Uses inotify plus rsync to mirror configured files to the sibling BMC.

S29. Redundant BMC code in flight (Gerrit query message:"redundant bmc" OR rbmc)
- [fact] Merged 2026 changes: openpower-vpd-parser "Handle collection status property on failover" (94434); phosphor-logging "PEL: Add RBMC local CFAM errors" (93989).
- [fact] Open: bmcweb "RBMC: Get redundancy information for manager" (82790); phosphor-dbus-interfaces "State:RBMC: Add new DisabledRedundancyReason" (93903).
- [fact] phosphor-dbus-interfaces already has State/BMC/Redundancy.interface.yaml (last commit 2026-05-28) and Control/Failover.interface.yaml.
- [reading] IBM is actively building peer-BMC support. A6 must reuse it and not duplicate it.

S30. Mailing-list threads on redundancy
- https://lists.ozlabs.org/pipermail/openbmc/2023-December/034667.html (Geissler, 2023-12-14), fetched with curl. [fact] Active and passive BMCs share the hardware through a hardware mux. corosync/pacemaker were explored and found heavy. Role changes are mostly driven by external managers.
- Search snippets only, not opened [WEAK]: 2018-January/010566.html (Intel/IBM sled-master election) and 2022-August/031814.html (multi-BMC coordinator).

S31. phosphor-pid-control at HEAD. configure.md; commit 7e63502 (Patrick Rudolph, 2023-10-13)
- [fact] Build option offline-failsafe-pwm sets fans to the failsafe percent while the controller is offline (rebuilding config or shutting down).
- [fact] The commit says it "doesn't cover the case of a program crash". Crash handling is left to systemd.
- [fact] meta-phosphor phosphor-pid-control_git.bb leaves PACKAGECONFIG empty by default, with an "offline-failsafe" option. [reading] It is off unless a board turns it on.

S32. Linux Aspeed watchdog binding and header (torvalds/linux master): bindings/watchdog/aspeed,ast2400-wdt.yaml and include/dt-bindings/watchdog/aspeed-wdt.h
- [fact] aspeed,reset-mask picks which peripherals a watchdog reset touches. AST2600_WDT_RESET2_PWM is bit 13. AST2600_WDT_RESET2_DEFAULT = 0x03fffff1.
- [reading] Bit 13 is set in the default, so a default watchdog-driven BMC reset also resets the PWM block. A board could mask it.

S33. Linux AST2600 PWM driver. drivers/hwmon/aspeed-g6-pwm-tach.c
- [fact] The header comment says that when PIN_ENABLE is clear the controller drives the inactive level. The driver de-asserts the reset on probe.
- [reading] Fan speed while the pin is inactive depends on the board (pull-ups, the fan's own default). [unknown] for evb-ast2600.

S34. Board commit, meta-ampere mtjade u-boot (Thang Q. Nguyen, 2020-12-22, openbmc/openbmc dd68b8bdc0ce)
- [fact] On that board "FANs do not run at all" while the BMC resets. The fix sets the PWM pins to GPIO inputs in u-boot so the fans run at full speed.
- [reading] Strong public evidence that the A5 blind window is a real thermal risk on some boards.

S35. Commit "Make use of obmc-fan-control-ready@.target" (Matt Spinler, 2017-05-16, openbmc/openbmc bde651bb18ca)
- [fact] It says that on a runtime reboot "The watchdog would have already brought the fans to high speed".
- [reading, WEAK as general evidence] This watchdog is board-specific, likely the fan controller's own; IBM Witherspoon era. Not opened beyond the commit message.

S36. Other leads, search snippets only [WEAK, not opened]
- meta-quanta gsj "Lower fan speed to default duty as booting and rebooting" (Gerrit gitiles 38e869d7; WebFetch got 404).
- US patent US11836100B1, redundant BMC, Google Patents. A patent is not code; read only for prior art in 02-prior-art.md.

## (a) Feasibility per approach, as the sources say
- **A5 blind-window shortening:** [reading] OpenBMC already re-syncs with a running host after a BMC reboot (S21, S22); nothing upstream catches up missed events. [fact] Fans during the reset depend on the board: on some boards they stop (S34); the default watchdog reset also resets PWM (S32). [fact] QEMU cannot show fan physics (S19, S20); testable only with the P07a-H1 model plant.
- **A6 peer BMC:** [fact] Active work by IBM: open designs 70233 and 71039, interfaces merged, code merged in 2026 (S27-S29). Failover needs matching code versions (S27). [reading] During a BMC update with differing versions the design forbids failover unless order and versions are handled. Reuse; do not duplicate.
- **A7 single-daemon swap:** [fact] Building blocks exist: fd store survives a service restart, socket activation, D-Bus name queue and replacement (S4, S6, S7). [reading] No OpenBMC daemon uses the fd store, and D-Bus object state is not handed over. Feasible only per daemon with new code.
- **A8 A/B userspace switch:** [fact] systemd 254+ soft-reboot with /run/nextroot switches root without a kernel reboot (S1-S3). OpenBMC's switch is boot-time only (S8, S25). [reading] Every service restarts, including D-Bus, so services are dark during the switch even though the kernel stays up.
- **A9 kexec / soft-reboot:** kexec [reading] blocked on SMP AST2600 because there is no CPU hot-unplug in mainline or openbmc dev-6.18 (S14, S15); a 2021 attempt was never merged (S16). Soft-reboot: available (S1-S3). Whether P07's "soft-reboot" measurement used this mechanism is [unknown].
- **A10 kernel live patch:** [fact] Not offered on 32-bit ARM upstream; arm64 only (S12). kpatch tooling in Yocto is x86_64 only (S13). [reading] Not feasible on AST2600. Reading only; drop from R3.
- **A11 CRIU:** [fact] The armv7 port exists and is cross-compiled in CI (S9). [fact] The OpenBMC kernel lacks CHECKPOINT_RESTORE and there is no recipe (S11). [reading] Restoring a daemon's live D-Bus connection is unlikely to be transparent. Low value per cost.

## (b) New sources for docs/clean-room.md (all public, accessed 2026-10-22)
systemd man pages (soft-reboot, systemctl), systemd.io FILE_DESCRIPTOR_STORE, systemd NEWS v254; D-Bus specification; Linux kernel files listed in S12-S15, S32, S33; openbmc/linux dev-6.18 platsmp.c; openbmc/openbmc meta-aspeed defconfig, linux-aspeed recipe, obmc-init.sh, phosphor-pid-control recipe, systemd_261.2.bb, kexec-tools, kpatch.inc, commits dd68b8bdc0ce and bde651bb18ca; openbmc/docs designs (bmc-reset-with-host-up, bmc-boot-ready, bmc-service-failure-debug-and-recovery, code-update, flash-layout); Gerrit docs 70233 and 71039, bmcweb 82790, phosphor-dbus-interfaces 93903 (open), openpower-vpd-parser 94434 and phosphor-logging 93989 (merged); phosphor-dbus-interfaces State/BMC/Redundancy and Control/Failover; component repos (code-mgmt activation.cpp, state-manager, pid-control configure.md and 7e63502, bmcweb socket unit); OpenBMC list threads 2021-February/025081, 025140, 2021-March/025374, 2023-December/034667; QEMU Aspeed docs, wdt_aspeed.c, aspeed_pwm.c; CRIU repository and criu.org.

## (c) Open questions
1. Does our evb-ast2600 build's .config keep CONFIG_KEXEC=y, and does `kexec -l` really fail with EINVAL as S14 and S15 predict? (cheap check in R3, needs a VM)
2. Was P07's "soft-reboot 67 s" the systemd soft-reboot mechanism or something else? Check against P07 evidence before A9 is ranked.
3. Do sdbusplus or OpenBMC daemons request names with ALLOW_REPLACEMENT, so that A7 name hand-over is possible without patches?
4. Which repo holds the IBM redundant-BMC application (heartbeat, StartFailover)? Not found. [unknown]
5. Does the RBMC design allow failover during a BMC code update, given the matching-version rule? Ask on Gerrit 70233 only after D-014 allows outside contact.
6. What does evb-ast2600 hardware do with fans while PWM is reset? It cannot be found from public sources or QEMU. [unknown, needs real hardware]
7. Does CRIU restore actually work on armv7 today (beyond the cross-compile)? No recent public test report was found.

Reuse register note: A6 is "reuse, do not duplicate" with IBM's redundant-BMC work.
