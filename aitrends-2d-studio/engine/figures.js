// engine/figures.js — one import for characters. Draws the realistic humans (engine/human2d.js) when the
// project's config.json has "characters": "humanlike" (the named design: rigged 3D humans, engine/human3d.js; "3d" is an alias),
// "marker" (the Marker Pop cast in 3D: engine/marker3d.js, built by tools/build_marker3d.py; aliases "markerpop", "marker3d"),
// or "human" (2D cutouts) and sprites exist for that cast member; otherwise the stick rig.
//   import { drawFigure, bigFace, headPos, useCast } from '/engine/figures.js';  useCast(CAST);
import { E } from './core.js';
import * as R from './rig2d.js';
import * as H from './human2d.js';
import * as H3 from './human3d.js';
import * as MK from './marker3d.js';
import * as LS from './lipsync.js';

export { POSES, posesAt, breathe, walkPose, EXPR, pose, blendPose, soccerBall } from './rig2d.js';
// stamp each cast entry with its id so outfit objects can be traced back to their sprites
export function useCast(CAST) { for (const [k, v] of Object.entries(CAST)) Object.defineProperty(v, '_id', { value: k, enumerable: true, configurable: true }); }
// "humanlike" is the name of the realistic 3D character design; "3d" is the same thing
const ALIAS = { humanlike: '3d', '3d': '3d', human: 'human', stick: 'stick', marker: 'marker', markerpop: 'marker', marker3d: 'marker' };
const mode = () => { const m = new URLSearchParams(location.search).get('characters') || E.cfg.characters; return ALIAS[m] || m; };
const kind = (o) => { const m = mode(), id = o?.outfit?._id; if (m === 'marker') return MK.hasMarker(id) ? 'mk' : 'stick'; if (m === '3d' && H3.has3D(id)) return '3d'; if ((m === 'human' || m === '3d') && H.hasHuman(id)) return '2d'; return 'stick'; };
// lip sync: a character with voiced lines moves their mouth with the audio (and keeps it shut between lines)
const lips = (o) => { const id = o?.outfit?._id; if (!LS.hasLips(id) || o.lips === false) return o; const m = LS.mouthAt(id); return { ...o, talk: m.open, viseme: m.v }; };
export const drawFigure = (g, o) => { o = lips(o); const k = kind(o); return k === 'mk' ? MK.drawMarker3D(g, o) : k === '3d' ? H3.drawHuman3D(g, o) : k === '2d' ? H.drawHuman(g, o) : R.drawFigure(g, o); };
export const headPos = (o) => { const k = kind(o); return k === 'mk' ? MK.headPosMarker(o) : k === '3d' ? H3.headPos3D(o) : k === '2d' ? H.headPosHuman(o) : R.headPos(o); };
export const bigFace = (g, cx, cy, r, o = {}) => { o = lips(o); const k = kind(o); return k === 'mk' ? MK.drawPortraitMarker(g, cx, cy, r, o) : k === '3d' ? H3.drawPortrait3D(g, cx, cy, r, o) : k === '2d' ? H.drawPortrait(g, cx, cy, r, o) : R.bigFace(g, cx, cy, r, o); };

// where a figure's hand was last drawn (3D and Marker Pop figures; undefined otherwise). which: 'F' near hand, 'B' far hand
export const handPos = (id, which = 'F') => mode() === 'marker' ? MK.handPosMarker(id, which) : H3.handPos3D?.(id, which);
