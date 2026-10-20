import { expect, test } from "@playwright/test";
const B = "http://127.0.0.1:8798/";

test("banner and nav on every screen; planned screens are labelled", async ({ page }) => {
  for (const h of ["#/", "#/composer", "#/evidence", "#/planned/impact", "#/run/replay/hello-fixture"]) {
    await page.goto(B + h);
    await expect(page.getByTestId("emulated-banner")).toContainText("NOT REAL HARDWARE");
  }
  await page.goto(B + "#/planned/impact");
  await expect(page.getByTestId("planned-screen")).toContainText("PLANNED");
});

test("picker lists stories and recorded runs", async ({ page }) => {
  await page.goto(B);
  await expect(page.getByTestId("story-list")).toContainText("Hello, BMC");
  await expect(page.getByTestId("run-list")).toContainText("hello-fixture");
});

test("replay journey: badge, 30 hops, plain/engineering toggle, source drawer", async ({ page }) => {
  await page.goto(B + "#/run/replay/hello-fixture");
  await expect(page.getByTestId("mode-badge")).toHaveText("REPLAY");
  await expect(page.getByTestId("hop")).toHaveCount(30);
  await expect(page.getByTestId("flow")).toBeVisible();
  await page.getByTestId("toggle-eng").click();
  await expect(page.getByTestId("detail")).toContainText("Engineering detail");
  await page.getByTestId("hop").filter({ hasText: "Boot loader starts" }).click();
  await page.getByTestId("open-source").click();
  await expect(page.getByTestId("source-drawer")).toContainText("serial.log");
});

test("sample fixtures show a SAMPLE watermark; real runs never do", async ({ page }) => {
  await page.goto(B + "#/run/replay/sample-demo");
  await expect(page.getByTestId("sample-watermark")).toBeVisible();
  await page.goto(B + "#/run/replay/hello-fixture");
  await expect(page.getByTestId("hop")).toHaveCount(30);
  await expect(page.getByTestId("sample-watermark")).toHaveCount(0);
});

test("composer rejects an impossible story live and accepts a valid one", async ({ page }) => {
  await page.goto(B + "#/composer");
  await page.getByTestId("story-yaml").fill("story: x\ntitle: X\nsteps:\n  - use: observe/redfish-get\n");
  await expect(page.getByTestId("validation")).toContainText("needs");
  await page.getByTestId("story-yaml").fill("story: x\ntitle: X\nsteps:\n  - use: system/bmc-boot\n  - use: observe/redfish-get\n");
  await expect(page.getByTestId("validation")).toContainText("Valid: 2 steps");
  await expect(page.getByTestId("palette")).toContainText("Restart the BMC");
});

test("evidence screen shows probe mix of a recorded run", async ({ page }) => {
  await page.goto(B + "#/evidence/hello-fixture");
  const s = page.getByTestId("evidence-summary");
  await expect(s).toContainText("ALL HOPS OK");
  await expect(s).toContainText("30 events");
  await expect(s).toContainText("emulator");
  await expect(s).toContainText("dbus");
});

test("picker: run button exists per story; composer saves nothing when invalid", async ({ page }) => {
  await page.goto(B);
  await expect(page.getByTestId("run-hello-bmc")).toBeEnabled();
  await page.goto(B + "#/composer");
  await page.getByTestId("story-yaml").fill("story: x\ntitle: X\nsteps:\n  - use: observe/redfish-get\n");
  await expect(page.getByTestId("run")).toBeDisabled();
});

test("P02 flagship replay: raw CPER bytes are shown with decoded fields and cable-cut events", async ({ page }) => {
  await page.goto(B + "#/run/replay/p02-flagship");
  await expect(page.getByTestId("mode-badge")).toHaveText("REPLAY");
  await expect(page.getByTestId("stream-state")).toBeVisible({ timeout: 30_000 });
  await page.getByTestId("hop").filter({ hasText: "Error report #1 sent on" }).first().click();
  await expect(page.getByTestId("bytes-view")).toBeVisible();
  await expect(page.getByTestId("hex-dump")).toContainText("43 50 45 52");                  // "CPER" signature bytes
  const table = page.getByTestId("field-table");
  await expect(table).toContainText("AMD GPU non-standard error");
  await expect(table).toContainText("cper.severity");
  await expect(table).toContainText("fatal");
  await table.getByText("cper.severity").click();                                           // click a field: its bytes are emphasised
  await page.screenshot({ path: "../evidence/P02/shots/bytes-to-fields.png", fullPage: true });
  await page.getByTestId("hop").filter({ hasText: "Cable cut" }).first().click();
  await expect(page.getByTestId("detail")).toContainText("cut");
  await expect(page.getByTestId("hops")).toContainText("Switching to the other cable");
});
