// Render out/sheet_*.svg to PNG: node render.mjs [scale]
import { createRequire } from 'module'; const { chromium } = createRequire(import.meta.url)('playwright');
import fs from 'fs'; import path from 'path';
const dir = path.join(path.dirname(new URL(import.meta.url).pathname), 'out');
const scale = Number(process.argv[2] || 2);
const b = await chromium.launch(process.env.PW_CHROMIUM ? { executablePath: process.env.PW_CHROMIUM } : {}); const p = await b.newPage({ viewport: { width: 1600, height: 900 }, deviceScaleFactor: scale });
const only = process.argv[3];
for (const f of fs.readdirSync(dir).filter(f => f.endsWith('.svg') && (!only || f.includes(only)))) {
  await p.setContent(`<html><body style="margin:0">${fs.readFileSync(path.join(dir, f), 'utf8')}</body></html>`);
  await p.screenshot({ path: path.join(dir, f.replace('.svg', '.png')) }); console.log('png', f);
}
await b.close();
