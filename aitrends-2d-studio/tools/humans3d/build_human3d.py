"""Build one rigged 3D human (GLB) for engine/human3d.js.

Run with Blender's Python module (bpy 4.2 on Python 3.11):
  <bpy-python> -I tools/humans3d/build_human3d.py --mh <mpfb2>/src/mpfb/data --spec spec.json --out you.glb

Only MakeHuman's CC0 data files are read (base mesh, macro and expression targets, default skeleton and weights).
Everything else (clothes, hair, hats, glasses, skin and eye textures) is made here. The clothes are painted into the
body texture from each texel's 3D position, so hems and necklines are smooth; clothed areas are pushed out slightly.
Units: MakeHuman decimetres with y up ("MH"); Blender metres with z up. The GLB comes out in metres, y up.
"""
import argparse, gzip, json, math, os, sys, zlib
import numpy as np
import bpy, bmesh
from mathutils import Vector, Matrix

ap = argparse.ArgumentParser(); ap.add_argument('--mh', required=True); ap.add_argument('--spec', required=True); ap.add_argument('--out', required=True)
ap.add_argument('--tex', type=int, default=2048)
A = ap.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:])
MH = A.mh; SP = json.load(open(A.spec)); SEED = zlib.crc32(SP['id'].encode())
OUT = SP.get('outfit', 'tee'); HS = SP.get('hairstyle', 'short')

# ================================================================== base mesh + targets
def load_obj(path):
    V, VT, F, FT, G = [], [], [], [], []; g = None
    for ln in open(path):
        if ln.startswith('v '): V.append([float(x) for x in ln.split()[1:4]])
        elif ln.startswith('vt '): VT.append([float(x) for x in ln.split()[1:3]])
        elif ln.startswith('g '): g = ln.split()[1]
        elif ln.startswith('f '):
            idx = [p.split('/') for p in ln.split()[1:]]
            F.append([int(p[0]) - 1 for p in idx]); FT.append([int(p[1]) - 1 for p in idx]); G.append(g)
    return np.array(V), np.array(VT), F, FT, G
V0, VT, FACES, FTEX, FGRP = load_obj(f'{MH}/3dobjs/base.obj')

def target(rel):
    p = f'{MH}/targets/{rel}.target.gz'
    if not os.path.exists(p): return None
    idx, d = [], []
    for ln in gzip.open(p, 'rt'):
        if ln[:1].isdigit():
            a = ln.split(); idx.append(int(a[0])); d.append([float(a[1]), float(a[2]), float(a[3])])
    return (np.array(idx, dtype=int), np.array(d).reshape(-1, 3)) if idx else None
def add(V, rel, w):
    if w > 1e-4 and (t := target(rel)) is not None: V[t[0]] += t[1] * w

def parts3(v, lo, mid, hi): return {lo: max(0, 1 - v * 2), mid: 1 - abs(v - .5) * 2, hi: max(0, v * 2 - 1)}
def age_w(a):
    if a < .1875: k = a / .1875; return {'baby': 1 - k, 'child': k}
    if a < .5: k = (a - .1875) / .3125; return {'child': 1 - k, 'young': k}
    k = (a - .5) / .5; return {'young': 1 - k, 'old': k}
V = V0.copy()
g = SP.get('gender', 1.0); GW = {'female': 1 - g, 'male': g}; AW = age_w(SP.get('age', .5))
race = SP.get('race', {'african': 1, 'asian': 1, 'caucasian': 1}); rs = sum(race.values()); RW = {k: v / rs for k, v in race.items()}
MW = parts3(SP.get('muscle', .5), 'minmuscle', 'averagemuscle', 'maxmuscle'); WW = parts3(SP.get('weight', .5), 'minweight', 'averageweight', 'maxweight')
h = SP.get('height', .5); HW = {'minheight': max(0, 1 - h * 2), 'maxheight': max(0, h * 2 - 1)}
for r_, rw in RW.items():
    for g_, gw in GW.items():
        for a_, aw in AW.items(): add(V, f'macrodetails/{r_}-{g_}-{a_}', rw * gw * aw)
for g_, gw in GW.items():
    for a_, aw in AW.items():
        for m_, mw in MW.items():
            for w_, ww in WW.items():
                add(V, f'macrodetails/universal-{g_}-{a_}-{m_}-{w_}', gw * aw * mw * ww)
                for h_, hw in HW.items(): add(V, f'macrodetails/height/{g_}-{a_}-{m_}-{w_}-{h_}', gw * aw * mw * ww * hw)
for rel, w in SP.get('targets', {}).items():
    if w > 0: add(V, rel, w)

# ================================================================== skeleton positions and weights
RIG = json.load(open(f'{MH}/rigs/standard/rig.default.json'))
WTS = json.load(open(f'{MH}/rigs/standard/weights.default.json'))['weights']
joint_v = {}
for fi, gname in enumerate(FGRP):
    if gname and gname.startswith('joint-'): joint_v.setdefault(gname, set()).update(FACES[fi])
def jpos(spec):
    s = spec['strategy']
    if s == 'CUBE': return V[sorted(joint_v[spec['cube_name']])].mean(0)
    if s == 'VERTEX': return V[spec['vertex_index']]
    return V[spec['vertex_indices']].mean(0)
J = lambda b, end='head': jpos(RIG[b][end])
def tob(p): return Vector((p[0] * .1, -p[2] * .1, p[1] * .1))

N = len(V)
def bone_sum(pref):
    w = np.zeros(N)
    for b, lst in WTS.items():
        if b.startswith(pref):
            for vi, x in lst: w[vi] += x
    return np.clip(w, 0, 1)
W_ARM = bone_sum(('upperarm', 'lowerarm', 'wrist', 'finger', 'metacarpal'))
W_LEG = bone_sum(('upperleg', 'lowerleg', 'foot', 'toe'))
W_FOOT = bone_sum(('foot', 'toe'))
W_HEAD = bone_sum(('head', 'jaw', 'eye', 'levator', 'oculi', 'orbicularis', 'oris', 'risorius', 'temporalis', 'special', 'tongue'))

# landmarks (MH units)
NECK = J('neck01'); HEADJ = J('head'); JAW = J('jaw')
EYE_L, EYE_R = [V[sorted({v for i, gg in enumerate(FGRP) if gg == n for v in FACES[i]})].mean(0) for n in ('helper-l-eye', 'helper-r-eye')]
SH = {1: J('upperarm01.L'), -1: J('upperarm01.R')}; WR = {1: J('wrist.L'), -1: J('wrist.R')}
HIPY = J('upperleg01.L')[1]; KNEEY = J('lowerleg01.L')[1]; ANKLEY = J('foot.L')[1]
body_v = np.array(sorted({v for i, gg in enumerate(FGRP) if gg == 'body' for v in FACES[i]}))
TOPY = V[body_v, 1].max(); EYEY = (EYE_L[1] + EYE_R[1]) / 2; HEADC = np.array([0, EYEY + .2, HEADJ[2] - .05])
WAISTY = J('spine03')[1]

# ================================================================== what covers a point (shared by texels and vertices)
def scalp(p, aw_head):
    """True where hair grows: above a hairline that is high at the forehead, at the ears on the sides and low at the nape."""
    rel = p - HEADC; ang = np.arctan2(rel[..., 0], rel[..., 2])  # 0 = front
    c = np.cos(ang)
    front = EYEY + (TOPY - EYEY) * SP.get('hairline', .6)
    line = np.where(c > 0, EYEY + .15 + (front - EYEY - .15) * np.abs(c) ** 1.5, EYEY + .15 + (EYEY - 1.05 - EYEY - .15) * np.abs(c) ** 1.2)
    return (p[..., 1] > line) & (aw_head > .5)

def cloth(p, aw, lw, fw, hw):
    """-> (code, shade) per point: 0 skin, 1 top, 2 legs, 3 shoe, 5 shirt, 6 tie, 7 dark trim."""
    code = np.zeros(p.shape[:-1], dtype=np.int8)
    y, x, z = p[..., 0 + 1], p[..., 0], p[..., 2]
    s = np.where(x >= 0, 1, -1)
    sh = np.where(s[..., None] > 0, SH[1], SH[-1]); wr = np.where(s[..., None] > 0, WR[1], WR[-1])
    ax = wr - sh; u = ((p - sh) * ax).sum(-1) / (ax * ax).sum(-1)
    sleeve = {'tee': .28, 'dress': .12, 'hoodie': .97, 'track': .97, 'suit': .97, 'coat': .97}[OUT]
    hem = {'tee': HIPY - .25, 'dress': HIPY - .2, 'hoodie': HIPY - .55, 'track': HIPY - .45, 'suit': HIPY - 1.1, 'coat': HIPY - 1.2}[OUT]
    rn = np.hypot(x, z - NECK[2]); cf = np.clip((z - NECK[2]) / np.maximum(rn, 1e-3), -1, 1)
    neckline = NECK[1] - .25 - np.where(cf > 0, cf ** 2 * {'tee': .45, 'dress': .9, 'hoodie': .25, 'track': .2, 'suit': .2, 'coat': .3}[OUT], 0)
    arm = aw > .5
    torso = ~arm & (hw < .5) & (y < neckline)
    top = (arm & (u < sleeve)) | (torso & (y > hem))
    code[top] = 1
    if OUT != 'dress': code[~arm & (hw < .5) & (y <= hem) & (y > ANKLEY + .15) & ~top] = 2
    code[(fw > .45) | ((lw > .5) & (y < ANKLEY + .2))] = 3
    front = z > NECK[2] + .1
    if OUT in ('suit', 'coat'):
        vdepth = NECK[1] - 2.4 if OUT == 'suit' else NECK[1] - 2.0
        open_ = torso & front & (y > vdepth) & (np.abs(x) < .18 + (y - vdepth) * .16)
        code[open_] = 5
        if OUT == 'suit':
            tie = open_ & (np.abs(x) < .1 + (NECK[1] - .4 - y).clip(0) * .03) & (y < NECK[1] - .35)
            code[tie] = 6
            code[torso & front & (y <= vdepth) & (y > hem) & (np.abs(x) < .025)] = 7
    if OUT == 'tee':
        code[torso & (y < neckline) & (y > neckline - .08)] = 7
    if OUT in ('hoodie', 'track'):
        code[torso & (y < neckline) & (y > neckline - .12)] = 7
        if OUT == 'track': code[torso & front & (np.abs(x) < .025) & (y > hem)] = 7
        if OUT == 'hoodie': code[torso & front & (y < HIPY + 1.4) & (y > HIPY + .2) & (np.abs(np.abs(x) - (1.0 - (y - HIPY) * .1)) < .03)] = 7
    if OUT == 'dress': code[torso & (np.abs(y - WAISTY) < .07)] = 7
    return code

# ================================================================== faces kept, objects
KEEP = {'body', 'helper-upper-teeth', 'helper-lower-teeth', 'helper-tongue',
        'helper-l-eyelashes-1', 'helper-r-eyelashes-1', 'helper-l-eyelashes-2', 'helper-r-eyelashes-2'}
keep_f = [i for i, gg in enumerate(FGRP) if gg in KEEP]
# eyelashes are untextured cards: keep only the upper set (the lower one renders as a black band under the eye)
_ly = {gg: np.mean([V[FACES[i], 1].mean() for i, g2 in enumerate(FGRP) if g2 == gg]) for gg in KEEP if 'eyelashes' in gg}
_low = {gg for gg in _ly if _ly[gg] < np.mean(list(_ly.values()))}
keep_f = [i for i in keep_f if FGRP[i] not in _low]
if OUT in ('dress', 'coat'): keep_f += [i for i, gg in enumerate(FGRP) if gg == 'helper-skirt' and V[FACES[i], 1].min() > (KNEEY + .35 if OUT == 'dress' else KNEEY - .2)]
used = sorted({v for i in keep_f for v in FACES[i]}); remap = {v: i for i, v in enumerate(used)}
MATS = ['body', 'eye', 'lash', 'teeth', 'mouth', 'skirt', 'molar']
_tv = np.array(sorted({v for i, gg in enumerate(FGRP) if 'teeth' in gg for v in FACES[i]})); TZ0, TZ1 = V[_tv, 2].min(), V[_tv, 2].max()
def fmat(fi):
    gg = FGRP[fi]
    if 'teeth' in gg and V[FACES[fi], 2].mean() < TZ1 - (TZ1 - TZ0) * .3: return 'molar'   # back teeth sit in the mouth's shadow
    if gg in ('helper-l-eye', 'helper-r-eye'): return 'eye'
    if 'eyelashes' in gg: return 'lash'
    if 'teeth' in gg: return 'teeth'
    if 'tongue' in gg: return 'mouth'
    if gg == 'helper-skirt': return 'skirt'
    return 'body'

bpy.ops.wm.read_factory_settings(use_empty=True)
me = bpy.data.meshes.new(SP['id']); ob = bpy.data.objects.new(SP['id'], me); bpy.context.scene.collection.objects.link(ob)

# cloth thickness: push clothed vertices out along their normals (computed on the MH mesh)
Vc = V.copy()
vcode = cloth(V, W_ARM, W_LEG, W_FOOT, W_HEAD)
def vnormals(Vx, faces):
    n = np.zeros_like(Vx)
    for f in faces:
        a, b, c = Vx[f[0]], Vx[f[1]], Vx[f[2]]; nn = np.cross(b - a, c - a); n[f] += nn
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
bodyF = [FACES[i] for i in keep_f if FGRP[i] == 'body']
VN = vnormals(V, bodyF)
thick = np.select([vcode == 1, vcode == 5, vcode == 6, vcode == 7, vcode == 2, vcode == 3], [.12 if OUT in ('tee', 'dress') else .18, .12, .16, .14, .2, .1], 0)
thick[np.isin(np.arange(N), body_v, invert=True)] = 0
Vc += VN * thick[:, None]
_teeth = np.array(sorted({v for i, gg in enumerate(FGRP) if 'teeth' in gg for v in FACES[i]}))
Vc[_teeth, 0] *= .86; Vc[_teeth, 2] -= .04   # narrower, a touch back: the teeth never poke through the mouth corners

me.from_pydata([tob(Vc[v]) for v in used], [], [[remap[v] for v in FACES[i]] for i in keep_f]); me.update()
uvl = me.uv_layers.new(name='UVMap')
EYE_UV = {}
for poly, fi in zip(me.polygons, keep_f):
    m = fmat(fi); poly.material_index = MATS.index(m); poly.use_smooth = True
    for li, ti in zip(poly.loop_indices, FTEX[fi]): uvl.data[li].uv = VT[ti]
# ================================================================== armature + weights
arm = bpy.data.armatures.new('rig'); ao = bpy.data.objects.new('rig', arm); bpy.context.scene.collection.objects.link(ao)
bpy.context.view_layer.objects.active = ao; bpy.ops.object.mode_set(mode='EDIT')
SKIP = ('tongue', 'levator', 'oculi', 'orbicularis', 'oris', 'risorius', 'temporalis', 'special')
bones = [b for b in RIG if not b.startswith(SKIP)]
for b in bones:
    eb = arm.edit_bones.new(b); eb.head = tob(J(b)); eb.tail = tob(J(b, 'tail')); eb.roll = RIG[b].get('roll', 0)
for b in bones:
    p = RIG[b].get('parent')
    while p and p not in bones: p = RIG[p].get('parent')
    if p: arm.edit_bones[b].parent = arm.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT')
vg = {}
def grp(n):
    if n not in vg: vg[n] = ob.vertex_groups.new(name=n)
    return vg[n]
for b, lst in WTS.items():
    t = b if b in bones else ('jaw' if b.startswith('tongue') else 'head')
    for vi, w in lst:
        if vi in remap: grp(t).add([remap[vi]], w, 'ADD')
for gname, bone in (('helper-upper-teeth', 'head'), ('helper-lower-teeth', 'jaw'), ('helper-tongue', 'jaw')):
    vs = list({remap[v] for i in keep_f if FGRP[i] == gname for v in FACES[i]})
    for g_ in ob.vertex_groups: g_.remove(vs)
    grp(bone).add(vs, 1.0, 'REPLACE')
ob.parent = ao; ob.modifiers.new('rig', 'ARMATURE').object = ao

# ================================================================== expression shape keys (face-muscle units, mixed by race)
ob.shape_key_add(name='Basis')
UNITS = ['eye-left-closure', 'eye-right-closure', 'eye-left-opened-up', 'eye-right-opened-up', 'eye-left-slit', 'eye-right-slit',
         'eyebrows-left-down', 'eyebrows-right-down', 'eyebrows-left-inner-up', 'eyebrows-right-inner-up', 'eyebrows-left-extern-up', 'eyebrows-right-extern-up',
         'eyebrows-left-up', 'eyebrows-right-up', 'mouth-open', 'mouth-elevation', 'mouth-depression', 'mouth-corner-puller', 'mouth-pursing',
         'mouth-compression', 'mouth-parling', 'mouth-retraction', 'mouth-upward-retraction', 'mouth-depression-retraction', 'nose-compression']
LOWT = np.array(sorted({v for i, gg in enumerate(FGRP) if gg == 'helper-lower-teeth' for v in FACES[i]}))
co0 = np.array([c for v in me.vertices for c in v.co]).reshape(-1, 3)
uidx = np.array(used)
for u in UNITS:
    D = np.zeros_like(V)
    for r_, rw in RW.items():
        t = target(f'expression/units/{r_}/{u}')
        if t is not None: D[t[0]] += t[1] * rw
    if not np.any(D): continue
    D[LOWT, 2] *= .3; D[LOWT, 0] *= .5   # lower teeth: drop with the jaw, don't jut forward past the lip
    d = D[uidx]; sk = ob.shape_key_add(name=u, from_mix=False)
    sk.data.foreach_set('co', (co0 + np.stack([d[:, 0] * .1, -d[:, 2] * .1, d[:, 1] * .1], 1)).astype(np.float32).ravel())

# ================================================================== body texture: rasterise the UV atlas with 3D positions
S = A.tex
def raster(faces_uv, faces_v, S, attrs):
    """For each texel inside a triangle: barycentric mix of per-vertex attributes. Returns filled mask + arrays."""
    out = {k: np.zeros((S, S) + a.shape[1:], dtype=np.float32) for k, a in attrs.items()}; filled = np.zeros((S, S), bool)
    for tuv, tv in zip(faces_uv, faces_v):
        for tri in ((0, 1, 2), (0, 2, 3)) if len(tv) == 4 else ((0, 1, 2),):
            P = np.array([tuv[i] for i in tri]) * [S, S]; P[:, 1] = S - P[:, 1]
            x0, y0 = np.floor(P.min(0)).astype(int); x1, y1 = np.ceil(P.max(0)).astype(int)
            x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, S - 1), min(y1, S - 1)
            if x1 < x0 or y1 < y0: continue
            yy, xx = np.mgrid[y0:y1 + 1, x0:x1 + 1] + .5
            (ax, ay), (bx, by), (cx, cy) = P
            den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
            if abs(den) < 1e-12: continue
            l1 = ((by - cy) * (xx - cx) + (cx - bx) * (yy - cy)) / den; l2 = ((cy - ay) * (xx - cx) + (ax - cx) * (yy - cy)) / den; l3 = 1 - l1 - l2
            m = (l1 >= -.02) & (l2 >= -.02) & (l3 >= -.02)
            if not m.any(): continue
            iy, ix = (yy[m] - .5).astype(int), (xx[m] - .5).astype(int)
            vi = [tv[i] for i in tri]
            for k, a in attrs.items():
                vals = l1[m][:, None] * a[vi[0]].reshape(1, -1) + l2[m][:, None] * a[vi[1]].reshape(1, -1) + l3[m][:, None] * a[vi[2]].reshape(1, -1)
                out[k][iy, ix] = vals.reshape((-1,) + a.shape[1:])
            filled[iy, ix] = True
    return filled, out
body_faces = [i for i in keep_f if FGRP[i] == 'body']
filled, T = raster([[VT[t] for t in FTEX[i]] for i in body_faces], [FACES[i] for i in body_faces], S,
                   {'p': V, 'aw': W_ARM, 'lw': W_LEG, 'fw': W_FOOT, 'hw': W_HEAD})
P = T['p']; code = cloth(P, T['aw'], T['lw'], T['fw'], T['hw']); code[~filled] = 0
rng = np.random.default_rng(SEED)
def srgb(hx): hx = hx.lstrip('#'); return np.array([int(hx[i:i + 2], 16) / 255 for i in (0, 2, 4)])
def lin(c): return c ** 2.2
def noise2(S, scale, seed):
    r = np.random.default_rng(seed); n = r.random((S // scale + 2, S // scale + 2))
    from numpy import kron
    return np.clip(kron(n, np.ones((scale, scale)))[:S, :S], 0, 1)
skin = srgb(SP['skin']); img = np.ones((S, S, 3)) * skin
img *= (1 + (noise2(S, 4, SEED) - .5) * .04)[..., None]                      # pores / unevenness
def mask(name):
    try:
        im = bpy.data.images.load(f'{MH}/textures/{name}'); w_, h_ = im.size
        a = np.array(im.pixels[:], dtype=np.float32).reshape(h_, w_, -1)[::-1, :, 0]; bpy.data.images.remove(im)
        yi = (np.arange(S) * h_ / S).astype(int); xi = (np.arange(S) * w_ / S).astype(int); return a[yi][:, xi]
    except Exception as e: print('mask', name, e); return np.zeros((S, S))
lips = mask('mpfb_lips.jpg'); lids = mask('mpfb_eyelids.jpg'); ears = mask('mpfb_ears.jpg'); nails = mask('mpfb_fingernails.jpg') + mask('mpfb_toenails.jpg')
lipc = srgb(SP.get('lip', '#a8505a'))
img = img * (1 - lips[..., None] * .6) + (skin * .4 + lipc * .6) * lips[..., None] * .6
img *= 1 - lids[..., None] * .14
img = img * (1 - ears[..., None] * .1) + np.array([.75, .35, .3]) * ears[..., None] * .06
img = img * (1 - nails[..., None] * .4) + (skin * .6 + .4) * nails[..., None] * .4
# cheeks and nose tip: warm flush
for c_, r_, k in ((np.array([.55 * np.sign(EYE_L[0]), EYEY - .45, EYE_L[2] - .05]), .35, .05), (np.array([-.55 * np.sign(EYE_L[0]), EYEY - .45, EYE_L[2] - .05]), .35, .05)):
    d = np.linalg.norm(P - c_, axis=-1); w = np.clip(1 - d / r_, 0, 1)[..., None] * k * filled[..., None]
    img = img * (1 - w) + np.array([.78, .35, .32]) * w
# eyebrows: hair strokes along an arch above each eye
browc = srgb(SP.get('brow', SP['hair'])); bt = SP.get('browThick', 1.0) * (1.25 if GW['male'] > .5 else .9)
for e in (EYE_L, EYE_R):
    s_ = np.sign(e[0]); d = P - e; dx = d[..., 0] * s_
    arch = .2 + .05 * np.cos((dx - .05) / .5 * 1.6)
    t = (dx + .2) / .7   # 0 inner end -> 1 tail
    thick = .075 * bt * (1 - .55 * t.clip(0, 1))
    m = (np.abs(d[..., 1] - arch) < thick) & (t > 0) & (t < 1) & (d[..., 2] > -.25) & filled
    strand = noise2(S, 2, SEED + 3) * .6 + .4
    a = (m * strand * (1 - np.abs(d[..., 1] - arch) / np.maximum(thick, 1e-3)).clip(0, 1) * 1.6).clip(0, .92)[..., None]
    img = img * (1 - a) + browc * a
# scalp under the hair (so the short styles read as hair, and gaps under hair volume are hair-coloured)
hairc = srgb(SP['hair'])
if HS not in ('bald',):
    sc = scalp(P, T['hw']) & filled
    stip = noise2(S, 1, SEED + 5)
    a = sc * (.85 + .15 * stip)
    img = img * (1 - a[..., None]) + hairc * (.8 + .4 * stip)[..., None] * a[..., None]
if SP.get('stubble'):
    d = P - JAW; m = (d[..., 1] < .15) & (d[..., 1] > -.75) & (d[..., 2] > -.2) & ~scalp(P, T['hw']) & (T['hw'] > .5) & filled
    m &= ~((P[..., 1] > EYEY - .6) & (np.abs(P[..., 0]) < .9))  # not on the cheeks high up
    a = m * noise2(S, 1, SEED + 7) * .35
    img = img * (1 - a[..., None]) + hairc * a[..., None]
# clothes
cols = {1: srgb(SP['top']), 2: srgb(SP.get('legs') or SP['skin']), 3: srgb(SP.get('shoe', '#f1f1ee')), 5: srgb(SP.get('shirt', '#f1ede4')),
        6: srgb(SP.get('top2') or '#c9412e'), 7: srgb(SP['top']) * .72}
weave = (noise2(S, 1, SEED + 11) - .5) * .05
for k, c in cols.items():
    m = code == k
    img[m] = c * (1 + weave[m])[:, None]
# inside of the mouth: dark, so open mouths read as mouths and not as skin
inmouth = mask('mpfb_inside-mouth.jpg')[..., None]
img = img * (1 - inmouth) + np.array([.30, .09, .10]) * inmouth
# fill the gutters between UV islands so mip-mapping doesn't bleed black
for _ in range(6):
    e = ~filled; sh = [np.roll(img, s, a) for a in (0, 1) for s in (1, -1)]; fs = [np.roll(filled, s, a) for a in (0, 1) for s in (1, -1)]
    acc = np.zeros_like(img); n = np.zeros((S, S))
    for im_, f_ in zip(sh, fs): acc += im_ * f_[..., None]; n += f_
    upd = e & (n > 0); img[upd] = acc[upd] / n[upd][:, None]; filled = filled | upd
rough = np.full((S, S), .64); rough[code > 0] = .92; rough[code == 3] = .6; rough[lips > .5] = .45; rough[inmouth[..., 0] > .5] = .35
def mkimg(name, rgb, S_):
    im = bpy.data.images.new(name, S_, S_); px = np.ones((S_, S_, 4), np.float32); px[..., :3] = np.clip(rgb, 0, 1)
    im.pixels.foreach_set(px[::-1].ravel()); return im
body_img = mkimg(f"{SP['id']}_body", img, S)
orm = np.stack([np.ones((S, S)), rough, np.zeros((S, S))], -1); orm_img = bpy.data.images.new(f"{SP['id']}_orm", S, S); orm_img.colorspace_settings.name = 'Non-Color'
_px = np.ones((S, S, 4), np.float32); _px[..., :3] = orm; orm_img.pixels.foreach_set(_px[::-1].ravel())

# eye texture: front-projected, iris and pupil as discs (eyeballs are made below with matching UVs)
ES = 512; yy, xx = (np.mgrid[0:ES, 0:ES] + .5) / ES; rr = np.hypot(xx - .5, yy - .5) * 2   # 0 centre .. 1 rim
iris = srgb(SP.get('iris', '#3b2416')); eimg = np.ones((ES, ES, 3)) * np.array([.92, .9, .88])
eimg *= (1 - .12 * rr ** 3)[..., None]
IR, PR = .47, .19; radial = noise2(ES, 2, SEED + 13); ang_ = np.arctan2(yy - .5, xx - .5)
fib = .5 + .5 * np.sin(ang_ * 60 + radial * 3)
m = rr < IR; t = rr[m] / IR
eimg[m] = iris * (.6 + .55 * (1 - t) * (.75 + .25 * fib[m]))[:, None] + .04 * (fib[m] - .5)[:, None]
lim = (rr > IR * .86) & (rr < IR); eimg[lim] *= .5
eimg[rr < PR] = .015
eye_img = mkimg(f"{SP['id']}_eye", eimg, ES)

# ================================================================== hair, hats, glasses (rigid, parented to the head bone)
head_obj_list = []
def new_obj(name, bm_):
    m = bpy.data.meshes.new(name); bm_.to_mesh(m); bm_.free(); o = bpy.data.objects.new(name, m); bpy.context.scene.collection.objects.link(o)
    for p in m.polygons: p.use_smooth = True
    head_obj_list.append(o); return o
def mh(v): return tob(v)
EDGE_ = 1.0
def scalp_shell(name, out_, top_only=False, sub=1, rough_noise=0.0, extra=None, taper=.55):
    """Copy the scalp faces of the head and push them out by out_ decimetres, tapering to nothing at the hairline."""
    sv = scalp(V, W_HEAD)
    if top_only: sv = sv & (V[:, 1] > EYEY + .55 * (TOPY - EYEY) * (extra or 1))
    fs = [FACES[i] for i in body_faces if sv[FACES[i]].sum() >= 3]
    vin = np.array(sorted({v for f in fs for v in f}))
    edge = V[np.array(sorted(set(range(N)) & set(body_v.tolist()) - set(np.where(sv)[0].tolist())))]
    edge = edge[np.linalg.norm(edge - HEADC, axis=1) < 2.2]
    depth = {v: np.min(np.linalg.norm(edge - V[v], axis=1)) for v in vin}
    bm_ = bmesh.new(); vm = {}
    for f in fs:
        for v in f:
            if v not in vm:
                k = np.clip(depth[v] / taper, 0, 1); k = k * k * (3 - 2 * k)
                vm[v] = bm_.verts.new(mh(V[v] + VN[v] * (out_ * (.12 * EDGE_ + (1 - .12 * EDGE_) * k) + .015 * EDGE_ + .004)))
        try: bm_.faces.new([vm[v] for v in f])
        except ValueError: pass
    bm_.normal_update()
    if sub: bmesh.ops.subdivide_edges(bm_, edges=bm_.edges[:], cuts=sub, use_grid_fill=True, smooth=.8)
    bm_.normal_update()
    if rough_noise:
        r_ = np.random.default_rng(SEED)
        for v in bm_.verts:
            q = np.array(v.co) * 140
            n_ = math.sin(q[0] * 1.3 + math.sin(q[1] * 1.7)) * math.sin(q[1] * 1.1 + math.cos(q[2] * 1.9)) * math.sin(q[2] * 1.5 + q[0] * .7)
            v.co += v.normal * (rough_noise * (.5 + .5 * n_) + r_.random() * rough_noise * .5)
    return new_obj(name, bm_)

hair_objs = []
BUNC = np.array([0, TOPY - .3, HEADC[2] - .85])   # bun sits on the back of the crown
curl = SP.get('curl', .0)
if HS == 'curly':
    hair_objs.append(scalp_shell('hair', .12, sub=2, rough_noise=.002, taper=.7))
    # coil clumps over the shell: a bumpy, matte silhouette instead of a smooth cap
    rng_ = np.random.default_rng(SEED + 51); sv_ = scalp(V, W_HEAD)
    cand = np.array([v for v in body_v if sv_[v]])
    edge_ = V[np.array(sorted(set(body_v.tolist()) - set(np.where(sv_)[0].tolist())))]; edge_ = edge_[np.linalg.norm(edge_ - HEADC, axis=1) < 2.2]
    bm_ = bmesh.new()
    front_ = cand[(V[cand, 1] > EYEY + .4 * (TOPY - EYEY)) & (V[cand, 2] > HEADC[2] - .1)]
    for v in np.concatenate([rng_.choice(cand, 3200, replace=True), rng_.choice(front_, 900, replace=True)]):
        k = np.clip(np.min(np.linalg.norm(edge_ - V[v], axis=1)) / .7, 0, 1); k = k * k * (3 - 2 * k)
        r = (.03 + .03 * rng_.random()) * (.4 + .6 * k)
        jit = (rng_.random(3) - .5) * .12; c = V[v] + jit - VN[v] * np.dot(jit, VN[v]) + VN[v] * (.12 * (.12 + .88 * k) + r * (.25 + rng_.random() * .5))
        g = bmesh.ops.create_icosphere(bm_, subdivisions=1, radius=r * .1)
        sc_ = 1 + (rng_.random(3) - .5) * .5
        for vv in g['verts']: vv.co = Vector((vv.co.x * sc_[0], vv.co.y * sc_[1], vv.co.z * sc_[2])) + mh(c)
    hair_objs.append(new_obj('coils', bm_))
elif HS in ('short', 'part'): EDGE_ = 0.0; hair_objs.append(scalp_shell('hair', .07, sub=1, taper=.7)); EDGE_ = 1.0
elif HS in ('long', 'bun'): EDGE_ = 0.0; hair_objs.append(scalp_shell('hair', .08, sub=1, taper=.8)); EDGE_ = 1.0
if HS == 'long' and SP.get('curtain'):
    # hang a curtain of hair from behind the ears down past the shoulders
    bm_ = bmesh.new(); L = SP.get('hairLen', 2.6); rows, cols_ = 10, 24; grid = []
    cz = HEADC[2] - .15; cyy = EYEY + .25; rx = abs(EYE_L[0]) + .55; rz = 1.15
    for j in range(rows + 1):
        t = j / rows; row = []
        for i in range(cols_ + 1):
            a = math.pi * (-.55 + 1.1 * i / cols_)       # -100deg .. +100deg around the back
            fl = 1 + .25 * t ** 1.3 + .08 * math.sin(i * 1.7 + j)
            x = math.sin(a) * rx * fl; z = cz - math.cos(a) * rz * fl * (1 - .2 * t); y = cyy - L * t
            if abs(a) > math.pi * .4: z += .35 * t     # front locks fall forward over the shoulders
            row.append(bm_.verts.new(mh(np.array([x, y, z]))))
        grid.append(row)
    for j in range(rows):
        for i in range(cols_): bm_.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
    hair_objs.append(new_obj('hairlong', bm_))
if HS == 'bun':
    bm_ = bmesh.new(); bmesh.ops.create_uvsphere(bm_, u_segments=16, v_segments=10, radius=.059)
    c = mh(BUNC)
    for v in bm_.verts: v.co = Vector((v.co.x, v.co.y, v.co.z * .85)) + c
    hair_objs.append(new_obj('bun', bm_))
# ---------- strand cards: ribbons grown from the scalp along a flow field, textured with alpha-cut strands
from mathutils.kdtree import KDTree
def strand_cards(style):
    rng = np.random.default_rng(SEED + 31)
    near = body_v[(V[body_v, 1] > SH[1][1] - 1.8)]
    kd = KDTree(len(near))
    for k_, v in enumerate(near): kd.insert(Vector(V[v]), k_)
    kd.balance()
    def push(p, clear):
        co, k_, d = kd.find(Vector(p)); q = np.array(co); n = VN[near[k_]]
        h = np.dot(p - q, n)
        return p + n * (clear - h) if h < clear else p, n
    sv = scalp(V, W_HEAD)
    fs = [FACES[i] for i in body_faces if sv[FACES[i]].sum() >= len(FACES[i])]
    tris = [(f[0], f[j], f[j + 1]) for f in fs for j in range(1, len(f) - 1)]
    A_ = np.array([np.linalg.norm(np.cross(V[b] - V[a], V[c] - V[a])) for a, b, c in tris]); A_ /= A_.sum()
    P = dict(short=(700, .32, .13, .02, .06, 0.), part=(800, .5, .15, .03, .08, .3), long=(1500, SP.get('hairLen', 2.6) + 1.4, .16, .04, .12, 1.4),
             bun=(700, 2.2, .18, .03, .08, 0.))[style]
    n_, L, wid, c0, c1, grav = P
    crown = np.array([0, TOPY - .25, HEADC[2] - .45]); partx = .35 * np.sign(EYE_L[0]); bunp = BUNC
    bm_ = bmesh.new(); uvl_ = bm_.loops.layers.uv.new('UVMap')
    for ti in rng.choice(len(tris), n_, p=A_):
        a, b, c = tris[ti]; r1, r2 = rng.random(2)
        if r1 + r2 > 1: r1, r2 = 1 - r1, 1 - r2
        p = V[a] + (V[b] - V[a]) * r1 + (V[c] - V[a]) * r2
        clear = c0 + (c1 - c0) * rng.random(); Ls = L * (.75 + .35 * rng.random()); steps = 9; st = Ls / steps
        p, n = push(p, clear * .4)
        if style == 'short': d = p - crown; d[1] -= .4
        elif style == 'part': d = np.array([np.sign(p[0] - partx) or 1., -.25, 0]); d[2] -= .35 * (p[2] > HEADC[2] + .3)
        elif style == 'long': fr_ = max(p[2] - HEADC[2], 0); d = np.array([np.sign(p[0]) * (.6 + 1.2 * fr_), .1 + .3 * fr_, -1.0 - 1.5 * fr_])
        else: d = bunp - p
        pts = []; nrm = []
        for s_ in range(steps + 1):
            d = d - n * np.dot(d, n)
            if style in ('long', 'part'): d = d / (np.linalg.norm(d) + 1e-9) + np.array([0, -grav * (s_ / steps) ** 1.6, 0])
            if style in ('short', 'part') and (p[2] < HEADC[2] - .2 or p[1] < EYEY + .35):
                d = d / (np.linalg.norm(d) + 1e-9) * .3 + np.array([0, -1, 0]); d = d - n * np.dot(d, n); d /= np.linalg.norm(d) + 1e-9   # back and sides lie down
            if style == 'long':
                if p[2] > HEADC[2] - .3 and p[1] > EYEY - .2:   # over the head: combed back toward the nape
                    d = np.array([np.sign(p[0]) * .35, -.45, -1.0]); d = d - n * np.dot(d, n); d /= np.linalg.norm(d) + 1e-9
                elif p[1] < EYEY: d = d / (np.linalg.norm(d) + 1e-9) * .4 + np.array([0, -1, -.3])   # below the ears: fall, a little behind the shoulders
            d = d / (np.linalg.norm(d) + 1e-9)
            pts.append(p.copy()); nrm.append(n)
            if style == 'bun' and np.linalg.norm(bunp - p) < .5: break
            p, n = push(p + d * st, clear * (1 + (.15 if style == 'long' else .4) * s_ / steps))
        if len(pts) < 3: continue
        if any(q[1] > EYEY and kd.find(Vector(q))[2] > c1 * 1.8 + .05 for q in pts): continue   # lifted off the scalp: drop it
        u0 = rng.integers(0, 4) / 4; w = wid * (.7 + .6 * rng.random()); vs_ = []; prev_side = np.array([1., 0, 0])
        for j, (q, nn) in enumerate(zip(pts, nrm)):
            t = pts[min(j + 1, len(pts) - 1)] - pts[max(j - 1, 0)]; t = t / (np.linalg.norm(t) + 1e-9); side = np.cross(t, nn)
            if np.linalg.norm(side) < .5: side = prev_side   # strand running along the normal: keep the card lying flat
            side = side / (np.linalg.norm(side) + 1e-9); prev_side = side
            ww = w * (1 - .35 * j / len(pts))
            vs_.append((bm_.verts.new(mh(q - side * ww / 2)), bm_.verts.new(mh(q + side * ww / 2)), j / (len(pts) - 1)))
        for j in range(len(vs_) - 1):
            f = bm_.faces.new((vs_[j][0], vs_[j][1], vs_[j + 1][1], vs_[j + 1][0]))
            for l, (uu, vv) in zip(f.loops, ((u0, vs_[j][2]), (u0 + .25, vs_[j][2]), (u0 + .25, vs_[j + 1][2]), (u0, vs_[j + 1][2]))): l[uvl_].uv = (uu, vv)
    o = new_obj('hcards', bm_); return o
def strand_tex():
    W_, H_ = 512, 1024; r_ = np.random.default_rng(SEED + 41); rgba = np.zeros((H_, W_, 4))
    base = srgb(SP['hair']); hi = np.minimum(base * 1.5 + .05, 1)
    rgba[..., :3] = base * (.6 + .35 * r_.random(W_))[None, :, None]   # streaky even where the card is solid
    yy = np.arange(H_)[:, None] / H_      # 0 = top of the image = card tip (v flipped)
    for _ in range(1100):
        x = r_.random() * W_; xc = (x % (W_ / 4)) / (W_ / 4)
        if r_.random() < (2 * abs(xc - .5)) ** 1.5: continue      # fewer strands toward each card's edges
        wd = 1.2 + r_.random() * 2.2; ln = .55 + .45 * r_.random(); sh = .2 + .8 * r_.random()
        xs = np.arange(W_)[None, :]; wav = x + np.sin(yy * 9 + r_.random() * 6) * 2.5
        prof = np.clip(1 - np.abs(xs - wav) / wd, 0, 1)
        tip = np.clip((yy - (1 - ln)) / .12, 0, 1)            # strand ends at random length
        a = prof * tip
        col = base * (1 - sh * .6) + hi * sh * .6
        rgba[..., :3] = rgba[..., :3] * (1 - a[..., None]) + col * a[..., None]
        rgba[..., 3] = np.maximum(rgba[..., 3], a)
    im = bpy.data.images.new(f"{SP['id']}_strands", W_, H_, alpha=True); px = rgba[::-1].astype(np.float32)
    px[..., :3] = np.clip(px[..., :3], 0, 1); im.pixels.foreach_set(px.ravel()); im.pack(); im.alpha_mode = 'STRAIGHT'; return im
cards = strand_cards(HS) if HS in ('short', 'part', 'long', 'bun') else None
bun_cards = None
if HS == 'bun':
    # wrap the bun in strand cards: arcs around its centre at random tilts, so it reads as twisted hair
    rng_ = np.random.default_rng(SEED + 61); bc = BUNC.copy(); R = .6; SQ = np.array([1, .9, 1]); main = (bc - HEADC) / np.linalg.norm(bc - HEADC)
    bm_ = bmesh.new(); uvl_ = bm_.loops.layers.uv.new('UVMap')
    for _ in range(220):
        ax = main + rng_.normal(size=3) * .25; ax /= np.linalg.norm(ax); e1 = np.cross(ax, [0.3, 1, .2]); e1 /= np.linalg.norm(e1); e2 = np.cross(ax, e1)
        t0 = rng_.random() * 2 * math.pi; span = math.pi * (.7 + .8 * rng_.random()); rr = R * (1.01 + .08 * rng_.random()); w = .12 + .08 * rng_.random()
        sh_ = (rng_.random() - .5) * 1.4 * R      # offset along the axis: rings spread over the whole bun
        u0 = rng_.integers(0, 4) / 4; n_ = 10; rows = []
        for j in range(n_ + 1):
            t = t0 + span * j / n_; d = math.cos(t) * e1 + math.sin(t) * e2; rq = math.sqrt(max(rr * rr - sh_ * sh_, .01))
            ww = w * (1 - .4 * abs(2 * j / n_ - 1))
            a_ = bm_.verts.new(mh(bc + SQ * (d * rq + ax * (sh_ - ww / 2)))); b_ = bm_.verts.new(mh(bc + SQ * (d * rq + ax * (sh_ + ww / 2)))); rows.append((a_, b_, j / n_))
        for j in range(n_):
            f = bm_.faces.new((rows[j][0], rows[j][1], rows[j + 1][1], rows[j + 1][0]))
            for l, (uu, vv) in zip(f.loops, ((u0, rows[j][2]), (u0 + .25, rows[j][2]), (u0 + .25, rows[j + 1][2]), (u0, rows[j + 1][2]))): l[uvl_].uv = (uu, .15 + .7 * vv)
    bun_cards = new_obj('buncards', bm_)
hat = None; hatc = SP.get('hatColor')
if HS == 'cap':
    hat = scalp_shell('hat', .12, top_only=True, sub=1)
    bm_ = bmesh.new(); bmesh.ops.create_circle(bm_, cap_ends=True, segments=24, radius=.1)
    for v in bm_.verts: v.co = Vector((v.co.x * .95, -abs(v.co.y) * .9 - .02, 0))   # half-disc in front
    y0 = EYEY + .5 * (TOPY - EYEY) * .9
    for v in bm_.verts: v.co += mh(np.array([0, y0, HEADC[2] + .85]))
    bmesh.ops.rotate(bm_, verts=bm_.verts, cent=mh(np.array([0, y0, HEADC[2] + .85])), matrix=Matrix.Rotation(-.18, 3, 'X'))
    bmesh.ops.solidify(bm_, geom=bm_.faces[:], thickness=.006)
    hair_objs.append(scalp_shell('hair', .05, sub=0)); brim = new_obj('brim', bm_)
if HS == 'beanie':
    hat = scalp_shell('hat', .22, top_only=True, sub=2, extra=.2)
    hair_objs.append(scalp_shell('hair', .05, sub=0))
if HS == 'fedora':
    bm_ = bmesh.new(); top_ = TOPY + .25; band = EYEY + .55 * (TOPY - EYEY)
    bmesh.ops.create_cone(bm_, cap_ends=True, cap_tris=False, segments=28, radius1=.105, radius2=.09, depth=(top_ - band) * .1)
    for v in bm_.verts: v.co += mh(np.array([0, (top_ + band) / 2, HEADC[2] - .05]))
    b2 = bmesh.new(); bmesh.ops.create_circle(b2, cap_ends=True, segments=32, radius=.17)
    for v in b2.verts: v.co += mh(np.array([0, band, HEADC[2] - .05]))
    bmesh.ops.solidify(b2, geom=b2.faces[:], thickness=.005)
    hat = new_obj('hat', bm_); brim = new_obj('brim', b2)
    hair_objs.append(scalp_shell('hair', .05, sub=0))
glasses = None
if SP.get('glasses') or SP.get('sunglasses'):
    # frame as beveled curves (closed rings + temples + bridge), converted to one mesh
    cu = bpy.data.curves.new('glasses', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .0013; cu.bevel_resolution = 2
    def poly(pts, closed=False):
        sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
        for pt, q in zip(sp.points, pts): pt.co = (q.x, q.y, q.z, 1)
        sp.use_cyclic_u = closed
    fr = []
    for e in (EYE_L, EYE_R):
        c = e + np.array([0, -.01, .3]); w_, h_ = .25, .17
        poly([mh(c + np.array([math.cos(a) * w_ * (1 + .12 * math.cos(a) ** 2), math.sin(a) * h_, 0])) for a in np.linspace(0, 2 * math.pi, 28, endpoint=False)], True)
        poly([mh(c + np.array([np.sign(e[0]) * w_ * 1.1, .03, 0])), mh(np.array([np.sign(e[0]) * (abs(e[0]) + .42), e[1] + .05, e[2] - .9]))])
        fr.append(c)
    poly([mh(fr[0] + np.array([-np.sign(fr[0][0]) * .25, .04, 0])), mh((fr[0] + fr[1]) / 2 + np.array([0, .07, .02])), mh(fr[1] + np.array([-np.sign(fr[1][0]) * .25, .04, 0]))])
    co_ = bpy.data.objects.new('gcurve', cu); bpy.context.scene.collection.objects.link(co_)
    dg = bpy.context.evaluated_depsgraph_get(); m2 = bpy.data.meshes.new_from_object(co_.evaluated_get(dg))
    bpy.data.objects.remove(co_); m2.name = 'glasses'; glasses = bpy.data.objects.new('glasses', m2); bpy.context.scene.collection.objects.link(glasses)
    for p_ in m2.polygons: p_.use_smooth = True
    if SP.get('sunglasses'):
        bm_ = bmesh.new()
        for e in (EYE_L, EYE_R):
            c = e + np.array([0, -.01, .31]); vs = [bm_.verts.new(mh(c + np.array([math.cos(a) * .25, math.sin(a) * .16, 0]))) for a in np.linspace(0, 2 * math.pi, 24, endpoint=False)]; bm_.faces.new(vs)
        lens = new_obj('lens', bm_)
    head_obj_list.append(glasses)

eyes = []
for nm, gname in (('eyeL', 'helper-l-eye'), ('eyeR', 'helper-r-eye')):
    ev = np.array(sorted({v for i, gg in enumerate(FGRP) if gg == gname for v in FACES[i]})); c = V[ev].mean(0); r = np.linalg.norm(V[ev] - c, axis=1).mean()
    bm_ = bmesh.new(); bmesh.ops.create_uvsphere(bm_, u_segments=32, v_segments=20, radius=r * .1)
    for v in bm_.verts: v.co = Vector((v.co.x, -v.co.z, v.co.y))   # pole -> forward (-y in Blender)
    uvl_ = bm_.loops.layers.uv.new('UVMap')
    for f in bm_.faces:
        for l in f.loops:
            co = l.vert.co; l[uvl_].uv = (.5 + co.x / (2 * r * .1), .5 + co.z / (2 * r * .1))
    for v in bm_.verts: v.co += tob(c)
    o = new_obj(nm, bm_); eyes.append(o)
# mouth cavity: a dark inward-facing ellipsoid behind the teeth, so an open mouth never shows through the head
tv = np.array(sorted({v for i, gg in enumerate(FGRP) if 'teeth' in gg or gg == 'helper-tongue' for v in FACES[i]}))
lo_, hi_ = V[tv].min(0), V[tv].max(0); cen = (lo_ + hi_) / 2; rad = (hi_ - lo_) / 2
cen[0] = 0; cen[1] -= rad[1] * .2; cen[2] -= rad[2] * .3
bm_ = bmesh.new(); bmesh.ops.create_uvsphere(bm_, u_segments=20, v_segments=12, radius=1)
for v in bm_.verts: v.co = tob(cen + np.array([v.co.x * rad[0] * 1.0, v.co.y * rad[1] * 1.6, v.co.z * rad[2] * 1.1]))
bmesh.ops.reverse_faces(bm_, faces=bm_.faces[:])
cavity = new_obj('cavity', bm_)
# shoes: a smooth hull around each foot, sole flattened
shoes = []
if True:
    for side in (1, -1):
        fv = np.where((W_FOOT > .45) & (np.sign(V[:, 0]) == side) & np.isin(np.arange(N), body_v))[0]
        if len(fv) < 8: continue
        pts = V[fv] + VN[fv] * .13
        floor = V[fv, 1].min() - .05
        pts[:, 1] = np.maximum(pts[:, 1], floor)
        bm_ = bmesh.new(); vs = [bm_.verts.new(tob(p)) for p in pts]
        bmesh.ops.convex_hull(bm_, input=vs); [bm_.verts.remove(v) for v in [v for v in bm_.verts if not v.link_faces]]
        bmesh.ops.subdivide_edges(bm_, edges=bm_.edges[:], cuts=1, use_grid_fill=True, smooth=.6)
        m_ = bpy.data.meshes.new(f'shoe{side}'); bm_.to_mesh(m_); bm_.free(); o = bpy.data.objects.new(f'shoe{side}', m_); bpy.context.scene.collection.objects.link(o)
        for p in m_.polygons: p.use_smooth = True
        # sole stripe by height: vertex colour drives a 2-tone material
        vc = m_.color_attributes.new('Col', 'BYTE_COLOR', 'POINT'); zmin = min(v.co.z for v in m_.vertices)
        for i, v in enumerate(m_.vertices): vc.data[i].color = (1, 1, 1, 1) if v.co.z < zmin + .012 else (0, 0, 0, 1)
        bone = 'foot.L' if side > 0 else 'foot.R'
        o.vertex_groups.new(name=bone).add(list(range(len(m_.vertices))), 1.0, 'REPLACE'); o.parent = ao; o.modifiers.new('rig', 'ARMATURE').object = ao
        shoes.append(o)
    head_obj_list[:] = [o for o in head_obj_list if not o.name.startswith('shoe')]

def hair_uv(o):
    """Spherical UVs around the head centre: u around, v up; textures streak along v."""
    me_ = o.data; uvl_ = me_.uv_layers.new(name='UVMap'); c = tob(HEADC)
    for poly in me_.polygons:
        for li in poly.loop_indices:
            co = me_.vertices[me_.loops[li].vertex_index].co - c
            uvl_.data[li].uv = ((math.atan2(co.x, co.y) / math.pi + 1) * 2, (co.z + .25) * 3)
def hair_tex():
    HSZ = 1024; img_ = np.zeros((HSZ, HSZ)); r_ = np.random.default_rng(SEED + 21)
    if HS == 'curly':
        yy_, xx_ = np.mgrid[0:HSZ, 0:HSZ]
        for _ in range(2600):
            cx, cy, rad = r_.random() * HSZ, r_.random() * HSZ, 4 + r_.random() * 7
            x0, x1, y0, y1 = int(max(cx - rad - 2, 0)), int(min(cx + rad + 2, HSZ)), int(max(cy - rad - 2, 0)), int(min(cy + rad + 2, HSZ))
            d = np.hypot(xx_[y0:y1, x0:x1] - cx, yy_[y0:y1, x0:x1] - cy)
            ring_ = np.clip(1 - np.abs(d - rad) / 1.6, 0, 1) * (np.arctan2(yy_[y0:y1, x0:x1] - cy, xx_[y0:y1, x0:x1] - cx) > -2.2)
            img_[y0:y1, x0:x1] = np.maximum(img_[y0:y1, x0:x1], ring_ * (.5 + .5 * r_.random()))
    else:
        cols_ = r_.random(HSZ); img_ = np.tile(cols_, (HSZ, 1)); img_ = .5 * img_ + .5 * np.roll(img_, 1, 1)
        img_ = img_ * (.85 + .15 * noise2(HSZ, 32, SEED + 22))
    base = srgb(SP['hair']); hi = np.minimum(base * 1.9 + .06, 1)
    rgb = base * (1 - img_[..., None] * .7) + hi * img_[..., None] * .7
    return mkimg(f"{SP['id']}_hair", rgb, HSZ)
# ================================================================== materials
def pmat(name, col=None, rough=.6, img=None, orm=None, alpha=None, metal=0.0, double=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    if col is not None: b.inputs['Base Color'].default_value = tuple(lin(srgb(col))) + (1,)
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if img is not None:
        tn = m.node_tree.nodes.new('ShaderNodeTexImage'); tn.image = img; m.node_tree.links.new(tn.outputs['Color'], b.inputs['Base Color'])
    if orm is not None:
        tn = m.node_tree.nodes.new('ShaderNodeTexImage'); tn.image = orm; sp = m.node_tree.nodes.new('ShaderNodeSeparateColor')
        m.node_tree.links.new(tn.outputs['Color'], sp.inputs['Color']); m.node_tree.links.new(sp.outputs['Green'], b.inputs['Roughness']); m.node_tree.links.new(sp.outputs['Blue'], b.inputs['Metallic'])
    if alpha is not None: b.inputs['Alpha'].default_value = alpha; m.blend_method = 'BLEND'
    m.use_backface_culling = not double
    return m
M = {'body': pmat('body', img=body_img, orm=orm_img), 'eye': pmat('eye', '#ffffff'), 'lash': pmat('lash', SP.get('lashColor', '#100b09'), .9, double=True),
     'teeth': pmat('teeth', '#ece6da', .3), 'mouth': pmat('mouth', '#5e242a', .7), 'molar': pmat('molar', '#5a4a40', .6),
     'skirt': pmat('skirt', SP['top'] if OUT == 'dress' else SP['top'], .85, double=True)}
_tb = M['teeth'].node_tree.nodes['Principled BSDF']; _tb.inputs['Emission Color'].default_value = (.55, .5, .44, 1); _tb.inputs['Emission Strength'].default_value = .35  # teeth stay clean in lip shadow
for k in MATS: me.materials.append(M[k])
hm = pmat('hair', None, .8 if HS == 'curly' else .5, img=hair_tex(), double=True)
for o in hair_objs: hair_uv(o); o.data.materials.append(hm)
if cards is not None:
    cm = pmat('strands', None, .62, img=strand_tex(), double=True); nt = cm.node_tree; tn = [n for n in nt.nodes if n.type == 'TEX_IMAGE'][0]
    gt = nt.nodes.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = .5
    nt.links.new(tn.outputs['Alpha'], gt.inputs[0]); nt.links.new(gt.outputs[0], nt.nodes['Principled BSDF'].inputs['Alpha'])
    cards.data.materials.append(cm)
    if bun_cards is not None: bun_cards.data.materials.append(cm)
em = pmat('eyeball', img=eye_img, rough=.06)
for o in eyes: o.data.materials.append(em)
shm = pmat('shoe', SP.get('shoe', '#f1f1ee'), .55)
for o in shoes: o.data.materials.append(shm)
if hat is not None:
    hmat = pmat('hat', hatc or '#2f6b4f', .8); hat.data.materials.append(hmat)
    for o in head_obj_list:
        if o.name in ('brim',): o.data.materials.append(hmat)
cavity.data.materials.append(pmat('cavity', '#2a0d10', 1.0))
if glasses is not None: glasses.data.materials.append(pmat('frame', '#1e1d22', .35, double=True))
for o in head_obj_list:
    if o.name.startswith('lens'): o.data.materials.append(pmat('lens', '#0b0c10', .05, alpha=.85))
# rigid head pieces follow the head bone
hb = ao.data.bones['head']; inv = (ao.matrix_world @ hb.matrix_local @ Matrix.Translation((0, hb.length, 0))).inverted()
for o in head_obj_list:
    o.parent = ao; o.parent_type = 'BONE'; o.parent_bone = 'head'; o.matrix_parent_inverse = inv

# ================================================================== export
for o in bpy.context.scene.objects: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=A.out, export_format='GLB', export_skins=True, export_morph=True, export_morph_normal=False,
                          export_animations=False, export_yup=True, export_image_format='JPEG', export_jpeg_quality=88, export_extras=True)
print('wrote', A.out, 'verts', len(me.vertices), 'keys', len(me.shape_keys.key_blocks) - 1, 'head pieces', [o.name for o in head_obj_list])
