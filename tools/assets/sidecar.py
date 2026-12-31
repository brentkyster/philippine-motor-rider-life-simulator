# Philippine tricycle sidecar: tube frame, painted sheet metal, bent canopy. Photo materials from ambientCG (CC0).
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0]); from common import *
TEX = SRC + '/../tex/'; reset(); objs = []
def pm(name, img=None, tint=(1, 1, 1), rough=.4, metal=0., sc=1.):
    m = flat(name, tint, rough, metal); t = m.node_tree
    if img:
        import glob; f = glob.glob(TEX + img + '_1K*_Color.jpg')[0]; i = t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(f); i.projection = 'BOX'; i.projection_blend = .2; g = t.nodes.new('ShaderNodeTexCoord'); k = t.nodes.new('ShaderNodeMapping'); k.inputs['Scale'].default_value = (sc,) * 3; t.links.new(g.outputs['Object'], k.inputs[0]); t.links.new(k.outputs[0], i.inputs[0]); x = t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; t.links.new(i.outputs[0], x.inputs[6]); x.inputs[7].default_value = (*tint, 1); t.links.new(x.outputs[2], pbsdf(m).inputs['Base Color'])
    return m
paint = pm('paint', 'PaintedMetal010', (1, 1, 1), .3, 0, .55); steel = pm('steel', 'Metal038', (.9, .9, .92), .3, .9, 2); dark = pm('dark', None, (.02, .02, .022), .6); vinyl = pm('vinyl', None, (.03, .012, .012), .5); rub = pm('rub', None, (.015, .015, .016), .85); canvas = pm('canvas', None, (.03, .035, .045), .7); glass = pm('glass', None, (.05, .07, .08), .08); red = pm('red', None, (.5, .01, .01), .2); amber = pm('amber', None, (.8, .25, .02), .2); mat_ = pm('mat', 'Rust004', (.4, .4, .4), .8, .2, 1)
def add(o, m, bev=0):
    o.data.materials.clear(); o.data.materials.append(m)
    if bev: b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = 2; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='b')
    objs.append(o); return o
def box(c, s, m, bev=.01, r=(0, 0, 0)): bpy.ops.mesh.primitive_cube_add(size=1, location=c, rotation=r); o = bpy.context.object; o.scale = s; bpy.ops.object.transform_apply(location=False, rotation=False); return add(o, m, bev)
def tube(pts, r, m):
    cu = bpy.data.curves.new('c', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 2; s = cu.splines.new('POLY'); s.points.add(len(pts) - 1)
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    o = bpy.data.objects.new('t', cu); bpy.context.collection.objects.link(o); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.convert(target='MESH'); return add(bpy.context.object, m)
def shell(prof, y0, y1, th, m):  # extrude an x-z profile along y
    v = [(x, y0, z) for x, z in prof] + [(x, y1, z) for x, z in prof]; n = len(prof); me = bpy.data.meshes.new('s'); me.from_pydata(v, [], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]); o = bpy.data.objects.new('s', me); bpy.context.collection.objects.link(o); bpy.context.view_layer.objects.active = o; k = o.modifiers.new('t', 'SOLIDIFY'); k.thickness = th; bpy.ops.object.modifier_apply(modifier='t'); return add(o, m)
X0, X1 = -.36, -1.22  # rides on the rider's right (game -x)
# lower tub with a bulged nose
for y, s in ((-.62, 1),): pass
def side(x, m):
    pr = [(-.78, .34), (-.86, .52), (-.8, .74), (-.62, .84), (.42, .84), (.62, .78), (.66, .34)]; v = [(x, y, z) for y, z in pr]; me = bpy.data.meshes.new('s'); me.from_pydata(v, [], [tuple(range(len(pr)))]); o = bpy.data.objects.new('s', me); bpy.context.collection.objects.link(o); bpy.context.view_layer.objects.active = o; k = o.modifiers.new('t', 'SOLIDIFY'); k.thickness = .02; bpy.ops.object.modifier_apply(modifier='t'); return add(o, m)
side(X1, paint); 
nose = [(.34, -.78), (.52, -.86), (.74, -.8), (.84, -.62)]
v = [(x, y, z) for x in (X1, X0) for z, y in nose]; me = bpy.data.meshes.new('n'); me.from_pydata(v, [], [(i, i + 1, 5 + i, 4 + i) for i in range(3)]); o = bpy.data.objects.new('n', me); bpy.context.collection.objects.link(o); add(o, paint)
box(((X0 + X1) / 2, .66, .6), (X0 - X1, .02, .5), paint); box(((X0 + X1) / 2, -.08, .34), (X0 - X1, 1.5, .03), mat_); box(((X0 + X1) / 2, .32, .56), (X0 - X1 - .06, .46, .16), vinyl, .04); box(((X0 + X1) / 2, .57, .86), (X0 - X1 - .06, .12, .5), vinyl, .04, (-.12, 0, 0)); box(((X0 + X1) / 2, -.45, .47), (X0 - X1 - .1, .2, .1), vinyl, .03)
# canopy covers driver and passengers
roof = [(-1.32, 1.52), (-1.3, 1.62), (-1.2, 1.7), (-.8, 1.76), (-.1, 1.78), (.28, 1.75), (.36, 1.68), (.38, 1.6)]; shell(roof, -.82, .82, .025, paint); shell([(x * .985, z - .035) for x, z in roof], -.8, .8, .01, canvas); box((-.8, -.86, 1.64), (.98, .03, .17), paint, .01, (.2, 0, 0)); box((-.8, -.88, 1.64), (.86, .012, .11), canvas, 0, (.2, 0, 0))
for x in (X1, X0): tube([(x, -.66, .8), (x, -.8, 1.25), (x, -.8, 1.7)], .014, steel); tube([(x, .64, .5), (x, .7, 1.2), (x, .72, 1.72)], .014, steel)
tube([(X1, -.72, 1.0), (X1, .66, 1.0)], .012, steel); tube([(X1 - .03, -.5, .9), (X1 - .03, .5, .9)], .012, steel); box(((X0 + X1) / 2, -.745, 1.2), (X0 - X1 - .06, .008, .56), glass, 0, (.17, 0, 0))
for y in (-.3, .5): tube([(X0, y, .42), (-.05, y, .42)], .018, dark)
tube([(X1 - .05, -.86, .4), (X1 - .05, -.93, .5), (X0 + .02, -.93, .5), (X0 + .02, -.86, .4)], .02, steel)
bpy.ops.mesh.primitive_torus_add(major_radius=.215, minor_radius=.05, major_segments=22, minor_segments=8, location=(X1 - .12, .12, .265), rotation=(0, math.pi / 2, 0)); add(bpy.context.object, rub); bpy.ops.mesh.primitive_cylinder_add(radius=.18, depth=.06, vertices=20, location=(X1 - .12, .12, .265), rotation=(0, math.pi / 2, 0)); add(bpy.context.object, steel, .01)
shell([(X1 - .2, .5), (X1 - .19, .56), (X1 - .02, .57)], -.2, .44, .012, paint)
for x in (X1 + .1, X0 - .1): bpy.ops.mesh.primitive_uv_sphere_add(radius=.055, segments=12, ring_count=8, location=(x, -.85, .62)); add(bpy.context.object, glass if 0 else steel); box((x, .675, .7), (.09, .015, .06), red, .01); box((x, -.84, .5), (.06, .02, .035), amber, .005)
o = join(objs); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); smooth(o, 40)
while o.data.uv_layers: o.data.uv_layers.remove(o.data.uv_layers[0])
uvs(o); S = 512; c = bake(o, 'col', S)[..., :3]; r = bake(o, 'rough', S)[..., 0]; me = bake(o, 'metal', S)[..., 0]; bpy.context.scene.world.light_settings.distance = .6; ao = bake(o, 'AO', S, 24)[..., 0]; m = bake(o, 'mask', S, rx='^paint')[..., 0]; cs = srgb(c); m = m * np.clip((cs.min(-1) - .45) / .2, 0, 1)
save('sidecar', cs * (.4 + .6 * np.clip(ao, 0, 1))[..., None], q=84); save('sidecar_m', np.dstack([m, r, me])[::2, ::2], q=80); write('sidecar', {'body': mesh_arrays(o)}, {'ds': 1})
