# ADR 0018 · Serial MCTP lanes start by themselves at boot; I²C and USB stay bench-driven
Date: 2026-10-21 · Phase: P04 · Status: accepted (verified live in P04: lanes start without SSH; the unit backs off to 30 s retries when a lane has no device)

## Context
Until now the bench logged in over SSH to bring up each lane (link up, address, find the far end). Carried item from P03 (BACKLOG, decision Q6 revisited).
## Decision
`sentinel-mctp-auto.service` (after mctpd) brings up every `mctpserial*` interface, gives it local EID 8 and asks mctpd to set up the far end, retrying until the device answers. I²C and USB are NOT started at boot: an always-on I²C probe blocks mctpd while no device is attached (found in P02).
## Consequences
Serial-lane stories no longer need SSH-based setup; the bench's `bring_up_lanes` must tolerate a lane that is already up (to be adapted with the image). Hot-plug re-discovery after a cable cut stays bench-driven.
## Evidence and links
meta-sentinel/recipes-phosphor/mctp/sentinel-mctp-lanes, LOG.
