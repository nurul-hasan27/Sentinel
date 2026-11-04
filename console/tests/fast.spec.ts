import { expect, test } from "@playwright/test";
const B = "http://127.0.0.1:8798/";

test("banner and nav on every screen; planned screens are labelled", async ({ page }) => {
  for (const h of ["#/", "#/composer", "#/evidence", "#/impact", "#/peer", "#/soak", "#/present", "#/run/replay/hello-fixture"]) {
    await page.goto(B + h);
    await expect(page.getByTestId("emulated-banner")).toContainText("NOT REAL HARDWARE");
  }
  await page.goto(B + "#/planned/anything");
  await expect(page.getByTestId("planned-screen")).toContainText("PLANNED");
});

test("picker lists stories and recorded runs", async ({ page }) => {
  await page.goto(B + "#/stories");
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
  await page.goto(B + "#/stories");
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

// --- ledger view on recorded P03 runs (real evidence copied as fixtures) -------------------------
test("ledger view: intact ledger verifies, Verify button re-checks", async ({ page }) => {
  await page.goto(B + "#/evidence/20261020T171532-e05-fatal-drain");
  await expect(page.getByTestId("ledger-status")).toHaveText("LEDGER VERIFIED");
  await expect(page.getByTestId("ledger-row-0")).toBeVisible();
  await page.getByTestId("ledger-verify").click();
  const r = page.getByTestId("ledger-verify-result");
  await expect(r).toContainText("VERIFIED");
  await expect(r).toContainText("witness used");
});

test("ledger view: an edited entry is highlighted and named", async ({ page }) => {
  await page.goto(B + "#/evidence/20261020T153210-e27-ledger-tamper");
  await expect(page.getByTestId("ledger-status")).toHaveText("TAMPERING AT ENTRY 1");
  await expect(page.getByTestId("ledger-row-1")).toHaveCSS("background-color", "rgb(255, 221, 221)");
  await expect(page.getByTestId("ledger-row-0")).not.toHaveCSS("background-color", "rgb(255, 221, 221)");
  await page.getByTestId("ledger-verify").click();
  await expect(page.getByTestId("ledger-verify-result")).toContainText("BROKEN AT ENTRY 1");
});

test("ledger view: a truncated ledger is not shown as verified (witness catches it)", async ({ page }) => {
  await page.goto(B + "#/evidence/20261020T153430-e27c-ledger-truncate");
  await expect(page.getByTestId("ledger-status")).toContainText("TAMPERING");
  await expect(page.getByTestId("ledger-status")).not.toHaveText("LEDGER VERIFIED");
});

// --- P04: trust journey and bug vs fix, on recorded real runs ----------------------------------------
test("bug vs fix: the forged part is refused on the fixed build and not stopped on the unfixed build (which never checks)", async ({ page }) => {
  await page.goto(B + "#/compare");
  const fixed = page.getByTestId("compare-fixed"), unfixed = page.getByTestId("compare-unfixed");
  await expect(fixed.getByTestId("compare-outcome")).toContainText("DENY");
  await expect(unfixed.getByTestId("compare-outcome")).toContainText("ALLOW");
  await expect(fixed).toContainText("REJECTED");
  await expect(unfixed).not.toContainText("REJECTED");
  await expect(unfixed).toContainText("NO provisioned trust anchors");
});

test("trust journey: a stolen certificate shows the challenge and the refusal with their probes", async ({ page }) => {
  await page.goto(B + "#/run/replay/20261020T231919-e07-stolen-cert");
  await expect(page.getByTestId("mode-badge")).toHaveText("REPLAY");
  await expect(page.getByTestId("hop").filter({ hasText: "The BMC asks the device: CHALLENGE" })).toHaveCount(1);
  await expect(page.getByTestId("hop").filter({ hasText: "REJECTED" })).toHaveCount(1);
});

// --- P05: graded response panel on a recorded real run (E12, tray leak) -----------------------------
test("grade panel: critical leak shows grade 2 and the steps in order, with the simulator labels", async ({ page }) => {
  await page.goto(B + "#/run/replay/20261021T031612-e12-leak-tray");
  const g = page.getByTestId("grade-panel");
  await expect(page.getByTestId("grade-card")).toHaveCount(2);
  await expect(g).toContainText("2 · critical");
  await expect(g).toContainText("0 · dry");
  const steps = page.getByTestId("grade-step");
  await expect(steps.nth(0)).toContainText("close_valve");
  await expect(steps.nth(1)).toContainText("Hold set: leak-critical");
  await expect(steps.nth(2)).toContainText("request_power_off");
  await expect(g).toContainText("Cooling unit = simulator");
});

test("flagship replay: the recorded bad night shows the leak response and the verified-then-broken ledger", async ({ page }) => {
  await page.goto(B + "#/run/replay/20261021T045701-bad-night-in-the-rack");
  await expect(page.getByTestId("mode-badge")).toHaveText("REPLAY");
  await expect(page.getByTestId("grade-card").first()).toContainText("2 · critical");
  await expect(page.getByTestId("hops")).toContainText("LEDGER TAMPERING FOUND at entry 1");
});

// --- P07: firmware update panel on a recorded real run (E20, staged update) ---------------------------------
test("lifecycle panel: a staged update shows the milestones, the two banks before and after, and the out-of-service time", async ({ page }) => {
  await page.goto(B + "#/run/replay/20261022T044919-e20-update-staged");
  const p = page.getByTestId("lifecycle-panel");
  await expect(p).toContainText("emulated device");
  for (const k of ["gate", "sent", "checked", "stored", "reset", "proved", "window"]) {
    await expect(p.locator(`[data-step="${k}"]`)).toHaveAttribute("data-state", "done");
  }
  await expect(p.locator('[data-step="back"]')).toHaveAttribute("data-state", "none");
  const banks = page.getByTestId("bank-state");
  await expect(banks.first()).toContainText("Bank A: 1.0.0 · running");
  await expect(banks.last()).toContainText("Bank B: 1.1.0 · running");
  await expect(page.getByTestId("dark-time")).toContainText("emulated timing");
});

// --- P07a (H1): the blind window of a BMC restart, recorded runs E37 (plain restart) and E38 (prepared) --------------------
const E37 = "20261026T140139-e37-bmc-restart-classic", E38 = "20261026T140757-e38-bmc-restart-prepared";
test("blind-window panel on a single prepared run: temperature curve, watchdog alarm, labelled as a model", async ({ page }) => {
  await page.goto(B + "#/run/replay/" + E38);
  const p = page.getByTestId("blind-window-panel");
  await expect(p).toContainText("model rack, not real hardware");
  await expect(p).toContainText("ALARM: the BMC has been silent for");
  await expect(p).toContainText("host work kept");
  await expect(p.getByTestId("thermal-chart")).toContainText("Model of ours, not real hardware");
  await expect(p).toContainText("fan behaviour during a real BMC reset is unverified");
});

test("blind window screen: classic and prepared restart side by side from their own recorded curves", async ({ page }) => {
  await page.goto(B + "#/blind/" + E37 + "/" + E38);
  await expect(page.getByTestId("emulated-banner")).toBeVisible();
  const left = page.getByTestId("blind-col-classic"), right = page.getByTestId("blind-col-prepared");
  await expect(left.getByTestId("thermal-chart")).toContainText("host work LOST");
  await expect(right.getByTestId("thermal-chart")).toContainText("host work kept");
  await expect(left.getByTestId("blind-outcome")).toContainText("host work LOST");
  await expect(right.getByTestId("blind-outcome")).toContainText("host work kept");
  await expect(page.locator("body")).toContainText("fan behaviour during a real BMC reset is unverified");
});

// --- P08: the Rack screen, recorded runs E25 (failover) and E26 (surge capping) ------------------------------------------
const E25R = "20261027T233330-e25-bmc-failover", E26R = "20261027T170125-e26-surge-capping";
test("rack screen: failover steps from the recorded run and the power curve, both labelled emulated/model", async ({ page }) => {
  await page.goto(B + "#/rack/" + E25R + "/" + E26R);
  await expect(page.getByTestId("emulated-banner")).toBeVisible();
  const fo = page.getByTestId("rack-failover"), pw = page.getByTestId("rack-power");
  await expect(fo).toContainText(E25R);
  await expect(fo).toContainText("in charge after");
  await expect(fo).toContainText("leak-critical");
  await expect(pw).toContainText(E26R);
  await expect(pw.getByTestId("power-chart")).toBeVisible();
  await expect(page.locator("body")).toContainText("power is a model");
});

test("rack screen: a missing run is said plainly, not faked", async ({ page }) => {
  await page.goto(B + "#/rack/no-such-run/no-such-run");
  await expect(page.getByTestId("rack-failover-missing")).toBeVisible();
  await expect(page.getByTestId("rack-power-missing")).toBeVisible();
});

test("Stage A screens replay saved runs and say what they are", async ({ page }) => {
  for (const [h, id] of [["#/peer", "peer-run"], ["#/tpm", "tpm-run"], ["#/release", "release-run"]]) {
    await page.goto(B + h);
    await expect(page.getByTestId(id)).toContainText("replay of a saved run");
    await expect(page.getByTestId(id)).toContainText("PASSED");
  }
  await page.goto(B + "#/rack");
  await expect(page.getByTestId("rack-restart")).toContainText("e24b");
  await page.goto(B + "#/blind");
  await expect(page.getByTestId("blind-resume")).toContainText("e31e");
});

test("soak, footprint and CVE boxes show the saved evidence, failures included, or say 'not measured yet'", async ({ page }) => {
  await page.goto(B + "#/soak");
  const api = await (await page.request.get(B + "api/soak")).json();
  for (const [k, id] of [["soak", "soak-box"], ["footprint", "footprint-box"], ["vex", "vex-box"]] as const) {
    if (api[k]) await expect(page.getByTestId(id + "-empty")).toHaveCount(0);
    else await expect(page.getByTestId(id + "-empty")).toContainText("Not measured yet");
  }
  if (api.soak) await expect(page.getByTestId("soak-box")).toContainText("FAILED");   // the recorded 24 h result says its growth check failed; the screen must not hide that
});

test("what it took counts files; impact is arithmetic on typed numbers", async ({ page }) => {
  await page.goto(B + "#/what-it-took");
  await expect(page.getByTestId("fact-blocks")).not.toHaveText("–");
  await page.goto(B + "#/impact");
  await page.getByTestId("imp-racks").fill("10");
  await page.getByTestId("imp-incidents").fill("2");
  await page.getByTestId("imp-hours").fill("5");
  await page.getByTestId("imp-share").fill("50");
  await expect(page.getByTestId("imp-result")).toContainText("50 downtime hours");
});

test("break-it lists real saved runs; data contract flags a broken event", async ({ page }) => {
  await page.goto(B + "#/break-it");
  await page.getByTestId("breakit-picker").getByLabel("Search stories").fill("e39b-standby-first-update");
  await page.getByTestId("breakit-story-e39b-standby-first-update").click();
  await expect(page.getByTestId("breakit-runs")).toContainText("passed");
  await page.goto(B + "#/data");
  await page.getByTestId("dc-text").fill('{"seq":1}');
  await expect(page.getByTestId("dc-result")).toContainText("problem");
  await page.getByTestId("dc-load").click();
  await expect(page.getByTestId("dc-result")).toContainText("Ready to play");
});

test("presenter mode steps with the keyboard and says it is a replay", async ({ page }) => {
  await page.goto(B + "#/present/hello-fixture");
  await expect(page.getByTestId("present")).toContainText("REPLAY OF A SAVED RUN");
  const first = await page.getByTestId("present-title").textContent();
  await page.keyboard.press("ArrowRight");
  await expect(page.getByTestId("present")).toContainText("step 2 of");
  expect(first).toBeTruthy();
});

test("composer palette search narrows the block list", async ({ page }) => {
  await page.goto(B + "#/composer");
  await expect(page.locator("[data-testid^=add-]").first()).toBeVisible();
  const all = await page.locator("[data-testid^=add-]").count();
  await page.getByTestId("palette-search").fill("tpm");
  await expect(page.getByTestId("add-trust/tpm-key-check")).toBeVisible();
  const some = await page.locator("[data-testid^=add-]").count();
  expect(some).toBeGreaterThan(0); expect(some).toBeLessThan(all);
});

// --- P09 deviations 29 and 32: the P09 flagships and two E39b runs, replayed from saved bundles (tests/fixture-runs copies of evidence/P09/final) ---
test("P09 flagship bad night replays: cut cable, forged part refused, leak graded, hold set, tamper caught", async ({ page }) => {
  await page.goto(B + "#/run/replay/20261030T003001-bad-night-in-the-rack");
  await expect(page.getByTestId("mode-badge")).toHaveText("REPLAY");
  await expect(page.getByTestId("stream-state")).toBeVisible({ timeout: 60_000 });
  const hops = page.getByTestId("hops");
  for (const t of ["Cable cut: serial-a", "BMC verdict on 1_9: REJECTED", "Coordinator graded it 2: isolate-and-power-off", "Hold set: leak-critical", "Coordinator: firmware.activate is DEFER", "LEDGER TAMPERING FOUND at entry 1"])
    await expect(hops).toContainText(t);
  await expect(page.getByTestId("grade-card").first()).toContainText("2 · critical");
});

test("P09 flagship update under fire replays: deferred during the leak, allowed after the release, device trusted, ledger verified", async ({ page }) => {
  await page.goto(B + "#/run/replay/20261030T004635-flagship-update-under-fire");
  await expect(page.getByTestId("stream-state")).toBeVisible({ timeout: 60_000 });
  const hops = page.getByTestId("hops");
  for (const t of ["Hold set: leak-critical", "Coordinator: firmware.activate is DEFER", "Hold released: leak-critical", "Coordinator: firmware.activate is ALLOW", "BMC verdict on 1_9: TRUSTED", "Ledger verified"])
    await expect(hops).toContainText(t);
  const text = await hops.textContent();
  expect(text!.indexOf("firmware.activate is DEFER")).toBeLessThan(text!.indexOf("firmware.activate is ALLOW"));   // refused first, allowed after the release
});

test("P09 flagship rack day replays: pair formed, surge capped, takeover within 20 s with the hold kept", async ({ page }) => {
  await page.goto(B + "#/run/replay/20261030T010134-flagship-rack-day");
  await expect(page.getByTestId("stream-state")).toBeVisible({ timeout: 60_000 });
  const hops = page.getByTestId("hops");
  for (const t of ["Surge: the rack suddenly wants 130 % of its power budget", "BMC 2 warned after 6.0 s and is in charge after 17.9 s", "On BMC 2 the open holds are: leak-critical", "BMC 2 answered the leak report in 0.69 s"])
    await expect(hops).toContainText(t);
});

test("peer screen shows the saved E39b runs side by side, each number from its own trace", async ({ page }) => {
  await page.goto(B + "#/peer");
  const box = page.getByTestId("peer-runs-compare");
  await expect(page.getByTestId("peer-run-row")).toHaveCount(2);
  await expect(box).toContainText("20261029T234423-e39b-standby-first-update");
  await expect(box).toContainText("20261029T234939-e39b-standby-first-update");
  await expect(page.getByTestId("peer-run-row").nth(0)).toContainText("17.8 s");
  await expect(page.getByTestId("peer-run-row").nth(1)).toContainText("18.0 s");
  await expect(page.getByTestId("peer-run-row").nth(1)).toContainText("89.6 s");
});
