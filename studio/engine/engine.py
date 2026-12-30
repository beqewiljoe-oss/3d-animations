"""Everything a film needs: Blender helpers, the character rig, props, camera moves, easing.
A shots.py starts with `from engine import *`. film.py sets the environment and renders. See references/engine.md."""
import bpy, os, sys, math, json, hashlib, numpy as np
from mathutils import Vector, Matrix
from PIL import ImageFont as _IF
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
if HERE not in sys.path: sys.path.insert(0, HERE)
from sdf import hexc
from mats import mat
from cast import smooth
from fchars import build, CFG
DRAFT = os.environ.get('R_QUALITY', 'draft') == 'draft'; REEL = os.path.abspath(os.environ.get('R_REEL', '.')); CAST = os.environ.get('R_CAST', os.path.join(ROOT, 'cast')); FPS = 24
FONTF = os.environ.get('R_FONT', os.path.join(ROOT, 'assets', 'font.ttf'))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
TL = json.load(open(os.path.join(REEL, 'timeline.json'))); CL = {c['id']: c for c in TL['clips']}; TOT = TL['total']; NF = round(TOT * FPS)
rng = np.random.default_rng(3); D2R = math.pi / 180


def tex(name):
    """path of a picture: the reel's own tex/ folder first, then the shared assets/"""
    for p in (os.path.join(REEL, 'tex', name), os.path.join(ROOT, 'assets', name)):
        if os.path.exists(p): return p
    raise FileNotFoundError(f'{name}: put it in {REEL}/tex')


def clip(id): return CL[id]['s'], CL[id]['e']
def word(id, n=0):
    """start of the n-th word of a clip: put the picture's event on the word that names it"""
    return [w for w in TL['words'] if w['id'] == id][n]['s']


def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def eo(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3
def ei(x): x = min(1, max(0, x)); return x ** 3
def seg(t, a, b, f=ease): return f((t - a) / (b - a))
def lerp(a, b, k): return tuple(x + (y - x) * k for x, y in zip(a, b))
def wob(t, s=0, f=1.0): return math.sin(t * 2.1 * f + s * 5.3) * .6 + math.sin(t * 3.7 * f + s * 2.1) * .4


def path_flow(t, keys):
    """smooth camera path through (time, value...) keys: Hermite with natural tangents, never stops at a key"""
    T = [k[0] for k in keys]; V_ = [np.hstack([np.array(q, float).ravel() for q in k[1:]]) for k in keys]
    if t <= T[0]: return V_[0]
    if t >= T[-1]: return V_[-1]
    i = max(j for j in range(len(T) - 1) if T[j] <= t)
    def tan(j):
        if j == 0: return (V_[1] - V_[0]) / (T[1] - T[0])
        if j == len(T) - 1: return (V_[-1] - V_[-2]) / (T[-1] - T[-2]) * .35
        a, b = T[j] - T[j - 1], T[j + 1] - T[j]; return ((V_[j] - V_[j - 1]) / a * b + (V_[j + 1] - V_[j]) / b * a) / (a + b)
    h = T[i + 1] - T[i]; u = (t - T[i]) / h
    return (2 * u ** 3 - 3 * u * u + 1) * V_[i] + (u ** 3 - 2 * u * u + u) * h * tan(i) + (-2 * u ** 3 + 3 * u * u) * V_[i + 1] + (u ** 3 - u * u) * h * tan(i + 1)


def path(t, keys):
    """monotone cubic through (time, value...) keys: never overshoots, so the camera can stop on a thing"""
    K = [q[0] for q in keys]; t = min(max(t, K[0]), K[-1]); i = max(0, min(len(K) - 2, sum(k <= t for k in K) - 1)); F_ = lambda q: [float(z) for v in q[1:] for z in (v if isinstance(v, (tuple, list)) else (v,))]; P_ = [F_(q) for q in keys]; h = [K[j + 1] - K[j] for j in range(len(K) - 1)]; o_ = []
    for c in range(len(P_[0])):
        d = [(P_[j + 1][c] - P_[j][c]) / h[j] for j in range(len(h))]
        def m(j):
            if j == 0: return d[0] * .5
            if j == len(h): return d[-1]
            if d[j - 1] * d[j] <= 0: return 0.
            a, b = 2 * h[j] + h[j - 1], h[j] + 2 * h[j - 1]; return (a + b) / (a / d[j - 1] + b / d[j])
        u = (t - K[i]) / h[i]; y0, y1 = P_[i][c], P_[i + 1][c]; o_.append(y0 * (1 + 2 * u) * (1 - u) ** 2 + h[i] * m(i) * u * (1 - u) ** 2 + y1 * u * u * (3 - 2 * u) + h[i] * m(i + 1) * u * u * (u - 1))
    return o_


# ---------------------------------------------------------------- helpers to build things
class Set:
    def __init__(s, name): s.c = bpy.data.collections.new(name); sc.collection.children.link(s.c)
    def add(s, o): s.c.objects.link(o); return o


def mesh_obj(S, name, v, f, m, col=None, smooth_=True, uv=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, q)) for q in v], [], [tuple(map(int, q)) for q in f]); me.update()
    if smooth_: me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool))
    if col is not None:
        at = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); c = np.asarray(col, np.float32); c = np.repeat(c[None], len(v), 0) if c.ndim == 1 else c
        at.data.foreach_set('color', np.hstack([c, np.ones((len(c), 1), np.float32)]).ravel())
    if uv is not None:
        L = me.uv_layers.new(name='UV'); idx = np.array([l.vertex_index for l in me.loops]); L.data.foreach_set('uv', np.asarray(uv, np.float32)[idx].ravel())
    me.materials.append(m); o = bpy.data.objects.new(name, me); S.add(o); return o


def tri_obj(S, name, v, t, c, m):
    me = bpy.data.meshes.new(name); fill(me, v, t, c); me.materials.append(m); o = bpy.data.objects.new(name, me); S.add(o); return o


def fill(me, v, t, c):
    me.clear_geometry(); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.astype(np.float32).ravel()); me.loops.add(t.size); me.loops.foreach_set('vertex_index', t.ravel().astype(np.int32))
    me.polygons.add(len(t)); me.polygons.foreach_set('loop_start', np.arange(0, t.size, 3, dtype=np.int32)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.ones(len(t), bool))
    at = me.color_attributes.get('Col') or me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.hstack([c, np.ones((len(c), 1), np.float32)]).astype(np.float32).ravel())


def lathe(S, name, prof, m, col=None, n=64, loc=(0, 0, 0), uvm=False):
    P = np.array(prof, float); a = np.linspace(0, 2 * np.pi, n, endpoint=False); v = [(r * np.cos(k), r * np.sin(k), z) for r, z in P for k in a]
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(P) - 1) for j in range(n)]
    uv = [(.5 + q[0] / (2 * P[:, 0].max()), .5 + q[1] / (2 * P[:, 0].max())) for q in v] if uvm else None
    o = mesh_obj(S, name, v, f, m, col, uv=uv); o.location = loc; return o


def rbox(S, name, size, m, col=None, loc=(0, 0, 0), r=.03, rot=(0, 0, 0), seg_=3):
    bpy_mesh = bpy.data.meshes.new(name); x, y, z = [s / 2 for s in size]
    v = [(a * x, b * y, c * z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]; f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    bpy_mesh.from_pydata(v, [], f); bpy_mesh.update(); bpy_mesh.polygons.foreach_set('use_smooth', np.ones(6, bool))
    if col is not None:
        at = bpy_mesh.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.tile(np.r_[col, 1], 8).astype(np.float32))
    bpy_mesh.materials.append(m); o = S.add(bpy.data.objects.new(name, bpy_mesh)); o.location = loc; o.rotation_euler = rot
    if r: b = o.modifiers.new('b', 'BEVEL'); b.width = r; b.segments = seg_; b.use_clamp_overlap = True; o.modifiers.new('w', 'WEIGHTED_NORMAL')
    return o


def light(S, kind, loc, tgt, power, col=(1, 1, 1), size=1., spot=60, blend=.6):
    l = bpy.data.lights.new('l', kind); l.energy = power; l.color = col
    if kind == 'AREA': l.size = size
    else: l.shadow_soft_size = size
    if kind == 'SPOT': l.spot_size = spot * D2R; l.spot_blend = blend
    o = S.add(bpy.data.objects.new('l', l)); o.location = loc
    if kind != 'POINT': o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o


def emis(name, col, k):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = k; b.inputs['Specular IOR Level'].default_value = 0; return m


def simple(name, col, rough=.6, metal=0, coat=0, tex=None, scale=1., emit=0., bump=0., self_=0.):
    """a material; tex = full path of a picture (use tex('name.png')), emit = how much the picture glows, self_ = own glow"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; b.inputs['Coat Weight'].default_value = coat
    if self_: b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = self_
    if bump:
        n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 4; g = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(g.outputs['Object'], n.inputs['Vector']); u = nt.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value = bump; u.inputs['Distance'].default_value = .02; nt.links.new(n.outputs['Fac'], u.inputs['Height']); nt.links.new(u.outputs['Normal'], b.inputs['Normal'])
    if tex:
        i = nt.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(os.path.abspath(tex)); u = nt.nodes.new('ShaderNodeUVMap'); g = nt.nodes.new('ShaderNodeMapping'); g.inputs['Scale'].default_value = (scale, scale, scale)
        nt.links.new(u.outputs[0], g.inputs[0]); nt.links.new(g.outputs[0], i.inputs[0]); nt.links.new(i.outputs[0], b.inputs['Base Color'])
        if emit: nt.links.new(i.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = emit
    return m


def text(S, s, size, m, loc, rot=(math.pi / 2, 0, 0), depth=.03):
    c = bpy.data.curves.new('txt', 'FONT'); c.font = FONT; c.body = s; c.size = size; c.extrude = depth; c.bevel_depth = size * .012; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.materials.append(m)
    o = S.add(bpy.data.objects.new('txt', c)); o.location = loc; o.rotation_euler = rot; return o


FONT = bpy.data.fonts.load(FONTF); _F = _IF.truetype(FONTF, 1000)
def width(w, size): return _F.getlength(w) / 1000 * size
HEADP = {'head', 'teeth', 'tongue', 'eye', 'glint', 'brow', 'hair', 'pony', 'strand', 'bun', 'earring', 'glasses'}
ER = .168
SKIN = {k: v['skin'] for k, v in CFG.items()}


class Rig:
    """a character that can look, blink, talk, turn the head and (seated) move the arms"""
    def __init__(s, S, who, mouths=('smile', 'shut'), sit=False, arms=False):
        files = [f'{who}_hd.npz', f'{who}_{"sit" if sit else "stand"}.npz']; arms = arms or sit   # a seated body has no arms of its own: they are posed
        s.who, s.S, s.arms = who, S, arms; s.root = S.add(bpy.data.objects.new(who, None)); s.head = S.add(bpy.data.objects.new(who + 'h', None)); s.piv = Vector((0, .07, 2.38)); s.head.parent = s.root; s.head.location = s.piv
        s.eyes, s.glints, s.brows, s.lids, s.mouth = [], [], [], [], {}
        for f in files: s.load(f)
        for k in mouths: s.load(f'{who}_m_{k}.npz', k)
        for i, e in enumerate(s.eyes):       # upper lids: half shells hidden behind the open lid until a blink
            c = e['c']; r = ER + .013; n = 28; v = []; fa = []
            for a in range(13):
                for b in range(n): th = a / 12 * math.pi / 2; ph = b / n * 2 * math.pi; v.append((r * math.sin(th) * math.cos(ph), r * math.sin(th) * math.sin(ph), r * math.cos(th)))
            for a in range(12):
                for b in range(n): fa.append((a * n + b, a * n + (b + 1) % n, (a + 1) * n + (b + 1) % n, (a + 1) * n + b))
            col = np.repeat(hexc(SKIN[who])[None] * .93, len(v), 0); col[-n:] = hexc('1a100c'); o = mesh_obj(S, 'lid', v, fa, mat('skin'), col); o.parent = s.head; o.location = Vector(c) - s.piv; s.lids.append(o)
        if arms: s.armobj = {}
        s.pose()

    def load(s, f, key=None):
        d = np.load(os.path.join(CAST, f)); s.h = float(d['h']); s.root.scale = (s.h,) * 3
        for i, (n, k) in enumerate(zip(d['names'], d['mats'])):
            n = str(n)
            if s.arms and key is None and n in ('top', 'cardigan', 'hand'): continue
            v, t, c = d[f'v{i}'], d[f't{i}'], d[f'c{i}']
            hd = n in HEADP or (n == 'tie' and s.who == 'malika')
            piv = np.array(s.piv) if hd else np.zeros(3)
            if n in ('eye', 'brow'): cen = v.mean(0) if n == 'brow' else (v.max(0) + v.min(0)) / 2
            else: cen = piv
            o = tri_obj(s.S, n, v - cen, t, c, mat(str(k)))
            if hd: o.parent = s.head; o.location = Vector((cen - piv).tolist())
            else: o.parent = s.root
            if n == 'eye': s.eyes.append(dict(o=o, c=tuple(cen)))
            elif n == 'glint': s.glints.append(o)
            elif n == 'brow': s.brows.append(dict(o=o, l=o.location.copy(), s=1 if cen[0] > 0 else -1))
            if key: s.mouth.setdefault(key, []).append(o)

    def pose(s, m=None, gaze=(0, 0), blink=0., brow=(0, 0), yaw=0, pitch=0, roll=0, lean=0., arms=None, hands=None, headz=0.):
        """gaze in degrees (right of the character +, up +); brow = (lift, worry); yaw/pitch/roll in degrees"""
        if s.mouth:
            m = m or next(iter(s.mouth)); assert m in s.mouth, f'{s.who}: mouth {m!r} is not loaded; loaded: {sorted(s.mouth)}'
            for k, L in s.mouth.items():
                for o in L: o.hide_render = k != m or (m in ('shut', 'grin', 'sad') and o.name.split('.')[0] in ('teeth', 'tongue'))
        for e in s.eyes: e['o'].rotation_euler = (gaze[1] * -D2R, 0, gaze[0] * D2R)
        for g in s.glints: g.hide_render = blink > .35
        for l in s.lids: l.rotation_euler = ((-52 + 92 * blink) * D2R, 0, 0)
        for b in s.brows: b['o'].location = b['l'] + Vector((0, -.004, brow[0])); b['o'].rotation_euler = (0, b['s'] * brow[1] * D2R, 0)
        s.head.rotation_euler = (pitch * -D2R, roll * D2R, yaw * D2R); s.head.location = s.piv + Vector((0, 0, headz)); s.lean = lean
        if s.arms: s.setarms(arms, hands)

    def setarms(s, arms, hands):
        A = {}
        for k in (-1, 1):
            w = np.round(np.array(arms[k]) / .012) * .012 if arms else np.array((k * .36, -.62, 1.66)); S_ = np.array((k * .385 * (1.03 if s.who == 'examiner' else 1), .06, 2.06)); d = w - S_; L = np.linalg.norm(d); a, b = .50, .47; L = min(L, .95); w = S_ + d / np.linalg.norm(d) * L
            u = d / np.linalg.norm(d); x = (a * a - b * b + L * L) / (2 * L); hgt = math.sqrt(max(0, a * a - x * x)); pole = np.array((k * .55, .35, -1.)); pole = pole - u * (pole @ u); pole /= np.linalg.norm(pole); e = S_ + u * x + pole * hgt; A[k] = (tuple(S_), tuple(e), tuple(w))
        hh = .024 if DRAFT else .0145; key = hashlib.md5(repr((s.who, hh, [[round(float(q), 3) for p in A[k] for q in p] for k in A], hands)).encode()).hexdigest()[:16]; fn = f'{CAST}/arms/{key}.npz'
        if not os.path.exists(fn):
            o, h = build(s.who, hh=hh, only={'top', 'cardigan', 'hand'}, ARMS=A, HANDS=hands, GRIP=False, CLIP=False, SIT=True); D = {}
            for i, (n, v, t, c, m) in enumerate(o): D[f'v{i}'] = smooth(v, t, 3); D[f't{i}'] = t; D[f'c{i}'] = c
            os.makedirs(f'{CAST}/arms', exist_ok=True); np.savez(f'{fn[:-4]}.{os.getpid()}.npz', names=[x[0] for x in o], mats=[x[4] for x in o], **D); os.replace(f'{fn[:-4]}.{os.getpid()}.npz', fn)
        if getattr(s, 'akey', None) == key: return
        s.akey = key; d = np.load(fn)
        for i, (n, k) in enumerate(zip(d['names'], d['mats'])):
            if i not in s.armobj: me = bpy.data.meshes.new(str(n)); me.materials.append(mat(str(k))); o = s.S.add(bpy.data.objects.new(str(n), me)); o.parent = s.root; s.armobj[i] = o
            fill(s.armobj[i].data, d[f'v{i}'], d[f't{i}'], d[f'c{i}'])

    def at(s, loc, ang, lean=0, extra=0.): s.root.location = loc; s.root.rotation_euler = (lean * D2R, 0, ang * D2R)


class Clock:
    """ring of 60 ticks + digits"""
    def __init__(s, S, R=.8):
        s.root = S.add(bpy.data.objects.new('clk', None)); n = 60; s.n = n; v = []; f = []
        for i in range(n):
            a = math.pi / 2 - 2 * math.pi * (i + .5) / n; u = np.array((math.cos(a), 0, math.sin(a))); w = np.array((-math.sin(a), 0, math.cos(a))); b = len(v)
            for r_ in (R - .10, R + .10):
                for y in (-.03, .03):
                    for q in (-.026, .026): v.append(u * r_ + w * q + np.array((0, y, 0)))
            f += [(b + p[0], b + p[1], b + p[2], b + p[3]) for p in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
        m = bpy.data.materials.new('tick'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; nt.links.new(a.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.6; b.inputs['Base Color'].default_value = (.03, .04, .08, 1); b.inputs['Roughness'].default_value = .4
        s.o = mesh_obj(S, 'ticks', v, f, m, (0, 0, 0), smooth_=False); s.o.parent = s.root; s.mt = emis('dig', hexc('fff1dc'), 1.5); s.tx = text(S, '0:40', .50 * R / .8, s.mt, (0, -.02, 0)); s.tx.parent = s.root
        s.bk = lathe(S, 'disc', [(0.001, -.03), (R + .17, -.03), (R + .2, 0), (R + .17, .03), (.001, .03)], simple('disc', hexc('141a30'), .45, coat=.3)); s.bk.rotation_euler = (math.pi / 2, 0, 0); s.bk.location = (0, .06, 0); s.bk.parent = s.root

    def set(s, sec, col=(1., .36, .06), rest=(.05, .07, .15)):
        c = np.zeros((s.n, 3), np.float32); k = sec / 120 * s.n
        for i in range(s.n): w = min(1, max(0, k - i)); c[i] = np.array(col) * w + np.array(rest) * (1 - w)
        s.o.data.color_attributes['Col'].data.foreach_set('color', np.hstack([np.repeat(c, 8, 0), np.ones((s.n * 8, 1), np.float32)]).astype(np.float32).ravel()); s.o.data.update()
        q = int(sec + 1e-6); b = f'{q // 60}:{q % 60:02d}'
        if s.tx.data.body != b: s.tx.data.body = b


# ---------------------------------------------------------------- props
GOLD = simple('gold', hexc('f3b233'), .24, metal=1, self_=.10); CREAM = simple('cream', hexc('fff0d8'), .35, coat=.4, self_=.35); ORG = simple('orgt', hexc('ff5a08'), .35, coat=.4, self_=.22)


class Word:
    """one object per letter, so that every letter can move"""
    def __init__(s, S, w, size, m, depth=.07, bevel=.012):
        s.root = S.add(bpy.data.objects.new('wd', None)); s.L = []; W = _F.getlength(w) / 1000 * size; s.w = W; s.size = size
        for i, ch in enumerate(w):
            c = bpy.data.curves.new('ltr', 'FONT'); c.font = FONT; c.body = ch; c.size = size; c.extrude = depth; c.bevel_depth = size * bevel; c.bevel_resolution = 2; c.align_x = 'CENTER'; c.align_y = 'BOTTOM_BASELINE'; c.materials.append(m)
            o = S.add(bpy.data.objects.new('ltr', c)); o.parent = s.root; o.rotation_euler = (math.pi / 2, 0, 0); x = (_F.getlength(w[:i + 1]) - _F.getlength(ch) / 2) / 1000 * size - W / 2; s.L.append((o, x))
    def rest(s):
        for o, x in s.L: o.location = (x, 0, 0); o.rotation_euler = (math.pi / 2, 0, 0); o.scale = (1, 1, 1)
    def show(s, on):
        for o, x in s.L: o.hide_render = not on


def star_field(S, n=170, lo=-.25, sp=1.1):
    st = emis('star', hexc('dfe8ff'), 3.5); r2 = np.random.default_rng(5); b = None
    for i in range(n):
        a = r2.uniform(0, 2 * math.pi); e = r2.uniform(lo, 1.25); R = 60; o = lathe(S, 'st', [(.001, -1), (1, 0), (.001, 1)], st, n=4) if b is None else S.add(bpy.data.objects.new('st', b.data)); b = b or o; z = r2.uniform(.08, .24); o.scale = (z,) * 3; o.location = (R * math.sin(a) * math.cos(e), R * math.cos(a) * math.cos(e), R * math.sin(e) + 2)


def moon(S, r, loc, name='moon', k=.95):
    n, m = 64, 40; v = []; c = []; q = np.random.default_rng(8); cr = [(q.normal(size=3), q.uniform(.12, .34)) for _ in range(16)]; cr = [(d / np.linalg.norm(d), a) for d, a in cr]
    for i in range(m):
        for j in range(n):
            th = (i + .01) / (m - .98) * math.pi; ph = 2 * math.pi * j / n; d = np.array((math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th))); h = 1.; sh = 1.
            for u, a in cr:
                g = math.acos(max(-1, min(1, d @ u))) / a
                if g < 1.25: h -= .035 * max(0, 1 - g * g); h += .012 * math.exp(-((g - 1.05) / .12) ** 2); sh -= .42 * max(0, 1 - g ** 3)
            v.append(d * r * h); c.append(hexc('ffe9b8') * sh)
    f = [(i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n) for i in range(m - 1) for j in range(n)]
    mt = simple(name, (1, 1, 1), .9); nt = mt.node_tree; a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; nt.links.new(a.outputs[0], nt.nodes['Principled BSDF'].inputs['Base Color']); nt.links.new(a.outputs[0], nt.nodes['Principled BSDF'].inputs['Emission Color']); nt.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = k
    o = mesh_obj(S, name, v, f, mt, np.array(c)); o.location = loc; return o


def ball(S, nm, r, m, n=20): return lathe(S, nm, [(r * math.sin(k * math.pi / 14) + .0005, -r * math.cos(k * math.pi / 14)) for k in range(15)], m, n=n)


def cloud(S, loc, s_, m, seed):
    q = np.random.default_rng(seed); e = S.add(bpy.data.objects.new('cl', None)); e.location = loc; e.scale = (s_,) * 3
    for i in range(7): x = (i - 3) * .42; o = ball(S, 'puff', 1, m, 28); r = .62 - .055 * abs(i - 3) ** 1.5 + q.uniform(-.06, .06); o.scale = (r, r * .8, r * .72); o.location = (x, q.uniform(-.2, .2), q.uniform(-.04, .08)); o.parent = e
    return e


def book(S, open_=.42):
    e = S.add(bpy.data.objects.new('book', None)); cv = simple('cover', hexc('c2381f'), .45, coat=.2); pg = simple('page', hexc('fff6e2'), .8, self_=.18); ink = simple('ink', hexc('8b8fa8'), .8)
    for sx in (-1, 1):
        h = S.add(bpy.data.objects.new('bh', None)); h.parent = e; h.rotation_euler = (0, -sx * open_, 0)
        q = rbox(S, 'bc', (.36, .52, .022), cv, loc=(sx * .18, 0, 0), r=.008); q.parent = h; q = rbox(S, 'bp', (.33, .48, .05), pg, loc=(sx * .17, 0, .035), r=.012); q.parent = h
        for k in range(8): q = rbox(S, 'ln', (.24 - .05 * (k % 3 == 2), .014, .004), ink, loc=(sx * .17, .18 - k * .05, .062), r=0); q.parent = h
    return e


IM = lambda f: bpy.data.images.load(tex(f), check_existing=True)
def E0(S, n): return S.add(bpy.data.objects.new(n, None))
def texnode(o): return next(n for n in o.data.materials[0].node_tree.nodes if n.type == 'TEX_IMAGE')
def plane(S, nm, w, h, pic, emit=.6):
    """a picture standing in space, facing -y"""
    return mesh_obj(S, nm, [(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [(0, 1, 2, 3)], simple(nm, (.02, .02, .02), .45, tex=tex(pic), emit=emit), uv=[(0, 0), (1, 0), (1, 1), (0, 1)], smooth_=False)
def hide(o, h=True):
    o.hide_render = h
    for c in o.children: hide(c, h)


class Monitor:
    """origin at the bottom of the foot, the screen looks to -y"""
    def __init__(s, S, w, pic, ratio=.625, emit=.62):
        h = w * ratio; s.root = E0(S, 'mon'); k = w / 1.7; bd = simple('monb', hexc('2a3150'), .28, metal=.7, coat=.4); g = simple('mong', hexc('05070d'), .1, coat=1); s.cz = .30 * k + h / 2; s.w, s.h = w, h
        for o in (rbox(S, 'mb', (w + .12 * k, .12 * k, h + .12 * k), bd, loc=(0, 0, s.cz), r=.04 * k, seg_=5), rbox(S, 'mg', (w + .05 * k, .02 * k, h + .05 * k), g, loc=(0, -.056 * k, s.cz), r=.008 * k, seg_=2), rbox(S, 'mn', (.20 * k, .08 * k, .50 * k), bd, loc=(0, .08 * k, .26 * k), r=.02 * k), rbox(S, 'mf', (.80 * k, .46 * k, .045 * k), bd, loc=(0, .08 * k, .022 * k), r=.02 * k, seg_=4)): o.parent = s.root
        s.scr = plane(S, 'mscr', w, h, pic, emit); s.scr.location = (0, -.069 * k, s.cz); s.scr.parent = s.root; b = s.scr.data.materials[0].node_tree.nodes['Principled BSDF']; [s.scr.data.materials[0].node_tree.links.remove(l) for l in list(b.inputs['Base Color'].links)]; b.inputs['Base Color'].default_value = (0, 0, 0, 1)
    def show(s, f):
        n = texnode(s.scr); i = IM(f)
        if n.image != i: n.image = i


def pencil(S, L=.62, r=.030):
    e = E0(S, 'pcl')
    for o in (lathe(S, 'pb', [(.001, .16 * L), (r, .16 * L), (r, .92 * L), (.001, .92 * L)], simple('py', hexc('f2a71b'), .35, coat=.5), n=6), lathe(S, 'pt', [(.001, 0), (r * .35, .05 * L), (r, .16 * L)], simple('pw', hexc('e7c79a'), .6), n=12), lathe(S, 'pl', [(.0005, -.001), (r * .36, .051 * L)], simple('pl', hexc('20263a'), .4), n=12), lathe(S, 'pe', [(.001, .92 * L), (r * 1.05, .92 * L), (r * 1.05, L), (.001, L)], simple('pe', hexc('e8697a'), .6), n=16)): o.parent = e
    return e


def ansbox(S, w, h, body, size, num=False):
    """an answer field standing in space, origin in the centre"""
    e = E0(S, 'box'); o = rbox(S, 'bx1', (w, .10, h), simple('bxb', hexc('1f7ad0'), .3, coat=.5, self_=.25), r=.05, seg_=4); o.parent = e; q = rbox(S, 'bx2', (w - .12, .10, h - .12), simple('bxw', hexc('f6f8fc'), .4, self_=.28), loc=(0, -.03, 0), r=.04, seg_=4); q.parent = e
    if body: tx = text(S, body, size, simple('bxt', hexc('b4bdd0') if num else hexc('16203c'), .5), (0, -.095, -.01), depth=.012); tx.parent = e
    return e


def tick(S, s_=1.):
    e = E0(S, 'tk'); m = simple('tkm', hexc('22b573'), .3, coat=.5, self_=.45)
    for o in (rbox(S, 't1', (.13, .10, .34), m, loc=(-.13, 0, -.05), r=.03, rot=(0, -.75, 0)), rbox(S, 't2', (.13, .10, .66), m, loc=(.14, 0, .08), r=.03, rot=(0, .62, 0))): o.parent = e
    e.scale = (s_,) * 3; return e


def key(S, w, h, body, size, col='f4ead6', tc='16203c'):
    """keyboard key, origin at the bottom centre; cap child moves down when pressed"""
    e = E0(S, 'key'); o = rbox(S, 'kb', (w + .10, h + .10, .10), simple('kbb', hexc('10162c'), .4), loc=(0, 0, .05), r=.04, seg_=3); o.parent = e; c = E0(S, 'cap'); c.parent = e
    q = rbox(S, 'kc', (w, h, .34), simple('kcc', hexc(col), .35, coat=.5, self_=.18), loc=(0, 0, .27), r=.08, seg_=6); q.parent = c; tx = text(S, body, size, simple('kct', hexc(tc), .5), (0, 0, .445), rot=(0, 0, 0), depth=.008); tx.parent = c; return e, c, q


def headphones(S, rig):
    bk = simple('hpb', hexc('1d2b57'), .3, coat=.6); og = simple('hpo', hexc('ff7a2a'), .3, coat=.6, self_=.2); hx = E0(S, 'hp'); hx.parent = rig.head; hx.location = Vector((0, .10, 3.085)) - rig.piv; n, k = 48, 14; v = []; R = .665
    for i in range(n):
        a = math.pi * (i / (n - 1)); u = np.array((math.cos(a), 0, math.sin(a)))
        for j in range(k): b = 2 * math.pi * j / k; v.append(u * (R + .040 * math.cos(b)) + np.array((0, .075 * math.sin(b), 0)))
    q = mesh_obj(S, 'hb', v, [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n - 1) for j in range(k)], bk); q.parent = hx
    for sx in (-1, 1):
        for r_, th, m_, dx in ((.215, .10, bk, 0), (.15, .05, og, .07)): q = lathe(S, 'cup', [(.001, -th), (r_ * .9, -th), (r_, -th * .5), (r_, th * .5), (r_ * .9, th), (.001, th)], m_, n=40); q.rotation_euler = (0, math.pi / 2, 0); q.location = (sx * (.62 + dx), 0, -.08); q.parent = hx


def torus(S, R, r, m):
    n, k = 64, 10; v = [((R + r * math.cos(2 * math.pi * j / k)) * math.cos(2 * math.pi * i / n), (R + r * math.cos(2 * math.pi * j / k)) * math.sin(2 * math.pi * i / n), r * math.sin(2 * math.pi * j / k)) for i in range(n) for j in range(k)]
    return mesh_obj(S, 'tor', v, [(i * k + j, i * k + (j + 1) % k, ((i + 1) % n) * k + (j + 1) % k, ((i + 1) % n) * k + j) for i in range(n) for j in range(k)], m)


def dust(S, n=16, r=.10, col='6f7da8'):
    m = simple('dst', hexc(col), .95, self_=.15); rn = np.random.default_rng(3); return [(ball(S, 'du', r, m, n=12), rn.uniform(0, 6.28), rn.uniform(.6, 1.3), rn.uniform(.4, 1.2)) for _ in range(n)]
def puff(P, t, t0, c, R=1.6, T=.6, H=.5):
    for o, a, k, h in P: q = (t - t0) / T; o.hide_render = not 0 < q < 1; q = min(1, max(0, q)); o.location = (c[0] + R * k * eo(q) * math.cos(a), c[1] + R * k * eo(q) * math.sin(a) * .7, c[2] + .06 + H * h * eo(q)); o.scale = (max(.001, (1 - q) * (.5 + h)),) * 3


def W2(rig, p):
    """a point in the character's own space -> world"""
    a = rig.root.rotation_euler[2]; h = rig.root.scale[0]; c, s = math.cos(a), math.sin(a); L = rig.root.location; return Vector((L[0] + h * (c * p[0] - s * p[1]), L[1] + h * (s * p[0] + c * p[1]), L[2] + h * p[2]))


AMB, OFF, ICE = hexc('ffa52b'), hexc('0d1226'), hexc('aee6ff')
def colmat(name, k, base=.55):
    m = simple(name, (1, 1, 1), .45, coat=.35); nt = m.node_tree; b = nt.nodes['Principled BSDF']; a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; nt.links.new(a.outputs[0], b.inputs['Emission Color']); nt.links.new(a.outputs[0], b.inputs['Base Color']); b.inputs['Emission Strength'].default_value = k; return m


def label(S, lines, m, par, y=-.77, zc=1.22, mx=3.05, top=.46):
    o_ = []; sz = min([top] + [mx * top / width(l, top) for l in lines]); n = len(lines)
    for i, l in enumerate(lines): o = text(S, l, sz, m, (0, y, zc + ((n - 1) / 2 - i) * sz * 1.18), depth=.03); o.parent = par; o_.append(o)
    return o_
def wheel(S, r, m1, m2, par, loc):
    e = E0(S, 'wh'); e.parent = par; e.location = loc; q = lathe(S, 'wr', [(r * .72, -.07), (r, -.07), (r, .07), (r * .72, .07), (r * .72, -.07)], m1, n=36); q.rotation_euler = (math.pi / 2, 0, 0); q.parent = e
    for k in range(3): q = rbox(S, 'ws', (r * 1.55, .07, .09), m2, r=.02, rot=(0, k * math.pi / 3, 0)); q.parent = e
    q = lathe(S, 'wc', [(.001, -.11), (.12, -.11), (.12, .11), (.001, .11)], m2, n=20); q.rotation_euler = (math.pi / 2, 0, 0); q.parent = e; return e


# ---------------------------------------------------------------- light, camera, small motions
def three(S, L=520, c=(0, 0, 2)):
    return [light(S, 'AREA', (-3.4 + c[0], -5 + c[1], 3.4 + c[2]), c, L, (1, .84, .66), 2.6), light(S, 'AREA', (4 + c[0], -3 + c[1], 1 + c[2]), c, L * .45, (.55, .70, 1), 2.6), light(S, 'AREA', (c[0], 3.6 + c[1], 3 + c[2]), c, L * .85, (.55, .65, 1), 2.6)]


def drop(t, t0, h, T=.26):
    """height above the ground of something that falls at t0 and bounces once"""
    if t < t0: return h
    k = (t - t0) / T
    if k < 1: return h * (1 - k * k)
    k = (t - t0 - T) / .20; return .16 * 4 * k * (1 - k) if k < 1 else 0.


cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co; cam.sensor_fit = 'VERTICAL'; cam.sensor_height = 36; cam.clip_start = .004; cam.clip_end = 200


def look(loc, tgt, lens=35, roll=0, t=0, shake=.004):
    loc = Vector(loc); d = Vector(tgt) - loc; k = min(1, d.length / 3); loc = loc + Vector((wob(t, 1, .7), wob(t, 2, .6), wob(t, 3, .8))) * shake * 3 * k
    q = d.to_track_quat('-Z', 'Y'); co.location = loc; co.rotation_mode = 'QUATERNION'; co.rotation_quaternion = q @ Matrix.Rotation(roll * D2R, 4, 'Z').to_quaternion(); cam.lens = lens


def cam_path(t, keys, **k): v = path(t, [tuple(q) + (35, 0)[len(q) - 3:] for q in keys]); look(v[0:3], v[3:6], v[6] if len(v) > 6 else 35, v[7] if len(v) > 7 else 0, t, **k)
def blink(t, at): return max([max(0, 1 - abs(t - a) / .085) for a in at] + [0])


def imp(t, t0, a=.09, k=9): return a * math.exp(-(t - t0) * k) * math.sin((t - t0) * 60) if t >= t0 else 0.
HOLD = {-1: (-.26, -.52, 1.50), 1: (.26, -.52, 1.50)}; HH = {-1: dict(u=(.35, -1, -.12), l=(-1, -.3, 0), side=-1, curl=.5, thumb=-1), 1: dict(u=(-.35, -1, -.12), l=(1, -.3, 0), side=1, curl=.5, thumb=-1)}
UP = {-1: (-.60, -.40, 2.40), 1: (.60, -.40, 2.40)}; HT = {-1: dict(l=(-.4, 0, -.9), side=-1, curl=.45), 1: dict(l=(.4, 0, -.9), side=1, curl=.45)}
def tk_(o, t, t0, loc, k=.95): q = max(0, t - t0) / .16; v = 0 if q <= 0 else min(1, q) * (1 + .5 * math.sin(min(1, q) * math.pi)); o.location = loc; o.scale = (max(.001, v * k),) * 3; hide(o, v <= 0)


class Phone:
    """a phone standing in space, centre at the origin, screen to -y. pic = the real screen (a 1170x1992-like portrait picture in tex/)"""
    def __init__(s, S, pic, w=1.62, emit=.8):
        from PIL import Image
        a, b = Image.open(tex(pic)).size; h = w * b / a; s.root = E0(S, 'ph'); s.w, s.h = w, h
        for o in (rbox(S, 'bd', (w + .17, .19, h + .30), simple('phm', hexc('2a3150'), .25, metal=.8), r=.085, seg_=6), rbox(S, 'gl', (w + .07, .02, h + .19), simple('gls', hexc('05070d'), .08, coat=1), loc=(0, -.093, 0), r=.009, seg_=2)): o.parent = s.root
        s.scr = plane(S, 'scr', w, h, pic, emit); s.scr.parent = s.root; s.scr.location = (0, -.1055, 0); flat(s.scr)
    def show(s, pic): texnode(s.scr).image = IM(pic)
    def at_px(s, x, y, W=1170, H=1992): return ((x / W - .5) * s.w, -.12, (.5 - y / H) * s.h)   # a point of the screen in the phone's own space


def flat(o):
    """a screen that only glows: no lamp reflections on it"""
    n = o.data.materials[0].node_tree; b = n.nodes['Principled BSDF']; [n.links.remove(l) for l in list(n.links) if l.to_socket.name == 'Base Color']
    b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Specular IOR Level'].default_value = 0; b.inputs['Roughness'].default_value = 1


def settings(threads, spp, w, h):
    """fast Cycles on the processor: few samples, few bounces, the denoiser does the rest"""
    r = sc.render; r.engine = 'CYCLES'; r.image_settings.file_format = 'PNG'; r.use_persistent_data = True; r.threads_mode = 'FIXED'; r.threads = threads; r.resolution_x, r.resolution_y = w, h
    c = sc.cycles; c.samples = spp; c.use_adaptive_sampling = False; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_prefilter = 'FAST'
    c.max_bounces = 3; c.diffuse_bounces = 1; c.glossy_bounces = 2; c.transmission_bounces = 1; c.transparent_max_bounces = 12; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 3; c.use_light_tree = True
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .25
    if DRAFT: mat('skin').node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value = 0
    return r, c
