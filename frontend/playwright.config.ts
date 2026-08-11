import { defineConfig, devices } from '@playwright/test';

/**
 * Browser smoke, not visual regression. See e2e/smoke.spec.ts.
 *
 * TWO ORIGINS ON PURPOSE. The frontend runs on :5173 and the API on :8000, so the browser
 * makes a genuinely cross-origin request and the smoke test can actually fail on CORS. If you
 * collapse these behind a Vite proxy, the CORS test becomes decorative — it will pass locally
 * while production is broken.
 */
const FRONTEND = process.env.PLAYWRIGHT_BASE_URL ?? 'http://localhost:5173';
const API = process.env.PLAYWRIGHT_API_URL ?? 'http://localhost:8000';

export default defineConfig({
  testDir: './e2e',
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 1 : 0,
  reporter: process.env.CI ? 'github' : 'list',

  use: {
    baseURL: FRONTEND,
    trace: 'on-first-retry',
    screenshot: 'only-on-failure',
  },

  projects: [
    { name: 'desktop', use: { ...devices['Desktop Chrome'] } },

    // The mobile floor is a gate: AGENTS.md rule 7 requires every screen to work at 375px
    // with no horizontal page scroll.
    //
    // Chromium-based on purpose. `devices['iPhone 13']` sets defaultBrowserType: 'webkit',
    // so it needs a WebKit download — while verify.sh and CI install chromium only, and the
    // gate would simply fail to run on a fresh machine. The property under test is the
    // 375px layout, not a specific handset's engine, so we pin the viewport instead.
    {
      name: 'mobile',
      use: { ...devices['Pixel 7'], viewport: { width: 375, height: 812 } },
    },
  ],

  webServer: [
    {
      // Absolute API URL, NOT a proxy path — the frontend must make a real cross-origin call.
      command: 'npm run dev',
      url: FRONTEND,
      reuseExistingServer: !process.env.CI,
      timeout: 120_000,
      env: { VITE_API_BASE_URL: API },
    },
    {
      // `uv run`, not bare python: uv sync installs into backend/.venv, so a plain
      // `python -m uvicorn` finds no uvicorn in CI and the API origin never starts.
      command: 'uv run uvicorn app.main:app --port 8000',
      cwd: '../backend',
      url: `${API}/healthz`,
      reuseExistingServer: !process.env.CI,
      timeout: 120_000,
      env: {
        ENVIRONMENT: 'local',
        // The origin under test. Removing it must make the CORS smoke test fail — that is
        // the tamper check that proves the test owns the property.
        CORS_ORIGINS: FRONTEND,
      },
    },
  ],
});
