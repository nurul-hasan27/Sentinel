# Reuse register

Every component we depend on or chose not to use. Update before writing new code.

| Date | Need | Candidate (repo / commit / version) | License | Decision (reuse/modify/integrate/new) | Why | Our changes (patch path) | Phase |
|---|---|---|---|---|---|---|---|
| 2026-10-19 | Board target | openbmc/openbmc meta-evb-ast2600 | Apache-2.0 | reuse | Upstream target, no changes | – | P00 |
| 2026-10-19 | Image build | Yocto + obmc-phosphor-image (wrynose) | MIT/various | reuse | Official flow | – | P00 |
| 2026-10-19 | Emulator | QEMU `-M ast2600-evb` | GPL-2.0 | reuse | Upstream | – | P00 |
| 2026-10-19 | SBOM | Yocto create-spdx | MIT | reuse (proposed) | Built in | – | P00 |
| 2026-10-19 | Custom layer | meta-sentinel | Apache-2.0 | new (proposed) | Holds our bbappends/patches | – | P00 |
