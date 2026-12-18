// engine/figures.js — one import for characters. Draws the realistic humans (engine/human2d.js) when the
// project's config.json has "characters": "human" and sprites exist for that cast member; otherwise the stick rig.
//   import { drawFigure, bigFace, headPos, useCast } from '/engine/figures.js';  useCast(CAST);
import { E } from './core.js';
import * as R from './rig2d.js';
import * as H from './human2d.js';

export { POSES, posesAt, breathe, walkPose, EXPR, pose, blendPose, soccerBall } from './rig2d.js';
// stamp each cast entry with its id so outfit objects can be traced back to their sprites
export function useCast(CAST) { for (const [k, v] of Object.entries(CAST)) Object.defineProperty(v, '_id', { value: k, enumerable: true, configurable: true }); }
const human = (o) => (new URLSearchParams(location.search).get('characters') || E.cfg.characters) === 'human' && H.hasHuman(o?.outfit?._id);
export const drawFigure = (g, o) => (human(o) ? H.drawHuman(g, o) : R.drawFigure(g, o));
export const headPos = (o) => (human(o) ? H.headPosHuman(o) : R.headPos(o));
export const bigFace = (g, cx, cy, r, o = {}) => (human(o) ? H.drawPortrait(g, cx, cy, r, o) : R.bigFace(g, cx, cy, r, o));
