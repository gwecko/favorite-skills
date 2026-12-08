// Screenshots pages of a running app at 1440x900, 1.5x, as JPEGs, optionally after signing in.
// usage: OUT=<dir> node capture.mjs [--login <url> <email>] name=url [name=url ...]
//   The password comes from $CAPTURE_PASSWORD (a local test account's, never a real one).
//   A url of "." screenshots wherever the page is (e.g. right after login); WAIT=<ms> per shot (default 5000).
//   A url with only a #hash change gets a fresh page, so single-page dashboards switch tabs.
// Prints each page's final URL and its same-site links, to find the next pages to capture.
import { chromium } from 'playwright-core';
import { chromePath } from './chrome.mjs';

const args = process.argv.slice(2);
const OUT = process.env.OUT || '.';
const WAIT = +(process.env.WAIT || 5000);
const b = await chromium.launch({ executablePath: chromePath() });
const ctx = await b.newContext({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1.5 });
let p = await ctx.newPage();

if (args[0] === '--login') {
  const [, url, email] = args.splice(0, 3);
  await p.goto(url, { waitUntil: 'networkidle', timeout: 120000 });
  await p.fill('input[type=email], input[name=email], input[placeholder*="mail" i]', email);
  await p.fill('input[type=password]', process.env.CAPTURE_PASSWORD || '');
  await p.click('button[type=submit]');
  await p.waitForTimeout(8000);
  console.log('signed in ->', p.url());
}

for (const s of args) {
  const i = s.indexOf('='); const name = s.slice(0, i); const url = s.slice(i + 1);
  if (url !== '.') {
    if (url.includes('#')) { await p.close(); p = await ctx.newPage(); }
    await p.goto(url, { waitUntil: 'networkidle', timeout: 120000 }).catch(e => console.log('goto', e.message.split('\n')[0]));
  }
  await p.waitForTimeout(WAIT);
  await p.screenshot({ path: `${OUT}/${name}.jpg`, type: 'jpeg', quality: 85 });
  const links = await p.evaluate(() => [...new Set([...document.querySelectorAll('a[href^="/"]')]
    .map(a => a.getAttribute('href') + ' ' + a.innerText.trim().slice(0, 25)))].slice(0, 40).join(' | '));
  console.log('==', name, p.url(), '\n  ', links);
}
await b.close();
