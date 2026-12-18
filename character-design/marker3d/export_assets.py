#!/usr/bin/env python3
"""Export the Marker Pop design data for the 3D build: colours, body types, and the face and outfit decals
(drawn by build_marker.py, so the 3D cast uses exactly the 2D faces and trims). Writes marker3d/assets.json."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import build_marker as M

EXPR = ['neutral', 'joy', 'afraid', 'angry', 'sad', 'smirk', 'surprised']

def face_svg(c, ex):
    b = M.BODY[c['id']]; rx, ry = b['hx'], b['hy']; cy = M.HC[1]
    inner = M.face(c, ex)
    if c['id'] == 'greg':   # glasses drawn onto the face, as in 2D
        y = cy - .02
        for x in (-.19, .19): inner += f'<rect x="{x - .16:.3f}" y="{y - .13:.3f}" width=".32" height=".26" rx=".09" fill="#bfe3ff" fill-opacity=".3" stroke="{M.INK}" stroke-width=".05"/>'
        inner += f'<path d="M-.03,{y - .03:.3f} Q0,{y - .07:.3f} .03,{y - .03:.3f}" fill="none" stroke="{M.INK}" stroke-width=".04"/>'
    vb = f'{-1.25 * rx:.4f} {cy - 1.25 * ry:.4f} {2.5 * rx:.4f} {2.5 * ry:.4f}'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" width="1024" height="1024">{inner}</svg>'

def body_svg(c):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-0.95 -2.5 1.9 1.9" width="1024" height="1024">{M.outfit_details(c)}</svg>'

out = {'ink': M.INK, 'skinShade': M.SKIN_SH, 'cast': []}
for c in M.CAST:
    d = dict(c); d['body'] = M.BODY[c['id']]; d['arms'] = {k: [M.fit_arms(c, side, k == 'hips') for side in v] for k, v in M.ARMS.items()}
    d['sleeve'] = M.SLEEVE[c['outfit']]; d['faces'] = {ex: face_svg(c, ex) for ex in EXPR}; d['decal'] = body_svg(c)
    out['cast'].append(d)
p = pathlib.Path(__file__).parent / 'assets.json'; p.write_text(json.dumps(out)); print('wrote', p.name, p.stat().st_size // 1024, 'KB')
