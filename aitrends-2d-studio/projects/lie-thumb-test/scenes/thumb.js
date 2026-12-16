// Three Test & Compare thumbnails for "What If Every Lie You Told Came True?" (stills at 1s, 3s, 5s; scale to 1280x720).
// A: a scene with a shocking object. B: one huge reaction face with an arrow and a circle. C: a 3-word hook that adds to the title.
import { E, registerShot, text, FONTS, rr, glow, radGrad, linGrad, measure, poly, seg, circle, ring } from '/engine/core.js';
import { bigFace, drawFigure, POSES, EXPR } from '/engine/rig2d.js';
import { SETS, groundY } from './places.js';
import { outfit } from './_cast.js';

const INK = '#121214', RED = '#e02b25', GOLD = '#f2b31a', GREEN = '#1f9a45', RIM = '#eda33d';
EXPR.panic = { eyes: 'ring', brows: 'raised', mouth: 'oBig', sweat: true };
EXPR.uneasy = { eyes: 'ring', brows: 'raised', mouth: 'wavy', sweat: true };
const hook = (st, x, y, sz, col, align = 'left', rot = 0) => { const g = E.g; };
function words(g, st, x, y, sz, col, o = {}) { text(g, st, x, y, { size: sz, color: col, font: FONTS.title, weight: 700, align: o.align || 'center', stroke: sz * 0.17, strokeColor: o.stroke || '#ffffff', spacing: 2 }); }
function bubble(g, x, y, lines, s, tailTo) {
  const lh = s * 1.15, w = Math.max(...lines.map(l => measure(g, l, s, FONTS.ui, 900))) + s * 1.2, h = lh * lines.length + s * 0.8;
  glow(g, x + w / 2, y + h / 2, w * 0.75, GOLD, 0.75);
  if (tailTo) poly(g, [[x + w * 0.2, y + h - 8], [x + w * 0.35, y + h - 8], tailTo], '#ffffff');
  rr(g, x, y, w, h, s * 0.6); g.fillStyle = '#ffffff'; g.fill(); g.lineWidth = s * 0.16; g.strokeStyle = GOLD; g.stroke();
  lines.forEach((l, i) => text(g, l, x + w / 2, y + s * 0.4 + lh * (i + 0.5) + 3, { size: s, color: INK, font: FONTS.ui, weight: 900 }));
  return [w, h];
}
function arrow(g, x0, y0, x1, y1, col, wdt = 38) {
  const a = Math.atan2(y1 - y0, x1 - x0); g.save(); g.lineCap = 'round';
  seg(g, [[x0, y0], [x1 - Math.cos(a) * 60, y1 - Math.sin(a) * 60]], wdt + 14, '#ffffff'); seg(g, [[x0, y0], [x1 - Math.cos(a) * 60, y1 - Math.sin(a) * 60]], wdt, col);
  g.translate(x1, y1); g.rotate(a); poly(g, [[10, 0], [-90, -62], [-90, 62]], '#ffffff'); poly(g, [[0, 0], [-80, -50], [-80, 50]], col); g.restore();
}

// A — scene: you on the street, glowing lie bubble, a giant bank notification
registerShot('tA', { draw(g) {
  const { GY, M } = SETS.city(g, 0, { z: 1, x: 0 }, { mood: 'golden' });
  g.fillStyle = 'rgba(255,220,120,.18)'; g.fillRect(0, 0, E.W, E.H);
  drawFigure(g, { x: E.W * 0.2, y: GY + 60, s: 2.9, facing: 1, outfit: outfit('you'), pose: POSES.cheer, expr: 'panic', rim: { color: M.rim, dir: [0.2, -1] } });
  bubble(g, 560, 50, ['"I WON THE', 'LOTTERY!"'], 80, [E.W * 0.2 + 70, GY - 600]);
  // phone notification
  g.save(); g.translate(E.W * 0.68, E.H * 0.56); g.rotate(0.04);
  glow(g, 0, 0, 620, GREEN, 0.55);
  rr(g, -440, -230, 880, 460, 60); g.fillStyle = '#16161c'; g.fill(); rr(g, -420, -210, 840, 420, 46); g.fillStyle = '#ffffff'; g.fill();
  rr(g, -380, -170, 110, 110, 26); g.fillStyle = GREEN; g.fill(); text(g, '$', -325, -112, { size: 80, color: '#fff', font: FONTS.ui, weight: 900 });
  text(g, 'BANK · DEPOSIT', -240, -112, { size: 46, color: '#6a6a78', font: FONTS.ui, weight: 900, align: 'left' });
  text(g, '+$2,400,000', 0, 60, { size: 128, color: GREEN, font: FONTS.ui, weight: 900 });
  g.restore();
  words(g, 'IT CAME TRUE', E.W * 0.68, E.H * 0.93, 120, RED);
} });

// B — one huge reaction face, red arrow + circle on the LIES TODAY counter
registerShot('tB', { draw(g) {
  g.fillStyle = radGrad(g, E.W * 0.3, E.H * 0.55, 0, E.W, ['#fff4d6', '#ffcf6a', '#f08a2c']); g.fillRect(0, 0, E.W, E.H);
  g.save(); g.translate(E.W * 0.3, E.H * 0.55); g.fillStyle = 'rgba(255,255,255,.22)'; for (let i = 0; i < 16; i++) { g.rotate(Math.PI / 8); poly(g, [[0, 0], [2400, -170], [2400, 170]], 'rgba(255,255,255,.22)'); } g.restore();
  const fx = E.W * 0.3, fy = E.H * 0.66, r = 420;
  glow(g, fx, fy, r * 1.8, '#ffffff', 0.5);
  bigFace(g, fx, fy, r, { outfit: outfit('you'), expr: 'panic', look: [0.45, -0.2], rimColor: RIM, rimSide: 1 });
  // counter
  const cx = E.W * 0.76, cy = E.H * 0.6;
  g.save(); g.translate(cx, cy); g.rotate(-0.04); rr(g, -330, -150, 660, 300, 50); g.fillStyle = 'rgba(12,16,30,.95)'; g.fill(); g.lineWidth = 10; g.strokeStyle = RED; g.stroke();
  text(g, 'LIES TODAY', 0, -70, { size: 70, color: '#fff7e6', font: FONTS.ui, weight: 900, spacing: 3 }); text(g, '12', 0, 60, { size: 170, color: RED, font: FONTS.ui, weight: 900, glow: 40, glowColor: 'rgba(224,43,37,.8)' }); g.restore();
  g.save(); g.lineWidth = 18; g.strokeStyle = RED; g.beginPath(); g.ellipse(cx, cy, 410, 220, -0.06, 0, Math.PI * 2); g.stroke(); g.restore();
  arrow(g, E.W * 0.54, E.H * 0.26, cx - 250, cy - 190, RED);
  words(g, 'ALL CAME TRUE', E.W * 0.76, E.H * 0.13, 110, INK);
} });

// C — bold 3-word hook that adds to the title, LIE stamp flipping to TRUE
registerShot('tC', { draw(g) {
  g.fillStyle = linGrad(g, 0, 0, E.W, E.H, ['#ffe066', '#ffb347']); g.fillRect(0, 0, E.W, E.H);
  words(g, "DON'T LIE", E.W * 0.5, E.H * 0.2, 230, INK);
  words(g, 'TOMORROW', E.W * 0.5, E.H * 0.43, 230, RED);
  // LIE -> TRUE stamps
  const sy = E.H * 0.76;
  g.save(); g.translate(E.W * 0.3, sy); g.rotate(-0.06); rr(g, -230, -100, 460, 200, 30); g.fillStyle = '#ffffff'; g.fill(); g.lineWidth = 12; g.strokeStyle = INK; g.stroke();
  text(g, 'LIE', 0, 6, { size: 140, color: INK, font: FONTS.title, weight: 700 }); g.restore();
  arrow(g, E.W * 0.45, sy, E.W * 0.57, sy, INK, 30);
  g.save(); g.translate(E.W * 0.74, sy); g.rotate(0.05); glow(g, 0, 0, 420, GOLD, 0.8); rr(g, -260, -100, 520, 200, 30); g.fillStyle = INK; g.fill(); g.lineWidth = 12; g.strokeStyle = GOLD; g.stroke();
  text(g, 'TRUE', 0, 6, { size: 140, color: GOLD, font: FONTS.title, weight: 700, glow: 40, glowColor: 'rgba(242,179,26,.9)' }); g.restore();
  bigFace(g, E.W * 0.09, E.H * 0.85, 170, { outfit: outfit('you'), expr: 'uneasy', look: [0.6, -0.4], rimColor: RIM, rimSide: 1 });
} });
