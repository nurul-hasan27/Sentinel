import { defineConfig } from "@playwright/test";

// Two backends: "fast" serves recorded fixture runs (no QEMU); "live" runs the real emulated bench.
export default defineConfig({
  testDir: "./tests",
  timeout: 240_000,
  workers: 1,
  reporter: [["list"]],
  use: { browserName: "chromium", viewport: { width: 1400, height: 900 } },
  expect: { toHaveScreenshot: { maxDiffPixelRatio: 0.02 } },
  webServer: [
    { command: "SENTINEL_RUNS=tests/fixture-runs ../.venv/bin/sentinel serve --port 8798", cwd: ".", port: 8798, reuseExistingServer: false },
    { command: "../.venv/bin/sentinel serve --port 8799", cwd: ".", port: 8799, reuseExistingServer: false },
  ],
});
