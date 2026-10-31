import { defineConfig } from "@playwright/test";

// The replay-only build (make demo-static) served by a plain file server: no orchestrator, no QEMU.
export default defineConfig({
  testDir: "./tests-static",
  timeout: 60_000,
  workers: 1,
  reporter: [["list"]],
  use: { browserName: "chromium", viewport: { width: 1400, height: 900 } },
  webServer: { command: "python3 -m http.server 8801 --bind 127.0.0.1 -d ../build/demo-static", port: 8801, reuseExistingServer: false },
});
