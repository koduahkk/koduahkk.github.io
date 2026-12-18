#!/usr/bin/env python3
"""Build a project's cast as Marker Pop 3D characters for engine/marker3d.js.

  python3 tools/build_marker3d.py --project projects/<slug>

Every cast entry in scenes/cast.js becomes a Marker Pop spec: the outfit colour, the top (tshirt, dress, hoodie, suit,
tracksuit, labcoat, trench), the head (curly, ponytail, bun, cap, beanie, fedora, spiky, none) and the face (glasses,
sunglasses). The faces and outfit trims are drawn by character-design/build_marker.py, so they match the 2D design.
The designed cast keeps its own builds: you, riley, dave, dana, and boss (as Greg). Everyone else gets a build from a
few presets, picked by a hash of the id. Add `marker: { ... }` to a cast entry to override any field.
Output: <project>/build/marker3d/assets.json (not committed: re-run after changing cast.js).
"""
import argparse, json, pathlib, sys, zlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools')); sys.path.insert(0, str(ROOT.parent / 'character-design'))
import build_humans as B2   # noqa: E402  (cast.js reader, shared with the other character builders)
import build_marker as M    # noqa: E402  (the 2D Marker Pop drawing: faces and trims)

EXPR = ['neutral', 'joy', 'smile', 'sad', 'angry', 'afraid', 'surprised', 'worried', 'smirk']
TOPS = {'tshirt': 'tee', 'dress': 'dress', 'hoodie': 'hoodie', 'suit': 'suit', 'tracksuit': 'top', 'labcoat': 'labcoat', 'trench': 'trench'}
HAIR = {'curly': 'curly', 'ponytail': 'pony', 'bun': 'bun', 'cap': 'cap', 'beanie': 'beanie', 'fedora': 'fedora', 'spiky': 'spiky', 'long': 'pony'}
DESIGNED = {'you': 'you', 'riley': 'riley', 'dave': 'dave', 'dana': 'dana', 'boss': 'greg'}
PRESETS_M = ['you', 'dave', 'greg']; PRESETS_F = ['riley', 'dana']

def shade(h, k): return M.shade(h, k)

def spec(cid, e):
    look = B2.spec(cid, e); h = zlib.crc32(cid.encode())
    design = DESIGNED.get(cid) or (PRESETS_F if look['sex'] == 'f' else PRESETS_M)[(h >> 3) % (2 if look['sex'] == 'f' else 3)]
    base = next(c for c in M.CAST if c['id'] == design)
    top = e.get('color') or base['top']
    outfit = TOPS.get(e.get('top'), 'tee')
    if outfit == 'labcoat': top = '#f3f0f6'
    acc = e.get('color2') or shade(top, .7)
    if outfit == 'dress': acc = shade(top, .82)
    hair = HAIR.get(e.get('head'), 'part' if look.get('age') else 'short')
    if cid in DESIGNED: hair = base['hair']
    pants = {'suit': shade(top, .85), 'trench': '#3a3d4b', 'top': shade(top, .55)}.get(outfit, '#33475f' if (h >> 6) % 2 else '#4a5b70')
    shoe = ['#ffffff', '#17171c', '#4a2f24', '#d4493c'][(h >> 9) % 4]
    c = dict(id=cid, design=design, top=top, acc=acc, pants=pants, shoe=shoe, shoe2=top, hair=hair, outfit=outfit,
             hairc='#8f9099' if look.get('age') else M.INK, hatc=e.get('headColor') or '#2f7a55', kid=bool(e.get('kid')),
             glasses=e.get('face') == 'glasses' or cid == 'boss', sunglasses=e.get('face') == 'sunglasses')
    if cid in DESIGNED: c.update({k: base[k] for k in ('top', 'acc', 'pants', 'shoe', 'shoe2', 'outfit', 'hairc')}, hatc='#2f7a55' if cid == 'dave' else c['hatc'])
    c['body'] = dict(M.BODY[design]); c['sleeve'] = M.SLEEVE.get(c['outfit'], 1.0)
    c.update(e.get('marker', {}))
    return c

def glasses(c):
    if not (c['glasses'] or c['sunglasses']): return ''
    y = M.HC[1] - .02; fill = ('#17171c', '1') if c['sunglasses'] else ('#bfe3ff', '.3')
    s = ''.join(f'<rect x="{x - .16:.3f}" y="{y - .13:.3f}" width=".32" height=".26" rx=".09" fill="{fill[0]}" fill-opacity="{fill[1]}" stroke="{M.INK}" stroke-width=".05"/>' for x in (-.19, .19))
    if c['sunglasses']: s += ''.join(f'<path d="M{x - .1:.3f},{y - .07:.3f} l.06,-.03" stroke="#fff" stroke-width=".03" stroke-linecap="round" opacity=".7"/>' for x in (-.19, .19))
    return s + f'<path d="M-.03,{y - .03:.3f} Q0,{y - .07:.3f} .03,{y - .03:.3f}" fill="none" stroke="{M.INK}" stroke-width=".04"/>'

VISEMES = ['MBP', 'A', 'E', 'O', 'U', 'FV', 'L', 'C', 'talk']
def view_box(c):
    b = c['body']; rx, ry = b['hx'], b['hy']; cy = M.HC[1]
    return f'{-1.25 * rx:.4f} {cy - 1.25 * ry:.4f} {2.5 * rx:.4f} {2.5 * ry:.4f}'

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--project', required=True); a = ap.parse_args()
    project = ROOT / a.project; cast = B2.cast_of(project)
    out = {'ink': M.INK, 'skinShade': M.SKIN_SH, 'chars': {}, 'mood': {ex: M.MOOD.get(ex, 'plain') for ex in EXPR},
           'visemes': {mood: {v: M.viseme_mouth(v, mood) for v in VISEMES} for mood in ('plain', 'smile', 'down')}}
    for cid, e in cast.items():
        c = spec(cid, e); M.BODY[cid] = c['body']   # outfit_details reads the build by id
        # face layers per expression: [eyes + brows + extras, the same with eyes shut, resting mouth]; mouths for lip sync are shared
        c['vb'] = view_box(c)
        c['faces'] = {ex: [M.face(c, ex, with_mouth=False) + glasses(c), M.face(c, ex, blink=True, with_mouth=False) + glasses(c), M.mouth(ex)] for ex in EXPR}
        c['decal'] = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-0.95 -2.5 1.9 1.9">{M.outfit_details(c)}</svg>'
        out['chars'][cid] = c
    d = project / 'build' / 'marker3d'; d.mkdir(parents=True, exist_ok=True)
    (d / 'assets.json').write_text(json.dumps(out)); print(f'marker3d: {len(out["chars"])} characters -> {d / "assets.json"}')

if __name__ == '__main__': main()
