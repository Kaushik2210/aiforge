import { expect, test } from "@playwright/test";

const tile = (page: import("@playwright/test").Page) => page.locator(".bento-tile").first();

test("a card tilts toward the mouse and settles back when the mouse leaves", async ({ page }) => {
  await page.setViewportSize({ width: 1280, height: 900 });
  await page.goto("/");
  await expect(page.locator("html")).toHaveAttribute("data-pointer-fx", "on");
  await tile(page).scrollIntoViewIfNeeded();
  // wait for the card's scroll-in entrance to finish: it animates the same transform
  await expect.poll(async () => tile(page).evaluate((el) => getComputedStyle(el).transform), { timeout: 8000 }).toBe("none");
  const box = (await tile(page).boundingBox())!;
  await page.mouse.move(box.x + box.width * 0.9, box.y + box.height * 0.2);
  await page.mouse.move(box.x + box.width * 0.85, box.y + box.height * 0.25);
  await expect.poll(async () => tile(page).evaluate((el) => (el as HTMLElement).style.transform)).toContain("rotateY");
  await page.mouse.move(5, 5);
  await expect.poll(async () => tile(page).evaluate((el) => (el as HTMLElement).style.transform)).toBe("");
});

test("the main button leans toward the mouse", async ({ page }) => {
  await page.setViewportSize({ width: 1280, height: 900 });
  await page.goto("/");
  const cta = page.locator("[data-magnetic]").first();
  // wait for the hero's entrance to finish: it animates the button's transform too
  await expect.poll(async () => cta.evaluate((el) => getComputedStyle(el.closest(".hero-in") ?? el).transform), { timeout: 8000 }).toBe("none");
  const box = (await cta.boundingBox())!;
  // inside the pill: its rounded ends mean the very corner is not part of the button
  await page.mouse.move(box.x + box.width * 0.78, box.y + box.height * 0.3);
  await page.mouse.move(box.x + box.width * 0.8, box.y + box.height * 0.32);
  await expect.poll(async () => cta.evaluate((el) => (el as HTMLElement).style.transform)).toContain("translate(");
});

test("with reduced motion nothing tilts or leans", async ({ browser }) => {
  const context = await browser.newContext({ reducedMotion: "reduce" });
  const page = await context.newPage();
  await page.setViewportSize({ width: 1280, height: 900 });
  await page.goto("/");
  await expect(page.locator("html")).not.toHaveAttribute("data-pointer-fx", "on");
  await tile(page).scrollIntoViewIfNeeded();
  const box = (await tile(page).boundingBox())!;
  await page.mouse.move(box.x + box.width * 0.9, box.y + box.height * 0.2);
  await page.waitForTimeout(300);
  expect(await tile(page).evaluate((el) => (el as HTMLElement).style.transform)).toBe("");
  await context.close();
});

test("Focus mode also switches the pointer effects off", async ({ page }) => {
  await page.addInitScript(() => localStorage.setItem("aiforge-focus", "on"));
  await page.goto("/");
  await expect(page.locator("html")).not.toHaveAttribute("data-pointer-fx", "on");
});

test("the headline animates letter by letter and ends as plain text with the same words", async ({ page }) => {
  await page.goto("/");
  const h1 = page.getByRole("heading", { level: 1 });
  await expect(h1).toHaveText("Level up into an AI engineer");
  // after the intro the split is undone: no leftover per-letter wrappers
  await expect.poll(async () => h1.evaluate((el) => el.children.length), { timeout: 8000 }).toBe(0);
  await expect(h1).toHaveText("Level up into an AI engineer");
});
