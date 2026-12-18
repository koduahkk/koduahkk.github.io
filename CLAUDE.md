# Notes for Claude

## Video production (standing preferences)
- Render and animate videos with the **aiTrends 2D Studio** plugin (`aitrends-2d-studio:make-2d-video`). The studio is installed at `aitrends-2d-studio/`.
- **Always render at 1080p** (`--resolution 1080p`).
- **Always light mode**: plugin style `daylight` (engine/styles.js), `bars: none`, paper title cards and the light sets in `projects/who-hates-you/scenes/sets/places.js`. No dark cinematic grade unless asked.
- **Always generate background music and sound effects** when a video needs them: `music` sections, per-shot `sfx` and `amb` in `story/shots.json`, then `python3 audio/mix.py`.
- Write scripts with the `domino-script` skill (every sentence causes the next; no rewinds, seeds or rule cards after 0:20). `viral-video-loops` is only for short-form hooks. Storyboards/voices with `stick-story-video`. Bridge them into the plugin as that skill's *Standing rules* describe (`make_video.py --export` → `new_project.py` → `build_shots.py`).
- **Voices (ElevenLabs)**: narrator Alice `Xb7hH8MSUJpSbSDYk0k2`, male characters Liam `TX3LPaxmHKxFdv7VOQHJ`, female characters Jessica `cgSgspJ2msm6clMCkdW9`. Free plan: built-in voices only. The key is a proxy-injected network secret, so use `ELEVENLABS_API_KEY=proxy-injected`.
- In this cloud container, run `export PW_CHROMIUM=/opt/pw-browsers/chromium` before `node render.mjs`.
- **Lip sync**: run `python3 tools/lipsync.py --project projects/<slug>` before rendering. It writes `timeline/visemes.json` from the voiceover, `input/script.json` and `timeline/words.json`, and characters with voiced lines then move their mouths with the audio, in every character mode.
- **Camera: vary it, shot to shot.** With the 3D casts, never use one camera move for a whole video. Each shot gets its own move, picked for the moment and never repeated within three shots:
  - push, pull, truck, orbit, arc-push, low angle, high angle, crane up or down, dutch, handheld, punch;
  - medium and over-the-shoulder framings inside wide sets.
  Orbit and the angles turn the 3D characters (`engine/view3d.js`). The reference implementation is the camera language in `projects/say-no-v2/scenes/shots/zz_generic.js` (`MOVES` and `planCameras`); copy it into new projects' generic shots.
- Don't commit `node_modules/` or `build/`. Commit the final MP4 from `out/`.
- **Thumbnails**: use the `viral-thumbnails` skill. Always generate 3 concepts (story moments, extreme faces, ≤2 words) and make a recommendation; polish only the one the user picks.
- **Character design "humanlike"**: the realistic rigged 3D human cast. When the user says "humanlike" (or asks for realistic/3D characters), build the cast with `python3 tools/build_humans3d.py --project projects/<slug>` and render with `"characters": "humanlike"` in config.json (or `--characters humanlike`). Setup, hairstyles, outfits and props: `character-design/README.md` → "Humanlike".
- **Character design "Marker Pop"**: the comic-strip cast in 3D (white heads, marker-ink outline, one cel-shade, 2D faces painted on). When the user says "Marker Pop" (or "marker"), build the cast with `python3 tools/build_marker3d.py --project projects/<slug>` and render with `"characters": "marker"` in config.json (or `--characters marker`). Design source: `character-design/build_marker.py`; details in `character-design/README.md` → "Marker Pop in the video engine".
