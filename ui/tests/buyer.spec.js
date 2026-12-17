import { test, expect } from "@playwright/test";
test("overview and catalogue", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByText("366,421")).toBeVisible();
  await page.screenshot({ path: "../.lab/overview.png", fullPage: true });
  await page.getByText("Explore catalogue").click();
  await expect(page.getByText("150 products")).toBeVisible();
  await page.getByLabel("Category", { exact: true }).selectOption("footwear");
  await expect(page.getByText("24 products")).toBeVisible();
  await page.getByText("Next", { exact: true }).click();
  await expect(page.getByText("Page 2 of 2")).toBeVisible();
});
test("keyboard search and source parity", async ({ page }) => {
  await page.goto("/");
  await page.getByText("366,421").waitFor();
  await page.keyboard.press("Control+k");
  await page.keyboard.type("0LNJNANY");
  await page.keyboard.press("Enter");
  await expect(page.locator("tbody tr")).toHaveCount(8);
  await expect(page.locator("tbody tr").first()).toContainText("357.13");
  await page.setViewportSize({ width: 375, height: 812 });
  await expect(page.getByText("Eight-week demand")).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(
    375,
  );
  await page.screenshot({ path: "../.lab/forecast.png", fullPage: true });
});
