# Clean-room record

Rule: only public specifications, public code and public vendor documents are used.
No Dell internal code, documents, names, register maps or data.

| Date | Source (title + link) | Type (spec/code/doc/list post) | Used for |
|---|---|---|---|
| 2026-10-19 | OpenBMC README, meta-evb-ast2600, supported-machines.md (github.com/openbmc/openbmc) | code/doc | build flow |
| 2026-10-19 | OpenBMC dev-environment docs (github.com/openbmc/docs) | doc | QEMU command line |
| 2026-10-19 | CVE-2026-16141 on OpenCVE (app.opencve.io/cve/CVE-2026-16141) | public advisory | baseline finding |
| 2026-10-19 | Yocto SBOM manual (docs.yoctoproject.org/dev/dev-manual/sbom.html) | doc | SBOM generation |
| 2026-10-20 | OpenBMC Gerrit, project phosphor-net-ipmid (gerrit.openbmc.org) | code review site | CVE-2026-16141 fix check |
| 2026-10-20 | DEMO_SYSTEM stack docs: textual, FastAPI, React Flow, CloudEvents, OpenTelemetry file exporter, asciinema v3 manuals | public docs | P01 design |
| 2026-10-20 | bmcweb eventservice_sse.hpp (github.com/openbmc/bmcweb) | code | SSE probe design |
| 2026-10-20 | Nurul's design canvas 'Sentinel Platform · Glass-Box Demo Console' (claude.ai artifact, own work) | design | console layout and visual tokens |
| 2026-10-20 | meta-phosphor phosphor-defaults.inc (github.com/openbmc/openbmc) | code | dev-only default credentials of the emulated image |
| 2026-10-20 | phosphor-health-monitor / HealthMon D-Bus interface (github.com/openbmc/phosphor-health-monitor) | code | health metrics read by observe/sensor-read |
