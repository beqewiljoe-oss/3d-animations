"""Thermos film, shared by both languages. shots.py of each language gives EV = {event: (clip, word number)}."""
from engine import *
STEEL, CREAM_, CORAL, HOTC = hexc('b9c4d6'), hexc('e9e0cc'), hexc('e2552f'), hexc('ee2408')
E = {}


def setup(ev):
    E.update({k: word(*v) for k, v in ev.items()}); E['wrong0'], E['walls0'], E['esc0'], E['test0'], E['end0'] = (clip(k)[0] for k in ('wrong', 'walls', 'escape', 'test', 'end')); E['cold0'], E['his0'], E['leak0'] = (clip(k)[0] for k in ('cold', 'history', 'leak'))
    return [('K1', 0), ('C1', E['wrong0'] - .10), ('G1', E['go']), ('G2', E['esc0'] - .10), ('C4', E['cold0'] - .10), ('K5', E['his0'] - .10), ('C6', E['leak0'] - .10), ('K2', E['test0'] - .12), ('C3', E['airin'] - .42), ('K3', E['not'] - .08)]


def mcol(m, c, k=None):
    b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = b.inputs['Emission Color'].default_value = (*c, 1)
    if k is not None: b.inputs['Emission Strength'].default_value = k
def pop(t, t0, T=.22):
    q = (t - t0) / T; return .001 if q <= 0 else (min(1, q) * (1 + .45 * math.sin(min(1, q) * math.pi)))
def many(S, n, r, m, k=14):
    b = ball(S, 'mn', r, m, k); return [b] + [S.add(bpy.data.objects.new('mn', b.data)) for _ in range(n - 1)]


def blobs(S, n):
    """n little lumps of heat with a face; they look to -y"""
    hb = simple('heat', hexc('ff7a1a'), .35, coat=.6, self_=.55); wh = simple('ew', (1, 1, 1), .2, coat=1, self_=.5); bk = simple('ek', hexc('120806'), .2, coat=1); L = []
    for _ in range(n):
        e = E0(S, 'hb'); o = ball(S, 'h', 1, hb, 28); o.parent = e; P = []
        for sx in (-1, 1): w = ball(S, 'e', .27, wh, 18); w.parent = e; w.location = (.12 + sx * .30, -.82, .22); q = ball(S, 'p', .14, bk, 14); q.parent = e; P.append((q, w.location.copy()))
        mo = ball(S, 'm', .15, bk, 14); mo.parent = e; mo.location = (.12, -.97, -.22); L.append((e, P, mo))
    return L
def face(b, loc, r, sq=1., gx=0., gz=0., mouth=(1.5, .6, .45)):
    e, P, mo = b; hide(e, False); e.location = loc; e.scale = (r * sq, r, r / max(.5, sq)); mo.scale = mouth
    for p, c in P: p.location = (c[0] + gx, c[1] - .19, c[2] + gz)


def half(S, name, P, m, mc):
    """a body of revolution cut open towards the camera; P = closed outline (radius, height)"""
    n = 48; k = len(P); v = [(r * math.cos(a), r * math.sin(a), z) for a in np.linspace(0, math.pi, n) for r, z in P]
    o = mesh_obj(S, name, v, [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n - 1) for j in range(k)], m, smooth_=False)
    c = mesh_obj(S, name + 'c', [(s * (r if r > .002 else -.002), -.004 - .0004 * (s > 0), z) for s in (1, -1) for r, z in P], [tuple(range(k)), tuple(range(k, 2 * k))], mc, smooth_=False); c.parent = o; return o


class Stage:
    def __init__(s):
        S = s.S = Set('K'); star_field(S, 120, .05); lathe(S, 'ground', [(.001, 0), (40, 0)], simple('ground', hexc('222c5c'), .7, bump=.3, scale=3))
        s.az = Rig(S, 'aziz', ('o2', 'shock', 'smile', 'grin', 'shut'), arms=True); s.us = Rig(S, 'examiner', ('smile', 'shock', 'grin', 'o1'), arms=True)
        s.body = simple('body', CREAM_, .35, coat=.6, self_=.08); st = simple('steel', STEEL, .25, metal=.8, coat=.3, self_=.06); co_ = simple('coral', CORAL, .35, coat=.6, self_=.15)
        s.th = E0(S, 'th'); R = .62
        for o in (lathe(S, 'b', [(.001, .10), (R, .10), (R + .02, .16), (R + .02, 2.20), (.40, 2.58), (.40, 2.62)], s.body), lathe(S, 'f', [(.001, 0), (R - .02, 0), (R + .035, .04), (R + .035, .16), (R, .18)], st), lathe(S, 'n', [(.41, 2.56), (.43, 2.58), (.43, 2.86), (.38, 2.90), (.33, 2.88), (.33, 2.5)], st), lathe(S, 's1', [(R + .02, 1.62), (R + .035, 1.63), (R + .035, 1.92), (R + .02, 1.93)], co_), lathe(S, 'tea', [(.001, 2.74), (.33, 2.74)], simple('teat', hexc('c8641c'), .15, coat=1, self_=.35))): o.parent = s.th
        s.ringm = emis('ring', hexc('ffb52b'), 2.2); s.ring = torus(S, .72, .035, s.ringm); s.ring.parent = s.th
        s.stm = simple('steam', hexc('eef3ff'), .9, self_=.45); s.pi = E0(S, 'pi'); pw = simple('piy', hexc('f4f1e8'), .2, coat=1, self_=.12); pb = simple('piyb', hexc('2450b8'), .2, coat=1, self_=.2)     # a tea bowl
        for o in (lathe(S, 'p1', [(.001, .10), (.30, .10), (.34, 0), (.38, 0), (.40, .14), (.72, .45), (.88, .92), (.90, .98), (.85, .98), (.80, .90)], pw), lathe(S, 'p2', [(.745, .47), (.885, .86), (.875, .87), (.73, .47)], pb), lathe(S, 'p3', [(.001, .82), (.80, .82)], simple('ptea', hexc('b9641c'), .15, coat=1, self_=.35))): o.parent = s.pi
        q = np.random.default_rng(12); s.fl = [(o, q.uniform(-2.4, 2.4), q.uniform(-1.6, 1.5), q.uniform(0, 5), q.uniform(.03, .06), q.uniform(.8, 1.6)) for o in many(S, 60, 1, simple('flk', (1, 1, 1), .8, self_=.8), 8)]
        s.st = many(S, 16, 1, s.stm); q = np.random.default_rng(4); s.sp = [(q.uniform(0, 1), q.uniform(-1, 1), q.uniform(.09, .20)) for _ in s.st]
        s.ck = Clock(S, .62)
        s.kt = E0(S, 'kt'); km = simple('ket', hexc('8f6be0'), .3, coat=.8, self_=.12)     # kettle, spout to -x
        for o in (lathe(S, 'k', [(.001, -.48), (.50, -.48), (.60, -.30), (.52, .20), (.30, .42), (.001, .46)], km), ball(S, 'kk', .09, co_)): o.parent = s.kt
        o.location = (0, 0, .52); a = lathe(S, 'sp', [(.13, 0), (.10, .35), (.075, .62), (.05, .62), (.05, .3)], km, n=24); a.parent = s.kt; a.location = (-.45, 0, -.12); a.rotation_euler = (0, -.95, 0); h = torus(S, .34, .055, st); h.parent = s.kt; h.rotation_euler = (math.pi / 2, 0, 0); h.location = (.55, 0, .05)
        s.wt = lathe(S, 'wt', [(.055, 0), (.06, 1)], simple('wat', hexc('8fd6ff'), .15, coat=1, self_=.5), n=20)
        s.bt = E0(S, 'bt'); bm = simple('plast', hexc('6f86b5'), .3, coat=.8, self_=.12)
        for o in (lathe(S, 'pb', [(.001, 0), (.44, 0), (.50, .06), (.50, .62), (.46, .68), (.50, .74), (.50, 1.35), (.17, 1.85), (.17, 2.0), (.001, 2.0)], bm), lathe(S, 'pc', [(.21, 1.93), (.21, 2.16), (.001, 2.16)], simple('pcap', hexc('d9dfec'), .4, coat=.3))): o.parent = s.bt
        s.du = dust(S, 14, .12, 'c9d2f2'); three(S, 640, (0, 0, 2)); s.glow = light(S, 'POINT', (0, -1.6, 1.3), None, 0, (1, .25, .08), .6)


def steam(s, t, x, y, z, k=1.):
    for o, (u, a, r) in zip(s.st, s.sp):
        q = (u + t * .55) % 1; o.location = (x + a * (.08 + .34 * q) + .10 * math.sin(t * 3 + u * 20), y + .1 * a, z + 1.35 * q); v = r * k * math.sin(math.pi * min(1, q * 1.15 + .06)) if q < .86 else 0; o.scale = (max(.001, v),) * 3; hide(o, v <= .002)


REST = {-1: (-.60, -.10, 1.24), 1: (.60, -.10, 1.24)}


def stage(s, t, name):
    az, us = s.az, s.us
    for o in (s.kt, s.wt, s.bt, s.ring, s.us.root): hide(o)
    hide(s.th, False); hide(s.ring); hide(s.ck.root); hide(s.pi); [hide(o) for o, *_ in s.fl]; mcol(s.stm, hexc('eef3ff'), .45); hide(s.az.root, False); s.glow.data.energy = 0; mcol(s.body, CREAM_, .08); s.th.rotation_euler = (0, 0, 0); s.th.scale = (1, 1, 1); puff(s.du, t, 99, (0, 0, 0))
    if name == 'K1':
        a, b = E['noheat'], E['tea']; X = .92; up = seg(t, a - .10, a + .14, eo) * (1 - seg(t, b - .42, b - .22, ei)); s.th.location = (X, -.25, .95 * up); s.th.rotation_euler = (.10 * up * math.sin(t * 13), .16 * up * math.sin(t * 9), 0)
        steam(s, t + 3, X, -.25, 2.85 + .95 * up, 1.15); q = pop(t, E['hours'] - .08); on = t > E['hours'] - .08
        if on: hide(s.ck.root, False); s.ck.root.location = (-.98, .5, 4.62); s.ck.root.scale = (q * .95,) * 3; p = seg(t, E['hours'], E['wrong0'] - .15, lambda x: min(1, max(0, x))); s.ck.set(120 * p); s.ck.tx.data.body = f'{int(6 * p + .01)}:00'
        puff(s.du, t, b - .22, (X, -.25, 0)); az.at((-.92, .1, 0), 16)
        if t < a: az.pose('shock', gaze=(20, 6), yaw=18, brow=(.05, 0), blink=0, arms=UP, hands=HT)
        elif t < b - .2: az.pose('o2', gaze=(20, -22), yaw=22, pitch=-12, roll=6, brow=(.04, 6), arms=REST)
        else: az.pose('o2' if t < E['hours'] else 'shut', gaze=(18, 4) if t < E['hours'] else (0, 24), yaw=16 if t < E['hours'] else 4, pitch=0 if t < E['hours'] else 6, brow=(.05, 0) if t < E['hours'] else (.03, 10), blink=blink(t, (b + .15, E['hours'] + .5)), arms={-1: REST[-1], 1: (.36, -.46, 2.16)})
        w = E['wrong0'] - .1; cam_path(t, [(0, (-2.2, -3.6, 2.7), (-.35, 0, 2.95), 30, -9), (.45, (-.6, -6.6, 2.3), (.05, 0, 2.35), 32, -2), (a + .15, (.3, -7.3, 1.5), (.08, 0, 2.15), 32, 2), (b, (.2, -7.6, 2.5), (.05, 0, 2.3), 32, 0), (w - .32, (.2, -7.2, 2.5), (.10, 0, 2.35), 32, -1), (w, (.9, -1.9, 1.7), (.92, 0, 1.6), 30, 6)]); co.location.z += imp(t, b - .22, .05)
    elif name == 'K5':
        a, b, f = E['nottea'], E['sci'], E['frost']; g = seg(t, b - .1, b + .5); s.th.location = (0, -.35, 0); mcol(s.body, lerp(CREAM_, hexc('7ec8ff'), g), .08 + .22 * g); hide(us.root, t < b - .05)
        az.at((-1.50, .25, 0), 14); hop = seg(t, a + .05, b, lambda x: min(1, max(0, x))); q = pop(t, E['his0'], .25)
        if t < b: hide(s.pi, False); s.pi.location = (1.5 + 3.2 * hop, -.5, .75 * math.sin(math.pi * min(1, hop * 1.3)) + .05); s.pi.rotation_euler = (0, .05 * math.sin(t * 8) + 1.3 * hop, 0); s.pi.scale = (q,) * 3
        if t >= b - .05: v = pop(t, b - .05, .25); us.at((1.45, .15, .0), -12); us.root.scale = tuple(us.h * k for k in (1, 1, min(1.12, max(.05, v))))
        puff(s.du, t, b - .05, (1.45, -.2, 0), 1.1, .5, .8)
        if t < b: steam(s, t, 0, -.35, 2.85)
        else:                                  # cold mist runs down the sides
            mcol(s.stm, hexc('a9dcff'), .55)
            for i, (o, (u, x, r)) in enumerate(zip(s.st, s.sp)):
                k = (u + t * .5) % 1; sd = 1 if i % 2 else -1; o.location = (sd * (.25 + .75 * min(1, k * 1.6)) + .1 * x, -.55 + .25 * x, 2.95 + .22 * math.sin(math.pi * min(1, k * 2)) - 2.5 * max(0, k - .25)); w = r * 1.1 * math.sin(math.pi * k) * g; o.scale = (max(.001, w),) * 3; hide(o, w < .003)
            for o, x, y, z, r, v in s.fl: hide(o, False); o.location = (x + .2 * math.sin(t * 2 + z), y, (z - v * (t - b)) % 5); o.scale = (r * g + .0005,) * 3
        sh = .035 * math.sin(t * 55) * seg(t, f, f + .2); az.at((-1.50 + sh, .25, 0), 14)
        az.pose('smile' if t < a else 'shock' if t < f else 'o2', gaze=(20, -8) if t < b else (20, 8), yaw=20, brow=(.05, 0) if t < f else (.02, 12), blink=blink(t, (E['his0'] + .6, b + .7)), arms=REST if t < a else UP if t < f else {-1: (.12, -.50, 1.74), 1: (-.12, -.58, 1.62)}, hands=HT if a <= t < f else None)
        us.pose('grin', gaze=(-14, 8) if t < f else (0, 0), yaw=-14 if t < f else -6, brow=(.04, 0), blink=blink(t, (b + 1.1,)), arms={-1: (-.62, -.40, 2.28), 1: REST[1]}, hands={-1: dict(u=(-.5, -.2, .8), l=(0, 1, 0), side=1, curl=.2)})
        if t < b - .05: us.root.location = (0, 0, -60)      # pose() shows the mouth again, so out of the picture
        cam_path(t, [(E['his0'] - .1, (1.6, -4.6, 1.5), (1.1, 0, 1.2), 32, 6), (E['his0'] + .5, (.3, -8.2, 2.3), (.05, 0, 2.05), 32, 0), (b - .1, (-.2, -8.4, 2.3), (0, 0, 2.15), 32, 0), (b + .5, (.5, -7.9, 2.9), (.05, 0, 2.3), 32, 2), (E['leak0'] - .1, (.1, -7.2, 2.9), (.02, 0, 2.45), 32, -2)]); co.location.z += imp(t, b, .05)
    elif name == 'K2':
        p0, f, c = E['pour'], E['five'], E['touch']; s.th.location = (0, -.35, 0); hide(us.root, False); az.at((-1.52, .25, 0), 14); us.at((1.42, .15, 0), -12)
        us.root.scale = (us.h,) * 3; you = t < p0 - 1.0; k = seg(t, p0 - 1.0, p0 - .1, eo) * (1 - seg(t, f - .05, f + .3, ei)); hide(s.kt, k <= .01); s.kt.location = (.98 + 2.6 * (1 - k), -.35, 4.50 + .8 * (1 - k)); s.kt.rotation_euler = (0, -.62 * seg(t, p0 - .25, p0) * (1 - seg(t, f - .2, f)), 0)
        w = seg(t, p0 - .05, p0 + .08) * (1 - seg(t, f - .16, f - .06)); hide(s.wt, w <= .01); s.wt.location = (.02, -.35, 2.74 + 1.40 * (1 - w) * (t < p0 + .1)); s.wt.scale = (1 + .15 * math.sin(t * 40), 1, 1.42 * w + .001)
        steam(s, t, 0, -.35, 2.85, 1.0 * seg(t, p0, p0 + .4)); q = pop(t, f - .05) * (1 - seg(t, c - .12, c + .05))
        if t > f - .05 and q > .01: hide(s.ck.root, False); s.ck.root.location = (0, .4, 4.75); s.ck.root.scale = (q,) * 3; p = seg(t, f, c - .15); s.ck.set(120 * p); s.ck.tx.data.body = f'{int(5 * p + .01)}:00'
        g = seg(t, c - .10, c + .22); hide(s.ring, g <= .01); s.ring.location = (0, 0, .85 + .10 * math.sin(t * 7)); s.ring.scale = (1 + .06 * math.sin(t * 11),) * 2 + (1,)
        az.pose('grin' if you else 'smile', gaze=(0, 0) if you else (16, 14) if t < c else (18, -14), yaw=0 if you else 14, brow=(.03, 0), blink=blink(t, (E['test0'] + .5, f + .5)), arms=REST)
        us.pose('grin' if t < p0 else 'smile', gaze=(0, 0) if you else (-14, 14) if t < c - .1 else (-16, -18), yaw=-3 if you else -16, brow=(.03, 0), blink=blink(t, (p0 + .3, c - .2)), arms={-1: lerp((-.50, -.50, 1.70), (-.56, -.42, 1.36), g), 1: (.60, -.10, 1.24)}, hands={-1: dict(u=(-.9, -.1, -.25), l=(0, -.3, .9), side=1, curl=.3)} if g > .5 else None)
        cam_path(t, [(E['test0'] - .12, (-3.4, -6.8, 3.6), (0, 0, 2.6), 32, -7), (p0, (-.6, -8.6, 3.2), (.05, 0, 2.55), 32, 0), (f + .2, (.4, -8.9, 2.8), (0, 0, 2.55), 32, 1), (c + .1, (.4, -8.5, 1.9), (.08, 0, 2.0), 32, 0), (E['airin'] - .42, (.2, -7.8, 1.8), (.05, 0, 2.05), 32, -2)])
        h = seg(t, E['hot'] - .05, E['hot'] + .35)
        if h > 0:
            mcol(s.body, lerp(CREAM_, HOTC, h), .08 + .27 * h); s.glow.data.energy = 130 * h; s.glow.location = (0, -1.7, 1.3); s.ring.hide_render = True; j = .06 * math.sin(t * 34) * h; us.at((1.42 + .14 * h, .15, 0), -12); us.pose('shock', gaze=(-14, -14), yaw=-14, brow=(.06, 0), arms={-1: (-.42, -.52, 2.10 + j), 1: (.50, -.40, 1.9)}, hands=HT); az.pose('shock', gaze=(18, -12), yaw=16, brow=(.05, 0), arms=UP, hands=HT); co.location.z += imp(t, E['hot'], .05)
    else:
        n, b = E['not'], E['bottle']; h = 1 - seg(t, b - .2, b); s.th.location = (0, -.35, 0); hide(us.root, False); az.at((-1.50, .25, .10 * abs(math.sin((t - b) * 8)) * (t > b + .1)), 14); us.at((1.50, .15, 0), -12); us.root.scale = (us.h,) * 3; mcol(s.body, HOTC, .35); s.glow.data.energy = 110 * h; s.glow.location = (0, -1.7, 1.3); steam(s, t, 0, -.35, 2.85, h)
        w = math.sin((t - n) * 16) * seg(t, n, b); s.th.rotation_euler = (0, .07 * w, 0); q = seg(t, b - .16, b); s.th.scale = (1 + .25 * q, 1 + .25 * q, max(.001, 1 - q)); hide(s.th, t >= b); hide(s.ring)
        if t >= b - .02: hide(s.bt, False); v = pop(t, b - .04, .28); s.bt.location = (0, -.35, 0); s.bt.scale = (v * 1.15,) * 3; s.bt.rotation_euler = (0, .10 * math.sin((t - b) * 14) * math.exp(-(t - b) * 4), 0)
        puff(s.du, t, b - .02, (0, -.6, 0), 1.5, .55, .9)
        az.pose('shock' if t < b else 'grin', gaze=(18, -10), yaw=16, brow=(.05, 0), blink=blink(t, (b + .45,)), arms=UP if t < b else REST, hands=HT if t < b else None)
        us.pose('shock' if t < n + .3 else 'o1' if t < b else 'smile', gaze=(-14, -10) if t < b + .35 else (-2, 0), yaw=-14 if t < b + .35 else -4, roll=0 if t < b else -5, brow=(.02, 12), blink=blink(t, (n + .4, b + .5)), arms={-1: (-.62, -.42, 1.72), 1: (.70, -.42, 1.72)}, hands={-1: dict(u=(-.7, -.6, .1), l=(-.4, .6, 0), side=-1, curl=.2), 1: dict(u=(.7, -.6, .1), l=(.4, .6, 0), side=1, curl=.2)})
        cam_path(t, [(n - .08, (.3, -5.4, 1.8), (0, 0, 2.0), 32, 4), (n + .4, (.4, -8.4, 2.4), (0, 0, 2.2), 32, 0), (b, (0, -8.6, 2.3), (0, 0, 2.15), 32, 0), (TOT, (-.4, -7.4, 2.1), (0, 0, 2.0), 32, -2)]); co.location.z += imp(t, b, .06)


class Cut:
    def __init__(s):
        S = s.S = Set('C'); star_field(S, 90, -.6); so = simple('so', hexc('d9d0bc'), .45, coat=.3, self_=.05); s.oc = simple('oc', hexc('f6ecd4'), .4, self_=.35); si = simple('si', STEEL, .35, metal=.5, self_=.08); s.ic = simple('ic', hexc('dfe8f8'), .4, self_=.35)
        s.out = half(S, 'o', [(.001, -2.7), (1.55, -2.7), (1.55, 1.8), (.85, 2.5), (.85, 2.9), (.76, 2.9), (.76, 2.45), (1.45, 1.75), (1.45, -2.6), (.001, -2.6)], so, s.oc)
        s.inn = half(S, 'i', [(.001, -2.2), (1.05, -2.2), (1.05, 1.6), (.66, 2.3), (.66, 2.9), (.58, 2.9), (.58, 2.25), (.95, 1.55), (.95, -2.1), (.001, -2.1)], si, s.ic); half(S, 'j', [(.56, 2.9), (.87, 2.9), (.87, 3.0), (.56, 3.0)], simple('jj', CORAL, .4, coat=.4, self_=.2), simple('jc', CORAL, .4, self_=.3))
        G = [(.001, -2.59), (1.44, -2.59), (1.44, 1.74), (.75, 2.43), (.75, 2.88), (.67, 2.88), (.67, 2.31), (1.06, 1.62), (1.06, -2.21), (.001, -2.21)]
        void = simple('void', hexc('050817'), .9); o = half(S, 'v', [(r * .999, z) for r, z in G], void, void); o.location = (0, .03, 0); s.foam = half(S, 'fm', G, simple('foam', hexc('ffb12a'), .9, self_=.2), simple('foamc', hexc('ffbf3f'), .9, bump=.5, scale=6, self_=.35))
        tm = simple('tea2', hexc('a03c08'), .2, coat=.8, self_=.35); s.tea = half(S, 'te', [(.001, -2.09), (.94, -2.09), (.94, 1.25), (.001, 1.25)], tm, simple('teac', hexc('c04e0c'), .9, self_=.5))
        bm = simple('bub', hexc('ffb765'), .3, coat=.6, self_=.6); q = np.random.default_rng(6); s.bb = [(o, q.uniform(-.8, .8), q.uniform(0, 1), q.uniform(.03, .08)) for o in many(S, 16, 1, bm)]
        s.bits = [(o, q.choice([-1, 1]), q.uniform(-2.3, 1.5), q.uniform(-1.5, 1.5, 3), q.uniform(.06, .17)) for o in many(S, 40, 1, simple('bit', hexc('ffbf3f'), .9, self_=.3), 8)]
        s.am = simple('air', hexc('7fcaff'), .3, coat=.6, self_=.5); s.air = [(o, i / 60, q.uniform(-.13, .13), q.uniform(0, 1), q.uniform(.07, .12)) for i, o in enumerate(many(S, 60, 1, s.am))]; s.cr = rbox(S, 'cr', (.30, .10, .30), simple('crk', hexc('050817'), .9), loc=(1.5, -.02, -.9), r=.02, rot=(0, .6, 0))
        s.tm = tm; s.tc = s.tea.children[0].data.materials[0]; s.tc.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0; s.bub = bm; s.hb = blobs(S, 10); im = simple('ic2', hexc('d8f1ff'), .12, coat=1, self_=.35); q = np.random.default_rng(3)
        s.icu = [(rbox(S, 'icu', (.36, .22, .36), im, r=.05), x, z, a) for x, z, a in ((-.55, .95, .3), (0, 1.05, -.2), (.52, .92, .5), (-.28, .62, .9), (.30, .60, -.6))]
        s.sun = E0(S, 'sun'); sm = emis('sunm', hexc('ffc02e'), 1.5); o = ball(S, 'su', .52, sm, 28); o.parent = s.sun
        for i in range(10): a = i * math.pi / 5; o = rbox(S, 'ray', (.12, .08, .30), sm, loc=(.82 * math.sin(a), 0, .82 * math.cos(a)), r=.03, rot=(0, a, 0)); o.parent = s.sun
        s.lid = lathe(S, 'lid', [(.001, 0), (.92, 0), (.96, .05), (.96, .62), (.88, .72), (.001, .74)], simple('lidm', CORAL, .35, coat=.7, self_=.2)); s.lid.location = (0, .1, 9)
        three(S, 620, (0, -1, .5)); s.gl = light(S, 'POINT', (0, -2.0, -.5), None, 60, (1, .5, .2), .8)


GAP = [(1.25, -.9), (1.25, -2.4), (0, -2.4), (-1.25, -2.4), (-1.25, 1.6)]


def cutaway(s, t, name):
    for o in [s.foam, s.cr, s.sun, s.lid] + [x[0] for x in s.bits + s.air + s.icu + s.hb]: hide(o)
    mcol(s.tm, hexc('a03c08'), .35); mcol(s.tc, hexc('c04e0c'), .5); mcol(s.bub, hexc('ffb765'), .6); mcol(s.oc, hexc('f6ecd4'), .35); mcol(s.ic, hexc('dfe8f8'), .35)
    for o, x, u, r in s.bb: q = (u + t * .45) % 1; o.location = (x, -.03, -2.0 + 3.2 * q); o.scale = (r * math.sin(math.pi * q) + .001,) * 3
    if name == 'C1':
        no, w0 = E['no'], E['walls0']; two = E['two']; hide(s.cr); [hide(o) for o, *_ in s.air]; hide(s.foam, t >= no); k = 1 + .02 * math.sin(t * 30) * (t < no); s.foam.scale = (k, 1, 1); mcol(s.oc, hexc('f6ecd4'), .35 + 1.0 * math.exp(-max(0, t - two) * 5) * (t > two)); mcol(s.ic, hexc('dfe8f8'), .35 + 1.0 * math.exp(-max(0, t - two - .22) * 5) * (t > two + .22))
        for o, sd, z, v, r in s.bits:
            q = t - no; o.hide_render = not 0 <= q < .8
            if 0 <= q < .8: o.location = (sd * 1.25 + (sd * 1.6 + v[0]) * q * 2, -.2 - 3 * abs(v[1]) * q, z + v[2] * q * 2 - 4 * q * q); o.scale = (r * (1 - q / .8) + .001,) * 3
        g = E['go']; cam_path(t, [(E['wrong0'] - .1, (.7, -3.0, .4), (.6, 0, .2), 32, 8), (E['wrong0'] + .45, (.3, -7.6, .5), (.05, 0, -.15), 32, 0), (no, (-.5, -7.0, .2), (0, 0, -.2), 32, -2), (two, (-.5, -7.6, .3), (0, 0, -.1), 32, 0), (max(two + .3, g - .45), (.4, -5.6, .5), (.3, 0, -.05), 32, 2), (g, (1.25, -.75, .1), (1.25, 0, .1), 26, 12)]); co.location.z += imp(t, no, .10)
    elif name == 'C4':
        c0, k, su, ice = E['cold0'], E['block'], E['summer'], E['ice']; g = seg(t, su - .1, su + .35); mcol(s.tm, lerp(hexc('a03c08'), hexc('1c6fc4'), g), .35); mcol(s.tc, lerp(hexc('c04e0c'), hexc('3aa0ee'), g), .5); mcol(s.bub, lerp(hexc('ffb765'), hexc('c9ecff'), g), .6); fl_ = math.exp(-max(0, t - k) * 4) * (t > k); mcol(s.ic, hexc('dfe8f8'), .35 + 1.1 * fl_)
        for i, b in enumerate(s.hb):
            sd = 1 if i % 2 else -1; z = -1.75 + .62 * (i // 2); ph = (t - c0) * 1.35 + i * .37
            if t < su - .1:                    # inside: they knock on the inner wall
                if i < 8: h = abs(math.sin(ph * math.pi)); face(b, (sd * (.70 - .52 * h), -.16, z + .08 * h), .21, 1 - .25 * (1 - h) ** 4, .06 * sd, 0, (1.5, .6, .45) if t < k else (.9, .6, 1.2))
            elif t > su + .1: h = abs(math.sin(ph * math.pi)); r = .24 * seg(t, su + .1, su + .4); face(b, (sd * (1.82 + .42 * h), -.16, z + .25 + .1 * h), max(.001, r), 1 - .25 * (1 - h) ** 4, -.08 * sd, 0, (.9, .6, 1.2))
        if t > su - .15: v = pop(t, su - .1, .3); hide(s.sun, False); s.sun.scale = (v * .95,) * 3; s.sun.location = (-1.45, .6, 3.75); s.sun.rotation_euler = (0, t * .8, 0)
        for i, (o, x, z, a) in enumerate(s.icu):
            t0 = ice - .10 + .07 * i; hide(o, t < t0); q = min(1, max(0, (t - t0) / .30)); o.location = (x, -.10, z + 2.6 * (1 - q * q) + .05 * math.sin(t * 3 + i * 2)); o.rotation_euler = (0, a + .12 * math.sin(t * 2 + i) + 2 * (1 - q), 0)
        cam_path(t, [(c0 - .1, (-.7, -2.6, .1), (-.7, 0, .1), 32, -8), (c0 + .5, (-.2, -6.6, .1), (0, 0, -.2), 32, 0), (su - .2, (.2, -6.9, .1), (0, 0, -.15), 32, 1), (su + .4, (-.2, -9.0, .7), (0, 0, .35), 32, -1), (E['his0'] - .1, (.3, -7.9, .5), (0, 0, .3), 32, 2)])
    elif name == 'C6':
        l0, m, u, d = E['leak0'], E['mouth'], E['out'], E['lid']; sh = seg(t, d - .10, d + .22, ei)
        for i, b in enumerate(s.hb):
            q = ((t - u) * .42 + i / 10) % 1; q0 = i / 10
            if t < u: face(b, (.45 * math.sin(i * 2.4), -.16, -1.5 + .27 * i + .06 * math.sin(t * 6 + i)), .20, 1, 0, .08)
            else:
                z = -1.5 + 6.6 * q; x = .45 * math.sin(i * 2.4 + t) * (1 if z < 1 else max(.12, 1 - (z - 1) * .7) if z < 2.9 else .3 + (z - 2.9) * .7)
                if t > d + .15 and z > 2.55: 
                    if (t - d) < .7: face(b, (x, -.3, z + 2 * (t - d)), max(.001, .2 * (1 - seg(t, d + .2, d + .7))), 1, 0, .08)
                    else: face(b, (.35 * math.sin(i * 2.4), -.16, 2.2 + .14 * math.sin(t * 9 + i)), .17, 1.1, 0, .08, (.9, .6, 1.2))
                else: face(b, (x, -.3 if z > 2.4 else -.16, min(z, 2.4) if t > d + .15 else z), .20 * (1 if z < 4.6 else max(.01, (5.1 - z) * 2)), 1 - .1 * math.sin(t * 9 + i), 0, .08, (1.5, .6, .8))
        if t > d - .5: hide(s.lid, False); s.lid.location = (0, .1, 3.0 + 3.6 * (1 - sh) - .3 * seg(t, d - .5, d - .1)*(1 - sh)); w = math.exp(-max(0, t - d - .22) * 8) * (t > d + .22); s.lid.scale = (1 + .12 * w, 1 + .12 * w, 1 - .3 * w)
        cam_path(t, [(l0 - .1, (-.4, -7.9, .2), (0, 0, .1), 32, 2), (m - .35, (.2, -7.2, .6), (0, 0, .5), 32, 0), (m + .05, (.3, -4.7, 3.3), (0, 0, 2.55), 32, -3), (u + .5, (-.2, -6.2, 3.0), (0, 0, 2.35), 32, 0), (d + .1, (0, -6.0, 2.7), (0, 0, 2.2), 32, 1), (E['test0'] - .12, (.1, -7.0, 2.2), (0, 0, 1.8), 32, 0)]); co.location.z += imp(t, d + .22, .08) + imp(t, m, .04)
    else:
        a = E['airin'] - .35; hide(s.foam); hide(s.cr, False); [hide(o) for o, *_ in s.bits]; h = seg(t, a + .35, E['not'] - .15); mcol(s.oc, lerp(hexc('f6ecd4'), HOTC, h), .35 + .3 * h); mcol(s.am, lerp(hexc('7fcaff'), hexc('ff8a2a'), h * .9), .5); mcol(s.ic, hexc('ffb27a'), .35)
        L = [math.dist(p, q) for p, q in zip(GAP, GAP[1:])]; Lt = sum(L)
        for o, u, j, w, r in s.air:
            hide(o, False); d = (t - a) * 7.5 - u * 5.5; end = w * Lt; o.scale = (r,) * 3
            if d < 0: o.location = (1.6 + min(6, -d), -.12, -.9 + j + .25 * d * math.sin(u * 40)); continue
            if w < .32: o.location = (1.25 + j, -.10, -.9 + min(d, 2.4 * w / .32)); continue        # some go straight up
            d = min(d, (w - .32) / .68 * Lt); i = 0
            while i < len(L) - 1 and d > L[i]: d -= L[i]; i += 1
            p = lerp(GAP[i], GAP[i + 1], min(1, d / L[i])); v = i % 2 == 0 or i == 3; o.location = (p[0] + j * (i != 1 and i != 2), -.10, p[1] + (j if i in (1, 2) else 0) + .04 * math.sin(t * 30 + u * 50))
        cam_path(t, [(E['airin'] - .42, (2.6, -3.6, -.6), (1.6, 0, -.8), 30, 10), (E['airin'] + .15, (1.3, -5.6, -.3), (.75, 0, -.55), 32, 2), (E['not'] - .08, (.3, -7.7, .2), (.05, 0, -.2), 32, -3)]); co.location.z += imp(t, a, .06)


class Gap:
    def __init__(s):
        S = s.S = Set('G'); star_field(S, 150, -1.2); s.hm = simple('hw', hexc('d9541c'), .45, coat=.3, self_=.30); cm = simple('cw', hexc('4d6796'), .35, metal=.2, coat=.4, self_=.22)
        for i in range(16):
            for x, m in ((-2.55, s.hm), (2.55, cm)): rbox(S, 'w', (.5, 2.3, 17), m, loc=(x, -7 + 2.4 * i, 0), r=.10)
        s.az = Rig(S, 'aziz', ('o2', 'shock', 'smile'), arms=True); q = np.random.default_rng(9); s.air = [(o, (q.uniform(-1.7, 1.7), q.uniform(-1.8, 5), q.uniform(-2.6, 3.0)), q.uniform(0, 6), i) for i, o in enumerate(many(S, 16, .15, simple('ar', hexc('8fd6ff'), .25, coat=.8, self_=.55), 20))]
        hb = simple('heat', hexc('ff7a1a'), .35, coat=.6, self_=.55); wh = simple('ew', (1, 1, 1), .2, coat=1, self_=.5); bk = simple('ek', hexc('120806'), .2, coat=1); s.hb = []
        for i, (y, z, r) in enumerate([(0, .15, .50), (.5, 1.75, .38), (.3, -1.35, .40), (2.6, .9, .42), (2.4, -.7, .40), (4.6, 1.9, .42), (4.4, -.1, .42), (5.0, -1.9, .45), (-1.0, 2.9, .32), (1.6, 3.2, .36)]):
            e = E0(S, 'hb'); o = ball(S, 'h', 1, hb, 28); o.parent = e; P = []
            for sx in (-1, 1): w = ball(S, 'e', .27, wh, 18); w.parent = e; w.location = (.22 + sx * .30, -.80, .22); p = ball(S, 'p', .14, bk, 14); p.parent = e; P.append((p, w.location.copy()))
            mo = ball(S, 'm', .15, bk, 14); mo.parent = e; mo.location = (.22, -.95, -.22); s.hb.append((e, y, z, r, i, P, mo))
        s.L = [light(S, 'AREA', (0, -6, 4), (0, 0, 0), 420, (1, .88, .74), 3), light(S, 'POINT', (-1.2, -1.5, -1.5), None, 170, (1, .45, .15), .8), light(S, 'POINT', (1.4, -1, 2.5), None, 120, (.5, .7, 1), .8)]


def gap(s, t, name):
    if name == 'G1':
        a = E['air']; g = E['go']; hide(s.az.root, False); [hide(e) for e, *_ in s.hb]; r = 10 * math.sin(t * 1.5); s.az.at((.0, .3, -2.1 + .12 * math.sin(t * 2.2)), 6 + 6 * math.sin(t)); s.az.root.rotation_euler[1] = r * D2R
        s.az.pose('o2' if t < a else 'shock', gaze=(20 * math.sin((t - g) * 4.5), 4), yaw=24 * math.sin((t - g) * 4.5 - .3), brow=(.05, 0), blink=blink(t, (g + .7,)), arms={-1: (-.88, -.34, 1.98 + .05 * math.sin(t * 5)), 1: (.88, -.34, 1.98 - .05 * math.sin(t * 5))}, hands=HT)
        for o, p, f, i in s.air: k = 1 if i < 2 else 1 - seg(t, a + .022 * i, a + .022 * i + .13); q = 1 + .5 * math.sin(math.pi * (1 - k)) * (i >= 2); o.location = (p[0] + .15 * math.sin(t * 1.4 + f), p[1], p[2] + .2 * math.sin(t + f)); o.scale = (max(.001, k * q),) * 3; hide(o, k <= .01)
        cam_path(t, [(g, (.3, -1.9, .3), (0, 3, .2), 24, 24), (g + .5, (.2, -6.4, .4), (0, 0, .0), 27, 5), (a, (-.3, -6.0, .3), (0, 0, .05), 27, -3), (E['esc0'] - .1, (-.5, -4.8, .6), (-.3, 0, .35), 27, -6)])
    else:
        e0, b = E['esc0'], E['but']; hide(s.az.root); [hide(o, i >= 2) for o, p, f, i in s.air]
        for e, y, z, r, i, P, mo in s.hb:
            hide(e, False)
            if i == 0: x = -1.80 + 2.35 * seg(t, e0 + .05, b - .12, eo) - 2.35 * seg(t, b + .28, b + .72, ei); zz = z + .75 * math.sin(math.pi * .5 * seg(t, e0, b - .1)) * (1 - seg(t, b + .28, b + .72)); sq = 1 + .28 * math.exp(-max(0, t - b - .72) * 7) * (t > b + .72) * math.cos((t - b - .72) * 26)
            else: h = abs(math.sin((t - e0) * 4.6 + i)); k = 1 - .55 * seg(t, b, b + .4); x = -1.85 + (.9 + .25 * (i % 3)) * h * k; zz = z + .12 * h; sq = 1 - .12 * (1 - h)
            j = .02 * math.sin(t * 38 + i * 2); e.location = (x + j, y, zz - j); e.scale = (r * sq, r, r / max(.5, sq)); sad = seg(t, b, b + .2); look_ = (.10 * (1 - sad) - .02, .02 - .10 * sad if i else .02 - .06 * sad)
            for p, c in P: p.location = (c[0] + look_[0], c[1] - .19, c[2] + look_[1])
            mo.scale = ((1.5, .6, .45) if t < b else (.9, .6, 1.3)) if i else ((1.6, .6, .7) if t < b else (1., .6, 1.7))
        cam_path(t, [(e0 - .1, (-.6, -5.2, .5), (-1.2, 0, .3), 28, -8), (b - .1, (.5, -6.4, .5), (-.35, 0, .3), 28, 3), (b + .5, (.4, -5.6, .3), (-.3, 0, .3), 28, 0), (E['test0'] - .12, (-.2, -4.4, .4), (-1.1, 0, .25), 28, -5)])


SETS = dict(K=Stage, C=Cut, G=Gap); DRAW = dict(K=stage, C=cutaway, G=gap); WORLD = {'*': ((.016, .024, .080), .60)}
