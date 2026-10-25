# Block · shield/exposure
Status: built · Features: H4 · Since: P06

## In plain words
Lists every network door the BMC leaves open to the outside and compares the list with the doors OpenBMC's own security notes say it opens. Anything not on that list stands out, like a forgotten side door on the building plan. It reads the BMC's own list of open sockets; it does not scan from outside. Emulated, not real hardware.

## What happens inside (step by step)
1. operator → BMC (SSH, dev only): read the socket tables of the BMC.
2. Sockets that only listen on the BMC itself (loopback) are dropped.
3. The rest is diffed against the documented ports (22, 443, 2200, 623, and the discovery ports 5355/427).
```mermaid
flowchart LR
  P[/proc/net on the BMC/] --> F[drop loopback] --> D[diff with documented list] --> R[undocumented + closed lists]
```

## Parameters
| Name | Type | Default | Effect |
|---|---|---|---|
| documented | string | 22/tcp,443/tcp,2200/tcp,623/udp,5355/udp,5355/tcp,427/udp,427/tcp | the plan |
| expect_undocumented | string | "" | exactly the undocumented doors the story expects (e.g. 5353/udp) |
| settle_s | integer | 90 | wait until this many seconds after the web interface came up: the remote console (5900) opens late |

## Requires / provides
Requires `bmc.running` (SSH must be open: on the hardened image after `shield/first-login`). Provides `exposure.checked`.

## Engineering detail
`LocalBench.listening_ports()` parses `/proc/net/{tcp,tcp6,udp,udp6}` (tcp LISTEN, udp bound; the resolver stub on 127.0.0.53 is loopback). On the P05 image the only undocumented door from outside is 5353/udp (mDNS, avahi); the remote console (5900/tcp, obmc-ikvm) listens on the BMC's own address only and is not counted. (The first baseline listed 5900 as open: it did not separate loopback sockets.) The upstream list is a document, not an enforced allowlist, so this is a review aid.

## Reused vs new code
Reuse: OpenBMC docs `security/network-security-considerations.md` as the plan; openbmc-test-automation `test_bmc_network_security.robot` for ideas. New: the check.

## How it is verified
`blocks/shield/exposure/tests`, story E17.

## Known limits
Sees the BMC's view, not what a firewall or the emulator's port forwarding exposes. Says nothing about how strong each service is.

## History
LOG.md (P06).

## Looks (P07a)
A door must be open in every one of `samples` looks (default 3), `gap_s` seconds apart (default 4). A socket seen only in some looks, for example the BMC's own short-lived time-client socket, is reported as `transient` in the output and the trace detail but is not counted as a door. Limit: a service that opens and closes between looks would also be listed only as transient. Emulated image, not real hardware.
