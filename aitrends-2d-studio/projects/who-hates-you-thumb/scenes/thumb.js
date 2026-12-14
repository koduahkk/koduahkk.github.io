// YouTube thumbnail (render one still, scale to 1280x720). Light-mode style of the video:
// a giant shocked "you" with the glowing hate counter "3", bold 3-word hook, bright sunburst background.
import { E, registerShot, text, FONTS, rr, poly, glow, radGrad, circle, seg, alpha, measure } from '/engine/core.js';
import { bigFace, drawFigure, POSES } from '/engine/rig2d.js';
import { outfit } from './_cast.js';

const INK = '#121214', RED = '#cc2e33', RIM = '#eda33d';

function sunburst(g, cx, cy) {
  g.fillStyle = radGrad(g, cx, cy, 0, E.W * 0.9, ['#fff3b0', '#ffd23f', '#f7a81b']); g.fillRect(0, 0, E.W, E.H);
  g.save(); g.translate(cx, cy); g.fillStyle = 'rgba(255,255,255,.22)';
  for (let i = 0; i < 18; i++) { g.rotate((Math.PI * 2) / 18); g.beginPath(); g.moveTo(0, 0); g.lineTo(2400, -150); g.lineTo(2400, 150); g.closePath(); g.fill(); }
  g.restore();
}

function hateTag(g, x, y, val, size) {
  const w = size * 1.25;
  glow(g, x, y, size * 2.2, '#ff3b3b', 0.55);
  rr(g, x - w / 2, y - size / 2, w, size, size * 0.28); g.fillStyle = INK; g.fill();
  g.lineWidth = size * 0.06; g.strokeStyle = '#ff4d4f'; g.stroke();
  poly(g, [[x - size * 0.14, y + size / 2], [x + size * 0.14, y + size / 2], [x, y + size / 2 + size * 0.2]], '#ff4d4f');
  text(g, val, x, y + size * 0.05, { size: size * 0.8, color: '#ff4d4f', font: FONTS.ui, weight: 900, glow: size * 0.35, glowColor: 'rgba(255,60,60,.9)' });
}

function hook(g, lines, x, y, size) {
  let yy = y;
  for (const [str, col, sz] of lines) {
    const s = size * sz;
    text(g, str, x, yy, { size: s, color: col, font: FONTS.title, weight: 700, align: 'center', stroke: s * 0.16, strokeColor: '#ffffff', spacing: 2 });
    yy += s * 1.02;
  }
}

registerShot('thumb', { draw(g) {
  const fx = E.W * 0.31, fy = E.H * 0.66, r = 330;
  sunburst(g, fx, fy - 120);
  // the hero: giant shocked face
  glow(g, fx, fy, r * 2.0, '#ffffff', 0.45);
  bigFace(g, fx, fy, r, { outfit: outfit('you'), expr: 'shocked', look: [0.25, -0.35], rimColor: RIM, rimSide: 1 });
  // sweat drop
  g.fillStyle = '#8cccfa'; g.beginPath(); g.moveTo(fx + r * 0.62, fy - r * 0.62); g.quadraticCurveTo(fx + r * 0.78, fy - r * 0.3, fx + r * 0.62, fy - r * 0.26); g.quadraticCurveTo(fx + r * 0.46, fy - r * 0.3, fx + r * 0.62, fy - r * 0.62); g.fill();
  hateTag(g, fx, fy - r * 1.42, '3', 190);
  // red arrow from the hook to the number
  g.strokeStyle = RED; g.lineWidth = 22; g.lineCap = 'round'; g.beginPath(); g.moveTo(E.W * 0.6, 250); g.quadraticCurveTo(E.W * 0.5, 120, fx + 170, fy - r * 1.42 - 20); g.stroke();
  poly(g, [[fx + 120, fy - r * 1.42 - 30], [fx + 200, fy - r * 1.42 - 80], [fx + 196, fy - r * 1.42 + 34]], RED);
  // the hook: 3 words max
  hook(g, [['WHO', INK, 1], ['HATES', RED, 1.18], ['YOU?', INK, 1.18]], E.W * 0.75, E.H * 0.33, 190);
} });
