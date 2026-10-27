# Block · observe/hold
Status: built · Features: C4 · Since: P08 · Emulated, not real hardware.

## In plain words
Keeps the story still for a set number of seconds while the emulated BMC and everything else keep running, so a presenter can talk or someone can log in and look around.

## What happens inside
Sleeps in one-second steps; one event at the start, one at the end. Nothing on the BMC changes.

## Parameters
`seconds` (1 to 3600, default 60).

## Requires / provides
Requires nothing; provides `time.passed`.

## Honest limits
It only waits. It does not prove anything about the BMC.

## How it is verified
Unit test in `tests/`; used in demos and investigations.
