# Style guide

## Palette
| Use | Colour |
|---|---|
| Character ink (head, limbs) | `#121214` |
| Rim light outline (every character) | `#EDA33D` (~3 px at 1080p) |
| Face features | white |
| Info-card background | navy radial `#2F355A` → `#1D2140` |
| Card keyword | yellow `#FAC740` |
| Danger / stamps / red marks | `#CC2E33` |
| Glow / "magic" | green `#73D959` |
| Sweat drop | `#8CCCFA` |
| Paper title cards | `#F1EFEA` + fine grain, black text with one red keyword |

## Characters
- Head radius = 42 units. A full figure is ~345 units tall, about 55% of frame height in wide
  shots. In close-ups the head is ~1/3 of the frame height and sits near the centre.
- Identity = **hair silhouette + outfit colour**. Never change them between shots.
  - Protagonist "you": curly hair, light-blue shirt.
  - Authority: bald, glasses, dark suit, red tie.
  - Women: bun or long brown hair, warm-coloured top or jacket.
  - Kids/teens: spiky hair, bright hoodie colour.
- Expressions carry the joke. Use them in this order of usefulness: worried (+ sweat),
  shocked, smug, angry, sad, happy/grin, blank.
- Idle life: a gentle breathing bob and a blink about every 3.7 s (randomized per character).
  The mouth flaps while their bubble types or while their voiced line plays.

## Voices
- Narrator: one low, calm, deadpan male voice (~110-120 Hz), ~180 wpm. Never emotional.
- Characters: distinct voices pitched above the narrator and more expressive (smug, nervous,
  bright). Lines are short (≤8 words). Voiced lines are rare, so they hit harder.

## Scenes
- `office`: bright, with a big window over a blue skyline. Used for work stories.
- `street`: warm daylight, house, fence, lamp. Used for public chaos and walking home.
- `kitchen`: warm orange, heavily blurred. Used for family and intimate beats.
- `city`: dusk skyline. Used for establishing shots and "the whole city" lines.
- `night`: dark bokeh. Used for secrets and crime.
- `warm`: plain warm gradient. Used for flashbacks and photos.
- `card`: navy info cards. Used for rules, numbers and principles.
- `paper`: title and bridge cards.

## Text
- Font: Inter Bold (any geometric bold sans works).
- Card heading ≤4 words, with one `*keyword*` in yellow.
- Bubble ≤8 words, typed at 24 chars/s, with typing ticks.
- Clock cards: "TUESDAY 8:00 AM" style. Name labels in uppercase.
- No subtitles. The narrator carries the words and the screen carries the image.

## Motion & edit
- A cut on every sentence (2-3 s). Hard cuts, no transitions.
- Slow push-in (6%) by default. Use `punch` for a sudden reveal and `static` for deadpan holds.
- Pop-in (back-ease overshoot, 0.3-0.4 s) for icons, clocks, labels and bubbles, each with a
  soft pop SFX.
- Audio: narrator at -1.5 dB peak, music ~16 dB under it and lightly ducked, SFX quiet.
