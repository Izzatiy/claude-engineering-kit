#!/usr/bin/env node
// Usage: node screenshot.mjs <url> [outDir]
// Captures mobile/tablet/desktop screenshots and browser console errors.
// Uses the preinstalled Playwright in Claude Code cloud VMs; falls back to
// PLAYWRIGHT_CHROMIUM_PATH or /opt/pw-browsers/chromium if set/present.
import { createRequire } from 'node:module';
import { existsSync, mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const require = createRequire(import.meta.url);
const url = process.argv[2];
const outDir = process.argv[3] || '.cek-screenshots';
if (!url || !/^https?:\/\//.test(url)) {
  console.error('usage: screenshot.mjs <http(s)://url> [outDir]');
  process.exit(2);
}

let playwright;
try {
  playwright = require('playwright');
} catch {
  console.error('playwright is not available in this environment; skipping visual verification');
  process.exit(3);
}

const launchOpts = {};
const altPath = process.env.PLAYWRIGHT_CHROMIUM_PATH;
if (altPath && existsSync(altPath)) launchOpts.executablePath = altPath;

const viewports = [
  { name: 'mobile', width: 390, height: 844 },
  { name: 'tablet', width: 768, height: 1024 },
  { name: 'desktop', width: 1440, height: 900 },
];

mkdirSync(outDir, { recursive: true });
const browser = await playwright.chromium.launch(launchOpts);
const consoleLines = [];
try {
  for (const vp of viewports) {
    const page = await browser.newPage({ viewport: { width: vp.width, height: vp.height } });
    page.on('console', (m) => {
      if (['error', 'warning'].includes(m.type())) consoleLines.push(`[${vp.name}] ${m.type()}: ${m.text()}`);
    });
    page.on('pageerror', (e) => consoleLines.push(`[${vp.name}] pageerror: ${e.message}`));
    await page.goto(url, { waitUntil: 'networkidle', timeout: 30000 });
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth);
    if (overflow) consoleLines.push(`[${vp.name}] layout: horizontal overflow detected`);
    await page.screenshot({ path: join(outDir, `${vp.name}.png`), fullPage: true });
    await page.close();
  }
} finally {
  await browser.close();
}
writeFileSync(join(outDir, 'console.txt'), consoleLines.join('\n') + '\n');
console.log(`screenshots written to ${outDir} (${viewports.map((v) => v.name).join(', ')}); console issues: ${consoleLines.length}`);
