#!/usr/bin/env python3
"""Turn the stick-story-video timed storyboard (make_video.py --export) into story/shots.json.

Usage: python3 projects/who-hates-you/tools/build_shots.py <storyboard_timed.json>
The narration, timings and spoken character lines come from the export; this file only adds the
plugin-side decisions: set, shot kind, transitions, bars, SFX, ambience beds and the music plan.
"""
import json, sys, pathlib

P = pathlib.Path(__file__).resolve().parents[1]
src = json.load(open(sys.argv[1]))
shots_in = src['shots']
DUR = round(src['duration'] + 1.5, 3)

# ---- set per shot (by index); default comes from the stick-video scene name
SCENE_SET = {'office': 'office', 'street': 'street', 'kitchen': 'kitchen', 'city': 'city', 'warm': 'bedroom', 'night': 'bedroomNight'}
SET = {0: 'bedroom', 16: 'cityNight', 22: 'street', 39: 'street', 41: 'bedroom', 44: 'kitchenCool', 45: 'kitchenCool', 47: 'kitchenCool',
       49: 'bedroomNight', 55: 'bathroom', 56: 'bathroom', 57: 'bathroom', 59: 'bathroom', 60: 'bathroom', 61: 'bathroom', 62: 'bathroom',
       63: 'bathroom', 64: 'bedroomNight', 67: 'hallway', 68: 'hallway', 69: 'cityNight', 70: 'end'}
IN = {0: ('fade', 0.6), 4: ('dip', 0.5), 10: ('dip', 0.4), 14: ('whip', 0.35), 16: ('whip', 0.35), 18: ('whip', 0.3), 19: ('whip', 0.3), 20: ('whip', 0.3),
      22: ('flash', 0.3), 25: ('dip', 0.5), 35: ('flash', 0.25), 37: ('whip', 0.35), 39: ('fade', 0.4), 43: ('dip', 0.6), 49: ('fade', 0.5),
      50: ('dip', 0.6), 55: ('fade', 0.5), 56: ('dip', 0.6), 59: ('flash', 0.3), 60: ('flash', 0.25), 62: ('flash', 0.25), 64: ('dip', 0.6),
      65: ('dip', 0.5), 66: ('flash', 0.25), 68: ('whip', 0.3), 69: ('dip', 0.5), 70: ('fade', 0.4)}
AMB = {'street': ('wind', -30), 'office': ('murmur', -30), 'kitchen': ('roomtone', -28), 'kitchenCool': ('hum', -30), 'city': ('city', -26),
       'cityNight': ('city', -28), 'bedroom': ('roomtone', -30), 'bedroomNight': ('hum', -30), 'bathroom': ('hum', -28), 'hallway': ('hum', -28)}
POSE = {'wave': 'wave', 'point': 'point', 'hips': 'crossArms', 'present': 'explain', 'hold': 'holdFront', 'think': 'phone'}
EXPR = {'grin': 'joy', 'smug': 'smirk', 'blank': 'neutral'}
# extra hand-placed cues: index -> list of (at, name, gain)
EXTRA = {
    1: [(0.35, 'pop', -8), (0.4, 'shimmer', -14)], 2: [(0.0, 'impact', -7)], 3: [(0.3, 'heartbeat', -14)],
    15: [(0.0, 'impact', -7)], 16: [(0.2, 'counter', -14)], 22: [(0.0, 'glitch', -8)], 23: [(1.8, 'ding', -9)],
    24: [(0.4, 'shimmer', -14)], 27: [(0.3, 'heartbeat', -12)], 33: [(0.0, 'tick', -16)], 43: [(0.6, 'phonering', -16)],
    47: [(0.15, 'hit', -12)], 58: [(0.2, 'heartbeat', -12)], 59: [(0.0, 'freeze', -8), (0.2, 'riser', -12, 1.0)],
    60: [(0.0, 'stinger', -5)], 62: [(1.4, 'shimmer', -8)], 63: [(0.2, 'ding', -12)], 65: [(0.2, 'clock', -12)],
    66: [(1.3, 'impact', -5), (1.35, 'stinger', -8)], 67: [(0.0, 'riser', -14, 1.6)],
    68: [(1.2, 'hit', -6), (1.5, 'hit', -7), (2.1, 'hit', -6)], 69: [(0.1, 'whoosh', -12)], 70: [(0.2, 'shimmer', -10)],
}

def kind_of(i, s):
    if s['scene'] == 'card':
        return 'number' if isinstance(s.get('icon'), dict) and s['icon'].get('kind') == 'number' else 'card'
    if s['scene'] == 'paper':
        return 'end' if i == 70 else 'title'
    if i == 41: return 'photo'
    if s.get('props') and any(p['kind'] == 'mirror' for p in s['props']): return 'mirror'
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
    st = SET.get(i) or SCENE_SET.get(s['scene']) or ('card' if k in ('card', 'number') else 'bedroom')
    if k in ('card', 'number'): st = 'card'
    start = round(s['start'], 3); end = round(shots_in[i + 1]['start'], 3) if i + 1 < len(shots_in) else DUR
    params = {'kind': k, 'idx': i}
    for f in ('heading', 'icon', 'title', 'clock', 'camera', 'props', 'focus'):
        if f in s: params[f] = s[f]
    if s.get('cast'): params['cast'] = [norm_actor(a) for a in s['cast']]
    if s.get('closeup'): params['closeup'] = norm_actor(s['closeup'])
    if i == 0: params['cast'] = [{'who': 'you', 'x': 0.62, 'pose': 'handsOnHead', 'expr': 'confused', 'tag': '?'}]
    if i == 59: params['freeze'] = True
    if i == 4: params['tagsky'] = True
    if i == 64: params['cast'][0]['pose'] = 'stand'
    bub = []
    for b in s.get('bubbles', []):
        bub.append({'who': b['who'], 'text': b['text'], 'at': round(b.get('_at', 0.2), 3), 'len': round(b.get('_len', 1.2), 3), 'cps': round(b.get('_cps', 18), 2)})
    if bub: params['bubbles'] = bub
    # ---- sfx
    sfx = []
    if k in ('card', 'number'): sfx += [{'at': 0.0, 'name': 'whoosh', 'gain': -16}, {'at': 0.25, 'name': 'blip', 'gain': -13}]
    if k == 'title' and i not in (22, 60): sfx.append({'at': 0.05, 'name': 'whoosh', 'gain': -12})
    if isinstance(s.get('icon'), dict) and s['icon'].get('kind') == 'phone': sfx.append({'at': 0.35, 'name': 'phonebuzz', 'gain': -14})
    if 'clock' in s: sfx.append({'at': 0.2, 'name': 'tick', 'gain': -13})
    for b in bub: sfx.append({'at': max(0.0, round(b['at'] - 0.05, 2)), 'name': 'pop', 'gain': -15})
    for a in (params.get('cast') or []) + ([params['closeup']] if 'closeup' in params else []):
        if a.get('tag_to'): sfx.append({'at': a.get('tag_at', 1.0), 'name': 'ding' if int(a['tag_to'].replace(',', '') or 0) < int(a['tag'].replace(',', '') or 0) else 'blip', 'gain': -9})
    for e in EXTRA.get(i, []):
        c = {'at': e[0], 'name': e[1], 'gain': e[2]}
        if len(e) > 3: c['dur'] = e[3]
        sfx.append(c)
    sh = {'id': f's{i + 1:03d}', 'start': start, 'end': end, 'line': s['line'] or f"({', '.join(b['text'] for b in bub)})",
          'scene': f"{k} · {st}", 'set': st,
          'bars': 'none' if k in ('card', 'number', 'end') else ('scope' if k == 'title' or i in (59, 60, 66) else 'wide'),
          'in': ({'type': IN[i][0], 'dur': IN[i][1]} if i in IN else {'type': 'cut'}),
          'sfx': sfx, 'params': params}
    if st in AMB: sh['amb'] = {'name': AMB[st][0], 'gain': AMB[st][1]}
    if k in ('title', 'end', 'card', 'number'): sh['captions'] = False
    out.append(sh)

MUSIC = [(0, 25.6, 'mystery', 0.35), (25.6, 57.8, 'playful', 0.4), (57.8, 98.4, 'tension', 0.45), (98.4, 105.3, 'playful', 0.35),
         (105.3, 131.9, 'sad', 0.35), (131.9, 146.2, 'calm', 0.3), (146.2, 160.2, 'dark', 0.5), (160.2, 171.4, 'hopeful', 0.4), (171.4, DUR, 'tension', 0.6)]
# snap music boundaries to shot starts
starts = [x['start'] for x in out]
snap = lambda t: min(starts, key=lambda s: abs(s - t)) if 0 < t < DUR else t
music = [{'start': round(snap(a), 3), 'end': round(snap(b), 3), 'mood': m, 'intensity': v} for a, b, m, v in MUSIC]

doc = {'title': 'What If You Could See Who Secretly Hates You?', 'duration': DUR, 'shots': out, 'music': music, 'sfx': []}
(P / 'story').mkdir(exist_ok=True)
json.dump(doc, open(P / 'story' / 'shots.json', 'w'), indent=1)
cfg = json.load(open(P / 'config.json')); cfg['duration'] = DUR; json.dump(cfg, open(P / 'config.json', 'w'), indent=2)
from collections import Counter
print(len(out), 'shots', DUR, 's', Counter(x['params']['kind'] for x in out), Counter(x['set'] for x in out))
