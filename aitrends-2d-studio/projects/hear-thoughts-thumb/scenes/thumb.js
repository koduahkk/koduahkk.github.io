// YouTube thumbnail for "What if you could hear everyone's thoughts?" (render one still, scale to 1280x720).
// Light mode: giant shocked "you" surrounded by other people's thought clouds, 2-line hook.
import { E, registerShot, text, FONTS, rr, glow, radGrad, circle, measure } from '/engine/core.js';
import { bigFace } from '/engine/rig2d.js';
import { outfit } from './_cast.js';

const INK = '#121214', RED = '#cc2e33', RIM = '#eda33d';

function sunburst(g, cx, cy) {
  g.fillStyle = radGrad(g, cx, cy, 0, E.W * 0.9, ['#f3ecff', '#c9b4ff', '#8f6fe0']); g.fillRect(0, 0, E.W, E.H);
  g.save(); g.translate(cx, cy); g.fillStyle = 'rgba(255,255,255,.2)';
  for (let i = 0; i < 18; i++) { g.rotate((Math.PI * 2) / 18); g.beginPath(); g.moveTo(0, 0); g.lineTo(2400, -150); g.lineTo(2400, 150); g.closePath(); g.fill(); }
  g.restore();
}

function cloud(g, x, y, str, size, tx, ty, rot = 0) {
  g.save(); g.translate(x, y); g.rotate(rot);
  const pad = size * 0.8, w = measure(g, str, size, FONTS.ui, 900) + pad * 2, h = size * 2.1, r = size * 0.62, bx = -w / 2, by = -h / 2, bumps = [];
  for (let xx = bx + r * 0.7; xx <= bx + w - r * 0.7 + 1; xx += r * 1.25) { bumps.push([xx, by + r * 0.15]); bumps.push([xx + r * 0.55, by + h - r * 0.15]); }
  bumps.push([bx, 0], [bx + w, 0]);
  const shape = () => { for (const [a, b] of bumps) { g.beginPath(); g.arc(a, b, r, 0, Math.PI * 2); g.fill(); g.stroke(); } };
  g.lineWidth = size * 0.3; g.strokeStyle = INK; g.fillStyle = INK; shape(); rr(g, bx, by, w, h, h * 0.4); g.fill(); g.stroke();
  g.lineWidth = 0.001; g.fillStyle = '#ffffff'; g.strokeStyle = '#ffffff'; for (const [a, b] of bumps) { g.beginPath(); g.arc(a, b, r, 0, Math.PI * 2); g.fill(); } rr(g, bx, by, w, h, h * 0.4); g.fill();
  text(g, str, 0, size * 0.05, { size, color: INK, font: FONTS.ui, weight: 900 });
  g.restore();
  for (const [k, rad] of [[0.35, size * 0.3], [0.6, size * 0.2], [0.8, size * 0.12]]) { const cx = x + (tx - x) * k, cy = y + h / 2 + (ty - y - h / 2) * k; circle(g, cx, cy, rad + 5, INK); circle(g, cx, cy, rad, '#ffffff'); }
}

registerShot('thumb', { draw(g) {
  const fx = E.W * 0.3, fy = E.H * 0.7, r = 340;
  sunburst(g, fx, fy - 150);
  glow(g, fx, fy, r * 2.0, '#ffffff', 0.45);
  bigFace(g, fx, fy, r, { outfit: outfit('you'), expr: 'shocked', look: [0.3, -0.35], rimColor: RIM, rimSide: 1 });
  g.fillStyle = '#8cccfa'; g.beginPath(); g.moveTo(fx + r * 0.62, fy - r * 0.62); g.quadraticCurveTo(fx + r * 0.78, fy - r * 0.3, fx + r * 0.62, fy - r * 0.26); g.quadraticCurveTo(fx + r * 0.46, fy - r * 0.3, fx + r * 0.62, fy - r * 0.62); g.fill();
  cloud(g, E.W * 0.74, E.H * 0.6, 'I hope you trip.', 64, E.W * 0.9, E.H * 0.95, -0.03);
  cloud(g, E.W * 0.78, E.H * 0.85, 'Ugh. Him again.', 56, E.W * 0.98, E.H * 1.1, 0.03);
  const hook = (str, x, y, s, col) => text(g, str, x, y, { size: s, color: col, font: FONTS.title, weight: 700, align: 'left', stroke: s * 0.16, strokeColor: '#ffffff', spacing: 2 });
  hook('I HEAR', 990, 150, 160, INK);
  hook('EVERYTHING', 820, 320, 160, RED);
} });
