#!/usr/bin/env python3
"""Iffingo cast, realistic direction: semi-realistic humans drawn entirely in code (SVG), so they stay
consistent from shot to shot and can be posed and animated in the studio.

Units: 1 = head height. Origin between the feet, y up is negative. Adult proportions are 7.5 heads tall:
crown at -7.5, eye line at -7.0, chin at -6.5, shoulders at -6.1, crotch at -3.75, knees at -2.0.
Light comes from the upper right (it matches the channel's rim light), so left-hand sides fall into shade.
Output: out/human_sheet.svg, rendered to PNG by render.mjs.
"""
import math, pathlib
OUT = pathlib.Path(__file__).parent / 'out'

# ------------------------------------------------------------------ colour helpers
def rgb(h): h = h.lstrip('#'); return [int(h[i:i + 2], 16) for i in (0, 2, 4)]
def hexc(c): return '#' + ''.join(f'{max(0, min(255, round(v))):02x}' for v in c)
def shade(h, k): return hexc([v * k for v in rgb(h)])
def mix(a, b, t): return hexc([x + (y - x) * t for x, y in zip(rgb(a), rgb(b))])
def f(v): return f'{v:.4f}'

DEFS = {}; _n = [0]
def uid(p): _n[0] += 1; return f'{p}{_n[0]}'
def lin(c, dark=.80, light=1.05):
    """Horizontal shading gradient: shadow side on the left, lit side on the right."""
    key = ('lin', c, dark, light)
    if key not in DEFS:
        i = uid('g'); DEFS[key] = (i, f'<linearGradient id="{i}" x1="0" x2="1" y1="0" y2="0"><stop offset="0" stop-color="{shade(c, dark)}"/>'
                                      f'<stop offset=".55" stop-color="{c}"/><stop offset="1" stop-color="{shade(c, light)}"/></linearGradient>')
    return f'url(#{DEFS[key][0]})'
def vlin(c, top=1.04, bot=.84):
    key = ('vlin', c, top, bot)
    if key not in DEFS:
        i = uid('v'); DEFS[key] = (i, f'<linearGradient id="{i}" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="{shade(c, top)}"/><stop offset="1" stop-color="{shade(c, bot)}"/></linearGradient>')
    return f'url(#{DEFS[key][0]})'
def clip(path):
    i = uid('c'); return i, f'<clipPath id="{i}"><path d="{path}"/></clipPath>'
STATIC_DEFS = ('<filter id="soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="0.012"/></filter>'
               '<filter id="soft2" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="0.035"/></filter>'
               '<filter id="soft3" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="0.08"/></filter>')

def mirror_path(pts):
    """pts: right-half list of ('M'|'C'|'Q'|'L', coords...) from the top centre down to the bottom centre.
    Returns a closed path that mirrors it back up the left side."""
    d = []
    for seg in pts: d.append(seg[0] + ' ' + ' '.join(f'{f(x)},{f(y)}' for x, y in seg[1:]))
    # walk back up the left side
    back = []; prev_end = pts[-1][-1]
    for seg in reversed(pts[1:]):
        cmd = seg[0]; ctrl = seg[1:-1]; start = None
        idx = pts.index(seg); start = pts[idx - 1][-1]
        if cmd == 'C': back.append('C ' + ' '.join(f'{f(-x)},{f(y)}' for x, y in (ctrl[1], ctrl[0], start)))
        elif cmd == 'Q': back.append('Q ' + ' '.join(f'{f(-x)},{f(y)}' for x, y in (ctrl[0], start)))
        else: back.append(f'L {f(-start[0])},{f(start[1])}')
    return ' '.join(d + back) + ' Z'

# ------------------------------------------------------------------ the cast
CAST = [
  dict(id='you', name='YOU', role='the "you" of every story', sex='m', skin='#8d5a3b', hair='#1d1512', iris='#3b2416',
       top='#3a6ea5', outfit='tee', legs='#34465e', shoe='#f1f1ee', sole='#c9c9c4', hairstyle='curly', jaw=.31, nose=.082, lips=1.35),
  dict(id='riley', name='RILEY', role='the partner', sex='f', skin='#6e412b', hair='#15100d', iris='#2a1a10',
       top='#f2b31a', outfit='dress', legs=None, shoe='#b98a5a', sole='#8a6440', hairstyle='long', jaw=.255, nose=.074, lips=1.15),
  dict(id='dave', name='DAVE', role='the neighbour', sex='m', skin='#efc4a2', hair='#9c5a2c', iris='#4f7c74',
       top='#e8892c', outfit='hoodie', legs='#56677c', shoe='#3a3a40', sole='#e6e2da', hairstyle='cap', jaw=.3, nose=.072, lips=.85, stubble=True),
  dict(id='dana', name='DANA', role='the rival', sex='f', skin='#e2ab84', hair='#4a2618', iris='#3d2a1c',
       top='#8a5ad6', outfit='blouse', legs='#24222c', shoe='#1c1b20', sole='#1c1b20', hairstyle='bun', jaw=.255, nose=.064, lips=1.0, earrings=True),
  dict(id='greg', name='GREG', role='the boss', sex='m', skin='#f0cdb2', hair='#a9a9b0', iris='#5a6470',
       top='#2b2a33', outfit='suit', legs='#2b2a33', shoe='#141418', sole='#141418', hairstyle='part', jaw=.31, nose=.07, lips=.8, glasses=True, age=True),
]

EXPR = {  # brows (inner, peak, tail) dy; eye open upper/lower; mouth; extras
  'neutral':  dict(brow=(0, 0, 0), up=1.0, lo=1.0, mouth=('closed', 0, 0)),
  'joy':      dict(brow=(-.015, -.028, -.008), up=.66, lo=.15, mouth=('grin',), folds=True),
  'afraid':   dict(brow=(-.05, -.022, .008), up=1.38, lo=1.25, mouth=('fear',), squeeze=.012, forehead=True),
  'angry':    dict(brow=(.03, -.004, -.014), up=.62, lo=.9, mouth=('closed', .012, .012), squeeze=.014, crease=True, thin=.6),
  'sad':      dict(brow=(-.038, -.006, .018), up=.72, lo=1.0, mouth=('closed', .016, .016), tear=True, gaze=(0, .008)),
  'smirk':    dict(brow=(0, 0, 0), brow_r=(-.03, -.038, -.022), up=.8, lo=.95, mouth=('closed', .006, -.034), gaze=(.012, 0), smirkfold=True),
  'surprised':dict(brow=(-.04, -.045, -.03), up=1.3, lo=1.15, mouth=('o',), forehead=True),
}

# ------------------------------------------------------------------ head
def face_path(c):
    jw = c['jaw']; cw = .085 if c['sex'] == 'f' else .115
    return mirror_path([('M', (0, -7.49)), ('C', (.2, -7.49), (.352, -7.38), (.356, -7.18)),
                        ('C', (.364, -7.06), (.372, -6.98), (.366, -6.92)),
                        ('C', (.356, -6.8), (jw + .03, -6.74), (jw, -6.68)),
                        ('C', (jw - .05, -6.6), (cw + .07, -6.53), (cw, -6.515)),
                        ('Q', (cw * .5, -6.497), (0, -6.497))])

def eye(c, s, e):
    xm = s * .155; xi = s * .078; xo = s * .232; y = -7.0
    sq = e.get('squeeze', 0) * s * -1
    au = .046 * e['up']; al = .03 * e['lo']
    xi += sq
    alm = f'M{f(xi)},{f(y)} Q{f(xm - s * .01)},{f(y - 2 * au)} {f(xo)},{f(y - .006)} Q{f(xm)},{f(y + 2 * al)} {f(xi)},{f(y)} Z'
    cid, cdef = clip(alm); DEFS[cid] = (cid, cdef)
    gx, gy = e.get('gaze', (0, 0)); ix = xm + gx + s * -.004; iy = y + .002 + gy
    skin = c['skin']; out = []
    # socket shadow and lid crease
    out.append(f'<ellipse cx="{f(xm)}" cy="{f(y - .025)}" rx=".1" ry=".055" fill="{shade(skin, .78)}" opacity=".45" filter="url(#soft2)"/>')
    out.append(f'<path d="{alm}" fill="#f3eee8"/>')
    out.append(f'<g clip-path="url(#{cid})">'
               f'<circle cx="{f(ix)}" cy="{f(iy)}" r=".041" fill="{c["iris"]}"/>'
               f'<circle cx="{f(ix)}" cy="{f(iy)}" r=".041" fill="none" stroke="{shade(c["iris"], .6)}" stroke-width=".007"/>'
               f'<circle cx="{f(ix + .004)}" cy="{f(iy + .006)}" r=".022" fill="{shade(c["iris"], 1.35)}" opacity=".35"/>'
               f'<circle cx="{f(ix)}" cy="{f(iy)}" r=".016" fill="#0b0908"/>'
               f'<circle cx="{f(ix + .013)}" cy="{f(iy - .012)}" r=".008" fill="#ffffff"/>'
               f'<path d="M{f(xi)},{f(y)} Q{f(xm)},{f(y - 2 * au)} {f(xo)},{f(y - .006)} L{f(xo)},{f(y - .08)} L{f(xi)},{f(y - .08)} Z" '
               f'fill="{shade(skin, .5)}" opacity=".28" transform="translate(0,.012)"/></g>')
    # upper lid line (lashes), crease, lower lid
    out.append(f'<path d="M{f(xi)},{f(y)} Q{f(xm - s * .01)},{f(y - 2 * au)} {f(xo)},{f(y - .006)}" fill="none" stroke="#1a1210" stroke-width="{'.016' if c['sex'] == 'f' else '.012'}" stroke-linecap="round"/>')
    if c['sex'] == 'f': out.append(f'<path d="M{f(xo - s * .004)},{f(y - .007)} l{f(s * .024)},{f(-.014)}" stroke="#1a1210" stroke-width=".01" stroke-linecap="round"/>')
    out.append(f'<path d="M{f(xi + s * .01)},{f(y - .03)} Q{f(xm)},{f(y - 2 * au - .03)} {f(xo - s * .005)},{f(y - .03)}" fill="none" stroke="{shade(skin, .62)}" stroke-width=".008" opacity=".7"/>')
    out.append(f'<path d="M{f(xi + s * .01)},{f(y + .004)} Q{f(xm)},{f(y + 2 * al)} {f(xo)},{f(y - .004)}" fill="none" stroke="{shade(skin, .6)}" stroke-width=".006" opacity=".55"/>')
    if e['lo'] < .5:  # cheeks push up when smiling
        out.append(f'<path d="M{f(xi + s * .02)},{f(y + .05)} Q{f(xm)},{f(y + .025)} {f(xo + s * .01)},{f(y + .04)}" fill="none" stroke="{shade(skin, .7)}" stroke-width=".008" opacity=".6"/>')
    if c.get('age'):
        out.append(f'<path d="M{f(xi + s * .02)},{f(y + .055)} Q{f(xm)},{f(y + .075)} {f(xo)},{f(y + .045)}" fill="none" stroke="{shade(skin, .7)}" stroke-width=".007" opacity=".5"/>')
    if e.get('tear') and s < 0:
        out.append(f'<path d="M{f(xm)},{f(y + .04)} q.012,.03 0,.045 q-.012,-.015 0,-.045Z" fill="#bfe3f7" opacity=".9"/>')
    return ''.join(out)

def brow(c, s, e):
    di, dp, do = e.get('brow_r', e['brow']) if s > 0 else e['brow']
    by = -7.088; col = c['hair'] if c['hairstyle'] != 'part' else shade(c['hair'], .7)
    th = .03 if c['sex'] == 'm' else .022
    ix = s * (.06 - (.008 if e.get('squeeze') else 0))
    p = [(ix, by + di), (s * .17, by - .022 + dp), (s * .275, by + .012 + do)]
    top = f'M{f(p[0][0])},{f(p[0][1] - th * .5)} Q{f(p[1][0])},{f(p[1][1] - th * .7)} {f(p[2][0])},{f(p[2][1])}'
    bot = f'Q{f(p[1][0])},{f(p[1][1] + th * .55)} {f(p[0][0])},{f(p[0][1] + th * .5)} Z'
    return f'<path d="{top} {bot}" fill="{col}" opacity=".92"/>'

def nose(c, e):
    w = c['nose']; sk = c['skin']; y = -6.81
    return (f'<path d="M-.03,-7.0 Q-.045,-6.92 -.05,-6.85" fill="none" stroke="{shade(sk, .6)}" stroke-width=".02" opacity=".35" filter="url(#soft)"/>'
            f'<ellipse cx=".012" cy="-6.9" rx=".018" ry=".06" fill="#fff" opacity=".12" filter="url(#soft)"/>'
            f'<ellipse cx="0" cy="{f(y + .012)}" rx="{f(w * .9)}" ry=".02" fill="{shade(sk, .55)}" opacity=".35" filter="url(#soft)"/>'
            f'<path d="M{f(-w)},{f(y - .02)} Q{f(-w - .012)},{f(y + .012)} {f(-w * .45)},{f(y + .01)}" fill="none" stroke="{shade(sk, .55)}" stroke-width=".009" stroke-linecap="round"/>'
            f'<path d="M{f(w)},{f(y - .02)} Q{f(w + .012)},{f(y + .012)} {f(w * .45)},{f(y + .01)}" fill="none" stroke="{shade(sk, .6)}" stroke-width=".009" stroke-linecap="round"/>'
            f'<ellipse cx="{f(-w * .42)}" cy="{f(y + .004)}" rx=".016" ry=".008" fill="{shade(sk, .35)}"/>'
            f'<ellipse cx="{f(w * .42)}" cy="{f(y + .004)}" rx=".016" ry=".008" fill="{shade(sk, .38)}"/>'
            f'<ellipse cx=".006" cy="{f(y - .018)}" rx=".016" ry=".012" fill="#fff" opacity=".28" filter="url(#soft)"/>')

def mouth(c, e):
    sk = c['skin']; lip = mix(shade(sk, .82), '#b4535a', .38 if c['sex'] == 'f' else .22)
    lipd = shade(lip, .78); y = -6.675; mw = .1 if c['sex'] == 'f' else .108; lt = c['lips']; m = e['mouth']; out = []
    folds = e.get('folds') or c.get('age')
    if e.get('smirkfold'):
        out.append(f'<path d="M.095,-6.79 Q.16,-6.73 .135,-6.66" fill="none" stroke="{shade(sk, .6)}" stroke-width=".01" opacity=".5" filter="url(#soft)"/>')
    if folds:
        op = .45 if e.get('folds') else .25
        for s in (-1, 1): out.append(f'<path d="M{f(s * .088)},{f(-6.79)} Q{f(s * .15)},{f(-6.72)} {f(s * .14)},{f(-6.62)}" fill="none" stroke="{shade(sk, .62)}" stroke-width=".01" opacity="{op}" filter="url(#soft)"/>')
    if m[0] == 'closed':
        cl, cr = m[1], m[2]; t = e.get('thin', 1) * lt
        L = (-mw, y + cl); R = (mw, y + cr); cy = y + (cl + cr) * .25
        line = f'M{f(L[0])},{f(L[1])} Q{f(0)},{f(cy + .004)} {f(R[0])},{f(R[1])}'
        upper = f'{line} Q{f(mw * .45)},{f(cy - .024 * t)} 0,{f(cy - .016 * t)} Q{f(-mw * .45)},{f(cy - .024 * t)} {f(L[0])},{f(L[1])} Z'
        lower = f'M{f(L[0] * .86)},{f(L[1] - .001)} Q0,{f(cy + .006)} {f(R[0] * .86)},{f(R[1] - .001)} Q0,{f(cy + .006 + .05 * t)} {f(L[0] * .86)},{f(L[1] - .001)} Z'
        out.append(f'<path d="{lower}" fill="{lip}"/>')
        out.append(f'<ellipse cx=".012" cy="{f(cy + .022 * t)}" rx="{f(mw * .32)}" ry="{f(.008 * t)}" fill="#fff" opacity=".22"/>')
        out.append(f'<path d="{upper}" fill="{lipd}"/>')
        out.append(f'<path d="{line}" fill="none" stroke="{shade(lip, .45)}" stroke-width=".008" stroke-linecap="round"/>')
        out.append(f'<ellipse cx="0" cy="{f(cy + .07)}" rx=".05" ry=".012" fill="{shade(sk, .6)}" opacity=".35" filter="url(#soft)"/>')
    elif m[0] == 'grin':
        c0 = mw * 1.38; top = y - .012; L, R = (-c0, top - .03), (c0, top - .03)
        open_ = f'M{f(L[0])},{f(L[1])} Q0,{f(top + .006)} {f(R[0])},{f(R[1])} Q{f(c0 * .6)},{f(top + .115)} 0,{f(top + .115)} Q{f(-c0 * .6)},{f(top + .115)} {f(L[0])},{f(L[1])} Z'
        cid, cdef = clip(open_); DEFS[cid] = (cid, cdef)
        out.append(f'<path d="{open_}" fill="#3b1416"/>')
        out.append(f'<g clip-path="url(#{cid})"><rect x="-.2" y="{f(top - .03)}" width=".4" height=".062" fill="#f6f2ea"/>'
                   + ''.join(f'<line x1="{f(x)}" y1="{f(top)}" x2="{f(x)}" y2="{f(top + .03)}" stroke="#ddd5c8" stroke-width=".004"/>' for x in (-.07, -.035, 0, .035, .07))
                   + f'<ellipse cx="0" cy="{f(top + .1)}" rx=".07" ry=".035" fill="#c0605f"/></g>')
        out.append(f'<path d="M{f(L[0])},{f(L[1])} Q0,{f(top + .006)} {f(R[0])},{f(R[1])} Q0,{f(top - .012)} {f(L[0])},{f(L[1])} Z" fill="{lipd}"/>')
        out.append(f'<path d="M{f(L[0] * .9)},{f(top + .045)} Q0,{f(top + .133)} {f(R[0] * .9)},{f(top + .045)} Q0,{f(top + .15)} {f(L[0] * .9)},{f(top + .045)} Z" fill="{lip}"/>')
    elif m[0] == 'fear':
        c0 = mw * 1.05; top = y - .01
        open_ = f'M{f(-c0)},{f(top + .012)} Q0,{f(top - .022)} {f(c0)},{f(top + .012)} Q{f(c0 * .7)},{f(top + .095)} 0,{f(top + .1)} Q{f(-c0 * .7)},{f(top + .095)} {f(-c0)},{f(top + .012)} Z'
        cid, cdef = clip(open_); DEFS[cid] = (cid, cdef)
        out.append(f'<path d="{open_}" fill="#2e1012"/>')
        out.append(f'<g clip-path="url(#{cid})"><rect x="-.2" y="{f(top - .03)}" width=".4" height=".038" fill="#f1ece3"/>'
                   f'<rect x="-.2" y="{f(top + .078)}" width=".4" height=".04" fill="#e9e3d8"/></g>')
        out.append(f'<path d="M{f(-c0)},{f(top + .012)} Q0,{f(top - .022)} {f(c0)},{f(top + .012)} Q0,{f(top - .045)} {f(-c0)},{f(top + .012)} Z" fill="{lipd}"/>')
        out.append(f'<path d="M{f(-c0 * .85)},{f(top + .07)} Q0,{f(top + .108)} {f(c0 * .85)},{f(top + .07)} Q0,{f(top + .13)} {f(-c0 * .85)},{f(top + .07)} Z" fill="{lip}"/>')
    elif m[0] == 'o':
        out.append(f'<ellipse cx="0" cy="{f(y + .02)}" rx=".045" ry=".05" fill="{lipd}"/><ellipse cx="0" cy="{f(y + .022)}" rx=".03" ry=".036" fill="#2e1012"/>')
    return ''.join(out)

def hair(c, layer):
    h = c['hair']; hs = c['hairstyle']; out = []
    hi = mix(h, '#ffffff', .22)
    if hs == 'long' and layer == 'back':
        out.append(f'<path d="M-.42,-7.25 C-.52,-6.95 -.54,-6.45 -.5,-6.08 Q-.38,-6.0 -.2,-6.06 L.2,-6.06 Q.38,-6.0 .5,-6.08 C.54,-6.45 .52,-6.95 .42,-7.25 Z" fill="{lin(h, .7, 1.15)}"/>')
    if hs == 'bun' and layer == 'back':
        out.append(f'<circle cx="0" cy="-7.7" r=".16" fill="{lin(h, .75, 1.2)}"/>'
                   f'<path d="M-.1,-7.75 Q0,-7.84 .1,-7.75 M-.12,-7.68 Q0,-7.78 .12,-7.68" fill="none" stroke="{hi}" stroke-width=".012" opacity=".6"/>')
    if layer == 'back': return ''.join(out)
    if hs == 'curly':
        base = 'M-.365,-7.0 C-.42,-7.45 -.25,-7.64 0,-7.64 C.25,-7.64 .42,-7.45 .365,-7.0 L.345,-7.0 Q.34,-7.2 .3,-7.27 Q.12,-7.35 0,-7.34 Q-.12,-7.35 -.3,-7.27 Q-.34,-7.2 -.345,-7.0 Z'
        cid, cdef = clip(base); DEFS[cid] = (cid, cdef)
        out.append(f'<path d="{base}" fill="{lin(h, .8, 1.25)}"/>')
        for i in range(15):
            a = math.radians(188 - i * 13.3); x, y = .39 * math.cos(a), -7.3 - .33 * math.sin(a)
            out.append(f'<circle cx="{f(x)}" cy="{f(y)}" r=".045" fill="{h}"/>')
        tex = []
        for i in range(70):
            x = -.36 + ((i * 37) % 70) / 70 * .72; y = -7.62 + ((i * 53) % 29) / 29 * .32
            tex.append(f'<path d="M{f(x)},{f(y)} q.012,-.014 .024,0" fill="none" stroke="{hi}" stroke-width=".008" opacity=".45"/>')
        out.append(f'<g clip-path="url(#{cid})">{"".join(tex)}</g>')
        out.append(f'<path d="M-.3,-7.27 Q0,-7.36 .3,-7.27" fill="none" stroke="{shade(c["skin"], .55)}" stroke-width=".03" opacity=".35" filter="url(#soft)"/>')
    if hs == 'long':
        out.append(f'<path d="M-.43,-7.1 C-.45,-7.5 -.22,-7.66 0,-7.66 C.22,-7.66 .45,-7.5 .43,-7.1 Q.3,-7.36 .04,-7.44 L0,-7.5 Q-.12,-7.4 -.26,-7.34 Q-.38,-7.26 -.43,-7.1 Z" fill="{lin(h, .75, 1.3)}"/>')
        for s in (-1, 1):
            out.append(f'<path d="M{f(s * .02)},-7.5 C{f(s * .3)},-7.48 {f(s * .44)},-7.3 {f(s * .44)},-7.0 C{f(s * .45)},-6.7 {f(s * .46)},-6.4 {f(s * .48)},-6.1 '
                       f'Q{f(s * .44)},-6.06 {f(s * .4)},-6.12 C{f(s * .38)},-6.4 {f(s * .37)},-6.75 {f(s * .36)},-7.02 C{f(s * .34)},-7.25 {f(s * .2)},-7.4 {f(s * .02)},-7.43 Z" fill="{lin(h, .75, 1.3)}"/>')
            for k in range(3):
                out.append(f'<path d="M{f(s * (.12 + k * .08))},-7.46 C{f(s * (.32 + k * .03))},-7.3 {f(s * (.4 + k * .02))},-6.9 {f(s * (.44 + k * .02))},-6.3" fill="none" stroke="{hi}" stroke-width=".008" opacity=".35"/>')
    if hs == 'cap':
        g = '#2f6b4f'
        for s in (-1, 1):
            out.append(f'<path d="M{f(s * .34)},-7.28 Q{f(s * .4)},-7.15 {f(s * .37)},-7.02 L{f(s * .35)},-7.06 Q{f(s * .36)},-7.18 {f(s * .3)},-7.26 Z" fill="{h}"/>')
        out.append(f'<path d="M-.41,-7.26 C-.43,-7.62 -.2,-7.74 0,-7.74 C.2,-7.74 .43,-7.62 .41,-7.26 Z" fill="{lin(g, .75, 1.2)}"/>')
        out.append(f'<path d="M0,-7.74 L0,-7.27 M-.2,-7.7 Q-.24,-7.5 -.26,-7.27 M.2,-7.7 Q.24,-7.5 .26,-7.27" fill="none" stroke="{shade(g, .7)}" stroke-width=".008"/>')
        out.append(f'<circle cx="0" cy="-7.74" r=".02" fill="{shade(g, .7)}"/>')
        out.append(f'<ellipse cx="0" cy="-7.2" rx=".36" ry=".045" fill="#000" opacity=".3" filter="url(#soft2)"/>')
        out.append(f'<path d="M-.44,-7.25 Q0,-7.31 .44,-7.25 Q.47,-7.17 .3,-7.14 Q0,-7.18 -.3,-7.14 Q-.47,-7.17 -.44,-7.25 Z" fill="{vlin(shade(g, .85), 1.1, .7)}"/>')
    if hs == 'bun':
        out.append(f'<path d="M-.37,-7.08 C-.41,-7.52 -.2,-7.64 0,-7.64 C.2,-7.64 .41,-7.52 .37,-7.08 Q.32,-7.3 .12,-7.36 Q0,-7.39 -.12,-7.36 Q-.32,-7.3 -.37,-7.08 Z" fill="{lin(h, .75, 1.3)}"/>')
        out.append(''.join(f'<path d="M{f(x)},-7.37 Q{f(x * .6)},-7.58 0,-7.63" fill="none" stroke="{hi}" stroke-width=".008" opacity=".45"/>' for x in (-.3, -.18, .18, .3)))
        out.append(f'<rect x="-.06" y="-7.66" width=".12" height=".035" rx=".015" fill="{c["top"]}"/>')
    if hs == 'part':
        out.append(f'<path d="M-.37,-7.05 C-.41,-7.45 -.26,-7.6 -.02,-7.61 C.24,-7.6 .41,-7.48 .37,-7.05 Q.36,-7.22 .27,-7.34 Q.1,-7.44 -.1,-7.4 L-.16,-7.46 Q-.28,-7.36 -.32,-7.22 Q-.35,-7.15 -.37,-7.05 Z" fill="{lin(h, .78, 1.15)}"/>')
        out.append(''.join(f'<path d="M-.15,-7.47 Q{f(x * .5)},-7.6 {f(x)},-7.44" fill="none" stroke="{shade(h, .8)}" stroke-width=".007" opacity=".6"/>' for x in (.1, .2, .3)))
    return ''.join(out)

def head(c, ex='neutral'):
    e = EXPR[ex]; sk = c['skin']; fp = face_path(c); out = [hair(c, 'back')]
    # ears
    for s in (-1, 1):
        out.append(ear(c, s))
        if c.get('earrings'): out.append(f'<circle cx="{f(s * .37)}" cy="-6.86" r=".016" fill="#e3b448"/>')
    out.append(rim(fp, .5, True)); out.append(f'<path d="{fp}" fill="{lin(sk, .84, 1.06)}"/>')
    cid, cdef = clip(fp); DEFS[cid] = (cid, cdef)
    sh = [f'<ellipse cx="-.42" cy="-7.0" rx=".2" ry=".6" fill="{shade(sk, .6)}" opacity=".3" filter="url(#soft3)"/>',
          f'<ellipse cx=".16" cy="-6.92" rx=".1" ry=".07" fill="{mix(sk, "#e06a5a", .3)}" opacity="{.18 * sum(rgb(sk)) / 640:.3f}" filter="url(#soft2)"/>',
          f'<ellipse cx="-.16" cy="-6.92" rx=".1" ry=".07" fill="{mix(sk, "#e06a5a", .3)}" opacity="{.14 * sum(rgb(sk)) / 640:.3f}" filter="url(#soft2)"/>',
          f'<ellipse cx=".1" cy="-7.3" rx=".14" ry=".08" fill="#fff" opacity=".1" filter="url(#soft2)"/>',
          # cheekbone hollows, temples, jaw underside, chin and nose-bridge light
          f'<ellipse cx="-.29" cy="-6.8" rx=".07" ry=".13" fill="{shade(sk, .6)}" opacity=".14" filter="url(#soft2)" transform="rotate(-18 -.29 -6.8)"/>',
          f'<ellipse cx=".29" cy="-6.8" rx=".06" ry=".12" fill="{shade(sk, .65)}" opacity=".08" filter="url(#soft2)" transform="rotate(18 .29 -6.8)"/>',
          f'<ellipse cx="-.34" cy="-7.15" rx=".06" ry=".1" fill="{shade(sk, .6)}" opacity=".22" filter="url(#soft2)"/>',
          f'<ellipse cx="0" cy="-6.47" rx=".26" ry=".05" fill="{shade(sk, .5)}" opacity=".35" filter="url(#soft2)"/>',
          f'<ellipse cx=".02" cy="-6.56" rx=".05" ry=".025" fill="#fff" opacity=".12" filter="url(#soft)"/>',
          f'<ellipse cx=".22" cy="-6.92" rx=".06" ry=".035" fill="#fff" opacity=".05" filter="url(#soft)"/>',
          f'<path d="M-.012,-6.78 L-.014,-6.72 M.012,-6.78 L.014,-6.72" stroke="{shade(sk, .7)}" stroke-width=".008" opacity=".35"/>']
    if e.get('forehead') or c.get('age'):
        op = .35 if e.get('forehead') else .22
        sh.append(''.join(f'<path d="M-.16,{f(y)} Q0,{f(y - .015)} .16,{f(y)}" fill="none" stroke="{shade(sk, .65)}" stroke-width=".007" opacity="{op}"/>' for y in (-7.2, -7.25)))
    if e.get('crease'):
        sh.append(f'<path d="M-.02,-7.1 L-.015,-7.04 M.02,-7.1 L.015,-7.04" stroke="{shade(sk, .6)}" stroke-width=".008" opacity=".6"/>')
    out.append(f'<g clip-path="url(#{cid})">{"".join(sh)}</g>')
    if c.get('stubble'): out.append(stubble(c))
    for s in (-1, 1): out.append(eye(c, s, e)); out.append(brow(c, s, e))
    out.append(nose(c, e)); out.append(mouth(c, e))
    out.append(hair(c, 'front'))
    if c.get('glasses'):
        for s in (-1, 1): out.append(f'<rect x="{f(s * .155 - .105)}" y="-7.07" width=".21" height=".13" rx=".035" fill="#fff" fill-opacity=".07" stroke="#2a2a30" stroke-width=".014"/>')
        out.append('<path d="M-.05,-7.03 Q0,-7.05 .05,-7.03 M-.26,-7.03 L-.36,-7.0 M.26,-7.03 L.36,-7.0" fill="none" stroke="#2a2a30" stroke-width=".013"/>')
    return ''.join(out)

# ------------------------------------------------------------------ body
RIM = '#ffd6a0'
def rim(d, k=1.0, soft=False):
    """Warm rim light: a copy of the silhouette nudged right, drawn behind the shape (matches the channel's amber rim)."""
    return f'<path d="{d}" transform="translate({.024 * k},-.004)" fill="{RIM}" opacity="{.75 if soft else .9}"{' filter="url(#soft)"' if soft else ''}/>'

# arm poses per character: (elbow, wrist) as functions of the shoulder width S and waist Wa; mode decides the hand
ARM_POSES = {
  'hang':   lambda s, S, Wa: ((s * (S + .05), -4.62), (s * (S - .01), -3.86), 'hand', False),
  'pocket': lambda s, S, Wa: ((s * (S + .1), -4.72), (s * .4, -4.12), 'none', True),
  'hip':    lambda s, S, Wa: ((s * (S + .36), -4.9), (s * (Wa + .08), -4.28), 'fist', True),
  'watch':  lambda s, S, Wa: ((s * (S + .05), -4.62), (s * (S - .01), -3.86), 'hand', False),
}
POSE = {'you': ('hang', 'hang'), 'riley': ('hang', 'hang'), 'dave': ('pocket', 'pocket'), 'dana': ('hang', 'hip'), 'greg': ('watch', 'hang')}
def poly_limb(a, b, ra, rb):
    """A tapered limb from point a to point b with half-widths ra, rb, round ends."""
    dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy); nx, ny = -dy / L, dx / L
    p1 = (a[0] + nx * ra, a[1] + ny * ra); p2 = (b[0] + nx * rb, b[1] + ny * rb); p3 = (b[0] - nx * rb, b[1] - ny * rb); p4 = (a[0] - nx * ra, a[1] - ny * ra)
    return (f'M{f(p1[0])},{f(p1[1])} L{f(p2[0])},{f(p2[1])} L{f(p3[0])},{f(p3[1])} L{f(p4[0])},{f(p4[1])} Z '
            f'M{f(a[0] + ra)},{f(a[1])} a{f(ra)},{f(ra)} 0 1 0 {f(-2 * ra)},0 a{f(ra)},{f(ra)} 0 1 0 {f(2 * ra)},0 Z '
            f'M{f(b[0] + rb)},{f(b[1])} a{f(rb)},{f(rb)} 0 1 0 {f(-2 * rb)},0 a{f(rb)},{f(rb)} 0 1 0 {f(2 * rb)},0 Z')

def hand(c, s, wx, wy, ang=0.0):
    sk = c['skin']
    return f'<g transform="rotate({ang:.2f} {f(wx)} {f(wy)})">' + _hand(c, s, wx, wy) + '</g>'

def _hand(c, s, wx, wy):
    sk = c['skin']
    palm = (f'M{f(wx - .085)},{f(wy)} Q{f(wx - .105)},{f(wy + .18)} {f(wx - .08)},{f(wy + .36)} Q{f(wx - .03)},{f(wy + .45)} {f(wx + .02)},{f(wy + .43)} '
            f'Q{f(wx + .095)},{f(wy + .34)} {f(wx + .1)},{f(wy + .18)} Q{f(wx + .1)},{f(wy + .05)} {f(wx + .08)},{f(wy)} Z')
    tx = wx - s * .07
    thumb = f'M{f(tx)},{f(wy + .06)} Q{f(tx - s * .06)},{f(wy + .17)} {f(tx - s * .03)},{f(wy + .3)} Q{f(tx)},{f(wy + .32)} {f(tx + s * .015)},{f(wy + .24)} Z'
    lines = ''.join(f'<path d="M{f(wx + d)},{f(wy + .3)} L{f(wx + d * 1.05)},{f(wy + .45)}" stroke="{shade(sk, .65)}" stroke-width=".007" opacity=".6"/>' for d in (-.03, .005, .04)).replace('.3)', '.26)').replace('.45)', '.39)')
    return (f'<path d="{palm}" fill="{lin(sk, .8, 1.05)}" stroke="{shade(sk, .7)}" stroke-width=".008"/>{lines}'
            f'<path d="{thumb}" fill="{shade(sk, .95)}" stroke="{shade(sk, .65)}" stroke-width=".008"/>')

def body(c):
    m = c['sex'] == 'm'; S = .92 if m else .78; Wa = .7 if m else .56; Hp = .74 if m else .8
    free = c['id'] != 'greg'
    sk = c['skin']; top = c['top']; out = [f'<ellipse cx="0" cy="0" rx="1.0" ry=".1" fill="#000" opacity=".14" filter="url(#soft2)"/>']
    # legs
    if c['outfit'] == 'dress':
        for s in (-1, 1):
            leg = (f'M{f(s * .1)},-2.4 L{f(s * .38)},-2.4 Q{f(s * .44)},-1.5 {f(s * .3)},-.28 L{f(s * .16)},-.28 Q{f(s * .1)},-1.5 {f(s * .1)},-2.4 Z')
            if s > 0: out.append(rim(leg, .8))
            out.append(f'<path d="{leg}" fill="{lin(sk, .8, 1.05)}"/>')
            out.append(f'<path d="M{f(s * .22)},-1.95 q{f(s * .04)},.04 {f(s * .08)},0" fill="none" stroke="{shade(sk, .7)}" stroke-width=".01" opacity=".6"/>')
    else:
        for s in (-1, 1):
            kx = -.05 if (s > 0 and free) else 0; fx = .07 if (s > 0 and free) else 0
            leg = (f'M{f(s * .02)},-3.95 L{f(s * Hp)},-3.95 Q{f(s * (Hp + .04))},-3.0 {f(s * .52 + kx)},-2.0 L{f(s * .42 + fx)},-.22 L{f(s * .17 + fx)},-.22 L{f(s * .16 + kx)},-2.0 '
                   f'Q{f(s * .1)},-3.1 {f(s * .02)},-3.55 Z')
            if s > 0: out.append(rim(leg, .8))
            out.append(f'<path d="{leg}" fill="{lin(c["legs"], .78, 1.06)}"/>')
            out.append(f'<path d="M{f(s * .3)},-2.1 q{f(s * .06)},.06 {f(s * .14)},.02 M{f(s * .26)},-.5 q{f(s * .06)},.05 {f(s * .12)},.02" fill="none" stroke="{shade(c["legs"], .7)}" stroke-width=".014" opacity=".7"/>')
        out.append(f'<path d="M0,-3.6 L0,-3.95" stroke="{shade(c["legs"], .7)}" stroke-width=".012"/>')
    for s in (-1, 1):
        x1, x2 = (s * .15, s * .44) if c['outfit'] != 'dress' else (s * .12, s * .34)
        if s > 0 and free and c['outfit'] != 'dress': x1, x2 = x1 + .07, x2 + .1
        a, b = min(x1, x2), max(x1, x2)
        out.append(f'<path d="M{f(a)},-.3 L{f(b)},-.3 Q{f(b + .07)},-.06 {f(b + .03)},0 L{f(a - .03)},0 Q{f(a - .07)},-.06 {f(a)},-.3 Z" fill="{vlin(c["shoe"], 1.05, .8)}"/>'
                   f'<rect x="{f(a - .04)}" y="-.05" width="{f(b - a + .08)}" height=".05" rx=".02" fill="{c["sole"]}"/>')
    # neck
    nw = .19 if m else .15
    neck = f'M{-nw},-6.66 L{-nw - .03},-6.12 L{nw + .03},-6.12 L{nw},-6.66 Z'
    out.append(f'<path d="{neck}" fill="{lin(sk, .78, 1.02)}"/>')
    anat = ''.join(f'<path d="M{f(s * (nw - .02))},-6.6 Q{f(s * .08)},-6.38 {f(s * .035)},-6.16" fill="none" stroke="{shade(sk, .65)}" stroke-width=".018" opacity=".2" filter="url(#soft)"/>' for s in (-1, 1))
    if m: anat += f'<ellipse cx="0" cy="-6.36" rx=".028" ry=".04" fill="{shade(sk, 1.06)}" filter="url(#soft)"/>'
    anat += f'<path d="M-.06,-6.18 Q0,-6.2 .06,-6.18" fill="none" stroke="{shade(sk, .6)}" stroke-width=".02" opacity=".25" filter="url(#soft)"/>'
    ncid, ncdef = clip(neck); DEFS[ncid] = (ncid, ncdef)
    out.append(f'<g clip-path="url(#{ncid})">{anat}<ellipse cx="0" cy="-6.55" rx=".22" ry=".1" fill="{shade(sk, .5)}" opacity=".5" filter="url(#soft2)"/></g>')
    # arms: hanging arms go behind the torso; arms that cross in front are drawn after it
    sleeve_full = c['outfit'] in ('hoodie', 'suit', 'blouse')
    arm_col = top if sleeve_full else sk
    front_arms = []
    def arm(s):
        el, wr, mode, front = ARM_POSES[POSE[c['id']][0 if s < 0 else 1]](s, S, Wa)
        sh_ = (s * (S - .1), -5.95); o = []
        up_d = poly_limb(sh_, el, .16, .12); lo_d = poly_limb(el, wr, .12, .085)
        if s > 0: o.append(rim(up_d)); o.append(rim(lo_d))
        o.append(f'<path d="{up_d}" fill="{lin(arm_col, .8, 1.05)}"/>')
        o.append(f'<path d="{lo_d}" fill="{lin(arm_col, .8, 1.05)}"/>')
        if sleeve_full:
            o.append(f'<path d="M{f(el[0] - .1)},{f(el[1] - .05)} q.1,.05 .2,0" fill="none" stroke="{shade(top, .7)}" stroke-width=".014" opacity=".7"/>')
        else:
            sl = poly_limb(sh_, (sh_[0] + (el[0] - sh_[0]) * .5, sh_[1] + (el[1] - sh_[1]) * .5), .19, .165)
            if s > 0: o.append(rim(sl))
            o.append(f'<path d="{sl}" fill="{lin(top, .8, 1.05)}"/>')
        ang = math.degrees(math.atan2(wr[1] - el[1], wr[0] - el[0])) - 90
        if mode == 'hand':
            if sleeve_full: o.append(f'<g transform="rotate({ang:.2f} {f(wr[0])} {f(wr[1])})"><rect x="{f(wr[0] - .1)}" y="{f(wr[1] - .07)}" width=".2" height=".08" rx=".03" fill="{shade(top, .88) if c["outfit"] != "suit" else "#f4f1ea"}"/></g>')
            o.append(hand(c, s, wr[0], wr[1] + .01, ang))
            if POSE[c['id']][0 if s < 0 else 1] == 'watch':
                o.append(f'<g transform="rotate({ang:.2f} {f(wr[0])} {f(wr[1])})"><rect x="{f(wr[0] - .09)}" y="{f(wr[1] - .04)}" width=".18" height=".05" fill="#3a3a40"/><rect x="{f(wr[0] - .05)}" y="{f(wr[1] - .055)}" width=".1" height=".08" rx=".02" fill="#d9d3c2" stroke="#3a3a40" stroke-width=".01"/></g>')
        if mode == 'fist':
            o.append(hand(c, s, wr[0], wr[1] - .02, ang - 20, 'fist'))
        (front_arms if front else out).append(''.join(o))
    for s_ in (-1, 1): arm(s_)
    # torso garment
    hem = {'tee': -3.72, 'hoodie': -3.62, 'suit': -3.52, 'blouse': -3.92, 'dress': -2.35}[c['outfit']]
    if c['outfit'] == 'dress':
        torso = mirror_path([('M', (0, -6.12)), ('Q', (.12, -6.14), (.22, -6.26)), ('Q', (.55, -6.2), (S, -6.06)), ('Q', (S + .06, -5.95), (S - .02, -5.7)),
                             ('L', (S - .08, -5.35)), ('Q', (Wa, -4.8), (Wa, -4.5)), ('L', (.92, -2.35)), ('Q', (.5, -2.3), (0, -2.32))])
    else:
        torso = mirror_path([('M', (0, -6.18)), ('Q', (.12, -6.18), (.2, -6.28)), ('Q', (.55, -6.22), (S, -6.06)), ('Q', (S + .07, -5.95), (S - .02, -5.7)),
                             ('L', (S - .08, -5.3)), ('Q', (Wa - .02, -4.8), (Wa, -4.3)), ('L', (Hp + .02, hem)), ('Q', (.4, hem + .03), (0, hem + .03))])
    out.append(rim(torso)); out.append(f'<path d="{torso}" fill="{lin(top, .8, 1.06)}"/>')
    cid, cdef = clip(torso); DEFS[cid] = (cid, cdef)
    det = [f'<ellipse cx="-.9" cy="-4.8" rx=".35" ry="1.6" fill="{shade(top, .6)}" opacity=".25" filter="url(#soft3)"/>',
           f'<path d="M-.55,-5.25 Q-.4,-5.0 -.48,-4.7 M.55,-5.3 Q.42,-5.05 .5,-4.8" fill="none" stroke="{shade(top, .72)}" stroke-width=".015" opacity=".6"/>']
    o = c['outfit']
    if o == 'tee':
        det.append(f'<path d="M-.2,-6.28 Q0,-6.1 .2,-6.28" fill="none" stroke="{shade(top, .75)}" stroke-width=".04"/>')
    if o == 'hoodie':
        det.append(f'<path d="M-.45,-6.2 Q0,-5.95 .45,-6.2 Q.32,-6.38 0,-6.36 Q-.32,-6.38 -.45,-6.2 Z" fill="{shade(top, .82)}"/>')
        det.append(f'<path d="M-.07,-6.05 L-.08,-5.6 M.07,-6.05 L.08,-5.62" stroke="#f4efe6" stroke-width=".018" stroke-linecap="round"/>')
        det.append(f'<path d="M-.42,-4.5 L.42,-4.5 L.5,-3.85 L-.5,-3.85 Z" fill="{shade(top, .9)}" stroke="{shade(top, .72)}" stroke-width=".012"/>')
        det.append(f'<rect x="-.75" y="{f(hem - .12)}" width="1.5" height=".12" fill="{shade(top, .86)}"/>')
    if o == 'suit':
        det.append('<path d="M-.2,-6.26 L0,-5.4 L.2,-6.26 Z" fill="#f4f1ea"/>')
        det.append('<path d="M-.045,-6.2 L.045,-6.2 L.06,-5.45 L0,-5.32 L-.06,-5.45 Z" fill="#c9412e"/><path d="M-.05,-6.21 L.05,-6.21 L.035,-6.12 L-.035,-6.12 Z" fill="#a8341f"/>')
        det.append(f'<path d="M-.22,-6.27 L-.36,-5.85 L-.25,-5.8 L-.02,-4.75 M.22,-6.27 L.36,-5.85 L.25,-5.8 L.02,-4.75" fill="none" stroke="{shade(top, .55)}" stroke-width=".02"/>')
        det.append(''.join(f'<circle cx=".04" cy="{f(y)}" r=".022" fill="{shade(top, .5)}"/>' for y in (-4.55, -4.15)))
        det.append(f'<path d="M.42,-5.45 L.7,-5.47" stroke="{shade(top, .55)}" stroke-width=".015"/><path d="M.48,-5.47 L.5,-5.36 L.6,-5.37 L.6,-5.47" fill="#f4f1ea"/>')
    if o == 'blouse':
        det.append(f'<path d="M-.2,-6.28 L-.32,-6.0 L-.06,-6.05 L0,-6.18 L.06,-6.05 L.32,-6.0 L.2,-6.28" fill="{shade(top, 1.12)}" stroke="{shade(top, .75)}" stroke-width=".01"/>')
        det.append(''.join(f'<circle cx="0" cy="{f(y)}" r=".016" fill="{shade(top, 1.25)}"/>' for y in (-5.8, -5.3, -4.8, -4.3)))
        det.append(f'<rect x="-.82" y="-4.02" width="1.64" height=".07" fill="#1a191e"/><rect x="-.05" y="-4.03" width=".1" height=".09" rx=".015" fill="#c9a24a"/>')
    if o == 'dress':
        det.append(f'<path d="M-.22,-6.26 L0,-5.85 L.22,-6.26" fill="{lin(sk, .85, 1.0)}"/>')
        det.append(f'<rect x="-.7" y="-4.52" width="1.4" height=".08" fill="{shade(top, .78)}"/>')
        det.append(''.join(f'<path d="M{f(x)},-4.4 Q{f(x * 1.15)},-3.4 {f(x * 1.3)},-2.4" fill="none" stroke="{shade(top, .82)}" stroke-width=".014" opacity=".7"/>' for x in (-.4, -.15, .15, .4)))
    out.append(f'<g clip-path="url(#{cid})">{"".join(det)}</g>')
    out.extend(front_arms)
    if front_arms and o == 'hoodie':   # hands disappear into the pocket
        out.append(f'<path d="M-.42,-4.5 L.42,-4.5 L.5,-3.85 L-.5,-3.85 Z" fill="{lin(shade(top, .92), .85, 1.04)}" stroke="{shade(top, .72)}" stroke-width=".012"/>'
                   f'<path d="M-.42,-4.5 L-.5,-3.85 M.42,-4.5 L.5,-3.85" stroke="{shade(top, .6)}" stroke-width=".025"/>')
    return ''.join(out)

def person(c, x, gy, H, ex='neutral'):
    return f'<g transform="translate({f(x)},{f(gy)}) scale({f(H)})">{body(c)}{head(c, ex)}</g>'

def portrait(c, cx, cy, H, ex):
    """Head-and-shoulders close-up: the same figure, scaled, with the eye line at (cx, cy)."""
    return f'<g transform="translate({f(cx)},{f(cy)}) scale({f(H)}) translate(0,7.0)">{body(c)}{head(c, ex)}</g>'

# ------------------------------------------------------------------ hair & hands, pass 2 (these override the first versions)
def R(seed):
    x = [seed]
    def r():
        x[0] = (x[0] * 1103515245 + 12345) % 2147483648
        return x[0] / 2147483648
    return r

_hair_v1 = hair
def hair(c, layer):
    h = c['hair']; hs = c['hairstyle']; out = []
    sheen = mix(h, '#ffffff', .38); hi = mix(h, '#ffffff', .2)
    if hs == 'curly' and layer == 'front':
        r = R(11)
        base = ('M-.37,-6.98 C-.43,-7.46 -.25,-7.66 0,-7.66 C.25,-7.66 .43,-7.46 .37,-6.98 L.345,-6.98 Q.34,-7.2 .29,-7.28 '
                'Q.2,-7.33 .1,-7.32 Q0,-7.36 -.1,-7.32 Q-.2,-7.33 -.29,-7.28 Q-.34,-7.2 -.345,-6.98 Z')
        bumps = []
        for i in range(30):
            a = math.radians(194 - i * 7.0); rr = .03 + r() * .024
            bumps.append((.385 * math.cos(a) + (r() - .5) * .02, -7.31 - .335 * math.sin(a) + (r() - .5) * .02, rr))
        cid = uid('c')
        DEFS[cid] = (cid, f'<clipPath id="{cid}"><path d="{base}"/>' + ''.join(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(rr)}"/>' for x, y, rr in bumps) + '</clipPath>')
        out.append(f'<path d="{base}" fill="{h}"/>' + ''.join(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(rr)}" fill="{h}"/>' for x, y, rr in bumps))
        out.append(''.join(f'<path d="M{f(x)},{f(-7.3 + (r() - .5) * .02)} a.014,.012 0 1 1 .02,.006" fill="none" stroke="{shade(h, 1.4)}" stroke-width=".006" opacity=".55"/>' for x in [(-.3 + i * .03) for i in range(21)]))
        coils = []
        for i in range(520):
            x = -.43 + r() * .86; y = -7.71 + r() * .48
            lit = max(0., (x + .05) * 1.1 + (-7.42 - y) * 1.6)
            col = mix(h, '#8a6a58', min(.75, .08 + lit * .55 + r() * .18)); rr = .011 + r() * .011
            coils.append(f'<path d="M{f(x - rr)},{f(y)} a{f(rr)},{f(rr * .9)} 0 1 1 {f(rr * 1.6)},{f(rr * .4)}" fill="none" stroke="{col}" stroke-width=".0075" opacity=".85"/>')
        out.append(f'<g clip-path="url(#{cid})">{"".join(coils)}'
                   f'<ellipse cx="-.3" cy="-7.35" rx=".18" ry=".3" fill="#000" opacity=".25" filter="url(#soft3)"/></g>')
        out.append(f'<path d="M-.28,-7.28 Q0,-7.37 .28,-7.28" fill="none" stroke="{shade(c["skin"], .5)}" stroke-width=".03" opacity=".3" filter="url(#soft)"/>')
        return ''.join(out)
    if hs == 'long':
        r = R(5)
        dark = shade(h, .8)
        if layer == 'back':
            locks = ' '.join(f'L{f(x)},{f(y)}' for x, y in ((-.46, -5.96), (-.4, -6.04), (-.33, -5.92), (-.25, -6.05), (.25, -6.05), (.33, -5.92), (.4, -6.04), (.46, -5.96)))
            d = f'M-.42,-7.25 C-.53,-6.95 -.56,-6.45 -.52,-6.02 {locks} L.52,-6.02 C.56,-6.45 .53,-6.95 .42,-7.25 Z'
            out.append(f'<path d="{d}" fill="{lin(dark, .75, 1.2)}"/>')
            bcid, bcdef = clip(d); DEFS[bcid] = (bcid, bcdef)
            out.append(f'<g clip-path="url(#{bcid})">' + ''.join(f'<path d="M{f(x * .8)},-7.2 Q{f(x * 1.05)},-6.6 {f(x)},-5.95" fill="none" stroke="{hi if r() < .6 else sheen}" stroke-width=".005" opacity="{.08 + r() * .18:.2f}"/>' for x in [(-.52 + i * .035) for i in range(30)]) + '</g>')
            return ''.join(out)
        dome = 'M-.43,-7.08 C-.46,-7.5 -.22,-7.67 0,-7.67 C.22,-7.67 .46,-7.5 .43,-7.08 Q.3,-7.36 .05,-7.44 L0,-7.5 L-.05,-7.44 Q-.3,-7.36 -.43,-7.08 Z'
        out.append(f'<path d="{dome}" fill="{lin(h, .8, 1.3)}"/>')
        for s in (-1, 1):
            inner = [(s * .02, -7.45), (s * .3, -7.36), (s * .355, -6.8), (s * .4, -6.1)]
            outer = [(s * .03, -7.52), (s * .45, -7.32), (s * .46, -6.7), (s * .5, -6.06)]
            tips = ' '.join(f'L{f(s * x)},{f(y)}' for x, y in ((.5, -6.06), (.47, -6.0), (.45, -6.08), (.42, -6.01), (.4, -6.1)))
            panel = (f'M{f(outer[0][0])},{f(outer[0][1])} C{f(outer[1][0])},{f(outer[1][1])} {f(outer[2][0])},{f(outer[2][1])} {f(outer[3][0])},{f(outer[3][1])} {tips} '
                     f'C{f(inner[2][0])},{f(inner[2][1])} {f(inner[1][0])},{f(inner[1][1])} {f(inner[0][0])},{f(inner[0][1])} Z')
            cid, cdef = clip(panel); DEFS[cid] = (cid, cdef)
            out.append(f'<path d="{panel}" fill="{lin(h, .8, 1.3)}"/>')
            st = []
            for k in range(26):
                t = k / 25; p = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for a, b in zip(inner, outer)]
                col = sheen if r() < .3 else hi
                st.append(f'<path d="M{f(p[0][0])},{f(p[0][1])} C{f(p[1][0])},{f(p[1][1])} {f(p[2][0])},{f(p[2][1])} {f(p[3][0])},{f(p[3][1] + .02)}" fill="none" stroke="{col}" stroke-width="{.003 + r() * .004:.4f}" opacity="{.08 + r() * .2:.2f}"/>')
            st.append(f'<path d="M{f(s * .06)},-7.44 Q{f(s * .3)},-7.36 {f(s * .41)},-7.12" fill="none" stroke="{sheen}" stroke-width=".07" opacity=".45" filter="url(#soft2)"/>')
            for t, tone, op in ((.15, .6, .5), (.45, 1.6, .22), (.7, .55, .45), (.9, 1.8, .18)):
                p = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for a, b in zip(inner, outer)]
                st.append(f'<path d="M{f(p[0][0])},{f(p[0][1])} C{f(p[1][0])},{f(p[1][1])} {f(p[2][0])},{f(p[2][1])} {f(p[3][0])},{f(p[3][1])}" fill="none" stroke="{shade(h, tone)}" stroke-width=".03" opacity="{op}" filter="url(#soft)"/>')
            st.append(f'<path d="M{f(s * .37)},-6.9 L{f(s * .44)},-6.5" stroke="{sheen}" stroke-width=".05" opacity=".08" filter="url(#soft2)"/>')
            out.append(f'<g clip-path="url(#{cid})">{"".join(st)}</g>')
        out.append(f'<path d="M0,-7.5 L0,-7.66" stroke="{shade(c["skin"], .75)}" stroke-width=".012" opacity=".8"/>')
        return ''.join(out)
    if hs == 'bun' and layer == 'front':
        cap = 'M-.37,-7.08 C-.41,-7.52 -.2,-7.64 0,-7.64 C.2,-7.64 .41,-7.52 .37,-7.08 Q.32,-7.3 .12,-7.36 Q0,-7.39 -.12,-7.36 Q-.32,-7.3 -.37,-7.08 Z'
        cid, cdef = clip(cap); DEFS[cid] = (cid, cdef)
        out.append(f'<path d="{cap}" fill="{lin(h, .78, 1.3)}"/>')
        r = R(3)
        st = ''.join(f'<path d="M{f(x)},{f(-7.36 + abs(x) * .7)} Q{f(x * .55)},-7.58 {f(x * .1)},-7.66" fill="none" stroke="{sheen if r() < .3 else hi}" stroke-width=".005" opacity="{.2 + r() * .3:.2f}"/>'
                     for x in [(-.36 + i * .024) for i in range(31)])
        out.append(f'<g clip-path="url(#{cid})">{st}<path d="M-.22,-7.56 Q.05,-7.64 .3,-7.5" fill="none" stroke="{sheen}" stroke-width=".05" opacity=".35" filter="url(#soft2)"/></g>')
        out.append(f'<rect x="-.065" y="-7.665" width=".13" height=".035" rx=".015" fill="{shade(c["top"], .85)}"/>')
        return ''.join(out)
    if hs == 'bun' and layer == 'back':
        out.append(f'<circle cx="0" cy="-7.72" r=".165" fill="{lin(h, .75, 1.25)}"/>')
        out.append(''.join(f'<path d="M{f(-.12 + i * .02)},{f(-7.72 + i * .012)} A{f(.12 - i * .015)},{f(.08 - i * .008)} 0 0 1 {f(.12 - i * .02)},{f(-7.74 + i * .01)}" fill="none" stroke="{sheen if i % 2 else hi}" stroke-width=".008" opacity=".45"/>' for i in range(6)))
        return ''.join(out)
    if hs == 'part' and layer == 'front':
        cap = 'M-.37,-7.05 C-.41,-7.45 -.26,-7.6 -.02,-7.61 C.24,-7.6 .41,-7.48 .37,-7.05 Q.36,-7.22 .27,-7.34 Q.1,-7.44 -.1,-7.4 L-.16,-7.46 Q-.28,-7.36 -.32,-7.22 Q-.35,-7.15 -.37,-7.05 Z'
        cid, cdef = clip(cap); DEFS[cid] = (cid, cdef)
        out.append(f'<path d="{cap}" fill="{lin(h, .75, 1.15)}"/>')
        r = R(9)
        st = ''.join(f'<path d="M-.16,{f(-7.47 + k * .012)} Q{f(.05 + k * .01)},{f(-7.62 + k * .02)} {f(.3 + k * .006)},{f(-7.42 + k * .03)}" fill="none" stroke="{shade(h, .7) if r() < .5 else mix(h, "#ffffff", .3)}" stroke-width=".005" opacity=".55"/>' for k in range(14))
        st += ''.join(f'<path d="M-.17,{f(-7.45 + k * .02)} Q{f(-.3)},{f(-7.4 + k * .02)} -.36,{f(-7.12 + k * .01)}" fill="none" stroke="{shade(h, .7)}" stroke-width=".005" opacity=".5"/>' for k in range(6))
        out.append(f'<g clip-path="url(#{cid})">{st}</g>')
        return ''.join(out)
    return _hair_v1(c, layer)

# ---- hands: one silhouette. Every part's outline goes down first, then every fill on top, so the
# fingers grow out of the palm with no seams; creases and nails go on last.
class _H:
    def __init__(self, sk): self.sk = sk; self.lines = []; self.fills = []; self.top = []
    def finger(self, d, w, col):
        self.lines.append(f'<path d="{d}" fill="none" stroke="{shade(self.sk, .58)}" stroke-width="{w + .009:.4f}" stroke-linecap="round"/>')
        self.fills.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w:.4f}" stroke-linecap="round"/>')
    def shape(self, d, col):
        self.lines.append(f'<path d="{d}" fill="none" stroke="{shade(self.sk, .58)}" stroke-width=".009" stroke-linejoin="round"/>')
        self.fills.append(f'<path d="{d}" fill="{col}"/>')
    def sep(self):  # parts drawn after this point overlap (and are outlined over) the earlier ones
        self.top.append(''.join(self.lines) + ''.join(self.fills)); self.lines, self.fills = [], []
    def nail(self, x, y, rx, ry, rot):
        self.fills.append(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" transform="rotate({rot} {x} {y})" fill="{mix(self.sk, "#ffe8de", .5)}" stroke="{shade(self.sk, .7)}" stroke-width=".003"/>')
    def crease(self, d, op=.7):
        self.fills.append(f'<path d="{d}" fill="none" stroke="{shade(self.sk, .55)}" stroke-width=".004" stroke-linecap="round" opacity="{op}"/>')
    def done(self): self.sep(); return ''.join(self.top)

def hand_side(c, pose='relaxed'):
    """Thumb-side view. Local frame: wrist at the origin, the hand hangs along +y, the palm faces +x."""
    sk = c['skin']; lit = lin(sk, .88, 1.08); H = _H(sk)
    palm = 'M-.05,0 Q-.062,.16 -.048,.3 Q-.02,.345 .035,.335 Q.075,.27 .078,.15 Q.075,.05 .05,0 Z'
    if pose == 'relaxed':
        # the far fingers fan out a little behind the index and curl more
        H.finger('M.025,.285 Q.06,.37 .09,.425', .035, shade(sk, .72))
        H.finger('M.015,.305 Q.05,.43 .083,.5', .04, shade(sk, .78))
        H.finger('M.005,.315 Q.03,.47 .062,.548', .044, shade(sk, .86))
        H.sep()
        H.shape(palm, lit)
        H.finger('M-.024,.3 C-.032,.4 -.02,.49 .014,.552', .047, lit)
        H.nail('.002', '.535', '.011', '.02', '-38')
        H.crease('M-.052,.405 q.01,.006 .016,-.002'); H.crease('M-.038,.488 q.008,.006 .014,-.002')
        H.crease('M-.036,.07 Q-.042,.17 -.032,.27', .3); H.crease('M-.02,.08 Q-.022,.17 -.012,.27', .22)
        H.fills.append('<ellipse cx="-.038" cy=".3" rx=".018" ry=".012" fill="#fff" opacity=".18"/>')
        H.sep()
        # thumb: short, angled in toward the index, its base is the thenar bulge of the palm
        H.finger('M.055,.12 Q.085,.2 .05,.29', .052, lin(sk, .92, 1.1))
        H.nail('.055', '.272', '.013', '.02', '-28'); H.crease('M.05,.21 q.016,0 .026,-.008')
    else:
        # compact fist from the thumb side: back of hand, curled fingers underneath, the thumb wrapped across the front
        fist = 'M-.05,0 Q-.064,.12 -.056,.21 Q-.05,.278 .0,.283 Q.056,.288 .077,.24 Q.09,.19 .074,.13 Q.062,.05 .05,0 Z'
        if pose == 'point':
            H.finger('M-.038,.19 L-.03,.45', .046, lit)
        H.shape(fist, lit)
        if pose == 'point':
            H.nail('-.04', '.43', '.009', '.021', '-2'); H.crease('M-.056,.3 q.01,.005 .016,-.002'); H.crease('M-.052,.37 q.01,.005 .016,-.002')
        H.crease('M-.05,.215 Q0,.258 .052,.242', .8); H.crease('M.052,.242 Q.074,.205 .07,.16', .7)
        H.crease('M-.03,.255 Q.01,.27 .04,.262', .45)
        H.fills.append('<ellipse cx="-.046" cy=".2" rx=".018" ry=".014" fill="#fff" opacity=".22"/>')
        H.sep()
        H.finger('M.052,.075 Q.102,.13 .068,.198', .05, lin(sk, .92, 1.1))
        H.nail('.075', '.188', '.012', '.019', '35'); H.crease('M.075,.12 q.012,.004 .02,-.004', .6)
    return H.done()

def hand_open(c):
    """Open palm facing the camera, fingers up (a wave). Wrist at the origin, the hand points along -y."""
    sk = c['skin']; pal = mix(sk, '#f3c9b5', .35); H = _H(sk); col = lin(pal, .9, 1.05)
    H.shape('M-.095,0 Q-.128,-.15 -.105,-.27 Q0,-.3 .105,-.27 Q.135,-.14 .088,0 Z', lin(pal, .88, 1.05))
    H.finger('M.07,-.08 Q.15,-.12 .17,-.2', .054, col)
    tips = []
    for x, a, L, w in ((-.076, -9, .16, .042), (-.027, -3, .205, .046), (.024, 2, .22, .048), (.074, 8, .2, .046)):
        tx = x + math.sin(math.radians(a)) * L; ty = -.25 - math.cos(math.radians(a)) * L
        H.finger(f'M{f(x)},-.22 Q{f(x + (tx - x) * .5)},{f(-.25 - L * .55)} {f(tx)},{f(ty)}', w, col); tips.append((x, tx, ty, L, w))
    for x, tx, ty, L, w in tips:
        for k in (.42, .72): H.crease(f'M{f(x + (tx - x) * k - w * .3)},{f(-.25 - L * k)} l{f(w * .6)},0', .5)
    for x in (-.05, .0, .05): H.crease(f'M{f(x)},-.27 l0,.03', .45)
    H.crease('M-.09,-.19 Q0,-.16 .08,-.21', .5); H.crease('M-.08,-.13 Q0,-.1 .06,-.06', .45); H.crease('M.05,-.03 Q-.01,-.12 .035,-.25', .4)
    return H.done()

def hand(c, s, wx, wy, ang=0.0, pose='relaxed'):
    return f'<g transform="translate({f(wx)},{f(wy)}) rotate({ang:.2f}) scale({-s},1)">{hand_side(c, pose)}</g>'

# ------------------------------------------------------------------ face, pass 3 (overrides)
def _qpt(p0, p1, p2, t):
    return ((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1])

def brow(c, s, e):
    """Brows built from individual hairs over a soft base: hairs point up at the inner end and sweep out along the tail."""
    di, dp, do = e.get('brow_r', e['brow']) if s > 0 else e['brow']
    by = -7.088; col = c['hair'] if c['hairstyle'] != 'part' else shade(c['hair'], .65)
    if c['hairstyle'] == 'cap': col = shade(c['hair'], .9)
    th = .03 if c['sex'] == 'm' else .022
    ix = s * (.06 - (.008 if e.get('squeeze') else 0))
    p = [(ix, by + di), (s * .17, by - .022 + dp), (s * .275, by + .012 + do)]
    top = f'M{f(p[0][0])},{f(p[0][1] - th * .5)} Q{f(p[1][0])},{f(p[1][1] - th * .7)} {f(p[2][0])},{f(p[2][1])}'
    bot = f'Q{f(p[1][0])},{f(p[1][1] + th * .55)} {f(p[0][0])},{f(p[0][1] + th * .5)} Z'
    o = [f'<path d="{top} {bot}" fill="{col}" opacity=".72" filter="url(#soft)"/>']
    r = R(21 if s < 0 else 22)
    for k in range(34):
        t = k / 33; x, y = _qpt(p[0], p[1], p[2], t); w = th * (1 - t * .65)
        y += (r() - .5) * w * .9
        ang = math.radians(-38 + t * 32 + (r() - .5) * 14)   # up at the inner end, flatter towards the tail
        L = .017 * (1 - t * .3)
        dx, dy = s * math.cos(ang) * L, math.sin(ang) * L * .7
        o.append(f'<path d="M{f(x - dx * .4)},{f(y - dy * .4)} l{f(dx)},{f(dy)}" stroke="{col}" stroke-width=".0055" stroke-linecap="round" opacity="{.55 + r() * .4:.2f}"/>')
    return ''.join(o)

def nose(c, e):
    w = c['nose']; sk = c['skin']; y = -6.81; dk = shade(sk, .55); o = []
    # bridge: shadow plane on the left, a thin highlight ridge on the right
    o.append(f'<path d="M-.045,-7.02 Q-.058,-6.93 -.07,-6.85" fill="none" stroke="{dk}" stroke-width=".035" opacity=".22" filter="url(#soft2)"/>')
    o.append(f'<path d="M.016,-6.99 Q.02,-6.92 .016,-6.86" fill="none" stroke="#fff" stroke-width=".014" opacity=".14" filter="url(#soft)"/>')
    # cast shadow under the nose onto the upper lip (light from the upper right)
    o.append(f'<ellipse cx="-.012" cy="{f(y + .03)}" rx="{f(w * .95)}" ry=".02" fill="{dk}" opacity=".38" filter="url(#soft2)"/>')
    # alae (nostril wings) as soft forms with an alar crease
    for s in (-1, 1):
        o.append(f'<ellipse cx="{f(s * w * .78)}" cy="{f(y - .006)}" rx="{f(w * .34)}" ry=".028" fill="{shade(sk, .9 if s < 0 else 1.02)}" filter="url(#soft)"/>')
        o.append(f'<path d="M{f(s * (w * .62))},{f(y - .038)} Q{f(s * (w + .016))},{f(y - .03)} {f(s * (w * .96))},{f(y + .004)} " '
                 f'fill="none" stroke="{shade(sk, .55 if s < 0 else .62)}" stroke-width=".008" stroke-linecap="round" opacity=".45" filter="url(#soft)"/>')
        o.append(f'<path d="M{f(s * w * .2)},{f(y + .006)} Q{f(s * w * .42)},{f(y - .006)} {f(s * w * .58)},{f(y + .008)} Q{f(s * w * .4)},{f(y + .012)} {f(s * w * .2)},{f(y + .006)} Z" fill="{shade(sk, .35)}" opacity=".75"/>')
    # tip: a ball of light with a soft shadow under it (the columella)
    o.append(f'<ellipse cx=".004" cy="{f(y - .02)}" rx=".034" ry=".026" fill="{shade(sk, 1.05)}" filter="url(#soft)"/>')
    o.append(f'<ellipse cx=".012" cy="{f(y - .026)}" rx=".012" ry=".009" fill="#fff" opacity=".35" filter="url(#soft)"/>')
    o.append(f'<path d="M-.018,{f(y + .006)} Q0,{f(y + .016)} .018,{f(y + .006)}" fill="none" stroke="{shade(sk, .5)}" stroke-width=".007" opacity=".6"/>')
    return ''.join(o)

_mouth_v1 = mouth
def mouth(c, e):
    m = e['mouth']
    if m[0] != 'closed': return _mouth_v1(c, e)
    sk = c['skin']; lip = mix(shade(sk, .84), '#b4535a', .4 if c['sex'] == 'f' else .24); lipd = shade(lip, .8)
    y = -6.675; mw = .1 if c['sex'] == 'f' else .108; t = e.get('thin', 1) * c['lips']; o = []
    cl, cr = m[1], m[2]; L = (-mw, y + cl); Rr = (mw, y + cr); cy = y + (cl + cr) * .25
    if e.get('smirkfold'):
        o.append(f'<path d="M.095,-6.79 Q.16,-6.73 .135,-6.66" fill="none" stroke="{shade(sk, .6)}" stroke-width=".01" opacity=".5" filter="url(#soft)"/>')
    if c.get('age'):
        for s in (-1, 1): o.append(f'<path d="M{f(s * .088)},-6.79 Q{f(s * .15)},-6.72 {f(s * .14)},-6.62" fill="none" stroke="{shade(sk, .62)}" stroke-width=".01" opacity=".25" filter="url(#soft)"/>')
    # philtrum: two soft ridges, lit on the right
    o.append(f'<path d="M-.022,-6.775 L-.028,{f(cy - .03 * t)}" stroke="{shade(sk, .7)}" stroke-width=".01" opacity=".3" filter="url(#soft)"/>')
    o.append(f'<path d="M.022,-6.775 L.028,{f(cy - .03 * t)}" stroke="#fff" stroke-width=".01" opacity=".12" filter="url(#soft)"/>')
    # upper lip with a cupid's bow, the mouth line dipping at the centre (the tubercle)
    line = f'M{f(L[0])},{f(L[1])} C{f(-mw * .5)},{f(cy - .002)} {f(-.03)},{f(cy + .006)} 0,{f(cy + .007)} C{f(.03)},{f(cy + .006)} {f(mw * .5)},{f(cy - .002)} {f(Rr[0])},{f(Rr[1])}'
    upper = (line + f' C{f(mw * .55)},{f(cy - .02 * t)} {f(.045)},{f(cy - .034 * t)} {f(.024)},{f(cy - .034 * t)} Q0,{f(cy - .024 * t)} {f(-.024)},{f(cy - .034 * t)} '
             f'C{f(-.045)},{f(cy - .034 * t)} {f(-mw * .55)},{f(cy - .02 * t)} {f(L[0])},{f(L[1])} Z')
    lower = (f'M{f(L[0] * .9)},{f(L[1] + .002)} C{f(-mw * .5)},{f(cy + .006)} {f(mw * .5)},{f(cy + .006)} {f(Rr[0] * .9)},{f(Rr[1] + .002)} '
             f'C{f(mw * .6)},{f(cy + .05 * t)} {f(-mw * .6)},{f(cy + .05 * t)} {f(L[0] * .9)},{f(L[1] + .002)} Z')
    o.append(f'<ellipse cx="-.01" cy="{f(cy + .062 * t)}" rx="{f(mw * .55)}" ry=".016" fill="{shade(sk, .55)}" opacity=".35" filter="url(#soft2)"/>')
    o.append(f'<path d="{lower}" fill="{vlin(lip, 1.06, .86)}"/>')
    o.append(f'<ellipse cx=".022" cy="{f(cy + .024 * t)}" rx="{f(mw * .3)}" ry="{f(.009 * t)}" fill="#fff" opacity=".28" filter="url(#soft)"/>')
    o.append(f'<path d="{upper}" fill="{vlin(lipd, .95, 1.05)}"/>')
    o.append(f'<path d="M-.024,{f(cy - .034 * t)} Q0,{f(cy - .024 * t)} .024,{f(cy - .034 * t)}" fill="none" stroke="#fff" stroke-width=".005" opacity=".22"/>')
    o.append(f'<path d="{line}" fill="none" stroke="{shade(lip, .4)}" stroke-width=".008" stroke-linecap="round"/>')
    for x, yy in (L, Rr): o.append(f'<circle cx="{f(x)}" cy="{f(yy)}" r=".008" fill="{shade(sk, .45)}" opacity=".5" filter="url(#soft)"/>')
    return ''.join(o)

def ear(c, s):
    sk = c['skin']; base = shade(sk, .9 if s < 0 else 1.0); x = s * .37
    return (f'<path d="M{f(x - s * .01)},-7.05 Q{f(x + s * .07)},-7.07 {f(x + s * .06)},-6.95 Q{f(x + s * .055)},-6.86 {f(x + s * .02)},-6.83 Q{f(x - s * .005)},-6.84 {f(x - s * .01)},-6.88 Z" fill="{base}"/>'
            f'<path d="M{f(x)},-7.03 Q{f(x + s * .06)},-7.05 {f(x + s * .05)},-6.95 Q{f(x + s * .045)},-6.89 {f(x + s * .02)},-6.86" fill="none" stroke="{shade(sk, .62)}" stroke-width=".008"/>'
            f'<ellipse cx="{f(x + s * .022)}" cy="-6.95" rx=".018" ry=".04" fill="{shade(sk, .6)}" opacity=".5" filter="url(#soft)"/>'
            f'<path d="M{f(x + s * .055)},-7.01 Q{f(x + s * .066)},-6.95 {f(x + s * .05)},-6.9" fill="none" stroke="{shade(sk, 1.15)}" stroke-width=".006" opacity=".6"/>')

def stubble(c):
    """Fine short hairs over a soft shadow, densest on the chin and upper lip, fading up the cheeks."""
    h = c['hair']; jw = c['jaw']; r = R(31); o = []
    area = mirror_path([('M', (0, -6.745)), ('Q', (.07, -6.752), (.12, -6.72)), ('L', (.2, -6.76)), ('C', (.29, -6.82), (jw + .04, -6.79), (jw, -6.68)),
                        ('C', (jw - .05, -6.6), (.17, -6.53), (.1, -6.515)), ('Q', (.05, -6.497), (0, -6.497))])
    cid, cdef = clip(area); DEFS[cid] = (cid, cdef)
    o.append(f'<path d="{area}" fill="{shade(h, .75)}" opacity=".2" filter="url(#soft2)"/>')
    hairs = []
    for i in range(700):
        x = -.34 + r() * .68; y = -6.82 + r() * .33
        a = math.radians(70 + (r() - .5) * 50) * (1 if x < 0 else -1)
        hairs.append(f'<path d="M{f(x)},{f(y)} l{f(math.cos(a) * .008)},{f(abs(math.sin(a)) * .008)}" stroke="{shade(h, .55 + r() * .3)}" stroke-width=".0035" opacity="{.35 + r() * .35:.2f}"/>')
    o.append(f'<g clip-path="url(#{cid})">{"".join(hairs)}</g>')
    return ''.join(o)

# ------------------------------------------------------------------ hair & hands sheet
def detail_sheet():
    W, Hh = 1600, 900; s = [f'<rect width="{W}" height="{Hh}" fill="#f6f1e7"/>']
    s.append(T(40, 62, 'HAIR & HANDS — DETAIL PASS', 38, 900, ls=1))
    s.append(T(40, 94, 'Coils, strands and sheen that follow the light. Hands drawn as one silhouette with fingers, nails, knuckle creases and palm lines.', 18, 500, '#4a4640'))
    for i, c in enumerate(CAST):
        x = 40 + i * 308
        s.append(box(x, 116, 292, 380, portrait(c, x + 146, 290, 205, 'neutral'), '#e9eef3', c['name']))
    s.append(T(40, 532, 'HANDS', 15, 900, '#8a8170', ls=2))
    studies = [(CAST[0], 'relaxed', 'RELAXED'), (CAST[2], 'relaxed', 'RELAXED · LIGHT SKIN'), (CAST[3], 'fist', 'FIST'), (CAST[4], 'point', 'POINT'), (CAST[1], 'open', 'OPEN · WAVE')]
    for i, (c, pose, label) in enumerate(studies):
        x = 40 + i * 308
        if pose == 'open': g = f'<g transform="translate({x + 140},{850}) scale(560)">{hand_open(c)}</g>'
        elif pose == 'point': g = f'<g transform="translate({x + 40},{690}) scale(470) rotate(-90)">{hand_side(c, pose)}</g>'
        else: g = f'<g transform="translate({x + 140},{610 if pose == "fist" else 560}) scale({600 if pose == "fist" else 470})">{hand_side(c, pose)}</g>'
        s.append(box(x, 546, 292, 320, g, '#ffffff', label))
    defs = STATIC_DEFS + ''.join(v[1] for v in DEFS.values())
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{Hh}" viewBox="0 0 {W} {Hh}"><defs>{defs}</defs>{"".join(s)}</svg>'


# ------------------------------------------------------------------ sheet
FONT = "font-family:'Inter Display','Inter',sans-serif"
def T(x, y, s, size, w=800, col='#1b1b22', anchor='start', ls=0):
    return f'<text x="{x}" y="{y}" style="{FONT};font-size:{size}px;font-weight:{w};letter-spacing:{ls}px" fill="{col}" text-anchor="{anchor}">{s}</text>'

def box(x, y, w, h, inner, bg='#ffffff', label=None):
    i = uid('b')
    s = f'<clipPath id="{i}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14"/></clipPath><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{bg}" stroke="#ded5c4"/>'
    s += f'<g clip-path="url(#{i})">{inner}</g>'
    if label: s += T(x + 14, y + 24, label, 13, 900, '#8a8170', 'start', 2)
    return s

def sheet():
    W, Hh = 1600, 900; s = [f'<rect width="{W}" height="{Hh}" fill="#f6f1e7"/>']
    s.append(T(40, 62, 'IFFINGO CAST — REALISTIC', 38, 900, ls=1))
    s.append(T(40, 94, 'Real proportions (7.5 heads), shaded skin, irises and lids, noses, lips and hair. All drawn in code, so the cast stays identical in every shot.', 18, 500, '#4a4640'))
    gy = 560; H = 56
    s.append(f'<line x1="40" y1="{gy}" x2="980" y2="{gy}" stroke="#cfc4b0" stroke-width="3"/>')
    for i, c in enumerate(CAST):
        x = 125 + i * 185
        s.append(person(c, x, gy, H, 'neutral'))
        s.append(T(x, gy + 34, c['name'], 20, 900, anchor='middle', ls=2)); s.append(T(x, gy + 56, c['role'], 14, 500, '#6b655b', 'middle'))
    # headshots
    s.append(T(40, 652, 'HEADSHOTS', 15, 900, '#8a8170', ls=2))
    hs_ex = {'you': 'neutral', 'riley': 'joy', 'dave': 'joy', 'dana': 'smirk', 'greg': 'angry'}
    for i, c in enumerate(CAST):
        x = 40 + i * 190
        s.append(box(x, 664, 176, 206, portrait(c, x + 88, 750, 118, hs_ex[c['id']]), '#e9eef3'))
    # expressions
    s.append(T(1020, 140, 'EXPRESSIONS — YOU', 15, 900, '#8a8170', ls=2))
    for i, ex in enumerate(['neutral', 'joy', 'afraid', 'angry', 'sad', 'smirk']):
        col, row = i % 2, i // 2; x = 1020 + col * 285; y = 156 + row * 240
        s.append(box(x, y, 270, 228, portrait(CAST[0], x + 135, y + 122, 128, ex), '#ffffff', ex.upper()))
    defs = STATIC_DEFS + ''.join(v[1] for v in DEFS.values())
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{Hh}" viewBox="0 0 {W} {Hh}"><defs>{defs}</defs>{"".join(s)}</svg>'

if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    (OUT / 'human_sheet.svg').write_text(sheet())
    DEFS.clear(); (OUT / 'detail_sheet.svg').write_text(detail_sheet()); print('wrote out/human_sheet.svg, out/detail_sheet.svg')
