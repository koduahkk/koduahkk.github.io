// engine/human3d.js — rigged 3D humans (GLB from tools/humans3d/) drawn into the 2D shots.
// Same call shape as rig2d's drawFigure / bigFace / headPos and driven by the same stick POSES: the profile-view
// pose becomes a real 3D pose (forward = the character's forward), and the body turns three-quarters toward `facing`.
// Each figure is rendered with Three.js into a shared WebGL canvas, then copied into the 2D canvas at that point in
// the draw order, so props, bubbles and sets layer exactly as they did with stick figures.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { E, S, clamp, rgb } from './core.js';
import { POSES } from './rig2d.js';
import { view } from './view3d.js';

const BASE = '/project/build/humans3d';
let MAN = null; const CH = {};
try { const r = await fetch(`${BASE}/manifest.json`, { cache: 'no-store' }); if (r.ok) MAN = await r.json(); } catch { /* not built */ }
export const has3D = (id) => !!(MAN && id && MAN.chars[id] && CH[id]);

// ---------- loading
const loader = new GLTFLoader();
const nm = (s) => s.replace(/[.\s:/[\]]/g, '');   // GLTFLoader's node-name sanitising
if (MAN) await Promise.all(Object.keys(MAN.chars).map(async (id) => {
  try {
    const g = await loader.loadAsync(`${BASE}/${id}.glb`);
    const root = g.scene, bones = {}, morphs = [];
    root.traverse((o) => {
      if (o.isBone) bones[o.name] = o;
      if (o.isMesh) {
        o.frustumCulled = false;
        if (o.morphTargetDictionary) morphs.push(o);
        const m = o.material; if (m && m.map) m.map.anisotropy = 4;
        if (m && /hair|lash/.test(m.name)) { m.side = THREE.DoubleSide; }
        if (m && m.name === 'body') { m.roughness = 1; }  // the texture holds the real roughness
      }
    });
    const rest = {}; for (const [k, b] of Object.entries(bones)) rest[k] = b.quaternion.clone();
    root.updateWorldMatrix(true, true); const box = new THREE.Box3().setFromObject(root);
    const toeY = (sd) => { const t = bones[nm(`toe1-1.${sd}`)] || bones[nm(`foot.${sd}`)]; const v = new THREE.Vector3(); t.getWorldPosition(v); return v.y; };
    CH[id] = { root, bones, morphs, rest, height: box.max.y - box.min.y, sole: Math.min(toeY('L'), toeY('R')) - box.min.y, spec: MAN.chars[id] };
  } catch (e) { console.log('human3d load ERROR', id, e.message); }
}));

// ---------- one renderer + scene shared by every figure
let R = null, glc = null; const scene = new THREE.Scene(), cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0.01, 100);
const hemi = new THREE.HemisphereLight('#fff8ee', '#9c8f84', 1.35), key = new THREE.DirectionalLight('#fff3e2', 2.1), fill = new THREE.DirectionalLight('#dfe8ff', 0.5), rimL = new THREE.DirectionalLight('#ffc68a', 2.4);
scene.add(hemi, key, fill, rimL, key.target, rimL.target, fill.target);
function renderer() {
  if (R && glc.width === Math.round(E.W * E.PX) && glc.height === Math.round(E.H * E.PX)) return R;
  glc = glc || document.createElement('canvas'); glc.width = Math.round(E.W * E.PX); glc.height = Math.round(E.H * E.PX);
  R = R || new THREE.WebGLRenderer({ canvas: glc, antialias: true, alpha: true, preserveDrawingBuffer: true, premultipliedAlpha: true });
  R.setPixelRatio(1); R.setSize(glc.width, glc.height, false); R.setClearColor(0x000000, 0);
  R.outputColorSpace = THREE.SRGBColorSpace; R.toneMapping = THREE.NeutralToneMapping; R.toneMappingExposure = 1.05;
  return R;
}

// ---------- expressions: face-muscle morph mixes (names from the stick rig + the shot code's extras)
const X = {
  neutral: {},
  joy: { 'mouth-corner-puller': .9, 'mouth-elevation': .35, 'mouth-open': .22, 'mouth-parling': .5, 'eye-left-slit': .18, 'eye-right-slit': .18, 'eyebrows-left-up': .2, 'eyebrows-right-up': .2 },
  smile: { 'mouth-corner-puller': .7, 'mouth-elevation': .2, 'eye-left-slit': .1, 'eye-right-slit': .1 },
  sad: { 'mouth-depression': .7, 'eyebrows-left-inner-up': .9, 'eyebrows-right-inner-up': .9, 'eye-left-slit': .25, 'eye-right-slit': .25, 'mouth-compression': .2 },
  angry: { 'eyebrows-left-down': 1, 'eyebrows-right-down': 1, 'mouth-compression': .6, 'nose-compression': .4, 'eye-left-slit': .2, 'eye-right-slit': .2, 'mouth-depression': .25 },
  afraid: { 'eyebrows-left-inner-up': 1, 'eyebrows-right-inner-up': 1, 'eyebrows-left-up': .4, 'eyebrows-right-up': .4, 'eye-left-opened-up': .7, 'eye-right-opened-up': .7, 'mouth-retraction': .6, 'mouth-open': .25, 'mouth-parling': .5 },
  surprised: { 'eyebrows-left-up': 1, 'eyebrows-right-up': 1, 'eye-left-opened-up': .8, 'eye-right-opened-up': .8, 'mouth-open': .6, 'mouth-parling': .6 },
  worried: { 'eyebrows-left-inner-up': .75, 'eyebrows-right-inner-up': .75, 'mouth-depression': .3, 'mouth-compression': .3 },
  smirk: { 'mouth-corner-puller': .45, 'eyebrows-left-up': .6, 'eye-right-slit': .3, 'mouth-compression': .2 },
};
const XMAP = { happy: 'joy', awe: 'surprised', shocked: 'surprised', scared: 'afraid', nervous: 'worried', uneasy: 'worried', sweaty: 'worried', confused: 'worried',
  determined: 'angry', down: 'sad', cry: 'sad', weep: 'sad', thinking: 'neutral', sleepy: 'neutral' };
const GAIN = 2.2, GAIN_CAP = 2, CAPS = { 'mouth-open': .85, 'mouth-parling': .7 };
function faceWeights(o) {
  const ex = X[XMAP[o.expr] || o.expr] || X.neutral, w = {}; for (const [k_, v_] of Object.entries(ex)) w[k_] = Math.min(CAPS[k_] ?? GAIN_CAP, v_ * GAIN);
  const closed = o.blink || ['cry', 'weep', 'sleepy'].includes(o.expr);
  if (closed) { w['eye-left-closure'] = 1; w['eye-right-closure'] = 1; w['eye-left-opened-up'] = 0; w['eye-right-opened-up'] = 0; }
  const talk = o.talk || 0;
  if (talk) { w['mouth-open'] = Math.max(w['mouth-open'] || 0, talk * .5); w['mouth-parling'] = Math.max(w['mouth-parling'] || 0, .5); }
  return w;
}
// end faceWeights
function face(c, o) {
  const w = faceWeights(o);
  for (const m of c.morphs) { const inf = m.morphTargetInfluences, d = m.morphTargetDictionary; inf.fill(0); for (const [k, v] of Object.entries(w)) if (d[k] != null) inf[d[k]] = v; }
}

// ---------- posing: aim each limb bone along the direction the stick pose gives it
const _v = new THREE.Vector3(), _a = new THREE.Vector3(), _b = new THREE.Vector3(), _q = new THREE.Quaternion(), _pq = new THREE.Quaternion(), _wq = new THREE.Quaternion();
function aim(bone, childBone, dirWorld) {
  bone.updateWorldMatrix(true, false); childBone.updateWorldMatrix(false, false);
  bone.getWorldPosition(_a); childBone.getWorldPosition(_b); _v.subVectors(_b, _a).normalize();
  _q.setFromUnitVectors(_v, dirWorld.clone().normalize());
  bone.getWorldQuaternion(_wq); bone.parent.getWorldQuaternion(_pq);
  bone.quaternion.copy(_pq.invert().multiply(_q.multiply(_wq)));
  bone.updateWorldMatrix(false, true);
}
function pose(c, o, yaw) {
  const B = c.bones, b = (n) => B[nm(n)] || B[n];
  for (const [k, q] of Object.entries(c.rest)) B[k].quaternion.copy(q);
  const p = o.pose || POSES.stand, f = o.facing ?? 1;
  c.root.rotation.set(view.pitch, yaw - view.orbit, 0); c.root.position.set(0, 0, 0); c.root.updateWorldMatrix(true, true);
  // stick profile (x forward, y down) -> character space (x = character's left, y up, z forward) -> world (yawed)
  const near = f > 0 ? 'R' : 'L', far = near === 'R' ? 'L' : 'R';
  const toW = (dx, dy, lat) => new THREE.Vector3(lat, -dy, dx).applyAxisAngle(new THREE.Vector3(0, 1, 0), yaw);
  const side = (s) => (s === 'L' ? 1 : -1);
  // spine: lean the chest toward the shoulder point, a little
  const lean = Math.atan2(p.sh[0] - p.hip[0], p.hip[1] - p.sh[1]);
  const sp = b('spine03'); if (sp) { sp.rotateX(clamp(lean * 0.6, -0.6, 0.6)); sp.updateWorldMatrix(false, true); }
  const nk = b('neck01'), hd = b('head');
  if (nk && hd) { const hdx = p.head[0] - p.sh[0], hdy = p.head[1] - p.sh[1]; nk.rotateX(clamp(Math.atan2(hdx, -hdy) * 0.7 - lean * 0.6, -0.7, 0.7)); nk.updateWorldMatrix(false, true); }
  // hips drop for crouch / sit / kneel: move the whole body down by the stick hip drop
  for (const [sd, F] of [[near, true], [far, false]]) {
    const e = F ? p.eF : p.eB, h = F ? p.hF : p.hB, k = F ? p.kF : p.kB, ft = F ? p.fF : p.fB, s = side(sd);
    const ua = b(`upperarm01.${sd}`), la = b(`lowerarm01.${sd}`), wr = b(`wrist.${sd}`);
    if (ua && la && wr) {
      // an arm reaching forward would point at the camera in a 3/4 view: swing it toward the screen plane instead
      const ext = clamp((h[0] - p.sh[0]) / 55, 0, 1), ay = yaw + (Math.sign(f || 1) * Math.PI / 2 - yaw) * 0.75 * ext;
      const toA = (dx, dy, lat) => new THREE.Vector3(lat, -dy, dx).applyAxisAngle(new THREE.Vector3(0, 1, 0), ay);
      aim(ua, la, toA(e[0] - p.sh[0], e[1] - p.sh[1], s * 9 * (1 - ext * .6)));
      aim(la, wr, toA(h[0] - e[0], h[1] - e[1], s * 3 * (1 - ext * .6)));
    }
    const ul = b(`upperleg01.${sd}`), ll = b(`lowerleg01.${sd}`), fo = b(`foot.${sd}`);
    if (ul && ll && fo) {
      aim(ul, ll, toW(k[0] - p.hip[0], k[1] - p.hip[1], s * 5));
      aim(ll, fo, toW(ft[0] - k[0], ft[1] - k[1], s * 1));
    }
    // relaxed fingers: a soft curl
    for (let i = 1; i <= 5; i++) for (let j = 1; j <= 3; j++) { const fb = b(`finger${i}-${j}.${sd}`); if (fb) fb.rotateX(i === 1 ? 0.1 : 0.25 + j * 0.08); }
  }
  // feet flat: after the legs, put the lowest point of the feet on the floor
  c.root.updateWorldMatrix(true, true);
  let minY = 1e9; for (const sd of ['L', 'R']) { const t = b(`toe1-1.${sd}`) || b(`foot.${sd}`); if (t) { t.getWorldPosition(_a); minY = Math.min(minY, _a.y); } }
  if (minY < 1e8) c.root.position.y -= minY - c.sole;   // world y = 0 is the floor (the feet point of the 2D call)
  c.root.updateWorldMatrix(true, true);
}

// ---------- draw one figure into the 2D context
const REF_H = 1.85;  // an adult is about as tall as a stick figure at the same s
function lights(o, rimColor) {
  const d = o.rim?.dir || [-0.8, -0.5], n = Math.hypot(d[0], d[1]) || 1;
  rimL.color.set(rimColor || o.rim?.color || '#ffc68a'); rimL.intensity = 2.6;
  rimL.position.set((d[0] / n) * 3, 2 - (d[1] / n) * 2, -4); rimL.target.position.set(0, 1, 0);
  key.position.set(-(d[0] / n) * 2.2 + 0.8, 3.2, 4); key.target.position.set(0, 1, 0);
  fill.position.set(-2, 1.5, 3); fill.target.position.set(0, 1, 0);
}
function blit(g, c, dev, bbox, alpha) {
  const r = renderer(), [x0, y0, x1, y1] = bbox.map(Math.round), w = Math.max(1, x1 - x0), h = Math.max(1, y1 - y0), H = glc.height;
  r.setScissorTest(true); r.setScissor(x0, H - y1, w, h); r.setViewport(0, 0, glc.width, glc.height); r.clear(true, true, true);
  scene.add(c.root); r.render(scene, cam); scene.remove(c.root);
  g.save(); g.setTransform(1, 0, 0, 1, 0, 0); if (alpha != null) g.globalAlpha *= alpha;
  g.drawImage(glc, x0, y0, w, h, x0, y0, w, h); g.restore();
}
function setCam(fx, fy, k) {   // world (metres) -> device pixels: feet at (fx, fy), k px per metre
  const W = glc.width, H = glc.height;
  cam.left = -fx / k; cam.right = (W - fx) / k; cam.top = fy / k; cam.bottom = -(H - fy) / k;
  cam.position.set(0, 0, 20); cam.lookAt(0, 0, 0); cam.updateProjectionMatrix();
}

// drawHuman3D(g, { x, y, s, facing, pose, rot, outfit:{_id}, expr, talk, blink, rim:{dir,color}, alpha, shadow, turn })
export const HANDS = {};
export const handPos3D = (id, which = 'F') => HANDS[id]?.[which];
export function drawHuman3D(g, o) {
  const c = CH[o.outfit._id]; renderer();
  const M = g.getTransform(), sc = Math.hypot(M.a, M.b), fx = M.a * o.x + M.c * o.y + M.e, fy = M.b * o.x + M.d * o.y + M.f;
  const s = o.s ?? 1, k = (238 * s * sc) / REF_H;
  const f = o.facing ?? 1, yaw = o.turn ?? f * 0.85;
  if (o.shadow !== false && !o.rot) { g.save(); g.fillStyle = 'rgba(0,0,0,.2)'; g.beginPath(); g.ellipse(o.x, o.y + 2, 30 * s, 6 * s, 0, 0, Math.PI * 2); g.fill(); g.restore(); }
  pose(c, o, yaw); face(c, o);
  if (o.rot) { c.root.rotation.z = -o.rot; c.root.position.y += 0.9; c.root.updateWorldMatrix(true, true); }
  lights(o); setCam(fx, fy, k);
  // where the hands land, in the caller's 2D coordinates (so shot code can put props in them)
  const inv = M.inverse(), near = f > 0 ? 'R' : 'L', far = near === 'R' ? 'L' : 'R', hands = {};
  for (const [key_, sd] of [['F', near], ['B', far]]) {
    const hb = c.bones[nm(`finger3-1.${sd}`)] || c.bones[nm(`wrist.${sd}`)]; if (!hb) continue;
    hb.getWorldPosition(_a); const dx = fx + _a.x * k, dy = fy - _a.y * k;
    hands[key_] = [inv.a * dx + inv.c * dy + inv.e, inv.b * dx + inv.d * dy + inv.f];
  }
  HANDS[o.outfit._id] = hands;
  const hpx = c.height * k * 1.25;
  blit(g, c, null, [fx - hpx * 0.6, fy - hpx * 1.02, fx + hpx * 0.6, fy + hpx * 0.12], o.alpha);
}

export function headPos3D(o) {
  const c = CH[o.outfit._id], s = o.s ?? 1, p = o.pose || POSES.stand, k = 238 * s / REF_H;
  const hy = (c.height - 0.12) * k * clamp(-p.head[1] / 208, 0.5, 1.2);
  return [o.x + (o.facing ?? 1) * p.head[0] * s * 0.6, o.y - hy, 26 * s];
}

// close-up: head and shoulders, the head centred on (cx, cy); r is the stick head radius the shot was laid out for
export function drawPortrait3D(g, cx, cy, r, o = {}) {
  const c = CH[o.outfit._id]; renderer();
  const M = g.getTransform(), sc = Math.hypot(M.a, M.b);
  const k = (r * 1.55 * sc) / 0.24;                // a head is ~24 cm tall
  const yaw = (o.facing ?? 1) * 0.32 + (o.look ? o.look[0] * 0.3 : 0);
  pose(c, { ...o, pose: POSES.stand }, yaw); face(c, o);
  const hd = c.bones[nm('head')] || c.bones.head; hd.rotateZ(o.tilt || 0); c.root.updateWorldMatrix(true, true);
  const hp = new THREE.Vector3(); hd.getWorldPosition(hp); hp.y += 0.09;
  const dx = M.a * cx + M.c * cy + M.e, dy = M.b * cx + M.d * (cy - r * 0.42) + M.f;
  lights({ rim: { dir: [o.rimSide ?? -1, -0.6] } }, o.rimColor);
  setCam(dx - hp.x * k, dy + hp.y * k, k);
  blit(g, c, null, [0, 0, glc.width, glc.height]);
}
