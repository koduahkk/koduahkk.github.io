# Storyboard schema (`make_video.py`)

```jsonc
{
  "title": "What if nobody could lie for 24 hours?",  // top-left tag on every non-paper shot
  "res": "1920x1080",          // 16:9 default; "1080x1920" works for vertical
  "fps": 30,
  "voice": {
    "engine": "espeak",        // espeak | elevenlabs | files | none (CLI --voice overrides)
    "espeak_voice": "en-us+m3", "wpm": 170, "pitch": 30,
    "voice_id": "pNInz6obpgDQGcFmaJgB", "model_id": "eleven_multilingual_v2",
    "stability": 0.55, "style": 0.15,
    "cast": {"m": ["TX3LPaxmHKxFdv7VOQHJ"], "f": ["cgSgspJ2msm6clMCkdW9"]}  // optional: character voice pools per group (m / f / kid)
  },
  "music": "auto",
  "speak_bubbles": false,      // true = every bubble is voiced unless it says "speak": false             // auto | none | path/to/track.mp3
  "pad": 0.18,                 // silence after each narration line (s)
  "seed": 1,                   // background layout seed
  "characters": {
    "<id>": {
      "hair": "curly",         // bald curly afro bun spiky long ponytail cap fedora
      "hair_color": "#4a2c1d", // for long / ponytail
      "hat_color": "#2b3a67",  // for cap / fedora
      "shirt": "#8fb3e0", "jacket": "#2b2d3a", "tie": "#c0392b",
      "pants": "#2b2d3a", "glasses": true, "skirt": false,
      "voice_type": "f",       // f | m | kid (otherwise guessed from hair/skirt)
      "voice": {"voice_id": "...", "espeak_voice": "en-us+f3", "pitch": 62, "wpm": 175,
                "stability": 0.4, "style": 0.45}   // all optional
    }
  },
  "shots": [ { ...shot... } ]
}
```

## Shot fields
| Field | Meaning |
|---|---|
| `line` | Narration for this shot. The shot length is the narration length + `pad`. |
| `dur` / `min_dur` | Force or floor the length (s). |
| `audio` | Per-shot voice file (with `--voice files`). |
| `scene` | `office street kitchen city night warm card paper` |
| `cast` | Full-body characters: `who x y facing(1/-1) pose face sit sweat mark tag tag_to tag_at talk scale label from_x walk_time` |
| `closeup` | One big head-and-shoulders: `who x facing face sweat mark tag tag_to tag_at talk label scale` |
| `props` | `[{kind, x, y, scale, text, layer: back/front}]`. Kinds: `table papers desk bench board gift dinner_table door mirror bed` |
| `bubble` | `{who, text, at (s), cps, side, speak, say, audio, gain}`. Typewriter speech bubble from that character's head. `speak: true` = the character says it in their own voice; the typing syncs to the audio. |
| `bubbles` | A list of bubbles played in order (a conversation). One bubble is on screen at a time. |
| `dialogue_first` | Spoken bubbles play before the narration instead of after. |
| `heading` | Card heading, with `*word*` in yellow. |
| `icon` | A name, or `{kind, text, color, size}`, or a list of them (shown side by side). |
| `icon_text` / `icon_color` | Shorthand for a single icon given by name. |
| `title` / `sub` | Big centred text (use with `scene: paper`). `*word*` in red. |
| `clock` / `clock_pos` | Clock card text, `left` or `right`. |
| `camera` | `push` (default) `pull` `static` `punch`. |
| `focus` | `[x, y]` fractions: the point the camera pushes toward. |
| `hide_title` | Hide the top-left title tag. |
| `still_t` | Time used for `--stills`. |

## Icon text conventions
- `number`: `"24|HOURS"` (big yellow value | white caption)
- `calendar`: `"DUE|FRI"`
- `xstamp`: label that gets crossed out ("ANTIDOTE")
- `chart_crash`: stamp text ("BANKRUPT")
- `gauge`: caption ("SOCIETY"); the needle swings into the red
- `phone`: screen text; `photo`: caption ("College, 2009"); `text`: any big word
