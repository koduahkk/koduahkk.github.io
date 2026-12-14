"""Drawing library for clean "what-if" stick-figure explainer videos (pycairo).

Everything is drawn in pixels on a cairo context. A character's unit ``u`` is
H/1000 * scale, so the same storyboard renders at any resolution.
"""
import math, random, colorsys
import cairo

# ---------------------------------------------------------------- palette
INK = (0.07, 0.07, 0.08)          # character black
RIM = (0.93, 0.64, 0.24)          # amber rim light around every character
WHITE = (1, 1, 1)
NAVY = (0.15, 0.17, 0.29)         # info-card background
YELLOW = (0.98, 0.78, 0.25)       # keyword highlight on cards
RED = (0.80, 0.18, 0.20)
GREEN = (0.45, 0.85, 0.35)
SWEAT = (0.55, 0.80, 0.98)
FONT = "Inter"


def hexc(c):
    if isinstance(c, (tuple, list)):
        return tuple(c)
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) / 255 for i in (0, 2, 4))


def shade(c, f):
    h, l, s = colorsys.rgb_to_hls(*c)
    return colorsys.hls_to_rgb(h, max(0, min(1, l * f)), s)


def ease(t):          # easeInOutCubic
    t = max(0.0, min(1.0, t))
    return 4 * t ** 3 if t < .5 else 1 - (-2 * t + 2) ** 3 / 2


def pop(t, dur=0.35):  # 0 -> overshoot -> 1 scale for pop-ins
    if t <= 0:
        return 1e-3
    if t >= dur:
        return 1.0
    x = t / dur
    c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2


def rrect(ctx, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    ctx.close_path()


def sf_show(ctx, txt):
    ctx.show_text(txt)
    ctx.new_path()


def font(ctx, size, bold=True):
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL,
                         cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)


def text_w(ctx, s):
    return ctx.text_extents(s).x_advance


def draw_rich(ctx, cx, y, text, size, base=WHITE, accent=YELLOW, align="center"):
    """Text where *word* segments are drawn in the accent colour."""
    font(ctx, size)
    parts, acc = [], False
    for i, seg in enumerate(text.split("*")):
        if seg:
            parts.append((seg, i % 2 == 1))
    total = sum(text_w(ctx, s) for s, _ in parts)
    x = cx - total / 2 if align == "center" else cx
    for s, a in parts:
        ctx.set_source_rgb(*(accent if a else base))
        ctx.move_to(x, y)
        sf_show(ctx, s)
        x += text_w(ctx, s)


def wrap(ctx, text, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if cur and text_w(ctx, t) > maxw:
            lines.append(cur)
            cur = w
        else:
            cur = t
    if cur:
        lines.append(cur)
    return lines


# ================================================================ CHARACTER
EXPR = {
    #          brow_tilt  brow_lift  eye_h  mouth        lids
    "neutral": (0.0, 0.0, 1.0, "line", 0.0),
    "happy":   (-0.1, 0.15, 1.0, "smile", 0.0),
    "grin":    (-0.1, 0.2, 0.0, "grin", 0.0),     # closed happy eyes
    "smug":    (0.15, -0.05, 1.0, "smirk", 0.5),
    "angry":   (0.55, -0.2, 1.0, "frown", 0.25),
    "worried": (-0.45, 0.2, 1.0, "wavy", 0.0),
    "shocked": (-0.2, 0.45, 1.3, "o", 0.0),
    "sad":     (-0.5, 0.1, 1.0, "frown", 0.2),
    "nervous": (-0.4, 0.15, 1.0, "wavy", 0.0),
    "blank":   (0.0, 0.0, 1.0, "line", 0.35),
    "talk":    (0.0, 0.1, 1.0, "talk", 0.0),
}

POSES = {
    # (left upper, left fore, right upper, right fore) arm angles, degrees from straight down,
    # positive = toward facing direction
    "stand":   (-12, -6, 12, 6),
    "point":   (-12, -6, 90, 90),
    "wave":    (-12, -6, 70, 150),
    "shrug":   (-55, -110, 55, 110),
    "hands_up": (-150, -170, 150, 170),
    "hips":    (-40, 30, 40, -30),
    "think":   (-12, -6, 30, 160),
    "present": (-12, -6, 60, 75),
    "sit":     (-10, 45, 10, 45),
    "hold":    (-25, 60, 25, 60),
}


class Character:
    def __init__(self, name, spec):
        self.name = name
        s = spec or {}
        self.hair = s.get("hair", "bald")
        self.hair_color = hexc(s.get("hair_color", "#4a2c1d"))
        self.shirt = hexc(s.get("shirt", "#8fb3e0"))
        self.jacket = hexc(s["jacket"]) if s.get("jacket") else None
        self.tie = hexc(s["tie"]) if s.get("tie") else None
        self.pants = hexc(s["pants"]) if s.get("pants") else INK
        self.hat_color = hexc(s.get("hat_color", "#2b3a67"))
        self.glasses = s.get("glasses", False)
        self.skirt = s.get("skirt", False)
        self.seed = sum(map(ord, name))

    # -------------------------------------------------------------- helpers
    def _limb(self, ctx, pts, w, color):
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.set_line_width(w)
        ctx.set_source_rgb(*color)
        ctx.move_to(*pts[0])
        for p in pts[1:]:
            ctx.line_to(*p)
        ctx.stroke()

    def _arm(self, sx, sy, a1, a2, L):
        r1, r2 = math.radians(a1), math.radians(a2)
        ex, ey = sx + math.sin(r1) * L, sy + math.cos(r1) * L
        hx, hy = ex + math.sin(r2) * L * 0.95, ey + math.cos(r2) * L * 0.95
        return (sx, sy), (ex, ey), (hx, hy)

    # -------------------------------------------------------------- draw
    def draw(self, ctx, x, y, u, t=0.0, pose="stand", face="neutral", facing=1,
             talking=False, walk=0.0, sweat=False, mark=None, sitting=False,
             blink=True, crop_body=False, tag=None, tag_to=None, tag_at=1.0):
        """x, y = feet position in px. u = px per unit (head radius = 42u)."""
        ctx.new_path()
        bob = math.sin(t * 2.2 + self.seed) * 1.2 * u
        for outline in (True, False):
            ctx.save()
            ctx.translate(x, y)
            ctx.scale(facing, 1)
            self._body(ctx, u, t, pose, face, talking, walk, outline, bob, sitting, blink)
            ctx.restore()
        hx, hy = x, y + (-300 * u if not sitting else -240 * u) + bob
        if sweat:
            ph = (t * 0.6) % 1
            dy = ph * 22 * u
            ctx.save()
            ctx.translate(hx + facing * 40 * u, hy - 28 * u + dy)
            ctx.set_source_rgba(*SWEAT, 1 - ph * 0.6)
            ctx.move_to(0, -11 * u)
            ctx.curve_to(7 * u, 0, 7 * u, 8 * u, 0, 8 * u)
            ctx.curve_to(-7 * u, 8 * u, -7 * u, 0, 0, -11 * u)
            ctx.fill()
            ctx.restore()
        top = hy - 70 * u
        if tag is not None:
            self._tag(ctx, hx, hy - 78 * u, u, str(tag), None if tag_to is None else str(tag_to), tag_at, t)
            top = hy - 150 * u
        if mark:
            self._mark(ctx, hx, top, u, mark, t)

    def _tag(self, ctx, x, y, u, a, b, at, t):
        """Floating number tag above the head; flips from a to b at time `at` (shot-relative)."""
        ctx.new_path()
        H = ctx.get_target().get_height()
        k = min(u, H / 1000 * 2.6)            # don't let close-ups blow the tag up too far
        val = a if (b is None or t < at) else b
        flip = 1.0 if b is None else max(0.03, min(1.0, abs(t - at) / 0.18))
        try:
            n = float(val.replace(",", "").rstrip("MK+"))
        except ValueError:
            n = 1
        glow = GREEN if n == 0 else (RED if (n > 2 or val.endswith(("M", "K"))) else YELLOW)
        font(ctx, 30 * k)
        w = text_w(ctx, val) + 34 * k
        h = 46 * k
        ctx.save(); ctx.translate(x, y - h / 2)
        ctx.scale(pop(t, 0.35), pop(t, 0.35) * flip)
        g = cairo.RadialGradient(0, 0, 0, 0, 0, w * 0.9)
        g.add_color_stop_rgba(0, *glow, 0.45); g.add_color_stop_rgba(1, *glow, 0)
        ctx.set_source(g); ctx.arc(0, 0, w * 0.9, 0, 7); ctx.fill()
        ctx.set_source_rgb(*hexc("#16182a")); rrect(ctx, -w / 2, -h / 2, w, h, h / 2); ctx.fill_preserve()
        ctx.set_source_rgb(*glow); ctx.set_line_width(3 * k); ctx.stroke()
        ctx.set_source_rgb(*WHITE); ctx.move_to(-text_w(ctx, val) / 2, 11 * k); sf_show(ctx, val)
        ctx.restore()

    def _mark(self, ctx, x, y, u, mark, t):
        ctx.new_path()
        ctx.save()
        k = pop(t, 0.3)
        ctx.translate(x, y)
        ctx.scale(k, k)
        if mark in ("?", "!", "?!", "!!", "??"):
            font(ctx, 46 * u)
            w = text_w(ctx, mark)
            ctx.move_to(-w / 2, 0)
            ctx.text_path(mark)
            ctx.set_source_rgb(*WHITE)
            ctx.set_line_width(6 * u)
            ctx.stroke_preserve()
            ctx.set_source_rgb(*RED)
            ctx.fill()
        elif mark == "anger":
            ctx.set_source_rgb(*RED)
            ctx.set_line_width(4 * u)
            for a in (0, 90, 180, 270):
                ctx.save()
                ctx.translate(28 * u, 10 * u)
                ctx.rotate(math.radians(a))
                ctx.move_to(4 * u, 4 * u)
                ctx.line_to(12 * u, 12 * u)
                ctx.stroke()
                ctx.restore()
        elif mark == "heart":
            ctx.set_source_rgb(0.9, 0.25, 0.35)
            s = 10 * u
            ctx.move_to(0, s)
            ctx.curve_to(-2.2 * s, -0.6 * s, -0.8 * s, -2 * s, 0, -0.8 * s)
            ctx.curve_to(0.8 * s, -2 * s, 2.2 * s, -0.6 * s, 0, s)
            ctx.fill()
        elif mark == "dots":
            ctx.set_source_rgb(*WHITE)
            for i in range(3):
                ctx.arc((i - 1) * 12 * u, 0, 3.5 * u, 0, 7)
                ctx.fill()
        ctx.restore()

    def _body(self, ctx, u, t, pose, face, talking, walk, outline, bob, sitting, blink):
        o = 3.2 * u if outline else 0.0     # outline grows every part, drawn in RIM first
        col = (lambda c: RIM) if outline else (lambda c: c)
        limb_w = 8 * u + 2 * o
        hip_y = -150 * u if not sitting else -95 * u
        sh_y = -255 * u + bob if not sitting else -200 * u + bob
        head_y = sh_y - 48 * u
        # ---- legs
        sw = math.sin(walk * 2 * math.pi) * 28 if walk else 0
        if sitting:
            legs = [[(-9 * u, hip_y), (30 * u, hip_y), (30 * u, 0)], [(9 * u, hip_y), (45 * u, hip_y), (45 * u, 0)]]
        else:
            legs = []
            for side, ph in ((-1, 1), (1, -1)):
                a = math.radians(sw * ph)
                kx = side * 7 * u + math.sin(a) * 75 * u
                fx = kx + math.sin(a * 0.6) * 75 * u
                legs.append([(side * 8 * u, hip_y), (kx, hip_y + 75 * u), (fx, 0)])
        for leg in legs:
            self._limb(ctx, leg, limb_w, col(self.pants))
            fx, fy = leg[-1]
            self._limb(ctx, [(fx - 2 * u, fy), (fx + 10 * u, fy)], limb_w + 2 * u, col(INK))
        if self.skirt and not sitting:
            ctx.set_source_rgb(*col(self.jacket or self.shirt))
            ctx.move_to(-22 * u - o, hip_y - 5 * u)
            ctx.line_to(22 * u + o, hip_y - 5 * u)
            ctx.line_to(30 * u + o, hip_y + 50 * u + o)
            ctx.line_to(-30 * u - o, hip_y + 50 * u + o)
            ctx.close_path()
            ctx.fill()
        # ---- torso
        tw = 44 * u
        rrect(ctx, -tw / 2 - o, sh_y - 6 * u - o, tw + 2 * o, (hip_y - sh_y) + 12 * u + 2 * o, 12 * u)
        ctx.set_source_rgb(*col(self.shirt))
        ctx.fill()
        if not outline:
            if self.jacket:
                ctx.set_source_rgb(*self.jacket)
                for s in (-1, 1):
                    ctx.move_to(s * tw / 2, sh_y - 6 * u)
                    ctx.line_to(s * 5 * u, sh_y - 6 * u)
                    ctx.line_to(s * 3 * u, hip_y + 6 * u)
                    ctx.line_to(s * tw / 2, hip_y + 6 * u)
                    ctx.close_path()
                    ctx.fill()
            if self.tie:
                ctx.set_source_rgb(*self.tie)
                ctx.move_to(-3.5 * u, sh_y - 4 * u)
                ctx.line_to(3.5 * u, sh_y - 4 * u)
                ctx.line_to(4.5 * u, sh_y + 45 * u)
                ctx.line_to(0, sh_y + 52 * u)
                ctx.line_to(-4.5 * u, sh_y + 45 * u)
                ctx.close_path()
                ctx.fill()
        # ---- arms (sleeve-coloured upper arm, ink forearm)
        a = POSES.get(pose, POSES["stand"])
        swing = math.sin(walk * 2 * math.pi) * 18 if walk else 0
        L = 62 * u
        sleeve = self.jacket or self.shirt
        for side, (u_ang, f_ang) in ((-1, (a[0] - swing, a[1] - swing)), (1, (a[2] + swing, a[3] + swing))):
            s, e, h = self._arm(side * (tw / 2 - 4 * u), sh_y + 4 * u, u_ang, f_ang, L)
            self._limb(ctx, [s, e], limb_w + 3 * u, col(sleeve))
            self._limb(ctx, [e, h], limb_w, col(INK))
            ctx.arc(h[0], h[1], 6.5 * u + o, 0, 7)
            ctx.set_source_rgb(*col(INK))
            ctx.fill()
        # ---- head + hair
        R = 42 * u
        self._hair(ctx, R, head_y, u, o, col, back=True)
        ctx.arc(0, head_y, R + o, 0, 2 * math.pi)
        ctx.set_source_rgb(*col(INK))
        ctx.fill()
        self._hair(ctx, R, head_y, u, o, col, back=False)
        if not outline:
            self._face(ctx, R, head_y, u, t, face, talking, blink)

    def _hair(self, ctx, R, hy, u, o, col, back):
        h = self.hair
        if back and h in ("long", "ponytail"):
            ctx.set_source_rgb(*col(self.hair_color))
            if h == "long":
                rrect(ctx, -R * 1.12 - o, hy - R * 0.9 - o, R * 2.24 + 2 * o, R * 2.25 + 2 * o, R * 0.9)
            else:
                ctx.arc(-R * 0.95, hy - R * 0.2, R * 0.42 + o, 0, 7)
            ctx.fill()
            return
        if back:
            return
        ctx.set_source_rgb(*col(INK if h in ("curly", "bun", "spiky", "afro") else self.hair_color))
        rnd = random.Random(self.seed)
        if h in ("curly", "afro"):
            n, rr = (11, 0.33) if h == "curly" else (14, 0.42)
            for i in range(n):
                ang = math.pi + math.pi * i / (n - 1) * 1.0
                ang = math.radians(195) + (math.radians(150) * i / (n - 1))
                r = R * (rr + rnd.uniform(-0.04, 0.04))
                cx = math.cos(ang) * R * 0.95
                cy = hy + math.sin(ang) * R * 0.95
                ctx.arc(cx, cy, r + o, 0, 7)
                ctx.fill()
        elif h == "bun":
            ctx.arc(0, hy - R * 1.05, R * 0.33 + o, 0, 7)
            ctx.fill()
        elif h == "spiky":
            for i in range(9):
                ang = math.radians(195 + 150 * i / 8)
                bx, by = math.cos(ang) * R * 0.85, hy + math.sin(ang) * R * 0.85
                tx, ty = math.cos(ang) * R * 1.45, hy + math.sin(ang) * R * 1.45
                px, py = -math.sin(ang) * R * 0.22, math.cos(ang) * R * 0.22
                ctx.move_to(bx + px, by + py)
                ctx.line_to(tx, ty)
                ctx.line_to(bx - px, by - py)
                ctx.close_path()
                ctx.fill()
        elif h == "long":
            ctx.set_source_rgb(*col(self.hair_color))
            ctx.arc(0, hy, R + o + 1, math.radians(190), math.radians(350))
            ctx.close_path()
            ctx.fill()
        elif h == "cap":
            ctx.set_source_rgb(*col(self.hat_color))
            ctx.arc(0, hy - R * 0.25, R * 0.98 + o, math.pi, 2 * math.pi)
            ctx.close_path()
            ctx.fill()
            rrect(ctx, 0, hy - R * 0.35 - o, R * 1.5 + o, R * 0.22 + 2 * o, R * 0.1)
            ctx.fill()
        elif h == "fedora":
            ctx.set_source_rgb(*col(self.hat_color))
            rrect(ctx, -R * 1.45 - o, hy - R * 0.85 - o, R * 2.9 + 2 * o, R * 0.2 + 2 * o, R * 0.1)
            ctx.fill()
            rrect(ctx, -R * 0.8 - o, hy - R * 1.55 - o, R * 1.6 + 2 * o, R * 0.8 + 2 * o, R * 0.25)
            ctx.fill()

    def _face(self, ctx, R, hy, u, t, face, talking, blink):
        ctx.new_path()
        bt, bl, eh, mouth, lids = EXPR.get(face, EXPR["neutral"])
        fx = 6 * u                                   # features shifted toward facing side
        ey = hy - 2 * u
        ctx.set_source_rgb(*WHITE)
        # blink: 120 ms every ~3.7 s, desynchronised per character
        is_blink = blink and ((t + self.seed * 0.37) % 3.7) < 0.12
        for s in (-1, 1):
            ex = fx + s * 15 * u
            if eh == 0.0 or is_blink:
                ctx.set_line_width(3.2 * u)
                ctx.set_line_cap(cairo.LINE_CAP_ROUND)
                if eh == 0.0:
                    ctx.arc(ex, ey + 3 * u, 6 * u, math.pi * 1.1, math.pi * 1.9)
                else:
                    ctx.move_to(ex - 6 * u, ey)
                    ctx.line_to(ex + 6 * u, ey)
                ctx.stroke()
            else:
                ctx.save()
                ctx.translate(ex, ey)
                ctx.scale(6.5 * u, 8.5 * u * eh)
                ctx.arc(0, 0, 1, 0, 7)
                ctx.restore()
                ctx.fill()
                ctx.set_source_rgb(*INK)
                ctx.arc(ex + 1.5 * u, ey + 1 * u, 2.6 * u, 0, 7)
                ctx.fill()
                if lids:
                    ctx.rectangle(ex - 8 * u, ey - 10 * u * eh, 16 * u, 17 * u * eh * lids)
                    ctx.fill()
                ctx.set_source_rgb(*WHITE)
            # brows
            ctx.set_line_width(3.6 * u)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            by = ey - 15 * u * (eh if eh else 1) - bl * 10 * u
            inner = -s * bt * 6 * u
            ctx.move_to(ex - s * 8 * u, by + s * 0 - (-inner if s > 0 else -inner) * 0)
            ctx.move_to(ex + s * 8 * u, by)            # outer end
            ctx.line_to(ex - s * 6 * u, by + bt * 6 * u)  # inner end (down when angry)
            ctx.stroke()
        if self.glasses:
            ctx.set_line_width(2.4 * u)
            for s in (-1, 1):
                ctx.arc(fx + s * 15 * u, ey, 11 * u, 0, 7)
                ctx.stroke()
            ctx.move_to(fx - 4 * u, ey)
            ctx.line_to(fx + 4 * u, ey)
            ctx.stroke()
        # mouth
        my = hy + 20 * u
        if talking and mouth not in ("o",):
            mouth = "open" if int(t * 9 + self.seed) % 2 == 0 else "small"
        ctx.set_line_width(3.4 * u)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        if mouth == "line":
            ctx.move_to(fx - 7 * u, my)
            ctx.line_to(fx + 7 * u, my)
            ctx.stroke()
        elif mouth == "smile":
            ctx.arc(fx, my - 8 * u, 10 * u, math.radians(30), math.radians(150))
            ctx.stroke()
        elif mouth == "grin":
            ctx.move_to(fx - 12 * u, my - 3 * u)
            ctx.line_to(fx + 12 * u, my - 3 * u)
            ctx.arc(fx, my - 3 * u, 12 * u, 0, math.pi)
            ctx.fill()
        elif mouth == "smirk":
            ctx.move_to(fx - 6 * u, my + 1 * u)
            ctx.curve_to(fx, my + 3 * u, fx + 6 * u, my + 1 * u, fx + 10 * u, my - 4 * u)
            ctx.stroke()
        elif mouth == "frown":
            ctx.arc(fx, my + 10 * u, 9 * u, math.radians(215), math.radians(325))
            ctx.stroke()
        elif mouth == "wavy":
            ctx.move_to(fx - 10 * u, my)
            for i in range(4):
                ctx.line_to(fx - 10 * u + (i + 1) * 5 * u, my + (3 if i % 2 == 0 else -3) * u)
            ctx.stroke()
        elif mouth in ("o", "open"):
            ctx.save()
            ctx.translate(fx, my + 1 * u)
            ctx.scale(6 * u, 7.5 * u if mouth == "o" else 6 * u)
            ctx.arc(0, 0, 1, 0, 7)
            ctx.restore()
            ctx.set_line_width(3 * u)
            ctx.stroke()
        elif mouth == "small":
            ctx.move_to(fx - 5 * u, my)
            ctx.line_to(fx + 5 * u, my)
            ctx.stroke()


# ================================================================ BACKGROUNDS
def _grad(ctx, W, H, stops, x0=0, y0=0, x1=0, y1=None):
    g = cairo.LinearGradient(x0, y0, x1, H if y1 is None else y1)
    for o, c in stops:
        g.add_color_stop_rgb(o, *hexc(c))
    ctx.set_source(g)


def _skyline(ctx, x0, x1, base, top, color, rnd, lit=None, win=None):
    x = x0
    while x < x1:
        w = rnd.uniform(0.035, 0.07) * (x1 - x0) * 1.4
        h = rnd.uniform(0.35, 1.0) * (base - top)
        ctx.set_source_rgb(*hexc(color))
        ctx.rectangle(x, base - h, w - 3, h)
        ctx.fill()
        if win:
            ctx.set_source_rgba(*hexc(win), 0.55)
            for wy in range(int(base - h + 8), int(base - 6), 11):
                for wx in range(int(x + 5), int(x + w - 8), 9):
                    if lit is None or rnd.random() < lit:
                        ctx.rectangle(wx, wy, 4, 5)
            ctx.fill()
        x += w


def bg_office(ctx, W, H, rnd):
    _grad(ctx, W, H, [(0, "#ececee"), (1, "#d3d5d8")]); ctx.paint()
    wx0, wx1, wy0, wy1 = W * 0.14, W * 0.97, H * 0.03, H * 0.66
    _grad(ctx, W, H, [(0, "#78acdf"), (1, "#c5dcf2")], y0=wy0, y1=wy1)
    ctx.rectangle(wx0, wy0, wx1 - wx0, wy1 - wy0); ctx.fill()
    ctx.save(); ctx.rectangle(wx0, wy0, wx1 - wx0, wy1 - wy0); ctx.clip()
    _skyline(ctx, wx0 - 20, wx1, wy1, wy0 + H * 0.12, "#5d79a3", rnd, lit=0.5, win="#a9c3e6")
    ctx.restore()
    ctx.set_source_rgb(*hexc("#b9bcc1"))
    for i in range(5):
        x = wx0 + (wx1 - wx0) * i / 4
        ctx.rectangle(x - 4, wy0, 8, wy1 - wy0); ctx.fill()
    ctx.rectangle(wx0, wy0 - 6, wx1 - wx0, 10); ctx.fill()
    _grad(ctx, W, H, [(0, "#9fa2a7"), (1, "#8a8d92")], y0=H * 0.68); ctx.rectangle(0, H * 0.68, W, H); ctx.fill()
    ctx.set_source_rgb(*hexc("#c7c9cc")); ctx.rectangle(0, H * 0.66, W, H * 0.02); ctx.fill()


def bg_street(ctx, W, H, rnd):
    _grad(ctx, W, H, [(0, "#9fc3e6"), (0.55, "#e9dcc4"), (1, "#e7cfa9")]); ctx.paint()
    ctx.set_source_rgba(*hexc("#c9b89c"), 0.8)
    for i in range(14):
        x = rnd.uniform(0, W); r = rnd.uniform(0.04, 0.08) * W
        ctx.arc(x, H * 0.64, r, math.pi, 2 * math.pi); ctx.fill()
    # fence
    ctx.set_source_rgb(*hexc("#5b4e45"))
    ctx.rectangle(0, H * 0.555, W, 5); ctx.fill()
    ctx.rectangle(0, H * 0.635, W, 5); ctx.fill()
    for x in range(0, W, max(6, W // 140)):
        ctx.rectangle(x, H * 0.55, 2.5, H * 0.1); ctx.fill()
    # house
    hx, hw = -W * 0.02, W * 0.3
    ctx.set_source_rgb(*hexc("#e6d2b0")); ctx.rectangle(hx, H * 0.32, hw, H * 0.36); ctx.fill()
    ctx.set_source_rgb(*hexc("#a8865f")); ctx.move_to(hx - 20, H * 0.33); ctx.line_to(hx + hw / 2, H * 0.22)
    ctx.line_to(hx + hw + 20, H * 0.33); ctx.close_path(); ctx.fill()
    ctx.set_source_rgb(*hexc("#8a5a3b")); ctx.rectangle(hx + hw * 0.55, H * 0.43, hw * 0.18, H * 0.25); ctx.fill()
    ctx.set_source_rgb(*hexc("#f3e2c4")); ctx.rectangle(hx + hw * 0.58, H * 0.46, hw * 0.12, H * 0.08); ctx.fill()
    # lamp
    ctx.set_source_rgb(*hexc("#3b3b40")); ctx.rectangle(W * 0.42, H * 0.38, 5, H * 0.3); ctx.fill()
    ctx.set_source_rgb(*hexc("#fde7a6")); ctx.arc(W * 0.42 + 2, H * 0.38, 9, 0, 7); ctx.fill()
    # pavement
    _grad(ctx, W, H, [(0, "#d6b58f"), (1, "#c49c74")], y0=H * 0.68); ctx.rectangle(0, H * 0.68, W, H); ctx.fill()


def bg_kitchen(ctx, W, H, rnd):
    _grad(ctx, W, H, [(0, "#d98d4f"), (1, "#c97a3d")]); ctx.paint()
    ctx.set_source_rgb(*hexc("#e7a568")); ctx.rectangle(W * 0.3, H * 0.12, W * 0.18, H * 0.08); ctx.fill()
    ctx.set_source_rgb(*hexc("#3b3557")); rrect(ctx, W * 0.6, H * 0.14, W * 0.17, H * 0.2, 6); ctx.fill()
    ctx.set_source_rgb(*hexc("#e8d8b8")); ctx.arc(W * 0.7, H * 0.19, 9, 0, 7); ctx.fill()
    ctx.set_source_rgb(*hexc("#f1e3c6")); rrect(ctx, W * 0.07, H * 0.34, W * 0.1, H * 0.4, 8); ctx.fill()
    ctx.set_source_rgb(*hexc("#f6eed9")); ctx.rectangle(W * 0.25, H * 0.48, W * 0.7, H * 0.06); ctx.fill()
    ctx.set_source_rgb(*hexc("#b86a32")); ctx.rectangle(W * 0.25, H * 0.54, W * 0.7, H * 0.18); ctx.fill()
    ctx.set_source_rgb(*hexc("#f4efe6")); ctx.arc(W * 0.08, H * 0.12, H * 0.04, 0, 7); ctx.fill()
    _grad(ctx, W, H, [(0, "#a8622f"), (1, "#8e5126")], y0=H * 0.72); ctx.rectangle(0, H * 0.72, W, H); ctx.fill()


def bg_city(ctx, W, H, rnd):
    _grad(ctx, W, H, [(0, "#2d3561"), (0.55, "#8e6c8a"), (1, "#f0a96b")], y1=H * 0.75); ctx.paint()
    _skyline(ctx, -10, W, H * 0.78, H * 0.25, "#2a2f55", rnd, lit=0.35, win="#ffd98a")
    _grad(ctx, W, H, [(0, "#2f3d63"), (1, "#1f2846")], y0=H * 0.78); ctx.rectangle(0, H * 0.78, W, H); ctx.fill()


def bg_card(ctx, W, H, rnd):
    g = cairo.RadialGradient(W / 2, H * 0.45, 0, W / 2, H * 0.45, W * 0.75)
    g.add_color_stop_rgb(0, *hexc("#2f355a")); g.add_color_stop_rgb(1, *hexc("#1d2140"))
    ctx.set_source(g); ctx.paint()


def bg_paper(ctx, W, H, rnd):
    ctx.set_source_rgb(*hexc("#f1efea")); ctx.paint()
    for _ in range(int(W * H / 900)):
        ctx.set_source_rgba(0, 0, 0, rnd.uniform(0.01, 0.04))
        ctx.rectangle(rnd.uniform(0, W), rnd.uniform(0, H), 1.5, 1.5)
    ctx.fill()


def bg_warm(ctx, W, H, rnd):
    g = cairo.RadialGradient(W / 2, H / 2, 0, W / 2, H / 2, W * 0.7)
    g.add_color_stop_rgb(0, *hexc("#f6c27c")); g.add_color_stop_rgb(1, *hexc("#df8f46"))
    ctx.set_source(g); ctx.paint()


def bg_night(ctx, W, H, rnd):
    _grad(ctx, W, H, [(0, "#121a33"), (1, "#0b1022")]); ctx.paint()
    for _ in range(14):
        ctx.set_source_rgba(0.6, 0.7, 1.0, rnd.uniform(0.04, 0.12))
        ctx.arc(rnd.uniform(0, W), rnd.uniform(0, H * 0.7), rnd.uniform(0.03, 0.09) * H, 0, 7); ctx.fill()
    ctx.set_source_rgb(*hexc("#151c33")); ctx.rectangle(0, H * 0.72, W, H); ctx.fill()


BACKGROUNDS = {"office": (bg_office, 1.2), "street": (bg_street, 1.0), "kitchen": (bg_kitchen, 7),
               "city": (bg_city, 0.6), "card": (bg_card, 0), "paper": (bg_paper, 0),
               "warm": (bg_warm, 0), "night": (bg_night, 3)}
GROUND = {"office": 0.88, "street": 0.86, "kitchen": 0.9, "city": 0.86, "night": 0.86,
          "card": 0.8, "paper": 0.8, "warm": 0.9}


# ================================================================ PROPS
def prop(ctx, kind, x, y, u, t=0.0, text=None):
    """x, y = floor contact point (bottom centre)."""
    ctx.new_path()
    if kind == "table":
        ctx.set_source_rgb(*hexc("#7a4a2a"))
        ctx.rectangle(x - 120 * u, y - 125 * u, 240 * u, 12 * u); ctx.fill()
        for s in (-1, 1):
            ctx.rectangle(x + s * 105 * u - 5 * u, y - 115 * u, 10 * u, 115 * u); ctx.fill()
    elif kind == "papers":
        for i in range(7):
            ctx.set_source_rgb(*(hexc("#fbfaf6") if i % 2 else hexc("#dcdad3")))
            ctx.rectangle(x - 50 * u, y - (i + 1) * 6 * u, 100 * u, 6 * u); ctx.fill()
    elif kind == "desk":
        ctx.set_source_rgb(*hexc("#7a4a2a")); ctx.rectangle(x - 80 * u, y - 95 * u, 160 * u, 9 * u); ctx.fill()
        for s in (-1, 1):
            ctx.rectangle(x + s * 70 * u - 4 * u, y - 86 * u, 8 * u, 86 * u); ctx.fill()
        ctx.set_source_rgb(*hexc("#2d2f36")); rrect(ctx, x - 32 * u, y - 160 * u, 64 * u, 46 * u, 4 * u); ctx.fill()
        ctx.set_source_rgb(*hexc("#f4f1e8")); ctx.rectangle(x - 28 * u, y - 156 * u, 56 * u, 38 * u); ctx.fill()
        ctx.set_source_rgb(*hexc("#2d2f36")); ctx.rectangle(x - 3 * u, y - 114 * u, 6 * u, 19 * u); ctx.fill()
        ctx.set_source_rgb(*hexc("#9b8fd1")); rrect(ctx, x + 10 * u, y - 70 * u, 40 * u, 40 * u, 6 * u); ctx.fill()
    elif kind == "bench":
        ctx.set_source_rgb(*hexc("#3e4047"))
        ctx.rectangle(x - 260 * u, y - 95 * u, 520 * u, 9 * u); ctx.fill()
        for s in (-1, 0, 1):
            ctx.rectangle(x + s * 230 * u - 4 * u, y - 86 * u, 8 * u, 86 * u); ctx.fill()
    elif kind == "board":
        ctx.set_source_rgb(*hexc("#3a3a40")); ctx.rectangle(x - 4 * u, y - 260 * u, 8 * u, 260 * u); ctx.fill()
        ctx.set_source_rgb(*hexc("#2b2b30")); rrect(ctx, x - 165 * u, y - 455 * u, 330 * u, 225 * u, 4 * u); ctx.fill()
        ctx.set_source_rgb(*hexc("#fbfaf5")); ctx.rectangle(x - 158 * u, y - 448 * u, 316 * u, 211 * u); ctx.fill()
        ctx.set_source_rgb(*INK); font(ctx, 16 * u)
        lbl = (text or "NEW STRATEGY").upper()
        ctx.move_to(x - text_w(ctx, lbl) / 2, y - 420 * u); sf_show(ctx, lbl)
        k = ease(t / 1.5)
        pts = [(-130, -265), (-60, -290), (10, -305), (70, -335), (130, -380)]
        ctx.set_source_rgb(*hexc("#2e9b4f")); ctx.set_line_width(3 * u)
        n = 1 + k * (len(pts) - 1)
        ctx.move_to(x + pts[0][0] * u, y + pts[0][1] * u)
        for i in range(1, len(pts)):
            f = min(1, max(0, n - i))
            if f <= 0:
                break
            px = pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * f
            py = pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * f
            ctx.line_to(x + px * u, y + py * u)
        ctx.stroke()
    elif kind == "gift":
        ctx.set_source_rgb(*hexc("#d24b4b")); ctx.rectangle(x - 30 * u, y - 55 * u, 60 * u, 55 * u); ctx.fill()
        ctx.set_source_rgb(*hexc("#3fa27a")); ctx.rectangle(x - 5 * u, y - 55 * u, 10 * u, 55 * u); ctx.fill()
        ctx.rectangle(x - 34 * u, y - 62 * u, 68 * u, 10 * u); ctx.fill()
    elif kind == "dinner_table":
        ctx.set_source_rgb(*hexc("#f4ecdc")); ctx.rectangle(x - 260 * u, y - 110 * u, 520 * u, 50 * u); ctx.fill()
        ctx.set_source_rgb(*hexc("#7a4a2a"))
        for s in (-1, 1):
            ctx.rectangle(x + s * 240 * u - 5 * u, y - 60 * u, 10 * u, 60 * u); ctx.fill()
        ctx.set_source_rgb(*hexc("#ffffff"))
        for s in (-150, 0, 150):
            ctx.save(); ctx.translate(x + s * u, y - 112 * u); ctx.scale(30 * u, 6 * u); ctx.arc(0, 0, 1, 0, 7); ctx.restore(); ctx.fill()
    elif kind == "mirror":
        w, h = 200 * u, 420 * u
        ctx.set_source_rgb(*hexc("#c9a46a")); rrect(ctx, x - w / 2 - 12 * u, y - h - 12 * u, w + 24 * u, h + 24 * u, 14 * u); ctx.fill()
        g = cairo.LinearGradient(x - w / 2, y - h, x + w / 2, y)
        g.add_color_stop_rgb(0, *hexc("#a9c4d8")); g.add_color_stop_rgb(1, *hexc("#6f8fa8"))
        ctx.set_source(g); rrect(ctx, x - w / 2, y - h, w, h, 8 * u); ctx.fill()
        ctx.set_source_rgba(1, 1, 1, 0.25); ctx.move_to(x - w * 0.3, y - h); ctx.line_to(x - w * 0.1, y - h)
        ctx.line_to(x - w * 0.45, y - h * 0.4); ctx.line_to(x - w / 2, y - h * 0.4); ctx.close_path(); ctx.fill()
    elif kind == "bed":
        ctx.set_source_rgb(*hexc("#6b4a33")); ctx.rectangle(x - 230 * u, y - 170 * u, 18 * u, 170 * u); ctx.fill()
        ctx.set_source_rgb(*hexc("#f2ede3")); rrect(ctx, x - 215 * u, y - 95 * u, 440 * u, 45 * u, 10 * u); ctx.fill()
        ctx.set_source_rgb(*hexc("#5c7fb5")); rrect(ctx, x - 120 * u, y - 100 * u, 345 * u, 55 * u, 14 * u); ctx.fill()
        ctx.set_source_rgb(*hexc("#6b4a33")); ctx.rectangle(x - 215 * u, y - 50 * u, 440 * u, 50 * u); ctx.fill()
    elif kind == "door":
        ctx.set_source_rgb(*hexc("#8a5a3b")); ctx.rectangle(x - 45 * u, y - 230 * u, 90 * u, 230 * u); ctx.fill()
        ctx.set_source_rgb(*hexc("#e9c46a")); ctx.arc(x + 30 * u, y - 115 * u, 5 * u, 0, 7); ctx.fill()


# ================================================================ ICONS (info cards)
def icon(ctx, kind, cx, cy, s, t, text=None, color=None):
    """s = icon size px (about the height). t = seconds since shot start."""
    ctx.new_path()
    k = pop(t, 0.4)
    ctx.save(); ctx.translate(cx, cy); ctx.scale(k, k)
    c = hexc(color) if color else None
    if kind == "vial":
        glow = cairo.RadialGradient(0, s * 0.1, 0, 0, s * 0.1, s * 0.7)
        glow.add_color_stop_rgba(0, *GREEN, 0.45 + 0.1 * math.sin(t * 4)); glow.add_color_stop_rgba(1, *GREEN, 0)
        ctx.set_source(glow); ctx.arc(0, s * 0.1, s * 0.7, 0, 7); ctx.fill()
        rrect(ctx, -s * 0.12, -s * 0.45, s * 0.24, s * 0.9, s * 0.12)
        ctx.set_source_rgba(1, 1, 1, 0.25); ctx.fill_preserve(); ctx.set_source_rgba(1, 1, 1, 0.6); ctx.set_line_width(s * 0.02); ctx.stroke()
        rrect(ctx, -s * 0.1, -s * 0.12, s * 0.2, s * 0.55, s * 0.1); ctx.set_source_rgb(*(c or GREEN)); ctx.fill()
        ctx.set_source_rgb(*hexc("#7b5a3a")); ctx.rectangle(-s * 0.13, -s * 0.52, s * 0.26, s * 0.1); ctx.fill()
    elif kind == "hourglass":
        ctx.rotate(math.sin(t * 1.5) * 0.06)
        ctx.set_source_rgb(*hexc("#4a4f6e"))
        for sy in (-1, 1):
            ctx.rectangle(-s * 0.3, sy * s * 0.48 - s * 0.03, s * 0.6, s * 0.06)
        ctx.fill()
        ctx.set_source_rgba(1, 1, 1, 0.85); ctx.set_line_width(s * 0.03)
        ctx.move_to(-s * 0.22, -s * 0.45); ctx.line_to(s * 0.22, -s * 0.45); ctx.line_to(s * 0.03, 0)
        ctx.line_to(s * 0.22, s * 0.45); ctx.line_to(-s * 0.22, s * 0.45); ctx.line_to(-s * 0.03, 0); ctx.close_path(); ctx.stroke()
        f = (t % 4) / 4
        ctx.set_source_rgb(*YELLOW)
        top = s * 0.38 * (1 - f)
        ctx.move_to(-top * 0.5, -top); ctx.line_to(top * 0.5, -top); ctx.line_to(0, -s * 0.02); ctx.close_path(); ctx.fill()
        bot = s * 0.38 * f + s * 0.05
        ctx.move_to(-bot * 0.55, s * 0.44); ctx.line_to(bot * 0.55, s * 0.44); ctx.line_to(0, s * 0.44 - bot); ctx.close_path(); ctx.fill()
    elif kind == "gears":
        for gx, gy, r, sp, col in ((-0.15, 0.05, 0.28, 1, "#8a8fa8"), (0.22, -0.15, 0.17, -1.6, "#a6abc2"), (0.2, 0.26, 0.2, -1.4, "#f0a23b")):
            ctx.save(); ctx.translate(gx * s, gy * s); ctx.rotate(t * sp * 0.8)
            ctx.set_source_rgb(*hexc(col))
            for i in range(8):
                ctx.save(); ctx.rotate(i * math.pi / 4); ctx.rectangle(-r * s * 0.18, -r * s * 1.18, r * s * 0.36, r * s * 0.4); ctx.restore()
            ctx.fill(); ctx.arc(0, 0, r * s, 0, 7); ctx.fill()
            ctx.set_source_rgb(*NAVY); ctx.arc(0, 0, r * s * 0.35, 0, 7); ctx.fill(); ctx.restore()
    elif kind == "gauge":
        for i, col in enumerate(("#4caf50", "#cddc39", "#ffc107", "#ff7043", "#e53935")):
            ctx.set_source_rgb(*hexc(col)); ctx.set_line_width(s * 0.09)
            a0 = math.pi + i * math.pi / 5
            ctx.arc(0, s * 0.2, s * 0.45, a0, a0 + math.pi / 5 + 0.01); ctx.stroke()
        v = ease(t / 1.6)
        a = math.pi + (0.15 + 0.8 * v) * math.pi + math.sin(t * 25) * 0.03 * v
        ctx.set_source_rgb(*WHITE); ctx.set_line_width(s * 0.025)
        ctx.move_to(0, s * 0.2); ctx.line_to(math.cos(a) * s * 0.42, s * 0.2 + math.sin(a) * s * 0.42); ctx.stroke()
        ctx.arc(0, s * 0.2, s * 0.04, 0, 7); ctx.fill()
        if text:
            font(ctx, s * 0.1); ctx.move_to(-text_w(ctx, text.upper()) / 2, s * 0.42); sf_show(ctx, text.upper())
    elif kind == "crowd":
        n = 60
        col = c or WHITE
        for i in range(n):
            gx, gy = i % 15, i // 15
            ctx.set_source_rgb(*col)
            appear = pop(t - 0.012 * i, 0.25)
            if appear <= 1e-3:
                continue
            x0, y0 = (gx - 7) * s * 0.11, (gy - 1.5) * s * 0.2
            ctx.arc(x0, y0 - s * 0.05, s * 0.025 * appear, 0, 7); ctx.fill()
            rrect(ctx, x0 - s * 0.025, y0 - s * 0.02, s * 0.05 * appear, s * 0.08 * appear, s * 0.015); ctx.fill()
    elif kind == "xstamp":
        lbl = (text or "ANTIDOTE").upper()
        ctx.set_source_rgb(*hexc("#f4efe3")); rrect(ctx, -s * 0.6, -s * 0.2, s * 1.2, s * 0.4, s * 0.03); ctx.fill()
        ctx.set_source_rgb(*INK); font(ctx, s * 0.14); ctx.move_to(-text_w(ctx, lbl) / 2, s * 0.05); sf_show(ctx, lbl)
        if t > 0.45:
            kk = pop(t - 0.45, 0.25)
            ctx.save(); ctx.scale(kk, kk); ctx.set_source_rgb(*RED); ctx.set_line_width(s * 0.08); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.move_to(-s * 0.22, -s * 0.25); ctx.line_to(s * 0.22, s * 0.25); ctx.move_to(s * 0.22, -s * 0.25); ctx.line_to(-s * 0.22, s * 0.25); ctx.stroke(); ctx.restore()
    elif kind == "number":
        a, b = (text or "24|HOURS").split("|") + [""] * (1 - (text or "|").count("|"))
        ctx.set_source_rgb(*YELLOW); font(ctx, s * 0.6); ctx.move_to(-text_w(ctx, a) / 2, s * 0.1); sf_show(ctx, a)
        ctx.set_source_rgb(*WHITE); font(ctx, s * 0.14); ctx.move_to(-text_w(ctx, b) / 2, s * 0.35); sf_show(ctx, b)
    elif kind == "calendar":
        a, b = (text or "DUE|FRI").split("|")
        ctx.set_source_rgb(*hexc("#f7f4ee")); rrect(ctx, -s * 0.35, -s * 0.4, s * 0.7, s * 0.8, s * 0.06); ctx.fill()
        ctx.set_source_rgb(*hexc("#e04848")); rrect(ctx, -s * 0.35, -s * 0.4, s * 0.7, s * 0.24, s * 0.06); ctx.fill()
        ctx.rectangle(-s * 0.35, -s * 0.24, s * 0.7, s * 0.08); ctx.fill()
        ctx.set_source_rgb(*WHITE); font(ctx, s * 0.13); ctx.move_to(-text_w(ctx, a) / 2, -s * 0.24); sf_show(ctx, a)
        ctx.set_source_rgb(*INK); font(ctx, s * 0.3); ctx.move_to(-text_w(ctx, b) / 2, s * 0.25); sf_show(ctx, b)
    elif kind in ("chart_up", "chart_crash"):
        ctx.set_source_rgb(*hexc("#fbfaf5")); rrect(ctx, -s * 0.6, -s * 0.4, s * 1.2, s * 0.8, s * 0.03); ctx.fill()
        pts = [(-0.5, 0.3), (-0.25, 0.18), (0, 0.1), (0.25, -0.05), (0.5, -0.3)]
        if kind == "chart_crash":
            pts = [(-0.5, 0.0), (-0.25, -0.1), (0, -0.05), (0.15, 0.2), (0.5, 0.33)]
        n = 1 + ease(t / 1.2) * (len(pts) - 1)
        ctx.set_source_rgb(*(RED if kind == "chart_crash" else hexc("#2e9b4f"))); ctx.set_line_width(s * 0.025)
        ctx.move_to(pts[0][0] * s, pts[0][1] * s)
        for i in range(1, len(pts)):
            f = min(1, max(0, n - i))
            if f <= 0:
                break
            ctx.line_to((pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * f) * s, (pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * f) * s)
        ctx.stroke()
        if kind == "chart_crash" and t > 1.0:
            kk = pop(t - 1.0, 0.25); lbl = (text or "BANKRUPT").upper()
            ctx.save(); ctx.scale(kk, kk); ctx.rotate(-0.12); font(ctx, s * 0.15)
            w = text_w(ctx, lbl); ctx.set_source_rgb(*RED); ctx.set_line_width(s * 0.015)
            rrect(ctx, -w / 2 - s * 0.05, -s * 0.13, w + s * 0.1, s * 0.2, s * 0.02); ctx.stroke()
            ctx.move_to(-w / 2, s * 0.03); sf_show(ctx, lbl); ctx.restore()
    elif kind == "heart":
        ctx.scale(1 + 0.05 * math.sin(t * 6), 1 + 0.05 * math.sin(t * 6))
        ctx.set_source_rgb(*(c or hexc("#e0475b"))); q = s * 0.3
        ctx.move_to(0, q * 1.3); ctx.curve_to(-q * 2.6, -q * 0.4, -q * 1.0, -q * 2.2, 0, -q * 0.7)
        ctx.curve_to(q * 1.0, -q * 2.2, q * 2.6, -q * 0.4, 0, q * 1.3); ctx.fill()
    elif kind == "money":
        for i in range(5):
            ctx.save(); ctx.translate((i - 2) * s * 0.06, -i * s * 0.05 + math.sin(t * 3 + i) * s * 0.01)
            ctx.set_source_rgb(*hexc("#5fae5a")); rrect(ctx, -s * 0.4, -s * 0.18, s * 0.8, s * 0.36, s * 0.03); ctx.fill()
            ctx.set_source_rgb(*hexc("#e9f6dd")); font(ctx, s * 0.2); ctx.move_to(-text_w(ctx, "$") / 2, s * 0.07); sf_show(ctx, "$"); ctx.restore()
    elif kind == "phone":
        ctx.set_source_rgb(*hexc("#1b1d26")); rrect(ctx, -s * 0.22, -s * 0.45, s * 0.44, s * 0.9, s * 0.06); ctx.fill()
        ctx.set_source_rgb(*hexc("#eef2fb")); rrect(ctx, -s * 0.19, -s * 0.4, s * 0.38, s * 0.8, s * 0.04); ctx.fill()
        if text:
            ctx.set_source_rgb(*INK); font(ctx, s * 0.05)
            for i, ln in enumerate(wrap(ctx, text, s * 0.32)[:8]):
                ctx.move_to(-s * 0.16, -s * 0.26 + i * s * 0.075); sf_show(ctx, ln)
    elif kind == "photo":
        ctx.rotate(0.06)
        ctx.set_source_rgba(0, 0, 0, 0.25); ctx.rectangle(-s * 0.48, -s * 0.52, s * 1.0, s * 1.12); ctx.fill()
        ctx.set_source_rgb(*hexc("#fbfaf6")); ctx.rectangle(-s * 0.5, -s * 0.55, s * 1.0, s * 1.12); ctx.fill()
        ctx.set_source_rgb(*hexc("#9fd0ef")); ctx.rectangle(-s * 0.44, -s * 0.49, s * 0.88, s * 0.82); ctx.fill()
        ctx.set_source_rgb(*hexc("#7cc46a")); ctx.rectangle(-s * 0.44, s * 0.13, s * 0.88, s * 0.2); ctx.fill()
        if text:
            ctx.set_source_rgb(*INK); font(ctx, s * 0.07, bold=False)
            ctx.move_to(-text_w(ctx, text) / 2, s * 0.47); sf_show(ctx, text)
    elif kind == "text":
        ctx.set_source_rgb(*(c or WHITE)); font(ctx, s * 0.35)
        ctx.move_to(-text_w(ctx, text or "") / 2, s * 0.12); sf_show(ctx, text or "")
    ctx.restore()


# ================================================================ OVERLAYS
def title_tag(ctx, W, H, title):
    ctx.new_path()
    s = H / 1080
    font(ctx, 15 * s)
    ctx.set_source_rgba(1, 1, 1, 0.85)
    ctx.arc(26 * s, 24 * s, 5 * s, 0, 7); ctx.fill()
    ctx.set_source_rgba(0, 0, 0, 0.35); ctx.move_to(39 * s, 30 * s); sf_show(ctx, title.upper())
    ctx.set_source_rgba(1, 1, 1, 0.9); ctx.move_to(38 * s, 29 * s); sf_show(ctx, title.upper())


def clock_card(ctx, W, H, text, t, pos="left"):
    ctx.new_path()
    s = H / 1080
    k = pop(t, 0.35)
    font(ctx, 30 * s)
    w = text_w(ctx, text) + 40 * s
    x = 60 * s if pos == "left" else W - 60 * s - w
    y = 60 * s
    ctx.save(); ctx.translate(x + w / 2, y + 30 * s); ctx.scale(k, k); ctx.translate(-w / 2, -30 * s)
    ctx.set_source_rgba(0, 0, 0, 0.18); rrect(ctx, 3 * s, 5 * s, w, 64 * s, 8 * s); ctx.fill()
    ctx.set_source_rgb(*hexc("#f7f3ea")); rrect(ctx, 0, 0, w, 64 * s, 8 * s); ctx.fill()
    ctx.set_source_rgb(*hexc("#d9534f")); rrect(ctx, 0, 0, w, 12 * s, 6 * s); ctx.fill()
    ctx.set_source_rgb(*hexc("#2b2b30")); ctx.move_to(20 * s, 50 * s); sf_show(ctx, text)
    ctx.restore()


def name_label(ctx, x, y, text, H, t):
    ctx.new_path()
    s = H / 1080
    k = pop(t, 0.3)
    font(ctx, 20 * s)
    w = text_w(ctx, text.upper()) + 22 * s
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k)
    ctx.set_source_rgb(*hexc("#3b2a1f")); rrect(ctx, -w / 2, 0, w, 34 * s, 5 * s); ctx.fill()
    ctx.set_source_rgb(*WHITE); ctx.move_to(-w / 2 + 11 * s, 24 * s); sf_show(ctx, text.upper())
    ctx.restore()


def speech_bubble(ctx, ax, ay, text, H, t, side=1, cps=24):
    """ax, ay = point of the tail (near the speaker's head). Typewriter reveal at cps chars/s."""
    ctx.new_path()
    s = H / 1080
    if t < 0:
        return
    font(ctx, 26 * s)
    lines = wrap(ctx, text, 380 * s)
    shown = int(t * cps)
    w = max(text_w(ctx, l) for l in lines) + 44 * s
    h = len(lines) * 34 * s + 28 * s
    bx = ax + side * 30 * s - (0 if side > 0 else w)
    by = ay - h - 34 * s
    FW = ctx.get_target().get_width()
    bx = max(12 * s, min(bx, FW - w - 12 * s))
    k = pop(t, 0.25)
    ctx.save(); ctx.translate(ax, ay); ctx.scale(k, k); ctx.translate(-ax, -ay)
    ctx.set_source_rgba(0, 0, 0, 0.15); rrect(ctx, bx + 3 * s, by + 5 * s, w, h, 18 * s); ctx.fill()
    ctx.set_source_rgb(*WHITE); rrect(ctx, bx, by, w, h, 18 * s); ctx.fill()
    ctx.move_to(bx + (24 * s if side > 0 else w - 24 * s), by + h - 1)
    ctx.line_to(ax, ay); ctx.line_to(bx + (52 * s if side > 0 else w - 52 * s), by + h - 1); ctx.close_path(); ctx.fill()
    ctx.set_source_rgb(*hexc("#16171c"))
    n = 0
    for i, ln in enumerate(lines):
        part = ln[:max(0, shown - n)]
        n += len(ln) + 1
        ctx.move_to(bx + 22 * s, by + 40 * s + i * 34 * s); sf_show(ctx, part)
    ctx.restore()


def card_heading(ctx, W, H, text, t):
    s = H / 1080
    k = ease(t / 0.3)
    ctx.save(); ctx.translate(0, (1 - k) * 20 * s)
    ctx.push_group()
    draw_rich(ctx, W / 2, H * 0.2, text, 56 * s)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(k); ctx.restore()


def title_card(ctx, W, H, text, t, sub=None):
    s = H / 1080
    k = ease(t / 0.35)
    ctx.push_group()
    if sub:
        ctx.set_source_rgb(*INK); font(ctx, 34 * s, bold=False)
        ctx.move_to(W / 2 - text_w(ctx, sub) / 2, H * 0.45); sf_show(ctx, sub)
    draw_rich(ctx, W / 2, H * 0.55 if sub else H * 0.52, text, 88 * s, base=INK, accent=RED)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(k)
