// preview.mjs — turntable stills of a character GLB in headless Chromium (Three.js), for QC.
// node tools/humans3d/preview.mjs char.glb out.png
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
import { createRequire } from 'node:module'; import { fileURLToPath } from 'node:url';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
const { chromium } = createRequire(import.meta.url)('playwright');
const [glb, out] = process.argv.slice(2);
const html = `<html><body style="margin:0;background:#e8e4dc"><script type="importmap">{"imports":{"three":"/node_modules/three/build/three.module.js","three/addons/":"/node_modules/three/examples/jsm/"}}</script>
<script type="module">
import * as THREE from 'three'; import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
const W = 1800, H = 900, r = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); r.setSize(W, H); document.body.appendChild(r.domElement);
r.outputColorSpace = THREE.SRGBColorSpace; r.toneMapping = THREE.ACESFilmicToneMapping; r.shadowMap.enabled = true;
const sc = new THREE.Scene(); sc.background = new THREE.Color('#e8e4dc');
sc.add(new THREE.HemisphereLight('#fff6ea', '#8a7a6a', 1.2)); const key = new THREE.DirectionalLight('#fff1dc', 2.6); key.position.set(2, 3, 3); sc.add(key);
const rim = new THREE.DirectionalLight('#ffc68a', 2.5); rim.position.set(-3, 2, -2); sc.add(rim);
const g = await new GLTFLoader().loadAsync('/glb');
const views = [0, 0.6, Math.PI / 2, Math.PI];
const cams = views.map(() => new THREE.PerspectiveCamera(22, (W / 5) / H, 0.1, 50));
window.info = { meshes: [], morph: [] }; g.scene.traverse(o => { if (o.isMesh) { info.meshes.push(o.name); if (o.morphTargetDictionary) info.morph = Object.keys(o.morphTargetDictionary); } });
r.setScissorTest(true);
const box = new THREE.Box3().setFromObject(g.scene); const h = box.max.y - box.min.y; info.h = h;
sc.add(g.scene);
views.forEach((a, i) => { g.scene.rotation.y = a; const c = cams[i]; c.position.set(0, box.min.y + h * 0.55, h * 2.9); c.lookAt(0, box.min.y + h * 0.5, 0); r.setViewport(i * W / 5, 0, W / 5, H); r.setScissor(i * W / 5, 0, W / 5, H); r.render(sc, c); });
// close-up of the face
g.scene.rotation.y = 0.35; const fc = new THREE.PerspectiveCamera(22, (W / 5) / H, 0.05, 50); fc.position.set(0, box.min.y + h * 0.92, 0.85); fc.lookAt(0, box.min.y + h * 0.92, 0);
r.setViewport(4 * W / 5, 0, W / 5, H); r.setScissor(4 * W / 5, 0, W / 5, H); r.render(sc, fc);
window.DONE = true;
</script></body></html>`;
const srv = http.createServer((q, s) => { const u = q.url.split('?')[0]; if (u === '/') { s.end(html); return; } const p = u === '/glb' ? glb : path.join(ROOT, u); if (!fs.existsSync(p)) { s.writeHead(404); return s.end(); } s.writeHead(200, { 'Content-Type': p.endsWith('.js') ? 'text/javascript' : 'application/octet-stream' }); fs.createReadStream(p).pipe(s); }).listen(0);
const b = await chromium.launch({ executablePath: process.env.PW_CHROMIUM, args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const pg = await b.newPage({ viewport: { width: 1800, height: 900 } }); pg.on('pageerror', e => console.log('ERR', e.message)); pg.on('console', m => console.log('[page]', m.text()));
await pg.goto(`http://localhost:${srv.address().port}/`); await pg.waitForFunction('window.DONE', null, { timeout: 120000 });
console.log(JSON.stringify(await pg.evaluate('window.info')));
await pg.screenshot({ path: out }); await b.close(); srv.close();
