"""Render frames of a reel:  python engine/film.py <draft|final> <reel folder> <out folder> <frames a-b[:step] | t=1.2,3.4>
A frame that is already on disk is skipped, so a stopped render goes on where it was and four processes can share a film.
Env: R_THREADS (2), R_SPP (3 draft, 6 final). shots.py gives CUT, SETS, DRAW and WORLD (see references/engine.md)."""
import os, sys, time, importlib.util
Q, REEL, OUT, SPAN = sys.argv[1:5]; OUT = os.path.abspath(OUT)
os.environ['R_QUALITY'], os.environ['R_REEL'] = Q, os.path.abspath(REEL); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import engine as E
from engine import bpy, sc, mat, DRAFT, FPS, NF
sp = importlib.util.spec_from_file_location('shots', os.path.join(REEL, 'shots.py')); X = importlib.util.module_from_spec(sp); sp.loader.exec_module(X)
W0 = bpy.data.worlds.new('w'); sc.world = W0; W0.use_nodes = True; WB = W0.node_tree.nodes['Background']; LIVE = {}


def shot(t): return [n for n, s in X.CUT if t >= s - 1e-6][-1]
def setname(n): return getattr(X, 'SET_OF', {}).get(n, n[0])


def frame_at(t):
    n = shot(t); k = setname(n)
    if k not in LIVE: LIVE[k] = X.SETS[k]()
    for q, s in LIVE.items(): s.S.c.hide_render = q != k
    (r, g, b), e = X.WORLD.get(k, X.WORLD.get('*', ((.016, .024, .080), .6))); WB.inputs[0].default_value = (r, g, b, 1); WB.inputs[1].default_value = e
    sc.view_settings.exposure = .25; X.DRAW[n[0]](LIVE[k], t, n)


r, c = E.settings(int(os.environ.get('R_THREADS', 2)), int(os.environ.get('R_SPP', 3 if DRAFT else 6)), *((270, 480) if DRAFT else (720, 1280)))
os.makedirs(OUT, exist_ok=True)
if SPAN.startswith('t='): L = [min(NF - 1, round(float(x) * FPS)) for x in SPAN[2:].split(',')]
else: a, _, st = SPAN.partition(':'); a, b = a.split('-'); L = list(range(int(a), min(int(b), NF), int(st or 1)))
for f in L:
    fn = f'{OUT}/{f:04d}.png'
    if os.path.exists(fn): continue
    t0 = time.time(); frame_at(f / FPS); t1 = time.time(); part = f'{OUT}/part_{f:04d}.png'; r.filepath = part; c.seed = f; bpy.ops.render.render(write_still=True); os.replace(part, fn)  # a stop never leaves half a frame
    print('F', f, shot(f / FPS), 'scene', round(t1 - t0, 1), 'render', round(time.time() - t1, 1), flush=True)
