# Block · shield/probe-routes
Status: built · Features: H1 · Since: P06

## In plain words
Opens every page of the BMC's web interface as a stranger, a read-only user, an operator and an administrator, and compares each answer with what the web server's own source code promises. Like an inspector trying every door with every badge. It lists every surprise; it never exploits anything. Emulated, not real hardware.

## What happens inside (step by step)
1. route-table → prober: the bmcweb source of the image's exact version (with our patches) is parsed into a table of routes, methods and required privileges.
2. prober → bmcweb: test users are created through AccountService, every route is requested as each identity, and the test users are removed.
3. prober → operator: findings are listed, each with the source line of the route.
```mermaid
sequenceDiagram
  participant T as route table (source)
  participant P as prober
  participant B as bmcweb (emulated BMC)
  T->>P: route, methods, required privileges
  P->>B: as Anonymous / ReadOnly / Operator / Administrator
  B-->>P: status codes
  P->>P: compare with the table
```

## Parameters
| Name | Type | Default | Effect |
|---|---|---|---|
| only | string | "" | only routes containing this text |
| max_open | integer | 0 | allowed number of OPEN findings |
| max_unexpected | integer | 0 | allowed number of unexplained differences |
| concurrency | integer | 4 | parallel requests |

## Requires / provides
Requires `bmc.running`. Provides `routes.probed`.

## Engineering detail
`orchestrator/sentinel/shield/routetable.py` (parser), `prober.py` (live sweep), `known.json` (explained differences with reasons). Expectations follow bmcweb: authentication happens before routing (stranger gets 401 on everything except the allowlist in `include/authentication.hpp`), then `checkPrivileges`. Safe-methods rule: a call that should be allowed is only made for GET/HEAD; refused calls use dummy ids and invalid bodies. Signed-in refused calls answered 404 are counted, not findings (route absent in this build or dummy id unknown). HEAD uses a fresh connection (bmcweb sends a body on HEAD).

## Reused vs new code
Reuse: the privilege data in bmcweb itself. New: the sweep. Baselines: DMTF Redfish-Protocol-Validator checks one privilege case; openbmc-test-automation has hand-picked URIs.

## How it is verified
`make shield` (mock BMC with one deliberately broken route must fail the sweep and name the route), unit tests, story E15 (live).

## Known limits
Websocket routes (console, KVM, virtual media) are not probed. Authorized writes are not exercised. Resource-level rules inside handlers (own account only) show up as explained differences. Needs the bmcweb source at the image pin.

## History
LOG.md (P06).
