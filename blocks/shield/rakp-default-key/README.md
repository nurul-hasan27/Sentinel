# Block · shield/rakp-default-key
Status: built · Features: H2, H5 · Since: P06

## In plain words
OpenBMC's IPMI-over-network service has a publicly known weakness (CVE-2026-16141): it starts from a fixed, well-known secret. No fix has been released. This block checks two things without attacking anything: is that service in the image and listening, and does switching IPMI off through the web interface really close the door? Like checking whether a side door is unlocked and still uses the factory key, then locking it and checking again. Emulated, not real hardware.

## What happens inside (step by step)
1. Static: the image's files are scanned for the constant in the IPMI daemon (location and fingerprint only).
2. Live: the BMC's own socket table shows whether UDP 623 listens.
3. Optional: IPMI is switched off through Redfish and the socket table is read again.
```mermaid
sequenceDiagram
  participant O as Operator
  participant B as BMC
  O->>B: read socket table (UDP 623?)
  B-->>O: open
  O->>B: PATCH NetworkProtocol IPMI.ProtocolEnabled=false
  O->>B: read socket table
  B-->>O: closed
```

## Parameters
| Name | Type | Default | Effect |
|---|---|---|---|
| image | default, hardened | default | which exported rootfs to scan |
| mitigate | none, redfish-off | none | switch IPMI off through Redfish |
| expect_constant, expect_port_open, expect_port_open_after | | | what the story requires |

## Requires / provides
Requires `bmc.running` (SSH needed). Provides `ipmi.checked`.

## Engineering detail
Rule `ipmi-default-key-constant` in `shield/secrets.py` looks for the string in `/usr/bin/netipmid`. Nothing is sent to port 623: no RAKP message of any kind. We do not write our own fix: the maintainer is working on it and the code is moving repositories (Gerrit 80540/80543); this phase detects and mitigates by configuration. Status of the CVE, as of 2026-10-21: no fixed version published.

## Reused vs new code
Reuse: the Redfish IPMI switch, the upstream distro switch `phosphor-no-ipmi-rmcp` (the hardened image drops the daemon). New: the checks.

## How it is verified
`blocks/shield/rakp-default-key/tests`, story E16 (default: constant present, port open, closed after the switch; hardened: absent and closed).

## Known limits
The constant being present does not prove the weakness is exploitable in this build; it shows the advisory's precondition. No exploit and no exploit detail are published.

## History
LOG.md (P06); docs/adr/0025.
