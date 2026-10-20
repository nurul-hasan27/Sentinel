# Backlog: things deferred on purpose (each has an owner phase)

Rule: when a phase plan is written, it must pick up every item whose "Owner phase" matches.

## Image wishlist (needs a rebuild on the cloud VM; batch them into ONE build to save credit)
| Item | Why | Owner phase | Notes |
|---|---|---|---|
| ~~bmcweb SSE route~~ DONE 2026-10-20 | Verified live on the stock image: SSE needs `Accept: text/event-stream`; probe + block built (evidence/P02/sse-live.txt). No rebuild needed | closed | – |
| I²C MCTP controller node and USB port/device nodes in the device tree (batched with the UART nodes, same rebuild) | I²C and USB lanes (Nurul: core to the project) | P02 | Exact nodes from reading the evb DTS (P02 task 1) |
| UART1/UART2 enabled in the device tree; pldm, pldmtool, mctpd added to the image | MCTP serial lanes (P02) | P02 (the one batched rebuild) | Via meta-sentinel: DTS patch + IMAGE_INSTALL; do not change DISTRO_FEATURES |
| rsyslog writing `/var/log/redfish` (so bmcweb turns log lines into events) | stock image emits no organic events | P02/P03 | Only if SSE alone is not enough |
| Sensors and inventory (entity-manager config, dbus-sensors) so Redfish `Chassis` is not empty | `observe/sensor-read` currently reads only BMC health metrics | P05 (facility) or earlier if a story needs it | Emulated sensors via QEMU/gpio-sim, labelled as emulated |
| `meta-sentinel` layer wired into the build | holds the bbappends above | P02 | Currently an empty placeholder |

| mctpd.service drop-in `AmbientCapabilities=… CAP_NET_RAW` (bench installs it live today) | mctpd needs it for SetupEndpoint | P02 rebuild #2 | meta-sentinel bbappend; also report upstream as a packaging gap |
| Serial unit ordering (ttyS1 after ttyS0) and link-up before mctpd starts; `sentinel-mctp-i2c.service` NOT enabled by default | deterministic bring-up | P02 rebuild #2 | |
| Report pldmd SEGV (zero-length GetPDR response) through OpenBMC's security process | device-triggered crash | **before the repo goes public** (Nurul) | do not publish details; reproducer = Terminus(pdr_mode="empty") |

## Demo-system gaps (no rebuild needed)
| Item | Owner phase |
|---|---|
| Story step `wait_until` | P02 (needed for lane-cut timing) |
| Web console "Next step" button (step gate), live run end-to-end in the TUI | P02 |
| `run --speed` (pace live runs) | P09 (presenter polish) |
| Wire probe + tshark cross-check | P02 |
| Console screens: bug-vs-fix, break-it, what-it-took, impact, data contract, presenter | P04 / P09 as in PHASES.md |
| Clean git tree stamp in env.json (commit before evidence runs) | every phase |
