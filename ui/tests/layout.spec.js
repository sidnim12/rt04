import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";

const product = "product/SKU-0LNJNANY";
const pages = [
  "overview",
  "catalogue",
  product,
  product + "/plan",
  product + "/drivers",
  product + "/matches",
  "review",
  "portfolio",
  "input",
  "insights",
  "sources",
];

test("responsive routes, zero double sidebar scroll, and wcag accessibility", async ({
  page,
}) => {
  test.setTimeout(240000);
  const errors = [];
  page.on("pageerror", (e) => errors.push(e.message));
  page.on("console", (msg) => {
    if (msg.type() === "error") errors.push(msg.text());
  });
  await page.goto("/");

  for (const width of [1440, 1280, 1024, 768, 390]) {
    const height = width === 1280 ? 800 : width === 390 ? 844 : 900;
    await page.setViewportSize({ width, height });
    for (const path of pages) {
      await page.goto("/#" + path);
      const selectors = [
        "Plan your next product launch",
        "Earliest launch",
        "Weekly demand · national units",
        "Cost assumptions",
        "What influenced the forecast?",
        "Historical comparables",
        "What to challenge before committing stock",
        "Select none",
        "Validate product",
        "Historical model comparison",
        "From launch to forecast",
      ];
      if (path === "catalogue")
        await page.getByLabel("Filter catalogue").waitFor();
      else
        await page
          .locator("main")
          .getByText(selectors[pages.indexOf(path)], { exact: true })
          .first()
          .waitFor({ timeout: 12000 });
      await page.evaluate(() => document.fonts.ready);
      if (path.endsWith("plan")) await page.locator(".quantity").waitFor();
      if (path === "portfolio") await page.locator("tbody").waitFor();
      if (path === "insights") await page.locator("select").waitFor();
      if (path === "input") await page.getByText("Validate product").waitFor();
      if (path.endsWith("matches"))
        await page.getByText("Historical comparables").waitFor();

      await page.screenshot({
        path: "../.lab/" + width + "-" + path.replaceAll("/", "-") + ".png",
      });

      const metrics = await page.evaluate(() => {
        const aside = document.querySelector("aside");
        return {
          sw: document.documentElement.scrollWidth,
          asideOverflow: aside
            ? aside.scrollHeight > aside.clientHeight + 1
            : false,
        };
      });
      if (metrics.sw > width) errors.push([width, path, "h-overflow", metrics.sw]);
      if (width >= 1024 && metrics.asideOverflow)
        errors.push([width, path, "aside-v-scroll"]);

      if (width === 1440 || width === 390) {
        const audit = await new AxeBuilder({ page })
          .withTags(["wcag2a", "wcag2aa", "wcag21aa", "wcag21a"])
          .analyze();
        for (const issue of audit.violations)
          errors.push([
            width,
            path,
            issue.id,
            issue.nodes[0].target,
            issue.nodes[0].failureSummary,
          ]);
      }
    }
  }
  expect([...new Set(errors.map((x) => JSON.stringify(x)))]).toEqual([]);
});

test("network retry and stale policy response", async ({ page }) => {
  await page.route(
    "**/api/workspace",
    (route) =>
      route.fulfill({
        status: 503,
        json: { detail: "Temporarily unavailable" },
      }),
    { times: 1 },
  );
  await page.goto("/#" + product + "/plan");
  await page.getByText("Retry").click();
  await expect(page.locator(".quantity")).toHaveText("2,368 units");
  await page.route("**/api/plan", async (route) => {
    const response = await route.fetch();
    if (route.request().postDataJSON().shortage === 3)
      await new Promise((resolve) => setTimeout(resolve, 600));
    await route.fulfill({ response });
  });
  await page.getByRole("button", { name: "3:1" }).click();
  await page.getByRole("button", { name: "1:3" }).click();
  await expect(page.locator(".quantity")).toHaveText("1,903 units");
  await page.waitForTimeout(750);
  await expect(page.locator(".quantity")).toHaveText("1,903 units");
});
