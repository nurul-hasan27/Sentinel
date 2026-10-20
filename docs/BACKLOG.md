# Backlog: things deferred on purpose (each has an owner phase)

Rule: when a phase plan is written, it must pick up every item whose "Owner phase" matches.

## Image wishlist (needs a rebuild on the cloud VM; batch them into ONE build to save credit)
| Item | Why | Owner phase | Notes |
|---|---|---|---|
| ~~bmcweb SSE route~~ DONE 2026-10-20 | Verified live on the stock image: SSE needs `Accept: text/event-stream`; probe + block built (evidence/P02/sse-live.txt). No rebuild needed | closed | – |
| ~~I²C MCTP controller node, USB nodes~~ DONE (P02): I²C controller on i2c9 added by patch; USB needed no DTS change | – | closed | – |
| ~~UART1/UART2, pldm, pldmtool, mctpd in the image~~ DONE (P02) | – | closed | via meta-sentinel |
| rsyslog writing `/var/log/redfish` (so bmcweb turns log lines into events) | stock image emits no organic events | P02/P03 | Only if SSE alone is not enough |
| Sensors and inventory (entity-manager config, dbus-sensors) so Redfish `Chassis` is not empty | `observe/sensor-read` currently reads only BMC health metrics | P05 (facility) or earlier if a story needs it | Emulated sensors via QEMU/gpio-sim, labelled as emulated |
| `meta-sentinel` layer wired into the build | holds the bbappends above | P02 | Currently an empty placeholder |

| ~~mctpd CAP_NET_RAW drop-in~~ DONE (image since rebuild #2). Still to do: report the packaging gap upstream | mctpd needs it for SetupEndpoint | Nurul / P02 close | |
| ~~Serial unit ordering; no default I2C unit~~ DONE (rebuild #2/#3) | – | closed | |
| ~~Fix~~ pldmd SEGV fixed in our image (patches/pldm). Still: report it (zero-length GetPDR response; pldm 71b1b2b675, OpenBMC master of 2026-10-19) through OpenBMC's security process | device-triggered crash | **before the repo goes public** (Nurul) | do not publish details; reproducer = Terminus(pdr_mode="empty") |

## Demo-system gaps (no rebuild needed)
| Item | Owner phase |
|---|---|
| ~~Story step `wait_until`~~ DONE (P02) | closed |
| ~~Web console "Next step" button~~ DONE (P02). Live run end to end in the TUI: still open | P03 |
| `run --speed` (pace live runs) | P09 (presenter polish) |
| ~~Wire probe + tshark cross-check~~ DONE (P02) | closed |
| Console screens: bug-vs-fix, break-it, what-it-took, impact, data contract, presenter | P04 / P09 as in PHASES.md |
| Clean git tree stamp in env.json (commit before evidence runs) | every phase |

## Added during P02
| Item | Owner phase |
|---|---|
| Make the bench's lane bring-up part of the image (units that call `sentinel-mctp-lane` for serial/I2C/USB) so the BMC side needs no SSH | P03/P04 (only if a story needs hands-free boot) |
| Commit before evidence runs (env.json says dirty tree) | every phase |
| Report mctpd packaging gap (CAP_NET_RAW) upstream | Nurul after Gerrit/CLA check |
| Propose `mctp-i2c-bridge` and `usb-mctp` QEMU devices to the OpenBMC QEMU fork authors | later, optional |
| TUI live run end to end (`sentinel tui stories/e05-fatal-drain.yaml`) in an interactive terminal | P04 |
| Playwright test of the console ledger view; "verify" button in the console | P04 |
| Add dbus/journal/SSE events to the trace for the processor → log entry hop (normalizer mappings) | P04 |
| Coordinator should rebuild open holds from the ledger on restart (today an in-memory hold is lost if the daemon restarts) | P04/P05 |
| Create the key file with mode 0600 from the start (today chmod after write) | next image build |
| Re-run P01/P02 stories on the P03 image (bmcweb `redfish-dbus-log` changed) | P04 |
| Per-block `tests/` folders for all blocks | P04 |
| Record the p03b image manifest/BitBake log in evidence/P03 | next VM session |
