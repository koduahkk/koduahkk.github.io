// sets/places.js — LIGHT MODE sets for "Who secretly hates you" (the original stick-story look):
// bright flat scenes, soft gradients, black figures with an amber rim read against light walls and skies.
// Each set: fn(g, t, cam, o) -> { GY, CX, M }. M.rim is the amber rim from the 'daylight' style.
import { E, V, mood, layer, rr, seg, circle, poly, linGrad, glow, shade, rng } from '/engine/core.js';
import * as FX from '/engine/fx2d.js';

export const groundY = () => E.H * V(0.8, 0.68);
const vgrad = (g, y0, y1, stops, x = -E.W, w = E.W * 3) => { g.fillStyle = linGrad(g, 0, y0, 0, y1, stops); g.fillRect(x, y0, w, y1 - y0); };
const floor = (g, GY, stops, lines = 'rgba(0,0,0,.06)') => { vgrad(g, GY, E.H * 2, stops); FX.floorLines(g, GY, GY + 500, lines, 0.08); };
const M0 = () => mood('day');

// ---------- OFFICE: light grey wall, big window onto a blue sky + skyline, grey floor
export function office(g, t, cam, o = {}) {
  const M = M0(), GY = groundY(), CX = E.W / 2;
  layer(g, cam, 0.3, (g) => {
    vgrad(g, -E.H, GY, ['#78acdf', '#c5dcf2']);
    FX.clouds(g, { y: GY - 760, color: '#ffffff', a: 0.5, seed: 5 });
    FX.skyline(g, { x: -E.W, y: GY - 120, w: E.W * 3, minH: 140, maxH: 560, color: '#5d79a3', windowColor: '#a9c3e6', lit: 0.5, seed: 14 });
  });
  layer(g, cam, 0.6, (g) => {
    const wy = GY - 700, wh = 560;
    g.fillStyle = linGrad(g, 0, -E.H, 0, GY, ['#f2f2f4', '#dcdee1']); g.fillRect(-E.W, -E.H, E.W * 3, wy + E.H); g.fillRect(-E.W, wy + wh, E.W * 3, E.H);
    g.fillStyle = '#b9bcc1'; for (let x = -E.W; x < E.W * 2; x += 360) g.fillRect(x, wy - 8, 16, wh + 16);
    g.fillRect(-E.W, wy - 10, E.W * 3, 12); g.fillRect(-E.W, wy + wh - 4, E.W * 3, 12);
  });
  layer(g, cam, 0.9, (g) => {
    floor(g, GY - 4, ['#a7aaaf', '#8a8d92']);
    g.fillStyle = '#c7c9cc'; g.fillRect(-E.W, GY - 16, E.W * 3, 14);
    if (o.desks !== false) for (const dx of [-760, 760]) desk(g, CX + dx, GY);
  });
  return { GY, CX, M };
}
export function desk(g, x, GY) {
  const c = '#6f737c'; rr(g, x - 130, GY - 112, 260, 14, 5); g.fillStyle = c; g.fill();
  seg(g, [[x - 110, GY - 100], [x - 110, GY]], 8, c); seg(g, [[x + 110, GY - 100], [x + 110, GY]], 8, c);
  rr(g, x - 60, GY - 204, 120, 80, 8); g.fillStyle = '#3b3f48'; g.fill(); rr(g, x - 52, GY - 196, 104, 64, 4); g.fillStyle = '#9fd0f5'; g.fill();
  g.fillStyle = 'rgba(255,255,255,.7)'; for (let i = 0; i < 3; i++) g.fillRect(x - 42, GY - 186 + i * 16, 40 + i * 14, 6);
  seg(g, [[x, GY - 124], [x, GY - 114]], 6, '#3b3f48');
}
export function board(g, x, GY, t, M, label = 'MONDAY GOALS', crash = false) {
  const c = '#6f737c'; seg(g, [[x, GY], [x, GY - 300]], 8, c); seg(g, [[x - 70, GY], [x + 70, GY]], 8, c);
  rr(g, x - 210, GY - 560, 420, 280, 8); g.fillStyle = c; g.fill(); rr(g, x - 200, GY - 550, 400, 260, 6); g.fillStyle = '#ffffff'; g.fill();
  g.fillStyle = '#121214'; g.font = '900 26px Nunito'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(label, x, GY - 515);
  const k = Math.min(1, t / 1.6), pts = crash ? [[-160, -360], [-80, -380], [0, -370], [60, -330], [160, -300]] : [[-160, -310], [-80, -340], [0, -360], [80, -410], [160, -470]];
  g.strokeStyle = crash ? '#cc2e33' : '#2f9b5a'; g.lineWidth = 6; g.lineCap = 'round'; g.beginPath();
  const n = 1 + k * (pts.length - 1); g.moveTo(x + pts[0][0], GY + pts[0][1]);
  for (let i = 1; i < pts.length; i++) { const f = Math.min(1, Math.max(0, n - i)); if (f <= 0) break; g.lineTo(x + pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * f, GY + pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * f); }
  g.stroke();
}

// ---------- STREET: warm daylight, beige houses, fence, lamp, tan pavement
function house(g, x, GY, w, h, wall, roof, seed) {
  const r = rng(seed); g.fillStyle = wall; g.fillRect(x, GY - 40 - h, w, h);
  poly(g, [[x - 30, GY - 40 - h], [x + w / 2, GY - 40 - h - 150], [x + w + 30, GY - 40 - h]], roof);
  for (let i = 0; i < 3; i++) for (let j = 0; j < 2; j++) { const wx = x + w * (0.12 + i * 0.29), wy = GY - 40 - h + 40 + j * h * 0.42; g.fillStyle = '#ffffff'; g.fillRect(wx - 6, wy - 6, w * 0.18 + 12, h * 0.26 + 12); g.fillStyle = r() < 0.5 ? '#9fc3e6' : '#bcd6ee'; g.fillRect(wx, wy, w * 0.18, h * 0.26); }
  g.fillStyle = '#8a5a3b'; g.fillRect(x + w / 2 - 34, GY - 40 - 150, 68, 150);
}
export function street(g, t, cam, o = {}) {
  const M = M0(), GY = groundY(), CX = E.W / 2;
  layer(g, cam, 0.15, (g) => { vgrad(g, -E.H, GY, ['#8fb9e3', '#e9dcc4', '#e7cfa9']); FX.sun(g, CX - 560, GY - 620, 60, '#fffaf0', '#ffe9b0', 3); FX.clouds(g, { y: GY - 820, color: '#ffffff', a: 0.55, seed: 2 }); });
  layer(g, cam, 0.35, (g) => { g.fillStyle = '#d2c3a6'; const r = rng(4); for (let i = 0; i < 18; i++) { const x = -E.W + r() * E.W * 3, rad = 90 + r() * 120; g.beginPath(); g.arc(x, GY - 200, rad, Math.PI, 0); g.fill(); } });
  layer(g, cam, 0.55, (g) => {
    const H = [['#e6d2b0', '#a8865f'], ['#dcc6a2', '#8f6f52'], ['#eadbbf', '#b0805a']];
    [[-1500, 600, 420], [-780, 560, 380], [-90, 640, 450], [700, 580, 400], [1430, 620, 440], [2150, 560, 390]].forEach(([hx, w, h], i) => house(g, hx, GY, w, h, H[i % 3][0], H[i % 3][1], i + 1));
    g.fillStyle = '#5b4e45'; for (let x = -E.W; x < E.W * 2; x += 16) g.fillRect(x, GY - 120, 4, 82);
    g.fillRect(-E.W, GY - 110, E.W * 3, 6); g.fillRect(-E.W, GY - 66, E.W * 3, 6);
    for (const tx of [-1200, -300, 520, 1300, 2000]) FX.tree(g, tx, GY - 40, 1.6, '#7fa36a');
  });
  layer(g, cam, 0.9, (g) => {
    floor(g, GY - 40, ['#d6b58f', '#c49c74'], 'rgba(90,60,30,.08)');
    for (const lx of [-900, 1150]) { seg(g, [[CX + lx, GY], [CX + lx, GY - 420]], 8, '#3b3b40'); circle(g, CX + lx, GY - 426, 16, '#fde7a6'); }
  });
  return { GY, CX, M };
}

// ---------- KITCHEN: warm orange, cream counter, night window, pendant lamp (cool blue variant for Jordan's place)
export function kitchen(g, t, cam, o = {}) {
  const cool = o.mood === 'interiorCool', M = M0(), GY = groundY(), CX = E.W / 2;
  const W1 = cool ? ['#a9c0de', '#8fa8cb'] : ['#e39a5c', '#cf8146'], cab = cool ? '#6f86ad' : '#b86a32', fl = cool ? ['#7d92b5', '#66799b'] : ['#a8622f', '#8e5126'];
  layer(g, cam, 0.6, (g) => {
    vgrad(g, -E.H, GY, W1);
    FX.windowFrame(g, { x: CX + 260, y: GY - 640, w: 420, h: 300, cols: 2, rows: 2, frame: '#f1e3c6', bar: 12 }, (g, x, y, w, h) => {
      g.fillStyle = linGrad(g, 0, y, 0, y + h, ['#2d3561', '#4a4f86']); g.fillRect(x, y, w, h); FX.moon(g, x + w * 0.7, y + h * 0.3, 22); FX.stars(g, t, { count: 24, area: [x, y, w, h * 0.7], seed: 9 });
    });
    for (let x = -E.W; x < E.W * 2; x += 260) { rr(g, x, GY - 560, 220, 150, 8); g.fillStyle = shade(cab, 0.15); g.fill(); }
    FX.counter(g, { x: -E.W, y: GY - 10, w: E.W * 3, h: 150, color: cab, top: '#f6eed9', doors: 30 });
    FX.clock(g, CX - 420, GY - 600, 46, t, { speed: 0.02, face: '#ffffff', ink: '#121214' });
    seg(g, [[CX, -E.H], [CX, GY - 520]], 3, '#3a2a20'); poly(g, [[CX - 70, GY - 470], [CX + 70, GY - 470], [CX + 34, GY - 525], [CX - 34, GY - 525]], '#2e2e36');
    glow(g, CX, GY - 470, 300, '#fff1c8', 0.45);
  });
  layer(g, cam, 0.9, (g) => floor(g, GY - 10, fl, 'rgba(0,0,0,.08)'));
  return { GY, CX, M };
}
export function dinnerTable(g, x, GY) {
  const c = '#5a3a26', top = GY - 120;
  rr(g, x - 330, top, 660, 18, 6); g.fillStyle = c; g.fill();
  for (const dx of [-290, 290]) seg(g, [[x + dx, top + 10], [x + dx, GY]], 10, c);
  for (const dx of [-150, 150]) { g.fillStyle = '#ffffff'; g.beginPath(); g.ellipse(x + dx, top - 4, 48, 9, 0, 0, 7); g.fill(); }
  rr(g, x - 60, top - 26, 120, 26, 6); g.fillStyle = '#d9a05a'; g.fill();
}

// ---------- CITY: bright morning skyline (or the original dusk skyline at night)
export function city(g, t, cam, o = {}) {
  const night = o.mood === 'night', M = M0(), GY = groundY(), CX = E.W / 2;
  layer(g, cam, 0.1, (g) => {
    if (night) { vgrad(g, -E.H, GY, ['#2d3561', '#8e6c8a', '#f0a96b']); FX.stars(g, t, { count: 60, area: [-E.W, -E.H, E.W * 3, E.H], seed: 4 }); }
    else { vgrad(g, -E.H, GY, ['#8fb9e3', '#cfe1f1', '#f6dcb8']); FX.sun(g, CX + 140, GY - 300, 70, '#fffaf0', '#ffe2a0', 4); FX.clouds(g, { y: GY - 760, color: '#ffffff', a: 0.55, seed: 7 }); }
  });
  layer(g, cam, 0.3, (g) => FX.skyline(g, { x: -E.W, y: GY - 60, w: E.W * 3, minH: 140, maxH: 520, color: night ? '#3a3f6a' : '#8aa3c8', windowColor: night ? '#ffd98a' : '#d6e4f4', lit: 0.3, seed: 21 }));
  layer(g, cam, 0.55, (g) => FX.skyline(g, { x: -E.W, y: GY, w: E.W * 3, minH: 90, maxH: 360, color: night ? '#2a2f55' : '#5d79a3', windowColor: night ? '#ffd98a' : '#a9c3e6', lit: 0.4, seed: 5, minW: 40, maxW: 110 }));
  layer(g, cam, 0.9, (g) => floor(g, GY, night ? ['#2f3d63', '#1f2846'] : ['#5f6f8f', '#4a5875'], 'rgba(0,0,0,.08)'));
  return { GY, CX, M };
}

// ---------- BEDROOM: cream walls, big window (blue morning sky, or night sky with a warm lamp on)
export function bedroom(g, t, cam, o = {}) {
  const night = o.night, M = M0(), GY = groundY(), CX = E.W / 2;
  layer(g, cam, 0.6, (g) => {
    vgrad(g, -E.H, GY, night ? ['#d9cbe6', '#bfaed6'] : ['#f6ead8', '#ead6b9']);
    FX.windowFrame(g, { x: CX - 360, y: GY - 700, w: 720, h: 470, cols: 3, rows: 2, frame: '#ffffff', bar: 14 }, (g, x, y, w, h) => {
      g.fillStyle = linGrad(g, 0, y, 0, y + h, night ? ['#1d2550', '#3a3f7a'] : ['#78acdf', '#cfe2f4']); g.fillRect(x, y, w, h);
      if (night) { FX.moon(g, x + w * 0.75, y + h * 0.28, 30); FX.stars(g, t, { count: 40, area: [x, y, w, h * 0.7], seed: 2 }); }
      else { FX.sun(g, x + w * 0.3, y + h * 0.55, 46, '#fffaf0', '#ffe9b0', 3); FX.clouds(g, { y: y + 60, color: '#ffffff', a: 0.6, seed: 3 }); }
      FX.skyline(g, { x, y: y + h, w, minH: 40, maxH: 150, color: night ? '#2a2f55' : '#8aa3c8', windowColor: night ? '#ffd98a' : '#d6e4f4', lit: 0.35, seed: 12 });
    });
    if (night) { const lx = CX + 560; rr(g, lx - 40, GY - 260, 80, 160, 8); g.fillStyle = '#8b6a4a'; g.fill(); poly(g, [[lx - 60, GY - 300], [lx + 60, GY - 300], [lx + 40, GY - 370], [lx - 40, GY - 370]], '#fff1c8'); glow(g, lx, GY - 330, 360, '#ffe2a0', 0.55); }
  });
  layer(g, cam, 0.9, (g) => {
    floor(g, GY, night ? ['#8f7fae', '#76669a'] : ['#c9a27c', '#b08b66'], 'rgba(0,0,0,.07)');
    if (o.bed !== false) FX.bed(g, { x: CX - 820, y: GY, w: 520, color: '#7fa3d6', frame: '#8b6a4a', pillow: '#ffffff' });
  });
  return { GY, CX, M };
}

// ---------- BATHROOM: pale blue tiles, bright bar light over the mirror
export function bathroom(g, t, cam, o = {}) {
  const M = M0(), GY = groundY(), CX = E.W / 2;
  layer(g, cam, 0.6, (g) => {
    vgrad(g, -E.H, GY, ['#eef4f7', '#d6e4ec']);
    g.strokeStyle = '#bccfdb'; g.lineWidth = 3;
    for (let x = -E.W; x < E.W * 2; x += 80) { g.beginPath(); g.moveTo(x, GY - 440); g.lineTo(x, GY); g.stroke(); }
    for (let y = GY - 440; y < GY; y += 80) { g.beginPath(); g.moveTo(-E.W, y); g.lineTo(E.W * 2, y); g.stroke(); }
    const lx = o.mirrorX ?? CX + 330; rr(g, lx - 110, GY - 760, 220, 18, 8); g.fillStyle = '#ffffff'; g.fill(); glow(g, lx, GY - 750, 300, '#ffffff', 0.6);
  });
  layer(g, cam, 0.9, (g) => floor(g, GY, ['#a9bccb', '#91a6b7'], 'rgba(0,0,0,.07)'));
  return { GY, CX, M };
}
// mirror: frame + glass; inside(g, x, top, w, h) paints the reflection
export function mirror(g, x, GY, M, inside) {
  const w = 400, h = 500, top = GY - 720;
  rr(g, x - w / 2 - 16, top - 16, w + 32, h + 32, 18); g.fillStyle = '#6b7a8c'; g.fill();
  g.save(); rr(g, x - w / 2, top, w, h, 10); g.clip();
  g.fillStyle = linGrad(g, x - w / 2, top, x + w / 2, top + h, ['#cfe1ee', '#b3cde0', '#d4e6f2']); g.fillRect(x - w / 2, top, w, h);
  inside?.(g, x, top, w, h);
  poly(g, [[x - w * 0.3, top], [x - w * 0.05, top], [x - w * 0.45, top + h], [x - w * 0.7, top + h]], 'rgba(255,255,255,.25)');
  g.restore();
  rr(g, x - w / 2 - 40, GY - 210, w + 80, 26, 8); g.fillStyle = '#ffffff'; g.fill();
  g.fillStyle = '#c3d3df'; g.fillRect(x - w / 2 - 20, GY - 184, w + 40, 184);
}

// ---------- HALLWAY: beige wall, wooden front door with warm light under it, clock, night window
export function hallway(g, t, cam, o = {}) {
  const M = M0(), GY = groundY(), CX = E.W / 2, dx = o.doorX ?? CX - 420;
  layer(g, cam, 0.6, (g) => {
    vgrad(g, -E.H, GY, ['#e2d6c6', '#cdbda8']);
    g.fillStyle = '#b9a68f'; g.fillRect(-E.W, GY - 140, E.W * 3, 10);
    FX.door(g, { x: dx - 110, y: GY, w: 220, h: 470, color: '#7a4f36', open: 0, light: '#ffd59a' });
    g.fillStyle = '#ffd59a'; g.fillRect(dx - 110, GY - 8, 220, 8); glow(g, dx, GY - 4, 220, '#ffb860', 0.5 + 0.15 * Math.sin(t * 7));
    circle(g, dx + 80, GY - 230, 10, '#e0b860');
    FX.clock(g, CX + 520, GY - 600, 50, t, { speed: 0.02, face: '#ffffff', ink: '#121214' });
    FX.windowFrame(g, { x: CX + 140, y: GY - 620, w: 220, h: 300, cols: 1, rows: 2, frame: '#ffffff', bar: 10 }, (g, x, y, w, h) => { g.fillStyle = linGrad(g, 0, y, 0, y + h, ['#1d2550', '#3a3f7a']); g.fillRect(x, y, w, h); FX.moon(g, x + w * 0.6, y + h * 0.3, 18); });
  });
  layer(g, cam, 0.9, (g) => floor(g, GY, ['#9c8670', '#86705b'], 'rgba(0,0,0,.08)'));
  return { GY, CX, M };
}

// ---------- PAPER: title / bridge card background (#F1EFEA + fine grain)
export function paper(g) {
  g.fillStyle = '#f1efea'; g.fillRect(-E.W, -E.H, E.W * 3, E.H * 3);
  const r = rng(11); g.fillStyle = 'rgba(0,0,0,.035)'; for (let i = 0; i < 1400; i++) g.fillRect(r() * E.W, r() * E.H, 2, 2);
}

export const SETS = { office, street, kitchen, city, bedroom, bedroomNight: (g, t, cam, o = {}) => bedroom(g, t, cam, { ...o, night: true }), bathroom, hallway };
