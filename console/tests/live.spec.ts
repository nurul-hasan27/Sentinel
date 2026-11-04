import { expect, test } from "@playwright/test";
import fs from "node:fs";
import path from "node:path";

const B = "http://127.0.0.1:8799/";

// Runs the REAL emulated BMC (QEMU on this Mac), then replays the saved run and compares what the console shows.
test("hello-bmc live, then replay: same journey on screen", async ({ page }, testInfo) => {
  await page.goto(B + "#/stories");
  await page.getByLabel("Search stories").fill("hello-bmc");   // a search opens the drawer that matches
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

// P09 deviation 32 (live half): opens these six screens against the REAL server (real runs/ and evidence/), not fixtures: Overview, Stories, Journey, Security, Hwkit, Next.
// Each must load without a page error and show the same numbers the server's own API gives. Other screens are not opened here.
test("new screens on the live server show the server's real data", async ({ page, request }) => {
  const errors: string[] = [];
  page.on("pageerror", (e) => errors.push(String(e)));
  const blocks = await (await request.get(B + "api/blocks")).json();
  const stories = await (await request.get(B + "api/stories")).json();
  const proof = await (await request.get(B + "api/proof")).json();
  const soak = await (await request.get(B + "api/soak")).json();

  await page.goto(B + "#/");
  await page.getByTestId("ov-blocks").scrollIntoViewIfNeeded();                   // the figure counts up when it scrolls into view
  await expect(page.getByTestId("ov-blocks")).toContainText(String(blocks.length));
  await expect(page.getByTestId("emulated-banner")).toContainText("EMULATED");

  await page.goto(B + "#/stories");
  await expect(page.getByTestId("story-list")).toBeVisible();
  await expect(page.getByTestId("run-hello-bmc")).toBeEnabled();                     // live server: runs can start
  expect(stories.length).toBeGreaterThan(90);

  await page.goto(B + "#/journey");
  await expect(page.getByTestId("journey-runs")).toBeVisible({ timeout: 30_000 });

  await page.goto(B + "#/security");
  await expect(page.getByTestId("security-summary")).toContainText(String(soak.vex.advisories_cvss7));
  expect(proof.vex_rows.length).toBe(soak.vex.advisories_cvss7);
  await page.getByTestId("vex-filter-status").selectOption("affected");
  const affected = proof.vex_rows.filter((r: { status: string }) => r.status === "affected").length;
  expect(await page.getByTestId("vex-table").locator("tbody tr").count()).toBe(Math.min(affected, 15));

  await page.goto(B + "#/hwkit");
  for (const k of ["preflight", "redfish-validate", "power-diff", "soak", "power-cycle"]) await expect(page.getByTestId(`hwkit-step-${k}`)).toBeVisible();
  await expect(page.getByTestId("hwkit-checks")).not.toContainText("PASS · real hardware");

  await page.goto(B + "#/next");
  await page.getByTestId("future-more").locator("summary").click();
  await expect(page.getByTestId("future-measures")).toBeVisible();
  await expect(page.getByTestId("future-open")).toBeVisible();
  expect(errors).toEqual([]);
});
