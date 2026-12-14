# What if you could see who secretly hates you?

A 3:08 YouTube video (1920x1080) made by combining two skills: **viral-video-loops** for the
script and **stick-story-video** for the animation.

| File | What it is |
|---|---|
| `who-hates-you.mp4` | Render with the placeholder voice (espeak). Re-render with the real voice later. |
| `thumbnail.png` | 1280x720 YouTube thumbnail |
| `storyboard.json` | Generated storyboard: 71 shots, 518 narrated words + 13 spoken character lines |
| `timings.tsv` | Start time of every shot (from `--timings`), for chapters and edits |
| `build_storyboard.py` | Source of the script and shots. Edit this, then run it to rebuild `storyboard.json`. |

Re-render (after `python3 build_storyboard.py`):
```bash
python3 ../../.claude/skills/stick-story-video/scripts/make_video.py storyboard.json who-hates-you.mp4
```
With the real voice later: `--voice elevenlabs` (needs `ELEVENLABS_API_KEY`), or `--voice files` with
an `audio` file on each shot. The timing re-flows to the new narration automatically.

## Loop map (why people keep watching)

| Opens at | Open loop (what the viewer is wondering) | Closes at |
|---|---|---|
| 0:00 | What does the number show? | 0:02 |
| 0:05 | **Yours says 3. Who are the three?** (main loop + promise "the last one hurts the most") | 1:34 / 2:37 / never fully |
| 0:25 | *What would MY number be?* (4th-wall: "right now, you're guessing…") | comments CTA 3:00 |
| 0:33 | Why does the sweet cookie lady have **47**? ("Nobody knows why. Yet.") | 1:38 (she runs the HOA) |
| 0:57 | Pattern interrupt: "Then it gets weird." What changed? | 1:03 (kindness lowers it) |
| 1:15 | Who at work hates you? | 1:19 Mike, closed by an apology 1:34 (3→2) |
| 1:45 | Who's number two? | 1:50 the ex, Jordan, who does *not* forgive (stays 2) |
| 2:08 | "That still leaves one more." | 2:37 **it's you**, closed 2:43 (2→1) |
| 2:14 | Is it your best friend? | 2:18 no |
| 2:51 | 11:59 PM: the number goes **back to 2**. Who? At the door? | **Left open on purpose**: part 2 + comments |

Escalation path: the whole planet → strangers → celebrities → work → ex → best friend →
yourself. Hard cut every ~2.6 s (71 shots in 188 s).

## Spoken character lines
Characters speak in their own voices (the narrator goes silent) at the moments that matter:
- 0:51 "pretending" montage, like the reference's "little lies" beat: "I LOVE your haircut!" / "So good to see you!" / "Great idea, boss!"
- Confessions and confrontations: "It was your idea. I'm sorry.", "Thanks.", "Your grass is too tall.", "Jordan. It's me.", "Three years. And you call NOW?", "I was scared. I'm sorry.", "Be honest. Is it you?", "Never. Not even once.", and the mirror's "I'm sorry."

## YouTube upload pack

**Title options**
1. What If You Could See Who Secretly Hates You? *(recommended)*
2. What If a Number Showed How Many People Hate You?
3. Everyone Wakes Up With a Number Above Their Head…

**Description**
```
Tomorrow you wake up with a number above your head: how many people secretly hate you. Yours says 3.
Who are they? And why does it change at 11:59 PM?

What would YOUR number be? Tell me in the comments 👇

0:00 The number
0:11 The rules
0:25 The world finds out
0:57 Then it gets weird
1:07 Suspect #1
1:45 Suspect #2
2:11 Suspect #3
2:51 11:59 PM

#whatif #animation #storytime
```

**Tags:** what if, what if scenario, hypothetical, animated story, stick figure animation,
who hates you, secret haters, psychology, story animation

**Pinned comment:** "Mine would definitely be at least 2. What's yours? 👀"

## Still to do
- Real narrator voice (deadpan, low and calm, ~180 wpm), then re-render.
- Optional: swap the synthesized music bed for a licensed track (`--music path.mp3`).
