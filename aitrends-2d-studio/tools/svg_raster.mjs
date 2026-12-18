// svg_raster.mjs — rasterise a list of SVG documents to transparent PNGs with headless Chromium.
// node tools/svg_raster.mjs jobs.json [parallel]   (jobs: [{ svg, w, h, out }])
import fs from 'node:fs';
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const jobs = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')), par = +(process.argv[3] || 4);
const browser = await chromium.launch(process.env.PW_CHROMIUM ? { executablePath: process.env.PW_CHROMIUM } : {});
let next = 0, done = 0;
async function worker() {
  const page = await browser.newPage({ viewport: { width: 1600, height: 1600 } });
  while (next < jobs.length) {
    const j = jobs[next++];
    await page.setViewportSize({ width: j.w, height: j.h });
    await page.setContent(`<html><body style="margin:0;background:transparent">${j.svg}</body></html>`);
    await page.screenshot({ path: j.out, omitBackground: true, clip: { x: 0, y: 0, width: j.w, height: j.h } });
    if (++done % 100 === 0) console.log(`  ${done}/${jobs.length}`);
  }
  await page.close();
}
await Promise.all(Array.from({ length: par }, worker));
await browser.close();
