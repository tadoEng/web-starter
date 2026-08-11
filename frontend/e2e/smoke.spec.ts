import { test, expect } from '@playwright/test';

/**
 * Browser smoke — makes the browser path contractual, not every pixel.
 *
 * Deliberately NOT visual regression. Pinning screenshots on day one makes every intentional
 * design change a failing test, and the team learns to ignore the suite. Individual stable
 * screens can graduate to toHaveScreenshot() later.
 *
 * READ THIS BEFORE EDITING THE API TEST:
 * `page.request` is Playwright's APIRequestContext. It shares cookies with the browser
 * context but it does NOT execute inside the page, so it performs no preflight and can never
 * fail on CORS. A test written with it proves only that Playwright's HTTP client can reach
 * the API — which is not the property we need. The real property is "JavaScript on the
 * frontend origin can call the API origin", so the request below runs via page.evaluate().
 */

const API_ORIGIN = process.env.PLAYWRIGHT_API_URL ?? 'http://localhost:8000';

test('app loads with no fatal console error', async ({ page }) => {
  const errors: string[] = [];
  page.on('console', (m) => m.type() === 'error' && errors.push(m.text()));
  page.on('pageerror', (e) => errors.push(e.message));

  await page.goto('/');
  await expect(page.locator('body')).toBeVisible();
  expect(errors, `console errors: ${errors.join(' | ')}`).toHaveLength(0);
});

test('page JS can call the API cross-origin (real CORS check)', async ({ page }) => {
  await page.goto('/');

  // Runs in the page, on the frontend origin, against the absolute API origin — so a missing
  // or wrong Access-Control-Allow-Origin makes fetch() reject and this test fail.
  const result = await page.evaluate(async (origin) => {
    try {
      const r = await fetch(`${origin}/healthz`, { headers: { 'X-Smoke': '1' } });
      return { ok: r.ok, status: r.status, error: null as string | null };
    } catch (e) {
      // A CORS failure surfaces here as an opaque TypeError.
      return { ok: false, status: 0, error: String(e) };
    }
  }, API_ORIGIN);

  expect(
    result.ok,
    `page-origin fetch to ${API_ORIGIN} failed (likely CORS): ${result.error ?? result.status}`,
  ).toBe(true);
});

test('main representative page renders its content', async ({ page }) => {
  await page.goto('/');
  // Query by role — keeps the accessibility floor honest for free.
  await expect(page.getByRole('main')).toBeVisible();
  await expect(page.getByRole('heading', { level: 1 })).toBeVisible();
});

test('no horizontal overflow at the mobile floor', async ({ page }) => {
  await page.goto('/');
  const overflows = await page.evaluate(
    () => document.documentElement.scrollWidth > document.documentElement.clientWidth + 1,
  );
  expect(overflows, 'page scrolls horizontally').toBe(false);
});
