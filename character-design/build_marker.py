#!/usr/bin/env python3
"""Marker Pop, polished: the Iffingo comic-strip cast (white heads, bold marker line, loud flat colour).

What the polish changes from Direction C (build_sheets.py):
- Skin is white everywhere (heads, ears, hands, bare arms and legs), so the world is consistent; limbs are no
  longer black sticks that vanish into dark clothes.
- One marker line weight for every silhouette (LINE) and a thinner one for inner details (DETAIL).
- One cel-shade per shape (light from the upper right): a darker band on the left of every head and garment.
- Mitten hands with a thumb, ears, a small nose, black oval eyes with two catchlights.
- Designed hair with a sheen stroke, clothes with trims, coloured shoes with a white sole.
Everything is drawn in head units (1 = head height), origin between the feet, so every shot size is the same drawing.
Output: out/marker_sheet.svg -> PNG with `node render.mjs 2 marker`.
"""
import math, pathlib
OUT = pathlib.Path(__file__).parent / 'out'

INK, WHITE, SKIN_SH = '#17171c', '#ffffff', '#e6e1ec'   # line, skin, skin shadow
LINE, DETAIL = .06, .035
BLUSH = '#ff9f95'

CAST = [
  dict(id='you',   name='YOU',   role='the narrator\'s "you"', top='#3f7fc4', acc='#24578f', pants='#33475f', shoe='#ffffff', shoe2='#3f7fc4', hair='curly', hairc=INK, outfit='tee',    pose='stand'),
  dict(id='riley', name='RILEY', role='the partner',  top='#f5b619', acc='#d98b12', pants=None,      shoe='#d4493c', shoe2='#d4493c', hair='pony',  hairc=INK, outfit='dress',  pose='wave'),
  dict(id='dave',  name='DAVE',  role='the neighbour', top='#ef8a2b', acc='#bd6418', pants='#4a5b70', shoe='#2f6b4f', shoe2='#2f6b4f', hair='cap',   hairc=INK, outfit='hoodie', pose='thumb'),
  dict(id='dana',  name='DANA',  role='the rival',     top='#8c5ae0', acc='#ece2ff', pants='#3a3552', shoe=INK,       shoe2=INK,       hair='bun',   hairc=INK, outfit='top',    pose='hips'),
  dict(id='greg',  name='GREG',  role='the boss',      top='#454959', acc='#e04a35', pants='#3a3d4b', shoe='#4a2f24', shoe2='#4a2f24', hair='part',  hairc=INK, outfit='suit',   pose='mug'),
]
HC = (0.0, -2.75); HRX, HRY = 0.48, 0.52
# body types: shoulder / waist half-widths, belly bulge, head radii and jaw squareness, extra leg length, feet spread (left, right)
BODY = {
  'you':   dict(sw=.47, ww=.46, belly=0,   hx=.48, hy=.52, jaw=0,   lift=0,   feet=(1.1, 1.1)),
  'riley': dict(sw=.42, ww=.37, belly=0,   hx=.47, hy=.51, jaw=0,   lift=.04, feet=(.9, 1.0)),
  'dave':  dict(sw=.56, ww=.54, belly=.04, hx=.51, hy=.5,  jaw=.3,  lift=-.06, feet=(1.3, 1.3)),
  'dana':  dict(sw=.43, ww=.36, belly=0,   hx=.45, hy=.54, jaw=0,   lift=.07, feet=(.95, 1.6)),
  'greg':  dict(sw=.5,  ww=.55, belly=.12, hx=.49, hy=.53, jaw=.8,  lift=-.04, feet=(1.15, 1.15)),
}
_id = [0]
def uid(p): _id[0] += 1; return f'{p}{_id[0]}'
def f(v): return f'{v:.3f}'

def shade(col, k=.78):
    c = col.lstrip('#'); r, g, b = (int(c[i:i + 2], 16) for i in (0, 2, 4))
    return '#%02x%02x%02x' % (int(r * k), int(g * k), int(b * k))

def cel(path_d, col, dx=.11, dy=-.03, sh=None, line=LINE):
    """A filled shape with one cel-shade band on its left (the lit copy is shifted right and clipped), then the line."""
    cid = uid('c')
    return (f'<clipPath id="{cid}"><path d="{path_d}"/></clipPath>'
            f'<path d="{path_d}" fill="{sh or shade(col)}"/>'
            f'<g clip-path="url(#{cid})"><path d="{path_d}" transform="translate({dx},{dy})" fill="{col}"/></g>'
            f'<path d="{path_d}" fill="none" stroke="{INK}" stroke-width="{line}" stroke-linejoin="round"/>')

def ellipse_d(cx, cy, rx, ry):
    return f'M{f(cx - rx)},{f(cy)} A{f(rx)},{f(ry)} 0 1 0 {f(cx + rx)},{f(cy)} A{f(rx)},{f(ry)} 0 1 0 {f(cx - rx)},{f(cy)} Z'

def stroke_limb(pts, col, w, cap=True):
    """A limb as a marker stroke: ink under-stroke, colour on top."""
    d = 'M' + ' '.join(f'{f(x)},{f(y)}' for x, y in pts[:1]) + (f' Q{f(pts[1][0])},{f(pts[1][1])} {f(pts[2][0])},{f(pts[2][1])}' if len(pts) == 3 else f' L{f(pts[1][0])},{f(pts[1][1])}')
    lc = 'round' if cap else 'butt'
    return (f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{f(w + LINE * 1.6)}" stroke-linecap="{lc}"/>'
            f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{f(w)}" stroke-linecap="{lc}"/>')

# ---------------------------------------------------------------- face
def eye(x, y, ex, side, blink=False):
    s = []
    if blink and ex != 'joy':   # closed: a soft downward lid line
        return f'<path d="M{f(x - .09)},{f(y + .01)} Q{f(x)},{f(y + .07)} {f(x + .09)},{f(y + .01)}" fill="none" stroke="{INK}" stroke-width=".05" stroke-linecap="round"/>'
    if ex == 'joy':
        return f'<path d="M{f(x - .1)},{f(y + .03)} Q{f(x)},{f(y - .13)} {f(x + .1)},{f(y + .03)}" fill="none" stroke="{INK}" stroke-width=".06" stroke-linecap="round"/>'
    if ex in ('afraid', 'surprised'):     # wide whites, tiny pupils
        s.append(f'<ellipse cx="{f(x)}" cy="{f(y)}" rx=".12" ry=".15" fill="{WHITE}" stroke="{INK}" stroke-width="{DETAIL}"/>')
        s.append(f'<circle cx="{f(x + .01)}" cy="{f(y + .01)}" r=".045" fill="{INK}"/><circle cx="{f(x + .025)}" cy="{f(y - .01)}" r=".014" fill="#fff"/>')
        return ''.join(s)
    dy = .03 if ex in ('sad', 'worried') else 0
    s.append(f'<ellipse cx="{f(x)}" cy="{f(y + dy)}" rx=".075" ry=".1" fill="{INK}"/>')
    s.append(f'<circle cx="{f(x + .025)}" cy="{f(y - .035 + dy)}" r=".026" fill="#fff"/><circle cx="{f(x - .022)}" cy="{f(y + .04 + dy)}" r=".011" fill="#fff"/>')
    inner = x - side * .11; outer = x + side * .11
    lid = None
    if ex == 'angry': lid = [(outer, y - .18), (inner, y - .18), (inner, y + .0), (outer, y - .07)]
    elif ex == 'smirk': lid = [(x - .13, y - .18), (x + .13, y - .18), (x + .13, y - .01), (x - .13, y - .01)]
    elif ex == 'sad': lid = [(outer, y - .18), (inner, y - .18), (inner, y - .08), (outer, y + .0)]
    if lid:
        s.append(f'<polygon points="{" ".join(f"{f(a)},{f(b)}" for a, b in lid)}" fill="{WHITE}"/>')
        a, b = lid[3], lid[2]
        s.append(f'<line x1="{f(a[0])}" y1="{f(a[1])}" x2="{f(b[0])}" y2="{f(b[1])}" stroke="{INK}" stroke-width=".045" stroke-linecap="round"/>')
    return ''.join(s)

def brows(ex):
    y = HC[1] - .22
    table = {'smile': (-.03, -.02), 'worried': (-.09, .02), 'neutral': (0, 0), 'joy': (-.06, -.04), 'afraid': (-.1, .01), 'sad': (-.07, .02), 'angry': (.08, -.05), 'surprised': (-.11, -.09)}
    out = []
    for side in (-1, 1):
        di, do = ((-.1, -.07) if side > 0 else (.03, .03)) if ex == 'smirk' else table[ex]
        xi, xo = side * .07, side * .27
        # tapered marker brow: thick at the inner end
        out.append(f'<path d="M{f(xi)},{f(y + di - .025)} Q{f((xi + xo) / 2)},{f(y + (di + do) / 2 - .06)} {f(xo)},{f(y + do)} Q{f((xi + xo) / 2)},{f(y + (di + do) / 2 - .01)} {f(xi)},{f(y + di + .025)} Z" fill="{INK}" stroke="{INK}" stroke-width=".018" stroke-linejoin="round"/>')
    return ''.join(out)

def mouth(ex, talk=False):
    y = HC[1] + .25
    if talk and ex not in ('joy', 'afraid', 'surprised'):   # mid-word: an open mouth that keeps the expression's width
        wd = {'angry': .12, 'sad': .08, 'worried': .08, 'smirk': .1, 'smile': .12}.get(ex, .1)
        cid = uid('m'); top = -.02 if ex in ('smile', 'smirk') else .01
        d = f'M{f(-wd)},{f(y)} Q0,{f(y + top)} {f(wd)},{f(y)} Q{f(wd * .8)},{f(y + .13)} 0,{f(y + .13)} Q{f(-wd * .8)},{f(y + .13)} {f(-wd)},{f(y)} Z'
        return (f'<clipPath id="{cid}"><path d="{d}"/></clipPath><path d="{d}" fill="#3a1418"/>'
                f'<g clip-path="url(#{cid})"><ellipse cx="0" cy="{f(y + .13)}" rx="{f(wd * .6)}" ry=".05" fill="#e8636a"/></g>'
                f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{DETAIL}" stroke-linejoin="round"/>')
    if ex == 'joy':
        cid = uid('m')
        d = f'M-.17,{f(y - .04)} Q0,{f(y - .01)} .17,{f(y - .04)} Q.13,{f(y + .16)} 0,{f(y + .16)} Q-.13,{f(y + .16)} -.17,{f(y - .04)} Z'
        return (f'<clipPath id="{cid}"><path d="{d}"/></clipPath><path d="{d}" fill="#3a1418"/>'
                f'<g clip-path="url(#{cid})"><rect x="-.2" y="{f(y - .06)}" width=".4" height=".05" fill="#fff"/><ellipse cx="0" cy="{f(y + .15)}" rx=".09" ry=".06" fill="#e8636a"/></g>'
                f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{DETAIL}" stroke-linejoin="round"/>')
    if ex == 'afraid':
        return f'<path d="M-.09,{f(y + .03)} Q-.05,{f(y - .06)} 0,{f(y - .04)} Q.05,{f(y - .07)} .09,{f(y + .03)} Q.02,{f(y + .12)} -.09,{f(y + .03)} Z" fill="#3a1418" stroke="{INK}" stroke-width="{DETAIL}" stroke-linejoin="round"/>'
    if ex == 'surprised':
        return f'<ellipse cx="0" cy="{f(y + .02)}" rx=".065" ry=".08" fill="#3a1418" stroke="{INK}" stroke-width="{DETAIL}"/>'
    d = {'neutral': f'M-.09,{f(y)} Q0,{f(y + .025)} .09,{f(y)}', 'sad': f'M-.11,{f(y + .05)} Q0,{f(y - .04)} .11,{f(y + .05)}',
         'angry': f'M-.13,{f(y + .05)} Q0,{f(y - .06)} .13,{f(y + .05)}', 'smile': f'M-.12,{f(y - .02)} Q0,{f(y + .08)} .12,{f(y - .02)}',
         'worried': f'M-.1,{f(y + .03)} Q-.05,{f(y - .01)} 0,{f(y + .02)} Q.05,{f(y + .05)} .1,{f(y + .01)}', 'smirk': f'M-.1,{f(y + .02)} Q.06,{f(y + .05)} .16,{f(y - .06)}'}[ex]
    extra = f'<path d="M.13,{f(y - .08)} q.04,.02 .04,.05" fill="none" stroke="{INK}" stroke-width=".025" stroke-linecap="round"/>' if ex == 'smirk' else ''
    return f'<path d="{d}" fill="none" stroke="{INK}" stroke-width=".055" stroke-linecap="round"/>' + extra

def face(c, ex, talk=False, blink=False, with_mouth=True):
    cy = HC[1]; s = []
    if ex in ('joy', 'neutral', 'smirk', 'afraid', 'smile'):
        for x in (-.3, .3): s.append(f'<ellipse cx="{x}" cy="{f(cy + .13)}" rx=".08" ry=".045" fill="{BLUSH}" opacity=".6"/>')
    for side, x in ((-1, -.19), (1, .19)): s.append(eye(x, cy - .02, ex, side, blink))
    s.append(brows(ex))
    s.append(f'<path d="M.0,{f(cy + .08)} q.06,.035 .0,.08" fill="none" stroke="{INK}" stroke-width=".03" stroke-linecap="round"/>')   # nose
    if with_mouth: s.append(mouth(ex, talk))
    if ex == 'afraid': s.append(f'<path d="M.47,{f(cy - .3)} q.07,.11 0,.15 q-.07,-.04 0,-.15Z" fill="#6cc3f0" stroke="{INK}" stroke-width=".02"/>')
    if ex == 'sad': s.append(f'<path d="M-.21,{f(cy + .14)} q.05,.09 0,.12 q-.05,-.03 0,-.12Z" fill="#6cc3f0" stroke="{INK}" stroke-width=".02"/>')
    return ''.join(s)

# ---------------------------------------------------------------- hair
def sheen(d):
    return f'<path d="{d}" fill="none" stroke="#ffffff" stroke-width=".035" stroke-linecap="round" opacity=".55"/>'

def hair(c, layer):
    cx, cy = HC; t = c['hair']; h = c['hairc']; s = []
    if t == 'pony' and layer == 'back':
        d = f'M.3,{f(cy - .42)} C.98,{f(cy - .58)} 1.08,{f(cy + .05)} .86,{f(cy + .55)} C.8,{f(cy + .32)} .7,{f(cy + .12)} .44,{f(cy - .06)} Z'
        return (f'<path d="{d}" fill="{h}" stroke="{INK}" stroke-width="{LINE}" stroke-linejoin="round"/>'
                + sheen(f'M.62,{f(cy - .42)} Q.88,{f(cy - .3)} .9,{f(cy + .05)}')
                + f'<ellipse cx=".5" cy="{f(cy - .33)}" rx=".07" ry=".1" transform="rotate(-25 .5 {f(cy - .33)})" fill="{c["acc"]}" stroke="{INK}" stroke-width="{DETAIL}"/>')
    if t == 'bun' and layer == 'back':
        return (f'<circle cx="0" cy="{f(cy - .64)}" r=".21" fill="{h}" stroke="{INK}" stroke-width="{LINE}"/>' + sheen(f'M.05,{f(cy - .79)} Q.14,{f(cy - .76)} .16,{f(cy - .66)}'))
    if layer == 'back': return ''
    if t == 'curly':
        pts = [(170, .15), (145, .17), (115, .19), (88, .18), (60, .19), (33, .17), (8, .14)]
        for a, r in pts:
            x, y = .45 * math.cos(math.radians(a)), cy - .12 - .44 * math.sin(math.radians(a))
            s.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{r}" fill="{h}" stroke="{INK}" stroke-width="{LINE}"/>')
        s.append(f'<path d="M-.5,{f(cy - .05)} Q-.52,{f(cy - .55)} 0,{f(cy - .55)} Q.52,{f(cy - .55)} .5,{f(cy - .05)} Q.42,{f(cy - .36)} .18,{f(cy - .4)} Q0,{f(cy - .35)} -.2,{f(cy - .41)} Q-.44,{f(cy - .36)} -.5,{f(cy - .05)} Z" fill="{h}"/>')
        for a in (120, 75, 35): s.append(sheen(f'M{f(.45 * math.cos(math.radians(a)) - .05)},{f(cy - .12 - .44 * math.sin(math.radians(a)) - .07)} q.05,-.03 .1,0'))
        return ''.join(s)
    if t == 'pony':
        d = f'M-.5,{f(cy - .02)} Q-.56,{f(cy - .58)} .05,{f(cy - .57)} Q.54,{f(cy - .53)} .5,{f(cy - .08)} Q.25,{f(cy - .36)} -.1,{f(cy - .26)} Q-.38,{f(cy - .18)} -.5,{f(cy - .02)} Z'
        return f'<path d="{d}" fill="{h}" stroke="{INK}" stroke-width="{LINE}" stroke-linejoin="round"/>' + sheen(f'M-.18,{f(cy - .48)} Q.08,{f(cy - .52)} .28,{f(cy - .44)}')
    if t == 'bun':
        d = f'M-.5,{f(cy - .05)} Q-.52,{f(cy - .56)} 0,{f(cy - .56)} Q.52,{f(cy - .56)} .5,{f(cy - .05)} Q.42,{f(cy - .3)} .05,{f(cy - .36)} Q-.4,{f(cy - .3)} -.5,{f(cy - .05)} Z'
        return (f'<path d="{d}" fill="{h}" stroke="{INK}" stroke-width="{LINE}" stroke-linejoin="round"/>' + sheen(f'M-.22,{f(cy - .48)} Q.05,{f(cy - .53)} .26,{f(cy - .45)}')
                + f'<rect x="-.12" y="{f(cy - .5)}" width=".24" height=".07" rx=".035" fill="{c["top"]}" stroke="{INK}" stroke-width="{DETAIL}"/>')
    if t == 'part':
        d = f'M-.5,{f(cy - .04)} Q-.53,{f(cy - .57)} -.05,{f(cy - .57)} L.42,{f(cy - .52)} Q.54,{f(cy - .3)} .5,{f(cy - .06)} Q.3,{f(cy - .34)} -.04,{f(cy - .37)} L-.13,{f(cy - .27)} Q-.33,{f(cy - .23)} -.5,{f(cy - .04)} Z'
        return (f'<path d="{d}" fill="#8f9099" stroke="{INK}" stroke-width="{LINE}" stroke-linejoin="round"/>'
                + f'<path d="M-.05,{f(cy - .57)} L-.13,{f(cy - .27)}" stroke="{INK}" stroke-width="{DETAIL}"/>' + sheen(f'M.0,{f(cy - .5)} Q.2,{f(cy - .5)} .38,{f(cy - .42)}'))
    if t == 'cap':
        g = '#2f7a55'
        return (f'<path d="M.02,{f(cy - .21)} L.9,{f(cy - .19)} Q.96,{f(cy - .12)} .86,{f(cy - .08)} L.0,{f(cy - .11)} Z" fill="{shade(g, .8)}" stroke="{INK}" stroke-width="{LINE}" stroke-linejoin="round"/>'
                + cel(f'M-.52,{f(cy - .15)} Q-.52,{f(cy - .66)} 0,{f(cy - .66)} Q.52,{f(cy - .66)} .53,{f(cy - .15)} Q0,{f(cy - .22)} -.52,{f(cy - .15)} Z', g)
                + f'<path d="M0,{f(cy - .66)} Q.04,{f(cy - .4)} 0,{f(cy - .19)}" fill="none" stroke="{INK}" stroke-width="{DETAIL}"/>'
                + f'<circle cx="0" cy="{f(cy - .65)}" r=".045" fill="{shade(g, .8)}" stroke="{INK}" stroke-width=".025"/>' + sheen(f'M.12,{f(cy - .58)} Q.32,{f(cy - .55)} .42,{f(cy - .4)}'))
    return ''

def head(c, ex):
    cx, cy = HC; s = [hair(c, 'back')]
    b = BODY[c['id']]; rx, ry = b['hx'], b['hy']
    for x in (-rx + .01, rx - .01):   # ears, behind the head outline
        s.append(f'<ellipse cx="{f(x)}" cy="{f(cy + .03)}" rx=".08" ry=".11" fill="{WHITE if x > 0 else SKIN_SH}" stroke="{INK}" stroke-width="{LINE}"/>')
        s.append(f'<path d="M{f(x + (.02 if x > 0 else -.02))},{f(cy - .02)} q{f(.03 if x > 0 else -.03)},.04 0,.09" fill="none" stroke="{INK}" stroke-width=".022"/>')
    if b['jaw']:   # squarer jaw: round crown, flatter cheeks and chin
        j = b['jaw']; hd = (f'M{f(-rx)},{f(cy)} A{f(rx)},{f(ry)} 0 0 1 {f(rx)},{f(cy)} L{f(rx * (1 - .03 * j))},{f(cy + ry * (.3 + .2 * j))} '
                            f'Q{f(rx * (.75 + .2 * j))},{f(cy + ry * 1.0)} 0,{f(cy + ry)} Q{f(-rx * (.75 + .2 * j))},{f(cy + ry * 1.0)} {f(-rx * (1 - .03 * j))},{f(cy + ry * (.3 + .2 * j))} Z')
    else: hd = ellipse_d(0, cy, rx, ry)
    s.append(cel(hd, WHITE, dx=.08, dy=-.05, sh=SKIN_SH, line=LINE * 1.1))
    s.append(face(c, ex)); s.append(hair(c, 'front'))
    if c['id'] == 'greg':
        y = cy - .02
        for x in (-.19, .19): s.append(f'<rect x="{f(x - .16)}" y="{f(y - .13)}" width=".32" height=".26" rx=".09" fill="#bfe3ff" fill-opacity=".25" stroke="{INK}" stroke-width=".05"/>')
        s.append(f'<path d="M-.03,{f(y - .03)} Q0,{f(y - .07)} .03,{f(y - .03)}" fill="none" stroke="{INK}" stroke-width=".04"/>')
    return ''.join(s)

# ---------------------------------------------------------------- body
ARMS = {  # shoulder -> elbow -> hand, screen-left (L) and screen-right (R)
  'stand': ([(-.4, -2.06), (-.52, -1.62), (-.5, -1.2)], [(.4, -2.06), (.52, -1.62), (.5, -1.2)]),
  'wave':  ([(-.4, -2.06), (-.52, -1.62), (-.5, -1.2)], [(.4, -2.06), (.82, -2.05), (1.0, -2.55)]),
  'thumb': ([(-.4, -2.06), (-.52, -1.62), (-.5, -1.2)], [(.4, -2.06), (.66, -1.74), (.72, -2.12)]),
  'hips':  ([(-.4, -2.06), (-.72, -1.72), (-.44, -1.36)], [(.4, -2.06), (.72, -1.72), (.44, -1.36)]),
  'mug':   ([(-.4, -2.06), (-.52, -1.62), (-.5, -1.2)], [(.4, -2.06), (.62, -1.62), (.46, -1.52)]),
}
SLEEVE = {'tee': .5, 'dress': .28, 'hoodie': 1.0, 'top': 1.0, 'suit': 1.0}

def hand(x, y, ang, kind='mitt'):
    """Mitten hand at (x, y), pointing along ang (radians, 0 = down)."""
    deg = math.degrees(ang)
    g = (f'<ellipse cx="0" cy=".02" rx=".11" ry=".13" fill="{WHITE}" stroke="{INK}" stroke-width="{LINE}"/>'
         f'<ellipse cx="-.085" cy="-.02" rx=".045" ry=".07" transform="rotate(25 -.085 -.02)" fill="{WHITE}" stroke="{INK}" stroke-width="{DETAIL}"/>')
    if kind == 'thumb':
        g = (f'<rect x="-.11" y="-.1" width=".22" height=".2" rx=".08" fill="{WHITE}" stroke="{INK}" stroke-width="{LINE}"/>'
             f'<rect x="-.05" y="-.25" width=".09" height=".18" rx=".045" fill="{WHITE}" stroke="{INK}" stroke-width="{DETAIL}"/>'
             f'<path d="M-.1,-.03 h.17 M-.1,.03 h.17" stroke="{INK}" stroke-width=".02"/>')
        deg = 0
    if kind == 'open':
        g = (f'<ellipse cx="0" cy="0" rx=".12" ry=".13" fill="{WHITE}" stroke="{INK}" stroke-width="{LINE}"/>'
             + ''.join(f'<rect x="{f(-.09 + i * .055)}" y="-.25" width=".05" height=".15" rx=".025" fill="{WHITE}" stroke="{INK}" stroke-width=".025"/>' for i in range(4))
             + f'<ellipse cx="0" cy="0" rx=".1" ry=".1" fill="{WHITE}"/>'
             + f'<rect x=".1" y="-.06" width=".13" height=".05" rx=".025" transform="rotate(-30 .1 -.06)" fill="{WHITE}" stroke="{INK}" stroke-width=".025"/>')
        deg = 0
    return f'<g transform="translate({f(x)},{f(y)}) rotate({f(-deg)})">{g}</g>'

def fit_arms(c, pts, hips=False):
    b = BODY[c['id']]; dx = b['sw'] - .47
    out = [(x + (dx if x > 0 else -dx), y) for x, y in pts[:2]]
    x2, y2 = pts[2]; out.append((x2 + ((b['ww'] - .46) * (1 if x2 > 0 else -1) if hips else (dx if x2 > 0 else -dx)), y2))
    return out

def arm(c, pts, pose_kind, hips=False):
    pts = fit_arms(c, pts, hips); (a0, a1, a2) = pts; s = []
    sl = SLEEVE[c['outfit']]
    # bare part (white) as a marker stroke along the whole arm, then the sleeve over it
    s.append(stroke_limb(pts, WHITE, .13))
    if sl >= 1:
        s.append(stroke_limb([a0, a1, (a2[0] - (a2[0] - a1[0]) * .15, a2[1] - (a2[1] - a1[1]) * .15)], c['top'] if c['outfit'] != 'suit' else c['top'], .21))
        cx_, cy_ = a2[0] - (a2[0] - a1[0]) * .17, a2[1] - (a2[1] - a1[1]) * .17
        s.append(f'<circle cx="{f(cx_)}" cy="{f(cy_)}" r=".11" fill="{c["acc"] if c["outfit"] == "hoodie" else c["top"]}" stroke="{INK}" stroke-width="{DETAIL}"/>' if c['outfit'] in ('hoodie',) else '')
    else:
        mid = (a0[0] + (a1[0] - a0[0]) * sl * 2, a0[1] + (a1[1] - a0[1]) * sl * 2)
        s.append(stroke_limb([a0, ((a0[0] + mid[0]) / 2, (a0[1] + mid[1]) / 2), mid], c['top'], .24, cap=True))
    ang = math.atan2(a2[0] - a1[0], a2[1] - a1[1])
    s.append(hand(a2[0], a2[1], ang, pose_kind))
    return ''.join(s)

def legs(c):
    b = BODY[c['id']]; L = b['lift']; lx = max(.15, b['ww'] * .37)
    s = [f'<ellipse cx="0" cy=".02" rx="{f(.6 + b["ww"] * .3)}" ry=".08" fill="#000" opacity=".12"/>']
    feet = []
    for side, k in ((-1, b['feet'][0]), (1, b['feet'][1])):
        x, fx = side * lx, side * lx * k; feet.append(fx)
        if c['outfit'] == 'dress': s.append(stroke_limb([(x, -.8 - L), (fx * 1.02, -.14)], WHITE, .13))
        else: s.append(stroke_limb([(x, -1.08 - L), ((x + fx) / 2, -.6 - L / 2), (fx, -.16)], c['pants'], .2 + b['ww'] * .04))
    for fx in feet:   # shoes: coloured upper, white sole
        sx = fx * 1.15 + (.04 if fx > 0 else -.04)
        s.append(f'<path d="M{f(sx - .2)},-.03 Q{f(sx - .21)},-.2 {f(sx - .02)},-.2 Q{f(sx + .2)},-.18 {f(sx + .23)},-.05 L{f(sx + .23)},-.03 Z" fill="{c["shoe"]}" stroke="{INK}" stroke-width="{LINE}" stroke-linejoin="round"/>')
        s.append(f'<rect x="{f(sx - .21)}" y="-.06" width=".45" height=".07" rx=".03" fill="#f1ede4" stroke="{INK}" stroke-width="{DETAIL}"/>')
        if c['shoe'] == '#ffffff': s.append(f'<path d="M{f(sx - .06)},-.17 q.08,.06 .17,.04" fill="none" stroke="{c["shoe2"]}" stroke-width=".04" stroke-linecap="round"/>')
    return ''.join(s)

def outfit_details(c):
    """Front details of the outfit (pockets, tie, trims), also used as the decal on the 3D torso."""
    s = []; b = BODY[c['id']]; ww = b['ww']; t, a = c['top'], c['acc']
    if c['outfit'] == 'hoodie':
        s.append(f'<path d="M-.28,-1.5 h.56 v.22 q0,.08 -.08,.08 h-.4 q-.08,0 -.08,-.08 Z" fill="{shade(t, .88)}" stroke="{INK}" stroke-width="{DETAIL}"/>')
        for x in (-.08, .08): s.append(f'<path d="M{x},-2.08 L{x},-1.8" stroke="#fff" stroke-width=".035" stroke-linecap="round"/><circle cx="{x}" cy="-1.79" r=".025" fill="#fff"/>')
    if c['outfit'] == 'suit':
        s.append(f'<polygon points="-.15,-2.23 .15,-2.23 0,-1.8" fill="#f4f1ea" stroke="{INK}" stroke-width="{DETAIL}" stroke-linejoin="round"/>')
        s.append(f'<polygon points="-.05,-2.17 .05,-2.17 .075,-1.6 0,-1.5 -.075,-1.6" fill="{a}" stroke="{INK}" stroke-width="{DETAIL}" stroke-linejoin="round"/>')
        s.append(f'<path d="M-.15,-2.23 L-.03,-1.58 L-.3,-1.95 Z M.15,-2.23 L.03,-1.58 L.3,-1.95 Z" fill="{shade(t, .82)}" stroke="{INK}" stroke-width="{DETAIL}" stroke-linejoin="round"/>')
        for y in (-1.45, -1.25): s.append(f'<circle cx="0" cy="{y}" r=".025" fill="{INK}"/>')
        s.append(f'<path d="M.2,-1.95 h.14" stroke="#ffffff" stroke-width=".04" stroke-linecap="round"/>')   # pocket square
    if c['outfit'] == 'top':
        s.append(f'<path d="M-.22,-2.25 Q0,-2.1 .22,-2.25 L.2,-2.15 Q0,-2.0 -.2,-2.15 Z" fill="{a}" stroke="{INK}" stroke-width="{DETAIL}" stroke-linejoin="round"/>')
        s.append(f'<path d="M{f(-ww - .02)},-1.22 h{f(2 * ww + .04)}" stroke="{INK}" stroke-width="{DETAIL}"/>')
    if c['outfit'] == 'tee':
        s.append(f'<path d="M-.15,-2.24 Q0,-2.1 .15,-2.24" fill="none" stroke="{a}" stroke-width=".06" stroke-linecap="round"/>')
        s.append(f'<circle cx="-.2" cy="-1.82" r=".07" fill="none" stroke="#ffffff" stroke-width=".03" opacity=".8"/>')   # small logo
    if c['outfit'] == 'dress':
        s.append(f'<path d="M{f(-ww - .02)},-1.56 h{f(2 * ww + .04)} v.08 h{f(-2 * ww - .04)} Z" fill="{a}" stroke="{INK}" stroke-width="{DETAIL}"/>')
        s.append(f'<path d="M-.2,-1.4 L-.3,-.7 M.12,-1.4 L.18,-.7" stroke="{shade(t, .8)}" stroke-width=".03"/>')   # skirt folds
    if c['outfit'] == 'labcoat':   # white coat: lapels, buttons, breast pocket
        s.append(f'<path d="M-.15,-2.23 L-.02,-1.62 L-.28,-1.98 Z M.15,-2.23 L.02,-1.62 L.28,-1.98 Z" fill="#e2dde8" stroke="{INK}" stroke-width="{DETAIL}" stroke-linejoin="round"/>')
        s.append(f'<path d="M0,-1.62 L0,-1.0" stroke="{INK}" stroke-width="{DETAIL}"/>')
        for y in (-1.5, -1.3, -1.1): s.append(f'<circle cx=".06" cy="{y}" r=".022" fill="{INK}"/>')
        s.append(f'<path d="M.17,-1.9 h.15 v.12 h-.15 Z" fill="none" stroke="{INK}" stroke-width=".025"/>')
    if c['outfit'] == 'trench':   # coat: lapels, belt, double buttons
        s.append(f'<path d="M-.15,-2.23 L-.03,-1.7 L-.3,-1.98 Z M.15,-2.23 L.03,-1.7 L.3,-1.98 Z" fill="{shade(t, .82)}" stroke="{INK}" stroke-width="{DETAIL}" stroke-linejoin="round"/>')
        s.append(f'<path d="M{f(-ww - .02)},-1.3 h{f(2 * ww + .04)} v.09 h{f(-2 * ww - .04)} Z" fill="{shade(t, .7)}" stroke="{INK}" stroke-width="{DETAIL}"/>')
        for y in (-1.6, -1.45): s.append(f'<circle cx="-.09" cy="{y}" r=".025" fill="{INK}"/><circle cx=".09" cy="{y}" r=".025" fill="{INK}"/>')
    return ''.join(s)

def body(c, pose):
    s = []; b = BODY[c['id']]; sw, ww, bl = b['sw'], b['ww'], b['belly']
    t, a = c['top'], c['acc']
    torso = (f'M{f(-sw + .13)},-2.24 Q{f(-sw + .02)},-2.22 {f(-sw)},-2.02 Q{f(-ww - .02 - bl * 1.5)},-1.5 {f(-ww - .02)},-1.14 Q{f(-ww - .02)},-1.0 {f(-ww + .12)},-1.0 '
             f'L{f(ww - .12)},-1.0 Q{f(ww + .02)},-1.0 {f(ww + .02)},-1.14 Q{f(ww + .02 + bl * 1.5)},-1.5 {f(sw)},-2.02 Q{f(sw - .02)},-2.22 {f(sw - .13)},-2.24 Z')
    if c['outfit'] == 'dress':
        torso = (f'M{f(-sw + .12)},-2.24 Q{f(-sw)},-2.22 {f(-sw)},-2.02 L{f(-ww)},-1.52 L-.7,-.76 Q-.7,-.66 -.6,-.66 L.6,-.66 Q.7,-.66 .7,-.76 L{f(ww)},-1.52 L{f(sw)},-2.02 Q{f(sw)},-2.22 {f(sw - .12)},-2.24 Z')
    arms = ARMS[pose]
    kind_r = {'thumb': 'thumb', 'wave': 'open'}.get(pose, 'mitt')
    s.append(arm(c, arms[0], 'mitt', pose == 'hips'))
    if c['outfit'] == 'hoodie': s.append(cel('M-.42,-2.2 Q0,-2.46 .42,-2.2 Q.3,-2.0 0,-2.0 Q-.3,-2.0 -.42,-2.2 Z', a))
    s.append(cel(torso, t))
    s.append(outfit_details(c))
    if pose != 'wave': s.append(arm(c, arms[1], kind_r, pose == 'hips'))   # a waving arm is drawn after the head (see figure)
    if pose == 'mug':
        mx = b['sw'] - .47
        s.append(f'<g transform="translate({f(mx)},0)">')
        s.append(f'<path d="M.42,-1.74 q.1,.06 0,.14" fill="none" stroke="{INK}" stroke-width=".09"/><path d="M.42,-1.74 q.1,.06 0,.14" fill="none" stroke="#f4f1ea" stroke-width=".04"/>'
                 f'<rect x=".18" y="-1.8" width=".24" height=".28" rx=".04" fill="#f4f1ea" stroke="{INK}" stroke-width="{DETAIL}"/><path d="M.18,-1.72 h.24" stroke="{a}" stroke-width=".04"/>'
                 f'<path d="M.26,-1.88 q-.03,-.05 0,-.1 M.34,-1.88 q-.03,-.05 0,-.1" fill="none" stroke="#b9b4aa" stroke-width=".02" stroke-linecap="round"/>')
        s.append('</g>')
    return ''.join(s)

def figure(c, x, gy, H, ex='neutral', pose=None, flip=False):
    sx = -H if flip else H
    p_ = pose or c['pose']; wave = arm(c, ARMS['wave'][1], 'open') if p_ == 'wave' else ''; L = BODY[c['id']]['lift']
    return f'<g transform="translate({f(x)},{f(gy)}) scale({f(sx)},{f(H)})">{legs(c)}<g transform="translate(0,{f(-L)})">{body(c, p_)}{head(c, ex)}{wave}</g></g>'

def bust(c, x, y, H, ex):
    return f'<g transform="translate({f(x)},{f(y)}) scale({f(H)}) translate(0,{-HC[1]})">{body(c, "stand")}{head(c, ex)}</g>'

# ---------------------------------------------------------------- sheet
FONT = "font-family:'Inter Display','Inter',sans-serif"
def T(x, y, s, size, w=800, col='#1b1b22', anchor='start', ls=0):
    return f'<text x="{x}" y="{y}" style="{FONT};font-size:{size}px;font-weight:{w};letter-spacing:{ls}px" fill="{col}" text-anchor="{anchor}">{s}</text>'

def sheet():
    W, Hh = 1600, 900; s = []
    s.append(f'<rect width="{W}" height="{Hh}" fill="#f6f1e7"/>')
    s.append(''.join(f'<line x1="{x}" y1="0" x2="{x}" y2="{Hh}" stroke="#ece4d6" stroke-width="1"/>' for x in range(0, W, 40)))
    s.append(''.join(f'<line x1="0" y1="{y}" x2="{W}" y2="{y}" stroke="#ece4d6" stroke-width="1"/>' for y in range(0, Hh, 40)))
    s.append(T(40, 62, 'MARKER POP — POLISHED', 38, 900, ls=1))
    s.append(T(40, 94, 'White skin everywhere, one marker line, one cel-shade. Loud flat colour that reads at phone size.', 19, 500, '#4a4640'))
    gy, H = 500, 110
    s.append(f'<line x1="40" y1="{gy}" x2="960" y2="{gy}" stroke="#cfc4b0" stroke-width="3"/>')
    for i, c in enumerate(CAST):
        x = 120 + i * 185
        ex = {'you': 'neutral', 'riley': 'joy', 'dave': 'joy', 'dana': 'smirk', 'greg': 'angry'}[c['id']]
        s.append(figure(c, x, gy, H, ex))
        s.append(T(x, gy + 42, c['name'], 22, 900, anchor='middle', ls=2))
        s.append(T(x, gy + 66, c['role'], 15, 500, '#6b655b', 'middle'))
        for k, col in enumerate((c['top'], c['acc'], c['pants'] or WHITE, c['shoe'])):   # palette chips
            s.append(f'<rect x="{x - 38 + k * 20}" y="{gy + 78}" width="16" height="10" rx="3" fill="{col}" stroke="#cfc4b0"/>')
    s.append(T(40, 618, 'ONE DESIGN, EVERY SHOT SIZE', 17, 900, '#8a8170', ls=2))
    s.append('<rect x="40" y="636" width="300" height="230" rx="14" fill="#ffffff" stroke="#ded5c4"/>')
    for k, x in enumerate((90, 135, 180, 225, 270)): s.append(figure(CAST[k], x, 840, 30, 'neutral'))
    s.append(T(56, 662, 'WIDE', 13, 900, '#8a8170', ls=2))
    s.append('<rect x="360" y="636" width="250" height="230" rx="14" fill="#ffffff" stroke="#ded5c4"/>')
    s.append(figure(CAST[0], 445, 850, 54, 'surprised')); s.append(figure(CAST[1], 540, 850, 54, 'neutral', flip=True))
    s.append(T(376, 662, 'MEDIUM', 13, 900, '#8a8170', ls=2))
    s.append('<clipPath id="cuM"><rect x="630" y="636" width="330" height="230" rx="14"/></clipPath>')
    s.append('<rect x="630" y="636" width="330" height="230" rx="14" fill="#dfe8f2" stroke="#ded5c4"/>')
    s.append(f'<g clip-path="url(#cuM)">{bust(CAST[0], 795, 778, 122, "afraid")}</g>')
    s.append(T(646, 662, 'CLOSE-UP', 13, 900, '#5a6a7a', ls=2))
    s.append(T(1010, 140, 'EXPRESSIONS — YOU', 17, 900, '#8a8170', ls=2))
    for i, ex in enumerate(['neutral', 'joy', 'afraid', 'angry', 'sad', 'smirk']):
        col, row = i % 2, i // 2; x = 1140 + col * 300; y = 300 + row * 245
        s.append(f'<rect x="{x - 130}" y="{y - 140}" width="260" height="225" rx="14" fill="#ffffff" stroke="#ded5c4"/>')
        s.append(f'<g transform="translate({x},{y - 22}) scale(116) translate(0,{-HC[1]})">{head(CAST[0], ex)}</g>')
        s.append(T(x, y + 70, ex.upper(), 16, 900, '#6b655b', 'middle', 2))
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{Hh}" viewBox="0 0 {W} {Hh}">{"".join(s)}</svg>'

# ---------------------------------------------------------------- lip sync mouth shapes
MOOD = {'joy': 'smile', 'smile': 'smile', 'smirk': 'smile', 'sad': 'down', 'angry': 'down', 'worried': 'down', 'afraid': 'down'}
def viseme_mouth(v, mood='plain'):
    """One mouth shape for lip sync (Preston Blair visemes), with the corners lifted or dropped to keep the mood."""
    y = HC[1] + .25; lift = {'smile': -.03, 'down': .02}.get(mood, 0)
    if v == 'MBP':   # lips pressed together, a little wider than rest
        return f'<path d="M-.11,{f(y + lift)} Q0,{f(y + .015)} .11,{f(y + lift)}" fill="none" stroke="{INK}" stroke-width=".06" stroke-linecap="round"/><path d="M-.04,{f(y + .05)} q.04,.015 .08,0" fill="none" stroke="{INK}" stroke-width=".022" stroke-linecap="round" opacity=".6"/>'
    # w: half width, h: depth below the corner line, t: top lip dip, then what shows inside
    w, h, t, top, bot, tongue = {'A': (.13, .17, .02, .035, 0, .06), 'E': (.15, .09, .01, .03, .025, 0), 'O': (.085, .15, .05, 0, 0, .045),
                                 'U': (.05, .08, .035, 0, 0, 0), 'FV': (.11, .06, .0, .045, 0, 0), 'L': (.11, .12, .02, .03, 0, -.08),
                                 'C': (.12, .05, .0, .025, .02, 0), 'talk': (.1, .12, .01, .03, 0, .05)}[v]
    if v in ('O', 'U'): lift *= .3
    cid = uid('v'); yc = y + lift
    d = f'M{f(-w)},{f(yc)} Q0,{f(y - t)} {f(w)},{f(yc)} Q{f(w * .85)},{f(y + h)} 0,{f(y + h)} Q{f(-w * .85)},{f(y + h)} {f(-w)},{f(yc)} Z'
    if v in ('O', 'U'): d = f'M0,{f(y - t)} C{f(w * 1.35)},{f(y - t)} {f(w * 1.35)},{f(y + h)} 0,{f(y + h)} C{f(-w * 1.35)},{f(y + h)} {f(-w * 1.35)},{f(y - t)} 0,{f(y - t)} Z'
    inner = ''
    if top: inner += f'<rect x="-.2" y="{f(y - .1)}" width=".4" height="{f(.1 + top)}" fill="#ffffff"/>'
    if bot: inner += f'<rect x="-.2" y="{f(y + h - bot)}" width=".4" height=".1" fill="#ffffff"/>'
    if tongue > 0: inner += f'<ellipse cx="0" cy="{f(y + h)}" rx="{f(w * .6)}" ry="{f(tongue)}" fill="#e8636a"/>'
    if tongue < 0: inner += f'<ellipse cx="0" cy="{f(y + .02)}" rx="{f(w * .45)}" ry="{f(-tongue * .6)}" fill="#e8636a"/>'
    if v == 'FV': inner += f'<path d="M-.1,{f(y + .06)} Q0,{f(y + .035)} .1,{f(y + .06)}" fill="none" stroke="#e8636a" stroke-width=".03"/>'
    return (f'<clipPath id="{cid}"><path d="{d}"/></clipPath><path d="{d}" fill="#3a1418"/>'
            f'<g clip-path="url(#{cid})">{inner}</g><path d="{d}" fill="none" stroke="{INK}" stroke-width="{DETAIL}" stroke-linejoin="round"/>')

def lipsync_sheet():
    """Mouth chart: every viseme in every mood, for checking the shapes."""
    vs = ['rest', 'MBP', 'A', 'E', 'O', 'U', 'FV', 'L', 'C']; moods = [('plain', 'neutral'), ('smile', 'joy'), ('down', 'sad')]
    c = CAST[0]; W, H = 1600, 640; s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="#f5efe4"/>']
    s.append(T(40, 58, 'LIP SYNC: MOUTH SHAPES', 34, 900))
    for j, (mood, ex) in enumerate(moods):
        s.append(T(40, 165 + j * 190, mood.upper(), 18, 800, '#8a7f6e', ls=2))
        for i, v in enumerate(vs):
            x, y = 200 + i * 152, 70 + j * 190
            m = mouth(ex) if v == 'rest' else viseme_mouth(v, mood)
            s.append(f'<g transform="translate({x + 70},{y + 95}) scale(150) translate(0,{-HC[1] - .1})">{head_plain(c, ex, m)}</g>')
            if j == 2: s.append(T(x + 70, 625, v, 20, 900, anchor='middle'))
    return ''.join(s) + '</svg>'

def head_plain(c, ex, mouth_svg):
    b = BODY[c['id']]; rx, ry = b['hx'], b['hy']; cy = HC[1]
    return cel(ellipse_d(0, cy, rx, ry), WHITE, dx=.08, dy=-.05, sh=SKIN_SH, line=LINE * 1.1) + face(c, ex, with_mouth=False) + mouth_svg

if __name__ == '__main__':
    OUT.mkdir(exist_ok=True); (OUT / 'marker_sheet.svg').write_text(sheet()); print('wrote marker_sheet.svg')
    (OUT / 'marker_lipsync.svg').write_text(lipsync_sheet()); print('wrote marker_lipsync.svg')
