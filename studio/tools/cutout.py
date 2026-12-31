"""Still cut-outs of the cast on a transparent background, for 2D collage films:
python tools/cutout.py <out folder> <name:json> ...   json: who, a (angle), m (mouth), and any pose() argument"""
import os, sys, json, tempfile
OUT = os.path.abspath(sys.argv[1]); d = tempfile.mkdtemp(); json.dump(dict(total=1, clips=[], words=[]), open(d + '/timeline.json', 'w')); os.environ['R_REEL'] = d; os.environ['R_QUALITY'] = 'final'
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine'))
from engine import *
side = lambda q: {int(k): (tuple(v) if isinstance(v, list) else v) for k, v in q.items()} if q else None
for i, a in enumerate(sys.argv[2:]):
    n, j = a.split(':', 1); j = json.loads(j); S = Set('T%d' % i); m = j.pop('m', 'smile'); q = Rig(S, j.pop('who'), (m,), arms=True); q.at((0, 0, 0), j.pop('a', 0))
    for k in ('arms', 'hands'): j[k] = side(j.get(k))
    j['arms'] = j['arms'] or {-1: (-.44, -.12, 1.15), 1: (.44, -.12, 1.15)}
    q.pose(m, **j); three(S, 900, (0, 0, 2)); w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.5, .5, .5, 1)
    look((0, -15, 2.0), (0, 0, 1.75), 50); cam.sensor_fit = 'HORIZONTAL'; cam.lens = 118; r, c = settings(1, 24, 1000, 1000); r.film_transparent = True; r.image_settings.color_mode = 'RGBA'; r.filepath = f'{OUT}/{n}.png'; bpy.ops.render.render(write_still=True)
    for o in list(bpy.data.objects): 
        if o.type != 'CAMERA': o.hide_render = True
