# Block · scale/rack-view
Status: prototype · Features: A1 · Since: P08 · **EMULATED**

## In plain words
Asks the main BMC about the whole rack and checks it tells the truth: for every registered satellite it compares what the main BMC says about the satellite's manager with what the satellite says about itself. A satellite that is frozen or gone must be reported as not answering within seconds instead of hanging the whole answer.

## What happens inside
1. `GET /redfish/v1/Managers` on the main BMC (members and prefixes).
2. Per satellite: `GET /redfish/v1/Managers/<prefix>_bmc` through the main BMC and `GET /redfish/v1/Managers/bmc` directly on the satellite; the first answer has the prefix removed and both are compared, ignoring volatile keys (`DateTime`, `LastResetTime`, `@odata.etag`).
3. For satellites named in `expect_unreachable`: any failure answer (non-200, refused or timed-out connection) within `max_fail_s` is the pass; an answer of 200 is a fail.

## Parameters
`expect_members`, `compare_direct`, `expect_unreachable` (comma list of instance numbers), `max_fail_s` (15), `ignore_keys`.

## Honest limits
A bmcweb that crashes while forwarding (as the unpatched pin did) shows up here as "no answer"; the block cannot tell a crash from a frozen satellite, so the trace shows the status it saw. Emulated, not real hardware.

## Requires / provides
Requires `aggregation.registered`; provides `rack.viewed`.

## How it is verified
Story E24; unit tests in `tests/`.
