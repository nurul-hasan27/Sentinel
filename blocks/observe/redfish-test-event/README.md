# Block · observe/redfish-test-event
Status: built · Features: C4 · Since: P02 · Emulated, not real hardware

## In plain words
Sends one harmless TEST message to the BMC and watches it come back on the BMC's live event stream. Like pressing a doorbell once to check the intercom works.

## What happens inside
1. operator → bmcweb: `POST …/EventService.SubmitTestEvent` (labelled TEST, Base.1.19.Success) — probe: redfish
2. bmcweb → operator: the event arrives on the SSE stream the console subscribed to — probe: redfish (SSE)

## Parameters
| Name | Type | Default | Effect |
|---|---|---|---|
| timeout_s | integer ≥1 | 10 | How long to wait for the event |

## Requires / provides
Requires `bmc.running`; provides `redfish.events`. Outputs `sse_received`, `sse_latency_ms`.

## Engineering detail
bmcweb serves SSE only for `GET` with `Accept: text/event-stream` and a privileged user (a plain GET gives 404; that was the P01 "404"). Payload must be registry-valid (`Base.1.19.Success`, no `EventType`; our first attempt got 400). Probe: `probes.RedfishSseProbe`.

## Reused vs new code
Reuses bmcweb EventService. New: probe + block.

## How it is verified
Live check 2026-10-20 on the stock image: POST 204, event received on SSE (evidence/P02/sse-live.txt).

## Known limits
Test events only. The stock image emits no organic Redfish events; real error events arrive in P03 (CPER → Redfish).

## History
P01 reported SSE as absent (404); P02 research and a live test showed it exists and needs the right header.
