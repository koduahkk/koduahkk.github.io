// YouTube thumbnail for "What if everyone could see your bank balance?" (render one still, scale to 1280x720).
// Light mode: shocked "you" with a red balance, Riley with a green one, 2-line hook.
import { E, registerShot, text, FONTS, rr, glow, radGrad, measure, poly } from '/engine/core.js';
import { bigFace, EXPR } from '/engine/rig2d.js';
import { outfit } from './_cast.js';

const INK = '#121214', RED = '#d6302a', GREEN = '#1f9a45', RIM = '#eda33d';
EXPR.sweaty = { eyes: 'ring', brows: 'raised', mouth: 'oBig', sweat: true };

function sunburst(g, cx, cy) {
  g.fillStyle = radGrad(g, cx, cy, 0, E.W * 0.9, ['#f2fff4', '#bfe8c8', '#6fbf87']); g.fillRect(0, 0, E.W, E.H);
  g.save(); g.translate(cx, cy); g.fillStyle = 'rgba(255,255,255,.25)';
  for (let i = 0; i < 18; i++) { g.rotate((Math.PI * 2) / 18); g.beginPath(); g.moveTo(0, 0); g.lineTo(2400, -150); g.lineTo(2400, 150); g.closePath(); g.fill(); }
  g.restore();
}
function tag(g, x, y, str, col, size, rot = 0) {
  g.save(); g.translate(x, y); g.rotate(rot);
  const w = measure(g, str, size, FONTS.ui, 900) + size * 0.9, h = size * 1.45;
  glow(g, 0, 0, w * 0.7, col, 0.45);
  rr(g, -w / 2, -h / 2, w, h, h * 0.3); g.fillStyle = 'rgba(12,16,30,.94)'; g.fill(); g.lineWidth = size * 0.1; g.strokeStyle = col; g.stroke();
  poly(g, [[-size * 0.25, h / 2], [size * 0.25, h / 2], [0, h / 2 + size * 0.3]], col);
  text(g, str, 0, size * 0.05, { size, color: col, font: FONTS.ui, weight: 900, glow: size * 0.35, glowColor: col });
  g.restore();
}

registerShot('thumb', { draw(g) {
  sunburst(g, E.W * 0.3, E.H * 0.6);
  const fx = E.W * 0.24, fy = E.H * 0.8, r = 300;
  glow(g, fx, fy, r * 2.0, '#ffffff', 0.4);
  bigFace(g, fx, fy, r, { outfit: outfit('you'), expr: 'sweaty', look: [0.4, -0.1], rimColor: RIM, rimSide: 1 });
  tag(g, fx, fy - r * 1.45, '-$2,960', RED, 110, -0.03);
  const rx = E.W * 0.72, ry = E.H * 0.9, rr2 = 210;
  bigFace(g, rx, ry, rr2, { outfit: outfit('riley'), expr: 'smirk', look: [-0.4, 0], rimColor: RIM, rimSide: -1 });
  tag(g, rx, ry - rr2 * 1.5, '$1,400,000', GREEN, 96, 0.03);
  const hook = (st, x, y, sz, col) => text(g, st, x, y, { size: sz, color: col, font: FONTS.title, weight: 700, align: 'left', stroke: sz * 0.16, strokeColor: '#ffffff', spacing: 2 });
  hook('SHE HID', 900, 140, 150, INK);
  hook('$1.4 MILLION', 760, 300, 150, RED);
} });
