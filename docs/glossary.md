# Glossary (plain words first)

| Term | Plain meaning | Engineering meaning |
|---|---|---|
| BMC | The server's always-on night guard | Baseboard management controller running OpenBMC |
| MCTP | The internal courier | DMTF DSP0236 transport between management endpoints |
| PLDM | The standard parcels | DMTF DSP0240 family of messages (sensors, events, firmware) |
| CPER | The hardware incident report | UEFI Common Platform Error Record |
| SPDM | The ID check at the door | DMTF DSP0274 device authentication and measurement |
| Block | One Lego piece of the demo system: a device, fault, stimulus, check, system action or observation, with a manifest (`block.yaml`). |
| Story | An ordered list of blocks with variables, written as YAML; the runner executes it against the emulated bench. |
| Probe | A watcher on the real emulated system (serial console, journal, D-Bus, Redfish, QEMU control). The only source of live data. |
| Trace event | One recorded hop (`sentinel.trace/v1`), one JSON line in `trace.jsonl`, with plain and engineering text and its probe source. |
| Run bundle | The folder `runs/<id>/` holding everything a run produced; replays read it and nothing is re-faked. |
| Live / Replay | Live = events from probes right now; Replay = the same events read back from a bundle. Always labelled in the UI. |
| Lane | One independent path (cable/bus) between the accelerator and the BMC: serial, I²C or USB. |
| Path switch | Moving to another endpoint on the same lane when one stops answering. |
| Switch time | From the first unanswered send to the first acknowledgement on the other lane. Emulated timing. |
| CPER | Common Platform Error Record: the standard hardware-incident report format. |
| MCTP / PLDM | The courier (MCTP) and the standard message formats (PLDM) used between management controllers and devices. |
