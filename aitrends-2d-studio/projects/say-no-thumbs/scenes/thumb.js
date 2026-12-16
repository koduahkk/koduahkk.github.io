// thumb.js — THREE thumbnail concepts, one per shot: t1 (still at 1s), t2 (3s), t3 (5s).
// "What If Nobody Could Say No for 24 Hours?": t1 the keys ("Sure!"), t2 "Will you stay?", t3 the company on a napkin.
// Replace the three draw() bodies with this video's concepts; keep the helpers in kit.js.
import { E, S, registerShot, text, FONTS, rr, glow, radGrad, linGrad, measure, poly, seg, circle } from '/engine/core.js';
import { bigFace, drawFigure, POSES } from '/engine/rig2d.js';
import { SETS } from './places.js';
import { outfit } from './_cast.js';
import { INK, RED, GOLD, GREEN, W, RIM, words, sunburst, drop, bubble, head, panic, guilty, sick } from './kit.js';


function keys(g, x, y, s, rot) {
  g.save(); g.translate(x, y); g.rotate(rot); g.scale(s, s);
  ring(g, 0, 0, 40, 12, '#c9ccd4');
  for (const [dx, a, c] of [[0, 0.25, '#f2c21a'], [16, -0.35, '#c9ccd4']]) { g.save(); g.translate(dx, 36); g.rotate(a); rr(g, -16, 0, 32, 120, 12); g.fillStyle = c; g.fill(); rr(g, 12, 70, 26, 16, 4); g.fill(); rr(g, 12, 96, 20, 14, 4); g.fill(); g.restore(); }
  rr(g, -70, 30, 60, 100, 20); g.fillStyle = INK; g.fill(); circle(g, -40, 60, 8, RED); // car fob
  g.restore();
}
import { ring as _r } from '/engine/core.js';
const ring = _r;

function hurt(g, r) {
  for (const sx of [-1, 1]) { circle(g, sx * r * 0.33, -r * 0.12, r * 0.2, W); circle(g, sx * r * 0.33 - r * 0.06, -r * 0.08, r * 0.08, INK); }
  for (const sx of [-1, 1]) seg(g, [[sx * r * 0.52, -r * 0.4], [sx * r * 0.16, -r * 0.5]], r * 0.07, W);
  g.strokeStyle = W; g.lineWidth = r * 0.08; g.beginPath(); g.arc(0, r * 0.58, r * 0.2, Math.PI + 0.5, Math.PI * 2 - 0.5); g.stroke();
  drop(g, -r * 0.4, r * 0.25, r * 0.09);
}
// ---------- 1: "Sure!" — your mouth agrees, your face screams, your hand gives Dave your keys
registerShot('t1', { draw(g) {
  sunburst(g, E.W * 0.55, E.H * 0.5, ['#fffbe8', '#ffd98a', '#f08a2c']);
  // Dave, grinning, hand out
  bigFace(g, 1650, 720, 250, { outfit: outfit('dave'), expr: 'joy', look: [-0.6, 0.1], rimColor: RIM, rimSide: -1 });
  seg(g, [[1480, 1080], [1300, 650]], 60, RIM); seg(g, [[1480, 1080], [1300, 650]], 48, INK); circle(g, 1295, 640, 50, RIM); circle(g, 1295, 640, 44, INK);
  // your arm, giving the keys
  seg(g, [[640, 1080], [1080, 600]], 66, RIM); seg(g, [[640, 1080], [1080, 600]], 54, INK);
  glow(g, 1150, 600, 260, GOLD, 0.8);
  keys(g, 1170, 520, 2.1, 0.3);
  circle(g, 1085, 600, 54, RIM); circle(g, 1085, 600, 48, INK);
  head(g, 380, 640, 320, panic, { look: [0.8, -0.1], tilt: 0.05 });
  bubble(g, 430, 50, ['"SURE!"'], 120, [560, 340, 0.25]);
  words(g, 'MY HAND?!', 1530, 150, 125, RED);
} });

// ---------- 2: "Will you stay?" — Riley in the doorway, your legs walk you out anyway
registerShot('t2', { draw(g) {
  const { GY } = SETS.bedroomNight(g, 0, { z: 1, x: 0 }, {});
  g.fillStyle = 'rgba(255,255,255,.08)'; g.fillRect(0, 0, E.W, E.H);
  head(g, 1560, 700, 260, hurt, { outfit: outfit('riley') });
  bubble(g, 1180, 90, ['"Will you', 'stay?"'], 84, [1500, 440, 0.6]);
  // door on the left, your legs walking toward it
  rr(g, 40, 200, 300, GY - 140, 10); g.fillStyle = '#5a3a24'; g.fill(); rr(g, 60, 220, 260, GY - 180, 8); g.fillStyle = '#121a33'; g.fill(); glow(g, 190, 500, 260, '#9fd0f5', 0.35);
  head(g, 760, 600, 320, guilty, { tilt: -0.06 });
  words(g, "I CAN'T", 760, 1000, 150, RED);
} });

// ---------- 3: the company, on a napkin
registerShot('t3', { draw(g) {
  const { GY } = SETS.office(g, 0, { z: 1, x: 0 }, {});
  g.fillStyle = 'rgba(255,255,255,.15)'; g.fillRect(0, 0, E.W, E.H);
  bigFace(g, 1580, 660, 240, { outfit: outfit('dana'), expr: 'smirk', look: [-0.6, 0], rimColor: RIM, rimSide: -1 });
  // the napkin
  g.save(); g.translate(1000, 560); g.rotate(-0.08); glow(g, 0, 0, 520, GOLD, 0.7);
  rr(g, -330, -230, 660, 460, 16); g.fillStyle = W; g.fill(); g.strokeStyle = '#d8dbe3'; g.lineWidth = 5; g.stroke();
  text(g, 'I GIVE DANA', 0, -110, { size: 70, color: INK, font: FONTS.title, weight: 700 });
  text(g, 'THE COMPANY', 0, 0, { size: 90, color: RED, font: FONTS.title, weight: 700 });
  g.strokeStyle = INK; g.lineWidth = 8; g.beginPath(); for (let i = 0; i <= 40; i++) { const u = i / 40; g.lineTo(-180 + u * 360, 130 + Math.sin(u * 20) * 26 * (1 - u * 0.5)); } g.stroke();
  g.restore();
  // Greg's fist with the pen
  bigFace(g, 330, 700, 270, { outfit: outfit('boss'), expr: 'sleepy', rimColor: RIM, rimSide: 1 });
  g.save(); g.translate(330, 700); circle(g, 0, 0, 270 * 0.9, S().ink); g.lineCap = 'round'; panic(g, 270, { look: [0.8, 0.2] }); g.restore();
  seg(g, [[560, 1080], [820, 700]], 60, RIM); seg(g, [[560, 1080], [820, 700]], 48, INK); seg(g, [[830, 690], [900, 600]], 16, '#3a7ae0'); circle(g, 825, 695, 46, RIM); circle(g, 825, 695, 40, INK);
  words(g, 'ON A NAPKIN', 1000, 130, 120, RED);
} });
