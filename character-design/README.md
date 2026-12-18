# Iffingo character redesign

**The problem.** In the old rig, each character is really two different designs:
- In wide shots, a thin stick with a head about 1/6 of the body height.
- In close-ups, a separate giant-head module with different hair and features.

On top of that, characters are told apart only by shirt colour.

**The fix: one construction drawn in head units (1 = head height). Wide, medium and close-up are the same drawing scaled.**

| Rule | Value |
|---|---|
| Height | 3.3 heads (head 1.05 · torso 1.2 · legs 1.05) |
| Head | egg 0.96 × 1.04, eyes on the centre line, mouth at +0.25 |
| Silhouette | every character has a unique hair/hat shape that reads at 30 px tall |
| Colour | one signature garment colour plus one accent, fixed for the whole series |
| Limbs | 0.15-head rounded strokes, round mitten hands, oval shoes with a sole line |
| Brows | sad/afraid: inner ends higher than outer; angry: inner ends lower |
| Light | amber rim on the screen-right edge (direction A) |

Directions: A Ink Bean (recommended), B Warm Paper, C Marker Pop. To render:

    python3 build_sheets.py && node render.mjs 2

Output goes to `out/sheet_A.png`, `out/sheet_B.png`, `out/sheet_C.png` and `out/compare_ABC.png`.

## Realistic direction (current)
`build_human.py` → `out/human_sheet.png` (cast) and `out/detail_sheet.png` (hair and hands up close). This direction uses semi-realistic people with:
- 7.5-head proportions;
- skin shaded from a light at the upper right;
- eyes with irises, catchlights, lids and creases;
- a nose with nostrils, and lips with a cupid's bow;
- ears and styled hair, and clothes with folds.

Expressions come from brow, lid, mouth and wrinkle parameters (`EXPR`).

To render it:

    python3 build_human.py && node render.mjs 2

## In the video engine

The realistic cast is built into aiTrends 2D Studio as layered cutout sprites:

1. `python3 tools/build_humans.py --project projects/<slug>` (run inside `aitrends-2d-studio/`, with
   `PW_CHROMIUM=/opt/pw-browsers/chromium`). Every entry of the project's `scenes/cast.js` becomes WebP sprites
   in `build/humans/`: a head per expression (neutral, joy, smile, afraid, angry, sad, smirk, surprised, worried) with
   blink and talk variants, back hair, torso, pelvis, legs, shoes, arms and four hands. The five designed characters keep their
   sheet look. Everyone else is mapped from `top`/`head`/`color`. Add `human: { skin, hair, sex, age, ... }` to a cast entry to override.
2. Set `"characters": "human"` in the project's `config.json` (or pass `--characters human` to `render.mjs`).
3. Shot code imports `drawFigure`, `bigFace`, `headPos` and `useCast` from `/engine/figures.js` and calls `useCast(CAST)`.
   The same stick `POSES`, expressions, talk and blink drive the humans (`engine/human2d.js`), so storyboards need no changes.

Limits: front view only (the near arm is on the `facing` side). The rim light comes from the scene's key light. Hand props
(phone, cup) aren't drawn on humans yet.

`out/engine_test.png` shows real shots from *What If Nobody Could Say No* rendered this way.
