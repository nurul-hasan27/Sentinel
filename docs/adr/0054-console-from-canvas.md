# ADR 0054 · The console is rebuilt from the approved design canvas, in sections
Date: 2026-11-01 · Phase: P09 · Status: accepted

## Context
The P09 plan says the console screens are built from Nurul's design canvas (https://claude.ai/artifact/GxDMyeApbqCkXzrLYqm1FS). The console shipped in Stage B had the right screens and real data but none of the canvas design (a plain dark page with 16 tabs in one bar). On 2026-11-01 Nurul had the canvas brought up to date (real data from the run bundles and evidence, organised into sections, a Future work page) and then said to build the website from it ("lets goo and make all these completely").

## Options considered
1. Restyle the old screens in place, keep the one long tab bar. Cheap; does not match the canvas and stays hard to navigate.
2. Rebuild every screen from its board, with the canvas tokens and a two-level navigation (five sections plus Next and Present), keeping the data layer, the server API and every test hook. More work; matches what was approved.
3. Ship the canvas HTML itself. Fast, but its numbers are frozen copies; the console must read run bundles.

## Decision
Option 2. Design tokens, light/dark and motion come from the canvas (`console/src/styles.css`); shared pieces in `console/src/ui/kit.tsx`; sections and lazy-loaded pages in `console/src/shell/routes.tsx`; cached data loading in `console/src/ui/useData.ts`. Numbers come from the API (run bundles, `evidence/P09` summaries, new `/api/proof` for the hardware-kit steps and the CVE triage rows); figures that exist only in reports live in `console/src/content/*.ts` with their source path shown on the page. The home route `#/` is now the Overview; the story list moved to `#/stories` (tests updated, assertions unchanged). The replay-only build now lists every story file; only curated stories have a saved run to replay.

## Consequences
- Each page's code loads on demand (smaller first load); visited pages and data are cached for the session.
- The test suites change only in the URL of the story list.
- Content modules must be kept in step with the reports they cite.

## Evidence and links
console/, scripts/build_demo_static.py, orchestrator/sentinel/server.py (`/api/proof`), docs/phases/P09-closure-polish-soak/LOG.md (2026-11-01).
