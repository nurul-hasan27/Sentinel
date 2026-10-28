# ADR 0048 · The BMC sets a silent I²C lane up again by itself
Date: 2026-10-28 · Phase: P09 · Status: accepted (prototype)

## Context
P07a found that on the I²C lane the BMC sometimes stops after Set Endpoint ID, and fixed it only in the bench (forget the endpoint, ask again). P08 carried "hot-plug re-discovery" (deviation 5): mctpd does not rediscover on I²C by itself (periodic discovery is only for point-to-point links, CodeConstruct/mctp #177, open) and a reset device that lost its address stays silent. Upstream has nothing for this (scout 2026-10-28).

## Decision
`sentinel-lane-watch` (shell, one unit, only active when `/etc/sentinel/lane-watch.conf` lists lanes) asks each watched device `PLDM GetTID` every 5 s. After three misses it calls mctpd `Endpoint1.Remove` and `BusOwner1.SetupEndpoint`, checks the device answers, and records `lane_recovered` (lane, old and new EID, outage seconds) or `lane_recovery_failed` in the ledger. A failed set-up backs off about 30 s because probing an absent device keeps mctpd busy. The emulated device gained `reset_endpoint` (it forgets its address and answers only control messages until given one) so E41b can show the recovery without bench help.

## Alternatives
- Fix inside mctpd: right long term; cause not found, change would be upstream work (after D-014).
- Keep it in the bench: hides a field problem from the product.

## Consequences
Recovers a lane once the device answers again; cannot tell a cut cable from a silent device. It does not explain the start-up stall (A3 series, LOG). Tests: 5 shell tests, block tests, E41b.
