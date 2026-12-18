// Marker Pop in 3D: the same cast as build_marker.py, built from smooth primitives in Three.js.
// Look: flat colour with one hard cel-shade band (light from the upper right, like the 2D sheet),
// a marker-ink outline (inverted hull, constant width in world units), and the 2D faces and outfit
// trims projected onto the head and torso as decals, so the 3D cast stays on-model.
// Units are head units (1 = head height), y up, origin between the feet, characters face +z.
import * as THREE from 'three';

export const LIGHT = new THREE.Vector3(0.75, 0.55, 0.55).normalize();
const INKW = 0.026;            // outline width (world units)
let INK = '#17171c';

const shade = (hex, k = 0.78) => { const c = new THREE.Color(hex); return c.multiplyScalar(k); };

// ---------------------------------------------------------------- materials
const VS = `
varying vec3 vN; varying vec3 vObj; varying vec3 vObjN;
void main(){
  vObj = position; vObjN = normal;
  vN = normalize(transpose(inverse(mat3(modelMatrix))) * normal);
  gl_Position = projectionMatrix * viewMatrix * modelMatrix * vec4(position, 1.0);
}`;
const FS = `
uniform vec3 col; uniform vec3 sh; uniform vec3 L; uniform float cut;
uniform sampler2D dec; uniform float useDec; uniform vec4 box;   // decal: object-space xy box (x0, y0, w, h), front only
varying vec3 vN; varying vec3 vObj; varying vec3 vObjN;
void main(){
  float d = dot(normalize(vN), L);
  float lit = step(cut, d);
  vec3 c = mix(sh, col, lit);
  if (useDec > 0.5 && vObj.z > 0.0 && vObjN.z > 0.05) {
    vec2 uv = (vObj.xy - box.xy) / box.zw;
    if (uv.x > 0.0 && uv.x < 1.0 && uv.y > 0.0 && uv.y < 1.0) {
      vec4 t = texture2D(dec, uv);
      c = mix(c, t.rgb * mix(0.9, 1.0, lit), t.a);
    }
  }
  gl_FragColor = vec4(c, 1.0);
  #include <colorspace_fragment>
}`;
const matCache = new Map();
export function cel(hex, opts = {}) {
  const key = hex + (opts.sh || '') + (opts.cut ?? '');
  if (!opts.dec && matCache.has(key)) return matCache.get(key);
  const m = new THREE.ShaderMaterial({
    uniforms: {
      col: { value: new THREE.Color(hex) }, sh: { value: opts.sh ? new THREE.Color(opts.sh) : shade(hex) },
      L: { value: LIGHT }, cut: { value: opts.cut ?? -0.12 },
      dec: { value: opts.dec || null }, useDec: { value: opts.dec ? 1 : 0 }, box: { value: new THREE.Vector4(...(opts.box || [0, 0, 1, 1])) },
    }, vertexShader: VS, fragmentShader: FS,
  });
  if (!opts.dec) matCache.set(key, m);
  return m;
}
const OUT_VS = `uniform float w;
void main(){
  vec4 mv = modelViewMatrix * vec4(position, 1.0);
  vec3 n = normalize(normalMatrix * normal);
  mv.xyz += n * w;
  gl_Position = projectionMatrix * mv;
}`;
const outMats = {};
const outlineMat = (w = INKW) => outMats[w] ||= new THREE.ShaderMaterial({
  uniforms: { w: { value: w } }, vertexShader: OUT_VS,
  fragmentShader: `uniform vec3 ink; void main(){ gl_FragColor = vec4(ink, 1.0);
  #include <colorspace_fragment>
}`, side: THREE.BackSide,
}).clone();

// a mesh plus its ink hull
function M(geo, mat, w = INKW) {
  const g = new THREE.Group(); const m = new THREE.Mesh(geo, mat); g.add(m);
  if (w > 0) {
    const om = outlineMat(w); om.uniforms.ink = { value: new THREE.Color(INK) };
    const o = new THREE.Mesh(geo, om); g.add(o);
  }
  g.userData.mesh = m; return g;
}
const at = (o, x, y, z) => (o.position.set(x, y, z), o);

// ---------------------------------------------------------------- shapes
const sphereGeo = (seg = 40) => new THREE.SphereGeometry(1, seg, Math.round(seg * 0.75));
function ellipsoid(rx, ry, rz, mat, w) { const g = M(sphereGeo(), mat, w); g.scale.set(rx, ry, rz); return g; }
// outline width must not scale with the group: bake the scale into the geometry instead
function blob(rx, ry, rz, mat, w = INKW, seg = 40) { const geo = sphereGeo(seg); geo.scale(rx, ry, rz); return M(geo, mat, w); }

// tube along points with optional taper (r0 -> r1), rounded ends
function tube(pts, r0, mat, { r1 = r0, w = INKW, caps = true, seg = 48 } = {}) {
  const curve = new THREE.CatmullRomCurve3(pts.map(p => new THREE.Vector3(...p)));
  const geo = new THREE.TubeGeometry(curve, seg, 1, 20, false);
  const pos = geo.attributes.position, v = new THREE.Vector3();
  for (let i = 0; i <= seg; i++) {
    const t = i / seg, c = curve.getPointAt(t), r = r0 + (r1 - r0) * t;
    for (let j = 0; j <= 20; j++) { const k = i * 21 + j; v.fromBufferAttribute(pos, k).sub(c).multiplyScalar(r).add(c); pos.setXYZ(k, v.x, v.y, v.z); }
  }
  geo.computeVertexNormals();
  const g = new THREE.Group(); g.add(M(geo, mat, w));
  if (caps) { g.add(at(blob(r0, r0, r0, mat, w), ...pts[0])); g.add(at(blob(r1, r1, r1, mat, w), ...pts[pts.length - 1])); }
  g.userData.curve = curve; return g;
}
function lathe(profile, mat, zs = 1, w = INKW, dec) {
  const geo = new THREE.LatheGeometry(profile.map(([r, y]) => new THREE.Vector2(r, y)), 64);
  geo.scale(1, 1, zs); geo.computeVertexNormals();
  return M(geo, mat, w);
}

// ---------------------------------------------------------------- textures from SVG
export async function svgTex(svg, w = 1024, h = 1024) {
  const img = new Image(); img.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg);
  await img.decode();
  const cv = document.createElement('canvas'); cv.width = w; cv.height = h;
  cv.getContext('2d').drawImage(img, 0, 0, w, h);
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}

// ---------------------------------------------------------------- the character
const WHITE = '#ffffff';
const P = ([x, y], z = 0) => [x, -y, z];   // 2D sheet point (y down) -> 3D

export async function buildCharacter(c, { ex = 'neutral', pose = c.pose, assets }) {
  INK = assets.ink;
  const b = c.body, root = new THREE.Group(), upper = new THREE.Group();
  root.add(upper); upper.position.y = b.lift;
  const skin = cel(WHITE, { sh: assets.skinShade });
  const top = cel(c.top), acc = cel(c.acc);

  // legs + shoes (not lifted)
  const lx = Math.max(0.15, b.ww * 0.37);
  [[-1, b.feet[0]], [1, b.feet[1]]].forEach(([s, k]) => {
    const x = s * lx, fx = s * lx * k;
    if (c.outfit === 'dress') root.add(tube([[x, 0.8 + b.lift, 0], [fx * 1.02, 0.16, 0]], 0.065, skin));
    else root.add(tube([[x, 1.08 + b.lift, 0], [(x + fx) / 2, 0.6 + b.lift / 2, 0.01], [fx, 0.2, 0]], 0.1 + b.ww * 0.02, cel(c.pants)));
    const sx = fx * 1.12;
    root.add(at(blob(0.15, 0.1, 0.23, cel(c.shoe)), sx, 0.12, 0.07));
    root.add(at(blob(0.155, 0.04, 0.235, cel(WHITE, { sh: '#d9d4cc' }), INKW * 0.8), sx, 0.045, 0.07));
  });

  // torso: a lathe from the 2D outline widths, flattened front to back, with the outfit trims as a decal
  const sw = b.sw, ww = b.ww, bl = b.belly;
  const decal = await svgTex(c.decal);
  const tmat = cel(c.top, { dec: decal, box: [-0.95, 0.6, 1.9, 1.9] });
  let prof;
  if (c.outfit === 'dress') prof = [[0, 2.27], [0.18, 2.26], [sw - 0.1, 2.21], [sw - 0.02, 2.05], [ww, 1.56], [0.46, 1.2], [0.66, 0.74], [0.6, 0.66], [0, 0.68]];
  else prof = [[0, 2.27], [0.18, 2.26], [sw - 0.1, 2.21], [sw, 2.02], [(sw + ww) / 2 + bl * 1.6, 1.55], [ww + 0.01, 1.16], [ww - 0.06, 1.0], [0, 0.98]];
  const torso = lathe(prof.slice().reverse(), tmat, c.outfit === 'dress' ? 0.72 : 0.6 + bl * 0.8);
  upper.add(torso);
  if (c.outfit === 'hoodie') { const hood = new THREE.Mesh(); const tg = new THREE.TorusGeometry(0.27, 0.085, 16, 48); tg.rotateX(Math.PI / 2); tg.scale(1.1, 1, 0.8);
    upper.add(at(M(tg, acc), 0, 2.2, -0.05)); }
  if (c.outfit === 'suit' || c.outfit === 'top' || c.outfit === 'tee') upper.add(at(blob(0.12, 0.1, 0.1, skin), 0, 2.24, 0));

  // arms: white arm, sleeve over it, mitten hand
  const arms = c.arms[pose];
  arms.forEach((pts, i) => {
    const side = i === 0 ? -1 : 1, wave = pose === 'wave' && side > 0;
    const z = [0, -0.06, pose === 'hips' ? -0.05 : 0.12];
    if (wave) z[2] = 0.1;
    const p3 = pts.map((p, k) => { const q = P(p, z[k]); return q; });
    const g = new THREE.Group(); upper.add(g);
    const arm = tube(p3, 0.065, skin, { caps: true });
    g.add(arm);
    const curve = arm.userData.curve, sl = c.sleeve;
    const N = 12, end = sl >= 1 ? 0.86 : sl * 1.4;
    const sp = []; for (let k = 0; k <= N; k++) sp.push(curve.getPointAt(end * k / N).toArray());
    g.add(tube(sp, sl >= 1 ? 0.1 : 0.12, top, { r1: sl >= 1 ? 0.1 : 0.115, caps: false }));
    g.add(at(blob(0.11, 0.11, 0.11, top), ...sp[0]));
    if (c.outfit === 'hoodie') { const cp = sp[N]; const cf = new THREE.TorusGeometry(0.09, 0.03, 12, 32); const m = M(cf, acc); m.position.set(...cp);
      const dir = curve.getTangentAt(end); m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 0, 1), dir); g.add(m); }
    // hand
    const hp = p3[2], dir = curve.getTangentAt(1);
    const hand = new THREE.Group(); hand.position.set(...hp); g.add(hand);
    const kind = side > 0 ? ({ thumb: 'thumb', wave: 'open' }[pose] || 'mitt') : 'mitt';
    if (kind === 'thumb') {
      hand.add(blob(0.13, 0.11, 0.11, skin));
      for (const fy of [0.045, -0.005, -0.055]) hand.add(tube([[-0.07, fy, 0.08], [0.07, fy, 0.08]], 0.03, skin, { w: INKW * 0.7 }));
      hand.add(tube([[-0.08, 0.06, 0.05], [-0.1, 0.21, 0.06]], 0.045, skin));
    } else if (kind === 'open') {
      hand.add(blob(0.115, 0.12, 0.07, skin));
      for (let f = 0; f < 4; f++) { const fx = -0.07 + f * 0.047; hand.add(tube([[fx, 0.06, 0], [fx * 1.15, 0.2 - Math.abs(f - 1.5) * 0.02, 0]], 0.026, skin)); }
      hand.add(tube([[0.08, 0.0, 0.02], [0.17, 0.07, 0.03]], 0.028, skin));
    } else {
      const m = blob(0.1, 0.12, 0.09, skin); hand.add(m);
      hand.add(at(blob(0.04, 0.065, 0.04, skin), -side * 0.0 + 0.0, 0.0, 0.08));
      hand.quaternion.setFromUnitVectors(new THREE.Vector3(0, -1, 0), dir.clone().setZ(0).normalize());
    }
  });

  // Greg's mug, in the right hand
  if (pose === 'mug') {
    const h = c.arms.mug[1][2], mx = h[0] - 0.1, my = -h[1] + 0.06;
    const mug = lathe([[0, 0], [0.11, 0], [0.125, 0.02], [0.125, 0.27], [0.11, 0.28], [0.1, 0.26], [0, 0.26]], cel('#f4f1ea', { sh: '#d6d0c4' }));
    mug.position.set(mx, my - 0.18, 0.2); upper.add(mug);
    const band = new THREE.TorusGeometry(0.127, 0.02, 8, 40); band.rotateX(Math.PI / 2); upper.add(at(M(band, acc, INKW * 0.6), mx, my - 0.06, 0.2));
    const hg = new THREE.TorusGeometry(0.07, 0.022, 10, 24, Math.PI); hg.rotateZ(-Math.PI / 2); upper.add(at(M(hg, cel('#f4f1ea')), mx + 0.125, my - 0.05, 0.2));
  }

  // head
  const head = new THREE.Group(); head.position.set(0, 2.75, 0); upper.add(head);
  const hgeo = sphereGeo(64), pos = hgeo.attributes.position, v = new THREE.Vector3();
  for (let i = 0; i < pos.count; i++) {   // squarer jaw for Dave and Greg
    v.fromBufferAttribute(pos, i);
    if (v.y < 0 && b.jaw) { const t = -v.y; const k = 1 + b.jaw * 0.2 * Math.sin(Math.PI * Math.min(t, 1) * 0.85); v.x *= k; v.z *= 1 + (k - 1) * 0.4; v.y *= 1 - b.jaw * 0.04; }
    pos.setXYZ(i, v.x, v.y, v.z);
  }
  hgeo.computeVertexNormals();
  const faceTex = await svgTex(c.faces[ex]);
  const hgeoS = hgeo.clone(); hgeoS.scale(b.hx, b.hy, b.hx * 0.95);
  // decal box is in object space of the scaled head: x in [-1.25 rx, 1.25 rx]
  const hm = cel(WHITE, { sh: assets.skinShade, dec: faceTex, box: [-1.25 * b.hx, -1.25 * b.hy, 2.5 * b.hx, 2.5 * b.hy], cut: -0.2 });
  head.add(M(hgeoS, hm, INKW * 1.1));
  for (const s of [-1, 1]) {   // ears
    const ear = blob(0.06, 0.1, 0.075, skin); ear.position.set(s * (b.hx * (1 + b.jaw * 0.03) - 0.01), -0.02, -0.02); head.add(ear);
  }
  addHair(head, c, b, assets);
  return root;
}

// ---------------------------------------------------------------- hair
function shell(b, thetaLen, tilt, mat, grow = 1.06, w = INKW) {
  const geo = new THREE.SphereGeometry(1, 56, 40, 0, Math.PI * 2, 0, thetaLen);
  geo.rotateX(tilt); geo.scale(b.hx * grow, b.hy * grow, b.hx * 0.95 * grow);
  return M(geo, mat, w);
}
function onHead(b, theta, phi, out = 1.04) {   // a point on the head surface: theta from the top, phi around (0 = front)
  return [Math.sin(theta) * Math.sin(phi) * b.hx * out, Math.cos(theta) * b.hy * out, Math.sin(theta) * Math.cos(phi) * b.hx * 0.95 * out];
}
function addHair(head, c, b) {
  const hc = cel(c.hair === 'part' ? '#8f9099' : c.hairc, { sh: c.hair === 'part' ? '#6f707a' : '#000000', cut: 0.25 });
  const sheenMat = cel('#4a4a55', { sh: '#2a2a33' });
  const t = c.hair;
  if (t === 'cap') {
    const g = '#2f7a55';
    head.add(shell(b, Math.PI * 0.5, -0.12, cel(g), 1.08));
    const brim = blob(0.34, 0.035, 0.3, cel(shade(g, 0.8).getStyle()), INKW);
    brim.position.set(0.28, 0.06, 0.32); brim.rotation.set(0.1, 0.65, -0.05); head.add(brim);
    head.add(at(blob(0.045, 0.03, 0.045, cel(shade(g, 0.8).getStyle())), 0, b.hy * 1.08, 0.0));
    return;
  }
  // base: a shell covering the crown and the back
  head.add(shell(b, Math.PI * 0.56, -0.5, hc, 1.05));
  if (t === 'curly') {
    const pts = [];
    for (let i = 0; i < 70; i++) {   // deterministic spread over the shell (golden angle)
      const u = (i + 0.5) / 70, theta = Math.acos(1 - u * 1.25) , phi = i * 2.39996;
      const fx = Math.sin(theta) * Math.cos(phi);   // front component
      if (theta > 1.25 && fx > -0.2) continue;   // keep the face clear
      if (theta > 0.95 && fx > 0.2) continue;
      pts.push([theta, phi]);
    }
    for (let k = -3; k <= 3; k++) pts.push([0.92 + Math.abs(k) * 0.04, k * 0.36]);   // fringe row
    pts.forEach(([th, ph], i) => { const r = 0.13 + ((i * 37) % 7) * 0.008; head.add(at(blob(r, r, r, hc, INKW, 24), ...onHead(b, th, ph, 1.08))); });
  }
  if (t === 'pony') {
    const fr = blob(0.4, 0.17, 0.3, hc); fr.position.set(-0.05, 0.3, 0.2); fr.rotation.set(0.5, 0, 0.3); head.add(fr);   // side-swept fringe
    const tie = blob(0.08, 0.1, 0.08, cel(c.acc)); tie.position.set(0.3, 0.38, -0.32); head.add(tie);
    head.add(tube([[0.3, 0.42, -0.4], [0.5, 0.36, -0.56], [0.6, 0.0, -0.58], [0.5, -0.45, -0.48]], 0.15, hc, { r1: 0.03 }));
  }
  if (t === 'bun') {
    head.add(at(blob(0.22, 0.2, 0.22, hc), 0, b.hy * 1.02 + 0.12, -0.12));
    const band = new THREE.TorusGeometry(0.16, 0.035, 10, 40); band.rotateX(Math.PI / 2 - 0.2);
    head.add(at(M(band, cel(c.top)), 0, b.hy * 1.02 - 0.02, -0.1));
  }
  if (t === 'part') {
    const sw = blob(0.42, 0.18, 0.34, hc); sw.position.set(0.07, 0.36, 0.12); sw.rotation.set(0.35, 0, -0.2); head.add(sw);
  }
}

// ---------------------------------------------------------------- scene helpers
export function makeRenderer(canvas, w, h, dpr = 2) {
  const r = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, preserveDrawingBuffer: true });
  r.setPixelRatio(dpr); r.setSize(w, h, false); r.outputColorSpace = THREE.SRGBColorSpace; r.setClearColor(0x000000, 0);
  return r;
}
export { THREE };
