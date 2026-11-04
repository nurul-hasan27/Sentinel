import { expect, test, type Page } from "@playwright/test";
const B = "http://127.0.0.1:8801/";
const NOTE = "replay of a saved emulator run, not real hardware";

/** Records every request the page makes so a test can prove nothing ever reached an API or a WebSocket. */
function watch(page: Page) {
  const bad: string[] = [];
  page.on("request", (r) => { const u = new URL(r.url()); if (u.pathname.startsWith("/api") || u.pathname.startsWith("/ws") || r.method() !== "GET") bad.push(`${r.method()} ${u.pathname}`); });
  page.on("websocket", (w) => bad.push("websocket " + w.url()));
  return bad;
}

test("banner on every screen, including the replay-only note", async ({ page }) => {
  for (const h of ["#/", "#/composer", "#/evidence", "#/compare", "#/blind", "#/rack", "#/break-it", "#/peer", "#/tpm", "#/release", "#/soak", "#/what-it-took", "#/impact", "#/data", "#/present"]) {
    await page.goto(B + h);
    await expect(page.getByTestId("emulated-banner")).toContainText("EMULATED · NOT REAL HARDWARE");
    await expect(page.getByTestId("static-banner")).toContainText(NOTE.toUpperCase());
  }
});

test("scenarios: only curated stories, every run button disabled with the note", async ({ page }) => {
  const bad = watch(page);
  await page.goto(B + "#/stories");
  const list = page.getByTestId("story-list");
  for (const t of ["bad-night-in-the-rack", "flagship-update-under-fire", "flagship-rack-day", "e31e-staged-update-survives-bmc-reboot", "e32b-hold-release-redfish", "e39b-standby-first-update", "e42-tpm-ledger-key"]) {
    await page.getByLabel("Search stories").fill(t);   // a search opens the drawers that match
    await expect(page.getByTestId(`run-${t}`)).toBeDisabled();
    await expect(page.getByTestId(`replay-${t}`)).toBeVisible();
  }
  await expect(list).toContainText(NOTE);
  await expect(page.getByTestId("step-mode")).toBeDisabled();
  // Clicking a disabled button (forced) must do nothing at all.
  await page.getByLabel("Search stories").fill("flagship-rack-day");
  await page.getByTestId("run-flagship-rack-day").click({ force: true });
  await expect(page).toHaveURL(B + "#/stories");
  expect(bad).toEqual([]);
});

for (const story of ["bad-night-in-the-rack", "flagship-update-under-fire", "e39b-standby-first-update", "e32b-hold-release-redfish"]) {
  test(`replay plays the saved run: ${story}`, async ({ page }) => {
    const bad = watch(page);
    await page.goto(B + "#/stories");
    await page.getByLabel("Search stories").fill(story);
    await page.getByTestId(`replay-${story}`).click();
    await expect(page.getByTestId("mode-badge")).toHaveText("REPLAY");
    await expect(page.getByTestId("stream-state")).toHaveText("finished", { timeout: 40_000 });
    expect(await page.getByTestId("hop").count()).toBeGreaterThan(10);
    await expect(page.getByTestId("flow")).toBeVisible();
    await page.getByTestId("toggle-eng").click();
    await expect(page.getByTestId("detail")).toContainText("Engineering detail");
    await page.getByTestId("toggle-eng").click();
    await expect(page.getByTestId("detail")).not.toContainText("Engineering detail");
    expect(bad).toEqual([]);
  });
}

test("no live run: the live route refuses, the composer cannot save or run", async ({ page }) => {
  const bad = watch(page);
  await page.goto(B + "#/run/live/anything");
  await expect(page.getByTestId("mode-badge")).toHaveText("LIVE");
  await expect(page.getByTestId("stream-error")).toContainText(NOTE);
  await page.goto(B + "#/composer");
  await expect(page.getByTestId("run")).toBeDisabled();
  await expect(page.getByTestId("save")).toBeDisabled();
  await expect(page.getByTestId("static-note")).toContainText(NOTE);
  await page.getByTestId("run").click({ force: true });
  await page.getByTestId("save").click({ force: true });
  await expect(page).toHaveURL(B + "#/composer");
  await expect(page.getByTestId("palette")).toContainText("Restart the BMC");
  expect(bad).toEqual([]);
});

test("source drawer opens without any server", async ({ page }) => {
  await page.goto(B + "#/run/replay/20261103T105340-flagship-rack-day");
  await expect(page.getByTestId("stream-state")).toHaveText("finished", { timeout: 40_000 });
  await page.getByTestId("hop").first().click();
  await page.getByTestId("open-source").click();
  await expect(page.getByTestId("source-drawer")).toBeVisible();
});

test("evidence, break-it, soak/footprint/CVE show saved evidence, nothing planned or invented", async ({ page }) => {
  await page.goto(B + "#/evidence/20261103T104420-bad-night-in-the-rack");
  await expect(page.getByTestId("evidence-summary")).toContainText("events");
  await expect(page.getByTestId("ledger-status")).toBeVisible();
  await page.getByTestId("ledger-verify").click();
  await expect(page.getByTestId("ledger-verify-result")).toContainText("built");
  await page.goto(B + "#/break-it");
  await page.getByTestId("breakit-picker").getByLabel("Search stories").fill("e42-tpm-ledger-key");
  await page.getByTestId("breakit-story-e42-tpm-ledger-key").click();
  await expect(page.getByTestId("breakit-runs")).toContainText("passed");
  await page.goto(B + "#/soak");
  await expect(page.getByTestId("soak-badge")).toContainText("MEASURED · EMULATED");
  for (const id of ["soak-box", "footprint-box", "vex-box"]) {
    await expect(page.getByTestId(id + "-empty")).toHaveCount(0);
  }
  await expect(page.getByTestId("soak-box")).toContainText("FAILED");
});

test("bug vs fix, blind window, rack, peer, tpm and hold-release screens have saved runs to show", async ({ page }) => {
  await page.goto(B + "#/peer"); await expect(page.getByTestId("peer-run-missing")).toHaveCount(0);
  await page.goto(B + "#/tpm"); await expect(page.getByTestId("tpm-run-missing")).toHaveCount(0);
  await page.goto(B + "#/release"); await expect(page.getByTestId("release-run")).toContainText("replay of a saved run");
  await page.goto(B + "#/rack"); await expect(page.getByTestId("rack-failover-missing")).toHaveCount(0); await expect(page.getByTestId("rack-power-missing")).toHaveCount(0);
  await page.goto(B + "#/blind"); await expect(page.getByTestId("blind-missing")).toHaveCount(0);
  await page.goto(B + "#/compare"); await expect(page.getByTestId("compare-outcome").first()).toBeVisible();
});

test("replay diagram: lit arrow, step badge, hover text, fixed size, light by default", async ({ page }) => {
  await page.goto(B + "#/run/replay/20261103T105340-flagship-rack-day");
  await expect(page.getByTestId("stream-state")).toHaveText("finished", { timeout: 40_000 });
  expect(await page.evaluate(() => document.documentElement.dataset.theme)).toBe("light");
  await page.getByTestId("hop").nth(8).click();
  const box = page.getByTestId("flow");
  const h1 = (await box.boundingBox())!.height;
  await expect(page.getByTestId("step-diagram")).toBeVisible();
  await expect(page.locator('[data-testid=sd-node][data-active="1"]').first()).toBeVisible();
  await page.getByTestId("hop").nth(20).click();
  expect((await box.boundingBox())!.height).toBe(h1);
  await page.getByTestId("sd-edge").last().hover({ force: true });
  await expect(page.getByTestId("sd-tip")).toContainText("Step");
});
test("impact page has no conservative scenario", async ({ page }) => {
  await page.goto(B + "#/impact");
  await expect(page.getByText("Conservative")).toHaveCount(0);
});

test("story mode: flowchart of steps with a conclusion", async ({ page }) => {
  await page.goto(B + "#/run/replay/20261103T105340-flagship-rack-day");
  await expect(page.getByTestId("stream-state")).toHaveText("finished", { timeout: 40_000 });
  await page.getByRole("button", { name: "Story", exact: true }).click();
  await expect(page.getByTestId("story-flow")).toBeVisible();
  expect(await page.getByTestId("story-step").count()).toBeGreaterThan(3);
  await page.getByTestId("hop").last().dispatchEvent("click");
  await expect(page.getByTestId("story-conclusion")).toHaveAttribute("data-state", "shown");
  await expect(page.getByTestId("story-conclusion")).toContainText("Conclusion");
});

test("leak summary appears only once the leak step is reached; no cut-off text in story mode", async ({ page }) => {
  await page.goto(B + "#/run/replay/20261103T104420-bad-night-in-the-rack");
  await expect(page.getByTestId("stream-state")).toHaveText("finished", { timeout: 40_000 });
  await page.getByTestId("hop").nth(20).dispatchEvent("click");
  await expect(page.getByTestId("grade-panel")).toHaveCount(0);
  await page.getByTestId("hop").last().dispatchEvent("click");
  await expect(page.getByTestId("grade-panel")).toHaveCount(1);
  await page.getByRole("button", { name: "Story", exact: true }).click({ timeout: 8000 });
  expect(await page.getByTestId("story-flow").innerText()).not.toContain("…");
});

test("story library drawers: one open at a time", async ({ page }) => {
  await page.goto(B + "#/stories");
  await expect(page.getByTestId("drawer-flagship")).toHaveAttribute("aria-expanded", "true");
  await page.getByTestId("drawer-signal").click();
  await expect(page.getByTestId("drawer-signal")).toHaveAttribute("aria-expanded", "true");
  await expect(page.getByTestId("drawer-flagship")).toHaveAttribute("aria-expanded", "false");
  await page.getByTestId("drawer-runs").click();
  await expect(page.getByTestId("drawer-signal")).toHaveAttribute("aria-expanded", "false");
  await expect(page.getByTestId("run-list")).toBeVisible();
});
