import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";

test("home features the five verified review products and opens their live forecasts", async ({ page, request }) => {
  const response = await request.get("/api/workspace");
  expect(response.ok()).toBeTruthy();
  const { products } = await response.json();
  const ranked = products.filter((p) => p.rank).sort((a, b) => a.rank - b.rank).slice(0, 5);

  await page.goto("/");
  await expect(page.getByRole("heading", { level: 1 })).toContainText("Know what could sell");
  const links = page.locator(".demoLink");
  await expect(links).toHaveCount(5);
  for (const [index, product] of ranked.entries()) {
    await expect(links.nth(index)).toHaveAttribute("href", "#product/" + product.sku_id);
  }
  await expect(page.locator(".previewChart svg").first()).toBeVisible();
  await links.first().click();
  await expect(page.getByText("Weekly demand · national units")).toBeVisible();
  await expect(page.locator("tbody tr")).toHaveCount(8);
});

test("mobile About, safeguards and theme persistence", async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 812 });
  await page.emulateMedia({ colorScheme: "light", reducedMotion: "reduce" });
  await page.goto("/");
  await page.getByRole("button", { name: "Menu", exact: true }).click();
  await page.getByRole("link", { name: "About", exact: true }).click();
  await expect(page.getByRole("heading", { name: "About LaunchIQ" })).toBeVisible();
  await expect(page.locator("blockquote")).toBeVisible();
  await expect(page.getByRole("link", { name: "View the GitHub repository" })).toHaveAttribute("href", "https://github.com/sidnim12/rt04");
  await page.getByRole("button", { name: "Use dark theme" }).click();
  await page.reload();
  await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
  await page.getByRole("button", { name: "Menu", exact: true }).click();
  await page.getByRole("navigation", { name: "Site navigation" }).getByRole("link", { name: "Buyer trust" }).click();
  await expect(page.getByText(/78.77%/)).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(375);
  const result = await new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag21aa"]).analyze();
  expect(result.violations).toEqual([]);
});

test("supplier check compares a feasible quantity without replacing the plan", async ({ page }) => {
  await page.goto("/#product/SKU-0LNJNANY/plan");
  await expect(page.locator(".quantity")).toHaveText("2,368 units");
  await page.getByText("Check your budget and supplier terms", { exact: true }).click();
  await page.getByLabel("Available budget").fill("2000");
  await page.getByLabel("Supplier cost per unit").fill("10");
  await page.getByLabel("Units per pack").fill("12");
  await page.getByLabel("Minimum order").fill("25");
  const table = page.getByRole("region", { name: "Budget and supplier comparison" });
  await expect(table.getByRole("row", { name: /Closest order that fits/ })).toContainText("192");
  await expect(table.getByRole("row", { name: /Closest order that fits/ })).toContainText("1,920.00");
  await expect(page.locator(".quantity")).toHaveText("2,368 units");
  await page.getByLabel("Available budget").fill("350");
  await expect(page.getByText(/No positive order fits/)).toBeVisible();
  await expect(table.getByRole("row", { name: /Defer the order/ })).toBeVisible();
});
