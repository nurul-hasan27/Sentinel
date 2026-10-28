# Block · scale/rack-holds
Status: prototype · Features: A1, F4 · Since: P09 · **emulated BMCs, not real hardware**

## In plain words
In P08 the main BMC could list the satellites but could not show what a satellite had done about a leak. Here a leak is reported to a satellite; the satellite closes its valve and sets its hold; and the satellite's event log, read **through the main BMC** under the satellite's prefix, shows the leak event, the same as the satellite shows itself.

## What happens inside
`ReportFacility` on the satellite (over SSH), then repeated `GET /redfish/v1/Systems/<prefix>_system/LogServices/EventLog/Entries` on the main BMC until an entry with the expected MessageId appears; the same question is asked of the satellite directly and the open holds are read.

## Honest limits
Only reading: bmcweb's aggregation forwards GET requests, not events (no push, no SSE), and the main BMC's own Coordinator does **not** take over or enforce a satellite's hold (P08 plan question 2 asked for more; see DEVIATIONS). Polling delay is the aggregator's plus the satellite's log delay.

## Requires / provides
Requires `satellite.up` and `aggregation.registered`; provides `rack.holds.read`.

## How it is verified
Unit tests here; story E24b.
