---
name: stick-story-video
description: Write, storyboard, animate, voice and edit viral "What if...?" stick-figure story videos — black-headed characters with an amber rim light and white expressive faces, clean flat scenes (office, street, kitchen, city), navy infographic cards with a yellow keyword, typewriter speech bubbles, clock cards, a deadpan narrator over a quiet music bed, and a cut every 2-3 seconds. Renders a finished MP4 from a JSON storyboard with the bundled scripts. Use whenever the user wants a stick animation, stick-figure / animated explainer, "what if" or hypothetical-scenario video, an animated story for YouTube/TikTok/Shorts, or asks to animate, voice or edit a video in this style, even if they don't say "stick figure".
---

# Stick-Figure "What If" Story Videos

This format: a deadpan narrator tells **you** a hypothetical ("What if nobody could lie for
24 hours?") as a chain of escalating consequences. It's illustrated by clean stick-figure scenes
and simple infographic cards, with a new shot for every sentence. The source analysis is in
`references/source-breakdown.md`. Visual specs are in `references/style-guide.md`. Every
storyboard field is in `references/storyboard-schema.md`.

## Why it's engaging (the rules to keep)

1. **A one-line impossible premise** in the title and the first sentence. The viewer instantly
   simulates it ("what *would* happen?").
2. **Second person, present tense.** "You walk into work. Your boss asks for feedback." The
   viewer is the protagonist.
3. **A clock drives escalation.** Timestamps ("Tuesday 8:00 AM" → "9 AM" → "10 AM" → "12 PM" →
   dinner) make every scene feel like a countdown, and each step is worse than the last.
4. **Rules first, then story.** 3-5 fast navy cards set the rules (what happened, no antidote,
   24 hours, everyone affected), and one card names the *principle* the premise breaks
   ("Humans run on little lies"). Then the story tests it.
5. **Escalate from public to personal**: city → strangers → work → family. The last beats
   are the most intimate and hurt most ("Was I an accident?" "Yes.").
6. **One sentence = one shot (~2-3 s).** Alternate wide scene → close-up reaction → card.
   Nothing on screen lasts longer than the sentence about it.
7. **Show the line, don't caption it.** The key line of dialogue appears in a typewriter
   speech bubble. There are no subtitles; on-screen text is only headings, bubbles, labels and
   clocks.
8. **Let characters speak when it matters.** By default the narrator *reports* dialogue
   ("you say yes"). At key moments the narrator goes silent and the character says the line in
   their **own voice**, while the bubble types in sync and the mouth moves (reference 0:29-0:31:
   "I'm fine." / "You look great." / "I'll be there in 5 minutes!"). See *Character voices* below.
9. **Faces do the comedy. Narration is deadpan, and the reaction close-up (sweat drop,
   worried brows, wavy mouth) lands the joke.
10. **End on an open loop or a gut-punch**, then cut or bridge ("…and that was only day one").
   Pair with the `viral-video-loops` skill: every sentence answers the last one and opens a new
   question.

## Standing rules for final renders (always)

- **Render the final video with the aiTrends 2D Studio plugin** (`aitrends-2d-studio:make-2d-video`,
  installed at `aitrends-2d-studio/` in this repo). Use this skill's scripts to write the script,
  storyboard and voices and to time everything, then hand off to the plugin for the animation and
  the final MP4. The cairo renderer here (`make_video.py`) is only for quick drafts and stills.
- **Always light mode.** Set `"style": "daylight"` and `"bars": "none"` in the plugin project's
  `config.json`. That gives bright flat sets (office, street, kitchen, bedroom, bathroom, hallway), paper
  title cards `#F1EFEA` with black text and one red keyword, navy info cards with a yellow keyword, and
  black figures with an amber `#EDA33D` rim. Use hard cuts, with a flash only on big reveals. Never use the plugin's dark
  cinematic presets (dusk/midnight/neon) unless the user asks for them.
- **Always 1080p.** Create the plugin project with `--resolution 1080p` (16:9 for YouTube, 9:16 for Shorts).
- **Always generate background music and sound effects** when the video needs them, which is
  almost always. Fill `music` sections, per-shot `sfx` and `amb` beds in `story/shots.json`, then
  run `audio/mix.py`. It ducks under the voice and normalises to -14 LUFS.

### Bridge: storyboard → plugin project
```bash
# 1. export the narration + character voices and the exact timing from this skill
python3 scripts/make_video.py story.json x --voice espeak --export /tmp/exp   # voiceover.wav, cues.json, storyboard_timed.json
# 2. create the plugin project at 1080p and import the timestamps (no Whisper needed)
cd aitrends-2d-studio
python3 tools/new_project.py --name <slug> --voice /tmp/exp/voiceover.wav --script /tmp/exp/cues.json --aspect 16:9 --resolution 1080p --title "<title>"
python3 tools/parse_script.py --project projects/<slug> --script projects/<slug>/input/script.json
# 3. story/shots.json from the timed storyboard: sets, shot kinds, transitions, music, sfx, amb
python3 projects/<slug>/tools/build_shots.py /tmp/exp/storyboard_timed.json
# 4. QC, then render and mix (in this container the browser needs PW_CHROMIUM)
export PW_CHROMIUM=/opt/pw-browsers/chromium
node render.mjs --project projects/<slug> --sheet --scale 0.5     # read every build/sheets/sheet_XX.png
node render.mjs --project projects/<slug> --from 0 --to 30 --scale 0.5
node render.mjs --project projects/<slug>                          # final 1080p frames
python3 audio/mix.py --project projects/<slug>                     # music + SFX + voice -> out/<title>.mp4
```
The worked example is `aitrends-2d-studio/projects/who-hates-you/`. Copy its `tools/build_shots.py`
(the per-index `SET`/`IN`/`EXTRA` maps are the creative choices you edit), `scenes/sets/places.js`
(office, street, kitchen, city, bedroom, bathroom + mirror, hallway) and `scenes/shots/zz_generic.js`.
`zz_generic.js` draws every shot from its params:
- `wide`: figures with hate tags, bubbles and clock
- `face`: `bigFace` close-up
- `card` / `number`: blueprint infographics
- `title`, `photo`, `mirror` (with a freeze option) and `end`

Hand-write a `scenes/shots/NN_name.js` that registers an id to override any shot.
`render.mjs` in this repo reads `PW_CHROMIUM` for the browser path. The preinstalled
Chromium differs from the kit's pinned Playwright build.

## Workflow

1. **Premise**: get or propose 3 options for "What if [one rule of reality changes] for [time]?"
   Choose one that affects *everyone* and touches money, honesty, love, status or death.
2. **Beat sheet** (60-120 s, ~170 wpm ≈ 3 words/s, 25-45 shots):
   - Cold open title + premise (1-2 shots)
   - Rules (3-5 cards: cause, no escape, duration, scale, the principle it breaks)
   - Escalation montage (3-4 shots of public chaos with clock cards)
   - Personal story A: work (6-10 shots: setup → honest/absurd moment → consequence → bigger consequence)
   - Personal story B: home/love (6-10 shots, more intimate, ends on the gut-punch)
   - Bridge or cliffhanger (1-2 shots)
3. **Write the storyboard JSON**: one shot per narration sentence. Copy
   `examples/bank-balance.json` as a template. Define characters once (hair, colours, glasses,
   jacket/tie) and keep them consistent. Give each named character a `label` the first time.
4. **Preview stills**, check composition, then draft-render. Do the final render in the aiTrends plugin (see *Standing rules*):
   ```bash
   python3 scripts/make_video.py story.json out.mp4 --stills /tmp/stills   # one PNG per shot
   python3 scripts/make_video.py story.json out.mp4 --preview              # fast 540p draft
   python3 scripts/make_video.py story.json out.mp4                        # 1080p cairo draft (final: plugin, see Standing rules)
   python3 scripts/make_video.py story.json x --stills /tmp/s --timings t.tsv  # shot start times → chapters
   ```
   Requirements: `pip install pycairo numpy pillow`, `ffmpeg`, plus `espeak-ng` for the
   offline draft voice. A 65 s video renders in about 30 s at 1080p.
5. **Voice**: draft with `--voice espeak` (robotic, for timing only). For the real deadpan
   narrator use `--voice elevenlabs`. **House cast: narrator Alice (`Xb7hH8MSUJpSbSDYk0k2`),
   all male characters Liam (`TX3LPaxmHKxFdv7VOQHJ`), all female characters Jessica
   (`cgSgspJ2msm6clMCkdW9`)**. Set them in the storyboard:
   `"voice": {"engine": "elevenlabs", "voice_id": "Xb7hH8MSUJpSbSDYk0k2", "cast": {"m": ["TX3LPaxmHKxFdv7VOQHJ"], "f": ["cgSgspJ2msm6clMCkdW9"]}}`.
   The account is on the free plan, so only ElevenLabs *built-in* voices work through the API.
   Voice Library voices (e.g. "Jeanette – Audiobook") return 402 until the plan is upgraded.
   In the cloud container the key is saved as a network secret on the environment and the proxy
   injects it, so run with `ELEVENLABS_API_KEY=proxy-injected`. The key cannot list voices
   (no `voices_read` permission), so use the known IDs. Or record per-shot
   lines and use `--voice files` with `"audio": "vo/03.wav"` on each shot. Shot lengths always
   follow the narration.
   Characters who speak get their own voices automatically (see *Character voices*).
6. **Music & SFX** (always on. In the plugin they come from `shots.json` → `audio/mix.py`; the cairo draft uses this): `--music auto` synthesizes a quiet, curious minor-key bed (Am-F-C-G,
   84 bpm) about 16 dB under the voice, ducked while speaking. Pop SFX on icon, clock and
   bubble pop-ins, and typing ticks under bubbles, are added automatically. Pass a royalty-free
   track path to use your own.
7. **QC**: watch the preview and check that there's a shot change at least every 3 s, every
   named character looks the same in every shot, bubbles are ≤8 words, card headings are ≤4
   words with one `*keyword*`, and nothing sits under the top-left title tag.

## Character voices (spoken dialogue)

**When to make a character speak** (`"speak": true` on the bubble). Aim for about 1 in 6
shots, never more than half:
- **Example montages**: 2-4 rapid one-liners from different people, ~1.2 s each, with no
  narration, right after a card states a principle ("Humans run on *little lies*" → "I'm fine." →
  "You look great." → "Be there in 5!").
- **The punchline or confession line** in a scene: the honest, absurd or devastating thing
  ("This strategy is TERRIBLE." / "Was I an accident?").
- **Direct questions in a confrontation**, where hearing the tone adds tension ("Why did you
  approve this budget?").
- **Short back-and-forth conversation** (2-3 lines) using `bubbles`.

**Keep it narrated** (bubble without `speak`) when the line is long, when the narrator's deadpan
retelling is the joke ("You say yes. Then you keep talking."), or for inner thoughts.
Spoken lines must be ≤8 words. Don't have the narrator repeat a line a character just said:
either leave the shot's `line` empty, or narrate only the setup ("Then she asks the question.").

```json
{"scene": "warm", "closeup": {"who": "ana", "face": "happy", "sweat": true},
 "bubble": {"who": "ana", "text": "I'm fine.", "speak": true}}

{"scene": "kitchen", "line": "Then your wife asks the question.",
 "cast": [{"who": "ana", "x": 0.33, "face": "worried"}, {"who": "you", "x": 0.67, "facing": -1, "face": "nervous"}],
 "bubbles": [{"who": "ana", "text": "Do you still love me?", "speak": true},
             {"who": "you", "text": "Yes...", "say": "Yes.", "speak": true}]}
```

How it plays: narration first (unless `"dialogue_first": true`), then each spoken line in
order, one bubble on screen at a time. The typewriter speed matches the audio, the speaker's
mouth flaps while they talk, and the shot stretches to fit. The narrator and characters never
talk over each other.

**Casting**: every character gets a distinct voice automatically. The type comes from the look
(long/bun/ponytail hair or a skirt → female, spiky → kid, otherwise male) or from
`"voice_type": "f" | "m" | "kid"` on the character. Character voices are pitched above the
narrator and are more expressive (ElevenLabs stability 0.4, style 0.45 vs the narrator's
0.55/0.15). Override per character with `"voice": {"voice_id": "...", "espeak_voice":
"en-us+f3", "pitch": 60, "wpm": 175, "stability": 0.4, "style": 0.5}`. For recorded audio,
`--voice files` plus `"audio": "vo/ana_fine.wav"` on the bubble. `"say"` speaks a different
string from what's typed (e.g. "Ye..." typed, "Yeah" spoken). `"gain"` adjusts loudness.
`"speak_bubbles": true` at the top level voices every bubble.

## Storyboard cheat-sheet

```json
{"scene": "office", "clock": "9:00 AM",
 "cast": [{"who": "boss", "x": 0.3, "pose": "point", "face": "angry", "label": "HR Director"},
          {"who": "you", "x": 0.7, "facing": -1, "face": "nervous", "sweat": true}],
 "props": [{"kind": "board", "x": 0.5, "text": "New strategy"}],
 "bubble": {"who": "boss", "text": "Why did you approve this budget?"},
 "line": "Within the hour, HR asks Kevin why he approved the budget."}
```
- Scenes: `office street kitchen city night warm card paper`
- Shot types: wide (`cast`), close-up (`closeup`), info card (`heading` + `icon`),
  title card (`scene: paper` + `title`)
- Faces: `neutral happy grin smug angry worried shocked sad nervous blank talk`
- Poses: `stand point wave shrug hands_up hips think present hold`, plus `"sit": true`
- Hair: `bald curly afro bun spiky long ponytail cap fedora`
- Icons: `vial hourglass gears gauge crowd xstamp number calendar chart_up chart_crash heart
  money phone photo text`
- Props: `table papers desk bench board gift dinner_table door mirror bed` (`"layer": "front"` to
  draw in front of the cast)
- Number tag above a head: `"tag": "3"`, flipping live with `"tag_to": "2", "tag_at": 1.5`
  (green at 0, yellow at 1-2, red above that). Good for any "everyone gets a visible number"
  premise.
- Extras: `mark` (`? ! anger heart dots`), `camera` (`push pull static punch`), `focus`,
  `from_x` (walk in), `dur`, `hide_title`.

When the needed visual doesn't exist, prefer an existing icon with a `text` label (e.g.
`xstamp` "ANTIDOTE", `number` "24|HOURS") over inventing something new. To extend the library,
add a branch to `icon()` / `prop()` in `scripts/stickfig.py` in the same flat style:
one accent colour, rounded corners, pop-in.

## Long-form YouTube recipe (3 min, combined with `viral-video-loops`)

~560 words at 180 wpm ≈ 3:00, which is about 75 shots. Write the script in a
`build_storyboard.py` that emits the JSON, so it's easy to trim. Measure with `--stills`
(it prints the total length) and trim lines until you hit the target. Structure:
hook + promise (0-10 s) → rules (10-25 s) → public chaos with one small mystery left open
(25-55 s) → pattern interrupt, where the rules twist (~55 s) → 3 escalating suspects or
stories, each one closing a loop and opening the next (1:05-2:40). Close the small mystery
midway as a payoff. Twist reveal → cliffhanger that re-opens the main loop → comment question
plus a part-2 CTA. Also deliver a loop map, title options, a description with chapters, and a
thumbnail (a big close-up + the key visual + 3-4 words). The worked example is in
`stick-videos/who-hates-you/` in this repo.

## Originality

Use the *format*, not someone else's episode. Write new premises and stories. Don't recreate
another channel's specific videos, characters, names or branding.
