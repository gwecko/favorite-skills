// Checks a built tour before publishing.
// usage: node preview.mjs <dist/tour.html> <out dir> [play <scene-id>]
//   Default: renders every scene at rest (1300 wide), the first scene at phone width (390),
//   and a contact sheet of all scenes (<out>/sheet.png). Reports page errors.
//   play <id>: clicks Play on that scene, waits 9 s, and prints the clock, caption and button
//   state, to prove the audio plays and the builds follow it.
import { chromium } from 'playwright-core';
import { writeFileSync, readFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { chromePath } from './chrome.mjs';

const [page, out, mode, playId] = process.argv.slice(2);
// The Artifact host wraps the page in a doctype skeleton; do the same so the preview is not in quirks mode.
const wrapped = resolve(dirname(page), '_preview.html');
writeFileSync(wrapped, '<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
  + '<style>body{margin:0}img{max-width:100%}[hidden]{display:none!important}</style></head><body>' + readFileSync(page, 'utf8') + '</body></html>');
const ids = [...readFileSync(page, 'utf8').matchAll(/class="scene[^"]*"[^>]*data-id="([^"]+)"/g)].map(m => m[1]);
const b = await chromium.launch({ executablePath: chromePath(), args: ['--autoplay-policy=no-user-gesture-required'] });
const open = async (w, hash) => {
  const p = await b.newPage({ viewport: { width: w, height: 900 } });
  p.on('pageerror', e => console.log('PAGE ERROR', hash, e.message));
  await p.goto('file://' + wrapped + '#' + hash); await p.waitForTimeout(1500);
  return p;
};

if (mode === 'play') {
  const p = await open(1300, playId || ids[0]);
  await p.click('#start'); await p.waitForTimeout(9000);
  console.log(await p.evaluate(() => ({ button: document.getElementById('play').textContent,
    clock: document.getElementById('clock').textContent, caption: document.getElementById('subs').textContent })));
  await p.screenshot({ path: `${out}/playing.png` });
} else {
  const shots = [];
  for (const id of ids) {
    const p = await open(1300, id);
    await p.screenshot({ path: `${out}/${id}.png`, clip: { x: 0, y: 60, width: 1300, height: 760 } });
    shots.push(`${out}/${id}.png`); await p.close();
  }
  const p = await open(390, ids[0]);
  await p.screenshot({ path: `${out}/phone.png`, fullPage: true });
  const cells = shots.map(f => `<img src="file://${resolve(f)}">`).join('');
  const s = await b.newPage({ viewport: { width: 1640, height: 400 } });
  // A file:// page may load file:// images; a setContent page (about:blank) may not.
  writeFileSync(`${out}/sheet.html`, `<style>body{margin:0;background:#000}main{display:grid;grid-template-columns:repeat(4,1fr);gap:4px;width:1640px}img{width:100%;display:block}</style><main>${cells}</main>`);
  await s.goto('file://' + resolve(`${out}/sheet.html`), { waitUntil: 'load' });
  await s.screenshot({ path: `${out}/sheet.png`, fullPage: true });
  console.log(`rendered ${ids.length} scenes; look at ${out}/sheet.png and ${out}/phone.png`);
}
await b.close();
