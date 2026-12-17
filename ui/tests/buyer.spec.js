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
test("planner, exports and evidence", async ({ page }) => {
  await page.goto("/#product/SKU-0LNJNANY/plan");
  await expect(page.locator(".quantity")).toHaveText("2,739 units", {
    timeout: 15000,
  });
  await page.getByRole("button", { name: "3:1" }).click();
  await expect(page.locator(".quantity")).toHaveText("3,759 units");
  await expect(
    page.getByText("3,759 allocated of 3,759 planned units"),
  ).toBeVisible();
  const pending = page.waitForEvent("download");
  await page.getByText("Export plan CSV").click();
  const text = await (await pending).createReadStream();
  let csv = "";
  for await (const chunk of text) csv += chunk;
  expect(csv).toContain('"3","1","3759","3759"');
  await page.getByLabel("Override units").fill("3000");
  await page.getByText("Calculate", { exact: true }).click();
  await expect(
    page.getByText("3,000 allocated of 3,000 planned units"),
  ).toBeVisible();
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
  await page.getByText("Portfolio planner", { exact: true }).first().click();
  await page.getByLabel("Portfolio category").selectOption("footwear");
  await expect(page.locator("tbody tr")).toHaveCount(24);
  await page.getByText("Select none").click();
  await expect(
    page.getByText("Select products to calculate a plan."),
  ).toBeVisible();
});
test("validation only for manual and CSV inputs", async ({ page }) => {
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
  await expect(page.getByText("0.702213", { exact: true })).toBeVisible();
  await page.getByLabel("Evaluation cohort").selectOption("2026-01-05");
  await expect(
    page.locator(".highlight").getByText("0.695627", { exact: true }),
  ).toBeVisible();
  await page.getByRole("link", { name: "Data & methodology" }).click();
  await page.getByText("Recheck snapshot").click();
  await expect(page.getByText(/Source revision/)).toBeVisible();
});
