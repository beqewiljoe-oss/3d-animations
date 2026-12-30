"""Character materials (vertex colour + roughness, sheen, coat)."""
import bpy
MAT = {}


def mat(kind):
    if kind in MAT: return MAT[kind]
    m = bpy.data.materials.new(kind); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Col'
    nt.links.new(a.outputs['Color'], b.inputs['Base Color'])
    P = dict(skin=(.48, 0, 0), teeth=(.18, 0, .3), eye=(.05, 0, 1), hair=(.50, 0, .04), cloth=(.88, .45, 0), silk=(.45, .3, 0), denim=(.80, .25, 0), canvas=(.75, .2, 0), plastic=(.28, 0, .3), metal=(.25, 0, 0), rubber=(.45, 0, .1), leather=(.32, 0, .25), glint=(.3, 0, 0))[kind]
    b.inputs['Roughness'].default_value = P[0]; b.inputs['Sheen Weight'].default_value = P[1]; b.inputs['Coat Weight'].default_value = P[2]; b.inputs['Coat Roughness'].default_value = .06
    if kind == 'skin':
        b.inputs['Subsurface Weight'].default_value = .22; b.inputs['Subsurface Radius'].default_value = (1, .35, .18); b.inputs['Subsurface Scale'].default_value = .06
    if kind == 'metal': b.inputs['Metallic'].default_value = 1
    if kind == 'glint': b.inputs['Emission Color'].default_value = (1, 1, 1, 1); b.inputs['Emission Strength'].default_value = 1.3
    if kind in ('cloth', 'denim', 'canvas'):
        n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 55 if kind != 'canvas' else 90; n.inputs['Detail'].default_value = 3
        g = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(g.outputs['Object'], n.inputs['Vector'])
        u = nt.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value = .22; u.inputs['Distance'].default_value = .012; nt.links.new(n.outputs['Fac'], u.inputs['Height']); nt.links.new(u.outputs['Normal'], b.inputs['Normal'])
    MAT[kind] = m; return m
