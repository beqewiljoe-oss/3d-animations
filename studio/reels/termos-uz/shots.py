"""Example film, 12 s: why a phone dies in the cold. Two sets: S snow (student and phone), B inside the battery."""
from engine import *
NAVY = hexc('141d3c'); ICE_, WARM = hexc('8fd0ff'), hexc('ff9a3c')
h0, i0, c0, w0 = (clip(k)[0] for k in ('hook', 'ions', 'cold', 'warm'))
CUT = [('S1', 0), ('B1', i0 - .10), ('B2', c0 - .08), ('S2', w0 - .10)]      # first letter = the set
WORLD = {'*': ((.016, .024, .080), .60)}                                     # dark navy light from everywhere


class Snow:
    def __init__(s):
        S = s.S = Set('S'); star_field(S, 120, .05); lathe(S, 'ground', [(.001, 0), (40, 0)], simple('ground', hexc('24305c'), .75, bump=.4, scale=3))
        s.az = Rig(S, 'aziz', ('shock', 'sad', 'o2', 'smile', 'grin'), arms=True); s.ph = Phone(S, 'low.png'); s.tick = tick(S, 1.)
        fl = simple('flake', (1, 1, 1), .8, self_=.9); q = np.random.default_rng(1); s.fl = []; b = None
        for i in range(110): o = ball(S, 'fk', 1, fl, 8) if b is None else S.add(bpy.data.objects.new('fk', b.data)); b = b or o; o.scale = (q.uniform(.02, .05),) * 3; s.fl.append((o, q.uniform(-5, 5), q.uniform(-4.5, 5), q.uniform(0, 8), q.uniform(1.2, 2.4)))
        three(S, 620, (0, 0, 2)); s.glow = light(S, 'POINT', (.2, -1.4, 2.0), None, 0, (1, .55, .2), .5)


class Battery:
    def __init__(s):
        S = s.S = Set('B'); s.m = simple('liquid', hexc('17306a'), .3, coat=.4, self_=.5); lathe(S, 'tube', [(4.2, -60), (4.2, 60)], s.m, n=40).rotation_euler = (math.pi / 2, 0, 0)
        for x, c in ((-3.0, 'd9772b'), (3.0, '8e9ab8')):                       # the two electrodes
            m = simple('plate', hexc(c), .35, metal=.5, coat=.4, self_=.10)
            for i in range(26): rbox(S, 'pl', (.34, 1.5, 5.4), m, loc=(x, -12 + 1.75 * i, 0), r=.07)
        s.im = simple('ion', hexc('ff8a1e'), .25, coat=.8, self_=.55); q = np.random.default_rng(2); b = None; s.io = []
        for i in range(90): o = ball(S, 'io', .19, s.im, 20) if b is None else S.add(bpy.data.objects.new('io', b.data)); b = b or o; s.io.append((o, q.uniform(0, 1), q.uniform(-7, 24), q.uniform(-2.2, 2.2), q.uniform(.7, 1.3)))
        ic = simple('ice', hexc('7cc4ff'), .10, coat=1, self_=.18); s.ice = []
        for i in range(46): o = rbox(S, 'ice', (.55, .55, .55), ic, r=.05); a = q.uniform(0, 6.28); d = q.uniform(1.5, 2.5); s.ice.append((o, (d * math.cos(a), q.uniform(-2.5, 20), d * math.sin(a)), q.uniform(0, 3, 3), q.uniform(.4, 1.3)))
        s.l = [light(S, 'AREA', (0, -9, 3), (0, 4, 0), 520, (1, .86, .7), 3), light(S, 'POINT', (0, 3, 2.4), None, 330, (1, .7, .4), .6), light(S, 'POINT', (0, 10, -2), None, 330, (.5, .7, 1), .6)]


def snow(s, t, name):
    for o, x, y, z, v in s.fl: o.location = (x + .3 * math.sin(t * 1.3 + z), y, (z - v * t) % 8)
    az, ph = s.az, s.ph; s.tick.scale = (.001,) * 3; hide(s.tick); s.glow.data.energy = 0
    if name == 'S1':
        off, no = word('hook', 2), word('hook', 5); d = seg(t, off, off + .12); ph.show('low.png'); texe = ph.scr.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
        texe.default_value = .8 if t < off else .8 * (math.sin(t * 60) > 0) * (t < off + .3) + .55 * seg(t, no - .1, no + .1)           # the screen flickers and dies, then shows 1 %
        ph.root.location = (.88, -.7 - .6 * eo((t - no) / .3) * (t > no), 2.05 + .05 * math.sin(t * 2.3) - .12 * d * math.exp(-(t - off) * 6)); ph.root.rotation_euler = (0, .05 * math.sin(t * 40) * math.exp(-max(0, t - off) * 8) * d, (-16 + 5 * math.sin(t * 1.4)) * D2R)
        az.at((-.95, .1, 0), 14); az.pose('o2' if t < off else 'shock' if t < no else 'sad', gaze=(18, -4), yaw=16, brow=(.05, 0) if t < no else (.02, 14), blink=blink(t, (.35, no - .1)), arms={-1: (-.42, -.40, 1.95), 1: (.40, -.46, 1.98)} if t > off else {-1: (-.60, -.10, 1.24), 1: (.42, -.56, 1.75)}, hands=HT if t > off else None)
        cam_path(t, [(0, (2.6, -3.4, 3.3), (.95, -.6, 2.5), 34, 10), (.5, (1.5, -6.3, 2.6), (.4, 0, 2.15), 32, 2), (off, (.6, -7.6, 2.4), (.12, 0, 2.05), 32, 0), (no, (.5, -7.0, 2.3), (.14, 0, 2.05), 32, -1), (i0 - .35, (.9, -4.3, 2.1), (.85, -1.2, 2.05), 34, 0), (i0 - .05, (.95, -1.9, 2.0), (.95, -1.2, 2.0), 30, 8)])
        co.location.z += imp(t, off, .05)
    else:
        a, b = word('warm', 2), word('warm', 5); inn = seg(t, a - .35, a + .05); out = seg(t, word('warm', 4) - .05, word('warm', 4) + .25, eo); k = lerp((1., 0, 0), (.30, 0, 0), inn * (1 - out))[0]; ph.show('ok.png' if t > word('warm', 3) else 'low.png'); ph.scr.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .8
        p = lerp((1.0, -.9, 2.1), (-.75, -.30, 1.72), inn * (1 - out)); p = lerp(p, (.82, -.9, 2.05), out); ph.root.location = p; ph.root.scale = (k * (.85 if out else 1),) * 3; ph.root.rotation_euler = (0, 0, (-14 + 14 * inn * (1 - out) + 5 * math.sin(t * 2)) * D2R); hide(ph.root, .98 < inn and out <= 0)
        s.glow.data.energy = 90 * inn * (1 + .3 * math.sin(t * 9)) * (1 - .6 * out); az.at((-.80, 0, .10 * abs(math.sin((t - b) * 8)) * (t > b)), 8)
        az.pose('smile' if t < word('warm', 4) else 'grin', gaze=(10, -10) if t < a else (4, 0), yaw=8, brow=(.04, 0), blink=blink(t, (w0 + .3, a + .5)), arms=UP if t > b else {-1: (-.60, -.10, 1.24), 1: lerp((.42, -.60, 1.80), (.12, -.42, 1.74), inn)}, hands=HT if t > b else None)
        cam_path(t, [(w0 - .1, (-3.0, -4.2, 1.4), (-.1, 0, 2.1), 32, -8), (w0 + .5, (-.8, -7.0, 2.2), (.1, 0, 2.05), 32, 0), (a + .1, (-.2, -4.4, 2.2), (-.55, 0, 2.05), 33, 0), (b - .1, (.6, -7.4, 2.4), (.12, 0, 2.15), 32, 2), (TOT, (.3, -6.7, 2.5), (.12, 0, 2.25), 32, 0)]); tk_(s.tick, t, b, (.75, -1.2, 3.75), .8)


def inside(s, t, name):
    slow = 1.6 * (min(t, c0) - i0) + .22 * max(0, t - c0); fr = seg(t, c0 - .05, c0 + .35)       # distance the ions have gone: fast, then a crawl
    for o, u, y, z, v in s.io:
        k = (u + slow * v * .55) % 1; o.location = (-2.7 + 5.4 * k, y, z + .25 * math.sin(k * 9 + y)); q = 1 + .12 * math.sin(t * 9 + y); o.scale = (q, 1, 1 / q)
    b = s.im.node_tree.nodes['Principled BSDF']; col = lerp(hexc('ff8a1e'), hexc('3f8cff'), fr); b.inputs['Base Color'].default_value = b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = .55 - .2 * fr
    m = s.m.node_tree.nodes['Principled BSDF']; m.inputs['Emission Color'].default_value = m.inputs['Base Color'].default_value = (*lerp(hexc('17306a'), hexc('2b5f9c'), fr), 1)
    for j, (o, p, r_, z) in enumerate(s.ice): g = seg(t, c0 + .02 * (j % 12), c0 + .35 + .02 * (j % 12), eo); o.scale = (max(.001, g * z),) * 3; o.location = p; o.rotation_euler = tuple(r_ + .15 * t); o.hide_render = g <= 0
    s.l[1].data.color = lerp((1, .7, .4), (.45, .72, 1), fr)
    if name == 'B1': cam_path(t, [(i0 - .1, (0, -15, .3), (0, 0, 0), 24, 25), (i0 + .45, (-.4, -8.2, .5), (0, 3, 0), 26, 6), (c0 - .05, (.9, -4.4, -.3), (.1, 6, .1), 26, -10)])
    else: cam_path(t, [(c0 - .08, (.9, -4.4, -.3), (.1, 6, .1), 26, -10), (c0 + .5, (.2, -5.6, .2), (0, 4, 0), 28, 0), (w0 - .1, (-.9, -4.6, .5), (.3, 4, -.1), 30, 7)]); co.location.z += imp(t, c0, .09)


SETS = dict(S=Snow, B=Battery); DRAW = dict(S=snow, B=inside)
