---
name: viral-thumbnails
description: Design YouTube thumbnails that get clicked for Iffingo's "What if...?" stick-figure videos: always three concepts built from real story moments, exaggerated hand-drawn faces, at most two words, rendered at 1280x720 with the aiTrends 2D Studio, plus a clear recommendation. Use whenever the user wants a thumbnail, a new or better thumbnail, Test & Compare variants, or asks why click-through rate (CTR) is low.
---

# Viral thumbnails (Iffingo house method)

Proven on "What If Every Lie You Told Came True?". The first thumbnails explained the
video and the user said honestly they wouldn't click any. The winner was a **story moment that makes no sense
without watching**: you, horrified, tearing a $2,400,000 winning ticket in half, with the single word "WHY?!".

## Always deliver
1. **Three concepts**, rendered and sent together (thumb_1/2/3 plus a side-by-side comparison).
2. **A recommendation**: name one pick and give 2–3 reasons tied to the rules below. Also give a runner-up for YouTube *Test & Compare*.
3. Polish only the one the user picks, then save it as `projects/<slug>/out/thumbnail_final.png`.

## The rules (check every concept against them)
1. **Raise a question, don't answer it.** The thumbnail adds a loop the title doesn't close (viral-video-loops). Never repeat the title. Never show the payoff ("IT CAME TRUE", "+$2.4M" = answered = no click).
2. **One real moment from the story**, caught mid-action and going wrong: tearing, being blamed, sick in bed. Never a diagram, counter, stamp, arrow-on-a-box or infographic layout.
3. **One huge, extreme emotion.** The engine faces are too calm. Use `head()` with the hand-drawn `panic`, `guilty` or `sick` features from `kit.js`, or add a new one the same way. The face is at least 30% of the frame height, its eyes are big, and it has sweat drops.
4. **0–2 words of hook text**, huge, outlined (`words()`). A speech bubble quoting the lie or line is allowed when it *is* the moment ("Mike did."), but there is at most one bubble plus one hook.
5. **One concrete object** that's recognisable at phone size: a ticket, a thermometer, a bank alert. Use a big readable number if money or stakes are involved.
6. **Bright light mode**: sunburst or real set background, high contrast, a gold glow behind the key object. Black figures with the amber rim.
7. **Phone test**: look at `build/phone_check.png` (feed size). If the emotion, object or words can't be read there, simplify.
8. **Vary the three**:
   - (1) absurd or paradox action ("why would anyone do that?");
   - (2) guilt or social stakes with another character;
   - (3) relatable situation plus an ironic twist.
   They should not be three layouts of the same idea.

## Workflow
1. Read the video's `SCRIPT.md`. List 6–8 visual moments. Pick the 3 strongest by: paradox > someone else hurt > relatable irony.
2. Scaffold the thumbnail project (it copies the video's cast and sets):
   ```bash
   .claude/skills/viral-thumbnails/scripts/make_thumbs.sh <video-slug> new
   ```
3. Write the three `draw()` bodies in `aitrends-2d-studio/projects/<slug>-thumbs/scenes/thumb.js`:
   - shot `t1` is still 1 s, `t2` is 3 s, `t3` is 5 s;
   - the template contains the lie-video's three as a working reference (lottery tear with `ticket()`/`fist()`/torn `jag()` edge, office scene with `SETS.office` + `drawFigure`, fever close-up);
   - helpers are in `scenes/kit.js`: `words, sunburst, bubble, head, panic, guilty, sick, drop, brows`.
4. Render and export:
   ```bash
   .claude/skills/viral-thumbnails/scripts/make_thumbs.sh <video-slug>
   ```
   This writes `projects/<slug>/out/thumb_1.png`, `thumb_2.png`, `thumb_3.png` (1280×720) and `thumbs_compare.png`.
5. Read each PNG and the phone check. Fix overlaps, clipped text, faces that read as happy or angry, and arms or props crossing in odd places. Re-render.
6. Commit and push (not `build/`). Send the three with SendUserFile. Then write the recommendation.
7. On "polish N":
   - improve hands or grips, edges, spacing and readability of the number;
   - remove anything that looks like a glitch;
   - copy `thumb_N` to `thumbnail_final.png`;
   - send it, and tell the user to upload or run Test & Compare, then check CTR after 3–4 days.

## Face notes (learned the hard way)
- **Worried brows**: the inner ends are *higher* than the outer ends. Inner ends lower reads as angry.
- **Horror mouth**: arched top, wide bottom, teeth top and bottom, no tongue. A smile-shaped open mouth with a tongue reads as *excited*.
- **Guilt**: half-lidded eyes looking sideways toward the victim, plus a clenched-teeth grid.
- Keep a tilt of at most ±0.1. Bigger tilts make the brows look asymmetric and angry.

## Pass/fail before sending
- [ ] Three different concepts, each a story moment.
- [ ] None of them repeats the title or reveals the payoff.
- [ ] The face emotion reads instantly at phone size.
- [ ] Each has at most 2 hook words (and at most one bubble).
- [ ] Each is 1280×720 PNG.
- [ ] A recommendation and a Test & Compare runner-up are given.
