# Reuse register

Every component we depend on or chose not to use. Update before writing new code.

| Date | Need | Candidate (repo / commit / version) | License | Decision (reuse/modify/integrate/new) | Why | Our changes (patch path) | Phase |
|---|---|---|---|---|---|---|---|
| 2026-10-19 | Board target | openbmc/openbmc meta-evb-ast2600 | Apache-2.0 | reuse | Upstream target, no changes | – | P00 |
| 2026-10-19 | Image build | Yocto + obmc-phosphor-image (wrynose) | MIT/various | reuse | Official flow | – | P00 |
| 2026-10-19 | Emulator | QEMU `-M ast2600-evb` | GPL-2.0 | reuse | Upstream | – | P00 |
| 2026-10-19 | SBOM | Yocto create-spdx | MIT | reuse (proposed) | Built in | – | P00 |
| 2026-10-19 | Custom layer | meta-sentinel | Apache-2.0 | new (proposed) | Holds our bbappends/patches | – | P00 |
| 2026-10-20 | Orchestrator runtime | textual, fastapi, uvicorn, websockets, pydantic, jsonschema, PyYAML, asyncssh, pytest | MIT/BSD/Apache | reuse (proposed) | verified arm64 wheels on Py 3.14 | – | P01 |
| 2026-10-20 | QMP client | qemu.qmp 0.0.6 | GPL-2.0 (LICENSE_GPL2 in package) | reuse (accepted; used as a library, not redistributed) | official asyncio client | – | P01 |
| 2026-10-20 | Console | @xyflow/react, react, vite, typescript, lucide-react, playwright | MIT/ISC/Apache | reuse (proposed) | builds on Node 24 | – | P01 |
| 2026-10-20 | Terminal recording | asciinema cast v3 format | Apache-2.0 | reuse (proposed) | store terminal run in bundle | – | P01 |
| 2026-10-20 | Trace schema | sentinel.trace/v1 (maps to CloudEvents / OTel logs) | – | new (proposed) | no standard carries plain+engineering text per hop | – | P01 |
| 2026-10-20 | Redfish events / probes | bmcweb SSE, busctl, journalctl | Apache-2.0 / LGPL | reuse (proposed) | existing in image | – | P01 |
