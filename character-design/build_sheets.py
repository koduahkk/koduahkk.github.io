#!/usr/bin/env python3
"""Iffingo character redesign: one construction for every shot size, in three directions.

Every character is drawn in head units (1 = head height). The origin is between the feet and y points up as
negative, so the wide shot, the medium and the close-up are the SAME drawing scaled. That fixes the old
problem of two different designs (a thin stick in wide shots, a separate giant head in close-ups).
Output: out/sheet_A.html … (rendered to PNG by render.mjs).
"""
import math, pathlib
OUT = pathlib.Path(__file__).parent / 'out'

STYLES = {
  'A': dict(name='Ink Bean', pitch='Evolves the channel look: solid ink heads, big white eyes, chunky clothes and an amber rim light.',
            head='#18181d', feat='#ffffff', pupil='#18181d', limb='#18181d', line=None, rim='#f5a524', bead=False, blush=None,
            hair=None),
  'B': dict(name='Warm Paper', pitch='Real skin tones and hair colours, bead eyes and blush. The warmest version, with the most emotional range.',
            head=None, feat='#2a1d18', pupil='#2a1d18', limb=None, line=None, rim=None, bead=True, blush='#f08f7f',
            hair='own'),
  'C': dict(name='Marker Pop', pitch='White heads with a bold marker outline, like a comic strip. Loud and graphic, and reads well at phone size.',
            head='#ffffff', feat='#18181d', pupil='#18181d', limb='#18181d', line='#18181d', rim=None, bead=False, blush='#ffb3a7',
            hair=None),
}

# name, top colour, accent, skin (style B), hair colour (style B), hair style, outfit, signature pose
CAST = [
  dict(id='you',   name='YOU',   role='the narrator\'s "you"', top='#3a6ea5', acc='#25496f', skin='#c98b62', hairc='#2b1d16', hair='curly',  outfit='tee',    pants='#2d3442', pose='stand'),
  dict(id='riley', name='RILEY', role='the partner',  top='#f2b31a', acc='#d9901a', skin='#8a5a3c', hairc='#1d1410', hair='pony',   outfit='dress',  pants=None,      pose='wave'),
  dict(id='dave',  name='DAVE',  role='the neighbour', top='#e8892c', acc='#b9661b', skin='#f0c8a8', hairc='#a8622f', hair='cap',    outfit='hoodie', pants='#3a4a5c', pose='thumb'),
  dict(id='dana',  name='DANA',  role='the rival',     top='#8a5ad6', acc='#e8dcff', skin='#e8b48f', hairc='#5a2e1e', hair='bun',    outfit='top',    pants='#2a2838', pose='hips'),
  dict(id='greg',  name='GREG',  role='the boss',      top='#2b2a33', acc='#d64a33', skin='#f2d0b4', hairc='#9a9aa2', hair='part',   outfit='suit',   pants='#2b2a33', pose='mug'),
]
HC = (0.0, -2.75)          # head centre
HRX, HRY = 0.48, 0.52      # head radii

def f(v): return f'{v:.3f}'
def cs(c, st): return c['skin'] if st['head'] is None else st['head']
def hc(c, st): return c['hairc'] if st['hair'] == 'own' else (st['head'] if st['line'] is None else st['line'])
def limb(c, st): return c['skin'] if st['limb'] is None else st['limb']
def ol(st, w=0.05): return f' stroke="{st["line"]}" stroke-width="{w}" stroke-linejoin="round"' if st['line'] else ''

# ---------------------------------------------------------------- face
def eye(x, y, ex, st, side):
    s = []
    if ex == 'joy':
        return f'<path d="M{f(x-.1)},{f(y+.03)} Q{f(x)},{f(y-.12)} {f(x+.1)},{f(y+.03)}" fill="none" stroke="{st["feat"]}" stroke-width=".055" stroke-linecap="round"/>'
    big = ex in ('afraid', 'surprised')
    if st['bead'] and not big:
        s.append(f'<ellipse cx="{f(x)}" cy="{f(y)}" rx=".075" ry=".095" fill="{st["feat"]}"/>')
        s.append(f'<circle cx="{f(x+.025)}" cy="{f(y-.035)}" r=".025" fill="#fff"/>')
    else:
        rx, ry = (.13, .17) if big else (.11, .14)
        pr = .035 if ex == 'afraid' else .062
        dy = .04 if ex == 'sad' else 0
        eo = ol(st, .035) if st['line'] else (' stroke="#2a1d18" stroke-width=".03"' if st['bead'] else '')
        s.append(f'<ellipse cx="{f(x)}" cy="{f(y)}" rx="{rx}" ry="{ry}" fill="#fff"{eo}/>')
        s.append(f'<circle cx="{f(x+.015)}" cy="{f(y+.01+dy)}" r="{pr}" fill="{st["pupil"]}"/>')
        s.append(f'<circle cx="{f(x+.035)}" cy="{f(y-.015+dy)}" r=".018" fill="#fff"/>')
    # lids (drawn in head colour, then an edge line)
    lid = None
    if ex == 'angry':  lid = (y - .02 + (.05 if side < 0 else .05), y - .09)   # slanted below
    if ex == 'angry':
        inner = x + (.12 if side < 0 else -.12); outer = x - (.12 if side < 0 else -.12)
        lid_pts = [(outer, y - .2), (inner, y - .2), (inner, y + .0), (outer, y - .09)]
    elif ex == 'smirk':
        lid_pts = [(x - .14, y - .2), (x + .14, y - .2), (x + .14, y - .02), (x - .14, y - .02)]
    elif ex == 'sad':
        inner = x + (.12 if side < 0 else -.12); outer = x - (.12 if side < 0 else -.12)
        lid_pts = [(outer, y - .2), (inner, y - .2), (inner, y - .1), (outer, y - .01)]
    else:
        lid_pts = None
    if lid_pts:
        hcol = st['head'] or '#000'
        pts = ' '.join(f'{f(a)},{f(b)}' for a, b in lid_pts)
        s.append(f'<polygon points="{pts}" fill="{hcol if st["head"] else "SKIN"}"/>')
        a, b = lid_pts[3], lid_pts[2]
        s.append(f'<line x1="{f(a[0])}" y1="{f(a[1])}" x2="{f(b[0])}" y2="{f(b[1])}" stroke="{st["feat"]}" stroke-width=".04" stroke-linecap="round"/>')
    return ''.join(s)

def brows(ex, st):
    y = HC[1] - .22
    # (inner_dy, outer_dy) negative = higher. Inner ends of sad/afraid brows sit HIGHER than outer ends.
    table = {'neutral': (0, 0), 'joy': (-.06, -.04), 'afraid': (-.09, .01), 'sad': (-.06, .02), 'angry': (.07, -.04),
             'smirk': None, 'surprised': (-.1, -.08)}
    out = []
    for side in (-1, 1):
        if ex == 'smirk':
            di, do = ((-.09, -.06) if side > 0 else (.03, .03))
        else:
            di, do = table[ex]
        xi, xo = side * .07, side * .28
        out.append(f'<path d="M{f(xi)},{f(y+di)} Q{f((xi+xo)/2)},{f(y+(di+do)/2-.03)} {f(xo)},{f(y+do)}" fill="none" stroke="{st["feat"]}" stroke-width=".055" stroke-linecap="round"/>')
    return ''.join(out)

def mouth(ex, st):
    y = HC[1] + .25; c = st['feat']; mfill = '#fff' if (st['head'] and st['head'] != '#ffffff') else '#2a1d18'
    if ex == 'joy':
        return (f'<path d="M-.17,{f(y-.04)} Q0,{f(y-.01)} .17,{f(y-.04)} Q.13,{f(y+.15)} 0,{f(y+.15)} Q-.13,{f(y+.15)} -.17,{f(y-.04)} Z" fill="{mfill}"/>'
                f'<ellipse cx="0" cy="{f(y+.1)}" rx=".075" ry=".04" fill="#e86a6a"/>')
    if ex == 'afraid':
        return f'<path d="M-.09,{f(y+.03)} Q-.05,{f(y-.06)} 0,{f(y-.04)} Q.05,{f(y-.07)} .09,{f(y+.03)} Q.02,{f(y+.12)} -.09,{f(y+.03)} Z" fill="{mfill}"/>'
    if ex == 'surprised':
        return f'<ellipse cx="0" cy="{f(y+.02)}" rx=".06" ry=".075" fill="{mfill}"/>'
    d = {'neutral': f'M-.1,{f(y)} Q0,{f(y+.02)} .1,{f(y)}', 'sad': f'M-.11,{f(y+.05)} Q0,{f(y-.04)} .11,{f(y+.05)}',
         'angry': f'M-.13,{f(y+.05)} Q0,{f(y-.05)} .13,{f(y+.05)}', 'smirk': f'M-.1,{f(y+.02)} Q.06,{f(y+.04)} .16,{f(y-.05)}'}[ex]
    return f'<path d="{d}" fill="none" stroke="{c}" stroke-width=".055" stroke-linecap="round"/>'

def face(c, st, ex):
    s = []
    if st['blush'] and ex in ('joy', 'neutral', 'smirk', 'afraid'):
        for x in (-.28, .28): s.append(f'<ellipse cx="{x}" cy="{f(HC[1]+.12)}" rx=".08" ry=".045" fill="{st["blush"]}" opacity=".55"/>')
    for side, x in ((-1, -.19), (1, .19)): s.append(eye(x, HC[1] - .02, ex, st, side))
    s.append(brows(ex, st)); s.append(mouth(ex, st))
    if ex == 'afraid': s.append(f'<path d="M.47,{f(HC[1]-.3)} q.06,.1 0,.14 q-.06,-.04 0,-.14Z" fill="#6cc3f0"/>')
    if ex == 'sad': s.append(f'<path d="M-.21,{f(HC[1]+.13)} q.05,.09 0,.12 q-.05,-.03 0,-.12Z" fill="#6cc3f0"/>')
    return ''.join(s).replace('SKIN', cs(c, st))

# ---------------------------------------------------------------- hair (back = behind head, front = over it)
def hair(c, st, layer):
    h = hc(c, st); cx, cy = HC; t = c['hair']; o = ol(st)
    if t == 'pony' and layer == 'back':
        return (f'<path d="M.28,{f(cy-.4)} C.95,{f(cy-.55)} 1.02,{f(cy+.1)} .78,{f(cy+.55)} C.72,{f(cy+.2)} .62,{f(cy)} .4,{f(cy-.08)} Z" fill="{h}"{o}/>'
                f'<circle cx=".5" cy="{f(cy-.3)}" r=".08" fill="{c["top"]}"{o}/>')
    if t == 'bun' and layer == 'back':
        return f'<circle cx="0" cy="{f(cy-.62)}" r=".21" fill="{h}"{o}/>'
    if layer == 'back': return ''
    cap = f'M-.5,{f(cy-.05)} Q-.52,{f(cy-.55)} 0,{f(cy-.55)} Q.52,{f(cy-.55)} .5,{f(cy-.05)} Q.3,{f(cy-.36)} 0,{f(cy-.34)} Q-.3,{f(cy-.36)} -.5,{f(cy-.05)} Z'
    if t == 'curly':
        bumps = ''.join(f'<circle cx="{f(.44*math.cos(math.radians(a)))}" cy="{f(cy-.47*math.sin(math.radians(a)))}" r=".17" fill="{h}"{o}/>' for a in (165, 135, 105, 75, 45, 15))
        return bumps + f'<path d="{cap}" fill="{h}"/>'
    if t == 'pony':
        return f'<path d="M-.5,{f(cy-.02)} Q-.55,{f(cy-.56)} .05,{f(cy-.55)} Q.52,{f(cy-.52)} .5,{f(cy-.08)} Q.2,{f(cy-.3)} -.15,{f(cy-.22)} Q-.38,{f(cy-.15)} -.5,{f(cy-.02)} Z" fill="{h}"{o}/>'
    if t == 'bun':
        return (f'<path d="{cap}" fill="{h}"{o}/>' f'<rect x="-.13" y="{f(cy-.49)}" width=".26" height=".07" rx=".03" fill="{c["top"]}"{o}/>')
    if t == 'part':
        return (f'<path d="M-.5,{f(cy-.04)} Q-.52,{f(cy-.56)} -.05,{f(cy-.56)} L.42,{f(cy-.5)} Q.53,{f(cy-.3)} .5,{f(cy-.06)} Q.28,{f(cy-.32)} -.04,{f(cy-.36)} L-.12,{f(cy-.26)} Q-.32,{f(cy-.22)} -.5,{f(cy-.04)} Z" fill="{h}"{o}/>')
    if t == 'cap':
        g = '#2f6b4f'
        return (f'<path d="M-.51,{f(cy-.17)} Q-.5,{f(cy-.64)} 0,{f(cy-.64)} Q.5,{f(cy-.64)} .51,{f(cy-.17)} Z" fill="{g}"{o}/>'
                f'<path d="M.05,{f(cy-.2)} L.86,{f(cy-.17)} Q.9,{f(cy-.1)} .82,{f(cy-.08)} L.0,{f(cy-.11)} Z" fill="#245540"{o}/>'
                f'<circle cx="0" cy="{f(cy-.63)}" r=".045" fill="#245540"/>')
    return ''

def accessories(c, st):
    if c['id'] == 'greg':
        col = st['feat'] if st['head'] != '#18181d' else '#ffffff'
        cy = HC[1] - .02
        return (f'<circle cx="-.19" cy="{f(cy)}" r=".16" fill="none" stroke="{col}" stroke-width=".04"/><circle cx=".19" cy="{f(cy)}" r=".16" fill="none" stroke="{col}" stroke-width=".04"/>'
                f'<line x1="-.03" y1="{f(cy)}" x2=".03" y2="{f(cy)}" stroke="{col}" stroke-width=".04"/>')
    return ''

def head(c, st, ex, rim=True):
    cx, cy = HC; s = [hair(c, st, 'back')]
    s.append(f'<ellipse cx="0" cy="{f(cy)}" rx="{HRX}" ry="{HRY}" fill="{cs(c, st)}"{ol(st, .06)}/>')
    if st['rim'] and rim:
        a0, a1 = math.radians(-70), math.radians(55)
        p0 = (HRX*math.cos(a0)*.97, cy + HRY*math.sin(a0)*.97); p1 = (HRX*math.cos(a1)*.97, cy + HRY*math.sin(a1)*.97)
        s.append(f'<path d="M{f(p0[0])},{f(p0[1])} A{HRX*.97},{HRY*.97} 0 0 1 {f(p1[0])},{f(p1[1])}" fill="none" stroke="{st["rim"]}" stroke-width=".05" stroke-linecap="round"/>')
    s.append(face(c, st, ex)); s.append(hair(c, st, 'front')); s.append(accessories(c, st))
    return ''.join(s)

# ---------------------------------------------------------------- body
ARMS = {  # shoulder -> elbow -> hand, for the screen-left (L) and screen-right (R) arm
  'stand': ([(-.38,-2.08), (-.5,-1.62), (-.48,-1.2)], [(.38,-2.08), (.5,-1.62), (.48,-1.2)]),
  'wave':  ([(-.38,-2.08), (-.5,-1.62), (-.48,-1.2)], [(.38,-2.08), (.72,-2.2), (.82,-2.75)]),
  'thumb': ([(-.38,-2.08), (-.5,-1.62), (-.48,-1.2)], [(.38,-2.08), (.62,-1.75), (.7,-2.15)]),
  'hips':  ([(-.38,-2.08), (-.7,-1.7), (-.42,-1.32)], [(.38,-2.08), (.7,-1.7), (.42,-1.32)]),
  'mug':   ([(-.38,-2.08), (-.5,-1.62), (-.48,-1.2)], [(.38,-2.08), (.56,-1.62), (.32,-1.6)]),
}

def body(c, st, pose):
    s = []; L = limb(c, st); o = ol(st, .05)
    s.append('<ellipse cx="0" cy="0" rx=".7" ry=".08" fill="#000" opacity=".12"/>')
    legc = c['pants'] if (st['limb'] is None and c['pants']) else L
    if c['outfit'] == 'dress' and st['limb'] is None: legc = c['skin']
    for x in (-.17, .17):
        if st['line']: s.append(f'<line x1="{x}" y1="-1.08" x2="{x*1.1}" y2="-.1" stroke="{st["line"]}" stroke-width=".25" stroke-linecap="round"/>')
        s.append(f'<line x1="{x}" y1="-1.08" x2="{x*1.1}" y2="-.1" stroke="{legc}" stroke-width=".17" stroke-linecap="round"/>')
        s.append(f'<ellipse cx="{f(x*1.25)}" cy="-.07" rx=".21" ry=".1" fill="#2a2a30"{o}/><rect x="{f(x*1.25-.2)}" y="-.04" width=".4" height=".035" rx=".02" fill="#e9e4da"/>')
    t = c['top']; a = c['acc']
    torso = 'M-.34,-2.24 Q-.44,-2.22 -.46,-2.02 L-.48,-1.14 Q-.48,-1.0 -.34,-1.0 L.34,-1.0 Q.48,-1.0 .48,-1.14 L.46,-2.02 Q.44,-2.22 .34,-2.24 Z'
    if c['outfit'] == 'dress':
        torso = 'M-.32,-2.24 Q-.44,-2.22 -.44,-2.02 L-.42,-1.5 L-.68,-.74 Q-.68,-.66 -.58,-.66 L.58,-.66 Q.68,-.66 .68,-.74 L.42,-1.5 L.44,-2.02 Q.44,-2.22 .32,-2.24 Z'
    arms = ARMS[pose]
    def arm(pts, sleeve):
        (a0, a1, a2) = pts; d = f'M{f(a0[0])},{f(a0[1])} Q{f(a1[0])},{f(a1[1])} {f(a2[0])},{f(a2[1])}'
        r = []
        if st['line']: r.append(f'<path d="{d}" fill="none" stroke="{st["line"]}" stroke-width=".23" stroke-linecap="round"/>')
        r.append(f'<path d="{d}" fill="none" stroke="{L}" stroke-width=".15" stroke-linecap="round"/>')
        sl = sleeve
        mid = (a0[0] + (a1[0]-a0[0])*sl, a0[1] + (a1[1]-a0[1])*sl)
        r.append(f'<line x1="{f(a0[0])}" y1="{f(a0[1])}" x2="{f(mid[0])}" y2="{f(mid[1])}" stroke="{t}" stroke-width=".27" stroke-linecap="round"/>')
        r.append(f'<circle cx="{f(a2[0])}" cy="{f(a2[1])}" r=".11" fill="{L}"{o}/>')
        return ''.join(r)
    sleeve = {'tee': .45, 'dress': .3, 'hoodie': 1.0, 'top': 1.0, 'suit': 1.0}[c['outfit']]
    s.append(arm(arms[0], sleeve))
    if c['outfit'] == 'hoodie': s.append(f'<path d="M-.4,-2.2 Q0,-2.42 .4,-2.2 Q.3,-2.02 0,-2.02 Q-.3,-2.02 -.4,-2.2 Z" fill="{a}"{o}/>')
    s.append(f'<path d="{torso}" fill="{t}"{o}/>')
    if st['rim']: s.append(f'<path d="M.47,-2.0 L.49,-1.15" stroke="{st["rim"]}" stroke-width=".04" stroke-linecap="round" opacity=".9"/>')
    if c['outfit'] == 'hoodie':
        s.append(f'<rect x="-.28" y="-1.5" width=".56" height=".3" rx=".1" fill="{a}" opacity=".55"/><line x1="-.08" y1="-2.1" x2="-.08" y2="-1.8" stroke="#fff" stroke-width=".03"/><line x1=".08" y1="-2.1" x2=".08" y2="-1.8" stroke="#fff" stroke-width=".03"/>')
    if c['outfit'] == 'suit':
        s.append('<polygon points="-.14,-2.23 .14,-2.23 0,-1.82" fill="#f4f1ea"/><polygon points="-.05,-2.18 .05,-2.18 .07,-1.62 0,-1.52 -.07,-1.62" fill="#d64a33"/>')
        s.append('<path d="M-.14,-2.23 L-.02,-1.6 M.14,-2.23 L.02,-1.6" stroke="#46444f" stroke-width=".035"/>')
    if c['outfit'] == 'top': s.append(f'<rect x="-.2" y="-2.27" width=".4" height=".12" rx=".05" fill="{a}"/>')
    if c['outfit'] == 'tee': s.append(f'<path d="M-.14,-2.24 Q0,-2.12 .14,-2.24" fill="none" stroke="{a}" stroke-width=".04"/>')
    if c['outfit'] == 'dress': s.append(f'<rect x="-.42" y="-1.56" width=".84" height=".07" fill="{a}"/>')
    s.append(arm(arms[1], sleeve))
    if pose == 'thumb': s.append(f'<line x1=".7" y1="-2.2" x2=".7" y2="-2.36" stroke="{L}" stroke-width=".07" stroke-linecap="round"/>')
    if pose == 'mug': s.append('<rect x=".2" y="-1.78" width=".22" height=".26" rx=".03" fill="#f4f1ea" stroke="#18181d" stroke-width=".03"/><path d="M.42,-1.72 q.09,.06 0,.13" fill="none" stroke="#f4f1ea" stroke-width=".04"/>')
    return ''.join(s)

def figure(c, st, x, gy, H, ex='neutral', pose=None, flip=False):
    sx = -H if flip else H
    return f'<g transform="translate({f(x)},{f(gy)}) scale({f(sx)},{f(H)})">{body(c, st, pose or c["pose"])}{head(c, st, ex)}</g>'

def bust(c, st, x, y, H, ex):
    """Close-up: the same head and torso, just scaled up (the head centre goes to x,y)."""
    return f'<g transform="translate({f(x)},{f(y)}) scale({f(H)}) translate(0,{-HC[1]})">{body(c, st, "stand")}{head(c, st, ex)}</g>'

# ---------------------------------------------------------------- sheet
FONT = "font-family:'Inter Display','Inter',sans-serif"
def T(x, y, s, size, w=800, col='#1b1b22', anchor='start', ls=0):
    return f'<text x="{x}" y="{y}" style="{FONT};font-size:{size}px;font-weight:{w};letter-spacing:{ls}px" fill="{col}" text-anchor="{anchor}">{s}</text>'

def sheet(key):
    st = STYLES[key]; W, Hh = 1600, 900; s = []
    s.append(f'<rect width="{W}" height="{Hh}" fill="#f6f1e7"/>')
    s.append(''.join(f'<line x1="{x}" y1="0" x2="{x}" y2="{Hh}" stroke="#e9e1d2" stroke-width="1"/>' for x in range(0, W, 40)))
    s.append(''.join(f'<line x1="0" y1="{y}" x2="{W}" y2="{y}" stroke="#e9e1d2" stroke-width="1"/>' for y in range(0, Hh, 40)))
    s.append(T(40, 62, f'DIRECTION {key} — {st["name"].upper()}', 38, 900, ls=1))
    s.append(T(40, 94, st['pitch'], 19, 500, '#4a4640'))
    # line-up
    gy = 500; H = 110
    s.append(f'<line x1="40" y1="{gy}" x2="960" y2="{gy}" stroke="#cfc4b0" stroke-width="3"/>')
    for i, c in enumerate(CAST):
        x = 120 + i * 185
        ex = {'you': 'neutral', 'riley': 'joy', 'dave': 'joy', 'dana': 'smirk', 'greg': 'angry'}[c['id']]
        s.append(figure(c, st, x, gy, H, ex))
        s.append(T(x, gy + 42, c['name'], 22, 900, anchor='middle', ls=2))
        s.append(T(x, gy + 66, c['role'], 15, 500, '#6b655b', 'middle'))
    # same design at every size
    s.append(T(40, 618, 'ONE DESIGN, EVERY SHOT SIZE', 17, 900, '#8a8170', ls=2))
    you = CAST[0]
    s.append(f'<rect x="40" y="636" width="300" height="230" rx="14" fill="#ffffff" stroke="#ded5c4"/>')
    for k, x in enumerate((90, 135, 180, 225, 270)):
        s.append(figure(CAST[k], st, x, 840, 30, 'neutral'))
    s.append(T(56, 662, 'WIDE', 13, 900, '#8a8170', ls=2))
    s.append(f'<rect x="360" y="636" width="250" height="230" rx="14" fill="#ffffff" stroke="#ded5c4"/>')
    s.append(figure(you, st, 445, 850, 54, 'surprised')); s.append(figure(CAST[1], st, 540, 850, 54, 'neutral', flip=True))
    s.append(T(376, 662, 'MEDIUM', 13, 900, '#8a8170', ls=2))
    s.append(f'<clipPath id="cu{key}"><rect x="630" y="636" width="330" height="230" rx="14"/></clipPath>')
    s.append(f'<rect x="630" y="636" width="330" height="230" rx="14" fill="#dfe8f2" stroke="#ded5c4"/>')
    s.append(f'<g clip-path="url(#cu{key})">{bust(you, st, 795, 778, 122, "afraid")}</g>')
    s.append(T(646, 662, 'CLOSE-UP', 13, 900, '#5a6a7a', ls=2))
    # expressions
    s.append(T(1010, 140, 'EXPRESSIONS — YOU', 17, 900, '#8a8170', ls=2))
    exs = ['neutral', 'joy', 'afraid', 'angry', 'sad', 'smirk']
    for i, ex in enumerate(exs):
        col, row = i % 2, i // 2
        x = 1140 + col * 300; y = 300 + row * 245
        s.append(f'<rect x="{x-130}" y="{y-140}" width="260" height="225" rx="14" fill="#ffffff" stroke="#ded5c4"/>')
        s.append(f'<g transform="translate({x},{y-22}) scale(116) translate(0,{-HC[1]})">{head(you, st, ex)}</g>')
        s.append(T(x, y + 70, ex.upper(), 16, 900, '#6b655b', 'middle', 2))
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{Hh}" viewBox="0 0 {W} {Hh}">{"".join(s)}</svg>'

if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    for k in STYLES:
        (OUT / f'sheet_{k}.svg').write_text(sheet(k))
    print('wrote', [f'sheet_{k}.svg' for k in STYLES])
