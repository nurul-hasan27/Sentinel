# ADR 0035 · The device starts stored firmware only on a permit from the Safety Coordinator (design demonstration)
Date: 2026-10-22 · Phase: P07a · Status: accepted (P07a plan approved by Nurul 2026-10-22; question 4 "design demo" accepted)

## Context
Exit criterion 2 of the P07 review: the gate only sees updates that go through it, but the device restarts for other reasons too (someone with root on the BMC drives the reset line, a power cycle, a stray activation command, the BMC's own self-repair). In the emulator every restart that was allowed to activate switched to a stored image, and a damaged running bank made any start-up switch to the other bank even if that bank held an image nobody had allowed (docs/security/reset-paths.md P1b, P4, P5, P6, P10; F1 and F2).

## Options considered
1. Make the reset line physically BMC-only. A board-design matter; cannot be shown in an emulator. Listed as needs hardware.
2. A policy inside the device: it starts a stored image only on a permit from the Coordinator. **Chosen as a design demonstration.** Real vendor devices may or may not offer such a feature.
3. SPDM mutual-authenticated session as the carrier. A stretch lead; larger and not needed to show the behaviour.

## Decision
- **Permit v2** (115 bytes): kind (activate or rollback), 8-byte nonce, issue time, lifetime (1 to 900 s, default 600), **the SHA-256 of the component image it allows**, Ed25519 signature by the Coordinator's key over a domain string plus the 51 header bytes. The Coordinator takes the image digest from the signed release list entry of the package; no entry or no digest means no permit. Carried by a PLDM OEM command (type 0x3F, command 1) so the standard `pldmtool raw` can send it.
- The Coordinator method `IssuePermit` is a decision first (holds, rules); only on `allow` is a permit returned and a `permit_issued` entry written. The gate asks it for activation and rollback (not for staging); `sentinel-device-reset` asks it before pulsing the line.
- The device keeps a permit until its **next start-up** whether used or not, uses it once, remembers used nonces (also across emulator restarts), and refuses forged, expired, future-dated, replayed, wrongly formed permits.
- Without a permit the device still restarts but keeps the running firmware and the stored image (`permit-missing`). A damaged running bank next to an image that was stored but never started no longer starts it: recovery mode (`heal-refused`). Self-repair to a previously confirmed image still works.
- The device learns the Coordinator's public key from the bench when the image has permit support; an older image keeps the P07 behaviour.

## Consequences
- Tests: C++ permit tests (6), Python permit tests (17, including a permit signed in C++ and accepted by the Python device), gate/reset script tests, stories E31a–d.
- **Limits, stated in every report:** (1) a design demonstration in our own pretend device; (2) the Coordinator's signing key is a file on the BMC that root can read, so **root can obtain permits** the Coordinator would refuse by reading the key or by asking while no hold is open: the permit prevents accident and unauthorised restarts, not a determined root (threat-model T10; real prevention needs the key outside the BMC); (3) **revised after the independent review:** v1 was not bound to an image and could outlive a failed update; v2 is bound to the image digest, is checked again at the start-up that uses it (a permit that waited past its lifetime is void) and is discarded by a cancelled, failed or power-cut transfer; it is still not bound to a particular device (the device trusts only this BMC's key); (4) clock skew is tolerated up to 120 s; (5) a vendor device and the board's reset wiring need their own answer (P11, P12 in reset-paths.md).
