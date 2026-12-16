// kit.js — thumbnail helpers (Iffingo house style). Import into scenes/thumb.js.
// words(): giant outlined title words. sunburst(): bright radial rays. bubble(): gold-glow speech bubble (tail=[x,y,0..1 along bottom] or null).
// head(g, x, y, r, feature, {tilt, look}): the 'you' head (or any outfit via o.outfit) with HAND-DRAWN exaggerated features —
//   panic (wide eyes, steep worried brows, horrified wail + sweat), guilty (half-lidded side-eye, clenched teeth), sick (droopy eyes, blush, wavy mouth).
// drop(): sweat drop. brows(): worried brows. Colours: INK RED GOLD GREEN W RIM.
import { E, S, registerShot, text, FONTS, rr, glow, radGrad, linGrad, measure, poly, seg, circle } from '/engine/core.js';
import { bigFace, drawFigure, POSES } from '/engine/rig2d.js';
import { outfit } from './_cast.js';

export const INK = '#121214', RED = '#e02b25', GOLD = '#f2b31a', GREEN = '#1f9a45', W = '#ffffff', RIM = '#eda33d';
export function words(g, st, x, y, sz, col, o = {}) { text(g, st, x, y, { size: sz, color: col, font: FONTS.title, weight: 700, align: o.align || 'center', stroke: sz * 0.17, strokeColor: o.stroke || W, spacing: 2 }); }
export function sunburst(g, cx, cy, stops, ray = 'rgba(255,255,255,.22)') {
  g.fillStyle = radGrad(g, cx, cy, 0, E.W * 1.1, stops); g.fillRect(0, 0, E.W, E.H);
  g.save(); g.translate(cx, cy); for (let i = 0; i < 16; i++) { g.rotate(Math.PI / 8); poly(g, [[0, 0], [2600, -180], [2600, 180]], ray); } g.restore();
}
export function drop(g, x, y, s) { g.fillStyle = '#8fd3ff'; g.beginPath(); g.moveTo(x, y - s * 1.5); g.quadraticCurveTo(x + s, y - s * 0.2, x + s * 0.8, y + s * 0.3); g.arc(x, y + s * 0.3, s * 0.8, 0, Math.PI); g.quadraticCurveTo(x - s, y - s * 0.2, x, y - s * 1.5); g.fill(); circle(g, x - s * 0.3, y, s * 0.22, 'rgba(255,255,255,.85)'); }
export function bubble(g, x, y, lines, s, tail) {
  const lh = s * 1.15, w = Math.max(...lines.map(l => measure(g, l, s, FONTS.ui, 900))) + s * 1.2, h = lh * lines.length + s * 0.8;
  glow(g, x + w / 2, y + h / 2, w * 0.8, GOLD, 0.8);
  if (tail) poly(g, [[x + w * tail[2], y + h - 6], [x + w * tail[2] + s * 0.9, y + h - 6], [tail[0], tail[1]]], W);
  rr(g, x, y, w, h, s * 0.6); g.fillStyle = W; g.fill(); g.lineWidth = s * 0.16; g.strokeStyle = GOLD; g.stroke();
  lines.forEach((l, i) => text(g, l, x + w / 2, y + s * 0.4 + lh * (i + 0.5) + 3, { size: s, color: INK, font: FONTS.ui, weight: 900 }));
}
// a head with hand-drawn, exaggerated features (the engine's faces are too calm for a thumbnail)
export function head(g, cx, cy, r, feat, o = {}) {
  bigFace(g, cx, cy, r, { outfit: o.outfit || outfit('you'), expr: 'sleepy', rimColor: RIM, rimSide: 1, tilt: o.tilt });
  g.save(); g.translate(cx, cy); if (o.tilt) g.rotate(o.tilt); circle(g, 0, 0, r * 0.9, S().ink); g.lineCap = 'round'; g.lineJoin = 'round'; feat(g, r, o); g.restore();
}
export const brows = (g, r, steep = 0.16, y = -0.5) => { for (const sx of [-1, 1]) seg(g, [[sx * r * 0.56, r * y + r * 0.02], [sx * r * 0.14, r * (y - steep)]], r * 0.085, W); };
export function panic(g, r, o) {
  const lk = o.look || [0.6, 0];
  for (const sx of [-1, 1]) { circle(g, sx * r * 0.34, -r * 0.16, r * 0.25, W); circle(g, sx * r * 0.34 + lk[0] * r * 0.12, -r * 0.16 + lk[1] * r * 0.12, r * 0.075, INK); }
  brows(g, r, 0.2, -0.52);
  // horrified wail: arched top, wide bottom, two rows of teeth
  const mouth = () => { g.beginPath(); g.moveTo(-r * 0.24, r * 0.36); g.quadraticCurveTo(0, r * 0.12, r * 0.24, r * 0.36); g.lineTo(r * 0.36, r * 0.74); g.quadraticCurveTo(0, r * 0.86, -r * 0.36, r * 0.74); g.closePath(); };
  g.save(); mouth(); g.fillStyle = '#4a0e12'; g.fill(); g.clip(); g.fillStyle = W; g.fillRect(-r * 0.4, r * 0.1, r * 0.8, r * 0.3); g.fillRect(-r * 0.4, r * 0.73, r * 0.8, r * 0.2); g.restore();
  g.lineWidth = r * 0.05; g.strokeStyle = W; mouth(); g.stroke();
  drop(g, -r * 0.78, -r * 0.55, r * 0.11); drop(g, r * 0.82, -r * 0.4, r * 0.13); drop(g, r * 0.7, r * 0.1, r * 0.09);
}
export function guilty(g, r) {
  for (const sx of [-1, 1]) {
    const ex = sx * r * 0.34, ey = -r * 0.14;
    circle(g, ex, ey, r * 0.21, W); circle(g, ex + r * 0.12, ey + r * 0.04, r * 0.08, INK);
    g.fillStyle = S().ink; g.beginPath(); g.moveTo(ex - r * 0.26, ey - r * 0.26); g.lineTo(ex + r * 0.26, ey - r * 0.26); g.lineTo(ex + r * 0.26, ey - r * 0.04 + sx * r * 0.03); g.lineTo(ex - r * 0.26, ey - r * 0.04 - sx * r * 0.03); g.closePath(); g.fill();
    seg(g, [[ex - r * 0.22, ey - r * 0.04 - sx * r * 0.03], [ex + r * 0.22, ey - r * 0.04 + sx * r * 0.03]], r * 0.05, W);
  }
  brows(g, r, 0.16, -0.46);
  // clenched-teeth grimace
  g.save(); g.translate(r * 0.04, r * 0.42); g.rotate(-0.06); rr(g, -r * 0.32, -r * 0.11, r * 0.64, r * 0.22, r * 0.09); g.fillStyle = W; g.fill();
  g.strokeStyle = INK; g.lineWidth = r * 0.025; g.beginPath(); g.moveTo(-r * 0.3, 0); g.lineTo(r * 0.3, 0); for (let i = -2; i <= 2; i++) { g.moveTo(i * r * 0.11, -r * 0.1); g.lineTo(i * r * 0.11, r * 0.1); } g.stroke(); g.restore();
  drop(g, r * 0.8, -r * 0.5, r * 0.13); drop(g, -r * 0.72, -r * 0.62, r * 0.1);
}
export function sick(g, r) {
  for (const sx of [-1, 1]) {
    const ex = sx * r * 0.32, ey = -r * 0.12;
    g.fillStyle = 'rgba(255,80,70,.75)'; g.beginPath(); g.ellipse(sx * r * 0.5, r * 0.18, r * 0.2, r * 0.12, 0, 0, Math.PI * 2); g.fill();
    g.fillStyle = W; g.beginPath(); g.arc(ex, ey, r * 0.18, 0, Math.PI); g.closePath(); g.fill(); circle(g, ex, ey + r * 0.08, r * 0.07, INK);
    seg(g, [[ex - r * 0.21, ey], [ex + r * 0.21, ey]], r * 0.06, W);
  }
  brows(g, r, 0.07, -0.42);
  g.strokeStyle = W; g.lineWidth = r * 0.07; g.beginPath(); for (let i = 0; i <= 16; i++) { const u = i / 16, x = -r * 0.22 + u * r * 0.44, y = r * 0.44 + Math.sin(u * Math.PI * 3) * r * 0.04; i ? g.lineTo(x, y) : g.moveTo(x, y); } g.stroke();
  drop(g, -r * 0.6, -r * 0.62, r * 0.1); drop(g, r * 0.1, -r * 0.7, r * 0.1); drop(g, r * 0.62, -r * 0.6, r * 0.1);
}

