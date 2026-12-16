---
name: domino-script
description: Write "What if...?" story scripts that people watch to the end because of their flow — every sentence is the consequence of the one before (a domino chain), told in deadpan second person with a moving clock, escalating from the whole world down to your own family, ending on a brutal one-line answer and a hard cut. Modelled on the narration the user watched every second of ("What if nobody could lie for 24 hours?"). Use for every new Iffingo video script, any 8–10 minute or short "what if" story, rewriting a script that loses viewers, or when average view duration or retention is low. Use it instead of viral-video-loops for story scripts.
---

# Domino scripts

The user watched every second of the reference video. That wasn't for the animation; it was for the flow.
`references/source-flow.md` has that script, annotated sentence by sentence. Read it before writing.

## Why it works (and why our old scripts didn't)

The reference video never makes you *wait* for anything. It never says "remember this", never rewinds,
and never talks to you about your curiosity. It creates no mystery to hold. Each sentence is **caused by the
sentence before it** and **causes the next one**. The only question in the viewer's head is "and then?", and
the next line answers it in 2–3 seconds while knocking over the next domino. Momentum, not withheld information.

Our scripts ran on loops (seeds, "remember that", "neither do we, not yet", rewinds, viewer call-outs,
rule cards). Each of those *stops the story* to set something up. Average view duration on the lie video
was 1:48 of 8:16. `references/before-after.md` shows its opening rewritten as dominoes.

## The engine: five laws

1. **Causation, not sequence.** Every sentence must be *because of* the last one, never just *after* it.
   Test: you can put "so", "but" or "which means" between any two sentences. "And then, separately" = a broken chain. Cut it.
2. **The rule does all the writing.** Never invent random events. Take the premise rule and apply it, with
   perfect logic, to one ordinary situation after another. Apply it to **everyone**, not just you ("He can't lie either.").
   The symmetry *is* the plot twist generator.
3. **Zoom in.** Escalate by *closeness* as well as size: the city → strangers → work → friends → home → partner → child → yourself.
   The bigger the world gets, the more personal the next hit must be.
4. **The clock only moves forward.** Time stamps ("By 9 AM", "Within the hour", "By noon") skip the boring parts
   and make the speed visible. No flashbacks and no rewinds, ever.
5. **Deadpan facts, brutal answers.** Short present-tense sentences, second person, no emotional adjectives.
   State what happens and let the viewer feel it. The biggest moments get the *fewest* words ("You say yes.").

## The heart: five more laws (learned from comparing our first domino video with the reference)
Copying the mechanics isn't enough. The reference is about what the rule costs **you**, not a tour of what it does to the world.

6. **Emotional spine in the first 10 s.** Before the premise hits, show one small personal choice the ending will pay off.
   Example: "7:59 AM. Riley asks you to come to her sister's wedding. You say no. Work. It's the last time anyone on Earth says that word."
   This is not a rewind. It happens in order, and it is the hook.
7. **You start the dominoes.** "You" must *use* the rule, get greedy, and cause the worst damage. Guilt beats victimhood.
   You may be a victim for at most one arena, then you act.
8. **Every public beat hits you in the next line.** Use at most two pure world beats (joke → damage), like the reference.
   After that, any world event must land on the protagonist ("A man empties the bank. *Your* bank.").
   A montage of separate gags (and → and → and) breaks the chain. Cut it.
9. **Show the bomb before the characters see it.** When a consequence is set for later (a 9 PM promise), make the viewer
   watch the clock tick toward it during the happiest scene (8:41… 8:52… 8:59). Dramatic irony is the strongest suspense there is.
10. **The rule turns on the people you love.** Plant a stranger hit by the rule early (as a consequence, never a "remember this").
    Then hit your partner or family with the same thing late. The mirror is the reference's "He can't lie either", made personal.
    The emotional climax hits *both* of you.

## Sentence craft
- 4–12 words. One fact per sentence. Subject, verb, object. Present tense. "You".
- Lead with time or cause: "By 9 AM…", "Within the hour…", "Because…", "Today…", "Then…", "But…".
- **Usually / Today**: state the normal ritual, then break it. ("Usually everyone nods. Today you say the strategy is terrible.")
- **Fragments for rules and finality**: "No antidote. No way to filter it."
- **Numbers and specifics** beat description: "three weeks ago", "College, 2009", "fires three people", "$2.4 million".
- Report dialogue in narration ("You say yes.") and quote a character only when the exact words are the punch.
- **"Not just X, Y" principle line**: one sentence that turns events into an idea ("Society doesn't just get honest. It gets stress-tested.").
- Reading speed ~165–180 wpm, no dead air: the next line starts as soon as the image lands.

## Beat patterns (combine these, in this order of zoom)
- **PREMISE** (≤3 sentences): a concrete event with a time stamp, not "imagine". "Tuesday, 8 AM. Someone dumps…"
- **NO-ESCAPE RULES** (≤10 s total, max 3 rules): fragments. Any extra rule is revealed later *by a consequence* ("That's when you learn texting doesn't count.").
- **SCOPE**: "Every single person in the city."
- **PUBLIC RIPPLE**: 2–3 clock jumps showing the world reacting: joke → first damage → it's spreading.
- **PRINCIPLE + EXAMPLES**: why this breaks things ("humans run on little lies"), plus 2–3 tiny voiced examples (1–2 s each).
- **ARENA RUN** (repeat per arena): enter an ordinary situation → *Usually* → *Today* (the rule hits) → **RICOCHET** (the rule hits someone else too) → 3–6 dominoes, each one bigger → **AFTERMATH IMAGE** in one line ("The office is empty.").
- **FALSE SAFETY**: the bridge to the next, more personal arena. "At least my family is safe." Then immediately it isn't.
- **LADDER OF THREE**: three questions or hits, each more intimate. The third is the cruelest.
- **HARD CUT**: end on the shortest, most brutal answer. No explanation and no moral after it.

## Workflow
1. **Find the rule**: one sentence, physical and absolute, with a timer if possible ("for 24 hours").
   Then list 3 rule-properties at most.
2. **Domino brainstorm**: for 8–10 arenas, write "ordinary moment + rule = ?" and follow each chain 5 links deep.
   Keep the chains whose last domino is far worse than the first. Note where the rule *ricochets* onto another character.
3. **Order by zoom** (public → intimate) and plan the clock. Use the `references/long-form.md` map for 8–10 minutes.
4. **Write the script** in the SCRIPT.md format (below). Every arena ends on an aftermath image or a false-safety line.
5. **Run the chain audit** (below) line by line. Fix every broken link before showing it to the user.
6. Give the user: the title, a one-line premise, the arena map with timings, and the full script.
   **Choose the thumbnail moment now** (viral-thumbnails) and make sure it appears or is teased in the first 60 s.

## Output format (bridges to stick-story-video / build_storyboard.py)
```
# What If …?
Iffingo · ~9 min · narrator Alice, men Liam, women Jessica
Cast: **You** (…), …
---
### 8:00 AM — the water
**NARRATOR:** Tuesday, 8 AM. …
*(Card: TRUTH *SERUM*)*
**BOSS:** "Feedback?"
```
Sections are named by clock time. Cards and inserts go in `*( )*`. Narration is ~70–80% of words, and characters
speak only their punch lines.

## Chain audit (every line)
- [ ] Line 1 is a concrete event with a time, not a question, not "imagine", not "what if".
- [ ] The first 10 s plant a personal choice (the emotional spine) that the last line pays off.
- [ ] "You" causes the biggest dominoes at least once (agency, greed, guilt).
- [ ] At most two pure world beats. Every other public event lands on "you" in the next line.
- [ ] Before the climax, the viewer watches a clock tick toward a consequence the characters have forgotten.
- [ ] A rule hit seen on a stranger earlier comes back to hit someone you love.
- [ ] Cards make up at most 10% of shots after 0:20. Emotion lives in faces and scenes.
- [ ] No silence padding. If the voice runs short, add dominoes inside the personal chains.
- [ ] Premise + rules + scope are done by 0:20.
- [ ] Every sentence connects to the previous one with so / but / because / which means. Mark any that don't and fix them.
- [ ] No rewinds, flashbacks, "remember this", "you'll see", "neither do we", "be honest", or talking to the viewer about the video.
- [ ] No rule cards after 0:20 (new rules arrive as consequences).
- [ ] No stretch longer than 15 s where nothing changes.
- [ ] Every arena has a Usually/Today break and at least one ricochet onto another character.
- [ ] Arenas get more personal as the video goes on. The last one is family, partner or self.
- [ ] There's a false-safety line before each step closer to home.
- [ ] The ending is a ladder of three plus a hard cut. The final line is ≤ 5 words.
- [ ] The thumbnail moment appears, or is flashed, in the first 60 s.
- [ ] The word count fits the length (≈165 wpm narrated: 8:30 ≈ 1,350–1,450 words in total).
