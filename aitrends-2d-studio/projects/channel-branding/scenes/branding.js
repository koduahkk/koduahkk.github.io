// Channel branding: logo (square crop of the centre) and banner (2560x1440, key content in the
// all-devices safe area = centre 1546x423 px -> 1160x317 logical units). Light-mode house style.
import { E, registerShot, text, FONTS, rr, poly, glow, radGrad, linGrad, circle, measure } from '/engine/core.js';
import { bigFace, drawFigure, POSES, headPos } from '/engine/rig2d.js';
import { outfit } from './_cast.js';

export const NAME = 'IFFINGO', TAG = 'What if... it happened to you?';
const INK = '#121214', RED = '#cc2e33', RIM = '#eda33d', GOLD = '#fac740';

function sunburst(g, cx, cy, n = 18, a = 0.22) {
  g.fillStyle = radGrad(g, cx, cy, 0, E.W * 0.9, ['#fff3b0', '#ffd23f', '#f7a81b']); g.fillRect(-E.W, -E.H, E.W * 3, E.H * 3);
  g.save(); g.translate(cx, cy); g.fillStyle = `rgba(255,255,255,${a})`;
  for (let i = 0; i < n; i++) { g.rotate((Math.PI * 2) / n); g.beginPath(); g.moveTo(0, 0); g.lineTo(3000, -180); g.lineTo(3000, 180); g.closePath(); g.fill(); }
  g.restore();
}
function counter(g, x, y, val, size, col) {
  const w = Math.max(size * 1.25, measure(g, val, size * 0.78, FONTS.ui, 900) + size * 0.6);
  glow(g, x, y, size * 2, col, 0.45);
  rr(g, x - w / 2, y - size / 2, w, size, size * 0.28); g.fillStyle = INK; g.fill();
  g.lineWidth = size * 0.06; g.strokeStyle = col; g.stroke();
  poly(g, [[x - size * 0.14, y + size / 2], [x + size * 0.14, y + size / 2], [x, y + size / 2 + size * 0.2]], col);
  text(g, val, x, y + size * 0.05, { size: size * 0.78, color: col, font: FONTS.ui, weight: 900, glow: size * 0.3, glowColor: col });
}

// puffy thought cloud with a trail toward (tx, ty)
function cloud(g, x, y, w, h, tx, ty, fill = '#ffffff') {
  const r = h * 0.36, bumps = [];
  for (let xx = x - w / 2 + r * 0.6; xx <= x + w / 2 - r * 0.6 + 1; xx += r * 1.1) { bumps.push([xx, y - h / 2 + r * 0.2]); bumps.push([xx + r * 0.5, y + h / 2 - r * 0.2]); }
  bumps.push([x - w / 2, y], [x + w / 2, y]);
  const body = (grow, col) => { g.fillStyle = col; for (const [a, b] of bumps) { g.beginPath(); g.arc(a, b, r + grow, 0, Math.PI * 2); g.fill(); } rr(g, x - w / 2 - grow, y - h / 2 - grow, w + grow * 2, h + grow * 2, h * 0.4); g.fill(); };
  g.save(); g.translate(10, 14); body(14, 'rgba(0,0,0,.16)'); g.restore();
  body(14, INK); body(0, fill);
  for (const [k, rad] of [[0.38, h * 0.13], [0.64, h * 0.09], [0.86, h * 0.06]]) { const cx = x + (tx - x) * k, cy = y + h / 2 + (ty - y - h / 2) * k; circle(g, cx, cy, rad + 10, INK); circle(g, cx, cy, rad, fill); }
}

// ---------- LOGO: the hero looks up at a big thought cloud holding a gold "IF?". Built for a circle crop.
registerShot('logo', { draw(g) {
  const cx = E.W / 2, cy = E.H / 2; sunburst(g, cx, cy, 14, 0.25);
  const r = 220, fx = cx - 40, fy = cy + 260;
  bigFace(g, fx, fy, r, { outfit: outfit('you'), expr: 'surprised', look: [0.35, -0.55], rimColor: RIM, rimSide: 1 });
  cloud(g, cx + 60, cy - 250, 500, 230, fx + r * 0.6, fy - r * 0.9);
  text(g, 'IF?', cx + 60, cy - 240, { size: 170, color: GOLD, font: FONTS.title, weight: 700, stroke: 26, strokeColor: INK });
} });

// ---------- BANNER
registerShot('banner', { draw(g) {
  const cx = E.W / 2, cy = E.H / 2;
  g.fillStyle = linGrad(g, 0, 0, 0, E.H, ['#fff6d6', '#ffe08a']); g.fillRect(0, 0, E.W, E.H);
  sunburst(g, cx, cy, 28, 0.18);
  // floor strip under the cast
  const GY = cy + 150;
  // cast lineup either side of the title (outside the safe area is fine: decoration only)
  const L = [['riley', '?', GOLD, 1], ['mike', '?', GOLD, 1], ['boss', '?', GOLD, 1]], R = [['sam', '?', GOLD, -1], ['greg', '?', GOLD, -1], ['dana', '?', GOLD, -1]];
  const put = (list, x0, dx) => list.forEach(([id, v, col, f], i) => {
    const o = { x: x0 + i * dx, y: GY, s: 1.0, facing: f, outfit: outfit(id), pose: i === 1 ? POSES.crossArms : POSES.relaxed, expr: i === 1 ? 'smirk' : 'smile', rim: { color: RIM, dir: [0, -1] } };
    drawFigure(g, o); const [hx, hy, hr] = headPos(o); counter(g, hx, hy - hr * 2.6, v, 48, col);
  });
  put(L, cx - 760, 130); put(R, cx + 500, 130);
  // safe area: name + tagline
  text(g, NAME, cx, cy - 62, { size: 118, color: INK, font: FONTS.title, weight: 700, stroke: 22, strokeColor: '#ffffff', spacing: 4 });
  const tw = measure(g, TAG, 46, FONTS.ui, 900) + 70;
  rr(g, cx - tw / 2, cy + 14, tw, 74, 37); g.fillStyle = RED; g.fill();
  text(g, TAG, cx, cy + 52, { size: 46, color: '#ffffff', font: FONTS.ui, weight: 900 });
  text(g, 'NEW STICK-FIGURE STORIES EVERY WEEK', cx, cy + 128, { size: 30, color: INK, font: FONTS.ui, weight: 900, spacing: 4, alpha: 0.75 });
} });
