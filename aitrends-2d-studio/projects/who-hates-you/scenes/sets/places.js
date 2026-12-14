// sets/places.js — every location of "Who secretly hates you". Each set: fn(g, t, cam, o) -> { GY, CX, M }.
// Value structure: walls/floors dark from the mood, 1–3 bright accents (window, lamp, screen) behind the actors.
import { E, V, mood, layer, backdrop, rr, seg, circle, poly, linGrad, radGrad, glow, alpha, shade, mix } from '/engine/core.js';
import * as FX from '/engine/fx2d.js';

export const groundY = () => E.H * V(0.8, 0.68);

// ---------- OFFICE: open-plan office, huge window wall onto a morning skyline (key light = window behind actors)
export function office(g, t, cam, o = {}) {
  const M = mood(o.mood || 'golden'), GY = groundY(), CX = E.W / 2;
  const wall = shade(M.wall, -0.35), wallDark = shade(M.wall, -0.6);
  layer(g, cam, 0.15, (g) => { backdrop(g, M.sky); FX.sun(g, CX + 380, GY - 560, 58, '#fff3dc', M.key, 4); FX.clouds(g, { y: GY - 760, color: '#ffe7c7', a: 0.12, seed: 5 }); });
  layer(g, cam, 0.35, (g) => FX.skyline(g, { x: -E.W, y: GY - 120, w: E.W * 3, minH: 120, maxH: 520, color: mix(M.sky[0], wallDark, 0.55), windowColor: alpha(M.practical, 0.45), lit: 0.18, seed: 14 }));
  layer(g, cam, 0.6, (g) => {
    const top = GY - 760, wy = top + 70, wh = GY - 130 - wy;
    // wall with a long window band (we cut the window out by painting the wall around it)
    g.fillStyle = wall; g.fillRect(-E.W, -E.H, E.W * 3, wy + E.H); g.fillRect(-E.W, wy + wh, E.W * 3, E.H);
    g.fillStyle = wallDark; for (let x = -E.W; x < E.W * 2; x += 330) g.fillRect(x, wy - 6, 22, wh + 12);   // mullions
    g.fillStyle = alpha(wallDark, 0.6); g.fillRect(-E.W, wy + wh - 10, E.W * 3, 10);
    for (let i = 0; i < 9; i++) g.fillRect(-E.W, wy + 12 + i * 9, E.W * 3, 2);  // blinds pulled up
    // ceiling lights
    for (let x = -E.W + 200; x < E.W * 2; x += 520) { rr(g, x, top - 30, 160, 10, 4); g.fillStyle = '#fff2dc'; g.fill(); glow(g, x + 80, top - 24, 160, M.practical, 0.25); }
  });
  layer(g, cam, 0.9, (g) => {
    g.fillStyle = linGrad(g, 0, GY - 4, 0, GY + 360, [shade(M.floor, -0.15), shade(M.dark, -0.3)]); g.fillRect(-E.W, GY - 4, E.W * 3, E.H * 2);
    FX.floorLines(g, GY, GY + 500, 'rgba(0,0,0,.22)', 0.08);
    FX.pool(g, CX, GY + 20, 700, 60, M.key, 0.14);
    if (o.desks !== false) for (const dx of [-760, 760]) desk(g, CX + dx, GY, M);
  });
  return { GY, CX, M };
}
export function desk(g, x, GY, M) {
  const c = shade(M.dark, -0.2); rr(g, x - 130, GY - 112, 260, 14, 5); g.fillStyle = c; g.fill();
  seg(g, [[x - 110, GY - 100], [x - 110, GY]], 8, c); seg(g, [[x + 110, GY - 100], [x + 110, GY]], 8, c);
  FX.screen(g, { x: x - 52, y: GY - 196, w: 104, h: 66, bg: '#18243a', glowC: '#8fd0ff', a: 0.18 }, (g, sx, sy, w, h) => { g.fillStyle = 'rgba(143,208,255,.5)'; for (let i = 0; i < 4; i++) g.fillRect(sx + 10, sy + 10 + i * 12, w * (0.3 + (i % 3) * 0.2), 4); });
  seg(g, [[x, GY - 128], [x, GY - 114]], 6, c);
}
// whiteboard on a stand, with a chart that draws on; label is uppercase
export function board(g, x, GY, t, M, label = 'MONDAY GOALS', crash = false) {
  const c = shade(M.dark, -0.2); seg(g, [[x, GY], [x, GY - 300]], 8, c); seg(g, [[x - 70, GY], [x + 70, GY]], 8, c);
  rr(g, x - 210, GY - 560, 420, 280, 8); g.fillStyle = c; g.fill(); rr(g, x - 200, GY - 550, 400, 260, 6); g.fillStyle = '#e9e4dc'; g.fill();
  g.fillStyle = '#2a2430'; g.font = '900 26px Nunito'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(label, x, GY - 515);
  const k = Math.min(1, t / 1.6), pts = crash ? [[-160, -360], [-80, -380], [0, -370], [60, -330], [160, -300]] : [[-160, -310], [-80, -340], [0, -360], [80, -410], [160, -470]];
  g.strokeStyle = crash ? '#d64a33' : '#2f9b5a'; g.lineWidth = 6; g.lineCap = 'round'; g.beginPath();
  const n = 1 + k * (pts.length - 1); g.moveTo(x + pts[0][0], GY + pts[0][1]);
  for (let i = 1; i < pts.length; i++) { const f = Math.min(1, Math.max(0, n - i)); if (f <= 0) break; g.lineTo(x + pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * f, GY + pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * f); }
  g.stroke();
}

// ---------- STREET: suburban street, low morning sun, houses with lit windows, fence, lamp posts
export function street(g, t, cam, o = {}) {
  const M = mood(o.mood || 'golden'), GY = groundY(), CX = E.W / 2;
  layer(g, cam, 0.12, (g) => { backdrop(g, M.sky); FX.sun(g, CX - 520, GY - 420, 70, '#fff3dc', M.key, 5); FX.godRays(g, CX - 520, GY - 420, { count: 9, angle: 0.25, spread: 1.4, len: 1900, a: 0.05, t }); FX.clouds(g, { y: GY - 820, color: '#ffe7c7', a: 0.14, seed: 2 }); });
  layer(g, cam, 0.3, (g) => FX.hills(g, { y: GY - 210, amp: 50, color: mix(M.sky[1], M.dark, 0.55), seed: 4 }));
  layer(g, cam, 0.55, (g) => {
    const fc = shade(M.wall, -0.3);
    for (const [hx, w, h, seed] of [[-1500, 620, 430, 3], [-760, 560, 380, 8], [-80, 640, 460, 1], [700, 580, 400, 6], [1420, 620, 440, 9], [2140, 560, 390, 4]]) {
      FX.facade(g, { x: hx, y: GY - 40, w, h, color: fc, win: M.practical, dark: shade(fc, -0.4), cols: 3, rows: 2, lit: 0.55, seed, door: true });
      poly(g, [[hx - 30, GY - 40 - h], [hx + w / 2, GY - 40 - h - 150], [hx + w + 30, GY - 40 - h]], shade(fc, -0.35));
    }
    for (let x = -E.W; x < E.W * 2; x += 18) seg(g, [[x, GY - 40], [x, GY - 120]], 4, shade(M.dark, -0.2));
    seg(g, [[-E.W, GY - 105], [E.W * 2, GY - 105]], 5, shade(M.dark, -0.2)); seg(g, [[-E.W, GY - 60], [E.W * 2, GY - 60]], 5, shade(M.dark, -0.2));
    for (const tx of [-1200, -300, 520, 1300, 2000]) FX.tree(g, tx, GY - 40, 1.6, shade(M.dark, -0.1));
  });
  layer(g, cam, 0.9, (g) => {
    g.fillStyle = linGrad(g, 0, GY - 40, 0, GY + 300, [shade(M.road, 0.05), shade(M.dark, -0.3)]); g.fillRect(-E.W, GY - 40, E.W * 3, E.H * 2);
    g.fillStyle = 'rgba(255,220,170,.08)'; g.fillRect(-E.W, GY - 40, E.W * 3, 6);
    for (const lx of [-900, 1150]) FX.lampPost(g, CX + lx, GY, 420, { light: M.practical, on: false });
    FX.pool(g, CX, GY + 10, 760, 70, M.key, 0.16);
  });
  return { GY, CX, M };
}

// ---------- KITCHEN: warm evening kitchen, window to night sky, pendant lamp over the table
export function kitchen(g, t, cam, o = {}) {
  const M = mood(o.mood || 'interiorWarm'), N = mood('night'), GY = groundY(), CX = E.W / 2;
  const wall = shade(M.wall, -0.25), wallDark = shade(M.wall, -0.55);
  layer(g, cam, 0.55, (g) => {
    g.fillStyle = linGrad(g, 0, 0, 0, GY, [wallDark, wall]); g.fillRect(-E.W, -E.H, E.W * 3, GY + E.H);
    FX.windowFrame(g, { x: CX + 260, y: GY - 640, w: 420, h: 300, cols: 2, rows: 2, frame: wallDark, bar: 12 }, (g, x, y, w, h) => {
      g.fillStyle = linGrad(g, 0, y, 0, y + h, N.sky); g.fillRect(x, y, w, h); FX.moon(g, x + w * 0.7, y + h * 0.3, 22); FX.stars(g, t, { count: 30, area: [x, y, w, h * 0.7], seed: 9 });
      FX.skyline(g, { x, y: y + h, w, minH: 30, maxH: 110, color: '#141a33', windowColor: alpha(M.practical, 0.7), lit: 0.3, seed: 3 });
    });
    FX.counter(g, { x: -E.W, y: GY - 10, w: E.W * 3, h: 150, color: shade(M.dark, 0.05), top: shade(M.wall, 0.05), doors: 30 });
    for (let x = -E.W; x < E.W * 2; x += 260) { rr(g, x, GY - 560, 220, 150, 8); g.fillStyle = shade(M.wall, -0.4); g.fill(); }
    FX.clock(g, CX - 420, GY - 600, 46, t, { speed: 0.02 });
    // pendant lamp
    seg(g, [[CX, -E.H], [CX, GY - 520]], 3, wallDark); poly(g, [[CX - 70, GY - 470], [CX + 70, GY - 470], [CX + 34, GY - 525], [CX - 34, GY - 525]], shade(M.dark, -0.1));
    glow(g, CX, GY - 470, 380, M.practical, 0.55); FX.lightCone(g, CX, GY - 470, { angle: Math.PI / 2, spread: 0.9, len: 650, color: M.practical, a: 0.12 });
  });
  layer(g, cam, 0.9, (g) => {
    g.fillStyle = linGrad(g, 0, GY - 10, 0, GY + 300, [shade(M.floor, -0.05), shade(M.dark, -0.35)]); g.fillRect(-E.W, GY - 10, E.W * 3, E.H * 2);
    FX.floorLines(g, GY, GY + 500, 'rgba(0,0,0,.25)', 0.07); FX.pool(g, CX, GY + 20, 520, 60, M.practical, 0.22);
  });
  return { GY, CX, M };
}
export function dinnerTable(g, x, GY, M) {
  const c = shade(M.dark, -0.25), top = GY - 120;
  rr(g, x - 330, top, 660, 18, 6); g.fillStyle = c; g.fill(); g.fillStyle = alpha(M.practical, 0.35); g.fillRect(x - 320, top, 640, 3);
  for (const dx of [-290, 290]) seg(g, [[x + dx, top + 10], [x + dx, GY]], 10, c);
  for (const dx of [-150, 150]) { g.fillStyle = '#efe8dc'; g.beginPath(); g.ellipse(x + dx, top - 4, 48, 9, 0, 0, 7); g.fill(); }
  rr(g, x - 60, top - 26, 120, 26, 6); g.fillStyle = '#c8873a'; g.fill();   // pizza box
}

// ---------- CITY at dawn / dusk: skyline over water, establishing
export function city(g, t, cam, o = {}) {
  const M = mood(o.mood || 'dusk'), GY = groundY(), CX = E.W / 2;
  const night = (o.mood === 'night');
  layer(g, cam, 0.1, (g) => { backdrop(g, M.sky);
    if (night) { FX.stars(g, t, { count: 120, area: [-E.W, -E.H, E.W * 3, GY + E.H - 200], seed: 4 }); FX.moon(g, CX + 520, GY - 640, 46); glow(g, CX + 520, GY - 640, 260, M.rim, 0.25); }
    else { FX.sun(g, CX + 120, GY - 230, 80, '#fff3dc', M.key, 5); FX.godRays(g, CX + 120, GY - 230, { count: 12, angle: -Math.PI / 2, spread: 2.4, len: 1700, a: 0.05, t }); FX.clouds(g, { y: GY - 760, color: '#ffd9c0', a: 0.16, seed: 7 }); } });
  layer(g, cam, 0.3, (g) => FX.skyline(g, { x: -E.W, y: GY - 60, w: E.W * 3, minH: 120, maxH: 520, color: mix(M.sky[0], '#000', 0.4), windowColor: alpha(M.practical, 0.7), lit: 0.22, seed: 21 }));
  layer(g, cam, 0.55, (g) => FX.skyline(g, { x: -E.W, y: GY, w: E.W * 3, minH: 80, maxH: 340, color: shade(M.dark, -0.2), windowColor: alpha(M.practical, 0.9), lit: Math.min(0.5, 0.15 + t * 0.06), seed: 5, minW: 40, maxW: 110 }));
  layer(g, cam, 0.9, (g) => { g.fillStyle = linGrad(g, 0, GY, 0, E.H + 300, [shade(M.dark, -0.1), shade(M.dark, -0.5)]); g.fillRect(-E.W, GY, E.W * 3, E.H * 2); FX.pool(g, CX + 120, GY + 40, 900, 50, M.key, 0.18); });
  return { GY, CX, M };
}

// ---------- BEDROOM: morning (golden window) or night (moonlight)
export function bedroom(g, t, cam, o = {}) {
  const night = o.night, M = mood(night ? 'night' : 'golden'), GY = groundY(), CX = E.W / 2;
  const wall = shade(M.wall, -0.3), wallDark = shade(M.wall, -0.6);
  layer(g, cam, 0.55, (g) => {
    g.fillStyle = linGrad(g, 0, 0, 0, GY, [wallDark, wall]); g.fillRect(-E.W, -E.H, E.W * 3, GY + E.H);
    FX.windowFrame(g, { x: CX - 360, y: GY - 700, w: 720, h: 480, cols: 3, rows: 2, frame: wallDark, bar: 12, blinds: night ? 0 : 6 }, (g, x, y, w, h) => {
      g.fillStyle = linGrad(g, 0, y, 0, y + h, M.sky); g.fillRect(x, y, w, h);
      if (night) { FX.moon(g, x + w * 0.75, y + h * 0.28, 30); FX.stars(g, t, { count: 50, area: [x, y, w, h * 0.7], seed: 2 }); }
      else FX.sun(g, x + w * 0.3, y + h * 0.75, 50, '#fff3dc', M.key, 3);
      FX.skyline(g, { x, y: y + h, w, minH: 40, maxH: 160, color: mix(M.sky[0], '#000', 0.5), windowColor: alpha(M.practical, 0.6), lit: night ? 0.35 : 0.1, seed: 12 });
    });
    FX.godRays(g, CX - 100, GY - 500, { count: 7, angle: Math.PI * 0.62, spread: 0.6, len: 1100, color: night ? '#a9b8ff' : M.key, a: night ? 0.04 : 0.07, t });
  });
  layer(g, cam, 0.9, (g) => {
    g.fillStyle = linGrad(g, 0, GY, 0, GY + 300, [shade(M.floor, -0.1), shade(M.dark, -0.4)]); g.fillRect(-E.W, GY, E.W * 3, E.H * 2);
    FX.floorLines(g, GY, GY + 500, 'rgba(0,0,0,.25)', 0.07); FX.pool(g, CX, GY + 30, 600, 60, night ? '#a9b8ff' : M.key, night ? 0.1 : 0.2);
    if (o.bed !== false) FX.bed(g, { x: CX - 820, y: GY, w: 520, color: night ? '#3a4a80' : '#4a5a9a', frame: shade(M.dark, -0.2) });
  });
  return { GY, CX, M };
}

// ---------- BATHROOM at midnight: cold tiles, mirror over the sink, one cold light above the mirror
export function bathroom(g, t, cam, o = {}) {
  const M = mood('interiorCool'), GY = groundY(), CX = E.W / 2;
  const wall = shade(M.wall, -0.2), wallDark = shade(M.wall, -0.55);
  layer(g, cam, 0.6, (g) => {
    g.fillStyle = linGrad(g, 0, 0, 0, GY, [wallDark, wall]); g.fillRect(-E.W, -E.H, E.W * 3, GY + E.H);
    g.strokeStyle = 'rgba(0,0,0,.18)'; g.lineWidth = 2; for (let x = -E.W; x < E.W * 2; x += 70) { g.beginPath(); g.moveTo(x, GY - 420); g.lineTo(x, GY); g.stroke(); } for (let y = GY - 420; y < GY; y += 70) { g.beginPath(); g.moveTo(-E.W, y); g.lineTo(E.W * 2, y); g.stroke(); }
    const lx = o.mirrorX ?? CX + 330; rr(g, lx - 90, GY - 830, 180, 16, 6); g.fillStyle = '#e8f4ff'; g.fill(); glow(g, lx, GY - 820, 420, M.practical, 0.45);
    FX.lightCone(g, lx, GY - 815, { angle: Math.PI / 2, spread: 0.9, len: 900, color: M.practical, a: 0.12 });
  });
  layer(g, cam, 0.9, (g) => {
    g.fillStyle = linGrad(g, 0, GY, 0, GY + 300, [shade(M.floor, 0.05), shade(M.dark, -0.4)]); g.fillRect(-E.W, GY, E.W * 3, E.H * 2);
    FX.floorLines(g, GY, GY + 500, 'rgba(0,0,0,.25)', 0.07);
  });
  return { GY, CX, M };
}
// mirror frame: draws glass, clips, calls inside(g) to paint the reflection
export function mirror(g, x, GY, M, inside) {
  const w = 400, h = 500, top = GY - 720;
  rr(g, x - w / 2 - 16, top - 16, w + 32, h + 32, 18); g.fillStyle = shade(M.dark, -0.3); g.fill();
  g.save(); rr(g, x - w / 2, top, w, h, 10); g.clip();
  g.fillStyle = linGrad(g, x - w / 2, top, x + w / 2, top + h, ['#2c3a5c', '#1a2340', '#2e3e66']); g.fillRect(x - w / 2, top, w, h);
  inside?.(g, x, top, w, h);
  g.globalCompositeOperation = 'lighter'; g.fillStyle = 'rgba(200,225,255,.10)'; poly(g, [[x - w * 0.3, top], [x - w * 0.05, top], [x - w * 0.45, top + h], [x - w * 0.7, top + h]], 'rgba(200,225,255,.08)');
  g.restore();
  rr(g, x - w / 2 - 40, GY - 210, w + 80, 26, 8); g.fillStyle = '#d8e2ee'; g.fill();   // sink counter
  g.fillStyle = shade(M.dark, -0.2); g.fillRect(x - w / 2 - 20, GY - 184, w + 40, 184);
}

// ---------- HALLWAY at night: front door with light leaking underneath
export function hallway(g, t, cam, o = {}) {
  const M = mood('night'), GY = groundY(), CX = E.W / 2;
  const wall = shade(M.wall, -0.1), wallDark = shade(M.wall, -0.5);
  layer(g, cam, 0.6, (g) => {
    g.fillStyle = linGrad(g, 0, 0, 0, GY, [wallDark, wall]); g.fillRect(-E.W, -E.H, E.W * 3, GY + E.H);
    const dx = o.doorX ?? CX - 420;
    FX.door(g, { x: dx - 110, y: GY, w: 220, h: 470, color: '#3a2a36', open: 0, light: '#ffd59a' });
    g.fillStyle = '#ffd59a'; g.fillRect(dx - 110, GY - 8, 220, 8); glow(g, dx, GY - 4, 260, '#ffb860', 0.6 + 0.15 * Math.sin(t * 7));
    circle(g, dx + 80, GY - 230, 9, '#c9a86a'); glow(g, dx + 80, GY - 230, 30, '#ffd59a', 0.3);
    FX.clock(g, CX + 520, GY - 600, 50, t, { speed: 0.02 });
  });
  layer(g, cam, 0.9, (g) => {
    g.fillStyle = linGrad(g, 0, GY, 0, GY + 300, [shade(M.floor, 0.05), shade(M.dark, -0.4)]); g.fillRect(-E.W, GY, E.W * 3, E.H * 2);
    FX.floorLines(g, GY, GY + 500, 'rgba(0,0,0,.3)', 0.07); FX.pool(g, (o.doorX ?? CX - 420), GY + 30, 520, 50, '#ffb860', 0.25);
  });
  return { GY, CX, M };
}

export const SETS = { office, street, kitchen, city, bedroom, bedroomNight: (g, t, cam, o = {}) => bedroom(g, t, cam, { ...o, night: true }), bathroom, hallway };
