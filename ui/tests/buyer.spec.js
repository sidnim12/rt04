import { test, expect } from "@playwright/test";
test("local startup", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("main")).toContainText("online");
});
