---
name: log
description: Record an error, decision, dead end or discovery in the current phase LOG.md and today's devlog. Use whenever something notable happens.
argument-hint: "[short title]"
---
Append an entry titled "$ARGUMENTS" to the current phase's LOG.md using
`docs/templates/LOG.md`. Include the exact error text or evidence, the cause,
the fix or decision with alternatives, time lost and links. If it is a design
decision with lasting effect, also create an ADR. Add one bullet to
`docs/devlog/<today>.md`.
