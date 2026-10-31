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
| Evidence ledger | The BMC's tamper-evident logbook: each entry carries a fingerprint (hash) of itself and of the entry before it. |
| Checkpoint | A signed summary of the whole ledger at one moment, so a later change to earlier entries can be proven. |
| Verdict | The Safety Coordinator's conclusion about an error report (for example "drain recommended"). |
| Hold | A block on risky actions (firmware update, power cycle) that stays until a named person releases it. |
| Witness | A copy of the entry fingerprints kept on the laptop, which also reveals entries cut off the end of the ledger. |
| SPDM | Security Protocol and Data Model (DMTF): the standard conversation in which a device proves who it is and reports what firmware it runs. |
| Certificate chain / trust anchor | The device's badge (certificate) and the chain of authorities that issued it; the trust anchor is the one authority the BMC was told in advance to believe. |
| CHALLENGE | The BMC sends a fresh random number and the device must sign it with the secret key behind its certificate: proves the device holds the key, not just a copy of the certificate. |
| Measurement | A fingerprint (hash) of a piece of the device's firmware, reported by the device. |
| Reference value / CoRIM | The known-good fingerprint for each piece of firmware; a CoRIM is the standard signed file format for such a list. |
| Appraisal | Comparing the device's reported fingerprints with the reference values and deciding trusted, rejected or quarantine. |
| Quarantine | A hold on one device: it may not be used and its firmware may not be updated until a person releases it. |
| Trust on first use | Believing the first certificate a device shows. The weakness this phase removes by provisioning the trust anchors in advance. |
| Leak detector | A sensor strip that closes a circuit when liquid touches it. Here a GPIO line the BMC watches; tray and manifold are critical places, the drip pan is only a warning. |
| CDU (cooling distribution unit) | The cabinet that pumps cooling liquid to the servers. In this project a simulator, not real hardware. |
| Graded response | The Coordinator answers a problem in levels: 0 dry, 1 warning (inspect), 2 critical (close the valve, hold risky actions, ask for a power-off). Every step is a ledger entry. |
| Valve / pump | Parts of the cooling unit. The valve can be told to close (and the unit confirms); a pump can fail, which lowers the flow. |
| Push event (SSE) | The BMC announcing an event the moment it happens, on a stream a client keeps open, instead of the client asking again and again. |
| Message id | The registered name of an event, such as Environmental.1.1.LeakDetectedCritical. The BMC's web server only pushes events whose id it knows. |
| Auth boundary | The line between what a stranger or a low-privilege user may do and what needs more login. The prober checks that every web page is on the right side of it. |
| Posture score | A weighted yes/no checklist of how locked-down the BMC is, with the evidence and a public source per item. Ours, not a standard. |
| Hardened image | The second build of the same system: IPMI left out, factory password forced to change, firmware signatures checked and enforced. |
| Fuzzing | Throwing millions of random or mutated inputs at a program with memory-error detectors on, to find crashes. A clean run is not proof of safety. |
| CVE watch | A daily comparison of the image's parts list with the public CVE List that reports only advisories that are new since last time. |
| Field mode | An OpenBMC setting under which a failed firmware signature stops the update. Off by default, and this emulated board cannot enter it. |
| Bank (A/B) | One of two firmware slots in the accelerator. New firmware is written into the slot that is not running, so the running firmware is never half-written. |
| Staged update | Firmware is sent and stored in the spare bank first; it only starts running at a later, chosen moment (a reset). The device keeps working during the long transfer. |
| Activation | The moment the device starts running the stored new firmware. |
| Update gate | A check the BMC runs before an update starts: it asks the Safety Coordinator "may I?" and stops the update if the answer is no. |
| Health window | A set time after new firmware starts, during which the BMC watches the device; healthy to the end = confirmed, otherwise rolled back. |
| Rollback | Putting the previous firmware back, by the normal update path, after a bad update. |
| Recovery mode | What a device does when its firmware never confirmed itself: only its update loader runs, so it can still be given a good firmware. |
| Dark time | How long something does not answer: last answer before to first answer after. |
| Golden copy | A read-only copy of the configuration files made when the image was built, used to repair damaged copies. |
| Drift | The device runs different firmware than the one last confirmed, without an update from us. |

## Added in P07a
- **Release list**: a signed list of the exact firmware packages that may be installed on a device class, with an expiry, a minimum version and a list of withdrawn packages. The BMC checks it before any firmware is sent.
- **Activation permit**: a signed, single-use, short-lived note from the Safety Coordinator that names one exact firmware image. The (emulated) device starts a stored image only if such a permit is waiting; a restart without one leaves the stored image waiting.
- **Roster / hold approval**: the signed list of people (with roles and public keys) who may release a safety hold, and a person's signed statement "I release this hold". Two different people in the required roles are needed.
- **Witness**: a separate machine (here an emulator on the Mac) that keeps its own copy of the BMC's evidence ledger and raises a lasting alarm if the BMC's ledger is cut, deleted, rewritten or re-keyed. Silence is only a warning until it lasts too long.
- **Blind window**: the time while the BMC restarts, in which nothing watches fans, pumps or leak sensors.
- **Bench-emulated**: the bench (the Mac) plays a part that the real hardware would play, for example the BMC's watchdog and second flash copy. It shows the logic, not the hardware.

- **Preparation (blind window)**: what the Coordinator does before a planned BMC restart: asks its rules, notes where the cooling unit's event log has got, and tells the rack to hold a safe fan setting and watch for silence.
- **Catch-up**: after the BMC is back, the Coordinator reads the cooling unit's events since the noted position and answers each as if it had happened live.
- **Host watchdog**: a watcher on the host side (a model here) that raises an alarm and forces the fans to the safe duty if the BMC is silent for 30 s.
- **Aggregation (Redfish)**: one BMC (the main one) lists and forwards requests for other BMCs (satellites) under a prefix, so a rack looks like one list.
- **Peer failover**: two BMCs watch each other's heartbeat; when the active one goes silent the waiting one warns, then takes over and keeps the open safety holds.
- **Split brain**: two BMCs both believe they are in charge. Rule here: the one with the higher epoch (the one that took over) wins; the other steps down.
- **Surge capping**: when model rack power goes over its budget the Coordinator sets a power cap (95 % of budget), reads it back, and removes it after demand stays under 85 % for 20 s.
- **OpenMetrics**: the text format monitoring systems such as Prometheus read; the exporter publishes it on the BMC's loopback address.
- **Carbon estimate**: energy (kWh) times the grid's carbon intensity (g CO2e per kWh) from a small attributed table. An estimate with a stated year and region, not a measurement.
- **Soak**: a long run that repeats the same actions many times to see whether memory, files or logs keep growing.
- **VEX (OpenVEX)**: a list that says, for each public bug report, whether a product is affected, fixed or not affected, and why.
- **Hardware kit**: a checklist and a script for a person with a real BMC board. It cannot prove a board is real; it only refuses to say so without a named board, operator and serial.
