// YouTube thumbnail for "What if everyone got a text from their future self?" (render one still, scale to 1280x720).
// Light mode: giant shocked "you", a phone with the red three-word text from future you, 2-line hook.
import { E, registerShot, text, FONTS, rr, poly, glow, radGrad, circle } from '/engine/core.js';
import { bigFace } from '/engine/rig2d.js';
import { outfit } from './_cast.js';

const INK = '#121214', RED = '#cc2e33', RIM = '#eda33d';

function sunburst(g, cx, cy) {
  g.fillStyle = radGrad(g, cx, cy, 0, E.W * 0.9, ['#e9f4ff', '#9fd0ff', '#4f8fe0']); g.fillRect(0, 0, E.W, E.H);
  g.save(); g.translate(cx, cy); g.fillStyle = 'rgba(255,255,255,.2)';
  for (let i = 0; i < 18; i++) { g.rotate((Math.PI * 2) / 18); g.beginPath(); g.moveTo(0, 0); g.lineTo(2400, -150); g.lineTo(2400, 150); g.closePath(); g.fill(); }
  g.restore();
}

function phone(g, cx, cy, rot) {
  const W = 560, H = 1000;
  g.save(); g.translate(cx, cy); g.rotate(rot);
  glow(g, 0, -200, 600, '#ffffff', 0.5);
  g.fillStyle = 'rgba(0,0,0,.25)'; rr(g, -W / 2 + 22, -H / 2 + 28, W, H, 70); g.fill();
  rr(g, -W / 2, -H / 2, W, H, 70); g.fillStyle = '#16161c'; g.fill();
  const sx = -W / 2 + 22, sy = -H / 2 + 22, sw = W - 44, sh = H - 44;
  rr(g, sx, sy, sw, sh, 52); g.fillStyle = '#f7f7fa'; g.fill();
  rr(g, -70, sy + 14, 140, 34, 17); g.fillStyle = '#16161c'; g.fill();
  g.fillStyle = '#ececf1'; g.fillRect(sx, sy + 66, sw, 150);
  circle(g, 0, sy + 110, 32, RED);
  text(g, 'YOU', 0, sy + 168, { size: 44, color: INK, font: FONTS.ui, weight: 900 });
  text(g, '1 YEAR FROM NOW', 0, sy + 200, { size: 26, color: RED, font: FONTS.ui, weight: 900, spacing: 2 });
  rr(g, sx + 22, sy + 250, sw - 44, 210, 40); g.fillStyle = '#e3e3ea'; g.fill();
  for (const [i, l] of ["DON'T", 'TRUST SAM.'].entries()) text(g, l, sx + 46, sy + 312 + i * 86, { size: 64, color: RED, font: FONTS.ui, weight: 900, align: 'left' });
  g.restore();
}

registerShot('thumb', { draw(g) {
  const fx = E.W * 0.26, fy = E.H * 0.7, r = 330;
  sunburst(g, E.W * 0.5, E.H * 0.45);
  phone(g, E.W * 0.72, E.H * 0.64, 0.12);
  glow(g, fx, fy, r * 2.0, '#ffffff', 0.45);
  bigFace(g, fx, fy, r, { outfit: outfit('you'), expr: 'shocked', look: [0.45, -0.2], rimColor: RIM, rimSide: 1 });
  g.fillStyle = '#8cccfa'; g.beginPath(); g.moveTo(fx + r * 0.62, fy - r * 0.62); g.quadraticCurveTo(fx + r * 0.78, fy - r * 0.3, fx + r * 0.62, fy - r * 0.26); g.quadraticCurveTo(fx + r * 0.46, fy - r * 0.3, fx + r * 0.62, fy - r * 0.62); g.fill();
  // hook: top-left, white-stroked
  const hook = (str, x, y, s, col) => text(g, str, x, y, { size: s, color: col, font: FONTS.title, weight: 700, align: 'left', stroke: s * 0.16, strokeColor: '#ffffff', spacing: 2 });
  hook('TEXT FROM', 70, 150, 150, INK);
  hook('FUTURE ME?', 70, 300, 150, RED);
} });
