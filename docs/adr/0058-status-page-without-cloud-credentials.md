# ADR 0058 · The status page reads a public health check; it never holds cloud credentials
Date: 2026-11-03 · Phase: P10 · Status: accepted (Nurul chose "always-on status page", option B; hosting on Vercel)

## Context
The cloud bench VM is switched off (deallocated) to save money. A visitor to the website must not see a browser error, and must be able to watch the saved replays. A public website cannot safely hold the credentials that start or stop an Azure VM.

## Decision
- The site (static replay build, hosted by Nurul on Vercel) probes `GET <bench>/api/health` with a timeout (6 s). The endpoint is public, tiny and says nothing private; CORS is open for that one read-only path. Any failure (refused, DNS, timeout) is shown as "sleeping or unreachable", because a browser cannot tell the two apart. 503/502/504 means "waking up"; other answers mean "error".
- Live runs happen on the console served by the VM itself (same host, so login and WebSocket work and there is no cross-site credential problem). The site only offers an "Open the live bench" link when the probe says online.
- Nothing on the site can start the VM. The owner starts it (`vm.sh up`); an optional `status.json` ("sleeping since …") can be published as a hint.
## Consequences
A visitor on the replay site always gets either the live door or the replays. Waking the bench is a human step. The address of the bench is a build-time setting (`VITE_BENCH_URL`).
## Evidence and links
console/src/bench/status.ts, console/src/screens/LiveBench.tsx, console/tests/bench.spec.ts (13 state tests), orchestrator/tests/test_server_facts.py (health).
