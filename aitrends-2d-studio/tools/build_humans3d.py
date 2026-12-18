#!/usr/bin/env python3
"""Build every cast member of a project as a rigged 3D human (GLB) for engine/human3d.js.

  python3 tools/build_humans3d.py --project projects/<slug> [--only you,riley] [--jobs 3]

Needs: Blender's Python module (bpy 4.2 on Python 3.11, e.g. a venv at /home/user/bpyenv, or set BPY_PYTHON) and the
MakeHuman CC0 data from github.com/makehumancommunity/mpfb2 (set MPFB_DATA or pass --mh <mpfb2>/src/mpfb/data).
The look of each character comes from the same cast mapping as the 2D humans (tools/build_humans.py); add
`human: { ... }` to a cast entry to override (skin, hair, gender, age, race, weight, muscle, height, iris, ...).
Output: <project>/build/humans3d/<id>.glb + manifest.json (not committed: re-run after changing cast.js).
"""
import argparse, json, os, pathlib, subprocess, sys, zlib
from concurrent.futures import ThreadPoolExecutor
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import build_humans as B2  # noqa: E402  (cast -> look mapping shared with the 2D cutouts)

def rgb(h): h = h.lstrip('#'); return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
def spec3d(cid, entry):
    c = B2.spec(cid, entry); h = zlib.crc32(cid.encode())
    L = sum(rgb(c['skin'])) / 3
    if L < .42: race = {'african': .9, 'caucasian': .1, 'asian': 0}
    elif L < .6: race = {'african': .45, 'caucasian': .35, 'asian': .2}
    elif (h >> 3) % 3 == 0: race = {'asian': .8, 'caucasian': .2, 'african': 0}
    else: race = {'caucasian': .85, 'asian': .1, 'african': .05}
    s = dict(id=cid, gender=1.0 if c['sex'] == 'm' else 0.0, age=.3 if c.get('kid') else (.88 if c.get('age') else .5 + ((h >> 5) % 5) * .02),
             race=race, muscle=.5 + ((h >> 9) % 5) * .05 - .05, weight=.42 + ((h >> 12) % 5) * .05, height=.45 + ((h >> 15) % 5) * .04,
             skin=c['skin'], hair=c['hair'], iris=c['iris'], top=c['top'], top2=c.get('top2'), legs=c.get('legs'), shoe=c['shoe'],
             outfit=c['outfit'], hairstyle=c['hairstyle'], hatColor=c.get('hatColor'), glasses=c.get('glasses'), sunglasses=c.get('sunglasses'),
             stubble=c.get('stubble'), lip='#8e4a48' if L < .5 else '#b4535a', shirt=c.get('shirt', '#f1ede4'))
    if c['outfit'] == 'coat' and entry.get('top') == 'labcoat': s['top'] = '#f3f0f6'
    s.update(entry.get('human3d', {}))
    return s

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--project', required=True); ap.add_argument('--only'); ap.add_argument('--jobs', type=int, default=3)
    ap.add_argument('--mh', default=os.environ.get('MPFB_DATA', '/home/user/makehumancommunity/mpfb2/src/mpfb/data'))
    ap.add_argument('--bpy', default=os.environ.get('BPY_PYTHON', '/home/user/bpyenv/bin/python'))
    a = ap.parse_args(); project = ROOT / a.project
    cast = B2.cast_of(project); only = set(a.only.split(',')) if a.only else None
    out = project / 'build' / 'humans3d'; out.mkdir(parents=True, exist_ok=True)
    mp = out / 'manifest.json'; man = json.loads(mp.read_text()) if mp.exists() else {'chars': {}}
    todo = [(cid, spec3d(cid, e)) for cid, e in cast.items() if not only or cid in only]
    def build(item):
        cid, s = item; sp = out / f'{cid}.json'; sp.write_text(json.dumps(s)); (out / f'{cid}.glb').unlink(missing_ok=True)
        r = subprocess.run([a.bpy, '-I', str(ROOT / 'tools' / 'humans3d' / 'build_human3d.py'), '--mh', a.mh, '--spec', str(sp), '--out', str(out / f'{cid}.glb')],
                           capture_output=True, text=True)
        sp.unlink()
        ok = (out / f'{cid}.glb').exists() and 'wrote ' in r.stdout   # bpy can exit non-zero at shutdown after a good export
        print(f"{cid}: {'ok' if ok else 'FAILED'} ({s['outfit']}, {s['hairstyle']})", flush=True)
        if not ok: print(r.stdout[-1500:], r.stderr[-1500:])
        return cid, s, ok
    with ThreadPoolExecutor(a.jobs) as ex:
        for cid, s, ok in ex.map(build, todo):
            if ok: man['chars'][cid] = {'spec': s}
    mp.write_text(json.dumps(man, indent=1))
    print(f'{len(man["chars"])} characters in {out.relative_to(ROOT)}')

if __name__ == '__main__': main()
