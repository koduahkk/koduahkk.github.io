// Round-2 thumbnails for "What If Every Lie You Told Came True?" — story moments, exaggerated faces, ≤2 words.
// tA (1s): tearing up the $2.4M ticket — "WHY?!"   tB (3s): "Mike did." — guilty side-eye   tC (5s): the fever came true — 103°F
import { E, S, registerShot, text, FONTS, rr, glow, radGrad, linGrad, measure, poly, seg, circle } from '/engine/core.js';
import { bigFace, drawFigure, POSES } from '/engine/rig2d.js';
import { SETS } from './places.js';
import { outfit } from './_cast.js';

const INK = '#121214', RED = '#e02b25', GOLD = '#f2b31a', GREEN = '#1f9a45', W = '#ffffff', RIM = '#eda33d';
function words(g, st, x, y, sz, col, o = {}) { text(g, st, x, y, { size: sz, color: col, font: FONTS.title, weight: 700, align: o.align || 'center', stroke: sz * 0.17, strokeColor: o.stroke || W, spacing: 2 }); }
function sunburst(g, cx, cy, stops, ray = 'rgba(255,255,255,.22)') {
  g.fillStyle = radGrad(g, cx, cy, 0, E.W * 1.1, stops); g.fillRect(0, 0, E.W, E.H);
  g.save(); g.translate(cx, cy); for (let i = 0; i < 16; i++) { g.rotate(Math.PI / 8); poly(g, [[0, 0], [2600, -180], [2600, 180]], ray); } g.restore();
}
function drop(g, x, y, s) { g.fillStyle = '#8fd3ff'; g.beginPath(); g.moveTo(x, y - s * 1.5); g.quadraticCurveTo(x + s, y - s * 0.2, x + s * 0.8, y + s * 0.3); g.arc(x, y + s * 0.3, s * 0.8, 0, Math.PI); g.quadraticCurveTo(x - s, y - s * 0.2, x, y - s * 1.5); g.fill(); circle(g, x - s * 0.3, y, s * 0.22, 'rgba(255,255,255,.85)'); }
function bubble(g, x, y, lines, s, tail) {
  const lh = s * 1.15, w = Math.max(...lines.map(l => measure(g, l, s, FONTS.ui, 900))) + s * 1.2, h = lh * lines.length + s * 0.8;
  glow(g, x + w / 2, y + h / 2, w * 0.8, GOLD, 0.8);
  if (tail) poly(g, [[x + w * tail[2], y + h - 6], [x + w * tail[2] + s * 0.9, y + h - 6], [tail[0], tail[1]]], W);
  rr(g, x, y, w, h, s * 0.6); g.fillStyle = W; g.fill(); g.lineWidth = s * 0.16; g.strokeStyle = GOLD; g.stroke();
  lines.forEach((l, i) => text(g, l, x + w / 2, y + s * 0.4 + lh * (i + 0.5) + 3, { size: s, color: INK, font: FONTS.ui, weight: 900 }));
}
// a head with hand-drawn, exaggerated features (the engine's faces are too calm for a thumbnail)
function head(g, cx, cy, r, feat, o = {}) {
  bigFace(g, cx, cy, r, { outfit: outfit('you'), expr: 'sleepy', rimColor: RIM, rimSide: 1, tilt: o.tilt });
  g.save(); g.translate(cx, cy); if (o.tilt) g.rotate(o.tilt); circle(g, 0, 0, r * 0.9, S().ink); g.lineCap = 'round'; g.lineJoin = 'round'; feat(g, r, o); g.restore();
}
const brows = (g, r, steep = 0.16, y = -0.5) => { for (const sx of [-1, 1]) seg(g, [[sx * r * 0.56, r * y + r * 0.02], [sx * r * 0.14, r * (y - steep)]], r * 0.085, W); };
function panic(g, r, o) {
  const lk = o.look || [0.6, 0];
  for (const sx of [-1, 1]) { circle(g, sx * r * 0.34, -r * 0.16, r * 0.25, W); circle(g, sx * r * 0.34 + lk[0] * r * 0.12, -r * 0.16 + lk[1] * r * 0.12, r * 0.075, INK); }
  brows(g, r, 0.2, -0.52);
  // horrified wail: arched top, wide bottom, two rows of teeth
  const mouth = () => { g.beginPath(); g.moveTo(-r * 0.24, r * 0.36); g.quadraticCurveTo(0, r * 0.12, r * 0.24, r * 0.36); g.lineTo(r * 0.36, r * 0.74); g.quadraticCurveTo(0, r * 0.86, -r * 0.36, r * 0.74); g.closePath(); };
  g.save(); mouth(); g.fillStyle = '#4a0e12'; g.fill(); g.clip(); g.fillStyle = W; g.fillRect(-r * 0.4, r * 0.1, r * 0.8, r * 0.3); g.fillRect(-r * 0.4, r * 0.73, r * 0.8, r * 0.2); g.restore();
  g.lineWidth = r * 0.05; g.strokeStyle = W; mouth(); g.stroke();
  drop(g, -r * 0.78, -r * 0.55, r * 0.11); drop(g, r * 0.82, -r * 0.4, r * 0.13); drop(g, r * 0.7, r * 0.1, r * 0.09);
}
function guilty(g, r) {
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
function sick(g, r) {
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
registerShot('tA', { draw(g) {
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
registerShot('tB', { draw(g) {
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
registerShot('tC', { draw(g) {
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
