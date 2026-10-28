# Block · signal/lane-watch
Status: prototype · Features: S5, S2 · Since: P09 · **emulated device and lane, not real hardware**

## In plain words
After a reset, a device can lose the address the BMC gave it and then answers nothing, although the cable is fine. Nobody told the BMC. This block switches on a small watcher inside the BMC that asks the device "who are you?" every few seconds and, after three silent asks, forgets the endpoint, sets it up again and writes the outage in the evidence ledger.

## What happens inside
`start` writes `/etc/sentinel/lane-watch.conf` and starts `sentinel-lane-watch` (a shell program in the image: PLDM GetTID; on three misses mctpd `Endpoint1.Remove` then `BusOwner1.SetupEndpoint`, then GetTID again; a failed recovery is recorded and retried after about 30 s). `check` waits for the ledger entry `lane_recovered` and reads the outage length and the addresses.

## Honest limits
Only the I²C lanes are configured (the serial lanes have their own start-up unit). The watcher cannot tell a cut cable from a silent device: it recovers in both cases once the device answers. It makes a lane usable again; it does not find the cause of the earlier P07a start-up stall inside mctpd (LOG).

## Requires / provides
Requires `bmc.running`; provides `lane.watched`.

## How it is verified
Shell tests with stub commands (`orchestrator/tests/test_lane_watch.py`), block tests here, and story E41b.
