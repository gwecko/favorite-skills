// Contact sheet: a numbered grid of images in one PNG, to look at many screenshots in one read.
// usage: node sheet.mjs <out.png> <columns> <img> [<img> ...]
import { chromium } from 'playwright-core';
import { pathToFileURL } from 'node:url';
import { resolve } from 'node:path';
import { writeFileSync } from 'node:fs';
import { chromePath } from './chrome.mjs';

const [out, cols, ...imgs] = process.argv.slice(2);
const cells = imgs.map((f, i) => `<figure><img src="${pathToFileURL(resolve(f))}"><figcaption>${i + 1} · ${f.split('/').pop()}</figcaption></figure>`).join('');
const html = `<style>body{margin:0;background:#111;font:14px system-ui;color:#eee}
main{display:grid;grid-template-columns:repeat(${cols},1fr);gap:6px;padding:6px;width:${cols * 420}px}
figure{margin:0}img{width:100%;aspect-ratio:16/10;object-fit:contain;object-position:top;background:#222;display:block}
figcaption{padding:3px 4px}</style><main>${cells}</main>`;
const b = await chromium.launch({ executablePath: chromePath() });
const p = await b.newPage({ viewport: { width: cols * 420 + 12, height: 400 } });
// A file:// page may load file:// images; a setContent page (about:blank) may not.
const tmp = resolve(out + '.html'); writeFileSync(tmp, html);
await p.goto(pathToFileURL(tmp).href, { waitUntil: 'load' });
await p.screenshot({ path: out, fullPage: true });
await b.close();
console.log('wrote', out);
