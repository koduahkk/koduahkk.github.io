// engine/marker3d.js — the Marker Pop cast in 3D (built by tools/build_marker3d.py), drawn into the 2D shots.
// Same call shape as rig2d's drawFigure / bigFace / headPos, driven by the same stick POSES: each limb is a fixed-length
// segment aimed along the stick pose's direction, so every existing shot animates the 3D cast with no changes.
// Look: flat colour with one hard cel-shade band (light from the upper right), a marker-ink outline (inverted hull),
// and the 2D Marker Pop faces and outfit trims painted on as decals. Faces switch per frame for expression, talk and blink.
// Units: head units (1 = head height), y up, the character faces +z, feet on y = 0.
import * as THREE from 'three';
import { E, clamp } from './core.js';
import { POSES } from './rig2d.js';
import { view } from './view3d.js';

const BASE = '/project/build/marker3d';
let A = null;
try { const r = await fetch(`${BASE}/assets.json`, { cache: 'no-store' }); if (r.ok) A = await r.json(); } catch { /* not built */ }
export const hasMarker = (id) => !!(A && id && A.chars[id]);

// ---------------------------------------------------------------- SVG -> canvas, synchronously (faces change every frame)
const parser = new DOMParser();
function shapePath(el) {
  const n = (k) => parseFloat(el.getAttribute(k) || 0), p = new Path2D();
  switch (el.tagName) {
    case 'path': return new Path2D(el.getAttribute('d'));
    case 'ellipse': p.ellipse(n('cx'), n('cy'), n('rx'), n('ry'), 0, 0, Math.PI * 2); return p;
    case 'circle': p.arc(n('cx'), n('cy'), n('r'), 0, Math.PI * 2); return p;
    case 'rect': p.roundRect(n('x'), n('y'), n('width'), n('height'), n('rx')); return p;
    case 'polygon': { const v = el.getAttribute('points').trim().split(/[\s,]+/).map(Number); p.moveTo(v[0], v[1]); for (let i = 2; i < v.length; i += 2) p.lineTo(v[i], v[i + 1]); p.closePath(); return p; }
    case 'line': p.moveTo(n('x1'), n('y1')); p.lineTo(n('x2'), n('y2')); return p;
  }
  return null;
}
function drawSVG(ctx, svg, W, H) {
  const doc = parser.parseFromString(svg, 'image/svg+xml').documentElement;
  const [vx, vy, vw, vh] = doc.getAttribute('viewBox').split(/\s+/).map(Number);
  const clips = {}; for (const cp of doc.querySelectorAll('clipPath')) { const p = new Path2D(); for (const ch of cp.children) { const s = shapePath(ch); if (s) p.addPath(s); } clips[cp.id] = p; }
  ctx.clearRect(0, 0, W, H); ctx.save(); ctx.scale(W / vw, H / vh); ctx.translate(-vx, -vy);
  const walk = (el) => {
    for (const ch of el.children) {
      if (ch.tagName === 'clipPath') continue;
      ctx.save();
      const op = ch.getAttribute('opacity'); if (op) ctx.globalAlpha *= +op;
      const cp = ch.getAttribute('clip-path'); if (cp) ctx.clip(clips[cp.slice(5, -1)]);
      const tf = ch.getAttribute('transform');
      if (tf) for (const [, fn, args] of tf.matchAll(/(\w+)\(([^)]*)\)/g)) {
        const a = args.split(/[\s,]+/).map(Number);
        if (fn === 'translate') ctx.translate(a[0], a[1] || 0);
        if (fn === 'scale') ctx.scale(a[0], a[1] ?? a[0]);
        if (fn === 'rotate') { ctx.translate(a[1] || 0, a[2] || 0); ctx.rotate(a[0] * Math.PI / 180); ctx.translate(-(a[1] || 0), -(a[2] || 0)); }
      }
      if (ch.tagName === 'g') walk(ch);
      else {
        const p = shapePath(ch);
        if (p) {
          const fill = ch.getAttribute('fill'), stroke = ch.getAttribute('stroke');
          if (fill !== 'none' && !(ch.tagName === 'line')) { ctx.save(); const fo = ch.getAttribute('fill-opacity'); if (fo) ctx.globalAlpha *= +fo; ctx.fillStyle = fill || '#000'; ctx.fill(p); ctx.restore(); }
          if (stroke && stroke !== 'none') {
            ctx.strokeStyle = stroke; ctx.lineWidth = +(ch.getAttribute('stroke-width') || 1);
            ctx.lineCap = ch.getAttribute('stroke-linecap') || 'butt'; ctx.lineJoin = ch.getAttribute('stroke-linejoin') || 'miter'; ctx.stroke(p);
          }
        }
      }
      ctx.restore();
    }
  };
  walk(doc); ctx.restore();
}
function svgTexture(svg, W = 512, H = 512) {
  const cv = document.createElement('canvas'); cv.width = W; cv.height = H; drawSVG(cv.getContext('2d'), svg, W, H);
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; t.userData.cv = cv; return t;
}

// ---------------------------------------------------------------- materials
const LIGHT = new THREE.Vector3(0.75, 0.55, 0.55).normalize();
const INKW = 0.026, OUTW = { value: INKW };
const VS = `varying vec3 vN; varying vec3 vObj; varying vec3 vObjN;
void main(){ vObj = position; vObjN = normal; vN = normalize(transpose(inverse(mat3(modelMatrix))) * normal);
  gl_Position = projectionMatrix * viewMatrix * modelMatrix * vec4(position, 1.0); }`;
const FS = `uniform vec3 col; uniform vec3 sh; uniform vec3 L; uniform float cut; uniform float dim;
uniform sampler2D dec; uniform float useDec; uniform vec4 box;
varying vec3 vN; varying vec3 vObj; varying vec3 vObjN;
void main(){
  float d = dot(normalize(vN), L); float lit = step(cut, d); vec3 c = mix(sh, col, lit);
  if (useDec > 0.5 && vObj.z > 0.0 && vObjN.z > 0.05) { vec2 uv = (vObj.xy - box.xy) / box.zw;
    if (uv.x > 0.0 && uv.x < 1.0 && uv.y > 0.0 && uv.y < 1.0) { vec4 t = texture2D(dec, uv); c = mix(c, t.rgb * mix(0.9, 1.0, lit), t.a); } }
  gl_FragColor = vec4(c * dim, 1.0);
  #include <colorspace_fragment>
}`;
const DIM = { value: 1 };
const shadeC = (hex, k = 0.78) => new THREE.Color(hex).multiplyScalar(k);
const matCache = new Map();
function cel(hex, o = {}) {
  const key = hex + (o.sh || '') + (o.cut ?? '');
  if (!o.dec && matCache.has(key)) return matCache.get(key);
  const m = new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: FS, uniforms: {
    col: { value: new THREE.Color(hex) }, sh: { value: o.sh ? new THREE.Color(o.sh) : shadeC(hex) }, L: { value: LIGHT }, cut: { value: o.cut ?? -0.12 }, dim: DIM,
    dec: { value: o.dec || null }, useDec: { value: o.dec ? 1 : 0 }, box: { value: new THREE.Vector4(...(o.box || [0, 0, 1, 1])) } } });
  if (!o.dec) matCache.set(key, m); return m;
}
const inkMat = new THREE.ShaderMaterial({ side: THREE.BackSide, uniforms: { w: OUTW, mul: { value: 1 }, ink: { value: new THREE.Color('#17171c') } },
  vertexShader: `uniform float w; uniform float mul; void main(){ vec4 mv = modelViewMatrix * vec4(position, 1.0); mv.xyz += normalize(normalMatrix * normal) * w * mul; gl_Position = projectionMatrix * mv; }`,
  fragmentShader: `uniform vec3 ink; void main(){ gl_FragColor = vec4(ink, 1.0);\n#include <colorspace_fragment>\n}` });
const inkMats = {}; const ink = (mul) => inkMats[mul] ||= (() => { const m = inkMat.clone(); m.uniforms.w = OUTW; m.uniforms.mul = { value: mul }; return m; })();

function M(geo, mat, w = 1) { const g = new THREE.Group(); g.add(new THREE.Mesh(geo, mat)); if (w > 0) g.add(new THREE.Mesh(geo, ink(w))); g.traverse(o => { o.frustumCulled = false; }); return g; }
const at = (o, x, y, z) => (o.position.set(x, y, z), o);
const sph = (seg = 32) => new THREE.SphereGeometry(1, seg, Math.round(seg * 0.75));
function blob(rx, ry, rz, mat, w = 1, seg = 32) { const g = sph(seg); g.scale(rx, ry, rz); return M(g, mat, w); }
function capsule(r, len, mat, w = 1) { const g = new THREE.CapsuleGeometry(r, len, 8, 18); g.translate(0, -len / 2, 0); return M(g, mat, w); }   // joint at the top, hangs along -y
function lathe(profile, mat, zs) { const g = new THREE.LatheGeometry(profile.map(([r, y]) => new THREE.Vector2(r, y)), 56); g.scale(1, 1, zs); g.computeVertexNormals(); return M(g, mat); }

// ---------------------------------------------------------------- build one character (once)
const CH = {};
function shell(b, thetaLen, tilt, mat, grow = 1.06, w = 1) {
  const g = new THREE.SphereGeometry(1, 48, 32, 0, Math.PI * 2, 0, thetaLen); g.rotateX(tilt); g.scale(b.hx * grow, b.hy * grow, b.hx * 0.95 * grow); return M(g, mat, w);
}
const onHead = (b, th, ph, out = 1.04) => [Math.sin(th) * Math.sin(ph) * b.hx * out, Math.cos(th) * b.hy * out, Math.sin(th) * Math.cos(ph) * b.hx * 0.95 * out];
function hair(head, c, b) {
  const hc = cel(c.hairc, { sh: c.hairc === '#8f9099' ? '#6f707a' : '#000000', cut: 0.25 }), t = c.hair, hat = cel(c.hatc);
  if (t === 'cap' || t === 'beanie' || t === 'fedora') {
    head.add(shell(b, Math.PI * 0.62, -0.95, hc, 1.03, 0));
    if (t === 'cap') {
      head.add(shell(b, Math.PI * 0.5, -0.12, hat, 1.08));
      const brim = blob(0.34, 0.035, 0.3, cel(shadeC(c.hatc, 0.8).getStyle())); brim.position.set(0.28, 0.06, 0.32); brim.rotation.set(0.1, 0.65, -0.05); head.add(brim);
      head.add(at(blob(0.045, 0.03, 0.045, cel(shadeC(c.hatc, 0.8).getStyle())), 0, b.hy * 1.08, 0));
    } else if (t === 'beanie') {
      head.add(shell(b, Math.PI * 0.5, -0.1, hat, 1.1));
      const tg = new THREE.TorusGeometry(b.hx * 1.07, 0.06, 12, 48); tg.rotateX(Math.PI / 2 - 0.1); tg.scale(1, 1, 0.95); head.add(at(M(tg, cel(shadeC(c.hatc, 0.85).getStyle())), 0, 0.03, 0));
    } else {
      head.add(shell(b, Math.PI * 0.42, 0, hat, 1.1));
      const brim = blob(0.72, 0.035, 0.66, hat); brim.position.set(0, b.hy * 0.42, 0); brim.rotation.x = 0.06; head.add(brim);
      const band = new THREE.TorusGeometry(b.hx * 0.82, 0.04, 8, 40); band.rotateX(Math.PI / 2); head.add(at(M(band, cel('#17171c'), 0.5), 0, b.hy * 0.52, 0));
    }
    return;
  }
  head.add(shell(b, Math.PI * (t === 'short' || t === 'part' ? 0.5 : 0.56), t === 'short' || t === 'part' ? -0.55 : -0.5, hc, 1.05));
  if (t === 'curly') {
    const pts = [];
    for (let i = 0; i < 70; i++) { const u = (i + 0.5) / 70, th = Math.acos(1 - u * 1.25), ph = i * 2.39996, fx = Math.sin(th) * Math.cos(ph); if (th > 1.25 && fx > -0.2) continue; if (th > 0.95 && fx > 0.2) continue; pts.push([th, ph]); }
    for (let k = -3; k <= 3; k++) pts.push([0.92 + Math.abs(k) * 0.04, k * 0.36]);
    pts.forEach(([th, ph], i) => { const r = 0.13 + ((i * 37) % 7) * 0.008; head.add(at(blob(r, r, r, hc, 1, 18), ...onHead(b, th, ph, 1.08))); });
  }
  if (t === 'spiky') for (let i = 0; i < 11; i++) {
    const th = 0.25 + (i % 3) * 0.35, ph = i * 2.39996, g = new THREE.ConeGeometry(0.09, 0.3, 12); g.translate(0, 0.15, 0);
    const m = M(g, hc); m.position.set(...onHead(b, th, ph, 0.98)); m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), new THREE.Vector3(...onHead(b, th, ph)).normalize()); head.add(m);
  }
  if (t === 'pony') {
    const fr = blob(0.4, 0.17, 0.3, hc); fr.position.set(-0.05, 0.3, 0.2); fr.rotation.set(0.5, 0, 0.3); head.add(fr);
    head.add(at(blob(0.08, 0.1, 0.08, cel(c.acc)), 0, 0.42, -0.42));
    const curve = new THREE.CatmullRomCurve3([[0, 0.44, -0.46], [0.05, 0.3, -0.66], [0.04, -0.05, -0.68], [0, -0.45, -0.56]].map(p => new THREE.Vector3(...p)));
    const tg = new THREE.TubeGeometry(curve, 32, 1, 16, false), pos = tg.attributes.position, v = new THREE.Vector3();
    for (let i = 0; i <= 32; i++) { const cc = curve.getPointAt(i / 32), r = 0.15 - 0.12 * i / 32; for (let j = 0; j <= 16; j++) { const k = i * 17 + j; v.fromBufferAttribute(pos, k).sub(cc).multiplyScalar(r).add(cc); pos.setXYZ(k, v.x, v.y, v.z); } }
    tg.computeVertexNormals(); head.add(M(tg, hc)); head.add(at(blob(0.15, 0.15, 0.15, hc), 0, 0.44, -0.46));
  }
  if (t === 'bun') {
    head.add(at(blob(0.22, 0.2, 0.22, hc), 0, b.hy * 1.02 + 0.12, -0.12));
    const band = new THREE.TorusGeometry(0.16, 0.035, 10, 40); band.rotateX(Math.PI / 2 - 0.2); head.add(at(M(band, cel(c.top)), 0, b.hy * 1.02 - 0.02, -0.1));
  }
  if (t === 'short') { const fr = blob(0.36, 0.13, 0.3, hc); fr.position.set(0.05, 0.34, 0.16); fr.rotation.set(0.45, 0, -0.15); head.add(fr); }
  if (t === 'part') { const sw = blob(0.42, 0.18, 0.34, hc); sw.position.set(0.07, 0.36, 0.12); sw.rotation.set(0.35, 0, -0.2); head.add(sw); }
}

function build(id) {
  const c = A.chars[id], b = c.body, skin = cel('#ffffff', { sh: A.skinShade }), top = cel(c.top);
  const wrap = new THREE.Group(), root = new THREE.Group(), body = new THREE.Group(); wrap.add(root); root.add(body);
  wrap.rotation.order = 'ZXY';   // orbit (y) first, then pitch (x), then the frame's roll (z)
  const R = { c, b, wrap, root, body, arms: {}, legs: {} };   // wrap: the camera's orbit, pitch and roll
  // torso (pivot at the hip, so the spine can lean)
  const torso = new THREE.Group(); body.add(torso); R.torso = torso;
  const decal = svgTexture(c.decal, 512, 512), sw = b.sw, ww = b.ww, bl = b.belly, H0 = 1.08;
  const prof = c.outfit === 'dress'
    ? [[0, 2.27], [0.18, 2.26], [sw - 0.1, 2.21], [sw - 0.02, 2.05], [ww, 1.56], [0.46, 1.2], [0.66, 0.74], [0.6, 0.66], [0, 0.68]]
    : c.outfit === 'trench' || c.outfit === 'labcoat'
      ? [[0, 2.27], [0.18, 2.26], [sw - 0.1, 2.21], [sw, 2.02], [(sw + ww) / 2 + bl * 1.6, 1.55], [ww + 0.04, 1.1], [ww + 0.1, 0.72], [ww + 0.04, 0.64], [0, 0.66]]
      : [[0, 2.27], [0.18, 2.26], [sw - 0.1, 2.21], [sw, 2.02], [(sw + ww) / 2 + bl * 1.6, 1.55], [ww + 0.01, 1.16], [ww - 0.06, 1.0], [0, 0.98]];
  const tm = lathe(prof.map(([r, y]) => [r, y - H0]).reverse(), cel(c.top, { dec: decal, box: [-0.95, 0.6 - H0, 1.9, 1.9] }), c.outfit === 'dress' ? 0.72 : 0.6 + bl * 0.8);
  torso.add(tm);
  if (c.outfit === 'hoodie') { const tg = new THREE.TorusGeometry(0.27, 0.085, 14, 40); tg.rotateX(Math.PI / 2); tg.scale(1.1, 1, 0.8); torso.add(at(M(tg, cel(c.acc)), 0, 2.2 - H0, -0.05)); }
  torso.add(at(blob(0.12, 0.1, 0.1, skin), 0, 2.24 - H0, 0));
  // head (pivot at the neck)
  const neck = new THREE.Group(); neck.position.set(0, 2.24 - H0, 0); torso.add(neck); R.neck = neck;
  const head = new THREE.Group(); head.position.set(0, 2.75 - 2.24, 0); neck.add(head); R.head = head;
  const hg = sph(48), hp = hg.attributes.position, v = new THREE.Vector3();
  for (let i = 0; i < hp.count; i++) { v.fromBufferAttribute(hp, i); if (v.y < 0 && b.jaw) { const t = -v.y, k = 1 + b.jaw * 0.2 * Math.sin(Math.PI * Math.min(t, 1) * 0.85); v.x *= k; v.z *= 1 + (k - 1) * 0.4; v.y *= 1 - b.jaw * 0.04; } hp.setXYZ(i, v.x, v.y, v.z); }
  hg.scale(b.hx, b.hy, b.hx * 0.95); hg.computeVertexNormals();
  R.faceTex = svgTexture(faceSVG(c, 'neutral', 0, null)); R.faceKey = '';
  head.add(M(hg, cel('#ffffff', { sh: A.skinShade, dec: R.faceTex, box: [-1.25 * b.hx, -1.25 * b.hy, 2.5 * b.hx, 2.5 * b.hy], cut: -0.2 }), 1.1));
  for (const s of [-1, 1]) head.add(at(blob(0.06, 0.1, 0.075, skin), s * (b.hx * (1 + b.jaw * 0.03) - 0.01), -0.02, -0.02));
  hair(head, c, b);
  // arms: upper + fore segments (fixed length), mitten hand at the end of the forearm
  const Lu = 0.48, Lf = 0.46, sl = c.sleeve;
  for (const s of [-1, 1]) {
    const up = new THREE.Group(), fo = new THREE.Group(); body.add(up, fo);
    up.add(capsule(0.065, Lu, skin)); fo.add(capsule(0.065, Lf, skin));
    up.add(capsule(sl >= 1 ? 0.1 : 0.115, Lu * (sl >= 1 ? 1 : sl >= 0.5 ? 0.72 : 0.42), top));
    up.add(blob(0.11, 0.11, 0.11, top));
    if (sl >= 1) fo.add(capsule(0.095, Lf * 0.78, top));
    const hand = new THREE.Group(); hand.position.y = -Lf - 0.04; fo.add(hand);
    hand.add(blob(0.1, 0.12, 0.09, skin)); hand.add(at(blob(0.04, 0.065, 0.04, skin), 0, 0.0, 0.08));
    R.arms[s] = { up, fo, hand, Lu, Lf };
  }
  // legs: thigh + shin, shoe at the foot
  const legLen = (0.92 + b.lift) / 2, lx = Math.max(0.15, b.ww * 0.37), dress = c.outfit === 'dress';
  for (const s of [-1, 1]) {
    const th = new THREE.Group(), sh = new THREE.Group(), shoe = new THREE.Group(); body.add(th, sh, shoe);
    const lm = dress ? skin : cel(c.pants), r = dress ? 0.065 : 0.1 + b.ww * 0.02;
    th.add(capsule(r, legLen, lm)); sh.add(capsule(r * 0.95, legLen, lm));
    shoe.add(at(blob(0.15, 0.1, 0.23, cel(c.shoe)), 0, 0, 0.07)); shoe.add(at(blob(0.155, 0.04, 0.235, cel('#ffffff', { sh: '#d9d4cc' }), 0.8), 0, -0.075, 0.07));
    R.legs[s] = { th, sh, shoe, L: legLen, lx };
  }
  R.scale = c.kid ? 0.72 : 1;
  R.height = 2.75 + b.hy + b.lift + 0.05;
  root.traverse(o => { o.frustumCulled = false; });
  return (CH[id] = R);
}
if (A) for (const id of Object.keys(A.chars)) { try { build(id); } catch (e) { console.log('marker3d build ERROR', id, e.message); } }

// ---------------------------------------------------------------- expressions
const XMAP = { happy: 'joy', awe: 'surprised', shocked: 'surprised', scared: 'afraid', nervous: 'worried', uneasy: 'worried', sweaty: 'worried', confused: 'worried',
  determined: 'angry', down: 'sad', cry: 'sad', weep: 'sad', thinking: 'neutral', sleepy: 'neutral' };
// a face = eyes layer (open or shut) + a mouth: the expression's resting mouth, or a lip-sync shape scaled by how open it is
function faceSVG(c, ex, blink, vis, open = 1) {
  const L = c.faces[ex]; let mouth = L[2];
  if (vis && vis !== 'rest') {
    const y = -2.5, s = vis === 'MBP' ? 1 : 0.7 + 0.45 * open;
    mouth = `<g transform="translate(0 ${y}) scale(1 ${s.toFixed(2)}) translate(0 ${-y})">${A.visemes[A.mood[ex] || 'plain'][vis]}</g>`;
  }
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="${c.vb}">${L[blink ? 1 : 0]}${mouth}</svg>`;
}
function face(R, o) {
  const ex0 = XMAP[o.expr] || o.expr, ex = R.c.faces[ex0] ? ex0 : 'neutral';
  const blink = !!(o.blink || ['cry', 'weep', 'sleepy'].includes(o.expr));
  // lip sync gives o.viseme; without it, a shot's talk value alternates two open shapes
  let vis = o.viseme || null, open = o.talk || 0;
  if (!vis && open > 0.3) vis = open > 0.7 ? 'talk' : 'E';
  const q = Math.round(open * 3), key = ex + '|' + blink + '|' + vis + '|' + q;
  if (key === R.faceKey) return;
  drawSVG(R.faceTex.userData.cv.getContext('2d'), faceSVG(R.c, ex, blink, vis, q / 3), 512, 512); R.faceTex.needsUpdate = true; R.faceKey = key;
}

// ---------------------------------------------------------------- posing from a stick pose
const Y = new THREE.Vector3(0, 1, 0), DOWN = new THREE.Vector3(0, -1, 0), _v = new THREE.Vector3(), _w = new THREE.Vector3();
function aimSeg(g, from, dir) { g.position.copy(from); g.quaternion.setFromUnitVectors(DOWN, _w.copy(dir).normalize()); }
function pose(R, o, yaw) {
  const p = o.pose || POSES.stand, f = o.facing ?? 1, b = R.b, H0 = 1.08;
  R.root.rotation.set(0, yaw, 0); R.root.position.set(0, 0, 0); R.root.scale.setScalar(R.scale);
  R.wrap.rotation.set(view.pitch, -view.orbit, 0); R.wrap.position.set(0, 0, 0);
  // profile stick (x forward, y down, px) -> character space (x = character's left, y up, z forward)
  const dirC = (dx, dy, lat, extra = 0) => new THREE.Vector3(lat, -dy, dx).applyAxisAngle(Y, extra).normalize();
  const near = f > 0 ? -1 : 1;   // facing screen-right turns the character's right side (-x) toward the camera
  const lean = Math.atan2(p.sh[0] - p.hip[0], p.hip[1] - p.sh[1]);
  const hipY = H0 + b.lift;
  R.torso.position.set(0, hipY, 0); R.torso.rotation.set(clamp(lean * 0.8, -0.9, 0.9), 0, 0);
  R.neck.rotation.set(clamp(Math.atan2(p.head[0] - p.sh[0], p.sh[1] - p.head[1]) * 0.7 - lean * 0.5, -0.6, 0.6), 0, o.tilt || 0);
  R.torso.updateMatrix();
  for (const [s, F] of [[near, true], [-near, false]]) {
    const e = F ? p.eF : p.eB, h = F ? p.hF : p.hB, k = F ? p.kF : p.kB, ft = F ? p.fF : p.fB;
    // arms that reach forward would point at the camera: swing them toward the screen plane (as the 3D humans do)
    // (Marker Pop heads are big, so a reaching arm turns fully into the screen plane to clear the face)
    const ext = clamp((h[0] - p.sh[0]) / 40, 0, 1), turn = (Math.sign(f || 1) * Math.PI / 2 - yaw) * ext;
    const a = R.arms[s], shL = new THREE.Vector3(s * (b.sw - 0.07), 2.06 - H0, 0).applyMatrix4(R.torso.matrix);
    const up = (dy) => dy < 0 ? dy * (1 - 0.45 * ext) : dy;   // a raised reach stays below the big head
    const dU = dirC(e[0] - p.sh[0], up(e[1] - p.sh[1]), s * 9 * (1 - ext), turn), dF = dirC(h[0] - e[0], up(h[1] - e[1]), s * 3 * (1 - ext), turn);
    aimSeg(a.up, shL, dU); aimSeg(a.fo, _v.copy(shL).addScaledVector(dU, a.Lu), dF);
    const l = R.legs[s], hp = new THREE.Vector3(s * l.lx, hipY, 0);
    const dT = dirC(k[0] - p.hip[0], k[1] - p.hip[1], s * 4), dS = dirC(ft[0] - k[0], ft[1] - k[1], s * 1.5);
    aimSeg(l.th, hp, dT); const kn = hp.clone().addScaledVector(dT, l.L); aimSeg(l.sh, kn, dS);
    l.shoe.position.copy(kn.addScaledVector(dS, l.L + 0.04)); l.shoe.rotation.set(0, 0, 0);
    l.footY = l.shoe.position.y;
  }
  // feet on the floor (the stick pose decides how far the hips drop for a crouch, sit or kneel)
  const lift = 0.1 - Math.min(R.legs[-1].footY, R.legs[1].footY);
  if (!o.rot) R.body.position.y = lift; else R.body.position.y = 0;
  if (o.rot) { R.root.rotation.z = -o.rot; R.root.position.y += 0.35 * R.scale; }
  R.wrap.updateMatrixWorld(true);
}

// ---------------------------------------------------------------- renderer: one WebGL canvas, copied into the 2D frame
let RR = null, glc = null; const scene = new THREE.Scene(), cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0.01, 100);
function renderer() {
  if (RR && glc.width === Math.round(E.W * E.PX) && glc.height === Math.round(E.H * E.PX)) return RR;
  glc = glc || document.createElement('canvas'); glc.width = Math.round(E.W * E.PX); glc.height = Math.round(E.H * E.PX);
  RR = RR || new THREE.WebGLRenderer({ canvas: glc, antialias: true, alpha: true, preserveDrawingBuffer: true, premultipliedAlpha: true });
  RR.setPixelRatio(1); RR.setSize(glc.width, glc.height, false); RR.setClearColor(0x000000, 0); RR.outputColorSpace = THREE.SRGBColorSpace;
  return RR;
}
function setCam(fx, fy, k) { const W = glc.width, H = glc.height; cam.left = -fx / k; cam.right = (W - fx) / k; cam.top = fy / k; cam.bottom = -(H - fy) / k; cam.position.set(0, 0, 20); cam.lookAt(0, 0, 0); cam.updateProjectionMatrix(); }
function blit(g, R, bbox, alpha) {
  const r = renderer(), [x0, y0, x1, y1] = bbox.map(Math.round), w = Math.max(1, x1 - x0), h = Math.max(1, y1 - y0), H = glc.height;
  r.setScissorTest(true); r.setScissor(x0, H - y1, w, h); r.setViewport(0, 0, glc.width, glc.height); r.clear(true, true, true);
  scene.add(R.wrap); r.render(scene, cam); scene.remove(R.wrap);
  g.save(); g.setTransform(1, 0, 0, 1, 0, 0); if (alpha != null) g.globalAlpha *= alpha; g.drawImage(glc, x0, y0, w, h, x0, y0, w, h); g.restore();
}
const UNIT = 234 / 3.32;   // px per head unit at s = 1: as tall as a stick figure at the same s
const inkFor = (k) => { OUTW.value = Math.max(INKW, 1.5 / k); };

// drawMarker3D(g, { x, y, s, facing, pose, rot, outfit:{_id}, expr, talk, blink, alpha, shadow, turn, dim })
export const HANDS = {};
export const handPosMarker = (id, which = 'F') => HANDS[id]?.[which];
export function drawMarker3D(g, o) {
  const R = CH[o.outfit._id]; renderer();
  const M_ = g.getTransform(), sc = Math.hypot(M_.a, M_.b), fx = M_.a * o.x + M_.c * o.y + M_.e, fy = M_.b * o.x + M_.d * o.y + M_.f;
  const s = o.s ?? 1, k = UNIT * s * sc, f = o.facing ?? 1, yaw = o.turn ?? f * 0.7;
  if (o.shadow !== false && !o.rot) { g.save(); g.fillStyle = 'rgba(0,0,0,.14)'; g.beginPath(); g.ellipse(o.x, o.y + 2, 32 * s * R.scale, 6 * s * R.scale, 0, 0, Math.PI * 2); g.fill(); g.restore(); }
  pose(R, o, yaw); face(R, o); inkFor(k); DIM.value = o.dim ? 0.82 : 1;
  const roll = Math.atan2(M_.b, M_.a); if (roll) { R.wrap.rotation.z = -roll; R.wrap.updateMatrixWorld(true); }
  setCam(fx, fy, k);
  const inv = M_.inverse(), hands = {};
  for (const [key, sd] of [['F', f > 0 ? -1 : 1], ['B', f > 0 ? 1 : -1]]) {
    R.arms[sd].hand.getWorldPosition(_v); const dx = fx + _v.x * k, dy = fy - _v.y * k;
    hands[key] = [inv.a * dx + inv.c * dy + inv.e, inv.b * dx + inv.d * dy + inv.f];
  }
  HANDS[o.outfit._id] = hands;
  const hpx = R.height * k * R.scale;
  blit(g, R, o.rot || roll ? [fx - hpx * 1.3, fy - hpx * 1.3, fx + hpx * 1.3, fy + hpx * 0.5] : [fx - hpx * 0.75, fy - hpx * 1.15, fx + hpx * 0.75, fy + hpx * 0.12], o.alpha);
}
export function headPosMarker(o) {
  const R = CH[o.outfit._id], s = (o.s ?? 1) * R.scale, p = o.pose || POSES.stand;
  return [o.x + (o.facing ?? 1) * p.head[0] * s * 0.6, o.y - (2.75 + R.b.lift) * UNIT * s * clamp(-p.head[1] / 208, 0.5, 1.2), 30 * s];
}
// close-up: head and shoulders, the head centred on (cx, cy); r is the stick head radius the shot was laid out for
export function drawPortraitMarker(g, cx, cy, r, o = {}) {
  const R = CH[o.outfit._id]; renderer();
  const M_ = g.getTransform(), sc = Math.hypot(M_.a, M_.b), k = (r * 1.05 * sc) / R.b.hy / R.scale;
  const yaw = (o.facing ?? 1) * 0.3 + (o.look ? o.look[0] * 0.3 : 0);
  pose(R, { ...o, pose: POSES.stand, rot: 0 }, yaw); face(R, o);
  R.head.rotation.z = o.tilt || 0; R.wrap.rotation.z = -Math.atan2(M_.b, M_.a); R.wrap.updateMatrixWorld(true);
  const hp = new THREE.Vector3(); R.head.getWorldPosition(hp);
  const dx = M_.a * cx + M_.c * cy + M_.e, dy = M_.b * cx + M_.d * cy + M_.f;
  inkFor(k); DIM.value = 1; setCam(dx - hp.x * k, dy + hp.y * k, k);
  blit(g, R, [0, 0, glc.width, glc.height]);
}
