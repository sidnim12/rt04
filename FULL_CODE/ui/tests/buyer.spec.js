import { test, expect } from "@playwright/test";
import { readFile } from "node:fs/promises";

test("overview and catalogue", async ({ page }) => {
  await page.goto("/#overview");
  await expect(page.getByText("Plan your next product launch")).toBeVisible();
  await expect(page.getByText("344,346")).toBeVisible();
  await page.screenshot({ path: "../.lab/overview.png", fullPage: true });
  await page.getByText("Explore catalogue").click();
  await expect(page.getByText("150 products")).toBeVisible();
  await page.getByLabel("Category", { exact: true }).selectOption("footwear");
  await expect(page.getByText("24 products")).toBeVisible();
  await page.getByText("Next", { exact: true }).click();
  await expect(page.getByText("Page 2 of 2")).toBeVisible();

  // Clicking a product and hitting browser back preserves active catalogue filter.
  await page.locator("tbody tr a").first().click();
  await expect(
    page.getByRole("heading", { name: "Weekly sales" }),
  ).toBeVisible();
  await page.goBack();
  await expect(page.getByText("24 products")).toBeVisible();
});

test("keyboard search, decision workspace, switcher, and source parity", async ({
  page,
}) => {
  await page.goto("/#overview");
  await page.getByText("344,346").waitFor();
  await page.keyboard.press("Control+k");
  const search = page.getByRole("textbox", { name: "Search products" });
  await expect(search).toBeFocused();
  await search.fill("0LNJNANY");
  await expect(
    page.getByRole("listbox", { name: "Search matches" }),
  ).toContainText("Kavyora");
  await search.press("Enter");
  await page.getByText("Week-by-week numbers and calendar").click();
  await expect(page.locator("tbody tr")).toHaveCount(8);
  await expect(
    page.locator("tbody tr").first().getByRole("cell").nth(3),
  ).toHaveText("292");
  await expect(
    page.getByRole("table").getByText("Independence Day", { exact: false }),
  ).toBeVisible();

  // Inline quick cost ratio update on forecast workspace
  await page.getByRole("button", { name: "3:1" }).click();
  await expect(page.locator(".heroStat")).toHaveText("3,374 units");
  await expect(page.getByRole("button", { name: "3:1" })).toHaveAttribute(
    "aria-pressed",
    "true",
  );

  // Product switcher switches cleanly to an unseen-attribute SKU
  await page.getByRole("button", { name: /Switch product/ }).click();
  await page.getByLabel("Filter products to switch").fill("SKU-9QX8XKYN");
  await page.locator(".switcherList a").first().click();
  await expect(
    page.getByText("Unseen material or colour").first(),
  ).toBeVisible();

  await page.setViewportSize({ width: 375, height: 812 });
  await expect(
    page.getByRole("heading", { name: "Weekly sales" }),
  ).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(
    375,
  );
  await page.screenshot({ path: "../.lab/forecast.png", fullPage: true });
});

test("planner preserves last valid state on edit, exports, and evidence", async ({
  page,
}) => {
  await page.goto("/#product/SKU-0LNJNANY/plan");
  await expect(page.locator(".quantity")).toHaveText("2,516 units", {
    timeout: 15000,
  });
  await page.getByRole("button", { name: "3:1" }).click();
  await expect(page.locator(".quantity")).toHaveText("3,374 units");
  await expect(
    page.getByText("3,374 allocated of 3,374 planned units"),
  ).toBeVisible();
  const pending = page.waitForEvent("download");
  await page.getByText("Export plan CSV").click();
  const text = await (await pending).createReadStream();
  let csv = "";
  for await (const chunk of text) csv += chunk;
  expect(csv).toContain('"3","1","3374","3374"');

  // Editing override keeps last valid recommendation visible until Calculate
  await page.getByLabel("Override units").fill("3000");
  await expect(page.getByText(/showing last calculated plan/)).toBeVisible();
  await expect(page.locator(".quantity")).toHaveText("3,374 units");
  await page.getByText("Calculate", { exact: true }).click();
  await expect(
    page.getByText("3,000 allocated of 3,000 planned units"),
  ).toBeVisible();
  await expect(page.getByText(/Manual override active/)).toBeVisible();
  await expect(page.locator("tr.highlight")).toContainText("3,000");
  await page.getByLabel("Shortage cost").fill("0");
  await expect(page.getByRole("alert")).toBeVisible();
  await page.getByText("Model drivers").click();
  await page.getByLabel("Driver week").selectOption("1");
  await expect(page.getByText("CatBoost · 50% weight")).toBeVisible();
  await page.locator("main").getByText("Comparables", { exact: true }).click();
  await expect(page.locator("select option")).toHaveCount(12);
});

test("review persists without reranking and portfolio limits scope", async ({
  page,
}) => {
  await page.goto("/#review");
  await expect(page.getByLabel("Buyer note")).toHaveCount(10);
  await page.getByLabel("Buyer note").first().fill("Check campaign");
  await page.getByLabel("Reviewed").first().check();
  await page.reload();
  await expect(page.getByLabel("Buyer note").first()).toHaveValue(
    "Check campaign",
  );
  await page.getByRole("button", { name: "Open menu" }).click();
  await page.getByRole("link", { name: "7 · Order plan, all 150" }).click();
  await page.getByLabel("Portfolio category").selectOption("footwear");
  await expect(page.getByText("1–12 of 24 products")).toBeVisible();
  await expect(page.locator("tbody tr")).toHaveCount(12);
  await page.getByRole("button", { name: "Next page" }).click();
  await expect(page.getByText("13–24 of 24 products")).toBeVisible();
  const downloaded = page.waitForEvent("download");
  await page.getByRole("button", { name: "Export plan CSV" }).click();
  const csv = await readFile(await (await downloaded).path(), "utf8");
  expect(csv.trim().split(/\r?\n/)).toHaveLength(25);
  await page.getByText("Select none").click();
  await expect(
    page.getByText("Select products to calculate a plan."),
  ).toBeVisible();
});

test("validates manual and CSV inputs and forecasts a new product", async ({ page }) => {
  await page.goto("/#input");
  const fields = {
    sku_id: "NEW-1",
    sku_name: "Test",
    category: "apparel",
    sub_category: "kurtas",
    colour: "Green",
    material: "Cotton",
    price_inr: "450",
    price_band: "mid",
    brand_tier: "national_brand",
    launch_date: "2026-07-06",
    launch_month: "7",
    marketing_spend_flag: "1",
  };
  for (const [name, value] of Object.entries(fields)) {
    const f = page.locator("[name=" + name + "]");
    if ((await f.evaluate((el) => el.tagName)) === "SELECT")
      await f.selectOption(value);
    else await f.fill(value);
  }
  await page.getByText("Validate product").click();
  await expect(page.getByText("1 of 1 valid")).toBeVisible();
  await page.getByRole("button", {name:"Generate candidate forecast"}).click();
  await expect(page.getByRole("heading", {name:/NEW-1 · Buy/})).toBeVisible({ timeout: 30000 });
  const exported = page.waitForEvent("download");
  await page.getByRole("button", {name:"Export forecast CSV"}).click();
  const report = await readFile(await (await exported).path(),"utf8");
  expect(report.trim().split(/\r?\n/)).toHaveLength(9);
  const row = Object.values(fields).join(",");
  await page.getByLabel("Upload CSV").setInputFiles({
    name: "launch.csv",
    mimeType: "text/csv",
    buffer: Buffer.from([Object.keys(fields).join(","), row, row].join("\n")),
  });
  await expect(page.getByText("1 of 2 valid")).toBeVisible();
  await expect(page.getByText(/Duplicate SKU/)).toBeVisible();
});

test("audit cohort switch and status", async ({ page }) => {
  await page.goto("/#insights");
  await expect(page.getByText("0.712390", { exact: true })).toBeVisible();
  await page.getByLabel("Evaluation cohort").selectOption("2026-01-05");
  await expect(
    page.locator(".highlight").getByText("0.6974", { exact: true }),
  ).toBeVisible();
  await page.getByRole("button", { name: "Open menu" }).click();
  await page.getByRole("link", { name: "9 · Data & method" }).click();
  await page.getByText("Recheck snapshot").click();
  await expect(page.getByText(/rechecked and verified/)).toBeVisible();
});


