# ADR 0024 · The auth-boundary prober: read the code's promises, then test every route as four visitors
Date: 2026-10-21 · Phase: P06 · Status: accepted

## Context
bmcweb declares, next to each route, the privileges it needs. Nobody checks every route against what the running BMC does.
## Decision
Static: parse `BMCWEB_ROUTE` + `.privileges(...)` from the bmcweb source at the image's pin (with our patches applied) into a route table (323 declarations, 322 route/method pairs). Live: request each pair as Anonymous, ReadOnly, Operator, Administrator and compare with the expectation computed the way bmcweb does (authentication first, allowlist for strangers, then `checkPrivileges`). **Safe-methods rule:** a call that should be allowed is made only for GET/HEAD; a call that should be refused may use any method with a dummy id and an invalid body (it is refused before any handler runs). Test users are created and removed through AccountService; fresh boot. A signed-in refused call answered 404 is counted, not a finding (bmcweb authenticates before it routes, so 404 means the route is absent in this build or the dummy id is unknown). HEAD uses a fresh connection (bmcweb sends a body on HEAD, which breaks keep-alive framing).
## Consequences
Websocket routes and authorized writes are not exercised. Handler-level rules (own account only) appear as explained differences with their reason (`known.json`). CI gate (`make shield`): a mock BMC with one deliberately broken route must fail the sweep and name the route.
## Evidence and links
Story E15, VERIFY.md.
