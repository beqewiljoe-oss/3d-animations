"""The cast as 3D models, built from signed distance fields (no downloaded assets). Front is -y, up is z. Every part = (name, verts, tris, colours, material)."""
import numpy as np, sys
from sdf import *
HZ = 2.985  # head centre height
C = {}

# colours are sRGB hex; h = height, jaw = width of the jaw, face = head width and height. Change these to get your own cast,
# then delete cast/<who>_* and run cast.py again.
CFG = {   # ids stay as in the engine; on the channel they are called Temur, Lola, Usta Botir, Nilufar opa
    'aziz':     dict(skin='c98a5b', hair='5b2f16', eye='3f5a2a', jaw=.94, h=1.0, brow=.034, face=(1.03, .97), top='f0ad1c', leg='4a5638', shoe='c8372d'),
    'malika':   dict(skin='eebb94', hair='6a2616', eye='2f5f57', jaw=.86, h=.93, brow=.022, face=(1.0, .96), top='8f6be0', leg='f0e6d6', shoe='f2b51d'),
    'examiner': dict(skin='cf946c', hair='d9d6cf', eye='35506e', jaw=1.10, h=1.02, brow=.040, face=(1.04, 1.0), top='147a72', leg='6b4630', shoe='3a2418'),
    'ona':      dict(skin='d9a27a', hair='3d1a10', eye='4a2a18', jaw=.95, h=.96, brow=.022, face=(.97, 1.02), top='efe0c4', shoe='b5452f'),
}


def build(who, hh=.012, only=None, M=None, ARMS=None, SIT=False, PACK=True, GRIP=None, CLIP=None, HANDS=None):
    c = CFG[who]; out = []; O = V(0, 0, HZ); fem = who in ('malika', 'ona'); old = who in ('examiner', 'ona')
    skin = hexc(c['skin']); hairc = hexc(c['hair']); jw = c['jaw']; fx, fz = c['face']

    def add(name, f, lo, hi, col, mat, h=hh, off=True):
        if only is not None and name not in only: return
        try: mesh_ = mesh(f, lo, hi, h)
        except ValueError: return
        o = O if off else V(0, 0, 0)
        v, t = mesh_; C_ = col(v) if callable(col) else np.repeat(np.asarray(col, F)[None], len(v), 0)
        out.append((name, v + o, t, C_.astype(F), mat))

    # ---------- head (local to the head centre) ----------
    ex, ey, ez, er = .205, -.345, .05, .168

    def skull(p):
        q = p / V(fx, 1, fz)
        d = ell(q, (0, .04, .13), (.53, .55, .50))
        d = smin(d, ell(q, (0, -.07, -.20), (.42 * jw, .42, .36)), .22)
        d = smin(d, sph(q, (0, -.29, -.455), .10 * jw), .20)
        for s in (-1, 1): d = smin(d, sph(q, (s * .26, -.27, -.15), .17), .16)
        return d

    def surf(x, z, f=None, y0=-.9):
        f = f or skull; y = y0
        for _ in range(60):
            e = float(f(np.array([[x, y, z]], F))[0]); y += e * .8
            if e < 1e-3: break
        return y

    # open friendly smile: carved, tinted from the inside
    mw = {'aziz': .17, 'malika': .145, 'examiner': .13, 'ona': .14}[who]
    mz = -.285 if not fem else -.275
    my = surf(0, mz)

    M0 = dict(o=.085 if who != 'examiner' else .055, w=1., k=.55, up=.035, flat=0.)
    m_ = {**M0, **(M or {})}

    def mouth(p):   # o = how far the jaw is open, w = width, k = how much the corners go up, up = upper lip lift
        x = p[..., 0]; W = mw * m_['w']; q = (x / W) ** 2
        up = mz + m_['up'] + .30 * W * m_['k'] * q
        dn = mz - m_['o'] + m_['o'] * q * 1.35 + (.30 * W * m_['k'] * .85) * q * (1 if M else 0) + (0 if M else .035 * (x / mw) ** 2)
        d = np.maximum(p[..., 2] - up, dn - p[..., 2]); d = smax(d, np.abs(x) - W, .02)
        return smax(d, np.abs(p[..., 1] - my) - .13, .02)

    def lidcut(p, s):  # >0 above the visible eye opening
        x = (p[..., 0] - s * ex) * s
        top = ez + (.112 if not old else .092) - 2.1 * x * x + .06 * x * (1 if fem else .1)
        bot = ez - .108 + 1.5 * x * x
        return p[..., 2] - top, bot - p[..., 2]

    def head(p):
        d = skull(p)
        d = smin(d, cap(p, (0, -.47, .10), (0, -.555, -.075), .03, .045), .09)           # bridge
        d = smin(d, ell(p, (0, -.565, -.095), (.072 if not fem else .06, .07, .055)), .05)  # tip
        for s in (-1, 1):
            d = smin(d, sph(p, (s * .058, -.525, -.112), .036 if not fem else .030), .035)  # wings
            d = smax(d, -sph(p, (s * .030, -.562, -.152), .016), .015)
            d = smin(d, ell(p, (s * .545 * fx, .05, -.02), (.055, .10, .145), rot('z', -s * .45)), .05)
            d = smax(d, -ell(p, (s * .600 * fx, .015, -.005), (.034, .055, .09), rot('z', -s * .45)), .03)
            d = smax(d, -sph(p, (s * ex, ey - .02, ez), er + .008), .035)                  # socket
            e = sph(p, (s * ex, ey, ez), er + .020); u, l = lidcut(p, s)
            lid = np.maximum(np.maximum(e, -sph(p, (s * ex, ey, ez), er + .002)), -np.maximum(u, l))
            d = smin(d, lid, .022)
            if old:  # smile lines
                pts = bez([(s * .13, 0, -.13), (s * .20, 0, -.20), (s * .235, 0, -.30)], 6)
                pts = np.array([(a, surf(a, b) - .004, b) for a, _, b in pts]); d = smax(d, -chain(p, pts, [.004, .008] + [.010] * (len(pts) - 4) + [.008, .004]), .022)
        d = smax(d, -mouth(p), .016)
        return smin(d, cap(p, (0, .07, -.40), (0, .09, -.95), .19 if not fem else .155), .10)

    def hcol(v):
        x, y, z = v.T; r = np.repeat(skin[None], len(v), 0); blush = hexc('d9694f' if fem else 'cf6a48')
        for s in (-1, 1):
            r = mix(r, blush, .42 * np.exp(-(((x - s * .30) / .13) ** 2 + ((z + .13) / .09) ** 2)) * (y < 0))
            r = mix(r, blush, .35 * np.exp(-((np.abs(x) - .56) / .06) ** 2) * (np.abs(z) < .2))
            e = np.linalg.norm(v - V(s * ex, ey, ez), axis=1); u, l = lidcut(v, s)
            lash = (e < er + .034) & (np.abs(u) < (.017 if fem else .010)) & (y < ey + .05)
            r[lash] = hexc('1a100c')
        r = mix(r, blush, .30 * np.exp(-((x / .08) ** 2 + ((z + .10) / .06) ** 2)) * (y < -.5))
        m = mouth(v); lip = hexc({'malika': 'b8473f', 'ona': 'b04f43'}.get(who, 'b5644c'))
        r = mix(r, lip, (1 - ss(.008, .030, m)) * (.9 if fem else .6) * (y < -.2))
        r = mix(r, hexc('4a1013'), 1 - ss(-.004, .004, m + .004 + (y < my + .012) * .02))
        return r
    add('head', head, (-.72, -.72, -1.0), (.72, .68, .72), hcol, 'skin', .0095)
    # teeth and tongue
    add('teeth', lambda p: np.maximum(np.maximum(mouth(p) - .004, np.abs(p[..., 1] - (my + .055)) - .03), (mz + m_['up'] - .057) - p[..., 2]), (-.25, my - .1, mz - .2), (.25, my + .2, mz + .2), hexc('f4efe6'), 'teeth', .006)
    if who != 'examiner':
        add('tongue', lambda p: smax(ell(p, (0, my + .075, mz - m_['o'] - .015), (.10 * min(1, m_['w'] * 1.1), .07, .055)), mouth(p) - .004, .01), (-.2, my - .1, mz - .2), (.2, my + .2, mz + .1), hexc('c4504e'), 'skin', .006)
    # eyes
    for s in (-1, 1):
        g = V(-s * .05, -1, -.02); g = g / np.linalg.norm(g)

        def ecol(v, s=s, g=g):
            n = v - V(s * ex, ey, ez); n = n / np.linalg.norm(n, axis=1)[:, None]; a = np.arccos(np.clip(n @ g, -1, 1))
            ir = hexc(c['eye']); r = np.repeat(hexc('f5f1ea')[None], len(v), 0)
            up = n[:, 2]; r = mix(r, mix(np.repeat(ir[None] * .55, len(v), 0), ir * 2.3, ss(.35, -.45, up / .5)), 1 - ss(.575, .60, a))
            r = mix(r, hexc('120b08'), ss(.51, .58, a) * (1 - ss(.59, .61, a))); return mix(r, hexc('050404'), 1 - ss(.30, .325, a))
        add('eye', lambda p, s=s: sph(p, (s * ex, ey, ez), er), (s * ex - .19, ey - .19, ez - .19), (s * ex + .19, ey + .19, ez + .19), ecol, 'eye', .0045)
        k = V(s * ex, ey, ez) + (er + .002) * (lambda n: n / np.linalg.norm(n))(V(.33, -1, .36))
        add('glint', lambda p, k=k: ell(p, k, (.021, .010, .024)), k - .05, k + .05, V(1, 1, 1), 'glint', .005)
    # brows
    for s in (-1, 1):
        L = {'aziz': [(.075, .275), (.20, .315), (.335, .265)], 'examiner': [(.08, .265), (.20, .290), (.335, .245)]}.get(who, [(.085, .262), (.21, .298), (.335, .250)])
        pts = bez([(s * a, 0, b) for a, b in L], 8); pts = np.array([(a, surf(a, b) - .006, b) for a, _, b in pts])
        n = len(pts); rr = c['brow'] * np.interp(np.linspace(0, 1, n), [0, .15, .6, 1], [.7, 1.05, .9, .35])
        add('brow', lambda p, pts=pts, rr=rr: chain(p, pts, rr), pts.min(0) - .06, pts.max(0) + .06, hairc * (1 if who != 'examiner' else .9), 'hair', .006)

    # ---------- hair ----------
    crown = V(0, .16, .62); rng = np.random.default_rng(7)

    def shell(p, g): return ell(p / V(fx, 1, fz), (0, .055, .14), (.535 + g, .555 + g, .505 + g))

    def onhead(az, el, g):  # az 0 = front, el from the crown (0) downwards (radians)
        d = V(np.sin(az) * np.sin(el), -np.cos(az) * np.sin(el), np.cos(el)); return V(0, .055, .14) + d * V(.535 + g, .555 + g, .505 + g)

    def lock(az0, el0, az1, el1, w, lift=0., g=.02, n=7, tip=.25):
        pts = [onhead(az0 + (az1 - az0) * t, el0 + (el1 - el0) * t, g + lift * np.sin(t * np.pi * .85)) for t in np.linspace(0, 1, n)]
        return np.array(pts), w * np.interp(np.linspace(0, 1, n), [0, .35, .75, 1], [.75, 1, .8, tip])
    locks = []
    if who == 'aziz':
        hl = ([-.6, -.42, -.2, .02, .2, .6], [.40, .37, .16, .10, -.16, -.34])
        def curl(az, el, g, R_, r_):      # one ring of hair lying on the head
            c0 = onhead(az, el, g); n_ = c0 - V(0, .055, .14); n_ = n_ / np.linalg.norm(n_); t_ = np.cross(n_, V(.3, .2, 1)); t_ = t_ / np.linalg.norm(t_); b_ = np.cross(n_, t_); k0 = rng.uniform(0, 6)
            q = np.array([c0 + (t_ * np.cos(k0 + a) + b_ * np.sin(k0 + a)) * R_ + n_ * .035 * np.sin(a * .5) for a in np.linspace(0, 5.2, 8)]); return q, np.full(8, r_)
        for i in range(150):              # evenly over the head (golden angle), high on the forehead, short at the sides
            el = np.arccos(1 - 1.25 * (i + .5) / 150); a = (i * 2.39996 + np.pi) % (2 * np.pi) - np.pi; lim = np.interp(abs(a), [0, .7, 1.3, 1.9, 3.15], [1.02, 1.05, 1.18, 1.62, 1.85])
            if el < lim: locks.append(curl(a, el, .075 - .035 * el / 1.8 + rng.uniform(-.01, .02), .055, .034))
    elif who == 'examiner':
        hl = ([-.6, -.40, -.2, .02, .2, .6], [.46, .43, .20, .08, -.14, -.30])
        for a in np.linspace(-2.95, 2.95, 27):
            if abs(a) > 1.0: locks.append(lock(a * .92, .5, a, 1.60 + .26 * min(1, max(0, (abs(a) - 1.7))), .070, .012, .012))
        for i, a in enumerate(np.linspace(-.75, 1.25, 11)):  # neat side parting, brushed back
            locks.append(lock(-.62 + .10 * i * .3, .86 - .035 * i, a + .75, .80 + .10 * np.sin(i), .085, .085, .035, tip=.4))
            locks.append(lock(a * .8 - .1, .86, a * .8 + .9, .25, .085, .06, .03, tip=.5))
    else:
        hl = ([-.6, -.42, -.2, .02, .2, .6], [.44, .40, .16, .06, -.18, -.40])
        part = -.10 if who == 'malika' else .0
        for s in (-1, 1):                       # combed from the parting to the back
            for i, e in enumerate(np.linspace(.05, .98, 11)):
                a0 = part * (1 - e) + s * .03; w = .046
                pts = bez([onhead(a0, e, .022), onhead(s * (.75 + .25 * (1 - e)), e + .20, .030), onhead(s * 1.55, 1.02 + .50 * e, .014), onhead(s * 2.55, 1.40 + .42 * e, .004)], 6)
                locks.append((pts, np.full(len(pts), w) * np.interp(np.linspace(0, 1, len(pts)), [0, .2, 1], [.6, 1, .9])))
        for a in np.linspace(-3.1, 3.1, 11): locks.append(lock(a, .2, a, 1.0, .07, .0, .0))

    def hair(p):
        d = shell(p, .028); x, y, z = p[..., 0], p[..., 1], p[..., 2]
        cut = np.interp(y, *hl).astype(F) - z
        d = smax(d, cut, .05)
        L = np.full(d.shape, .5, F)
        for pts, r in locks:
            lo, hi = pts.min(0) - .15, pts.max(0) + .15; m = np.all((p > lo) & (p < hi), axis=-1)
            if m.any(): L[m] = smin(L[m], chain(p[m], pts, r), .022)
        d = smin(d, L, .035)
        if fem:
            line = .53 - .30 * np.abs(x - part) - 1.15 * (x - part) ** 2 + np.interp(y, [-.16, .1], [0, -.7]).astype(F)
            d = smax(d, (line - z) * .62, .11)
            d = smax(d, -(np.hypot((x - part) * 1.0, np.maximum(z - .75, 0)) - .004 + np.maximum(y - .02, 0) * .5), .03)
        ang = np.arctan2(x, -(y - .1)); rad = np.sqrt(x * x + y * y)
        d = d - .0035 * np.sin(ang * 46 + 5 * z) * ss(.12, .35, rad)
        return smax(d, -(skull(p) + .03), .01)

    def haircol(v):
        x, y, z = v.T; ang = np.arctan2(x, -(y - .1)); r = mix(np.repeat(hairc[None], len(v), 0), hairc * 2.6 + .006, .5 + .5 * np.sin(ang * 23 + 4 * z + 2 * np.sin(z * 9)) - .45)
        if who == 'examiner':
            g = np.clip(ss(.34, .0, z) * .95 + .30 * ss(.2, 1., np.sin(ang * 29 + 6 * z)), 0, 1); r = mix(r, hexc('f4f2ec'), g * .85)
        if who == 'ona': r = mix(r, hexc('8a4a2c'), .35 * ss(.30, .0, z) * (y < .25))
        return r
    add('hair', hair, (-.80, -.80, -.75), (.80, .88, .95), haircol, 'hair', .0115)
    if who == 'malika':
        def bob(p):
            x, y, z = p[..., 0], p[..., 1], p[..., 2]; ang = np.arctan2(x, y); low = np.clip(-z, 0, .6)
            d = ell(p, (0, .07, .02), (.625, .60, .74)); d = smax(d, (-.50 - .10 * np.clip(-y, 0, .3)) - z, .10); d = d + .16 * ss(-.05, .42, z); d = smax(d, z - .50, .10)
            d = smax(d, -.17 - .10 * low - y, .07); d = smax(d, -cap(p, (0, -.30, .0), (0, -.30, -.7), .40), .05)
            return d - .008 * np.sin(ang * 21 + 3 * z) - .004 * np.sin(ang * 47)
        add('pony', bob, (-.78, -.40, -.72), (.78, .80, .62), lambda v: mix(np.repeat(hairc[None], len(v), 0), hairc * 2.0 + .005, .5 + .5 * np.sin(np.arctan2(v[:, 0], v[:, 1]) * 42 + v[:, 2] * 5) - .4), 'hair', .0125)
        add('tie', lambda p: smax(np.maximum(np.abs(shell(p, .085)) - .022, -.02 - p[..., 2]), np.abs(p[..., 1] + .10 - .10 * p[..., 2]) - .055, .02), (-.75, -.35, -.1), (.75, .2, .85), hexc('ff6b4a'), 'cloth', .010)
        for s in (-1, 1):
            q = bez([onhead(s * 1.02, 1.02, .05), (s * .49, -.285, .06), (s * .465, -.30, -.16), (s * .425, -.32, -.36)], 7); m = len(q)
            add('strand', lambda p, q=q, m=m: chain(p, q, np.interp(np.linspace(0, 1, m), [0, .5, 1], [.045, .036, .006])), q.min(0) - .07, q.max(0) + .07, hairc, 'hair', .009)
    if who == 'ona':
        add('bun', lambda p: smin(ell(p, (0, .20, .80), (.21, .21, .17)), tor(p, (0, .20, .72), .15, .075), .03) - .006 * np.sin(np.arctan2(p[..., 0], p[..., 1] - .20) * 9 + 14 * p[..., 2]), (-.35, -.15, .5), (.35, .55, 1.08), hairc * 1.25, 'hair', .0115)
        add('bun', lambda p: tor(p, (0, .19, .665), .185, .032), (-.3, -.1, .55), (.3, .5, .78), hexc('12a08f'), 'cloth', .0095)
        for s in (-1, 1): add('earring', lambda p, s=s: sph(p, (s * .575 * fx, .02, -.20), .050), (s * .6 * fx - .07, -.07, -.31), (s * .6 * fx + .07, .07, -.16), hexc('12a08f'), 'metal', .006)
    if who == 'examiner':
        def glasses(p):
            d = None
            for s in (-1, 1):
                q = p - V(s * .215, -.555, .035); e = np.hypot(q[..., 0], q[..., 2]) - .165
                e = np.hypot(e, q[..., 1] - .10 * (q[..., 0] * s) ** 2 * 6) - .0135; d = e if d is None else np.minimum(d, e)
                d = np.minimum(d, chain(p, [(s * .375, -.545, .075), (s * .50, -.40, .075), (s * .575, .03, .075), (s * .56, .13, .0)], [.012] * 4))
            return np.minimum(d, chain(p, bez([(-.065, -.56, .06), (0, -.585, .078), (.065, -.56, .06)], 5), [.012] * 20))
        add('glasses', glasses, (-.66, -.66, -.15), (.66, .2, .22), hexc('d98a2b'), 'plastic', .0065)
        for s in (-1, 1):
            pts = bez([(s * .008, 0, -.196), (s * .09, 0, -.205), (s * .17, 0, -.235), (s * .235, 0, -.222)], 6); pts = np.array([(a, surf(a, b) - .022, b) for a, _, b in pts]); n = len(pts)
            add('strand', lambda p, pts=pts, n=n: chain(p, pts, np.interp(np.linspace(0, 1, n), [0, .4, .8, 1], [.040, .046, .026, .010])) - .003 * np.sin(p[..., 0] * 130 + p[..., 2] * 60), pts.min(0) - .08, pts.max(0) + .08, hexc('ece9e1'), 'hair', .007)

    # ---------- body (world z, feet at 0) ----------
    w = {'aziz': 1.0, 'malika': .86, 'examiner': 1.03, 'ona': 1.0}[who]
    SH = V(.385 * w, .06, 2.06); EL = V(.60 * w, .10, 1.62); WR = V(.62 * w, -.04, 1.20)
    grip = False if GRIP is None else GRIP                       # left hand (viewer's left) holds the backpack strap
    clip = False if CLIP is None else CLIP

    def arm(s):
        if ARMS is not None: return tuple(V(*q) for q in ARMS[s])
        if grip and s < 0: return SH * V(-1, 1, 1), V(-.70, .04, 1.62), V(-.375, -.235, 1.80)
        if clip and s > 0: return SH, V(.67, .02, 1.60), V(.40, -.42, 1.58)
        return SH * V(s, 1, 1), EL * V(s, 1, 1), WR * V(s, 1, 1)
    top = c['top']

    def fold(p, a=.006):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]
        return a * (np.sin(z * 21 + 5 * np.sin(x * 6) + 4 * y) * .6 + np.sin(z * 13 - 9 * x + 3 * np.sin(y * 7)) * .6)
    zb = {'aziz': 1.18, 'malika': 1.22, 'examiner': 1.14, 'ona': 1.12}[who]

    def torso(p, g=0.):
        d = ell(p, (0, .06, 1.86), (.45 * w + g, .33 + g, .52))
        d = smin(d, ell(p, (0, .05, 1.42), ((.43 if not fem else .40) * w + g, .34 + g, .42)), .25)
        return smin(d, cap(p, (-.25 * w, .06, 2.10), (.25 * w, .06, 2.10), .13 + g), .18)

    def topf(p):
        d = torso(p); d = smax(d, zb - p[..., 2], .05)
        for s in (-1, 1):
            a, b, e = arm(s); r = .150 if who in ('aziz', 'malika') else .135
            A = smin(cap(p, a, b, r, r * .96), cap(p, b, b + (e - b) * .90, r * .96, r * .82), .06)
            d = smin(d, A, .07)
        d = d - fold(p)
        for s in (-1, 1):                    # cuffs
            a, b, e = arm(s); u = (e - b) / np.linalg.norm(e - b); d = smin(d, cap(p, e - u * .10, e - u * .025, .108), .02)
        return d

    def hem(p): return smax(np.abs(p[..., 2] - (zb + .02)) - .055, torso(p, .012), .035)
    neck = {'aziz': .20, 'malika': .215, 'examiner': .20, 'ona': .20}[who]
    if who in ('aziz', 'malika'):
        def upper(p):
            d = smin(topf(p), hem(p), .02)
            if False:  # pouch pocket
                pk = smax(torso(p, .028), np.maximum(np.abs(p[..., 0]) - (.25 - .32 * np.clip(p[..., 2] - 1.47, 0, 1)), np.abs(p[..., 2] - 1.46) - .15), .03); d = smin(d, np.maximum(pk, p[..., 1]), .012)
            return smax(d, -cap(p, (0, .05, 2.2), (0, .05, 2.8), neck if fem else .215), .02)
        tc = hexc(top)

        def tcol(v):
            r = np.repeat(tc[None], len(v), 0); z = v[:, 2]
            rib = (z < zb + .075)
            for s in (-1, 1):
                a, b, e = arm(s); rib |= np.linalg.norm(v - (e - (e - b) / np.linalg.norm(e - b) * .06), axis=1) < .125
            if who == 'aziz':
                body = torso(v) < .035; r[body & (np.abs(z - 1.86) < .085)] = hexc('fbf4e4'); r[body & (np.abs(z - 1.86) < .035)] = hexc('147a72')
            else:
                for zz in (1.60, 1.86): r[(torso(v) < .035) & (np.abs(z - zz) < .028)] = hexc('fbf4e4')
            ang = np.arctan2(v[:, 0], v[:, 1]); r[rib] *= (.80 + .16 * np.sin(ang[rib] * 90))[:, None]; return r
        add('top', upper, (-1.05, -1.10, 1.02), (1.05, .55, 2.95), tcol, 'cloth', .0125, False)
        if False:
            def hood(p):
                d = tor(p, (0, .07, 2.30), .245, .088, 1.05, 1.05, -.30)
                d = smin(d, ell(p, (0, .34, 2.17), (.29, .16, .24)), .08); return smax(d, -cap(p, (0, .02, 2.15), (0, .02, 2.8), .185), .03) - fold(p, .004)
            add('hood', hood, (-.45, -.35, 1.85), (.45, .60, 2.50), tc * 1.08, 'cloth', .0115, False)
            for s in (-1, 1):
                pts = bez([(s * .095, -.27, 2.17), (s * .10, -.335, 2.05), (s * .105, -.335, 1.88)], 6)
                add('cord', lambda p, pts=pts: np.minimum(chain(p, pts, [.0125] * 20), cap(p, pts[-1], pts[-1] - V(0, 0, .04), .017)), pts.min(0) - .07, pts.max(0) + .05, hexc('f2ede2'), 'cloth', .0075, False)
        else:
            add('collar', lambda p: tor(p, (0, .06, 2.265), .195, .046, 1.0, 1.0, -.18) - .003 * np.sin(np.arctan2(p[..., 0], p[..., 1]) * 60), (-.3, -.25, 2.1), (.3, .4, 2.45), tc * .92, 'cloth', .009, False)
    else:
        # open-front cardigan over a shirt / dress
        def vneck(p):
            z = p[..., 2]
            if who == 'examiner': half = np.clip((z - 1.62) * .36, -.5, .2)
            else: half = .125 + .03 * np.clip(2.1 - z, 0, 1)
            return np.maximum(np.abs(p[..., 0]) - half, p[..., 1] - .02)

        def card(p):
            d = smin(topf(p) - .012, hem(p) - .012, .02); d = smax(d, -vneck(p), .025)
            if who == 'examiner':
                d = smax(d, -np.maximum(np.maximum(np.abs(p[..., 0]) - .003, p[..., 1]), 1.62 - p[..., 2] - 9), .008) if False else d
            return smax(d, -cap(p, (0, .05, 2.2), (0, .05, 2.8), .20), .02)
        tc = hexc(top)

        def ccol(v):
            r = np.repeat(tc[None], len(v), 0); e = vneck(v); band = (np.abs(e) < .035) & (v[:, 1] < 0) | (v[:, 2] < zb + .075); r[band] *= .72
            if who == 'examiner':
                r[(np.abs(v[:, 0]) < .035) & (v[:, 1] < 0) & (v[:, 2] < 1.66)] = tc * .72; r[(np.abs(v[:, 0]) < .004) & (v[:, 1] < 0) & (v[:, 2] < 1.64)] = tc * .3
            return r
        add('cardigan', card, (-1.05, -1.10, .98), (1.05, .57, 2.95), ccol, 'cloth', .0125, False)
        if who == 'examiner':
            def shirt(p):
                d = smax(torso(p, -.012), 1.5 - p[..., 2], .01); d = smin(d, cap(p, (0, .07, 2.15), (0, .07, 2.33), .225, .205), .06)
                return smax(d, -cap(p, (0, .05, 2.3), (0, .05, 2.8), .185), .012)
            add('shirt', shirt, (-.6, -.5, 1.45), (.6, .5, 2.5), hexc('f3f1ec'), 'cloth', .012, False)
            for s in (-1, 1):
                add('lapel', lambda p, s=s: box(p, (s * .105, -.185, 2.245), (.095, .016, .060), .014, rot('y', s * .55) @ rot('x', .45) @ rot('z', s * .35)), (s * .105 - .16, -.36, 2.08), (s * .105 + .16, -.02, 2.42), hexc('f7f5f0'), 'cloth', .007, False)

            def bow(p):
                d = ell(p, (0, -.275, 2.20), (.034, .032, .040))
                for s in (-1, 1): d = smin(d, smax(ell(p, (s * .105, -.265, 2.20), (.105, .034, .085)), .02 - s * p[..., 0], .02), .015)
                return d
            add('tie', bow, (-.26, -.36, 2.06), (.26, -.18, 2.34), hexc('ff6b4a'), 'silk', .008, False)
            for z in (1.52, 1.38, 1.25):
                y = [q for q in np.arange(-.6, 0, .004) if torso(np.array([[0, q, z]], F), .012)[0] < 0][0]
                add('button', lambda p, y=y, z=z: ell(p, (.0, y - .012, z), (.026, .012, .026)), (-.04, y - .04, z - .04), (.04, y + .02, z + .04), hexc('2c2f36'), 'plastic', .005, False)
        else:
            def dress(p):
                z = p[..., 2]; d = smax(torso(p, -.004), 1.2 - z, .02); r = np.interp(z, [.48, 1.12, 1.3], [.52, .385, .31]).astype(F); ang = np.arctan2(p[..., 0], p[..., 1] - .05)
                sk = np.sqrt((p[..., 0]) ** 2 + ((p[..., 1] - .05) / .84) ** 2) - r - .016 * np.sin(ang * 11) * np.clip((1.25 - z) * 1.6, 0, 1)
                sk = smax(sk * .9, np.maximum(.50 - z, z - 1.35), .03); d = smin(d, sk, .08)
                return smax(smax(d, -cap(p, (0, .04, 2.23), (0, .04, 2.8), .18), .02), -cap(p, (0, -.30, 2.02), (0, -.20, 2.30), .012, .06), .02)

            def ikat(v):
                x, y, z = v.T; ang = np.arctan2(x, -(y - .05)); u = ang * .42 / .19; t = z / .30; r = np.repeat(hexc('0f7f74')[None], len(v), 0)
                row = np.floor(t); a = np.abs(((u + .5 * (row % 2)) % 1) - .5) * 2; b = np.abs((t % 1) - .5) * 2; m = a + b + .06 * np.sin(z * 150)
                r[m < .86] = hexc('f6ead2'); r[m < .66] = hexc('0f7f74'); r[m < .46] = hexc('ff8f5a'); r[m < .24] = hexc('f6ead2'); r[z < .54] = hexc('ff8f5a'); return r
            add('dress', dress, (-.68, -.58, .42), (.68, .62, 2.45), ikat, 'silk', .0105, False)

    # hands
    for s in (-1, 1):
        a, b, e = arm(s); u = (e - b) / np.linalg.norm(e - b); special = (grip and s < 0) or (clip and s > 0)

        def hand(p, s=s, e=e, u=u, special=special):
            if ARMS is not None:      # free hand: u along the forearm (or given), l across the fingers, n out of the palm
                hd = (HANDS or {}).get(s, {}); U = V(*hd.get('u', tuple(u))); U = U / np.linalg.norm(U); lat = V(*hd.get('l', (0, 1, 0))); lat = lat - U * (lat @ U); lat = lat / np.linalg.norm(lat); N_ = np.cross(lat, U) * hd.get('side', 1); cu = hd.get('curl', .35)
                q = (p - e) @ np.stack([N_, lat, U], 1)
                d = smin(cap(q, (0, 0, -.06), (0, 0, .085), .056, .066), ell(q, (0, 0, .115), (.050, .092, .092)), .05); th = hd.get('thumb', -1)
                for i in range(4):
                    L = (.115, .135, .13, .10)[i]; o = V(0, -th * (i - 1.5) * .050, .165); fan = V(0, -th * (i - 1.5) * .10, 0); a1 = V(np.sin(cu * .6), 0, np.cos(cu * .6)) + fan; a2 = V(np.sin(cu * 1.7), 0, np.cos(cu * 1.7)) + fan
                    m = o + a1 * L * .55; d = smin(d, smin(cap(q, o, m, .029, .027), cap(q, m, m + a2 * L * .5, .027, .023), .01), .013)
                b0 = V(0, th * .055, .07); b1 = V(.02, th * .125, .125); b2 = V(.035, th * .150, .195)
                return smin(d, smin(cap(q, b0, b1, .034, .030), cap(q, b1, b2, .030, .024), .01), .03)
            if special:   # closed hand
                t = V(-s, 0, 0) if clip else V(.35, -.1, .75); t = t / np.linalg.norm(t); k = e + u * .075; d = smin(cap(p, e - u * .06, k, .062), sph(p, k, .088), .05)
                n = np.cross(u, t); n = n / np.linalg.norm(n)
                for i in range(4):
                    o = k + n * (i - 1.5) * .046 + u * .045 + V(0, -.028, 0); d = smin(d, cap(p, o, o + t * .085, .030, .027), .012)
                return smin(d, cap(p, k + n * .05, k + n * .105 + t * .05, .030, .026), .02)
            k = e + u * .085; d = smin(cap(p, e - u * .06, k, .056, .066), ell(p, k + u * .03, (.050, .088, .092)), .05)
            for i in range(4):
                o = k + V(0, (i - 1.5) * .046, 0) + u * .075; L = (.115, .135, .13, .10)[i]
                m = o + u * L * .55; d = smin(d, smin(cap(p, o, m, .028, .026), cap(p, m, m + (u + V(-s * .45, 0, 0)) * L * .45, .026, .022), .01), .014)
            return smin(d, smin(cap(p, k + V(0, -.05, 0), k + V(-s * .01, -.115, -.05), .034, .029), cap(p, k + V(-s * .01, -.115, -.05), k + V(-s * .02, -.115, -.125), .029, .024), .01), .03)
        add('hand', hand, e - .30, e + .30, lambda v: mix(np.repeat(skin[None], len(v), 0), hexc('cf6a48'), .15 * np.ones(len(v))), 'skin', .0085, False)

    # legs, shoes
    lc = hexc(c.get('leg', c['skin']))
    lx = .195 * (w if not fem else .92)
    if who != 'ona':
        def pants(p):
            d = None
            if SIT:
                for s in (-1, 1):
                    e = smin(cap(p, (s * lx * .95, .02, 1.17), (s * lx * 1.25, -.62, 1.19), .19, .155), cap(p, (s * lx * 1.25, -.62, 1.19), (s * lx * 1.25, -.56, .62), .155, .13), .05); d = e if d is None else smin(d, e, .03)
                return smin(d, ell(p, (0, .06, 1.20), (.38 * w, .30, .20)), .10) - fold(p, .006)
            for s in (-1, 1):
                r = (.185, .15, .135) if who != 'malika' else (.175, .13, .112)
                e = smin(cap(p, (s * lx * .92, .05, 1.14), (s * lx, .03, .66), r[0], r[1]), cap(p, (s * lx, .03, .66), (s * lx, .06, .20), r[1], r[2]), .06); d = e if d is None else smin(d, e, .05)
            d = smin(d, ell(p, (0, .05, 1.16), (.37 * w, .29, .20)), .10); d = d - fold(p, .007) * (p[..., 2] < 1.1)
            d = smax(d, (.135 if who != 'malika' else .20) - p[..., 2], .015)
            if who in ('aziz', 'malika'):
                z0 = .175 if who == 'aziz' else .235
                for s in (-1, 1): d = smin(d, smax(np.hypot(p[..., 0] - s * lx, p[..., 1] - .058) - (.152 if who == 'aziz' else .130), np.abs(p[..., 2] - z0) - .045, .03), .006)
            return d

        def pcol(v):
            r = np.repeat(lc[None], len(v), 0)
            if who in ('aziz', 'malika'): r[v[:, 2] < (.222 if who == 'aziz' else .282)] = lc * 1.45 + .02
            if who == 'aziz': r = mix(r, lc * 1.6 + .03, .5 * np.exp(-((v[:, 2] - .75) / .22) ** 2) * (v[:, 1] < -.05))
            return r
        add('pants', pants, (-.56, -.90, .08), (.56, .50, 1.45), pcol, 'denim' if who in ('aziz', 'malika') else 'cloth', .0125, False)
    if who in ('malika', 'ona'):
        def shin(p):
            d = None
            for s in (-1, 1):
                e = cap(p, (s * lx, .05, .62), (s * lx, .07, .12), .098, .062); d = e if d is None else np.minimum(d, e)
            return d
        add('shin', shin, (-.36, -.12, .02), (.36, .25, .75), skin, 'skin', .011, False)
    sneaker = who in ('aziz', 'malika')

    def shoe(p):
        d = None
        for s in (-1, 1):
            q = p - V(s * (lx + .012), 0, 0); q = q @ rot('z', s * -.14)
            e = smin(ell(q, (0, -.13, .095), (.112, .185, .095 if sneaker else .080)), ell(q, (0, .08, .115), (.10, .125, .125 if sneaker or who == 'examiner' else .085)), .08); e = smax(e, .035 - q[..., 2], .01)
            if who == 'ona': e = smax(e, -ell(q, (0, .02, .17), (.082, .165, .085)), .02)
            so = smax(np.hypot(np.hypot(q[..., 0], np.maximum(np.abs(q[..., 1] + .055) - .125, 0)) * 1.0, 0) - .128, np.abs(q[..., 2] - .032) - (.032 if sneaker else .020), .015)
            e = smin(e, so, .006); d = e if d is None else np.minimum(d, e)
        return d

    def shcol(v):
        z = v[:, 2]; r = np.repeat(hexc(c['shoe'])[None], len(v), 0)
        if sneaker:
            r[z < .066] = hexc('fbfaf6');
            if who == 'aziz': r[(z > .066) & (z < .078)] = hexc('e2552f')
            q = np.abs(np.abs(v[:, 0]) - lx - .02); la = (q < .05) & (v[:, 1] > -.17) & (v[:, 1] < -.03) & (np.sin(v[:, 1] * 150) > .2) & (z > .1); r[la] = hexc('ffffff') if who == 'malika' else hexc('9aa3b5')
        return r
    add('shoe', shoe, (-.50, -.45, -.01), (.50, .30, .32), shcol, 'leather' if not sneaker else 'rubber', .0085, False)

    if False and PACK:  # backpack
        bc = hexc('3a4256')
        add('pack', lambda p: smin(smin(box(p, (0, .53, 1.72), (.33, .17, .42), .13), box(p, (0, .69, 1.58), (.25, .09, .21), .07), .012), tor(p, (0, .47, 2.15), .075, .02, 1, 1, np.pi / 2), .01) - fold(p, .003), (-.42, .28, 1.22), (.42, .86, 2.30), lambda v: np.where(((np.abs(v[:, 2] - 1.77) < .012) & (v[:, 1] > .60))[:, None], hexc('e2552f'), bc), 'canvas', .0115, False)
        for s in (-1, 1):
            def strap(p, s=s):
                x0 = s * .285; g = np.maximum(torso(p, .040), -torso(p, .004)); b = np.abs(p[..., 0] - x0 - s * .05 * (p[..., 2] - 2.0)) - .055
                return smax(np.maximum(g, b), 1.42 - p[..., 2], .02)
            add('strap', strap, (s * .285 - .16, -.45, 1.36), (s * .285 + .16, .50, 2.42), bc * .8, 'canvas', .0105, False)
    if clip:
        R = rot('x', .20) @ rot('z', -.25) @ rot('y', -.12); k = V(.20, -.50, 1.64)
        add('board', lambda p: box(p, k, (.215, .014, .29), .012, R), k - .42, k + .42, hexc('9a6234'), 'plastic', .008, False)
        n = R @ V(0, -1, 0)
        add('paper', lambda p: box(p, k + n * .020 + R @ V(0, 0, -.02), (.185, .005, .25), .004, R), k - .42, k + .42, lambda v: np.where((((v - k) @ R)[:, 2] * 24 % 1 < .22)[:, None] & (np.abs(((v - k) @ R)[:, 0]) < .14)[:, None] & (((v - k) @ R)[:, 2] < .15)[:, None], hexc('9fa8bb'), hexc('fbfaf5')), 'cloth', .0065, False)
        add('clip', lambda p: box(p, k + n * .032 + R @ V(0, 0, .265), (.075, .022, .034), .012, R), k - .42, k + .42, hexc('c9ccd2'), 'metal', .008, False)
    return out, c['h']
