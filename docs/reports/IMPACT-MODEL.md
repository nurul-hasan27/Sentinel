# Impact model (console screen "Impact")
Plain English: the business-case calculator on the Impact page is **a model of assumptions, not a measurement**. The emulator demo measured none of these numbers.

- Where it comes from: Nurul's design canvas (board "Impact", https://claude.ai/artifact/GxDMyeApbqCkXzrLYqm1FS). The earlier reference to a "Master Plan chapter 09" is not a file in this repository, so this note is the record.
- Presets (conservative / realistic / optimistic) and every input are in `console/src/content/impact.ts`, each labelled Assumption, Estimate, Derived, Measure (a pilot must measure it) or Cited.
- Cited and derived inputs and their public sources are listed in `docs/clean-room.md` (2026-11-01): failure rate 6.50 per 1,000 node-days → 2.37 per node-year (Meta study); node capital $250k–$400k → $8.56 per node-hour over 4 years (conservative preset only; realistic $15 and optimistic $20 are assumptions); breach cost $4.44M (IBM 2025 via CyberScoop).
- The two numbers that decide the result, the share of incidents where in-band tools are blind and the hours saved per incident, are unknown; a pilot must measure them.
