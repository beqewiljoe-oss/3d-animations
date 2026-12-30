"""Character sheet: python engine/turn.py <who> <out.png> [mouth]  -> front, side, back on navy"""
import os, sys
who, OUT = sys.argv[1:3]; M = sys.argv[3] if len(sys.argv) > 3 else 'smile'
import tempfile, json; d = tempfile.mkdtemp(); json.dump(dict(total=1, clips=[], words=[]), open(d + '/timeline.json', 'w')); os.environ['R_REEL'] = d; os.environ['R_QUALITY'] = 'final'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import *
S = Set('T'); lathe(S, 'fl', [(.001, 0), (40, 0)], simple('fl', hexc('1b2444'), .5)); lathe(S, 'bg', [(16, -1), (16, 30)], simple('bg', hexc('1c2648'), .8, self_=.5))
for x, a in ((-2.15, 0), (0, 90), (2.15, 180)): q = Rig(S, who, (M,)); q.at((x, 0, 0), a); q.pose(M)
three(S, 900, (0, 0, 2)); w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.05, .07, .16, 1)
look((0, -15, 2.6), (0, 0, 1.85), 50); cam.sensor_fit = 'HORIZONTAL'; cam.lens = 74; r, c = settings(int(os.environ.get('R_THREADS', 2)), 12, 960, 600); r.filepath = os.path.abspath(OUT); bpy.ops.render.render(write_still=True)
