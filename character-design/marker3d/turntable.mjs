// Render a 4 s looping turntable of the 3D cast to out/marker3d_turntable.mp4
import { createRequire } from 'module'; const { chromium } = createRequire(import.meta.url)('playwright');
import http from 'http'; import fs from 'fs'; import path from 'path'; import { execSync } from 'child_process';
const here = path.dirname(new URL(import.meta.url).pathname), root = path.resolve(here, '../..');
const types = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json' };
const srv = http.createServer((q, r) => { const f = path.join(root, decodeURIComponent(q.url.split('?')[0])); if (!f.startsWith(root) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': types[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); }).listen(0);
const b = await chromium.launch({ ...(process.env.PW_CHROMIUM ? { executablePath: process.env.PW_CHROMIUM } : {}), args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage({ viewport: { width: 1280, height: 720 } });
await p.goto(`http://127.0.0.1:${srv.address().port}/character-design/marker3d/turntable.html`); await p.waitForSelector('body[data-done]', { timeout: 120000 });
const tmp = fs.mkdtempSync('/tmp/tt'); const N = 96;
for (let i = 0; i < N; i++) { await p.evaluate(t => window.frame(t), i / N); await p.locator('canvas').screenshot({ path: `${tmp}/f${String(i).padStart(3, '0')}.png` }); }
await b.close(); srv.close();
const out = path.join(here, '../out/marker3d_turntable.mp4');
execSync(`ffmpeg -y -loglevel error -framerate 24 -i ${tmp}/f%03d.png -vf "scale=1920:1080:flags=lanczos" -c:v libx264 -pix_fmt yuv420p -crf 20 ${out}`);
fs.rmSync(tmp, { recursive: true }); console.log('wrote', out);
