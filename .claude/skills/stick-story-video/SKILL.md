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
8. **Faces do the comedy.** Narration is deadpan, and the reaction close-up (sweat drop,
   worried brows, wavy mouth) lands the joke.
9. **End on an open loop or a gut-punch**, then cut or bridge ("…and that was only day one").
   Pair with the `viral-video-loops` skill: every sentence answers the last one and opens a new
   question.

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
4. **Preview stills**, check composition, then render:
   ```bash
   python3 scripts/make_video.py story.json out.mp4 --stills /tmp/stills   # one PNG per shot
   python3 scripts/make_video.py story.json out.mp4 --preview              # fast 540p draft
   python3 scripts/make_video.py story.json out.mp4                        # final 1080p
   ```
   Requirements: `pip install pycairo numpy pillow`, `ffmpeg`, plus `espeak-ng` for the
   offline draft voice. A 65 s video renders in about 30 s at 1080p.
5. **Voice**: draft with `--voice espeak` (robotic, for timing only). For the real deadpan
   narrator use `--voice elevenlabs` with `ELEVENLABS_API_KEY` set (default voice "Adam":
   deep, calm, low pitch around 120 Hz, stability ~0.55, little style). Or record per-shot
   lines and use `--voice files` with `"audio": "vo/03.wav"` on each shot. Shot lengths always
   follow the narration.
6. **Music & SFX**: `--music auto` synthesizes a quiet, curious minor-key bed (Am-F-C-G,
   84 bpm) about 16 dB under the voice, ducked while speaking. Pop SFX on icon, clock and
   bubble pop-ins, and typing ticks under bubbles, are added automatically. Pass a royalty-free
   track path to use your own.
7. **QC**: watch the preview and check that there's a shot change at least every 3 s, every
   named character looks the same in every shot, bubbles are ≤8 words, card headings are ≤4
   words with one `*keyword*`, and nothing sits under the top-left title tag.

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
