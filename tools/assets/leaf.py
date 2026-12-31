# a mango-like leafy branch end, modelled and rendered to an alpha card: leaf.py -> game/tex/leaf.webp
import bpy, math, random, numpy as np
from mathutils import Vector, Matrix
from PIL import Image, ImageFilter
R = random.Random(4); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def mat(n, a, b, rough=.42):
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; p = t.nodes['Principled BSDF']; p.inputs['Roughness'].default_value = rough
    at = t.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'v'; mx = t.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (*a, 1); mx.inputs[7].default_value = (*b, 1); t.links.new(at.outputs['Fac'], mx.inputs[0]); t.links.new(mx.outputs[2], p.inputs['Base Color'])
    tr = t.nodes.new('ShaderNodeBsdfTranslucent'); t.links.new(mx.outputs[2], tr.inputs[0]); ad = t.nodes.new('ShaderNodeMixShader'); ad.inputs[0].default_value = .3; t.links.new(p.outputs[0], ad.inputs[1]); t.links.new(tr.outputs[0], ad.inputs[2]); t.links.new(ad.outputs[0], t.nodes['Material Output'].inputs[0]); return m
V, F, C = [], [], []
def leaf(o, d, up, L, W, tint):
    d = d.normalized(); s = d.cross(up).normalized(); n = s.cross(d); k = len(V); N = 9; droop = R.uniform(.12, .4); wav = R.uniform(0, 6)
    for i in range(N + 1):
        t = i / N; w = W * math.sin(math.pi * min(1, t * .93 + .05)) ** .8 * (1 - .25 * t); c = o + d * L * t - Vector((0, 0, 1)) * droop * L * t * t
        for j, q in enumerate((-1, -.5, 0, .5, 1)): V.append(c + s * w * q + n * (abs(q) * w * .38 + .012 * math.sin(t * 13 + wav) * abs(q))); C.append(min(1, max(0, tint + (.28 if q == 0 else 0) + R.uniform(-.05, .05))))
    for i in range(N):
        for j in range(4): a = k + i * 5 + j; F.append((a, a + 1, a + 6, a + 5))
tw = []
def twig(a, b, r):
    tw.append((a, b, r)); d = (b - a)
    for i in range(1, 11):
        p = a + d * (i / 10)
        for q in range(5): u = Vector((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-.5, 1))); leaf(p, d.normalized() * .55 + u, Vector((R.uniform(-.4, .4), R.uniform(-1.2, .1), 1)), R.uniform(.17, .27), R.uniform(.028, .042), R.uniform(0, .75) ** 1.6)
base = Vector((0, .1, -.55))
for i in range(20):
    a = i / 20 * 6.283; e = Vector((math.cos(a) * R.uniform(.35, .82), R.uniform(-.5, .5), math.sin(a) * R.uniform(.35, .8) + .02)); m = base.lerp(e, .35) + Vector((0, 0, .1)); tw.append((base, m, .013)); twig(m, e, .008)
me = bpy.data.meshes.new('l'); me.from_pydata([tuple(v) for v in V], [], F); me.attributes.new('v', 'FLOAT', 'POINT').data.foreach_set('value', C); me.shade_smooth(); o = bpy.data.objects.new('l', me); sc.collection.objects.link(o); me.materials.append(mat('leaf', (.022, .058, .012), (.13, .2, .035)))
for a, b, r in tw:
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=r, depth=(b - a).length, location=(a + b) / 2, rotation=(b - a).to_track_quat('Z', 'Y').to_euler()); bpy.context.object.data.materials.append(bpy.data.materials.get('bark') or mat('bark', (.09, .06, .04), (.09, .06, .04), .9))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.8, .9, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1.1
s = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); s.data.energy = 3.2; s.data.angle = .3; s.rotation_euler = (.7, .3, 0); sc.collection.objects.link(s)
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); c.data.type = 'ORTHO'; c.data.ortho_scale = 1.95; c.location = (0, -6, 0); c.rotation_euler = (math.pi / 2, 0, 0); sc.collection.objects.link(c); sc.camera = c
sc.render.engine = 'CYCLES'; sc.cycles.samples = 40; sc.cycles.use_denoising = False; sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = 768; sc.view_settings.view_transform = 'Standard'; sc.render.filepath = '/tmp/claude-0/s/365713776089/scratchpad/leaf.png'; bpy.ops.render.render(write_still=True)
im = Image.open(sc.render.filepath).convert('RGBA'); a = im.split()[3]; rgb = Image.new('RGB', im.size, (44, 58, 26)); rgb.paste(im.convert('RGB'), mask=a); b = rgb.copy()
for r in (3, 8): x = b.filter(ImageFilter.GaussianBlur(r)); x.paste(rgb, mask=a.point(lambda v: 255 if v > 200 else 0)); b = x
b.putalpha(a); b.resize((512, 512), Image.LANCZOS).save('/home/user/pasada/game/tex/leaf.webp', quality=88, exact=True); print('alpha', np.asarray(a).mean() / 255)
