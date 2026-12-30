# Browser-based visual verification

Use when a dev server can run in this environment. Use the browser tooling the project or session already has; do not add any.

1. Start the dev server in the background (e.g. `npm run dev -- --host 127.0.0.1 --port 5173` or `php artisan serve --port 8000`) and wait until the port answers.
2. Take screenshots at three widths (390, 768 and 1440 px) into `.cek-screenshots/` with Playwright or the available browser tool, and collect the browser console errors.
3. Open the PNGs with the Read tool and check: overflow/horizontal scroll, alignment, spacing consistency, contrast, truncation, focus rings (optionally tab through), empty/loading/error states (trigger them via query params, mocks or test data when possible).
4. Delete `.cek-screenshots/` afterwards or make sure it is gitignored. Never commit screenshots unless asked.

Visual regression: if the project already uses Playwright `toHaveScreenshot()` or Storybook/Chromatic, run that instead and update baselines only when the change is intended.

If no browser or server is available, say so explicitly in the report: "not visually verified".
