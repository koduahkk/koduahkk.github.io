// thumb.js — THREE thumbnail concepts, one per shot: t1 (still at 1s), t2 (3s), t3 (5s).
// Reference implementation from "What If Every Lie You Told Came True?": t1 lottery (the winner), t2 "Mike did.", t3 fever.
// Replace the three draw() bodies with this video's concepts; keep the helpers in kit.js.
import { E, S, registerShot, text, FONTS, rr, glow, radGrad, linGrad, measure, poly, seg, circle } from '/engine/core.js';
import { bigFace, drawFigure, POSES } from '/engine/rig2d.js';
import { SETS } from './places.js';
import { outfit } from './_cast.js';
import { INK, RED, GOLD, GREEN, W, RIM, words, sunburst, drop, bubble, head, panic, guilty, sick } from './kit.js';

// ---------- A: tearing up the winning ticket
function ticket(g) {
  const w = 760, h = 380;
  rr(g, -w / 2, -h / 2, w, h, 26); g.fillStyle = linGrad(g, 0, -h / 2, 0, h / 2, ['#fff3a8', '#ffd23f', '#f5a800']); g.fill(); g.lineWidth = 10; g.strokeStyle = '#8a5a00'; g.stroke();
  g.save(); rr(g, -w / 2, -h / 2, w, h, 26); g.clip(); g.fillStyle = RED; g.fillRect(-w / 2, -h / 2, w, 96); g.restore();
  text(g, '★ MEGA LOTTO ★', 0, -h / 2 + 50, { size: 56, color: W, font: FONTS.ui, weight: 900, spacing: 3 });
  text(g, 'JACKPOT WINNER', 0, -36, { size: 40, color: '#8a5a00', font: FONTS.ui, weight: 900, spacing: 4 });
  text(g, '$2,400,000', 0, 46, { size: 120, color: GREEN, font: FONTS.ui, weight: 900, stroke: 10, strokeColor: W });
  [7, 14, 22, 31, 40, 48].forEach((n, i) => { const x = -250 + i * 100; circle(g, x, 140, 34, W); text(g, String(n), x, 142, { size: 34, color: INK, font: FONTS.ui, weight: 900 }); });
}
const X0 = 105; // tear line, local x: left half reads "$2,400", right half ",000"
const jag = (sgn) => { const p = [[sgn * 900, -260]]; for (let i = 0, y = -230; y <= 230; i++, y += 46) p.push([X0 + (i % 2 ? 18 : -18) + (i % 3 ? 6 : -4), y]); p.push([sgn * 900, 260]); return p; };
const tx = (C, t, a, l) => [C[0] + t[0] + Math.cos(a) * l[0] - Math.sin(a) * l[1], C[1] + t[1] + Math.sin(a) * l[0] + Math.cos(a) * l[1]];
function fist(g, x, y, ang, front) {
  g.save(); g.translate(x, y); g.rotate(ang);
  if (!front) { circle(g, 0, 0, 60, RIM); circle(g, 0, 0, 54, INK); for (const dx of [-30, -6, 18]) { circle(g, dx, -46, 20, RIM); circle(g, dx, -46, 16, INK); } }
  else { rr(g, -18, -6, 70, 40, 20); g.fillStyle = RIM; g.fill(); rr(g, -14, -2, 62, 32, 16); g.fillStyle = INK; g.fill(); }
  g.restore();
}
registerShot('t1', { draw(g) {
  sunburst(g, E.W * 0.66, E.H * 0.52, ['#f4fcff', '#9fdcff', '#2f7fca']);
  const C = [1250, 610], halves = [[-1, [-40, 30], -0.15], [1, [55, -8], 0.13]];
  glow(g, C[0], C[1], 760, GOLD, 0.8);
  // grips sit on the top edge, either side of the tear
  const grips = [[-1, X0 - 120], [1, X0 + 120]].map(([sgn, lx], i) => { const [, t, a] = halves[i]; return { p: tx(C, t, a, [lx, -175]), a }; });
  // arms behind the ticket
  [[760, 1140], [1560, 1140]].forEach((sh, i) => { const f = grips[i].p; seg(g, [sh, f], 66, RIM); seg(g, [sh, f], 54, INK); });
  grips.forEach(({ p, a }) => fist(g, p[0], p[1], a, false));
  for (const [sgn, t, a] of halves) {
    g.save(); g.translate(C[0] + t[0], C[1] + t[1]); g.rotate(a);
    g.save(); g.beginPath(); jag(sgn).forEach((q, i) => i ? g.lineTo(...q) : g.moveTo(...q)); g.closePath(); g.clip(); ticket(g);
    // torn white paper edge
    g.beginPath(); jag(sgn).slice(1, -1).forEach((q, i) => i ? g.lineTo(...q) : g.moveTo(...q)); g.lineWidth = 16; g.strokeStyle = '#fffaf0'; g.stroke(); g.restore();
    g.restore();
  }
  grips.forEach(({ p, a }) => fist(g, p[0], p[1], a, true));
  const T = tx(C, [10, 10], 0, [X0, 0]);
  [[T[0] - 30, T[1] - 300, 0.5], [T[0] + 40, T[1] - 340, -0.7], [T[0] - 50, T[1] + 300, 1.1], [T[0] + 30, T[1] + 350, -0.3], [T[0] + 90, T[1] - 250, 0.9]].forEach(([x, y, r]) => { g.save(); g.translate(x, y); g.rotate(r); g.fillStyle = '#ffd23f'; g.fillRect(-16, -9, 32, 18); g.fillStyle = '#fffaf0'; g.fillRect(-16, 5, 32, 4); g.restore(); });
  // you, horrified
  head(g, 370, 650, 310, panic, { look: [0.75, -0.05], tilt: 0.06 });
  words(g, 'WHY?!', 1560, 170, 220, RED);
} });

// ---------- B: "Mike did."
registerShot('t2', { draw(g) {
  const { GY, M } = SETS.office(g, 0, { z: 1, x: 0 }, {});
  g.fillStyle = 'rgba(255,255,255,.12)'; g.fillRect(0, 0, E.W, E.H);
  const rim = { color: M.rim || RIM, dir: [-0.8, -0.5] };
  // Mike holding the broken printer piece, confused
  drawFigure(g, { x: 1180, y: GY + 40, s: 2.5, facing: 1, outfit: outfit('mike'), pose: POSES.holdFront, expr: 'confused', rim });
  g.save(); g.translate(1180 + 36 * 2.5, GY + 40 - 152 * 2.5); g.rotate(0.3); poly(g, [[-40, -20], [50, -34], [44, 18], [10, 30], [-34, 16]], '#cfd3da'); seg(g, [[-40, -20], [50, -34], [44, 18], [10, 30], [-34, 16], [-40, -20]], 5, '#5a5f6a'); g.restore();
  // Greg pointing at him
  drawFigure(g, { x: 1640, y: GY + 40, s: 2.6, facing: -1, outfit: outfit('boss'), pose: POSES.point, expr: 'angry', rim });
  bubble(g, 1330, 90, ['MY OFFICE.', 'NOW.'], 62, [1600, GY - 600, 0.6]);
  // you, foreground, guilty
  head(g, 420, 760, 360, guilty);
  bubble(g, 90, 110, ['"Mike did."'], 92, [360, 420, 0.5]);
} });

// ---------- C: the fever came true
registerShot('t3', { draw(g) {
  sunburst(g, E.W * 0.36, E.H * 0.55, ['#fff4ec', '#ffb38a', '#e8553a'], 'rgba(255,255,255,.18)');
  // pillow
  rr(g, 120, 330, 900, 420, 180); g.fillStyle = '#ffffff'; g.fill(); g.lineWidth = 8; g.strokeStyle = '#e4dcd4'; g.stroke();
  head(g, 560, 560, 300, sick, { tilt: -0.1 });
  // thermometer from the mouth
  const m0 = [640, 690], m1 = [1180, 610];
  seg(g, [m0, m1], 44, '#5a5f6a'); seg(g, [m0, m1], 34, '#f6f8fb'); seg(g, [[m0[0] + 30, m0[1] - 4], [m1[0] - 40, m1[1] + 6]], 10, RED); circle(g, m0[0] + 10, m0[1], 22, RED);
  // quilt
  g.fillStyle = linGrad(g, 0, 820, 0, E.H, ['#3a6ea5', '#284f7a']); g.beginPath(); g.moveTo(-20, 860); g.quadraticCurveTo(700, 790, 1400, 880); g.quadraticCurveTo(1700, 900, E.W + 20, 860); g.lineTo(E.W + 20, E.H + 20); g.lineTo(-20, E.H + 20); g.closePath(); g.fill();
  for (let i = 0; i < 9; i++) seg(g, [[i * 240 - 40, 900], [i * 240 + 60, E.H]], 6, 'rgba(255,255,255,.25)');
  // readout
  g.save(); g.translate(1480, 600); g.rotate(-0.04); glow(g, 0, 0, 480, RED, 0.75); rr(g, -310, -170, 620, 340, 50); g.fillStyle = '#16161c'; g.fill(); g.lineWidth = 12; g.strokeStyle = RED; g.stroke();
  text(g, '103.4°F', 0, 10, { size: 150, color: '#ff4d42', font: FONTS.ui, weight: 900, glow: 40, glowColor: 'rgba(255,60,50,.9)' }); g.restore();
  words(g, 'IT WORKED.', 1480, 200, 150, INK);
  bubble(g, 60, 60, ['"I\'ve got a', 'terrible fever."'], 64, null);
} });
