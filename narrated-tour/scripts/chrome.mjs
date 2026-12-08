// Finds a Chromium for playwright-core: $CHROME, else the newest one Playwright has downloaded.
import { existsSync, readdirSync } from 'node:fs';
import { homedir } from 'node:os';

export function chromePath() {
  if (process.env.CHROME) return process.env.CHROME;
  const cache = `${homedir()}/Library/Caches/ms-playwright`;
  const dirs = existsSync(cache) ? readdirSync(cache).filter(d => /^chromium-\d+$/.test(d)).sort().reverse() : [];
  for (const d of dirs) {
    for (const p of [
      `${cache}/${d}/chrome-mac-arm64/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing`,
      `${cache}/${d}/chrome-mac-arm64/Chromium.app/Contents/MacOS/Chromium`,
      `${cache}/${d}/chrome-mac/Chromium.app/Contents/MacOS/Chromium`,
    ]) if (existsSync(p)) return p;
  }
  throw new Error('no Chromium found: run `npx playwright install chromium` or set CHROME');
}
