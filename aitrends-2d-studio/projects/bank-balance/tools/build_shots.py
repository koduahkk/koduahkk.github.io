#!/usr/bin/env python3
"""Turn the stick-story-video timed storyboard (make_video.py --export) into story/shots.json.

Usage: python3 projects/bank-balance/tools/build_shots.py projects/bank-balance/input/storyboard_timed.json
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
AMB = {'street': ('wind', -30), 'office': ('murmur', -30), 'kitchen': ('roomtone', -28), 'city': ('city', -26), 'cityNight': ('city', -30),
       'bedroom': ('roomtone', -30), 'bedroomNight': ('hum', -30), 'bathroom': ('hum', -28), 'hallway': ('hum', -28)}
POSE = {'wave': 'wave', 'point': 'point', 'hips': 'crossArms', 'present': 'explain', 'hold': 'holdFront', 'think': 'phone'}
EXPR = {'grin': 'joy', 'smug': 'smirk', 'blank': 'neutral', 'worried': 'uneasy', 'nervous': 'sweaty', 'sad': 'down', 'cry': 'weep', 'scared': 'afraid'}
EXTRA = {}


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
    if a.get('who') == 'riley' and a.get('expr') in ('sad', 'worried', 'nervous'): a['expr'] = 'neutral'  # her sad brows read as angry
    if 'pose' in a: a['pose'] = POSE.get(a['pose'], a['pose'])
    return a


out, LIES = [], [0]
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
    if k == 'end': params.update(title='Counting *down*?', cast=['you', 'riley', 'mike', 'jo', 'boss', 'walt', 'grandma'])
    bub = [{'who': b['who'], 'text': b['text'], 'think': bool(b.get('think')), 'lie': b.get('lie'), 'at': round(b.get('_at', 0.2), 3), 'len': round(b.get('_len', 1.2), 3), 'cps': round(b.get('_cps', 18), 2)}
           for b in s.get('bubbles', [])]
    # an off-screen speaker in a close-up (Mom on the phone) becomes a phone insert showing their words
    if k == 'face' and bub and all(b['who'] != s['closeup']['who'] for b in bub):
        k = 'phone'; params['kind'] = 'phone'; params['icon'] = {'kind': 'phone', 'from': bub[0]['who'].title(), 'text': bub[0]['text']}; params.pop('closeup', None)
    if bub: params['bubbles'] = bub
    # ---- the LIES TODAY counter
    for b in bub:
        if b['lie']: LIES[0] = b['lie']; params['lieAt'] = round(b['at'] + b['len'], 3)
    if LIES[0] and k in ('wide', 'face', 'phone') and not s.get('nolies'):
        params['lies'] = LIES[0]
    if s.get('came'): params['came'] = True
    # ---- sfx
    sfx = []
    if k in ('card', 'number'): sfx += [{'at': 0.0, 'name': 'whoosh', 'gain': -16}, {'at': 0.25, 'name': 'blip', 'gain': -13}]
    if k == 'number' and s.get('alarm'): sfx.append({'at': 0.3, 'name': 'buzz', 'gain': -14})
    if k == 'title' and not s.get('glitch') and not any(e[1] in ('impact', 'stinger') for e in (s.get('sfx') or [])): sfx.append({'at': 0.05, 'name': 'whoosh', 'gain': -12})
    if k == 'phone': sfx.append({'at': 0.3, 'name': 'phonebuzz', 'gain': -14})
    if k == 'card' and icon_kind(s) == 'phone': sfx.append({'at': 0.35, 'name': 'phonebuzz', 'gain': -15})
    if 'clock' in s: sfx.append({'at': 0.2, 'name': 'tick', 'gain': -13})
    for b in bub: sfx.append({'at': max(0.0, round(b['at'] - 0.05, 2)), 'name': 'shimmer' if b['think'] else 'pop', 'gain': -20 if b['think'] else -15})
    if 'lieAt' in params: sfx.append({'at': params['lieAt'], 'name': 'ding', 'gain': -18})
    if s.get('came'): sfx += [{'at': 0.05, 'name': 'powerup', 'gain': -12}, {'at': 0.05, 'name': 'shimmer', 'gain': -18}]
    for e in list(s.get('sfx') or []) + EXTRA.get(i, []):
        c = {'at': e[0], 'name': e[1], 'gain': e[2]}
        if len(e) > 3: c['dur'] = e[3]
        sfx.append(c)
    tin = 0.2 if (k in ('title', 'face') and any(c['name'] in ('impact', 'stinger') and c['at'] < 0.1 for c in sfx)) else None
    if tin: sfx.append({'at': 0.0, 'name': 'flash', 'gain': -12})
    sh = {'id': f's{i + 1:03d}', 'start': start, 'end': end,
          'line': s['line'] or s.get('title') or f"({', '.join(b['text'] for b in bub)})",
          'scene': f"{k} · {st}", 'set': st, 'bars': 'none',
          'in': {'type': 'flash', 'dur': tin} if tin else {'type': 'cut'},
          'sfx': sfx, 'params': params}
    if st in AMB: sh['amb'] = {'name': AMB[st][0], 'gain': AMB[st][1]}
    if k in ('title', 'end', 'card', 'number'): sh['captions'] = False
    out.append(sh)

music, cur = [], None
for i, s in enumerate(shots_in):
    if s.get('mood'):
        if cur: cur['end'] = out[i]['start']; music.append(cur)
        cur = {'start': out[i]['start'], 'mood': s['mood'][0], 'intensity': s['mood'][1]}
cur['end'] = DUR; music.append(cur)

doc = {'title': "What If Everyone Could See Your Bank Balance?", 'duration': DUR, 'shots': out, 'music': music, 'sfx': []}
(P / 'story').mkdir(exist_ok=True)
json.dump(doc, open(P / 'story' / 'shots.json', 'w'), indent=1)
cfg = json.load(open(P / 'config.json')); cfg['duration'] = DUR; json.dump(cfg, open(P / 'config.json', 'w'), indent=2)
from collections import Counter
print(len(out), 'shots', DUR, 's', Counter(x['params']['kind'] for x in out), Counter(x['set'] for x in out))
