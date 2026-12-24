import AxeBuilder from "@axe-core/playwright";
import { expect, test } from "@playwright/test";

const ROUTES = ["/", "/dashboard/", "/map/", "/skills/", "/review/", "/settings/", "/fx-lab/", "/quests/derivatives-and-gradients/", "/quests/linear-algebra/", "/quests/probability-and-statistics/", "/quests/gradient-descent/", "/quests/ml-fundamentals/", "/quests/numpy-and-vectorization/", "/quests/pandas-and-data-cleaning/", "/quests/sql-and-postgres/", "/quests/data-leakage-and-splits/", "/quests/backpropagation/", "/quests/neural-networks/", "/quests/optimizers/", "/quests/attention-and-transformers/", "/quests/python-basics/", "/quests/python-functions-and-modules/", "/quests/python-oop-and-errors/", "/quests/generators-and-iterators/", "/quests/async-and-concurrency/", "/quests/data-structures-and-algorithms/", "/quests/http-and-rest/", "/quests/git-and-github/", "/quests/linux-and-cli/", "/games/gradient-hiker/", "/games/loss-mountains/"];
const THEMES = ["light", "dark"] as const;

for (const theme of THEMES) {
  for (const route of ROUTES) {
    test(`axe: ${route} in ${theme} theme has no WCAG A/AA violations`, async ({ page }) => {
      await page.emulateMedia({ colorScheme: theme });
      await page.goto(route);
      await page.waitForLoadState("networkidle");
      const results = await new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"]).analyze();
      const summary = results.violations.map((v) => `${v.id}: ${v.nodes.map((n) => n.target.join(" ")).slice(0, 3).join(" | ")}`);
      expect(summary).toEqual([]);
    });
  }
}

test("every page has one h1, a main landmark and a skip link", async ({ page }) => {
  test.setTimeout(240_000); // one page load per route
  for (const route of ROUTES) {
    await page.goto(route);
    await expect(page.locator("h1"), route).toHaveCount(1);
    await expect(page.locator("main"), route).toHaveCount(1);
    await expect(page.locator("a[href^='#']").first(), route).toBeAttached();
  }
});
