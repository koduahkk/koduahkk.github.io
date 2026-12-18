#!/usr/bin/env python3
"""Export the realistic human cast as layered cutout sprites for engine/human2d.js.

Every character in a project's scenes/cast.js becomes a set of WebP sprites (head per expression, with
blink and talk variants; back hair; torso; pelvis; thigh; shin; shoe; upper arm; forearm; four hands) plus
build/humans/manifest.json with each sprite's pivot. The drawing code is character-design/build_human.py,
so the engine shows the same faces as the design sheets.

  python3 tools/build_humans.py --project projects/<slug> [--only you,riley] [--jobs 4]

Cast entries are mapped automatically (top -> outfit, head -> hairstyle, skin and hair from a palette by
name). Add `human: { skin, hair, iris, sex, age, stubble, legs, shoe }` to a cast entry to override.
Output goes in the project's build/ folder (not committed): re-run after changing cast.js.
"""
import argparse, json, math, os, pathlib, subprocess, sys, zlib
from concurrent.futures import ThreadPoolExecutor

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT.parent / 'character-design'))
import build_human as bh  # noqa: E402
from build_human import f, shade, mix, lin, vlin, clip, poly_limb, mirror_path, DEFS, STATIC_DEFS  # noqa: E402

LG = 560          # pixels per head-unit for close-ups; the small set is a quarter of that
SM_DIV = 4

# ------------------------------------------------------------------ expressions
X = bh.EXPR
X['smile'] = dict(brow=(-.008, -.012, 0), up=.88, lo=.7, mouth=('closed', -.02, -.02), folds=True)
X['worried'] = dict(brow=(-.042, -.012, .014), up=1.08, lo=1.0, mouth=('closed', .01, .01), forehead=True, squeeze=.006)
EXPRS = ['neutral', 'joy', 'smile', 'afraid', 'angry', 'sad', 'smirk', 'surprised', 'worried']

# ------------------------------------------------------------------ extra drawing (overrides)
bh.rim = lambda d, k=1.0, soft=False: ''          # the engine draws the rim light, from the scene's key light
_mouth = bh.mouth
def mouth(c, e):
    if e['mouth'][0] == 'talk':
        base = 'grin' if e.get('_joy') else 'fear'
        return f'<g transform="translate(0,-6.685) scale(.92,{.72 if base == "grin" else .62}) translate(0,6.685)">{_mouth(c, {**e, "mouth": (base,)})}</g>'
    return _mouth(c, e)
bh.mouth = mouth

_hair = bh.hair
def hair(c, layer):
    hs = c['hairstyle']; h = c['hair']
    if hs in ('cap', 'beanie', 'fedora') and layer == 'back': return ''
    if hs == 'cap' and layer == 'front':
        g = c.get('hatColor') or '#2f6b4f'; o = []
        for s in (-1, 1):
            o.append(f'<path d="M{f(s * .34)},-7.28 Q{f(s * .4)},-7.15 {f(s * .37)},-7.02 L{f(s * .35)},-7.06 Q{f(s * .36)},-7.18 {f(s * .3)},-7.26 Z" fill="{h}"/>')
        o.append(f'<path d="M-.41,-7.26 C-.43,-7.62 -.2,-7.74 0,-7.74 C.2,-7.74 .43,-7.62 .41,-7.26 Z" fill="{lin(g, .75, 1.2)}"/>')
        o.append(f'<path d="M0,-7.74 L0,-7.27 M-.2,-7.7 Q-.24,-7.5 -.26,-7.27 M.2,-7.7 Q.24,-7.5 .26,-7.27" fill="none" stroke="{shade(g, .7)}" stroke-width=".008"/>')
        o.append(f'<circle cx="0" cy="-7.74" r=".02" fill="{shade(g, .7)}"/><ellipse cx="0" cy="-7.2" rx=".36" ry=".045" fill="#000" opacity=".3" filter="url(#soft2)"/>')
        o.append(f'<path d="M-.44,-7.25 Q0,-7.31 .44,-7.25 Q.47,-7.17 .3,-7.14 Q0,-7.18 -.3,-7.14 Q-.47,-7.17 -.44,-7.25 Z" fill="{vlin(shade(g, .85), 1.1, .7)}"/>')
        return ''.join(o)
    if hs == 'beanie' and layer == 'front':
        g = c.get('hatColor') or '#a0442c'
        dome = 'M-.4,-7.2 C-.43,-7.62 -.2,-7.78 0,-7.78 C.2,-7.78 .43,-7.62 .4,-7.2 Z'
        cid, cdef = clip(dome); DEFS[cid] = (cid, cdef)
        rib = ''.join(f'<path d="M{f(x)},-7.78 L{f(x * 1.04)},-7.2" stroke="{shade(g, .8)}" stroke-width=".012" opacity=".6"/>' for x in [(-.4 + i * .04) for i in range(21)])
        return (f'<path d="{dome}" fill="{lin(g, .75, 1.2)}"/><g clip-path="url(#{cid})">{rib}</g>'
                f'<path d="M-.42,-7.32 Q0,-7.36 .42,-7.32 L.41,-7.14 Q0,-7.18 -.41,-7.14 Z" fill="{vlin(shade(g, .92), 1.08, .78)}"/>'
                + ''.join(f'<path d="M{f(x)},-7.33 L{f(x)},-7.16" stroke="{shade(g, .7)}" stroke-width=".01" opacity=".55"/>' for x in [(-.39 + i * .03) for i in range(27)])
                + f'<ellipse cx="0" cy="-7.12" rx=".34" ry=".04" fill="#000" opacity=".25" filter="url(#soft2)"/>')
    if hs == 'fedora' and layer == 'front':
        g = c.get('hatColor') or '#2a2a33'
        return (f'<ellipse cx="0" cy="-7.2" rx=".36" ry=".045" fill="#000" opacity=".35" filter="url(#soft2)"/>'
                f'<path d="M-.34,-7.3 C-.36,-7.6 -.26,-7.8 -.1,-7.8 Q0,-7.74 .1,-7.8 C.26,-7.8 .36,-7.6 .34,-7.3 Z" fill="{lin(g, .7, 1.25)}"/>'
                f'<path d="M-.345,-7.4 L.345,-7.4 L.34,-7.32 L-.34,-7.32 Z" fill="{shade(g, .55)}"/>'
                f'<path d="M-.62,-7.24 Q0,-7.4 .62,-7.24 Q.6,-7.18 0,-7.26 Q-.6,-7.18 -.62,-7.24 Z" fill="{vlin(shade(g, .9), 1.15, .7)}"/>')
    if hs == 'short' and layer == 'front':
        cap = 'M-.37,-7.1 C-.4,-7.48 -.22,-7.62 0,-7.62 C.22,-7.62 .4,-7.48 .37,-7.1 Q.35,-7.26 .26,-7.32 Q.1,-7.38 0,-7.37 Q-.1,-7.38 -.26,-7.32 Q-.35,-7.26 -.37,-7.1 Z'
        cid, cdef = clip(cap); DEFS[cid] = (cid, cdef)
        r = bh.R(17)
        st = ''.join(f'<path d="M{f(x)},{f(-7.36 + abs(x) * .5)} l{f(.006 + r() * .01)},{f(-.03 - r() * .03)}" stroke="{shade(h, 1.5) if r() < .4 else shade(h, .7)}" stroke-width=".006" opacity=".5"/>'
                     for x in [(-.36 + i * .012) for i in range(61)] for _ in range(3))
        return f'<path d="{cap}" fill="{lin(h, .78, 1.2)}"/><g clip-path="url(#{cid})">{st}</g>'
    return _hair(c, layer)
bh.hair = hair

def sunglasses(c):
    return ''.join(f'<rect x="{f(s * .155 - .115)}" y="-7.08" width=".23" height=".15" rx=".045" fill="#0d0e12"/>'
                   f'<rect x="{f(s * .155 - .08)}" y="-7.06" width=".07" height=".02" rx=".01" fill="#9fd8ff" opacity=".5"/>' for s in (-1, 1)) + \
        '<path d="M-.04,-7.04 Q0,-7.06 .04,-7.04 M-.27,-7.04 L-.37,-7.0 M.27,-7.04 L.37,-7.0" fill="none" stroke="#0d0e12" stroke-width=".016"/>'

# ------------------------------------------------------------------ pieces
def torso(c):
    m = c['sex'] == 'm'; S = .92 if m else .78; Wa = .7 if m else .56; Hp = .74 if m else .8
    sk = c['skin']; top = c['top']; o = c['outfit']; out = []
    nw = .19 if m else .15
    neck = f'M{-nw},-6.66 L{-nw - .03},-6.12 L{nw + .03},-6.12 L{nw},-6.66 Z'
    out.append(f'<path d="{neck}" fill="{lin(sk, .78, 1.02)}"/>')
    ncid, ncdef = clip(neck); DEFS[ncid] = (ncid, ncdef)
    out.append(f'<g clip-path="url(#{ncid})"><ellipse cx="0" cy="-6.55" rx=".22" ry=".1" fill="{shade(sk, .5)}" opacity=".5" filter="url(#soft2)"/></g>')
    hem = {'tee': -3.72, 'hoodie': -3.62, 'track': -3.62, 'suit': -3.52, 'coat': -3.0, 'dress': -2.35}[o]
    if o == 'dress':
        d = mirror_path([('M', (0, -6.12)), ('Q', (.12, -6.14), (.22, -6.26)), ('Q', (.55, -6.2), (S, -6.06)), ('Q', (S + .06, -5.95), (S - .02, -5.7)),
                         ('L', (S - .08, -5.35)), ('Q', (Wa, -4.8), (Wa, -4.5)), ('L', (.92, -2.35)), ('Q', (.5, -2.3), (0, -2.32))])
    else:
        flare = .12 if o == 'coat' else 0
        d = mirror_path([('M', (0, -6.18)), ('Q', (.12, -6.18), (.2, -6.28)), ('Q', (.55, -6.22), (S, -6.06)), ('Q', (S + .07, -5.95), (S - .02, -5.7)),
                         ('L', (S - .08, -5.3)), ('Q', (Wa - .02, -4.8), (Wa, -4.3)), ('L', (Hp + .02 + flare, hem)), ('Q', (.4, hem + .03), (0, hem + .03))])
    out.append(f'<path d="{d}" fill="{lin(top, .8, 1.06)}"/>')
    cid, cdef = clip(d); DEFS[cid] = (cid, cdef)
    det = [f'<ellipse cx="-.9" cy="-4.8" rx=".35" ry="1.6" fill="{shade(top, .6)}" opacity=".25" filter="url(#soft3)"/>',
           f'<path d="M-.55,-5.25 Q-.4,-5.0 -.48,-4.7 M.55,-5.3 Q.42,-5.05 .5,-4.8" fill="none" stroke="{shade(top, .72)}" stroke-width=".015" opacity=".6"/>']
    if o == 'tee':
        det.append(f'<path d="M-.2,-6.28 Q0,-6.1 .2,-6.28" fill="none" stroke="{shade(top, .75)}" stroke-width=".04"/>')
    if o == 'hoodie':
        det.append(f'<path d="M-.45,-6.2 Q0,-5.95 .45,-6.2 Q.32,-6.38 0,-6.36 Q-.32,-6.38 -.45,-6.2 Z" fill="{shade(top, .82)}"/>')
        det.append('<path d="M-.07,-6.05 L-.08,-5.6 M.07,-6.05 L.08,-5.62" stroke="#f4efe6" stroke-width=".018" stroke-linecap="round"/>')
        det.append(f'<path d="M-.42,-4.5 L.42,-4.5 L.5,-3.85 L-.5,-3.85 Z" fill="{shade(top, .9)}" stroke="{shade(top, .72)}" stroke-width=".012"/>')
        det.append(f'<rect x="-.75" y="{f(hem - .12)}" width="1.5" height=".12" fill="{shade(top, .86)}"/>')
    if o == 'track':
        c2 = c.get('top2') or '#f4efe6'
        det.append(f'<path d="M-.22,-6.3 L-.2,-6.05 L.2,-6.05 L.22,-6.3" fill="{shade(top, .85)}"/><path d="M0,-6.05 L0,{f(hem)}" stroke="{shade(top, .55)}" stroke-width=".02"/>')
        det.append(f'<path d="M-.62,-5.9 L-.58,-4.3 M.62,-5.9 L.58,-4.3" stroke="{c2}" stroke-width=".035" opacity=".9"/>')
        det.append(f'<rect x="-.75" y="{f(hem - .1)}" width="1.5" height=".1" fill="{shade(top, .82)}"/>')
    if o == 'suit':
        tie = c.get('top2') or '#c9412e'
        det.append('<path d="M-.2,-6.26 L0,-5.4 L.2,-6.26 Z" fill="#f4f1ea"/>')
        det.append(f'<path d="M-.045,-6.2 L.045,-6.2 L.06,-5.45 L0,-5.32 L-.06,-5.45 Z" fill="{tie}"/><path d="M-.05,-6.21 L.05,-6.21 L.035,-6.12 L-.035,-6.12 Z" fill="{shade(tie, .82)}"/>')
        det.append(f'<path d="M-.22,-6.27 L-.36,-5.85 L-.25,-5.8 L-.02,-4.75 M.22,-6.27 L.36,-5.85 L.25,-5.8 L.02,-4.75" fill="none" stroke="{shade(top, .55)}" stroke-width=".02"/>')
        det.append(''.join(f'<circle cx=".04" cy="{f(y)}" r=".022" fill="{shade(top, .5)}"/>' for y in (-4.55, -4.15)))
    if o == 'coat':
        shirt = c.get('shirt', '#e9e4da')
        det.append(f'<path d="M-.2,-6.26 L0,-5.3 L.2,-6.26 Z" fill="{shirt}"/>')
        det.append(f'<path d="M-.22,-6.27 L-.4,-5.8 L-.28,-5.74 L-.02,-4.6 L-.02,{f(hem)} M.22,-6.27 L.4,-5.8 L.28,-5.74 L.02,-4.6" fill="none" stroke="{shade(top, .6)}" stroke-width=".022"/>')
        if c.get('belt'): det.append(f'<rect x="-.8" y="-4.4" width="1.6" height=".09" fill="{shade(top, .7)}"/>')
        det.append(f'<path d="M.3,-3.9 L.6,-3.9 M-.3,-3.9 L-.6,-3.9" stroke="{shade(top, .6)}" stroke-width=".015"/>')
    if o == 'dress':
        det.append(f'<path d="M-.22,-6.26 L0,-5.85 L.22,-6.26" fill="{lin(sk, .85, 1.0)}"/>')
        det.append(f'<rect x="-.7" y="-4.52" width="1.4" height=".08" fill="{shade(top, .78)}"/>')
        det.append(''.join(f'<path d="M{f(x)},-4.4 Q{f(x * 1.15)},-3.4 {f(x * 1.3)},-2.4" fill="none" stroke="{shade(top, .82)}" stroke-width=".014" opacity=".7"/>' for x in (-.4, -.15, .15, .4)))
    out.append(f'<g clip-path="url(#{cid})">{"".join(det)}</g>')
    return ''.join(out)

def pelvis(c):
    Hp = .74 if c['sex'] == 'm' else .8; L = c['legs']
    d = f'M{-Hp},-4.02 L{Hp},-4.02 L{f(Hp + .03)},-3.6 Q.2,-3.42 0,-3.5 Q-.2,-3.42 {f(-Hp - .03)},-3.6 Z'
    return f'<path d="{d}" fill="{lin(L, .78, 1.06)}"/><path d="M0,-3.55 L0,-3.95" stroke="{shade(L, .7)}" stroke-width=".012"/>'

def geo(c):
    m = c['sex'] == 'm'; dress = c['outfit'] == 'dress'
    return dict(S=.92 if m else .78, Hp=.74 if m else .8, sh=((.92 if m else .78) - .1, -5.95), hip=(.38 if m else .4, -3.9),
                La=1.3, Lf=.9, Lt=1.9, Ls=1.65, dress=dress)

def limb_piece(L, ra, rb, col, extra=''):
    d = poly_limb((0, 0), (0, L), ra, rb)
    return f'<path d="{d}" fill="{lin(col, .8, 1.05)}"/>{extra}'

def pieces(c):
    """name -> (svg body, (x0, y0, x1, y1) viewBox in head units, pivot (x, y) in head units)"""
    G = geo(c); sk = c['skin']; top = c['top']
    full = c['outfit'] in ('hoodie', 'suit', 'track', 'coat')
    legc = sk if G['dress'] else c['legs']
    P = {}
    P['torso'] = (lambda: torso(c), (-1.15, -6.8, 1.15, -2.2), (0, -3.9))
    if not G['dress']: P['pelvis'] = (lambda: pelvis(c), (-.9, -4.1, .9, -3.35), (0, -3.9))
    if bh.hair(c, 'back'): P['hairback'] = (lambda: bh.hair(c, 'back'), (-.7, -8.0, .7, -5.85), (0, -6.55))
    tw, kw, aw = (.37, .19, .125) if not G['dress'] else (.2, .13, .08)
    P['thigh'] = (lambda: limb_piece(G['Lt'], tw, kw, legc), (-.45, -.45, .45, G['Lt'] + .3), (0, 0))
    hemline = '' if G['dress'] else f'<path d="M-.13,{f(G["Ls"] - .1)} q.13,.05 .26,0" fill="none" stroke="{shade(legc, .7)}" stroke-width=".016" opacity=".7"/>'
    P['shin'] = (lambda: limb_piece(G['Ls'], kw, aw, legc, hemline), (-.3, -.3, .3, G['Ls'] + .2), (0, 0))
    shoe = c['shoe']; sole = c['sole']
    P['shoe'] = (lambda: f'<path d="M-.13,0 L.15,0 Q.24,.22 .22,.27 L-.15,.27 Q-.2,.22 -.13,0 Z" fill="{vlin(shoe, 1.05, .8)}"/>'
                 f'<rect x="-.17" y=".25" width=".41" height=".05" rx=".02" fill="{sole}"/>', (-.25, -.05, .3, .35), (0, 0))
    arm_col = top if full else sk
    up_extra = lambda: '' if full else (f'<path d="{poly_limb((0, 0), (0, .62), .19, .165)}" fill="{lin(top, .8, 1.05)}"/>')
    P['upper'] = (lambda: limb_piece(G['La'], .16, .12, arm_col, up_extra()), (-.25, -.25, .25, G['La'] + .2), (0, 0))
    cuff = (f'<rect x="-.1" y="{f(G["Lf"] - .09)}" width=".2" height=".09" rx=".03" fill="{"#f4f1ea" if c["outfit"] == "suit" else shade(top, .85)}"/>') if full else ''
    P['fore'] = (lambda: limb_piece(G['Lf'], .12, .088, arm_col, cuff), (-.2, -.2, .2, G['Lf'] + .15), (0, 0))
    for hp in ('relaxed', 'fist', 'point'):
        P['hand_' + hp] = (lambda hp=hp: f'<g transform="scale(-1,1)">{bh.hand_side(c, hp)}</g>', (-.15, -.05, .15, .62), (0, 0))
    P['hand_open'] = (lambda: f'<g transform="rotate(180) scale(-1,1)">{bh.hand_open(c)}</g>', (-.2, -.05, .2, .5), (0, 0))
    return P

def head_svg(c, ex, variant):
    e = dict(bh.EXPR[ex])
    if variant == 'blink': e['up'], e['lo'] = .05, .03; e.pop('tear', None)
    if variant == 'talk':
        e['mouth'] = ('talk',); e['_joy'] = ex in ('joy',)
    hb = bh.hair; bh.hair = lambda c_, layer: '' if layer == 'back' else hb(c_, layer)
    try: s = _head(c, e)
    finally: bh.hair = hb
    if c.get('sunglasses'): s += sunglasses(c)
    return s

def _head(c, e):
    bh.EXPR['_tmp'] = e
    try: return bh.head(c, '_tmp')
    finally: bh.EXPR.pop('_tmp', None)

HEAD_BOX = (-.66, -8.0, .66, -6.4); HEAD_PIV = (0, -6.55)

def svg_doc(body, box):
    x0, y0, x1, y1 = box; w = round((x1 - x0) * LG); h = round((y1 - y0) * LG)
    defs = STATIC_DEFS + ''.join(v[1] for v in DEFS.values())
    return w, h, (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="{f(x0)} {f(y0)} {f(x1 - x0)} {f(y1 - y0)}">'
                  f'<defs>{defs}</defs>{body}</svg>')

# ------------------------------------------------------------------ cast mapping
SKINS = ['#8d5a3b', '#efc4a2', '#6e412b', '#e2ab84', '#c68863', '#f0cdb2', '#a86d4a', '#5a3624', '#d29a73', '#f3d2b8']
HAIRS = ['#1d1512', '#2b1b14', '#4a2618', '#15100d', '#6b4226', '#3a2a20', '#8a5a2c', '#9c5a2c']
KNOWN = {  # the five designed characters keep their sheet look
  'you': dict(skin='#8d5a3b', hair='#1d1512', iris='#3b2416', jaw=.31, nose=.082, lips=1.35, legs='#34465e', shoe='#f1f1ee', sole='#c9c9c4'),
  'riley': dict(skin='#6e412b', hair='#15100d', iris='#2a1a10', jaw=.255, nose=.074, lips=1.15, shoe='#b98a5a', sole='#8a6440'),
  'dave': dict(skin='#efc4a2', hair='#9c5a2c', iris='#4f7c74', jaw=.3, nose=.072, lips=.85, stubble=True, legs='#56677c', shoe='#3a3a40', sole='#e6e2da'),
  'dana': dict(skin='#e2ab84', hair='#4a2618', iris='#3d2a1c', jaw=.255, nose=.064, lips=1.0, earrings=True),
  'greg': dict(skin='#f0cdb2', hair='#a9a9b0', iris='#5a6470', jaw=.31, nose=.07, lips=.8, glasses=True, age=True, hairstyle='part'),
}
OLD = {'boss', 'linda', 'grandma', 'frank', 'walt', 'president', 'greg', 'marcus'}
OUTFIT = {'tshirt': 'tee', 'dress': 'dress', 'tracksuit': 'track', 'hoodie': 'hoodie', 'suit': 'suit', 'labcoat': 'coat', 'trench': 'coat', 'jersey': 'tee', 'none': 'tee'}

def spec(cid, e):
    h = zlib.crc32(cid.encode())
    outfit = OUTFIT.get(e.get('top', 'tshirt'), 'tee')
    head = e.get('head', 'none')
    sex = 'f' if (outfit == 'dress' or head in ('ponytail', 'bun', 'long')) else 'm'
    old = cid in OLD
    hs = {'curly': 'curly', 'ponytail': 'long', 'long': 'long', 'bun': 'bun', 'cap': 'cap', 'beanie': 'beanie', 'fedora': 'fedora',
          'spiky': 'short'}.get(head, 'part' if old else ('short' if sex == 'm' else 'long'))
    top = e.get('color') or ('#f3f0f6' if e.get('top') == 'labcoat' else '#d64a33')
    skin = SKINS[h % len(SKINS)]
    c = dict(id=cid, sex=sex, skin=skin, hair='#b4b2b6' if old else HAIRS[(h >> 4) % len(HAIRS)], iris='#3b2416' if sum(bh.rgb(skin)) < 560 else ['#4f7c74', '#5a6470', '#3d2a1c'][(h >> 8) % 3],
             top=top, top2=e.get('color2'), outfit=outfit, hairstyle=hs, hatColor=e.get('headColor'),
             jaw=(.3 + ((h >> 12) % 3) * .008) if sex == 'm' else .255, nose=(.07 + ((h >> 14) % 4) * .004) if sex == 'm' else .066 + ((h >> 14) % 3) * .004,
             lips=1.0 + ((h >> 16) % 4) * .1 if sex == 'f' else .85 + ((h >> 16) % 4) * .1,
             glasses=e.get('face') == 'glasses', sunglasses=e.get('face') == 'sunglasses', age=old, earrings=sex == 'f' and (h >> 20) % 2 == 0,
             stubble=sex == 'm' and not old and (h >> 22) % 3 == 0 and not e.get('kid'), belt=e.get('top') == 'trench', kid=bool(e.get('kid')))
    if e.get('top') == 'labcoat': c['shirt'] = '#bcd3e8'
    pants = {'tee': ['#34465e', '#3a3f4a', '#5b5346', '#2c3a52'][(h >> 24) % 4], 'hoodie': '#56677c', 'track': top, 'suit': top, 'coat': '#2b2a33', 'dress': None}[outfit]
    if outfit == 'coat' and e.get('top') == 'labcoat': pants = '#3a3f4a'
    c['legs'] = pants
    c['shoe'], c['sole'] = {'tee': ('#f1f1ee', '#c9c9c4'), 'hoodie': ('#3a3a40', '#e6e2da'), 'track': ('#f1f1ee', '#c9c9c4'), 'suit': ('#141418', '#141418'),
                            'coat': ('#3a2a20', '#1c1b20'), 'dress': ('#b98a5a', '#8a6440')}[outfit]
    if outfit == 'dress' and old: c['shoe'], c['sole'] = '#4a3a44', '#2a2228'
    c.update(KNOWN.get(cid, {})); c.update(e.get('human', {}))
    return c

# ------------------------------------------------------------------ main
def cast_of(project):
    js = (f"import('{(project / 'scenes' / 'cast.js').resolve().as_uri()}').then(m => console.log(JSON.stringify(m.CAST)))")
    return json.loads(subprocess.check_output(['node', '--input-type=module', '-e', js], text=True))

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--project', required=True); ap.add_argument('--only'); ap.add_argument('--jobs', type=int, default=4)
    a = ap.parse_args(); project = (ROOT / a.project) if not os.path.isabs(a.project) else pathlib.Path(a.project)
    cast = cast_of(project); only = set(a.only.split(',')) if a.only else None
    out = project / 'build' / 'humans'; out.mkdir(parents=True, exist_ok=True)
    man_path = out / 'manifest.json'
    manifest = json.loads(man_path.read_text()) if man_path.exists() and only else {'ppu': LG, 'smDiv': SM_DIV, 'exprs': EXPRS, 'chars': {}}
    jobs = []
    for cid, e in cast.items():
        if only and cid not in only: continue
        c = spec(cid, e); d = out / cid; d.mkdir(exist_ok=True)
        entry = {'spec': {k: v for k, v in c.items() if isinstance(v, (str, int, float, bool)) or v is None}, 'geo': geo(c), 'pieces': {}}
        items = [(n, b, box, piv) for n, (b, box, piv) in pieces(c).items()]
        for ex in EXPRS:
            for v in ('', 'blink', 'talk'):
                items.append((f'head_{ex}{"_" + v if v else ""}', None, HEAD_BOX, HEAD_PIV, ex, v))
        for it in items:
            DEFS.clear()
            name, body, box, piv = it[:4]
            body = head_svg(c, it[4], it[5]) if body is None else body()
            w, h, svg = svg_doc(body, box)
            jobs.append({'svg': svg, 'w': w, 'h': h, 'out': str(d / f'{name}.png')})
            entry['pieces'][name] = {'w': w, 'h': h, 'px': round((piv[0] - box[0]) * LG, 1), 'py': round((piv[1] - box[1]) * LG, 1)}
        manifest['chars'][cid] = entry
        print(f'{cid}: {len(items)} sprites ({c["outfit"]}, {c["hairstyle"]}, {c["sex"]})', flush=True)
    jf = out / '_jobs.json'; jf.write_text(json.dumps(jobs))
    subprocess.check_call(['node', str(ROOT / 'tools' / 'svg_raster.mjs'), str(jf), str(a.jobs)])
    jf.unlink()
    from PIL import Image
    def conv(j):
        p = pathlib.Path(j['out']); im = Image.open(p); im.load()
        im.save(p.with_suffix('.webp'), 'WEBP', quality=90, method=4)
        im.resize((max(1, round(im.width / SM_DIV)), max(1, round(im.height / SM_DIV))), Image.LANCZOS).save(p.with_name(p.stem + '.sm.webp'), 'WEBP', quality=92, method=4)
        p.unlink()
    with ThreadPoolExecutor(8) as ex: list(ex.map(conv, jobs))
    man_path.write_text(json.dumps(manifest))
    print(f'wrote {len(jobs)} sprites to {out.relative_to(ROOT)}')

if __name__ == '__main__':
    main()
