# Backlog: things deferred on purpose (each has an owner phase)

Rule: when a phase plan is written, it must pick up every item whose "Owner phase" matches.

## Image wishlist (needs a rebuild on the cloud VM; batch them into ONE build to save credit)
| Item | Why | Owner phase | Notes |
|---|---|---|---|
| bmcweb with Redfish EventService SSE route enabled | `GET /redfish/v1/EventService/SSE` is 404 on the P00 image; the console needs live Redfish events | P02 plan (first image rebuild) | Find the exact bmcweb build option in P02 research; add via a `meta-sentinel` bbappend (reuse before build) |
| rsyslog writing `/var/log/redfish` (so bmcweb turns log lines into events) | stock image emits no organic events | P02/P03 | Only if SSE alone is not enough |
| Sensors and inventory (entity-manager config, dbus-sensors) so Redfish `Chassis` is not empty | `observe/sensor-read` currently reads only BMC health metrics | P05 (facility) or earlier if a story needs it | Emulated sensors via QEMU/gpio-sim, labelled as emulated |
| `meta-sentinel` layer wired into the build | holds the bbappends above | P02 | Currently an empty placeholder |

## Demo-system gaps (no rebuild needed)
| Item | Owner phase |
|---|---|
| Story step `wait_until` | P02 (needed for lane-cut timing) |
| Web console "Next step" button (step gate), live run end-to-end in the TUI | P02 |
| `run --speed` (pace live runs) | P09 (presenter polish) |
| Wire probe + tshark cross-check | P02 |
| Console screens: bug-vs-fix, break-it, what-it-took, impact, data contract, presenter | P04 / P09 as in PHASES.md |
| Clean git tree stamp in env.json (commit before evidence runs) | every phase |
