// faces.mjs — QC sheet of every expression on one character's 3D face (uses engine/human3d.js's X table).
// node tools/humans3d/faces.mjs char.glb out.png
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
import { createRequire } from 'node:module'; import { fileURLToPath } from 'node:url';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
const { chromium } = createRequire(import.meta.url)('playwright');
const [glb, out] = process.argv.slice(2);
const src = fs.readFileSync(path.join(ROOT, 'engine/human3d.js'), 'utf8');
const grab = (name) => { const i = src.indexOf(`const ${name} = {`); let d = 0, j = src.indexOf('{', i); for (let k = j; k < src.length; k++) { if (src[k] === '{') d++; else if (src[k] === '}' && --d === 0) return src.slice(j, k + 1); } };
const GAINS = src.match(/const GAIN = .*;/)[0], X = grab('X'), FACE = src.slice(src.indexOf('function faceWeights'), src.indexOf('// end faceWeights'));
const html = `<html><body style="margin:0;background:#e8e4dc"><script type="importmap">{"imports":{"three":"/node_modules/three/build/three.module.js","three/addons/":"/node_modules/three/examples/jsm/"}}</script>
<script type="module">
import * as THREE from 'three'; import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
const X = ${X}; const XMAP = {}; ${GAINS}
${FACE}
const names = ['neutral', ...Object.keys(X).filter(k => k !== 'neutral'), 'talk', 'blink'];
const C = 6, Wc = 300, Hc = 340, rows = Math.ceil(names.length / C), W = C * Wc, H = rows * Hc;
const r = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); r.setSize(W, H); document.body.appendChild(r.domElement);
r.outputColorSpace = THREE.SRGBColorSpace; r.toneMapping = THREE.NeutralToneMapping;
const sc = new THREE.Scene(); sc.background = new THREE.Color('#e8e4dc');
sc.add(new THREE.HemisphereLight('#fff6ea', '#8a7a6a', 1.3)); const key = new THREE.DirectionalLight('#fff1dc', 2.4); key.position.set(1.5, 2, 3); sc.add(key);
const rim = new THREE.DirectionalLight('#ffc68a', 2.0); rim.position.set(-3, 2, -2); sc.add(rim);
const g = await new GLTFLoader().loadAsync('/glb'); sc.add(g.scene); const ONLY = '${process.env.ONLY || ''}'; if (ONLY) g.scene.traverse(o => { if (o.isMesh && !o.name.startsWith(ONLY)) o.visible = false; });
const morphs = []; let head; g.scene.traverse(o => { if (o.morphTargetDictionary) morphs.push(o); if (o.isBone && o.name === 'head') head = o; });
g.scene.updateMatrixWorld(true); const hp = new THREE.Vector3(); head.getWorldPosition(hp);
g.scene.rotation.y = ${process.env.ROT ?? (process.env.ZOOM ? 0 : 0.3)}; const cam = new THREE.PerspectiveCamera(20, Wc / Hc, 0.05, 50); const Z = ${process.env.ZOOM || 1}; cam.position.set(${process.env.CX || 0}, hp.y + 0.1 - (Z > 1 ? .12 : 0), 0.95 / Z); cam.lookAt(${process.env.CX || 0}, hp.y + 0.09 - (Z > 1 ? .14 : 0), 0);
r.setScissorTest(true);
names.forEach((n, i) => {
  const w = faceWeights({ expr: n === 'talk' || n === 'blink' ? 'neutral' : n, talk: n === 'talk' ? 1 : 0, blink: n === 'blink' });
  for (const m of morphs) { const inf = m.morphTargetInfluences, d = m.morphTargetDictionary; inf.fill(0); for (const [k, v] of Object.entries(w)) if (d[k] != null) inf[d[k]] = v; }
  const x = (i % C) * Wc, y = H - (Math.floor(i / C) + 1) * Hc; r.setViewport(x, y, Wc, Hc); r.setScissor(x, y, Wc, Hc); r.render(sc, cam);
});
window.names = names; window.DONE = true;
</script></body></html>`;
const srv = http.createServer((q, s) => { const u = q.url.split('?')[0]; if (u === '/') { s.end(html); return; } const p = u === '/glb' ? glb : path.join(ROOT, u); if (!fs.existsSync(p)) { s.writeHead(404); return s.end(); } s.writeHead(200, { 'Content-Type': p.endsWith('.js') ? 'text/javascript' : 'application/octet-stream' }); fs.createReadStream(p).pipe(s); }).listen(0);
const b = await chromium.launch({ executablePath: process.env.PW_CHROMIUM, args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const pg = await b.newPage({ viewport: { width: 1800, height: 1100 } }); pg.on('pageerror', e => console.log('ERR', e.message));
await pg.goto(`http://localhost:${srv.address().port}/`); await pg.waitForFunction('window.DONE', null, { timeout: 120000 });
console.log((await pg.evaluate('window.names')).join(' | '));
await (await pg.$('canvas')).screenshot({ path: out }); await b.close(); srv.close();
