#!/usr/bin/env python3
"""Turn the stick-story-video timed storyboard (make_video.py --export) into story/shots.json.

Usage: python3 projects/future-text/tools/build_shots.py projects/future-text/input/storyboard_timed.json
Narration, timings and spoken lines come from the export. The storyboard's own `set`, `in`, `sfx`, `glitch`
and `alarm` fields are honoured; this file adds kinds, ambience, extra SFX and the music plan.
"""
import json, sys, pathlib

P = pathlib.Path(__file__).resolve().parents[1]
src = json.load(open(sys.argv[1]))
shots_in = src['shots']
DUR = round(src['duration'] + 1.5, 3)
LAST = len(shots_in) - 1

SCENE_SET = {'office': 'office', 'street': 'street', 'kitchen': 'kitchen', 'city': 'city', 'warm': 'bedroom', 'night': 'bedroomNight'}
FLASH = {63: 0.25, 81: 0.2, 124: 0.25, 136: 0.2, 149: 0.3, 169: 0.25, 172: 0.2}   # light mode: hard cuts, flash only on reveals
AMB = {'street': ('wind', -30), 'office': ('murmur', -30), 'kitchen': ('roomtone', -28), 'city': ('city', -26),
       'bedroom': ('roomtone', -30), 'bedroomNight': ('hum', -30), 'bathroom': ('hum', -28), 'hallway': ('hum', -28)}
POSE = {'wave': 'wave', 'point': 'point', 'hips': 'crossArms', 'present': 'explain', 'hold': 'holdFront', 'think': 'phone'}
EXPR = {'grin': 'joy', 'smug': 'smirk', 'blank': 'neutral'}
EXTRA = {  # index -> [(at, name, gain[, dur])]
    0: [(0.6, 'phonebuzz', -10), (0.9, 'shimmer', -14)], 2: [(0.0, 'impact', -8)], 4: [(0.6, 'heartbeat', -12)],
    7: [(0.0, 'stinger', -10)], 9: [(0.8, 'phonebuzz', -12)], 20: [(0.0, 'impact', -8)], 24: [(0.2, 'counter', -14)],
    27: [(0.0, 'whoosh', -12), (0.3, 'carpass', -18)], 32: [(0.3, 'counter', -12)], 36: [(0.3, 'counter', -12)], 37: [(0.5, 'ding', -10)],
    40: [(0.0, 'phonering', -18)], 44: [(0.0, 'hit', -10)], 46: [(0.0, 'tick', -14)], 54: [(0.2, 'clock', -12)],
    57: [(0.6, 'impact', -9)], 59: [(0.2, 'stinger', -8)], 61: [(0.2, 'footstep', -12), (0.55, 'footstep', -12), (0.9, 'footstep', -12)],
    62: [(0.0, 'whoosh', -12)], 69: [(0.2, 'shimmer', -12)], 74: [(0.0, 'carpass', -10)], 81: [(0.0, 'impact', -6)],
    85: [(0.3, 'heartbeat', -12)], 89: [(0.5, 'ding', -10)], 96: [(0.2, 'clock', -14)], 104: [(0.2, 'clock', -12)],
    111: [(0.3, 'footstep', -12), (0.65, 'footstep', -12), (1.0, 'footstep', -12)], 118: [(0.2, 'heartbeat', -12)],
    119: [(0.0, 'riser', -14, 1.2)], 122: [(0.3, 'shimmer', -16)], 130: [(0.3, 'counter', -10)], 135: [(0.0, 'impact', -7)],
    137: [(0.2, 'stinger', -9)], 142: [(0.0, 'whoosh', -12)], 145: [(0.3, 'shimmer', -12)], 151: [(0.3, 'shimmer', -10)],
    159: [(0.0, 'cheer', -11)], 165: [(0.3, 'shimmer', -14)], 167: [(1.8, 'riser', -14, 1.6)], 168: [(0.2, 'clock', -12)],
    171: [(0.0, 'heartbeat', -10)], 175: [(0.2, 'shimmer', -10)],
}
MUSIC_AT = [(0, 'mystery', 0.4), (21, 'playful', 0.4), (52, 'tension', 0.45), (63, 'mystery', 0.4), (73, 'playful', 0.35),
            (76, 'tension', 0.4), (82, 'sad', 0.3), (86, 'tension', 0.42), (107, 'sad', 0.35), (120, 'mystery', 0.45),
            (129, 'dark', 0.5), (141, 'hopeful', 0.45), (149, 'triumph', 0.45), (157, 'hopeful', 0.4), (165, 'calm', 0.3),
            (168, 'dark', 0.5), (174, 'tension', 0.4)]


def icon_kind(s):
    ic = s.get('icon'); return ic.get('kind') if isinstance(ic, dict) else ic


def kind_of(i, s):
    if s['scene'] == 'card':
        return 'number' if icon_kind(s) == 'number' else 'card'
    if s['scene'] == 'paper':
        return 'end' if i == LAST else 'title'
    if icon_kind(s) == 'photo': return 'photo'
    if icon_kind(s) == 'phone': return 'phone'
    if s.get('closeup'): return 'face'
    return 'wide'


def norm_actor(a):
    a = dict(a)
    if 'face' in a: a['expr'] = EXPR.get(a['face'], a['face'])
    if 'pose' in a: a['pose'] = POSE.get(a['pose'], a['pose'])
    return a


out = []
for i, s in enumerate(shots_in):
    k = kind_of(i, s)
    st = s.get('set') or SCENE_SET.get(s['scene']) or 'bedroom'
    if k in ('card', 'number'): st = 'card'
    if k in ('title', 'end'): st = 'paper'
    start = round(s['start'], 3); end = round(shots_in[i + 1]['start'], 3) if i + 1 < len(shots_in) else DUR
    params = {'kind': k, 'idx': i}
    for f in ('heading', 'icon', 'title', 'clock', 'camera', 'props', 'glitch', 'alarm'):
        if f in s: params[f] = s[f]
    if s.get('cast'): params['cast'] = [norm_actor(a) for a in s['cast']]
    if s.get('closeup'): params['closeup'] = norm_actor(s['closeup'])
    if k == 'end': params.update(title='Part *two*?', cast=['you', 'sam', 'mike', 'dana', 'greg', 'priya', 'ben', 'samantha'])
    bub = [{'who': b['who'], 'text': b['text'], 'at': round(b.get('_at', 0.2), 3), 'len': round(b.get('_len', 1.2), 3), 'cps': round(b.get('_cps', 18), 2)}
           for b in s.get('bubbles', [])]
    if bub: params['bubbles'] = bub
    # ---- sfx
    sfx = []
    if k in ('card', 'number'): sfx += [{'at': 0.0, 'name': 'whoosh', 'gain': -16}, {'at': 0.25, 'name': 'blip', 'gain': -13}]
    if k == 'number' and s.get('alarm'): sfx.append({'at': 0.3, 'name': 'buzz', 'gain': -14})
    if k == 'title' and not s.get('glitch') and i not in FLASH: sfx.append({'at': 0.05, 'name': 'whoosh', 'gain': -12})
    if k == 'phone': sfx.append({'at': 0.3, 'name': 'phonebuzz', 'gain': -14})
    if k == 'card' and icon_kind(s) == 'phone': sfx.append({'at': 0.35, 'name': 'phonebuzz', 'gain': -15})
    if 'clock' in s: sfx.append({'at': 0.2, 'name': 'tick', 'gain': -13})
    for b in bub: sfx.append({'at': max(0.0, round(b['at'] - 0.05, 2)), 'name': 'pop', 'gain': -15})
    for e in list(s.get('sfx') or []) + EXTRA.get(i, []):
        c = {'at': e[0], 'name': e[1], 'gain': e[2]}
        if len(e) > 3: c['dur'] = e[3]
        sfx.append(c)
    if i in FLASH and not any(c['name'] == 'flash' for c in sfx): sfx.append({'at': 0.0, 'name': 'flash', 'gain': -12})
    tin = FLASH.get(i)
    sh = {'id': f's{i + 1:03d}', 'start': start, 'end': end,
          'line': s['line'] or s.get('title') or f"({', '.join(b['text'] for b in bub)})",
          'scene': f"{k} · {st}", 'set': st, 'bars': 'none',
          'in': {'type': 'flash', 'dur': tin} if tin else {'type': 'cut'},
          'sfx': sfx, 'params': params}
    if st in AMB: sh['amb'] = {'name': AMB[st][0], 'gain': AMB[st][1]}
    if k in ('title', 'end', 'card', 'number'): sh['captions'] = False
    out.append(sh)

music = []
for j, (i, m, v) in enumerate(MUSIC_AT):
    a = out[i]['start']; b = out[MUSIC_AT[j + 1][0]]['start'] if j + 1 < len(MUSIC_AT) else DUR
    music.append({'start': a, 'end': b, 'mood': m, 'intensity': v})

doc = {'title': 'What If Everyone Got a Text From Their Future Self?', 'duration': DUR, 'shots': out, 'music': music, 'sfx': []}
(P / 'story').mkdir(exist_ok=True)
json.dump(doc, open(P / 'story' / 'shots.json', 'w'), indent=1)
cfg = json.load(open(P / 'config.json')); cfg['duration'] = DUR; json.dump(cfg, open(P / 'config.json', 'w'), indent=2)
from collections import Counter
print(len(out), 'shots', DUR, 's', Counter(x['params']['kind'] for x in out), Counter(x['set'] for x in out))
