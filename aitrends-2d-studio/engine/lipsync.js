// engine/lipsync.js — mouth shapes timed to the real voiceover (timeline/visemes.json from tools/lipsync.py).
// The player sets the clock to the global time of the shot being drawn; figures.js asks mouthAt(id) for each character,
// so every character whose line is playing moves their lips with the audio, in any shot, wide or close-up.
let D = null;
try { const r = await fetch('/project/timeline/visemes.json', { cache: 'no-store' }); if (r.ok) D = await r.json(); } catch { /* no lip sync built */ }
export const clock = { t: 0 };
export const hasLips = (who) => !!(D && who && D.speakers[who]);
// { v: 'A'|'E'|'O'|'U'|'MBP'|'FV'|'L'|'C'|'rest', open: 0..1 } at the current clock; rest outside the speaker's lines
export function mouthAt(who, t = clock.t) {
  const K = D?.speakers[who]; if (!K) return null;
  let lo = 0, hi = K.length - 1; if (t < K[0][0]) return { v: 'rest', open: 0 };
  while (lo < hi) { const m = (lo + hi + 1) >> 1; if (K[m][0] <= t) lo = m; else hi = m - 1; }
  const [, v, open] = K[lo];
  if (v !== 'rest' && lo + 1 < K.length && t - K[lo][0] > 0.35) return { v: 'rest', open: 0 };   // safety: a held shape never sticks
  return { v, open };
}
