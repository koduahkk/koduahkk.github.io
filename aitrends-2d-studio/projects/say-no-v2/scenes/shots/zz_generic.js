// shots/zz_generic.js — data-driven shots for "Nobody can say no". Every shot in story/shots.json is drawn
// from its params (kind: wide | face | phone | card | number | title | photo | mirror | end). A hand-written module that
// registers the same id first wins (files load alphabetically; this one starts with zz).
import { E, V, S, rng, radGrad, registerShot, getShot, mood, layer, blurLayer, veil, ease, prog, clamp, lerp, shake, rr, seg, circle, ring, poly, glow, alpha, shade, linGrad, text, measure, FONTS } from '/engine/core.js';
import { view } from '/engine/view3d.js';
import { drawFigure, POSES, posesAt, breathe, walkPose, bigFace, headPos, handPos, EXPR, useCast } from '/engine/figures.js';
// softer looks: the engine's worried brows read as angry on these faces
Object.assign(EXPR, {
  uneasy: { eyes: 'dot', brows: null, mouth: 'wavy' },
  sweaty: { eyes: 'dot', brows: null, mouth: 'flat', sweat: true },
  down: { eyes: 'dot', brows: null, mouth: 'frown' },
  weep: { eyes: 'closed', brows: null, mouth: 'frown', tears: true },
  afraid: { eyes: 'ring', brows: 'raised', mouth: 'wavy' },
});
import * as FX from '/engine/fx2d.js';
import * as UI from '/engine/ui2d.js';
import { SETS, mirror, board, dinnerTable, groundY, paper } from '../sets/places.js';
import { CAST, outfit } from '../cast.js';
useCast(CAST);

// ---------- sets + light direction (rim dir points from the figure toward the key light)
const SETFN = {
  ...SETS,
  city: (g, t, cam) => SETS.city(g, t, cam, { mood: 'golden' }),
  cityNight: (g, t, cam) => SETS.city(g, t, cam, { mood: 'night' }),
  kitchenCool: (g, t, cam) => SETS.kitchen(g, t, cam, { mood: 'interiorCool' }),
  officeNight: (g, t, cam, o) => { const r = SETS.office(g, t, cam, o); g.fillStyle = 'rgba(24,32,74,.42)'; g.fillRect(-E.W, -E.H, E.W * 3, E.H * 3); return r; },
};
const RIM = { office: [0, -1], officeNight: [0.4, -0.9], street: [-1, -0.4], kitchen: [0, -1], kitchenCool: [0, -1], city: [0.2, -1], cityNight: [0.6, -0.8], bedroom: [-0.5, -0.8], bedroomNight: [-0.4, -0.9], bathroom: [0.7, -0.7], hallway: [-1, 0.2] };
const MOOD = { office: 'golden', officeNight: 'night', street: 'golden', kitchen: 'interiorWarm', kitchenCool: 'interiorCool', city: 'golden', cityNight: 'night', bedroom: 'golden', bedroomNight: 'night', bathroom: 'interiorCool', hallway: 'night' };
const drawSet = (g, set, t, cam, o) => (SETFN[set] || SETS.bedroom)(g, t, cam, o);

// ---------- helpers
// ---------- camera language: every shot gets its own move, picked for the moment and never the same twice in a row.
// 2D moves push, pull, pan, crane and roll the parallax layers; with 3D casts (Marker Pop, humanlike) the camera can also
// orbit around the characters and look up or down at them (engine/view3d.js), so the angle really changes.
const hh = (t) => Math.sin(t * 1.7) * 0.6 + Math.sin(t * 3.1 + 1.3) * 0.3 + Math.sin(t * 5.3 + 2.1) * 0.1;   // handheld drift
const MOVES = {
  push:      (p) => ({ z: 1 + 0.1 * p }),
  pull:      (p) => ({ z: 1.14 - 0.11 * p }),                                                     // reveal
  truck:     (p, sg) => ({ z: 1.04, x: sg * (-50 + 100 * p) }),                                    // slide along the set
  orbit:     (p, sg) => ({ z: 1.08, x: sg * (60 - 120 * p), orbit: sg * (-0.5 + 1.0 * p) }),      // arc around them
  arcPush:   (p, sg) => ({ z: 1 + 0.12 * p, x: sg * (30 - 30 * p), orbit: sg * 0.34 * (1 - p) }),  // swing round to face them while moving in
  low:       (p) => ({ z: 1.12 + 0.06 * p, y: 85 - 15 * p, pitch: -0.3 }),                       // looking up: power
  high:      (p) => ({ z: 1.1 + 0.05 * p, y: -120, pitch: 0.45 }),                                 // looking down: small, alone
  craneDown: (p) => ({ z: 1.1 - 0.06 * p, y: -90 + 90 * ease.out(p), pitch: 0.36 * (1 - ease.out(p)) }),   // establish from above, settle
  craneUp:   (p) => ({ z: 1.04, y: 60 - 140 * p, pitch: -0.1 + 0.42 * p }),                        // rise up and away
  dutch:     (p, sg) => ({ z: 1.06 + 0.06 * p, r: sg * (0.06 + 0.03 * p) }),                       // tilted frame: unease
  handheld:  (p, sg, t) => ({ z: 1.05 + 0.03 * p, x: hh(t) * 9, y: hh(t + 7) * 7, r: hh(t + 3) * 0.008 }),
  punch:     (p, sg, t) => { const k = ease.out(clamp(t / 0.3)), sh = shake(t, 6 * clamp(1 - t / 0.5)); return { z: 1 + 0.13 * k + 0.03 * p, x: sh[0] || 0, y: sh[1] || 0 }; },
  static:    (p, sg) => ({ z: 1.01 + 0.02 * p, x: sg * 8 * p }),
  // shot sizes inside a wide set: frame the characters, not the room (f = where to look, from frame())
  medium:    (p, sg, t, f) => ({ z: 1.46 + 0.06 * p, x: f.cx - E.W / 2 + sg * 20 * (1 - p), y: f.cy - E.H / 2, orbit: sg * 0.12 * (1 - p) }),
  ots:       (p, sg, t, f) => ({ z: 1.55 + 0.04 * p, x: f.sx - E.W / 2 + f.side * E.W * 0.12, y: f.cy - E.H / 2 - 30, orbit: -f.side * 0.42 }),   // over the listener's shoulder onto the speaker
};
const POOL = { wide: ['medium', 'orbit', 'ots', 'truck', 'high', 'push', 'low', 'medium', 'handheld', 'pull'], face: ['push', 'orbit', 'arcPush', 'pull', 'low', 'orbit', 'high', 'handheld'] };
const POWER = ['boss', 'president', 'cop', 'stranger', 'robber', 'bouncer', 'convict'];
let PLAN = null;
function planCameras() {
  PLAN = {}; let prevSet = null, n = 0, est = 0; const recent = [];
  const ESTABLISH = ['craneDown', 'pull', 'truck', 'high'];
  for (const sh of E.shots) {
    const P = sh.params || {}, kind = P.kind; if (kind !== 'wide' && kind !== 'face') continue;
    const who = kind === 'face' ? [P.closeup || {}] : (P.cast || []), ex = who.map(a => a.expr || '').join(' ');
    let m = null;
    if (P.camera === 'punch' || P.camera === 'static') m = P.camera;
    else if (kind === 'wide' && sh.set !== prevSet) m = ESTABLISH[est++ % ESTABLISH.length];          // a new place: establish it
    else if (kind === 'wide' && who.some(a => a.from_x != null)) m = 'truck';                         // follow the walk
    else if (/afraid|shock|scared|surprised|nervous/.test(ex)) m = kind === 'face' ? 'dutch' : 'handheld';
    else if (/sad|down|weep|cry/.test(ex)) m = kind === 'face' ? 'high' : 'craneUp';
    else if (/angry|determined/.test(ex) || who.some(a => POWER.includes(a.who))) m = 'low';
    else if (P.camera === 'push') m = 'push';
    // variety: a move used in the last three shots gives way to the next one in the pool (punch stays where the story put it)
    const pool = POOL[kind].filter(c => c !== 'ots' || ((P.cast || []).length === 2 && (P.bubbles || []).length));
    if (!m || (m !== 'punch' && recent.includes(m))) {
      for (let i = 0; i < pool.length; i++) { const c = pool[(n + i) % pool.length]; if (!recent.includes(c)) { m = c; n += i + 1; break; } }
    }
    PLAN[sh.id] = m; prevSet = sh.set; recent.push(m); if (recent.length > 3) recent.shift();
  }
}
// where a framing move looks: the cast's middle (cx, cy) and the speaker (sx), with the side the listener stands on
function frame(info) {
  const cast = info.cast || [], GY = groundY(); if (!cast.length) return { cx: E.W / 2, cy: E.H / 2, sx: E.W / 2, side: 1 };
  const xs = cast.map(a => E.W * a.x), cx = (Math.min(...xs) + Math.max(...xs)) / 2;
  const spk = (info.bubbles || []).find(b => !b.think)?.who, sp = cast.find(a => a.who === spk) || cast[0], sx = E.W * sp.x;
  return { cx, cy: GY - 1.75 * 150, sx, side: sx > cx ? 1 : -1 };
}
const camOf = (info, t) => {
  if (!PLAN) planCameras();
  const p = ease.inOut(clamp(t / info.dur)), sg = info.idx % 2 ? 1 : -1;
  const m = PLAN[info.shot.id] || info.camera || 'truck', c = (MOVES[m] || MOVES.truck)(p, sg, t, frame(info));
  view.orbit = c.orbit || 0; view.pitch = c.pitch || 0;
  return { z: c.z ?? 1, x: c.x || 0, y: c.y || 0, r: c.r || 0, move: m };
};
const blinkAt = (t, seed) => ((t + seed * 0.77) % (2.7 + (seed % 5) * 0.3)) > (2.58 + (seed % 5) * 0.3);
const talkOf = (info, who, t) => {
  for (const b of info.bubbles || []) if (b.who === who && !b.think && t >= b.at && t <= b.at + b.len) return 0.35 + 0.65 * Math.abs(Math.sin((t - b.at) * 13.5));
  return 0;
};
const speaking = (info, who, t) => (info.bubbles || []).some(b => b.who === who && !b.think && t >= b.at - 0.05 && t <= b.at + b.len + 0.1);
const seedOf = (who) => [...(who || 'x')].reduce((a, c) => a + c.charCodeAt(0), 0);
const hateColor = (v) => { const ui = S().ui; v = String(v); return v === '?' ? ui.gold : (v.startsWith('-') ? ui.accent : (v.startsWith('$') ? ui.good : ui.cream)); };

// "What if *everyone* could see it?" -> segments [{s, hi}]
const segs = (str) => str.split('*').map((s, i) => ({ s: s.toUpperCase(), hi: i % 2 === 1 })).filter(x => x.s);
function richLine(g, str, x, y, size, o = {}) {
  const ui = S().ui, parts = segs(str), sp = o.spacing ?? 2;
  let sz = size; const width = () => parts.reduce((a, p) => a + measure(g, p.s, sz) + sp * p.s.length, 0);
  const maxW = o.maxW ?? E.W * 0.86; while (width() > maxW && sz > 20) sz -= 2;
  let xx = x - width() / 2;
  for (const p of parts) {
    const w = measure(g, p.s, sz) + sp * p.s.length, c = o.paper ? (p.hi ? (ui.red || ui.accent) : (ui.ink || S().ink)) : (p.hi ? ui.gold : ui.cream);
    text(g, p.s, xx, y, { size: sz, color: c, align: 'left', glow: o.paper ? 0 : (p.hi ? 34 : 20), glowColor: p.hi ? alpha(ui.gold, 0.75) : 'rgba(255,140,60,.55)', spacing: sp, alpha: o.a ?? 1 });
    xx += w;
  }
}

// floating hate counter above a head. size = pill height
function hateTag(g, x, y, a, t, size = 64) {
  if (a.tag == null) return;
  const ui = S().ui, k = ease.outBack(clamp(t / 0.35));
  const at = a.tag_at ?? 1e9, flipping = a.tag_to != null;
  let val = a.tag, fy = 1;
  if (flipping) { const d = t - at; if (d > -0.16 && d < 0.16) fy = Math.max(0.04, Math.abs(d) / 0.16); if (d >= 0) val = a.tag_to; }
  const col = hateColor(val), fs = size * 0.72, w = Math.max(size * 1.25, measure(g, val, fs, FONTS.ui, 900) + size * 0.7);
  const yy = y + Math.sin(t * 2.2 + x * 0.01) * size * 0.05;
  g.save(); g.translate(x, yy); g.scale(k, k * fy);
  glow(g, 0, 0, size * 1.6, col, 0.35 + (flipping && t > at && t < at + 0.6 ? 0.5 * (1 - (t - at) / 0.6) : 0));
  rr(g, -w / 2, -size / 2, w, size, size * 0.3); g.fillStyle = 'rgba(14,10,20,.88)'; g.fill();
  g.lineWidth = Math.max(2, size * 0.05); g.strokeStyle = alpha(col, 0.9); g.stroke();
  poly(g, [[-size * 0.12, size / 2], [size * 0.12, size / 2], [0, size / 2 + size * 0.16]], alpha(col, 0.9));
  text(g, val, 0, size * 0.04, { size: fs, color: col, font: FONTS.ui, weight: 900, glow: size * 0.3, glowColor: alpha(col, 0.8) });
  g.restore();
  if (flipping && t > at && t < at + 0.7) FX.rings(g, x, yy, t - at, { r0: size * 0.6, r1: size * 2.2, color: col, a: 0.6, count: 2, speed: 1.6, w: 3 });
}
function mark(g, kind, x, y, t, s) {
  if (!kind) return; const ui = S().ui, k = ease.outBack(clamp(t / 0.3)), wob = 1 + 0.08 * Math.sin(t * 9);
  g.save(); g.translate(x, y); g.scale(k * wob * s, k * wob * s);
  if (kind === 'anger') { g.strokeStyle = ui.accent; g.lineWidth = 6; g.lineCap = 'round'; for (const r of [0, 1, 2, 3]) { g.save(); g.rotate(r * Math.PI / 2); g.beginPath(); g.moveTo(6, 16); g.quadraticCurveTo(6, 6, 16, 6); g.stroke(); g.restore(); } }
  else text(g, kind, 0, 0, { size: 70, color: ui.gold, font: FONTS.title, weight: 700, glow: 20, glowColor: alpha(ui.gold, 0.8) });
  g.restore();
}
// typewriter speech bubble. anchor = speaker's head [x, y]; box sits above/beside it, clamped inside the frame
function speech(g, b, t, hx, hy, size = 40, side = 1) {
  if (t < b.at - 0.05) return;
  const n = Math.min(b.text.length, Math.floor((t - b.at) * b.cps) + 1);
  // wrap to at most ~55% of the frame width
  const maxW = E.W * 0.46, words = b.text.split(' '), lines = []; let cur = '';
  for (const wd of words) { const tr = cur ? cur + ' ' + wd : wd; if (cur && measure(g, tr, size, FONTS.ui, 900) > maxW) { lines.push(cur); cur = wd; } else cur = tr; }
  if (cur) lines.push(cur);
  const lh = size * 1.22, pad = size * (b.think ? 0.8 : 0.55);
  const w = Math.max(...lines.map(l => measure(g, l, size, FONTS.ui, 900))) + pad * 2, h = lh * lines.length + size * (b.think ? 0.9 : 0.5);
  const k = ease.outBack(clamp((t - b.at + 0.05) / 0.25));
  let bx = side > 0 ? hx + size * 0.6 : hx - w - size * 0.6, by = hy - h - size * (b.think ? 1.6 : 0.9);
  bx = clamp(bx, 80, E.W - w - 80); by = clamp(by, b.think ? 60 : 30, E.H - h - 30);
  const ink = S().ink, paper = S().feature, tx = clamp(hx + side * size * 0.3, bx + size * 0.8, bx + w - size * 0.8);
  g.save(); g.translate(bx + w / 2, by + h / 2); g.scale(k, k); g.translate(-(bx + w / 2), -(by + h / 2));
  if (b.think) thoughtCloud(g, bx, by, w, h, hx, hy, size, ink, '#f4f8ff');
  else {
    g.fillStyle = 'rgba(0,0,0,.28)'; rr(g, bx + 6, by + 8, w, h, Math.min(h * 0.42, size * 0.75)); g.fill();
    poly(g, [[tx - size * 0.35, by + h - 2], [tx + size * 0.35, by + h - 2], [lerp(tx, hx, 0.6), lerp(by + h, hy, 0.55)]], paper);
    if (b.lie) { const done = clamp((t - b.at - b.len) / 0.4); if (done > 0) glow(g, bx + w / 2, by + h / 2, w * 0.7, S().ui.gold, 0.45 * done); }
    rr(g, bx, by, w, h, Math.min(h * 0.42, size * 0.75)); g.fillStyle = paper; g.fill(); g.lineWidth = size * (b.lie ? 0.14 : 0.08); g.strokeStyle = b.lie ? '#e0a21a' : ink; g.stroke();
    poly(g, [[tx - size * 0.3, by + h - size * 0.06], [tx + size * 0.3, by + h - size * 0.06], [lerp(tx, hx, 0.55), lerp(by + h, hy, 0.5)]], paper);
  }
  let left = Math.max(0, n), lastX = bx + pad, lastY = by + h / 2;
  lines.forEach((ln, i) => {
    const part = ln.slice(0, Math.max(0, left)); left -= ln.length + 1;
    const y = by + h / 2 + (i - (lines.length - 1) / 2) * lh + size * 0.04;
    if (part) { text(g, part, bx + pad, y, { size, color: b.think ? '#2a3a66' : ink, font: FONTS.ui, weight: 900, align: 'left' }); lastX = bx + pad + measure(g, part, size, FONTS.ui, 900); lastY = y; }
  });
  if (n < b.text.length && Math.floor(t * 6) % 2 === 0) { g.fillStyle = ink; g.fillRect(lastX + 4, lastY - size * 0.4, size * 0.08, size * 0.8); }
  g.restore();
}

// scalloped thought cloud with a trail of small circles toward the thinker's head
function thoughtCloud(g, bx, by, w, h, hx, hy, size, ink, fill) {
  const r = size * 0.62, bumps = [];
  for (let x = bx + r * 0.7; x <= bx + w - r * 0.7 + 1; x += r * 1.25) { bumps.push([x, by + r * 0.15]); bumps.push([x + r * 0.55, by + h - r * 0.15]); }
  for (let y = by + r * 0.9; y <= by + h - r * 0.9 + 1; y += r * 1.1) bumps.push([bx - r * 0.05, y], [bx + w + r * 0.05, y]);
  const ex = clamp(hx, bx + h * 0.4, bx + w - h * 0.4), ey = by + h;
  const trail = [[lerp(ex, hx, 0.35), lerp(ey, hy, 0.35), size * 0.22], [lerp(ex, hx, 0.62), lerp(ey, hy, 0.62), size * 0.14], [lerp(ex, hx, 0.85), lerp(ey, hy, 0.85), size * 0.08]];
  g.save(); g.fillStyle = 'rgba(0,0,0,.18)'; g.translate(6, 8); for (const [x, y] of bumps) { g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); g.fill(); } rr(g, bx, by, w, h, h * 0.42); g.fill(); g.restore();
  g.lineWidth = size * 0.14; g.strokeStyle = ink;
  for (const [x, y] of bumps) { g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); g.stroke(); }
  rr(g, bx, by, w, h, h * 0.42); g.stroke();
  g.fillStyle = fill; for (const [x, y] of bumps) { g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); g.fill(); } rr(g, bx, by, w, h, h * 0.42); g.fill();
  for (const [x, y, rad] of trail) { g.beginPath(); g.arc(x, y, rad, 0, Math.PI * 2); g.fillStyle = fill; g.fill(); g.lineWidth = size * 0.07; g.stroke(); }
}

// ---------- one figure in a wide shot. returns head position for tags/bubbles
function figure(g, a, info, t, GY, M, set, sIn = 1.75) {
  const of = outfit(a.who), sd = seedOf(a.who), s = sIn * (a.scale || 1);
  let x = E.W * a.x, pose;
  if (a.from_x != null) {
    const k = ease.out(clamp(t / 1.8)); x = lerp(E.W * a.from_x, E.W * a.x, k);
    pose = k < 0.97 ? walkPose(t * Math.PI * 2 * 0.9) : breathe(posesAt(t - 1.8, [[0, 'stand'], [0.3, a.pose || 'stand']]), t, 1, sd);
  } else pose = breathe(posesAt(t, [[0, 'stand'], [0.25, a.pose || 'stand']]), t, 1, sd);
  const o = { x, y: a.y != null ? E.H * a.y : GY, s, facing: a.facing ?? 1, pose, outfit: of, expr: a.expr || 'neutral', talk: talkOf(info, a.who, t), blink: blinkAt(t, sd), rim: { color: M.rim, dir: RIM[set] || [0, -1] } };
  drawFigure(g, o);
  const [hx, hy, hr] = headPos(o);
  if (speaking(info, a.who, t)) FX.rings(g, hx, hy, t, { r0: hr * 1.3, r1: hr * 2.6, color: S().feature, a: 0.35, count: 2 });
  return { hx, hy, hr, a };
}

function clockLabel(g, str, t) {
  const ui = S().ui, k = ease.outBack(clamp((t - 0.1) / 0.4)); if (k <= 0) return;
  g.save(); g.translate(V(110, 80), V(120, 170)); g.scale(k, k);
  const w = measure(g, str, V(46, 50), FONTS.ui, 900) + 110; rr(g, -20, -42, w, 84, 22); g.fillStyle = 'rgba(12,16,30,.82)'; g.fill(); g.strokeStyle = alpha(ui.gold, 0.5); g.lineWidth = 2; g.stroke();
  FX.clock(g, 22, 0, 26, 7 * 3600 + t * 400, { face: ui.cream });
  text(g, str, 66, 2, { size: V(46, 50), color: ui.gold, font: FONTS.ui, weight: 900, align: 'left', glow: 14, glowColor: alpha(ui.gold, 0.6) });
  g.restore();
}

// LIES TODAY counter, top-right. Ticks up (with a flip + rings) at info.lieAt.
function liesBadge(g, info, t) {
  if (!info.lies) return;
  const ui = S().ui, at = info.lieAt, n = at != null && t < at ? info.lies - 1 : info.lies;
  if (n <= 0) return;
  const d = at != null ? t - at : 9, fy = d > -0.14 && d < 0.14 ? Math.max(0.05, Math.abs(d) / 0.14) : 1;
  const x = E.W - V(250, 200), y = V(120, 170);
  g.save(); g.translate(x, y);
  rr(g, -150, -52, 300, 104, 26); g.fillStyle = 'rgba(12,16,30,.84)'; g.fill(); g.strokeStyle = alpha(ui.accent, 0.8); g.lineWidth = 3; g.stroke();
  text(g, 'LIES TODAY', -40, 2, { size: 30, color: ui.cream, font: FONTS.ui, weight: 900, spacing: 2 });
  g.save(); g.translate(95, 2); g.scale(1, fy); text(g, String(n), 0, 0, { size: 62, color: ui.accent, font: FONTS.ui, weight: 900, glow: 18, glowColor: alpha(ui.accent, 0.7) }); g.restore();
  g.restore();
  if (d >= 0 && d < 0.8) FX.rings(g, x + 95, y, d, { r0: 30, r1: 140, color: ui.accent, a: 0.6, count: 2, speed: 1.6, w: 3 });
}
// a lie coming true: gold flash + rings from the centre
function cameTrue(g, info, t) {
  if (!info.came || t > 1.2) return;
  const ui = S().ui; veil(g, '#ffd35a', 0.35 * clamp(1 - t / 0.6), 'source-over');
  FX.rings(g, E.W / 2, E.H * 0.5, t, { r0: 60, r1: E.W * 0.45, color: ui.gold, a: 0.7 * clamp(1 - t / 1.2), count: 3, speed: 1.2, w: 6 });
}
function overlays(g, info, t) { cameTrue(g, info, t); liesBadge(g, info, t); if (info.clock && info.kind === 'phone') clockLabel(g, info.clock, t); }

// ---------- shot kinds
function wide(g, t, info) {
  const cam = camOf(info, t), set = info.shot.set;
  const { GY, M } = drawSet(g, set, t, cam, {});
  const props = info.props || [], cast = info.cast || [];
  layer(g, cam, 1, (g) => {
    for (const p of props) {
      if (p.kind === 'board') board(g, E.W * p.x, GY, t, M, (p.text || '').toUpperCase(), false);
      if (p.kind === 'dinner_table' && p.layer !== 'front') dinnerTable(g, E.W * p.x, GY, M);
      if (p.kind === 'sign') saleSign(g, E.W * p.x, GY, t, p.x);
      if (p.kind === 'printer') printer(g, E.W * p.x, GY, t, p.broken);
      if (!p.front) prop2(g, p, E.W * p.x, GY, t);
    }
    for (const a of cast) if (a.pose === 'sit') bench(g, E.W * a.x, GY, 1.75 * (a.scale || 1));
    const heads = cast.map(a => figure(g, a, info, t, GY, M, set));
    for (const p of props) if (p.kind === 'dinner_table' && p.layer === 'front') dinnerTable(g, E.W * p.x, GY + 6, M);
    for (const p of props) if (['keys', 'napkin', 'papers', 'broom'].includes(p.kind)) {
      const q = { ...p, front: true }, hp = propAnchor(p, cast, t);
      if (hp) { q.hx = hp[0]; q.hy = hp[1]; }
      prop2(g, q, q.hx ?? E.W * p.x, GY, t);
    }
    for (const h of heads) { hateTag(g, h.hx, h.hy - h.hr * 2.6, h.a, t, 66); mark(g, h.a.mark, h.hx + h.hr * 1.8 * (h.a.facing ?? 1), h.hy - h.hr * 1.4, t, 1); }
    const bs = info.bubbles || [];
    for (const b of bs) { if (bs.some(o => o !== b && o.at > b.at && t >= o.at - 0.05)) continue; const h = heads.find(h => h.a.who === b.who); if (h) speech(g, b, t, h.hx, h.hy - h.hr * 4.2, 46, h.hx < E.W / 2 ? 1 : -1); }
  });
  if (info.tagsky) layer(g, cam, 0.55, (g) => { const r = rng(7); for (let i = 0; i < 26; i++) { const x = r() * E.W, y = GY - 120 - r() * 380, v = String(Math.floor(r() ** 3 * 60)); hateTag(g, x, y, { tag: v }, t - 0.3 - i * 0.09, 34 + r() * 14); } });
  FX.dust(g, t, { count: 40, a: 0.35, seed: info.idx });
  if (info.clock) clockLabel(g, info.clock, t);
}

function faceShot(g, t, info) {
  const cam = camOf(info, t), set = info.shot.set, a = info.closeup, sg = info.idx % 2 ? 1 : -1;
  const M = mood(MOOD[set] || 'dusk');
  blurLayer(g, 14, (g) => drawSet(g, set, t, { z: 1.6, x: sg * 220 + t * 6 * sg - view.orbit * 700, y: -150 - view.pitch * 500, r: cam.r * 0.5 }, {})); veil(g, '#ffffff', 0.08);
  const of = outfit(a.who), sd = seedOf(a.who), hasB = (info.bubbles || []).length > 0, facing = a.facing ?? 1;
  const r = V(250, 280), cx = E.W * (hasB ? (facing > 0 ? 0.36 : 0.36) : 0.5), cy = E.H * V(0.66, 0.6);
  layer(g, cam, 1, (g) => {
    const rd = RIM[set] || [0, -1];
    glow(g, cx + rd[0] * r * 1.2, cy - r * 0.8, r * 2.2, M.rim, 0.18);
    bigFace(g, cx, cy, r, { outfit: of, expr: a.expr || 'neutral', talk: talkOf(info, a.who, t), blink: blinkAt(t, sd), look: [facing * 0.25, -0.05], rimColor: M.rim, rimSide: rd[0] >= 0 ? 1 : -1, tilt: Math.sin(t * 0.6 + sd) * 0.015 });
    if (a.earbuds) for (const sx of [-1, 1]) { circle(g, cx + sx * r * 1.0, cy + r * 0.05, r * 0.13, '#ffffff'); seg(g, [[cx + sx * r * 1.0, cy + r * 0.12], [cx + sx * r * 0.98, cy + r * 0.45]], r * 0.07, '#ffffff'); }
    if (a.earbuds) { const r2 = rng(2); for (let i = 0; i < 4; i++) { const ph = (t * 0.7 + i * 0.25) % 1; text(g, i % 2 ? '♪' : '♫', cx + (i % 2 ? 1 : -1) * r * (1.2 + ph * 0.5), cy - r * ph * 1.2, { size: 60, color: S().ui.gold, font: FONTS.ui, weight: 900, alpha: 1 - ph }); } }
    if (speaking(info, a.who, t)) FX.rings(g, cx, cy, t, { r0: r * 1.1, r1: r * 1.6, color: S().feature, a: 0.18, count: 2 });
    hateTag(g, cx, cy - r * 1.42, a, t, 92);
    if (a.label && /news/i.test(a.label)) { const k = ease.out(clamp((t - 0.1) / 0.35)), y = E.H - V(150, 260), x0 = -E.W * 0.6 * (1 - k);
      g.save(); g.translate(x0, 0); rr(g, 60, y - 50, 520, 100, 14); g.fillStyle = '#d6302a'; g.fill(); text(g, 'BREAKING NEWS', 320, y + 2, { size: 50, color: '#fff', font: FONTS.ui, weight: 900, spacing: 3 });
      rr(g, 580, y - 40, 820, 80, 12); g.fillStyle = 'rgba(12,16,30,.88)'; g.fill(); text(g, (a.news || 'LIVE').toUpperCase(), 990, y + 2, { size: 40, color: S().ui.cream, font: FONTS.ui, weight: 900, spacing: 2 }); g.restore(); }
    else if (a.label) text(g, a.label.toUpperCase(), cx, cy + r * 1.05, { size: V(30, 34), color: S().ui.cream, font: FONTS.ui, weight: 900, spacing: 4, alpha: ease.out(clamp((t - 0.2) / 0.4)) * 0.85 });
    for (const b of info.bubbles || []) speech(g, b, t, cx + r * 0.75, cy - r * 0.55, 54, 1);
  });
  FX.dust(g, t, { count: 30, a: 0.3, seed: info.idx, size: 3 });
}

// ---- blueprint icons
const B = () => S().ui.blueprint;
function icon(g, ic, t, cx, cy) {
  const ui = S().ui, kind = typeof ic === 'string' ? ic : ic.kind, txt = ic.text || '', col = ic.color ? ui.accent : null;
  const draw = ease.out(clamp((t - 0.15) / 0.8));
  if (kind === 'crowd') {
    const n = 7, gap = 200;
    for (let i = 0; i < n; i++) {
      const x = cx + (i - 3) * gap, k = ease.outBack(clamp((t - 0.1 - i * 0.07) / 0.4)), hot = col && [1, 3, 6].includes(i);
      if (k <= 0) continue;
      UI.lineFigure(g, { x, y: cy + 210, s: 1.45 * k, color: hot && t > 0.9 ? ui.accent : '#e8f0ff' });
      const tk = clamp((t - 0.6 - i * 0.08) / 0.3);
      if (tk > 0) { const v = ic.say || (hot ? '!' : (col ? '' : '...')); if (v) { g.save(); g.globalAlpha *= tk; const bw = Math.max(68, measure(g, v, 34, FONTS.ui, 900) + 30); rr(g, x - bw / 2, cy - 170, bw, 50, 14); g.fillStyle = 'rgba(14,10,20,.9)'; g.fill(); g.strokeStyle = hot ? ui.accent : B(); g.lineWidth = 2; g.stroke(); text(g, v, x, cy - 144, { size: 34, color: hot ? ui.accent : ui.gold, font: FONTS.ui, weight: 900 }); g.restore(); } }
      if (hot && t > 0.9) glow(g, x, cy + 40, 120, ui.accent, 0.25 * clamp((t - 0.9) / 0.4));
    }
  } else if (kind === 'xstamp') {
    const w = 520, h = 200; g.save(); g.globalAlpha *= draw; rr(g, cx - w / 2, cy - h / 2, w, h, 18); g.strokeStyle = B(); g.lineWidth = 4; g.stroke();
    const flipped = ic.flip && t > 1.1, fy = ic.flip && Math.abs(t - 1.1) < 0.15 ? Math.max(0.05, Math.abs(t - 1.1) / 0.15) : 1;
    g.save(); g.translate(cx, cy + 4); g.scale(1, fy); text(g, flipped ? ic.flip : txt, 0, 0, { size: 92, color: flipped ? ui.gold : '#e8f0ff', font: FONTS.title, weight: 700, spacing: 6, glow: flipped ? 30 : 0, glowColor: alpha(ui.gold, 0.7) }); g.restore(); g.restore();
    if (ic.flip) { if (flipped) glow(g, cx, cy, 340, ui.gold, 0.25 * clamp((t - 1.1) / 0.3)); }
    const k = ic.flip ? 0 : ease.outBack(clamp((t - 0.7) / 0.3)); if (k > 0) { g.save(); g.translate(cx, cy); g.scale(k * 1.0, k * 1.0); g.rotate(-0.08); seg(g, [[-200, -130], [200, 130]], 26, ui.accent); seg(g, [[200, -130], [-200, 130]], 26, ui.accent); g.restore(); glow(g, cx, cy, 300, ui.accent, 0.2 * k); }
  } else if (kind === 'gauge') {
    const R = 250, a0 = Math.PI, a1 = Math.PI * 2; g.lineWidth = 34; g.lineCap = 'butt';
    const zones = [[0, 0.5, ui.good], [0.5, 0.78, ui.gold], [0.78, 1, ui.accent]];
    for (const [z0, z1, c] of zones) { g.strokeStyle = alpha(c, 0.85); g.beginPath(); g.arc(cx, cy + 120, R, a0 + (a1 - a0) * z0, a0 + (a1 - a0) * Math.min(z1, z0 + (z1 - z0) * clamp(draw * 1.4))); g.stroke(); }
    const v = 0.12 + 0.8 * ease.inOut(clamp((t - 0.6) / 1.4)) + Math.sin(t * 9) * 0.01, ang = a0 + (a1 - a0) * v;
    seg(g, [[cx, cy + 120], [cx + Math.cos(ang) * R * 0.85, cy + 120 + Math.sin(ang) * R * 0.85]], 10, '#e8f0ff'); circle(g, cx, cy + 120, 18, '#e8f0ff');
    text(g, txt, cx, cy + 200, { size: 52, color: ui.cream, font: FONTS.ui, weight: 900, spacing: 6, alpha: draw });
  } else if (kind === 'phone') {
    const w = 640, h = 600, x0 = cx - w / 2, y0 = cy - h / 2 + 20; rr(g, x0, y0, w, h, 46); g.fillStyle = '#0d1424'; g.fill(); g.strokeStyle = B(); g.lineWidth = 5; g.stroke();
    rr(g, cx - 50, y0 + 18, 100, 16, 8); g.fillStyle = alpha(B(), 0.5); g.fill();
    const lines = txt.split(/(?<=[.?!])\s+/);
    lines.forEach((ln, i) => {
      const k = ease.outBack(clamp((t - 0.35 - i * 0.55) / 0.3)); if (k <= 0) return;
      const fs = 46, bw = Math.min(w - 60, measure(g, ln, fs, FONTS.ui, 900) + 50), by = y0 + 90 + i * 118;
      g.save(); g.translate(x0 + 30, by); g.scale(k, k); rr(g, 0, 0, bw, 92, 28); g.fillStyle = i === 0 && lines.length > 1 && ln.endsWith(':') ? alpha(ui.gold, 0.25) : 'rgba(143,184,232,.2)'; g.fill();
      text(g, ln, 25, 48, { size: fs, color: ln.startsWith('Read') ? ui.accent : '#e8f0ff', font: FONTS.ui, weight: 900, align: 'left' }); g.restore();
    });
    if (t > 0.3 && t < 1.2) { const sh = Math.sin(t * 60) * 5; FX.rings(g, cx + sh, y0, t, { r0: 30, r1: 120, color: ui.gold, a: 0.5 }); }
  } else if (kind === 'heart') {
    g.save(); g.translate(cx, cy + 20); const s = 9 * (1 + 0.04 * Math.sin(t * 7)); g.scale(s, s); g.beginPath();
    g.moveTo(0, 10); g.bezierCurveTo(-24, -6, -12, -26, 0, -14); g.bezierCurveTo(12, -26, 24, -6, 0, 10); g.restore();
    g.save(); g.strokeStyle = ui.accent; g.lineWidth = 8; g.setLineDash([2000]); g.lineDashOffset = 2000 * (1 - draw); g.stroke(); g.restore();
    const k = 0; if (k > 0) { text(g, '6', cx - 330, cy, { size: 120, color: ui.accent, font: FONTS.ui, weight: 900, alpha: k }); seg(g, [[cx - 260, cy], [cx - 200, cy]], 6, alpha(B(), k)); text(g, '5', cx + 330, cy, { size: 120, color: ui.good, font: FONTS.ui, weight: 900, alpha: clamp((t - 1.5) / 0.4), glow: 20, glowColor: alpha(ui.good, 0.6) }); seg(g, [[cx + 200, cy], [cx + 260, cy]], 6, alpha(B(), k)); }
  } else if (kind === 'gears') {
    const gear = (x, y, R, n, rot) => { g.save(); g.translate(x, y); g.rotate(rot); g.strokeStyle = B(); g.lineWidth = 6; g.beginPath(); for (let i = 0; i < n * 2; i++) { const a = (i / (n * 2)) * Math.PI * 2, rr2 = i % 2 ? R : R * 0.82; g.lineTo(Math.cos(a) * rr2, Math.sin(a) * rr2); } g.closePath(); g.stroke(); ring(g, 0, 0, R * 0.3, 6, ui.gold); g.restore(); };
    gear(cx - 130, cy, 170, 12, t * 0.8); gear(cx + 150, cy + 120, 120, 9, -t * 0.8 * 12 / 9 + 0.2);
    if (txt) text(g, txt, cx + 250, cy - 150, { size: 44, color: ui.gold, font: FONTS.ui, weight: 900, alpha: clamp((t - 0.6) / 0.4), glow: 14, glowColor: alpha(ui.gold, 0.6) });
  } else if (kind === 'chart_up') {
    const x0 = cx - 360, y0 = cy + 200, pts = [[0, 0], [160, -60], [320, -40], [480, -200], [700, -380]];
    seg(g, [[x0, y0 - 420], [x0, y0], [x0 + 760, y0]], 4, alpha(B(), 0.7));
    g.strokeStyle = ui.good; g.lineWidth = 10; g.lineCap = 'round'; g.beginPath(); const n = draw * (pts.length - 1);
    g.moveTo(x0, y0); for (let i = 1; i < pts.length; i++) { const f = clamp(n - (i - 1)); if (f <= 0) break; g.lineTo(x0 + lerp(pts[i - 1][0], pts[i][0], f), y0 + lerp(pts[i - 1][1], pts[i][1], f)); } g.stroke();
    if (draw > 0.98) { poly(g, [[x0 + 700, y0 - 410], [x0 + 735, y0 - 360], [x0 + 670, y0 - 362]], ui.good); text(g, 'YOU', x0 + 700, y0 - 450, { size: 40, color: ui.good, font: FONTS.ui, weight: 900 }); }
    const k = clamp((t - 1.0) / 0.4); seg(g, [[x0, y0 - 6], [x0 + 700 * k, y0 - 6]], 8, alpha(ui.accent, 0.8)); if (k > 0.9 && txt) text(g, txt, x0 + 700, y0 - 40, { size: 34, color: ui.accent, font: FONTS.ui, weight: 900 });
  } else if (kind === 'globe') {
    const R = 250, rot = t * 0.25; g.save(); g.globalAlpha *= draw; ring(g, cx, cy, R, 5, B());
    for (let i = -2; i <= 2; i++) { g.beginPath(); g.ellipse(cx, cy, R * Math.abs(Math.cos(rot + i * 0.6)), R, 0, 0, Math.PI * 2); g.strokeStyle = alpha(B(), 0.45); g.lineWidth = 3; g.stroke(); }
    for (const yy of [-0.5, 0, 0.5]) { const w = R * Math.sqrt(1 - yy * yy); seg(g, [[cx - w, cy + yy * R], [cx + w, cy + yy * R]], 3, alpha(B(), 0.45)); }
    g.restore();
    const r = rng(3); for (let i = 0; i < 26; i++) { const a = r() * Math.PI * 2, d = R * (0.2 + r() * 0.75), x = cx + Math.cos(a) * d, y = cy + Math.sin(a) * d, at = 0.5 + r() * 1.4, k = ease.outBack(clamp((t - at) / 0.25));
      if (k <= 0) continue; const sh = t - at < 0.5 ? Math.sin(t * 70) * 3 : 0; g.save(); g.translate(x + sh, y); g.scale(k, k); rr(g, -11, -19, 22, 38, 5); g.fillStyle = '#e8f0ff'; g.fill(); circle(g, 0, -4, 5, ui.gold); g.restore();
      if (t - at < 0.6) FX.rings(g, x, y, t - at, { r0: 10, r1: 46, color: ui.gold, a: 0.5, count: 1, speed: 1.6, w: 2 }); }
  } else if (kind === 'loop') {
    const R = 210, a0 = -Math.PI / 2, sweep = draw * Math.PI * 1.75; g.lineWidth = 22; g.lineCap = 'round'; g.strokeStyle = ui.gold;
    g.beginPath(); g.arc(cx, cy + 20, R, a0, a0 + sweep); g.stroke();
    if (draw > 0.95) { const ea = a0 + sweep, ex = cx + Math.cos(ea) * R, ey = cy + 20 + Math.sin(ea) * R; g.save(); g.translate(ex, ey); g.rotate(ea + Math.PI / 2); poly(g, [[-34, -10], [34, -10], [0, 36]], ui.gold); g.restore(); }
    const pts = [[ic.a || '', -0.5], [ic.b || '', 0.75]];
    for (const [w, a] of pts) text(g, w, cx + Math.cos(a * Math.PI) * (R + 120), cy + 20 + Math.sin(a * Math.PI) * (R + 60), { size: 44, color: ui.cream, font: FONTS.ui, weight: 900, spacing: 4, alpha: clamp((t - 0.6) / 0.4) });
  } else if (kind === 'chart_down') {
    const x0 = cx - 380, y0 = cy + 210, pts = [[0, -380], [150, -330], [300, -360], [440, -200], [560, -230], [760, -20]];
    seg(g, [[x0, y0 - 430], [x0, y0], [x0 + 800, y0]], 4, alpha(B(), 0.7));
    g.strokeStyle = ui.accent; g.lineWidth = 10; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath(); const n = draw * (pts.length - 1);
    g.moveTo(x0 + pts[0][0], y0 + pts[0][1]); for (let i = 1; i < pts.length; i++) { const f = clamp(n - (i - 1)); if (f <= 0) break; g.lineTo(x0 + lerp(pts[i - 1][0], pts[i][0], f), y0 + lerp(pts[i - 1][1], pts[i][1], f)); } g.stroke();
    if (draw > 0.98) { poly(g, [[x0 + 760, y0 + 10], [x0 + 790, y0 - 44], [x0 + 724, y0 - 34]], ui.accent); glow(g, x0 + 760, y0 - 20, 160, ui.accent, 0.25); }
  } else if (kind === 'donut') {
    const k = ease.outBack(clamp((t - 0.2) / 0.45)); g.save(); g.translate(cx, cy + 20); g.scale(k, k);
    g.beginPath(); g.arc(0, 0, 210, 0, Math.PI * 2); g.arc(0, 0, 70, 0, Math.PI * 2, true); g.fillStyle = '#d99a4e'; g.fill('evenodd');
    g.beginPath(); for (let i = 0; i <= 40; i++) { const a = i / 40 * Math.PI * 2, r = 180 + Math.sin(i * 1.7) * 14; g.lineTo(Math.cos(a) * r, Math.sin(a) * r); } g.arc(0, 0, 88, 0, Math.PI * 2, true); g.fillStyle = '#f48fb1'; g.fill('evenodd');
    const r = rng(5), cols = ['#ffffff', '#ffd35a', '#6fd3ff', '#7be07b']; for (let i = 0; i < 34; i++) { const a = r() * Math.PI * 2, d = 105 + r() * 65; g.save(); g.translate(Math.cos(a) * d, Math.sin(a) * d); g.rotate(r() * 3); rr(g, -12, -4, 24, 8, 4); g.fillStyle = cols[i % 4]; g.fill(); g.restore(); }
    g.restore();
  } else if (kind === 'salad') {
    const k = ease.outBack(clamp((t - 0.2) / 0.45)); g.save(); g.translate(cx, cy + 40); g.scale(k, k);
    g.beginPath(); g.ellipse(0, 0, 330, 70, 0, 0, Math.PI * 2); g.fillStyle = '#f4f1ea'; g.fill();
    const r = rng(9); for (let i = 0; i < 16; i++) { const x = -240 + r() * 480, y = -20 + r() * 20, s2 = 50 + r() * 30; g.beginPath(); g.ellipse(x, y - Math.sin(t * 2 + i) * 4, s2, s2 * 0.5, r() - 0.5, 0, Math.PI * 2); g.fillStyle = i % 3 ? '#5fbf4a' : '#3e9a3a'; g.fill(); }
    for (let i = 0; i < 5; i++) circle(g, -160 + i * 80, -40 + (i % 2) * 18, 22, '#e5483a');
    g.beginPath(); g.moveTo(-330, 0); g.quadraticCurveTo(0, 280, 330, 0); g.closePath(); g.fillStyle = '#7fb3e8'; g.fill(); g.strokeStyle = '#e8f0ff'; g.lineWidth = 6; g.stroke();
    g.restore();
  } else if (kind === 'snowglobe') {
    const k = ease.outBack(clamp((t - 0.2) / 0.5)); g.save(); g.translate(cx, cy + 10); g.scale(k, k);
    rr(g, -170, 150, 340, 90, 20); g.fillStyle = '#8a5a3a'; g.fill();
    g.beginPath(); g.arc(0, 0, 200, 0, Math.PI * 2); g.fillStyle = 'rgba(190,225,255,.22)'; g.fill(); g.strokeStyle = '#e8f0ff'; g.lineWidth = 6; g.stroke();
    g.save(); g.beginPath(); g.arc(0, 0, 196, 0, Math.PI * 2); g.clip();
    g.fillStyle = '#ffffff'; g.fillRect(-200, 120, 400, 100);
    poly(g, [[-60, 120], [-60, 30], [0, -30], [60, 30], [60, 120]], '#f2b31a'); rr(g, -20, 70, 40, 50, 4); g.fillStyle = '#8a5a3a'; g.fill();
    const r = rng(11); for (let i = 0; i < 40; i++) { const x = -190 + r() * 380, y = ((r() * 400 + t * (30 + r() * 30)) % 400) - 200; circle(g, x, y, 3 + r() * 4, '#ffffff'); }
    g.restore(); poly(g, [[-120, -120], [-90, -150], [-40, -170]], 'rgba(255,255,255,.4)');
    g.restore(); if (t > 0.6) glow(g, cx, cy, 340, ui.gold, 0.18);
  } else if (kind === 'ring') {
    const k = ease.outBack(clamp((t - 0.2) / 0.5)); g.save(); g.translate(cx, cy + 40); g.scale(k, k);
    rr(g, -170, 20, 340, 150, 20); g.fillStyle = '#7a2230'; g.fill(); rr(g, -150, 40, 300, 30, 10); g.fillStyle = '#5a1622'; g.fill();
    const open = ease.out(clamp((t - 0.5) / 0.5)); g.save(); g.translate(0, 20); g.scale(1, 1 - 2 * open); rr(g, -170, -90, 340, 90, 20); g.fillStyle = '#8a2a38'; g.fill(); g.restore();
    g.lineWidth = 18; g.strokeStyle = ui.gold; g.beginPath(); g.ellipse(0, -20, 70, 80, 0, 0, Math.PI * 2); g.stroke();
    poly(g, [[-40, -110], [40, -110], [55, -140], [0, -175], [-55, -140]], '#dff4ff');
    if (open > 0.5) { glow(g, 0, -140, 160, '#ffffff', 0.5); FX.rings(g, 0, -140, t - 0.8, { r0: 20, r1: 120, color: '#ffffff', a: 0.5, count: 1, speed: 1.2, w: 3 }); }
    g.restore();
  } else if (kind === 'bank') {
    const k = ease.outBack(clamp((t - 0.1) / 0.45)); g.save(); g.translate(cx, cy + 40); g.scale(k, k);
    poly(g, [[-300, -150], [0, -300], [300, -150]], '#e8f0ff'); rr(g, -300, -150, 600, 30, 4); g.fillStyle = '#e8f0ff'; g.fill();
    for (let i = 0; i < 5; i++) if (i !== 2) { rr(g, -250 + i * 125 - 22, -110, 44, 240, 6); g.fillStyle = '#e8f0ff'; g.fill(); }
    rr(g, -60, -40, 120, 170, 8); g.fillStyle = '#0d1424'; g.fill(); rr(g, -330, 130, 660, 40, 6); g.fillStyle = '#e8f0ff'; g.fill();
    text(g, 'BANK', 0, -190, { size: 54, color: '#1d2140', font: FONTS.ui, weight: 900, spacing: 6 }); g.restore();
    const r = rng(6); for (let i = 0; i < 18; i++) { const st = 0.7 + r() * 1.2, ph = clamp((t - st) / 1.1); if (ph <= 0 || ph >= 1) continue; const a = -Math.PI / 2 + (r() - 0.5) * 2.4; g.save(); g.translate(cx + Math.cos(a) * 520 * ph, cy + 60 + Math.sin(a) * 380 * ph); g.rotate(ph * 6 + i); rr(g, -34, -18, 68, 36, 4); g.fillStyle = ui.good; g.fill(); text(g, '$', 0, 2, { size: 26, color: '#ffffff', font: FONTS.ui, weight: 900 }); g.restore(); }
  } else if (kind === 'traffic') {
    seg(g, [[cx - 700, cy + 180], [cx + 700, cy + 180]], 8, alpha(B(), 0.7)); for (let i = 0; i < 6; i++) seg(g, [[cx - 680 + i * 280, cy + 180], [cx - 680 + i * 280, cy + 300]], 6, alpha(B(), 0.5));
    const r = rng(8), n = Math.floor(clamp(t / 2.2) * 30);
    for (let i = 0; i < n; i++) { const row = i % 3, col = Math.floor(i / 3), x = cx - 640 + col * 132 + (row % 2) * 40, y = cy + 120 - row * 110; rr(g, x - 54, y - 34, 108, 56, 14); g.fillStyle = ['#e8f0ff', ui.gold, '#9fd0f5'][Math.floor(r() * 3)]; g.fill(); circle(g, x + 50, y - 4, 8, ui.accent); }
  } else if (kind === 'carmap') {
    const pts = [[-640, 140], [-330, -40], [-20, 120], [290, -80], [600, 30]];
    g.setLineDash([18, 16]); g.strokeStyle = alpha(B(), 0.7); g.lineWidth = 6; g.beginPath(); pts.forEach(([x, y], i) => i ? g.lineTo(cx + x, cy + y) : g.moveTo(cx + x, cy + y)); g.stroke(); g.setLineDash([]);
    const hop = clamp((t - 0.3) / 3.4) * (pts.length - 1), hi = Math.min(pts.length - 2, Math.floor(hop)), f = ease.inOut(hop - hi);
    pts.forEach(([x, y], i) => { const on = hop >= i - 0.01; circle(g, cx + x, cy + y - 30, 34, on ? ui.gold : alpha(B(), 0.5)); text(g, String(i + 1), cx + x, cy + y - 28, { size: 34, color: '#1d2140', font: FONTS.ui, weight: 900 }); });
    const a = pts[hi], b = pts[hi + 1], px = cx + lerp(a[0], b[0], f), py = cy + lerp(a[1], b[1], f) - 120 - Math.sin(f * Math.PI) * 90;
    rr(g, px - 70, py - 30, 140, 56, 16); g.fillStyle = ui.accent; g.fill(); rr(g, px - 40, py - 56, 80, 32, 10); g.fill(); circle(g, px - 40, py + 26, 16, '#e8f0ff'); circle(g, px + 40, py + 26, 16, '#e8f0ff');
  } else if (kind === 'bus') {
    const R = 260; ring(g, cx, cy + 40, R, 6, alpha(B(), 0.5)); const a = t * 1.4;
    g.save(); g.translate(cx + Math.cos(a) * R, cy + 40 + Math.sin(a) * R); g.rotate(a + Math.PI / 2); rr(g, -110, -50, 220, 100, 20); g.fillStyle = ui.gold; g.fill(); for (let i = 0; i < 4; i++) { rr(g, -90 + i * 48, -34, 36, 34, 6); g.fillStyle = '#1d2140'; g.fill(); } g.restore();
    const r = rng(12); for (let i = 0; i < 8; i++) { const at = 0.3 + i * 0.25, k = ease.outBack(clamp((t - at) / 0.25)); if (k <= 0) continue; const an = r() * Math.PI * 2, x = cx + Math.cos(an) * 470, y = cy + 40 + Math.sin(an) * 290; g.save(); g.translate(x, y); g.scale(k, k); rr(g, -70, -30, 140, 60, 18); g.fillStyle = 'rgba(14,10,20,.9)'; g.fill(); g.strokeStyle = ui.accent; g.lineWidth = 3; g.stroke(); text(g, 'STOP!', 0, 2, { size: 32, color: ui.accent, font: FONTS.ui, weight: 900 }); g.restore(); }
  } else if (kind === 'prison') {
    rr(g, cx - 330, cy - 220, 660, 460, 12); g.strokeStyle = B(); g.lineWidth = 8; g.stroke();
    const open = ease.inOut(clamp((t - 0.7) / 0.8)); for (let i = 0; i < 7; i++) { const x = cx - 280 + i * 94 + (i >= 3 ? open * 260 * (i - 2) / 4 : 0); if (x > cx + 330) continue; seg(g, [[x, cy - 210], [x, cy + 230]], 14, '#e8f0ff'); }
    for (let i = 0; i < 4; i++) { const k = clamp((t - 1.3 - i * 0.25) / 1.4); if (k <= 0) continue; UI.lineFigure(g, { x: cx - 60 + i * 50 + k * 700, y: cy + 230, s: 1.2, color: ui.gold }); }
  } else if (kind === 'plane') {
    const k = ease.inOut(clamp((t - 0.2) / 2.2)), x0 = cx - 620, x1 = cx + 560, px = lerp(x0, x1, k), py = cy + 120 - Math.sin(k * Math.PI) * 300;
    g.setLineDash([16, 14]); g.strokeStyle = alpha(B(), 0.6); g.lineWidth = 5; g.beginPath(); for (let i = 0; i <= 40; i++) { const u = i / 40 * k; g.lineTo(lerp(x0, x1, u), cy + 120 - Math.sin(u * Math.PI) * 300); } g.stroke(); g.setLineDash([]);
    circle(g, x1, cy + 150, 22, ui.gold); text(g, txt, x1, cy + 220, { size: 52, color: ui.gold, font: FONTS.ui, weight: 900, spacing: 4, glow: k > 0.95 ? 20 : 0, glowColor: alpha(ui.gold, 0.7) });
    g.save(); g.translate(px, py); g.rotate(-Math.cos(k * Math.PI) * 0.5); rr(g, -90, -18, 180, 36, 18); g.fillStyle = '#e8f0ff'; g.fill(); poly(g, [[-20, 0], [30, 0], [-30, -90]], '#e8f0ff'); poly(g, [[-20, 0], [30, 0], [-30, 90]], '#e8f0ff'); poly(g, [[-90, 0], [-70, 0], [-100, -50]], '#e8f0ff'); g.restore();
  } else if (kind === 'napkin') {
    const k = ease.outBack(clamp((t - 0.1) / 0.45)); g.save(); g.translate(cx, cy + 20); g.rotate(-0.05); g.scale(k, k);
    rr(g, -360, -230, 720, 460, 14); g.fillStyle = '#ffffff'; g.fill(); g.strokeStyle = '#d8dbe3'; g.lineWidth = 4; for (let i = 1; i < 4; i++) { g.beginPath(); g.moveTo(-360, -230 + i * 115); g.lineTo(360, -230 + i * 115); g.stroke(); }
    text(g, txt, 0, -40, { size: 56, color: '#1d2140', font: FONTS.title, weight: 700 });
    const sg2 = clamp((t - 0.7) / 0.8); g.strokeStyle = '#1d2140'; g.lineWidth = 6; g.beginPath(); for (let i = 0; i <= 40 * sg2; i++) { const u = i / 40; g.lineTo(-200 + u * 400, 110 + Math.sin(u * 20) * 26 * (1 - u * 0.5)); } g.stroke();
    g.restore();
  } else if (kind === 'pizza') {
    const k = ease.outBack(clamp((t - 0.1) / 0.45)); g.save(); g.translate(cx - 200, cy + 30); g.scale(k, k); circle(g, 0, 0, 230, '#d99a4e'); circle(g, 0, 0, 200, '#f2c94c');
    const r = rng(3); for (let i = 0; i < 12; i++) { const a = r() * 6.28, d = r() * 160; circle(g, Math.cos(a) * d, Math.sin(a) * d, 22, '#c8402e'); } for (let i = 0; i < 6; i++) seg(g, [[0, 0], [Math.cos(i * 1.047) * 230, Math.sin(i * 1.047) * 230]], 5, '#b07a30'); g.restore();
    const n = Math.floor(ease.in(clamp((t - 0.3) / 2.5)) * 40000000); text(g, n.toLocaleString('en-US'), cx + 330, cy - 10, { size: 84, color: ui.gold, font: FONTS.ui, weight: 900 }); text(g, 'ORDERS', cx + 330, cy + 80, { size: 44, color: ui.cream, font: FONTS.ui, weight: 900, spacing: 6 });
  } else if (kind === 'tv') {
    const W = 760, H = 460; rr(g, cx - W / 2 - 24, cy - H / 2 - 24, W + 48, H + 48, 30); g.fillStyle = '#0a0d18'; g.fill(); g.strokeStyle = B(); g.lineWidth = 5; g.stroke();
    if (ic.off) { const k = clamp((t - 0.6) / 0.35); if (k < 1) { rr(g, cx - W / 2, cy - H / 2 * (1 - k), W, H * (1 - k) + 4, 10); g.fillStyle = '#9fd0f5'; g.fill(); } if (k >= 1 && t < 1.3) circle(g, cx, cy, 10 * (1 - (t - 0.95) / 0.35), '#ffffff'); }
    else { rr(g, cx - W / 2, cy - H / 2, W, H, 10); g.fillStyle = Math.floor(t * 3) % 2 ? '#3a7ae0' : '#d6302a'; g.fill(); const words = ['BUY THIS', 'VOTE FOR ME', txt || 'QUIT YOUR JOB']; const w = words[Math.min(2, Math.floor(t / 1.4))]; text(g, w, cx, cy + 8, { size: 84, color: '#ffffff', font: FONTS.title, weight: 700 }); for (let i = 0; i < 12; i++) { g.fillStyle = 'rgba(255,255,255,.06)'; g.fillRect(cx - W / 2, cy - H / 2 + ((i * 40 + t * 300) % H), W, 6); } }
    seg(g, [[cx - 120, cy + H / 2 + 24], [cx - 180, cy + H / 2 + 90]], 10, B()); seg(g, [[cx + 120, cy + H / 2 + 24], [cx + 180, cy + H / 2 + 90]], 10, B());
  } else if (kind === 'earbuds') {
    for (const sx of [-1, 1]) { const x = cx + sx * 200, y = cy; circle(g, x, y, 90, '#e8f0ff'); rr(g, x - 26, y + 40, 52, 190, 26); g.fillStyle = '#e8f0ff'; g.fill(); circle(g, x + sx * 10, y - 6, 34, '#9aa3b5'); }
    for (let i = 0; i < 10; i++) { const ph = (t * 0.6 + i * 0.1) % 1, x = cx + (i % 2 ? 1 : -1) * (300 + ph * 300), y = cy - ph * 300 + Math.sin(i) * 40; text(g, i % 2 ? '♪' : '♫', x, y, { size: 80, color: ui.gold, font: FONTS.ui, weight: 900, alpha: 1 - ph }); }
  } else if (kind === 'house') {
    const k = ease.outBack(clamp((t - 0.1) / 0.45)); g.save(); g.translate(cx, cy + 60); g.scale(k, k);
    poly(g, [[-330, -100], [0, -330], [330, -100]], alpha(B(), 0.9)); rr(g, -280, -100, 560, 330, 8); g.strokeStyle = B(); g.lineWidth = 8; g.stroke(); rr(g, -220, -50, 440, 200, 8); g.fillStyle = 'rgba(255,214,120,.25)'; g.fill(); g.restore();
    for (let i = 0; i < 5; i++) { const kk = ease.outBack(clamp((t - 0.5 - i * 0.15) / 0.3)); if (kk > 0) UI.lineFigure(g, { x: cx - 160 + i * 80, y: cy + 210, s: (i > 2 ? 0.8 : 1.1) * kk, color: ui.gold }); }
    const pk = clamp((t - 1.4) / 1); if (pk > 0) { rr(g, cx - 210, cy + 10, 420 * pk, 40, 6); g.fillStyle = alpha('#f48fb1', 0.8); g.fill(); }
  } else if (kind === 'text') {
    const k = ease.outBack(clamp((t - 0.1) / 0.4)); text(g, txt, cx, cy + 20, { size: 360 * k + 1, color: ui.gold, font: FONTS.title, weight: 700, glow: 50, glowColor: alpha(ui.gold, 0.7) });
  }
}

function card(g, t, info) {
  const z = 1 + 0.04 * ease.inOut(clamp(t / info.dur)), cam = { z, x: 0 };
  navy(g);
  layer(g, cam, 1, (g) => {
    if (info.heading) richLine(g, info.heading, E.W / 2, V(150, 260), V(78, 84), { a: ease.out(clamp(t / 0.3)) });
    icon(g, info.icon || 'crowd', t, E.W / 2, E.H * 0.56);
  });
  FX.dust(g, t, { count: 25, a: 0.18, color: '#bcd6ff', seed: info.idx });
  cameTrue(g, info, t);
}

function numberCard(g, t, info) {
  const ui = S().ui, [big, small] = (info.icon.text || '').split('|'), k = ease.outBack(clamp((t - 0.05) / 0.4));
  navy(g);
  layer(g, { z: 1 + 0.05 * clamp(t / info.dur) }, 1, (g) => {
    const al = !!info.alarm, flick = al && Math.floor(t * 2) % 2 === 1 ? 0.75 : 1;
    text(g, big, E.W / 2, E.H * 0.47, { size: 300 * k + 1, color: al ? ui.accent : ui.gold, font: FONTS.ui, weight: 900, glow: 60, glowColor: alpha(al ? ui.accent : ui.gold, 0.7), alpha: flick });
    text(g, small, E.W / 2, E.H * 0.72, { size: 70, color: ui.cream, font: FONTS.title, weight: 700, spacing: 12, alpha: clamp((t - 0.4) / 0.3) });
  });
}

function titleShot(g, t, info) {
  const set = info.shot.set, cam = camOf(info, t), sg = info.idx % 2 ? 1 : -1;
  if (info.cast) {           // shot 1: the set sharp, hero + title in the sky
    const { GY, M } = drawSet(g, set, t, cam, {});
    layer(g, cam, 1, (g) => { for (const a of info.cast) { const h = figure(g, a, info, t, GY, M, set, 1.6); hateTag(g, h.hx, h.hy - h.hr * 3.0, { ...a, tag: t > 1.2 ? '?' : null }, t - 1.2, 70); } });
    FX.dust(g, t, { count: 40, a: 0.35 });
    richLine(g, info.title, E.W / 2, V(150, 300), V(84, 80), { paper: true, a: ease.out(clamp((t - 0.3) / 0.5)) * clamp((info.dur - t) / 0.3) });
    return;
  }
  paper(g);
  if (info.glitch) { const gl = Math.floor(t * 18) % 5 === 0 && t < 0.8; if (gl) { g.save(); g.fillStyle = 'rgba(204,46,51,.12)'; g.fillRect(0, E.H * ((t * 7) % 1), E.W, 60); g.restore(); } }
  const k = ease.outBack(clamp(t / 0.45)), z = 0.9 + 0.1 * k + 0.03 * t;
  g.save(); g.translate(E.W / 2, E.H / 2); g.scale(z, z); g.translate(-E.W / 2, -E.H / 2);
  richLine(g, info.title, E.W / 2 + (info.glitch && t < 0.8 ? Math.sin(t * 90) * 8 : 0), E.H / 2, V(110, 96), { paper: true, a: clamp(t / 0.25) * clamp((info.dur - t) / 0.25) });
  g.restore();
}

function photo(g, t, info) {
  const ui = S().ui, sg = 1;
  g.fillStyle = radGrad(g, E.W / 2, E.H / 2, 0, E.W * 0.7, ['#f6c27c', '#df8f46']); g.fillRect(-E.W, -E.H, E.W * 3, E.H * 3);
  const z = 1 + 0.06 * ease.inOut(clamp(t / info.dur));
  g.save(); g.translate(E.W / 2, E.H / 2); g.scale(z, z); g.rotate(-0.04 + 0.01 * t);
  const w = 620, h = 700; g.fillStyle = 'rgba(0,0,0,.35)'; rr(g, -w / 2 + 14, -h / 2 + 18, w, h, 8); g.fill();
  rr(g, -w / 2, -h / 2, w, h, 8); g.fillStyle = '#f2ece0'; g.fill();
  const iw = w - 60, ih = h - 170, ix = -iw / 2, iy = -h / 2 + 30;
  g.save(); g.beginPath(); g.rect(ix, iy, iw, ih); g.clip();
  const M = mood('golden'); g.fillStyle = linGrad(g, 0, iy, 0, iy + ih, M.sky); g.fillRect(ix, iy, iw, ih);
  FX.sun(g, ix + iw * 0.5, iy + ih * 0.62, 50, '#fff3dc', M.key, 3);
  g.fillStyle = shade(M.dark, 0.1); g.fillRect(ix, iy + ih * 0.78, iw, ih);
  for (const [who, dx, f] of [[(info.icon.who || ['you'])[0], -70, 1], [(info.icon.who || ['you', 'sam'])[1], 70, -1]]) drawFigure(g, { x: dx, y: iy + ih * 0.84, s: 1.25, facing: f, outfit: { ...outfit(who), kid: !info.icon.adult }, pose: POSES.relaxed, expr: 'happy', rim: { color: M.rim, dir: [0, -1] } });
  circle(g, 0, iy + ih * 0.84 - 250, 0, '#fff');
  g.restore();
  text(g, info.icon.text, 0, h / 2 - 68, { size: 50, color: '#3a2a30', font: FONTS.title, weight: 700, italic: false });
  g.restore();
  FX.dust(g, t, { count: 30, a: 0.3 });
}

function mirrorShot(g, t, info) {
  const cam = camOf(info, t), set = 'bathroom', [real, refl] = info.cast, mp = (info.props || []).find(p => p.kind === 'mirror');
  const mx = E.W * (mp?.x ?? 0.7);
  const { GY, M } = SETS.bathroom(g, info.freeze ? 0 : t, cam, { mirrorX: mx });
  layer(g, cam, 1, (g) => {
    mirror(g, mx, GY, M, (g, x, top, w, h) => {
      drawFigure(g, { x: x - 30, y: top + h * 0.42 + 500, s: 2.4, facing: -1, pose: breathe(POSES.stand, info.freeze ? 0 : t, 1, 3), outfit: outfit('you'), expr: refl.expr, blink: !info.freeze && blinkAt(t, 9), rim: { color: M.rim, dir: [0.7, -0.7] } });
      veil(g, '#4a5a90', 0.15);
    });
    const h = figure(g, { ...real, x: 0.36, pose: 'stand' }, info, info.freeze ? 0 : t, GY, M, set, 2.0);
    hateTag(g, h.hx, h.hy - h.hr * 2.6, real, t, 70);
  });
  if (info.freeze) {
    veil(g, '#7aa0ff', 0.14, 'source-over'); FX.drops(g, t, { count: 60, rMin: 2, rMax: 9, drift: 2, color: '#5d86c4' });
    FX.rings(g, mx - 30, GY - 560, t, { r0: 60, r1: 300, color: '#3d5f9a', a: 0.5, speed: 0.6, w: 3 });
  }
}

function endShot(g, t, info) {
  const ui = S().ui; paper(g);
  richLine(g, info.title || 'Part *two*?', E.W / 2, 170, 110, { paper: true, a: ease.out(clamp((t - 0.1) / 0.5)) });
  const sp = ease.outBack(clamp((t - 0.6) / 0.5)); g.save(); g.translate(E.W / 2, 330); g.scale(sp, sp); rr(g, -170, -44, 340, 88, 44); g.fillStyle = '#e0302a'; g.fill();
  poly(g, [[-120, -18], [-120, 18], [-90, 0]], '#fff'); text(g, 'SUBSCRIBE', 30, 2, { size: 38, color: '#fff', font: FONTS.ui, weight: 900, spacing: 2 }); g.restore();
  const cast = info.cast || ['you'], gap = 170, y0 = E.H - 150;
  g.fillStyle = '#d8d3c8'; g.fillRect(-E.W, y0, E.W * 3, E.H);
  cast.forEach((id, i) => { const k = ease.out(clamp((t - 0.3 - i * 0.08) / 0.4)); drawFigure(g, { x: E.W / 2 - 120 + (i - 3.5) * gap, y: y0 + (1 - k) * 40, s: 1.1, facing: 1, outfit: outfit(id), pose: breathe(POSES.relaxed, t, 1, i), expr: id === 'you' ? 'worried' : 'smile', alpha: k, blink: blinkAt(t, i * 7), rim: { color: '#eda33d', dir: [0, -1] } }); });
  const k = ease.inOut(clamp((t - 1) / 3));
  FX.door(g, { x: E.W - 300, y: y0, w: 150, h: 300, color: '#7a4f36', open: 0.1 + 0.3 * k, light: '#ffd59a' });
  text(g, "WHO DO YOU SAY YES TO?", E.W - 225, y0 - 340, { size: 32, color: ui.red, font: FONTS.ui, weight: 900, alpha: clamp((t - 1.2) / 0.5) });
}
// ---------- phone insert: a hand holds the phone over the blurred set. icon = {from, text}
function phoneShot(g, t, info) {
  const ui = S().ui, set = info.shot.set, sg = info.idx % 2 ? 1 : -1, ic = info.icon || {};
  blurLayer(g, 16, (g) => drawSet(g, set, t, { z: 1.5, x: sg * 160 + t * 8 * sg, y: -120 }, {})); veil(g, '#ffffff', 0.12);
  const from = ic.from || '', msg = ic.text || '', out = /^To:/i.test(from), notif = /new message/i.test(msg);
  const k = ease.out(clamp(t / 0.35)), z = 1 + 0.05 * ease.inOut(clamp(t / info.dur));
  const buzz = t < 0.9 && !out ? Math.sin(t * 80) * 6 * (1 - t / 0.9) : 0;
  const W = 660, H = 1180, cx = E.W / 2 + buzz, cy = E.H * 0.66 + (1 - k) * 260;
  g.save(); g.translate(cx, cy); g.scale(z, z); g.rotate(-0.03 * sg);
  g.fillStyle = 'rgba(0,0,0,.18)'; rr(g, -W / 2 + 18, -H / 2 + 24, W, H, 70); g.fill();
  rr(g, -W / 2, -H / 2, W, H, 70); g.fillStyle = '#16161c'; g.fill();
  const sx = -W / 2 + 22, sy = -H / 2 + 22, sw = W - 44, sh = H - 44;
  rr(g, sx, sy, sw, sh, 52); g.fillStyle = '#f7f7fa'; g.fill();
  rr(g, -70, sy + 14, 140, 34, 17); g.fillStyle = '#16161c'; g.fill();
  // header
  g.fillStyle = '#ececf1'; g.fillRect(sx, sy + 66, sw, 136);
  const name = from.replace(/^From:\s*/i, '').replace(/^To:\s*/i, '');
  circle(g, 0, sy + 104, 26, /you/i.test(name.split('·')[0]) ? ui.accent : '#9aa3b5');
  text(g, (name.split('·')[0] || '').trim(), 0, sy + 156, { size: 38, color: '#121214', font: FONTS.ui, weight: 900 });
  if (name.includes('·')) text(g, name.split('·')[1].trim().toUpperCase(), 0, sy + 184, { size: 24, color: ui.accent, font: FONTS.ui, weight: 900, spacing: 2 });
  if (notif) {
    const nk = ease.outBack(clamp((t - 0.25) / 0.35)); g.save(); g.translate(0, sy + 330); g.scale(nk, nk);
    rr(g, -sw / 2 + 24, -70, sw - 48, 140, 30); g.fillStyle = '#ffffff'; g.fill(); g.strokeStyle = 'rgba(0,0,0,.12)'; g.lineWidth = 2; g.stroke();
    rr(g, -sw / 2 + 50, -38, 76, 76, 18); g.fillStyle = ui.good; g.fill(); text(g, '✉', -sw / 2 + 88, 2, { size: 40, color: '#fff', font: FONTS.ui });
    text(g, msg, -sw / 2 + 150, -8, { size: 40, color: '#121214', font: FONTS.ui, weight: 900, align: 'left' });
    text(g, /^Sent/.test(msg) ? '' : 'tap to open', -sw / 2 + 150, 30, { size: 26, color: '#7a7a88', font: FONTS.ui, weight: 700, align: 'left' });
    g.restore();
  } else if (msg) {
    const fs = 58, maxW = sw - 90, words = msg.split(' '), lines = []; let cur = '';
    for (const w of words) { const tryS = cur ? cur + ' ' + w : w; if (measure(g, tryS, fs, FONTS.ui, 800) > maxW - 40 && cur) { lines.push(cur); cur = w; } else cur = tryS; }
    if (cur) lines.push(cur);
    const bw = Math.min(maxW, Math.max(...lines.map(l => measure(g, l, fs, FONTS.ui, 800))) + 56), bh = lines.length * fs * 1.25 + 40;
    const bx = out ? sx + sw - 30 - bw : sx + 30, by = sy + 250, bk = ease.outBack(clamp((t - 0.3) / 0.3));
    g.save(); g.translate(bx + (out ? bw : 0), by + bh); g.scale(bk, bk); g.translate(-(bx + (out ? bw : 0)), -(by + bh));
    rr(g, bx, by, bw, bh, 34); g.fillStyle = out ? '#2f7cf6' : '#e3e3ea'; g.fill();
    const red = /need to talk|RED\?\?/i.test(msg) && !out;
    lines.forEach((l, i) => text(g, l, bx + 28, by + 20 + fs * 0.62 + i * fs * 1.25, { size: fs, color: out ? '#fff' : (red ? '#c4262c' : '#121214'), font: FONTS.ui, weight: 800, align: 'left' }));
    g.restore();
    text(g, out ? 'Delivered' : 'Now', out ? bx + bw - 6 : bx + 6, by + bh + 26, { size: 20, color: '#8a8a96', font: FONTS.ui, weight: 700, align: out ? 'right' : 'left', alpha: clamp((t - 0.6) / 0.3) });
  }
  // input bar (+ blinking caret when typing / deleted)
  rr(g, sx + 26, sy + sh - 100, sw - 52, 64, 32); g.strokeStyle = '#c9c9d4'; g.lineWidth = 3; g.stroke();
  if (out && !msg && Math.floor(t * 2.5) % 2 === 0) { g.fillStyle = '#2f7cf6'; g.fillRect(sx + 56, sy + sh - 86, 4, 36); }
  g.restore();
  // thumb
  const hx = cx + W * 0.32, hy = cy + H * 0.36 + (1 - k) * 200;
  g.save(); g.translate(hx, hy); g.rotate(-0.5); rr(g, -46, -40, 92, 260, 46); g.fillStyle = S().ink; g.fill(); g.restore();
  g.save(); g.translate(cx + W * 0.5 + 40, cy + H * 0.2 + (1 - k) * 200); rr(g, -70, -80, 160, 520, 70); g.fillStyle = S().ink; g.fill(); g.restore();
}

function saleSign(g, x, GY, t, seed) {
  const k = ease.outBack(clamp((t - 0.15 - (seed % 0.3)) / 0.35)); if (k <= 0) return;
  g.save(); g.translate(x, GY - 10); g.scale(k, k);
  seg(g, [[0, 0], [0, -230]], 9, '#5a3c2a'); seg(g, [[-6, -210], [110, -210]], 8, '#5a3c2a');
  rr(g, -10, -196, 200, 110, 8); g.fillStyle = '#ffffff'; g.fill(); g.strokeStyle = '#c4262c'; g.lineWidth = 6; g.stroke();
  text(g, 'FOR', 90, -168, { size: 30, color: '#c4262c', font: FONTS.ui, weight: 900 }); text(g, 'SALE', 90, -122, { size: 44, color: '#c4262c', font: FONTS.ui, weight: 900 });
  g.restore();
}
function printer(g, x, GY, t, broken) {
  seg(g, [[x - 120, GY - 150], [x - 120, GY]], 10, '#6b6f7a'); seg(g, [[x + 120, GY - 150], [x + 120, GY]], 10, '#6b6f7a');
  rr(g, x - 150, GY - 170, 300, 24, 6); g.fillStyle = '#8a8f9c'; g.fill();
  rr(g, x - 130, GY - 320, 260, 150, 18); g.fillStyle = '#e8eaef'; g.fill(); g.strokeStyle = '#4a4f5c'; g.lineWidth = 5; g.stroke();
  rr(g, x - 100, GY - 270, 200, 20, 6); g.fillStyle = '#3a3f4c'; g.fill();
  rr(g, x - 80, GY - 360, 160, 50, 4); g.fillStyle = '#ffffff'; g.fill(); g.strokeStyle = '#c9cdd6'; g.lineWidth = 3; g.stroke();
  circle(g, x + 95, GY - 200, 9, broken && Math.floor(t * 4) % 2 ? '#e0302a' : '#4cc36a');
  if (broken) { const k = clamp(t / 0.4); g.save(); g.globalAlpha *= 0.6 * (1 - clamp((t - 0.6) / 1.5)); for (let i = 0; i < 3; i++) circle(g, x - 40 + i * 40, GY - 340 - k * 60 - i * 20, 18 + i * 6, '#b9bcc4'); g.restore(); }
}
// hand-held props follow the 3D hands: a held stack sits in the holder's hands, a hand-over sits between the two reaching hands
function propAnchor(p, cast, t) {
  if (p.kind === 'broom') return null;
  if (p.from) {   // hand-over: in the giver's hand, then carried to the taker's (or back and forth with flip)
    const A = handPos(outfit(p.from)._id, 'F'), B = p.to && handPos(outfit(p.to)._id, 'F'); if (!A) return null; if (!B) return A;
    const k = p.flip ? (1 - Math.cos(t * 2.5)) / 2 : ease.inOut(clamp((t - (p.pass?.[0] ?? 0.8)) / ((p.pass?.[1] ?? 1.8) - (p.pass?.[0] ?? 0.8))));
    return [lerp(A[0], B[0], k), lerp(A[1], B[1], k) - Math.sin(k * Math.PI) * 30];
  }
  const ids = cast.map(a => ({ a, id: outfit(a.who)._id }));
  if (p.kind === 'papers') {
    const h = ids.find(c => c.a.pose === 'holdFront') || ids.sort((u, v) => Math.abs(u.a.x - p.x) - Math.abs(v.a.x - p.x))[0];
    const F = h && handPos(h.id, 'F'), B = h && handPos(h.id, 'B'); if (!F) return null;
    return B ? [(F[0] + B[0]) / 2, (F[1] + B[1]) / 2] : F;
  }
  const two = ids.sort((u, v) => Math.abs(u.a.x - p.x) - Math.abs(v.a.x - p.x)).slice(0, 2).map(c => handPos(c.id, 'F')).filter(Boolean);
  if (!two.length) return null;
  return two.length === 2 ? [(two[0][0] + two[1][0]) / 2, (two[0][1] + two[1][1]) / 2] : two[0];
}
function prop2(g, p, x, GY, t) {
  const ink = '#16161c';
  if (p.kind === 'keys' && p.front) { const y = (p.hy != null ? p.hy - 10 : GY - 360) + Math.sin(t * 3) * 4; ring(g, x, y, 22, 6, '#c9ccd4'); for (const [dx, a] of [[0, 0.3], [8, -0.4]]) { g.save(); g.translate(x + dx, y + 20); g.rotate(a); rr(g, -8, 0, 16, 60, 6); g.fillStyle = '#e8c21a'; g.fill(); rr(g, 6, 34, 12, 8, 2); g.fill(); g.restore(); } if (t > 0.6) glow(g, x, y + 30, 90, '#ffd35a', 0.35); }
  if (p.kind === 'icetruck') { rr(g, x - 200, GY - 250, 400, 200, 24); g.fillStyle = '#ffffff'; g.fill(); g.lineWidth = 6; g.strokeStyle = '#e84393'; g.stroke(); rr(g, x - 160, GY - 220, 200, 80, 10); g.fillStyle = '#9fd0f5'; g.fill(); text(g, 'ICE CREAM', x + 10, GY - 112, { size: 40, color: '#e84393', font: FONTS.ui, weight: 900 }); for (const dx of [-120, 120]) { circle(g, x + dx, GY - 46, 40, ink); circle(g, x + dx, GY - 46, 16, '#9aa3b5'); } poly(g, [[x + 120, GY - 250], [x + 150, GY - 330], [x + 180, GY - 250]], '#f2c48a'); circle(g, x + 150, GY - 330, 30, '#f48fb1'); }
  if (p.kind === 'busstop') { seg(g, [[x, GY], [x, GY - 380]], 12, '#5a5f6a'); rr(g, x - 70, GY - 470, 140, 100, 16); g.fillStyle = '#2f7fca'; g.fill(); text(g, 'BUS', x, GY - 418, { size: 50, color: '#fff', font: FONTS.ui, weight: 900 }); }
  if (p.kind === 'desk') { rr(g, x - 190, GY - 120, 380, 26, 6); g.fillStyle = '#8a5a3a'; g.fill(); seg(g, [[x - 170, GY - 96], [x - 170, GY]], 12, '#5a3a24'); seg(g, [[x + 170, GY - 96], [x + 170, GY]], 12, '#5a3a24'); }
  if (p.kind === 'tv') { const y = GY - 520; rr(g, x - 190, y, 380, 240, 18); g.fillStyle = ink; g.fill(); rr(g, x - 172, y + 18, 344, 204, 10); g.fillStyle = '#3a7ae0'; g.fill(); glow(g, x, y + 120, 260, '#9fd0f5', 0.35); circle(g, x, y + 100, 40, ink); rr(g, x - 60, y + 140, 120, 80, 30); g.fillStyle = ink; g.fill(); rr(g, x - 150, y + 180, 300, 34, 6); g.fillStyle = '#d6302a'; g.fill(); text(g, 'CH 9 LIVE', x, y + 198, { size: 24, color: '#fff', font: FONTS.ui, weight: 900 }); seg(g, [[x, y + 240], [x, GY - 120]], 10, '#5a5f6a'); }
  if (p.kind === 'wallets') { const r = rng(4); for (let i = 0; i < 14; i++) { const k = ease.outBack(clamp((t - 0.3 - i * 0.06) / 0.3)); if (k <= 0) continue; g.save(); g.translate(x - 160 + r() * 320, GY - 16 - r() * 40); g.rotate(r() - 0.5); g.scale(k, k); rr(g, -34, -20, 68, 40, 8); g.fillStyle = i % 3 ? '#6b4a2e' : '#24222c'; g.fill(); g.restore(); } }
  if (p.kind === 'napkin' && p.front) { const dx = p.flip && p.hx == null ? Math.sin(t * 5) * 90 : 0, y = p.hy ?? GY - 330; g.save(); g.translate(x + dx, y); g.rotate(Math.sin(t * 5) * 0.2); rr(g, -40, -40, 80, 80, 6); g.fillStyle = '#ffffff'; g.fill(); g.strokeStyle = '#c9ccd4'; g.lineWidth = 3; g.stroke(); seg(g, [[-24, -10], [24, -14]], 4, ink); seg(g, [[-24, 8], [18, 6]], 4, ink); g.restore(); }
  if (p.kind === 'papers' && p.front) { for (let i = 0; i < 9; i++) { rr(g, (p.hx != null ? x - 55 : x + 30 - 50), (p.hy != null ? p.hy + 75 : GY - 290) - i * 14, 110, 14, 3); g.fillStyle = i % 2 ? '#ffffff' : '#ececf1'; g.fill(); } }
  if (p.kind === 'broom' && p.front) { seg(g, [[x + 70, GY - 300], [x + 10, GY - 40]], 10, '#a0742c'); poly(g, [[x - 30, GY - 40], [x + 50, GY - 40], [x + 70, GY], [x - 50, GY]], '#e8c21a'); }
}
function bench(g, x, GY, s) {
  const y = GY - 70 * s, c = '#7a4f36';
  rr(g, x - 90 * s, y - 6, 180 * s, 14, 5); g.fillStyle = c; g.fill();
  rr(g, x - 90 * s, y - 70 * s, 180 * s, 12, 5); g.fill();
  for (const dx of [-75, 75]) { seg(g, [[x + dx * s, y], [x + dx * s, GY]], 8, '#3b3f48'); seg(g, [[x + dx * s, y - 70 * s], [x + dx * s, y]], 6, '#3b3f48'); }
}
function navy(g) { g.fillStyle = radGrad(g, E.W / 2, E.H * 0.45, 0, E.W * 0.75, ['#2f355a', '#1d2140']); g.fillRect(-E.W, -E.H, E.W * 3, E.H * 3); }

const KIND = { wide, face: faceShot, phone: phoneShot, card, number: numberCard, title: titleShot, photo, mirror: mirrorShot, end: endShot };
for (const sh of E.shots || []) {
  if (getShot(sh.id)) continue;
  registerShot(sh.id, { draw(g, t, info) { (KIND[info.kind] || wide)(g, t, info); if (['wide', 'face', 'phone'].includes(info.kind)) overlays(g, info, t); } });
}
