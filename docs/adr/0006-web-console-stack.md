# ADR 0006 · Web console stack confirmed
Date: 2026-10-20 · Phase: P01 · Status: accepted (Nurul confirmed in P01 plan answers)

## Context
DEMO_SYSTEM §8 proposed FastAPI + WebSocket, Vite + React + TypeScript, @xyflow/react, lucide icons, Playwright.
## Decision
Adopted unchanged: FastAPI 0.149 / uvicorn (localhost only), React 19, Vite 8, TypeScript 7 (needs `vite-env.d.ts`), @xyflow/react 12, Playwright 1.64 (Chromium). Visual tokens from Nurul's design canvas. Live and replay use one WebSocket event format.
## Consequences
`node_modules` ≈ 140 MB on the Mac. Six canvas screens (bug-vs-fix, break-it, what-it-took, impact, data contract, presenter) are shown as PLANNED until later phases.
## Evidence and links
console/, evidence/P01/shots/, orchestrator/tests/test_server.py, console/tests/.
