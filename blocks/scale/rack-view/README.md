# Block · scale/rack-view
Status: prototype · Features: A1 · Since: P08 · **EMULATED**

## In plain words
Asks the main BMC about the whole rack and checks it tells the truth: for every registered satellite it compares what the main BMC says about the satellite's manager with what the satellite says about itself. A satellite that is frozen or gone must be reported as not answering within seconds instead of hanging the whole answer.

## What happens inside
1. `GET /redfish/v1/Managers` on the main BMC (members and prefixes).
2. Per satellite: `GET /redfish/v1/Managers/<prefix>_bmc` through the main BMC and `GET /redfish/v1/Managers/bmc` directly on the satellite; the first answer has the prefix removed and both are compared, ignoring volatile keys (`DateTime`, `LastResetTime`, `@odata.etag`).
3. For satellites named in `expect_unreachable`: any failure answer (non-200, refused or timed-out connection) within `max_fail_s` (default 90 s) is the pass; an answer of 200 is a fail. While a satellite is frozen the main BMC's own manager must still answer within `local_max_s` (10 s).

**Measured in P08 on bmcweb 3cccbdb48e (one frozen satellite):** the main BMC's own resources answered in 2.4 s; the merged Managers list took about 37 s (then 200); a forwarded resource of the frozen satellite took about 45 s and gave 502. Python clients (httpx, http.client) were dropped without an answer after 18 s on the merged list while curl waited the full 37 s (cause not found), so the block does not ask for the merged list while a satellite is frozen. The aggregator does not fail fast; the plan's 10 s target is not met and the check asserts what is true.

## Parameters
`expect_members`, `compare_direct`, `expect_unreachable` (comma list of instance numbers), `max_fail_s` (90), `local_max_s` (10), `retries` (3, for healthy satellites), `via_timeout_s` (60), `ignore_keys`.
Known difference, compared away and named: the aggregator drops the fragment of an embedded link (`#/Oem/OpenBmc`).

## Honest limits
A bmcweb that crashes while forwarding (as the unpatched pin did) shows up here as "no answer"; the block cannot tell a crash from a frozen satellite, so the trace shows the status it saw. Emulated, not real hardware.

## Requires / provides
Requires `aggregation.registered`; provides `rack.viewed`.

## How it is verified
Story E24; unit tests in `tests/`.
