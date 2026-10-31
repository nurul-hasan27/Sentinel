import { expect, test } from "@playwright/test";
import fs from "node:fs";
import path from "node:path";

const B = "http://127.0.0.1:8799/";

// Runs the REAL emulated BMC (QEMU on this Mac), then replays the saved run and compares what the console shows.
test("hello-bmc live, then replay: same journey on screen", async ({ page }, testInfo) => {
  await page.goto(B + "#/stories");
  await page.getByTestId("run-hello-bmc").click();
  await expect(page.getByTestId("mode-badge")).toHaveText("LIVE");
  const runId = (await page.getByTestId("run-id").textContent())!.trim();
  await expect(page.getByTestId("stream-state")).toBeVisible({ timeout: 200_000 });

  const hopsLive = await page.getByTestId("hop").allTextContents();
  expect(hopsLive.length).toBeGreaterThan(10);
  // every hop names a real probe; nothing unlabelled
  for (const h of hopsLive) expect(h).toMatch(/· (orchestrator|emulator|dbus|journal|redfish|qmp)/);
  await page.getByTestId("hop").last().click();
  await page.waitForTimeout(800);
  const liveShot = await page.getByTestId("flow").screenshot({ animations: "disabled" });
  const shotsDir = path.resolve("../evidence/P01/shots");
  fs.mkdirSync(shotsDir, { recursive: true });
  fs.writeFileSync(path.join(shotsDir, "journey-live.png"), liveShot);

  await page.goto(`${B}#/run/replay/${runId}`);
  await expect(page.getByTestId("mode-badge")).toHaveText("REPLAY");
  await expect(page.getByTestId("stream-state")).toBeVisible({ timeout: 60_000 });
  const hopsReplay = await page.getByTestId("hop").allTextContents();
  expect(hopsReplay).toEqual(hopsLive);
  await page.getByTestId("hop").last().click();
  await page.waitForTimeout(800);
  const replayShot = await page.getByTestId("flow").screenshot({ animations: "disabled" });
  fs.writeFileSync(path.join(shotsDir, "journey-replay.png"), replayShot);
  // live and replay must render the same diagram (small pixel tolerance for anti-aliasing)
  fs.writeFileSync(testInfo.snapshotPath("journey-live.png"), liveShot);
  await expect(page.getByTestId("flow")).toHaveScreenshot("journey-live.png", { animations: "disabled" });
});
