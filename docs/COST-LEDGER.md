# Cloud cost ledger (Azure for Students, $100 credit)

Rule: every VM start/stop gets a line. Always `az vm deallocate` when done (a merely
shut-down VM still bills compute). Prices below are estimates until confirmed in the
Azure pricing calculator for the chosen region.

| Date | Action | VM size | Hours | Est. $ | Credit left (portal) | Why / result |
|---|---|---|---|---|---|---|
| 2026-10-19 | Planning only, nothing created | – | 0 | 0.00 | $100 | Kit installed on Mac |
| 2026-10-19 10:08Z → 2026-10-19 ~20:00Z | VM created, host setup, OpenBMC build (545 min), QEMU smoke | D4s_v4 | ~10 | ≈1.9 | – | evb-ast2600 image built; ServiceRoot 200 |

Budget lines: alert at 50/80/100% of a $60 budget; cut line — if >70% of the credit is used before P05, stop builds and demo from recorded run bundles.
| 2026-10-19 21:03Z → 21:04Z | VM started to copy image to Mac, then deallocated | D4s_v4 | 0.03 | ≈0.01 | – | P01 T1 |
| 2026-10-19 22:52Z → 23:26Z | P02 batched image rebuild (kernel DTS patch, pldm, pldmtool, mctpd, lane units): 3 quick QA failures (~2 min each) then success in 17 min; image copied to Mac; deallocated | D4s_v4 | 0.57 | ≈0.11 | – | P02 T7-T8; estimate was 2-3 h / $0.4-0.6, cap 6 h / $1.2 |
| 2026-10-20 00:44Z → ~00:52Z | P02 rebuild #2 (image fixes: mctpd CAP_NET_RAW drop-in, serial unit ordering, no default I2C unit): BitBake 1 min 47 s; image copied to Mac; deallocated | D4s_v4 | ≈0.15 | ≈0.03 | – | P02 T16 |
| 2026-10-20 00:57Z → 01:01Z | P02 rebuild #3 (ordering-cycle fix): BitBake 1 min 38 s; image copied; deallocated | D4s_v4 | ≈0.07 | ≈0.01 | – | P02 T16 |
| 2026-10-20 08:37Z → 08:48Z | P02 pldm robustness fix: BitBake 7 min 4 s (pldm + image); image copied; deallocated | D4s_v4 | ≈0.2 | ≈0.04 | – | pldmd fix |
| 2026-10-20 09:47Z → 10:38Z | P03 session A: parse check, 4 build attempts (libcper -Werror, BitBake comment syntax, two type-name errors in our daemon), final BitBake 3 min 15 s; image copied; deallocated | D4s_v4 | ≈0.85 | ≈0.16 | – | cap 6 h / $1.2 for P03 |
| 2026-10-20 10:50Z → 10:56Z | P03 session B1: rebuild with coordinator glue update (BitBake 2 min 35 s); deallocated | D4s_v4 | ≈0.1 | ≈0.02 | – | P03 total so far ≈ 0.95 h |
| 2026-10-20 14:45Z → 15:08Z (session C) | P03 follow-up: sync sources; attempt 1 failed (state-manager patch anchored in the wrong function), attempt 2 BitBake 4 min 30 s; image p03c copied; deallocated | D4s_v4 | ≈0.4 | ≈0.08 | – | P03 total ≈ 1.35 h ≈ $0.26 |
| 2026-10-20 15:11Z → 15:23Z | P03 follow-up session D: rebuild with corrected state-manager patch (BitBake 4 min 36 s); image p03d copied; deallocated | D4s_v4 | ≈0.2 | ≈0.04 | – | P03 total ≈ 1.55 h ≈ $0.30 |
| 2026-10-20 19:08Z → 19:37Z | P04 session A: parse check; builds A–D (spdmd did not compile against the pinned PDI and OpenSSL 4; Coordinator glue types; each fixed in a patch/glue), then fixed image (3 min) and unfixed image (4 min 49 s); both copied; deallocated | D4s_v4 | ≈0.5 | ≈0.09 | – | P04 total ≈ 0.5 h, cap 8 h / $1.6 |
| 2026-10-20 19:57Z → 20:55Z | P04 session B: rebuilds E–J + unfixed variant: RTT patch (receive deadlines), measurement call types, unanchored-chain warning treated as failure (found by E09), anchors pointer kept alive; each 2–3 min; fixed + unfixed images copied; deallocated | D4s_v4 | ≈1.0 | ≈0.19 | – | P04 total ≈ 1.5 h ≈ $0.28, cap 8 h / $1.6 |
| 2026-10-20 21:45Z → 21:50Z | P04 session C: rebuild fixed + unfixed images with the lane-unit back-off (2 min + 2 min); deallocated | D4s_v4 | ≈0.1 | ≈0.02 | – | P04 total ≈ 1.6 h ≈ $0.30 |
| 2026-10-20 22:48Z → 22:55Z | P04 session D: build the 'nobindfix' variant (fixed minus our bind() fix) to prove the EADDRINUSE bug; deallocated | D4s_v4 | ≈0.1 | ≈0.02 | – | P04 total ≈ 1.7 h ≈ $0.32 |
| 2026-10-21 01:12Z → 02:48Z | P05 session A: parse check, first image build (23 min: kernel, entity-manager, dbus-sensors, bmcweb, rsyslog), then 4 rebuilds of 2-4 min (power-off result, Environmental events, registry patch, pump poll); each image copied to the Mac; deallocated | D4s_v4 | ≈1.6 | ≈0.31 | – | P05 so far ≈ 1.6 h ≈ $0.31, cap 8 h / $1.6 |
| 2026-10-21 13:19Z → 13:36Z | P06 session A: hardened variant (forced root password change, no IPMI-over-LAN package, signature check on with our test public key): 1 failed build (stale empty key directory in the sysroot), then hardened 3 min; default variant rebuilt (3 min; bit-identical to the P05 image, sha 281d3b24bf02) and hardened again; rootfs tar + SPDX exported; deallocated | D4s_v4 | ≈0.3 | ≈0.06 | – | P06 so far ≈ 0.3 h ≈ $0.06, cap 6 h / $1.2 |
| 2026-10-21 13:43Z → 15:54Z | P06 session B: hardened rebuilds (PAM fix, stale key directory, enforcement patch, 3-4 min each), export of rootfs/SBOM; the VM was left running while testing on the Mac (2.2 h, about 1.5 h of it idle: my mistake); deallocated | D4s_v4 | ≈2.2 | ≈0.42 | – | P06 total ≈ 2.5 h ≈ $0.48, cap 6 h / $1.2 |
| 2026-10-22 00:00Z (P07, 9 sessions 22:06Z-01:10Z, UTC of 21-22 Oct) | P07: first image with the lifecycle recipe and the patched pldm (11 min), then eight incremental rebuilds (2-3 min each) while the stories ran on the Mac, and the hardened + default final builds; deallocated after each | D4s_v4 | ≈0.8 | ≈0.16 | – | P07 total ≈ 0.8 h ≈ $0.16, cap 6 h / $1.2 |
| 2026-10-22 04:41Z-04:46Z (P07, session 10) | P07: both final images rebuilt after the independent review (single build each, incremental); deallocated | D4s_v4 | ≈0.09 | ≈0.02 | – | P07 total ≈ 0.9 h ≈ $0.17 |

| 2026-10-22 13:05Z → 13:18Z | P07a session 1: first image with patch 0004 (pldm cannot-be-skipped) + release check; one failed build (2 compile errors, 5 min) and one good build (7 min); deallocated | D4s_v4 | ≈0.22 | ≈0.04 | – | P07a so far ≈ 0.22 h ≈ $0.04, cap 6 h / $1.2 |
| 2026-10-22 13:42Z → 13:50Z | P07a session 2: rebuild (gate units without start limit, gate test hook); deallocated | D4s_v4 | ≈0.13 | ≈0.03 | – | P07a so far ≈ 0.35 h ≈ $0.07, cap 6 h / $1.2 |
| 2026-10-22 15:03Z → 15:07Z | P07a session 3: image with the activation permit (Coordinator IssuePermit, device-side policy scripts); built first try; deallocated | D4s_v4 | ≈0.07 | ≈0.01 | – | P07a so far ≈ 0.45 h ≈ $0.09, cap 6 h / $1.2 |
| 2026-10-22 16:05Z → 16:13Z | P07a session 4: image with the signed approver roster and ReleaseHold (first attempt failed: VM still booting; second build good); deallocated | D4s_v4 | ≈0.13 | ≈0.03 | – | P07a so far ≈ 0.6 h ≈ $0.12, cap 6 h / $1.2 |
| 2026-10-22 16:42Z → 16:52Z | P07a session 5: image with the ledger witness client (Coordinator timer); built first try; deallocated | D4s_v4 | ≈0.17 | ≈0.03 | – | P07a so far ≈ 0.8 h ≈ $0.15, cap 6 h / $1.2 |
| 2026-10-22 17:34Z → 17:42Z | P07a session 6: hardened variant of the P07a image (first-login step stories); built first try; deallocated | D4s_v4 | ≈0.15 | ≈0.03 | – | P07a so far ≈ 0.95 h ≈ $0.18, cap 6 h / $1.2 |
| 2026-10-23 ~19:50Z → 20:38Z | P07a session 7: final images s6 (default) and s6-hardened with the review fixes (permit v2, witness, release freshness); deallocated | D4s_v4 | ≈1.1 | ≈0.2 | – | P07a so far ≈ 2.05 h ≈ $0.38, cap 6 h / $1.2 |
| 2026-10-23 20:44Z → 20:51Z | P07a session 8: image s7 (blind-window preparation and catch-up, CDU event log); built first try; deallocated | D4s_v4 | ≈0.12 | ≈0.02 | – | P07a so far ≈ 2.2 h ≈ $0.40, cap 6 h / $1.2 |
| 2026-10-24 23:39Z → 2026-10-25 00:06Z | P07a session 9: attempted s7-hardened build; SSH refused (firewall allowed only an old public address); two start attempts; no build; deallocated | D4s_v4 | ≈0.45 | ≈0.09 | – | P07a so far ≈ 2.65 h ≈ $0.50, cap 6 h / $1.2; the s7-hardened build is still open |
| 2026-10-25 09:40Z → 10:00Z | P07a session 10: final images s8 and s8-hardened (rollback script waits for the update interface; review fixes); built first try; deallocated | D4s_v4 | ≈0.35 | ≈0.07 | – | P07a so far ≈ 3.0 h ≈ $0.57, cap 6 h / $1.2 |
| 2026-10-25 16:05Z → 16:27Z | P07a session 11: final images s9 and s9-hardened (catch-up waits for the chassis state manager; hold texts); built first try; deallocated | D4s_v4 | ≈0.4 | ≈0.08 | – | P07a so far ≈ 3.4 h ≈ $0.65, cap 6 h / $1.2 |
| 2026-10-25 21:35Z → 21:57Z | P07a session 12: final images s10 and s10-hardened (catch-up answers at once, ledgered power-off retries); built first try; deallocated | D4s_v4 | ≈0.4 | ≈0.08 | – | P07a so far ≈ 3.8 h ≈ $0.73, cap 6 h / $1.2 |
| 2026-10-26 06:10Z → 06:30Z | P07a session 13: scratch test image without pldm patch 0004 (three-lane-failover investigation); deallocated | D4s_v4 | ≈0.3 | ≈0.06 | – | P07a so far ≈ 4.1 h ≈ $0.79, cap 6 h / $1.2 |
| 2026-10-26 07:30Z → 08:10Z | P07a session 14: three scratch test images (lifecycle, Coordinator, trust files taken back to P07) for the three-lane-failover hunt; deallocated | D4s_v4 | ≈0.7 | ≈0.14 | – | P07a so far ≈ 4.8 h ≈ $0.93, cap 6 h / $1.2 |
| 2026-10-27 10:55Z → 11:25Z | P08 session 1: pin check on the cloud host (bmcweb option, mctp version, kernel pin); deallocated | D4s_v4 | ≈0.5 | ≈0.1 | – | P08 so far ≈ 0.5 h ≈ $0.10, cap 6 h / $1.2 |
| 2026-10-27 11:50Z → 14:15Z (4 sessions) | P08: image builds s11 (failed mctp install), s11, s12 (failed patch header), s12; core-dump analysis on the VM; E24 development runs are Mac-only | D4s_v4 | ≈1.7 | ≈0.34 | – | P08 so far ≈ 2.2 h ≈ $0.44, cap 6 h / $1.2 |
| 2026-10-27 14:30Z → 2026-10-28 (3 sessions) | P08: image builds s13 (peer), s14 (power, exporter), s15 (final default), s15-hardened; deallocated | D4s_v4 | ≈2.5 (estimate from session times, check the Azure bill) | ≈0.5 | – | P08 so far ≈ 4.7 h ≈ $0.94, cap 6 h / $1.2 |
