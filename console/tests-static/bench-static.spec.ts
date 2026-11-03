// The replay-only site has no cloud bench address unless VITE_BENCH_URL was set at build time: it must say so and still offer the replays.
import { expect, test } from "@playwright/test";
test("static site without a bench address: 'unconfigured', replay link works", async ({ page }) => {
  await page.goto("http://127.0.0.1:8797/#/live");
  await expect(page.getByTestId("live-status")).toHaveAttribute("data-state", "unconfigured");
  await expect(page.getByTestId("live-run-door")).toHaveCount(0);
  await page.getByTestId("live-replay-link").click();
  await expect(page.getByTestId("story-list")).toBeVisible();
});
