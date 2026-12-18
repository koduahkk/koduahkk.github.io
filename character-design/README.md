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

## Marker Pop, polished
`build_marker.py` → `out/marker_sheet.png` (before/after: `out/marker_before_after.png`). Direction C, refined:
- White skin everywhere: heads, ears, hands, bare arms and legs. No more black stick limbs vanishing into dark clothes.
- One marker line weight for every silhouette (0.06 head units) and a thinner one (0.035) for inner details.
- One cel-shade per shape, lit from the upper right: a darker band on the left of each head and garment.
- Mitten hands with thumbs (open hand for a wave, a real thumbs-up), ears, a small nose, and black oval eyes with two catchlights.
- Designed hair with a sheen stroke; clothes with trims (hoodie strings and pocket, suit lapels and pocket square); coloured shoes with white soles; a palette chip row per character.

To render it:

    python3 build_marker.py && node render.mjs 2 marker

## Realistic direction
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

## "Humanlike": the character design (named)

**Humanlike** is the name of this character design: realistic, rigged 3D humans (MakeHuman CC0 bodies) with painted clothes, strand-card and coil hair, morph-target faces (joy, smile, sad, angry, afraid, surprised, worried, smirk, talk, blink), glasses and hats, and props that follow the hands. Ask for "humanlike characters" and you get this look.

- Turn it on per project: `"characters": "humanlike"` in `config.json`, or `node render.mjs ... --characters humanlike`. (`"3d"` is an alias.)
- Build the cast once per project: `python3 tools/build_humans3d.py --project projects/<slug>` (setup below). Each cast member's look comes from `scenes/cast.js` (skin, hair colour, outfit colours); fine-tune with a `human3d` key on a cast entry (e.g. `{ "hairstyle": "bun", "glasses": true, "age": 0.85 }`).
- Hairstyles: `short`, `part`, `long`, `bun`, `curly`, `cap`, `beanie`, `fedora`, `bald`. Outfits: `tee`, `dress`, `suit`, `coat`, `hoodie`, `track`.
- Hand props: give a prop `from`/`to` (cast ids) and optional `pass: [start, end]` seconds to hand it over; `flip: true` passes it back and forth.
- QC sheets: `out/faces_3d.png` (expressions), `out/hair_3d.png` (hair), `out/props_3d.png` (props), `out/preview_3d_30s.mp4` (clip).

## True 3D characters (how humanlike is built)

The same cast can be rendered as rigged 3D humans (Three.js, skinned GLB per character, built from MakeHuman's CC0 base mesh and targets).

One-time setup (Blender as a Python module, plus the MakeHuman MPFB2 data):

```bash
uv python install 3.11 && uv venv -p 3.11 /home/user/bpyenv && uv pip install -p /home/user/bpyenv bpy==4.2.0 numpy
git clone --depth 1 https://github.com/makehumancommunity/mpfb2 /home/user/makehumancommunity/mpfb2
```

Build the GLBs for a project (only MPFB's data files are read, its add-on code is never run):

```bash
cd aitrends-2d-studio && python3 tools/build_humans3d.py --project projects/say-no-v2
```

Then set `"characters": "3d"` in the project's config.json, or pass `--characters 3d` to `render.mjs`. Characters without a GLB fall back to the 2D cutouts, then to stick figures. QC: `out/engine_3d_test.png`, the hair sheet `out/hair_3d.png` (strand cards for long/short/part/bun, coil clumps for curly), and the expression sheet `out/faces_3d.png` (make one for any character with `node tools/humans3d/faces.mjs <glb> <png>`).

### Marker Pop, refined builds

Each character now has its own build (`BODY` in `build_marker.py`): shoulder and waist width, belly, head size, jaw squareness, height and stance.
- **Dave**: stocky, wide head, planted stance.
- **Riley**: slim.
- **Dana**: tall and slim, hip-shifted stance.
- **Greg**: belly and a square jaw.
- **You**: the neutral baseline.

Arms, legs and props adapt to the build automatically.

### Marker Pop 3D

The same cast built in 3D with Three.js (`marker3d/`). Each character is made from smooth primitives: lathe torsos shaped from each character's `BODY` widths, tube limbs, and an ellipsoid head with an optional square jaw. The look has three parts:
- flat colour with one hard cel-shade band, lit from the upper right as in 2D;
- an inverted-hull marker-ink outline;
- the 2D faces and outfit trims, projected onto the head and torso as decals.

All expressions work. Because the faces and trims come straight from `build_marker.py`, the 2D and 3D versions stay on-model.

```bash
python3 marker3d/export_assets.py
```
Run this after changing `build_marker.py`. It writes `marker3d/assets.json`.

```bash
PW_CHROMIUM=/opt/pw-browsers/chromium node marker3d/render3d.mjs
```
Writes `out/marker3d_sheet.png`.

```bash
PW_CHROMIUM=/opt/pw-browsers/chromium node marker3d/turntable.mjs
```
Writes `out/marker3d_turntable.mp4`.

Use `buildCharacter(castEntry, { assets, ex, pose })` from `marker3d/marker3d.js` to get a Three.js group, ready to drop into a scene.

### Marker Pop in the video engine

Any project can be rendered with the Marker Pop cast. The shots don't change: the same stick poses drive the 3D rig.

```bash
cd aitrends-2d-studio
python3 tools/build_marker3d.py --project projects/<slug>
```
This writes `build/marker3d/assets.json`. Re-run it after changing `cast.js` or `build_marker.py`.

```bash
node render.mjs --project projects/<slug> --characters marker
```
Instead of the `--characters` flag, you can set `"characters": "marker"` in `config.json`. The aliases `markerpop` and `marker3d` also work.

- **Cast mapping:**
  - The designed cast keeps its builds: you, riley, dave, dana, and boss (as Greg).
  - Everyone else gets their colour, top (tshirt, dress, hoodie, suit, tracksuit, labcoat, trench), head (curly, ponytail, bun, cap, beanie, fedora, spiky, short hair) and glasses or sunglasses from `cast.js`, plus a body preset.
  - Older characters get grey hair.
  - `marker: { ... }` in a cast entry overrides any field.
- **Faces:**
  - Nine expressions (neutral, joy, smile, sad, angry, afraid, surprised, worried, smirk), plus the engine's aliases.
  - Each has a talking frame and a blink frame, redrawn from the SVG every frame they change.
- **Rig:** `engine/marker3d.js`.
  - Each limb is a fixed-length segment aimed along the stick pose.
  - Reaching arms swing into the screen plane and stay below the big head.
  - The feet are planted on the floor.
  - `handPos()` reports the hands, so props follow them.
  - `bigFace()` gives head-and-shoulders close-ups.
- **Preview:** `out/marker3d_preview_30s.mp4` shows the first 30 s of say-no-v2 with the Marker Pop cast.

### Lip sync

Characters' mouths follow the actual voiceover.

```bash
cd aitrends-2d-studio
python3 tools/lipsync.py --project projects/<slug>
```
This writes `timeline/visemes.json`, which is small and committed. Re-run it whenever the voiceover changes.

- **Mouth shapes:** for each character line in `input/script.json`, the words from `timeline/words.json` are spelled out as mouth shapes (visemes). The shapes are:
  - **A:** ah and i.
  - **E:** ee and eh.
  - **O:** oh.
  - **U:** oo, w and q.
  - **MBP:** closed lips.
  - **FV:** teeth on the lower lip.
  - **L:** l and th, tongue up.
  - **C:** other consonants, teeth almost shut.
  - **rest:** between words.
- **Timing:** the shapes are spread over each word's time. The mouth leads the sound by 30 ms, and the voice's loudness sets how wide it opens.
- **Engine:** `engine/lipsync.js` is clocked by the player. `figures.js` gives every character with voiced lines the current shape (`viseme`) and openness (`talk`) in any shot, wide or close-up. Between their lines the mouth stays at rest. Set `lips: false` on a figure to opt out.
- **Marker Pop:** the mouth is redrawn from the 2D mouth chart (`out/marker_lipsync.png`). Each shape has a plain, smile and down version, so a happy or sad face keeps its mood while talking.
- **Other modes:** stick figures and humanlike open their mouths with the same openness value.
- **Preview:** `out/marker3d_lipsync_30s.mp4`.

### Camera language (3D casts)

Since the characters are real 3D, the camera can move around them, not just slide over a flat picture. `engine/view3d.js` holds the 3D part of a shot's camera:
- `orbit`: the camera swings around the characters, so they turn on screen and the set slides the other way.
- `pitch`: the camera looks up at them (low angle) or down at them (high angle).

Marker Pop and humanlike both read it, and Marker Pop also follows the frame's roll for dutch angles.

`projects/say-no-v2/scenes/shots/zz_generic.js` plans one move per shot (`planCameras`):
- **New place:** establish it with a crane down, pull-back, truck or high angle.
- **Walking:** truck alongside.
- **Fear or shock:** dutch angle on faces, handheld on wides.
- **Sadness:** high angle, or crane up and away.
- **Anger, determination, or the boss and other power figures:** low angle.
- **Otherwise:** the next move in a pool.
  - Faces: push, orbit, arc-push, pull, low, high, handheld.
  - Wides: medium two-shot, orbit, over-the-shoulder, truck, high, push, low, handheld, pull.

No move repeats within three shots, and punch-ins stay where the story put them.
- **Preview:** `out/marker3d_camera_45s.mp4`.
