# Block · scale/satellite
Status: prototype · Features: A1 · Since: P08 · **EMULATED: copies of one OpenBMC image on this Mac, not real hardware or a real rack**

## In plain words
A rack has more than one BMC. This block starts another emulated BMC next to the main one, waits until it answers, and tells the main BMC about it. From then on the main BMC lists the satellite's chassis, system and manager next to its own, under a short prefix.

## What happens inside
1. Starts QEMU instance `n` (own ports 2222+10n and 2443+10n, own folder `/tmp/sentinel-n`, same image as the main BMC unless `image` says otherwise) and waits for Redfish and SSH; sets the satellite's clock (the emulated BMC has no clock).
2. `register: true`: the satellite's self-signed server certificate is copied into the main BMC's trust folder `/etc/ssl/certs/authority` under its OpenSSL subject-hash name (`<hash>.0`, `.1` for the next one with the same subject; a file in `/etc/ssl/certs` itself is not used, found in P08); the host name `testhost` (the certificate's common name, which bmcweb checks) is mapped to the bench host (10.0.2.2) in the main BMC's `/etc/hosts`.
3. Registers `https://testhost:<port>` with `POST /redfish/v1/AggregationService/AggregationSources` and waits until the prefixed manager appears in the main BMC's Managers list; records the prefix (random 8 characters) and source id.

## Parameters
`n` (1-9), `image`, `register` (true), `replace_source` (delete this satellite's earlier registration first), `timeout_s`.

## Honest limits
- bmcweb keeps REST-registered sources in memory only: restarting the main bmcweb forgets them; run the block again (and with `replace_source`).
- The trust and host-name steps are needed because every emulated BMC makes its own self-signed certificate with the same common name; a real rack would use a proper certificate authority.
- Forwarding single resources needed a local bmcweb patch (0007, a use-after-free in the pin's aggregator); see docs/phases/P08-scale-and-power/LOG.md.
- The satellites are copies of the same image on one Mac: timings are emulated and load-dependent.

## Requires / provides
Requires `bmc.running`; provides `satellite.up`, `aggregation.registered`.

## Reused vs new code
bmcweb Redfish aggregation (reused, option `redfish-aggregation`); new: this block, `sentinel/satellite.py`, the multi-instance bench.

## How it is verified
Story E24; unit tests in `tests/` (fake bench).
