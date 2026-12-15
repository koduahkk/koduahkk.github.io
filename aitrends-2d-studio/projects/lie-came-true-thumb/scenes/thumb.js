// YouTube thumbnail for "What if every lie you told came true?" (render one still, scale to 1280x720).
// Light mode: giant sweating "you", a glowing gold lie bubble, the red LIES TODAY counter, 2-line hook.
import { E, registerShot, text, FONTS, rr, glow, radGrad, circle, measure, poly } from '/engine/core.js';
import { bigFace, EXPR } from '/engine/rig2d.js';
import { outfit } from './_cast.js';

const INK = '#121214', RED = '#d6302a', GOLD = '#f2b31a', RIM = '#eda33d';
EXPR.sweaty = { eyes: 'ring', brows: 'raised', mouth: 'wavy', sweat: true };

function sunburst(g, cx, cy) {
  g.fillStyle = radGrad(g, cx, cy, 0, E.W * 0.9, ['#fff8e1', '#ffd98a', '#f0a640']); g.fillRect(0, 0, E.W, E.H);
  g.save(); g.translate(cx, cy); g.fillStyle = 'rgba(255,255,255,.25)';
  for (let i = 0; i < 18; i++) { g.rotate((Math.PI * 2) / 18); g.beginPath(); g.moveTo(0, 0); g.lineTo(2400, -150); g.lineTo(2400, 150); g.closePath(); g.fill(); }
  g.restore();
}

registerShot('thumb', { draw(g) {
  const fx = E.W * 0.28, fy = E.H * 0.72, r = 340;
  sunburst(g, fx, fy - 150);
  glow(g, fx, fy, r * 2.0, '#ffffff', 0.45);
  bigFace(g, fx, fy, r, { outfit: outfit('you'), expr: 'sweaty', look: [0.35, -0.1], rimColor: RIM, rimSide: 1 });
  // the lie bubble, glowing gold
  const s = 84, lines = ['I WON A $2.4 MILLION', 'LOTTERY!'], lh = s * 1.15;
  const w = Math.max(...lines.map(l => measure(g, l, s, FONTS.ui, 900))) + 100, h = lh * lines.length + 70, bx = 700, by = 430;
  glow(g, bx + w / 2, by + h / 2, w * 0.75, GOLD, 0.7);
  poly(g, [[bx + 60, by + h - 10], [bx + 170, by + h - 10], [fx + r * 0.75, fy - r * 0.35]], '#ffffff');
  rr(g, bx, by, w, h, 60); g.fillStyle = '#ffffff'; g.fill(); g.lineWidth = 16; g.strokeStyle = GOLD; g.stroke();
  lines.forEach((l, i) => text(g, l, bx + w / 2, by + 35 + lh * (i + 0.5) + 4, { size: s, color: i ? '#1f8a3a' : INK, font: FONTS.ui, weight: 900 }));
  // LIES TODAY counter
  g.save(); g.translate(1500, 860); g.rotate(-0.05); rr(g, -300, -80, 600, 160, 40); g.fillStyle = 'rgba(12,16,30,.92)'; g.fill(); g.lineWidth = 8; g.strokeStyle = RED; g.stroke();
  text(g, 'LIES TODAY', -100, 4, { size: 54, color: '#fff7e6', font: FONTS.ui, weight: 900, spacing: 2 }); text(g, '12', 180, 4, { size: 120, color: RED, font: FONTS.ui, weight: 900, glow: 30, glowColor: 'rgba(214,48,42,.7)' }); g.restore();
  const hook = (st, x, y, sz, col) => text(g, st, x, y, { size: sz, color: col, font: FONTS.title, weight: 700, align: 'left', stroke: sz * 0.16, strokeColor: '#ffffff', spacing: 2 });
  hook('EVERY LIE', 900, 150, 160, INK);
  hook('CAME TRUE', 840, 320, 160, RED);
} });
