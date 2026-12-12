# Browser-based visual verification

Use when a dev server can run in this environment. Claude Code cloud VMs ship Chromium and Playwright (`require('playwright')` works; do not run `playwright install`).

1. Start the dev server in the background (e.g. `npm run dev -- --host 127.0.0.1 --port 5173` or `php artisan serve --port 8000`) and wait until the port answers.
2. Take screenshots at three widths:
   ```bash
   node "${CLAUDE_PLUGIN_ROOT}/skills/ui-ux/scripts/screenshot.mjs" http://127.0.0.1:5173/path ./.cek-screenshots
   ```
   Output: `mobile.png` (390 px), `tablet.png` (768 px), `desktop.png` (1440 px), plus `console.txt` with browser console errors.
3. Open the PNGs with the Read tool and check: overflow/horizontal scroll, alignment, spacing consistency, contrast, truncation, focus rings (optionally tab through), empty/loading/error states (trigger them via query params, mocks or test data when possible).
4. Delete `.cek-screenshots/` afterwards or make sure it is gitignored. Never commit screenshots unless asked.

Visual regression: if the project already uses Playwright `toHaveScreenshot()` or Storybook/Chromatic, run that instead and update baselines only when the change is intended.

If no browser or server is available, say so explicitly in the report: "not visually verified".
