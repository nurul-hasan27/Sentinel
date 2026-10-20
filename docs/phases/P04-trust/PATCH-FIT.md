# P04 · Patch fit check (tasks 6–7, 2026-10-20, Mac only, no cloud cost)

Method: read-only Gerrit REST + `git fetch refs/changes/...` of the current patchsets; the open stack was **rebased with `git rebase --onto`** onto our pinned commit (a plain sequential `git apply` fails because the changes were written against older master; a rebase is how an upstream maintainer would fit them). Scripts: `bench/fit-gerrit-stack.py`, `bench/export-gerrit-patches.py`. "Applies" does not mean "builds and works": that is proven in the VM build (task 11) and the live stories.

| Change(s) | Pinned base | Patchsets | Result | Notes |
|---|---|---|---|---|
| NVIDIA/IBM stack: 93555, 80264, 92880, 80272, 80274, 80267, 80311, 80355, 80358, 82350, 81123, 83058, 83094, 84019, 94240 | `openbmc/spdm` 25bb961 (2026-09-23) | as of 2026-10-19/20 | **applies, 19 commits rebased with no conflict** | stack was based on 72e3ea9; only two master commits (32e9f8b, 25bb961) in between |
| CHALLENGE: 94632, 94633, 94634 (Qualcomm) | same | 3, 3, 4 | applies | competing duplicate 94663 (AMI) **not** used |
| VCA transport init: 95770 | same | 1 | applies | 95771 (skip vanished endpoints) is a sibling, not in the stack; not carried |
| Timeouts: 95257 | same | 3 | applies on top | 95258 (RTT) **conflicts** in `libspdm_mctp_transport.hpp`; not carried |
| `bind()` removal (ours) | same | – | `patches/spdm/0021-…` | **UNVERIFIED** that an unbound AF_MCTP socket receives the tagged reply on this kernel: proven by E10 on the image |
| bmcweb ComponentIntegrity 88828 | `bmcweb` bb6b9eb **with our 93952 patch applied** | 15 | **applies** on top | follow-ups 95259, 95260, 95995 conflict (written against ps14); not carried |
| PQC 95216 (SPDM 1.4 + ML-DSA in spdmd) | same | 3 | **does not apply**: it needs 93245, 92689 (secure session), 85916 (TCP transport) and more | conflicts in `component_integrity_dbus.cpp`, `libspdm_transport.hpp`, TCP/session files |
| libspdm 4.0.0-rc3 / spdm-emu main on the Mac | – | – | builds natively on macOS (see ADR 0015) | meta-oe still pins libspdm 3.8.2 (no PQC) |

Consequences for the plan:
1. T1/T2/T3/T5/T6 proceed on libspdm **3.8.2** with the carried stack (E06–E10).
2. **T7 (PQC) cannot be done through spdmd** without carrying four more large unmerged changes plus a libspdm 4.0 bump. Proposed: E11 proves ML-DSA-65 at the **emulator level** (DMTF's own requester/responder on the Mac, verified challenge signature, algorithm named) and labels it `prototype` with this reason; spdmd-level PQC is recorded in the backlog and tried again if time remains. Needs Nurul's OK (plan amendment).
3. `95258`, `95259/60`, `95995`, `95771` are optional and left out.

All patches carry `Upstream-Status: Submitted [<Gerrit link>]` (ours: `Pending`). Apache-2.0 / BSD-3. Nothing was posted or commented upstream.
