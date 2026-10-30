# ADR 0049 · Hold release by two logged-in people (Redfish identity)
Date: 2026-10-29 · Phase: P09 · Status: accepted (prototype, emulated)

## Context
E32 released a safety hold with signed approvals. The plan (A6) adds the BMC's own login: two different people logged in to the web interface as Operator or Administrator. bmcweb runs as root on OpenBMC, so a caller check by user id proves nothing.

## Decision
- bmcweb patch 0008 adds the OEM action `Sentinel.ReleaseHold`. bmcweb takes the user name and privilege role from the session, not from the request body, and calls the Coordinator method `ApproveHoldRelease(user, role, ...)`.
- The Coordinator accepts the call only when the D-Bus sender belongs to the systemd unit `bmcweb.service` (worked out from the sender's cgroup). A root shell calling the Coordinator directly is refused (`caller-not-bmcweb`).
- bmcweb passes the BMC's privilege names (`priv-admin`, `priv-operator`, `priv-user`); `normalizeRole` maps them to Administrator, Operator, ReadOnly. ReadOnly is refused. The same person twice counts once. Every step goes in the ledger with name and role.

## Alternatives
- Check the caller's user id: useless, both run as root.
- A signed request only (E32): kept, this adds a route.
- "A different role than the one that caused the hold": a hold has no role; two different users instead (DEVIATIONS 3).

## Consequences
Protects against mistakes and ordinary callers, not against a hostile root user, who can attach to or replace bmcweb. Real hardware would need a confined service identity. Patch is local only (upstream-status).
