// bench.spec.ts — the cloud bench status page and its graceful states (P10). Every state is driven by intercepting /api/health or /api/run,
// so no cloud machine is needed. "online" uses the real local server.
import { expect, test, type Page } from "@playwright/test";
const B = "http://127.0.0.1:8798/";

const state = (p: Page) => p.getByTestId("live-status");
const health = (p: Page, handler: Parameters<Page["route"]>[1]) => p.route("**/api/health", handler);

test("online: path lit green, run door shown", async ({ page }) => {
  await page.goto(B + "#/live");
  await expect(state(page)).toHaveAttribute("data-state", "online");
  for (const id of ["browser", "net", "api", "runner", "bmc"]) await expect(page.getByTestId(`live-part-${id}`)).toHaveAttribute("data-lit", "ok");
  await expect(page.getByTestId("live-run-door")).toBeVisible();
  await expect(page.getByTestId("live-detail")).toContainText("ok in");
});

test("sleeping: connection fails -> plain message, replay link works, no crash", async ({ page }) => {
  const errors: string[] = []; page.on("pageerror", (e) => errors.push(String(e)));
  await health(page, (r) => r.abort("connectionrefused"));
  await page.goto(B + "#/live");
  await expect(state(page)).toHaveAttribute("data-state", "sleeping");
  await expect(state(page)).toContainText("sleeping");
  await expect(page.getByTestId("live-part-net")).toHaveAttribute("data-lit", "bad");
  await expect(page.getByTestId("live-part-bmc")).toHaveAttribute("data-lit", "off");
  await expect(page.getByTestId("live-run-door")).toHaveCount(0);
  await page.getByTestId("live-replay-link").click();
  await expect(page.getByTestId("story-list")).toBeVisible();
  expect(errors).toEqual([]);
});

test("timeout: no answer within the limit counts as sleeping, with the reason", async ({ page }) => {
  await health(page, async (r) => { await new Promise((x) => setTimeout(x, 4000)); await r.abort().catch(() => {}); });
  await page.addInitScript(() => localStorage.setItem("sentinel.bench_timeout_ms", "800"));
  await page.goto(B + "#/live");
  await expect(state(page)).toHaveAttribute("data-state", "sleeping", { timeout: 6000 });
  await expect(page.getByTestId("live-detail")).toContainText("no answer within");
});

test("booting: web server up but console not ready (503)", async ({ page }) => {
  await health(page, (r) => r.fulfill({ status: 503, body: "upstream not ready" }));
  await page.goto(B + "#/live");
  await expect(state(page)).toHaveAttribute("data-state", "booting");
  await expect(state(page)).toContainText("waking up");
});

test("error: wrong answer shapes are shown as errors, not crashes", async ({ page }) => {
  await health(page, (r) => r.fulfill({ status: 200, contentType: "text/html", body: "<html>captive portal</html>" }));
  await page.goto(B + "#/live");
  await expect(state(page)).toHaveAttribute("data-state", "error");
  await page.unroute("**/api/health");
  await health(page, (r) => r.fulfill({ status: 500, body: "boom" }));
  await page.getByTestId("live-recheck").click();
  await expect(page.getByTestId("live-detail")).toContainText("HTTP 500");
});

test("recovery: asleep first, awake after 'Check again'", async ({ page }) => {
  await health(page, (r) => r.abort("connectionrefused"));
  await page.goto(B + "#/live");
  await expect(state(page)).toHaveAttribute("data-state", "sleeping");
  await page.unroute("**/api/health");
  await page.getByTestId("live-recheck").click();
  await expect(state(page)).toHaveAttribute("data-state", "online");
});

for (const [code, text] of [[401, "Login needed"], [403, "Read-only account"], [409, "Another run is in progress"], [500, "The bench had an error"], [429, "Too many wrong tries"]] as const) {
  test(`starting a run answered ${code} -> "${text}"`, async ({ page }) => {
    await page.route("**/api/run", (r) => r.fulfill({ status: code, body: "denied" }));
    await page.goto(B + "#/live");
    await expect(page.getByTestId("live-run-btn")).toBeEnabled();
    await page.getByTestId("live-run-btn").click();
    await expect(page.getByTestId("live-run-error")).toContainText(text);
  });
}

test("starting a run when the connection drops -> 'Lost contact'", async ({ page }) => {
  await page.route("**/api/run", (r) => r.abort("connectionreset"));
  await page.goto(B + "#/live");
  await page.getByTestId("live-run-btn").click();
  await expect(page.getByTestId("live-run-error")).toContainText("Lost contact with the bench");
});

test("busy bench: run button says so", async ({ page }) => {
  await health(page, (r) => r.fulfill({ status: 200, contentType: "application/json", body: JSON.stringify({ ok: true, emulated: true, bench: "online", service: "sentinel-console", busy: true, up_s: 5, image: null, git: null }) }));
  await page.goto(B + "#/live");
  await expect(page.getByTestId("live-run-btn")).toBeDisabled();
  await expect(page.getByTestId("live-run-btn")).toContainText("busy");
});

// ---- the live run player: the path strip follows what really happened (WebSocket is mocked with events from a saved fixture run)
import { readFileSync } from "node:fs";
const FIX = "tests/fixture-runs/20261020T153210-e27-ledger-tamper/trace.jsonl";
const fixtureEvents = () => readFileSync(FIX, "utf8").trim().split("\n").slice(0, 6).map((l) => JSON.parse(l));

test("live run strip: accepted -> running -> finished, all four boxes lit", async ({ page }) => {
  await page.routeWebSocket(/\/ws\/run\//, (ws) => {
    for (const e of fixtureEvents()) ws.send(JSON.stringify({ type: "event", event: e }));
    setTimeout(() => ws.send(JSON.stringify({ type: "done", error: null })), 300);
  });
  await page.goto(B + "#/run/live/mock-live-1");
  await expect(page.getByTestId("mode-badge")).toHaveText("LIVE");
  await expect(page.getByTestId("transport-strip")).toBeVisible();
  await expect(page.getByTestId("transport-runner")).toHaveAttribute("data-phase", "ok");
  for (const id of ["browser", "cloud", "bmc"]) await expect(page.getByTestId(`transport-${id}`)).toHaveAttribute("data-phase", "ok");
});

test("live run strip: connection lost mid-run is shown as lost, not as running forever", async ({ page }) => {
  await page.routeWebSocket(/\/ws\/run\//, (ws) => {
    for (const e of fixtureEvents().slice(0, 3)) ws.send(JSON.stringify({ type: "event", event: e }));
    setTimeout(() => ws.close(), 300);
  });
  await page.goto(B + "#/run/live/mock-live-2");
  await expect(page.getByTestId("stream-error")).toContainText("connection lost");
  await expect(page.getByTestId("transport-runner")).toHaveAttribute("data-phase", "bad");
  await expect(page.getByTestId("transport-runner")).toContainText("Contact lost");
});

test("live run strip: no answer at all (bench asleep) shows the cloud box red", async ({ page }) => {
  await page.routeWebSocket(/\/ws\/run\//, (ws) => { ws.close(); });
  await page.goto(B + "#/run/live/mock-live-3");
  await expect(page.getByTestId("transport-cloud")).toHaveAttribute("data-phase", "bad");
});

test("replay does not show the live path strip", async ({ page }) => {
  await page.goto(B + "#/run/replay/hello-fixture");
  await expect(page.getByTestId("hop").first()).toBeVisible();
  await expect(page.getByTestId("transport-strip")).toHaveCount(0);
});
