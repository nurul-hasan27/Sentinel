# Block · observe/redfish-get
Status: built · Features: C4 · Since: P01

## In plain words
Asks the BMC's web interface one standard question and shows what came back. Like phoning the front desk.

## What happens inside
1. operator → bmcweb: HTTPS GET of the chosen page — probe: redfish
2. bmcweb → operator: HTTP status, latency, response body saved raw

## Parameters
| Name | Type | Default | Effect |
|---|---|---|---|
| uri | string | /redfish/v1 | Redfish path to fetch |

## Requires / provides
Requires `bmc.running`; provides `redfish.response`. Outputs: `http_status`, `latency_ms`, `name`.

## Engineering detail
`probes.RedfishProbe.get` (httpx, basic auth with the emulated image's dev credentials in `bench/dev-credentials.yaml`, TLS verification off for the self-signed cert, localhost only). Raw exchange in `redfish.jsonl`.

## Reused vs new code
Reuses bmcweb Redfish; httpx. New: probe wrapper.

## How it is verified
`hello-bmc` expects `http_status == 200`; fixture test of the mapping.

## Known limits
Only GET. SSE subscription not wired yet (stock image emits no events on its own).

## History
—
