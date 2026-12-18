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
