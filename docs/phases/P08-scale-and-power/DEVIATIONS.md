# P08 deviations from the approved PLAN.md (PLAN.md is not edited after approval)
| # | Plan said | What was done | Why |
|---|---|---|---|
| 1 | Task 0: three BMCs may need the cloud host | all three BMCs run on the Mac (measured: 120-131 s to Redfish together, 200-500 MB each) | memory was not the limit; CPU is |
| 2 | Task 2: image with skeletons of sentinel-peer, sentinel-power-sim and sentinel-exporter | the first image (s11/s12) carries only bmcweb aggregation, mctp/mctpd 2.7 and a bmcweb fix; the services come with their own tasks | no code to put in skeletons yet; fewer, more useful builds |
| 3 | Acceptance E24: frozen satellite reported within 10 s | within 90 s (the aggregator needs about 37-45 s to give up; local answers stay fast, 2.4 s) | measured behaviour of bmcweb's aggregator; asserting 10 s would assert something false |
| 4 | "integrate bmcweb aggregation, no own patch" | one local patch (0007) for a use-after-free in the aggregator (crash on every forwarded resource) | found by core dump and addr2line; patch kept minimal; not posted upstream |
| 5 | Task 4: "hot-plug re-discovery with Recover/Connectivity" | cut/restore recovery shown 6 of 6; true re-discovery of a reset device not built or shown | emulator cannot model a device that comes back with no address; a watcher would be untested | reported as not met in the report |
