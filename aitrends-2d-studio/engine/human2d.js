// engine/human2d.js — realistic human characters as layered cutout sprites (made by tools/build_humans.py).
// Same call shape as rig2d's drawFigure / bigFace / headPos, and driven by the same stick POSES, so existing
// shot code works unchanged. The figures are drawn in front view: the near (F) arm is on the `facing` side.
// Units: 1 = one head height; origin at the feet, up is -y. A figure at s = 1 is as tall as a stick figure.
import { E, S, clamp } from './core.js';
import { POSES } from './rig2d.js';

const BASE = '/project/build/humans';
let MAN = null;
const IMG = new Map(), TINT = new Map();
E.pending = E.pending || new Set();   // player.js waits for these and redraws the frame

try { const r = await fetch(`${BASE}/manifest.json`, { cache: 'no-store' }); if (r.ok) MAN = await r.json(); } catch { /* no sprites built */ }

export const hasHuman = (id) => !!(MAN && id && MAN.chars[id]);

function load(key) {
  let im = IMG.get(key);
  if (!im) {
    im = new Image(); im.src = `${BASE}/${key}.webp`; IMG.set(key, im);
    const p = im.decode().catch(() => { im._bad = true; }).finally(() => E.pending.delete(p)); E.pending.add(p);
  }
  return im;
}
// preload the small set of every character so wide shots never wait
if (MAN) { const ps = []; for (const [id, c] of Object.entries(MAN.chars)) for (const n of Object.keys(c.pieces)) ps.push(load(`${id}/${n}.sm`).decode().catch(() => {})); await Promise.all(ps); E.pending.clear(); }

function sprite(id, name, big) {
  const c = MAN.chars[id], pc = c.pieces[name]; if (!pc) return null;
  let im = load(`${id}/${name}${big ? '' : '.sm'}`);
  if (big && !(im.complete && im.naturalWidth)) im = load(`${id}/${name}.sm`), big = false;   // fallback this frame; redrawn when the big one lands
  if (!(im.complete && im.naturalWidth)) return null;
  const k = big ? 1 : 1 / MAN.smDiv;
  return { im, px: pc.px * k, py: pc.py * k, ppu: MAN.ppu * k };
}
function tinted(im, col) {
  const key = im.src + col; let c = TINT.get(key);
  if (!c) { c = document.createElement('canvas'); c.width = im.naturalWidth; c.height = im.naturalHeight; const x = c.getContext('2d'); x.drawImage(im, 0, 0); x.globalCompositeOperation = 'source-in'; x.fillStyle = col; x.fillRect(0, 0, c.width, c.height); TINT.set(key, c); if (TINT.size > 400) TINT.delete(TINT.keys().next().value); }
  return c;
}

// ---------- expressions: stick names -> sprite names
const XMAP = {
  neutral: 'neutral', happy: 'joy', joy: 'joy', smile: 'smile', surprised: 'surprised', shocked: 'surprised', awe: 'surprised',
  scared: 'afraid', afraid: 'afraid', worried: 'worried', nervous: 'worried', uneasy: 'worried', sweaty: 'worried', confused: 'worried',
  angry: 'angry', determined: 'angry', sad: 'sad', down: 'sad', cry: 'sad', weep: 'sad', smirk: 'smirk', sleepy: 'neutral', thinking: 'neutral',
};
const CLOSED = new Set(['cry', 'weep', 'sleepy']);
function headName(o) {
  const ex = XMAP[o.expr] || 'neutral';
  if (o.blink || CLOSED.has(o.expr)) return `head_${ex}_blink`;
  if ((o.talk || 0) > 0.6) return `head_${ex}_talk`;
  return `head_${ex}`;
}

// ---------- pose -> joints (head units, local frame, x to the figure's right on screen before mirroring)
const K = 0.039, rot = (x, y, a) => [x * Math.cos(a) - y * Math.sin(a), x * Math.sin(a) + y * Math.cos(a)];
function layout(id, o) {
  const c = MAN.chars[id], G = c.geo, p = o.pose || POSES.stand, mir = o._mir, fs = (o.facing ?? 1) * mir;
  const hipY = p.hip[1] * K;
  const lean = clamp(Math.atan2(p.sh[0] - p.hip[0], p.hip[1] - p.sh[1]) * 0.3 * fs, -0.2, 0.2);
  const T = ([x, y]) => { const [a, b] = rot(x, y + 3.9, lean); return [a, b + hipY]; };
  const ops = { back: [], legs: [], front: [] };
  const limb = (list, name, a, b, L) => { const d = Math.hypot(b[0] - a[0], b[1] - a[1]); list.push({ name, x: a[0], y: a[1], ang: Math.atan2(b[1] - a[1], b[0] - a[0]) - Math.PI / 2, sx: 1, sy: clamp(d / L, 0.3, 1.12) }); };
  // legs
  for (const sg of [-1, 1]) {
    const F = sg === fs, k = F ? p.kF : p.kB, ft = F ? p.fF : p.fB, flip = F ? 1 : -1;
    const hj = [sg * G.hip[0], hipY];
    const kn = [hj[0] + sg * flip * (k[0] - p.hip[0]) * 0.3 * G.Lt / 50, hj[1] + (k[1] - p.hip[1]) * G.Lt / 50];
    const an = [kn[0] + sg * flip * (ft[0] - k[0]) * 0.3 * G.Ls / 50, kn[1] + (ft[1] - k[1]) * (G.Ls + 0.1) / 50];
    limb(ops.legs, 'thigh', hj, kn, G.Lt); limb(ops.legs, 'shin', kn, an, G.Ls);
    ops.legs.push({ name: 'shoe', x: an[0], y: an[1] - 0.04, ang: 0, sx: sg, sy: 1 });
  }
  // arms
  const reach = G.La + G.Lf;
  for (const sg of [-1, 1]) {
    const F = sg === fs, e = F ? p.eF : p.eB, h = F ? p.hF : p.hB, flip = F ? 1 : -1;
    const sj = T([sg * G.sh[0], G.sh[1]]);
    const el = [sj[0] + sg * flip * (e[0] - p.sh[0]) * G.La / 37, sj[1] + (e[1] - p.sh[1]) * G.La / 37];
    const wr = [el[0] + sg * flip * (h[0] - e[0]) * G.Lf / 36, el[1] + (h[1] - e[1]) * G.Lf / 36];
    const up = wr[1] < el[1] - 0.25, ext = Math.hypot(wr[0] - sj[0], wr[1] - sj[1]) > reach * 0.86;
    const hand = o.hands?.[F ? 'F' : 'B'] || (up ? (F && o.pose === POSES.pointUp ? 'point' : 'open') : ext && wr[1] < hipY - 0.6 ? 'point' : 'relaxed');
    const inFront = Math.abs(wr[0]) < G.S - 0.15 && wr[1] < hipY + 0.2;
    const list = inFront ? ops.front : ops.back;
    limb(list, 'upper', sj, el, G.La); limb(list, 'fore', el, wr, G.Lf);
    list.push({ name: 'hand_' + hand, x: wr[0], y: wr[1], ang: Math.atan2(wr[1] - el[1], wr[0] - el[0]) - Math.PI / 2, sx: sg, sy: 1 });
  }
  // head
  const hd = Math.max(0, 34 - (p.sh[1] - p.head[1]));
  const neck = T([0, -6.55 + hd * 0.012]);
  const tilt = lean + clamp(Math.atan2(p.head[0] - p.sh[0], p.sh[1] - p.head[1]) - 0.09, -0.5, 0.5) * 0.45 * fs + (o.tilt || 0);
  const hs = c.spec.kid ? 1.28 : 1;
  const torso = { name: 'torso', x: 0, y: hipY, ang: lean, sx: 1, sy: 1 };
  const order = [
    ...(c.pieces.hairback ? [{ name: 'hairback', x: neck[0], y: neck[1], ang: tilt, sx: hs, sy: hs }] : []),
    ...ops.back, ...ops.legs,
    ...(c.pieces.pelvis ? [{ name: 'pelvis', x: 0, y: hipY, ang: 0, sx: 1, sy: 1 }] : []),
    torso, ...ops.front,
    { name: headName(o), x: neck[0], y: neck[1], ang: tilt, sx: hs, sy: hs },
  ];
  const [hx, hy] = rot(0, -0.45 * hs, tilt);
  return { order, head: [neck[0] + hx, neck[1] + hy] };
}

function paint(g, id, order, big, rim) {
  for (const pass of rim ? ['rim', 'main'] : ['main']) {
    for (const op of order) {
      const sp = sprite(id, op.name, big); if (!sp) continue;
      g.save(); g.translate(op.x + (pass === 'rim' ? rim.dx : 0), op.y + (pass === 'rim' ? rim.dy : 0)); g.rotate(op.ang); g.scale(op.sx / sp.ppu, op.sy / sp.ppu);
      if (pass === 'rim') { g.globalAlpha *= 0.9; g.drawImage(tinted(sp.im, rim.color), -sp.px, -sp.py); }
      else g.drawImage(sp.im, -sp.px, -sp.py);
      g.restore();
    }
  }
}
function setup(o) {
  const dir = o.rim === false ? null : (o.rim?.dir || [-0.8, -0.5]);
  o._mir = dir && dir[0] < -0.2 ? -1 : 1;
  const s = (o.s ?? 1) * (o.outfit?.kid ? 0.72 : 1), u = 31.4 * s;
  return { dir, s, u };
}

// drawHuman(g, { x, y, s, facing, pose, rot, outfit:{_id}, expr, talk, blink, rim:{dir,color,w}, alpha, shadow, tilt, hands:{F,B} })
export function drawHuman(g, o) {
  const id = o.outfit?._id, { dir, s, u } = setup(o);
  const { order } = layout(id, o);
  g.save(); if (o.alpha != null) g.globalAlpha *= o.alpha;
  if (o.shadow !== false && !o.rot) { g.fillStyle = 'rgba(0,0,0,.22)'; g.beginPath(); g.ellipse(o.x, o.y + 2, 34 * s, 6 * s, 0, 0, Math.PI * 2); g.fill(); }
  g.translate(o.x, o.y); g.scale(u * o._mir, u);
  if (o.rot) { const hy = (o.pose || POSES.stand).hip[1] * K; g.translate(0, hy); g.rotate(o.rot * o._mir); g.translate(0, -hy); }
  const w = (o.rim?.w ?? S().rimWidth ?? 4) * 0.6 * s / u, n = dir ? Math.hypot(dir[0], dir[1]) || 1 : 1;
  const rim = dir ? { color: o.rim?.color || '#ffc68a', dx: (dir[0] / n) * w * o._mir, dy: (dir[1] / n) * w } : null;
  if (o.dim) g.filter = 'brightness(.6)';
  paint(g, id, order, u * E.PX > MAN.ppu / MAN.smDiv * 1.15, rim);
  g.restore();
}

export function headPosHuman(o) {
  const id = o.outfit?._id, { s, u } = setup(o);
  let [x, y] = layout(id, o).head;
  if (o.rot) { const hy = (o.pose || POSES.stand).hip[1] * K; [x, y] = rot(x, y - hy, o.rot * o._mir); y += hy; }
  return [o.x + x * u * o._mir, o.y + y * u, 26 * s];
}

// close-up: head and shoulders, eye line at (cx, cy); r is the stick head radius the shot was laid out for
export function drawPortrait(g, cx, cy, r, o = {}) {
  const id = o.outfit?._id, u = r * 1.42, side = o.rimSide ?? -1;
  const oo = { ...o, pose: o.pose || POSES.stand, facing: o.facing ?? 1, _mir: side < 0 ? -1 : 1 };
  const { order, head } = layout(id, oo);
  g.save(); g.translate(cx, cy - r * 0.3); if (o.tilt) g.rotate(o.tilt);
  g.scale(u * oo._mir, u); g.translate(-head[0], -head[1]);
  const w = r * 0.035 / u;
  paint(g, id, order, true, { color: o.rimColor || '#ffc68a', dx: w, dy: -w * 0.5 });
  g.restore();
}
