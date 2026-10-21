# Block · facility/leak-state
Status: built (Redfish part: prototype) · Features: F1, F4 · Since: P05

## In plain words
Reads the duty log after a leak or pump alarm: how serious did the Safety Coordinator judge it (grade 0 dry, 1 warning, 2 critical), which steps did it take and in what order, did the cooling unit itself confirm the valve closed, and did the system set a hold. If a check fails, the story fails and says exactly which.

## What happens inside (step by step)
1. Before the stimulus, the block remembers where the evidence ledger ends.
2. After it, it reads the ledger over SSH (dev only) until the Coordinator's verdict and steps for the report appear.
3. Each ledger entry (report received, verdict, valve step, hold, power-off request, escalation) becomes a trace event with its ledger index and hash.
4. The valve is confirmed from the simulator's own state; optionally the Redfish LeakDetector page is read.
```mermaid
sequenceDiagram
  participant C as Coordinator (BMC)
  participant L as Ledger
  participant V as CDU simulator
  participant B as bmcweb
  C->>L: facility_received, verdict, actuation x2, hold_set
  Note over C,V: close_valve: PATCH + read-back
  participant K as This block
  K->>L: read entries after the mark
  K->>V: valve state (read-back)
  K->>B: GET .../LeakDetection/LeakDetectors/<name> (optional)
```

## Parameters
| Name | Type | Default | Effect |
|---|---|---|---|
| name | string | "" | detector or pump name to match |
| state | asserted, deasserted | asserted | which report |
| expect_grade / expect_rule | | -1 / "" | assertions on the verdict |
| expect_valve | "", open, closed | "" | read back from the simulator |
| expect_hold / expect_no_hold | | | hold set by the response |
| expect_power_off_requested | boolean | false | the request step succeeded (and came after the valve step when both are expected) |
| expect_released | string | "" | a hold the rule closed itself |
| expect_detector_state | "", OK, Warning, Critical | "" | Redfish LeakDetector state (prototype route) |
| wait_s | integer | 40 | how long to wait for the response |

## Requires / provides
Requires `cdu.attached`. Provides `response.checked`.

## Engineering detail
`summarise()` is a pure function over parsed ledger entries (unit-tested). The power-off step is a request to the real chassis state manager; its effect on the emulated host is not claimed.

## Reused vs new code
New block; reads the existing evidence ledger. Redfish route comes from the unmerged bmcweb change 94207.

## How it is verified
`blocks/facility/leak-state/tests` (wrong order, valve still open, failed valve, warning grade, missing route all caught); stories E12, E12b, E13, E14.

## Known limits
The Redfish LeakDetection route is a prototype; if it does not work the block says so and the story fails visibly.

## History
LOG.md.
