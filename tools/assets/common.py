# Turns downloaded CC-BY / CC0 models into compact game meshes with one baked photo texture each.
import logging; logging.disable(50)
import bpy, bmesh, numpy as np, math, os, re, json
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
SRC = os.environ.get('SRC'); OUT = os.environ.get('OUT')
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = 1; s.cycles.use_denoising = False; s.view_settings.view_transform = 'Raw'; s.render.bake.margin = 6
    w = bpy.data.worlds.new('w'); s.world = w
def load(uid, drop=None, keep=None):
    b = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{SRC}/{uid}.glb'); new = [o for o in bpy.data.objects if o not in b]; bpy.context.view_layer.update(); ms = []
    for o in new:
        if o.type == 'MESH':
            n = o.name + ' ' + ' '.join(m.name for m in o.data.materials if m)
            if (drop and re.search(drop, n, re.I)) or (keep and not re.search(keep, n, re.I)): bpy.data.objects.remove(o); continue
            ms.append(o)
    for o in ms:
        dg = bpy.context.evaluated_depsgraph_get(); m = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); m.transform(o.matrix_world); mods = o.modifiers; mods.clear(); o.parent = None; o.matrix_world = Matrix(); o.data = m; o.vertex_groups.clear()
        if not m.uv_layers: m.uv_layers.new(name='UVMap')
        for i, u in enumerate(m.uv_layers): u.name = 'UVMap' if i == 0 else f'x{i}'
        while len(m.uv_layers) > 1: m.uv_layers.remove(m.uv_layers[-1])
        for a in [a.name for a in m.color_attributes]: m.color_attributes.remove(m.color_attributes[a])
    for o in new:
        try:
            if o not in ms: bpy.data.objects.remove(o)
        except ReferenceError: pass
    return join(ms)
def join(ms):
    bpy.ops.object.select_all(action='DESELECT')
    for o in ms: o.select_set(True)
    bpy.context.view_layer.objects.active = ms[0]
    if len(ms) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    for m in o.data.materials:  # unlit photoscans: turn them into ordinary surfaces
        if m and m.use_nodes and not pbsdf(m):
            t = m.node_tree; im = next((n for n in t.nodes if n.type == 'TEX_IMAGE'), None); b = t.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value = .6; out = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL')
            if im: t.links.new(im.outputs['Color'], b.inputs['Base Color'])
            t.links.new(b.outputs[0], out.inputs['Surface'])
        elif m and m.use_nodes:
            t = m.node_tree; b = pbsdf(m); e = b.inputs['Emission Color']
            if e.links and not b.inputs['Base Color'].links: t.links.new(e.links[0].from_socket, b.inputs['Base Color'])
    if o.data.has_custom_normals: bpy.ops.mesh.customdata_custom_splitnormals_clear()
    return o
def verts(o): a = np.empty(len(o.data.vertices) * 3, 'f'); o.data.vertices.foreach_get('co', a); return a.reshape(-1, 3)
def setv(o, a): o.data.vertices.foreach_set('co', a.astype('f').ravel()); o.data.update()
# after this: x = right side of the game's x axis, -y = forward, z = up, metres, standing on z = 0
def place(o, yaw=0, length=None, height=None, tilt=0):
    a = verts(o) @ np.array(Matrix.Rotation(math.radians(yaw), 3, 'Z').transposed()); a = a @ np.array(Matrix.Rotation(math.radians(tilt), 3, 'X').transposed())
    lo, hi = a.min(0), a.max(0); k = length / (hi[1] - lo[1]) if length else height / (hi[2] - lo[2]) if height else 1; a = (a - [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]]) * k; setv(o, a); return o
def crop(o, f):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[x for x in bm.faces if not f(x.calc_center_median(), x)], context='FACES'); bm.to_mesh(o.data); bm.free(); return o
def weld(o, d=1e-4):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=d); bm.to_mesh(o.data); bm.free(); return o
def hidden(o, n=22):  # throw away everything no one can ever see from outside
    bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update(); t = BVHTree.FromBMesh(bm); D = []
    for i in range(n): z = 1 - 2 * (i + .5) / n; r = math.sqrt(1 - z * z); f = i * 2.39996; D.append(Vector((r * math.cos(f), r * math.sin(f), z)))
    D = [d for d in D if d.z > -.35]; bad = []
    for f in bm.faces:
        c = f.calc_center_median(); s = 0
        for d in D:
            q = f.normal * (.004 if d.dot(f.normal) > 0 else -.004)
            if t.ray_cast(c + q, d)[0] is None: s = 1; break
        if not s: bad.append(f)
    bmesh.ops.delete(bm, geom=bad, context='FACES'); print('  hidden', len(bad), 'of', len(o.data.polygons)); bm.to_mesh(o.data); bm.free(); return o
def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
def decimate(o, n):
    t = tris(o)
    if t > n:
        bpy.context.view_layer.objects.active = o; m = o.modifiers.new('d', 'DECIMATE'); m.ratio = n / t; m.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier='d')
    print('  tris', t, '->', tris(o)); return o
def smooth(o, a=38): bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(a)); return o
def pbsdf(m): return next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None) if m and m.use_nodes else None
def flat(name, col, rough=.5, metal=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = pbsdf(m); b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; return m
def glassy(o, extra=None, col=(.012, .016, .02)):
    for m in o.data.materials:
        b = pbsdf(m)
        if not b: continue
        a = b.inputs['Alpha']; tr = (not a.links and a.default_value < .9) or b.inputs['Transmission Weight'].default_value > .3 or re.search(extra or r'glass|window|vidro|kaca', m.name, re.I)
        if tr:
            for k in ('Base Color', 'Alpha', 'Roughness', 'Metallic'):
                for l in list(b.inputs[k].links): m.node_tree.links.remove(l)
            b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = .06; b.inputs['Metallic'].default_value = .0; a.default_value = 1; b.inputs['Transmission Weight'].default_value = 0
def uvs(o, margin=.004, angle=62):
    m = o.data; m.uv_layers.new(name='B'); m.uv_layers.active = m.uv_layers['B']; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(angle), island_margin=margin, area_weight=.3, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
# returns float array h,w,4 (raw values as stored: colour is linear here)
def bake(o, kind, size, samples=1, rx=None):
    img = bpy.data.images.new('b', size, size, float_buffer=True, alpha=True); img.colorspace_settings.name = 'Non-Color'; undo = []; s = bpy.context.scene; s.cycles.samples = samples
    o.data.uv_layers.active = o.data.uv_layers['B']; src = o.data.uv_layers.get('UVMap')
    if src: src.active_render = True
    for m in {m for m in o.data.materials if m}:
        t = m.node_tree; m.use_nodes = True; im = t.nodes.new('ShaderNodeTexImage'); im.image = img; t.nodes.active = im; made = [im]; out = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL'); old = out.inputs['Surface'].links[0].from_socket if out.inputs['Surface'].links else None
        if kind != 'AO':
            e = t.nodes.new('ShaderNodeEmission'); made.append(e); b = pbsdf(m)
            if kind == 'pos': g = t.nodes.new('ShaderNodeNewGeometry'); made.append(g); t.links.new(g.outputs['Position'], e.inputs['Color'])
            elif kind == 'mask': v = 1 if re.search(rx, m.name, re.I) else 0; e.inputs['Color'].default_value = (v, v, v, 1)
            elif b:
                i = b.inputs[{'col': 'Base Color', 'rough': 'Roughness', 'metal': 'Metallic', 'alpha': 'Alpha'}[kind]]
                if i.links: t.links.new(i.links[0].from_socket, e.inputs['Color'])
                else: v = i.default_value; e.inputs['Color'].default_value = tuple(v) if kind == 'col' else (v, v, v, 1)
            t.links.new(e.outputs[0], out.inputs['Surface'])
        undo.append((t, made, out, old))
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.bake(type='AO' if kind == 'AO' else 'EMIT', margin=8)
    for t, made, out, old in undo:
        for n in made: t.nodes.remove(n)
        if old: t.links.new(old, out.inputs['Surface'])
    a = np.empty(size * size * 4, 'f'); img.pixels.foreach_get(a); bpy.data.images.remove(img); return a.reshape(size, size, 4)[::-1].copy()
def srgb(x): x = np.clip(x, 0, 1); return np.where(x < .0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - .055)
def lin(x): return np.where(x < .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4)
def save(name, rgb, alpha=None, q=82):
    from PIL import Image
    a = (np.clip(rgb, 0, 1) * 255 + .5).astype('u1')
    if alpha is not None: a = np.dstack([a, (np.clip(alpha, 0, 1) * 255 + .5).astype('u1')])
    Image.fromarray(a).save(f'{OUT}/{name}.webp', quality=q, method=5); return os.path.getsize(f'{OUT}/{name}.webp')
# unique (pos, normal, uv, extra) corners -> arrays in game axes (x, z, -y)
def mesh_arrays(o, faces=None, extra=None):
    m = o.data; m.calc_loop_triangles(); T = np.empty(len(m.loop_triangles) * 3, 'i4'); m.loop_triangles.foreach_get('loops', T); 
    if faces is not None: P = np.empty(len(m.loop_triangles), 'i4'); m.loop_triangles.foreach_get('polygon_index', P); T = T.reshape(-1, 3)[faces[P]].ravel()
    vi = np.empty(len(m.loops), 'i4'); m.loops.foreach_get('vertex_index', vi); N = np.empty(len(m.loops) * 3, 'f'); m.corner_normals.foreach_get('vector', N); N = N.reshape(-1, 3); U = np.empty(len(m.loops) * 2, 'f'); m.uv_layers['B'].data.foreach_get('uv', U); U = U.reshape(-1, 2); V = verts(o)
    p, n, u = V[vi[T]], N[T], U[T]; key = np.concatenate([np.round(p * 4000), np.round(n * 24), np.round(u * 4096)], 1).astype('i4'); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    g = lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1); return dict(p=g(p[first]), n=g(n[first]), u=np.stack([u[first][:, 0], 1 - u[first][:, 1]], 1), i=inv.ravel().astype('u4'), src=vi[T][first])
def write(name, parts, meta):
    os.makedirs(OUT, exist_ok=True); blob = b''; J = dict(meta, parts={})
    for k, a in parts.items():
        d = {'piv': [round(float(x), 4) for x in a.get('piv', (0, 0, 0))], 'nv': len(a['p']), 'ni': len(a['i'])}; big = len(a['p']) > 65535
        for key, arr in (('p', np.round(a['p'] * 2000).astype('<i2')), ('n', np.clip(np.round(a['n'] * 127), -127, 127).astype('i1')), ('u', np.round(np.clip(a['u'], 0, 1) * 65535).astype('<u2')), ('i', a['i'].astype('<u4' if big else '<u2')), *([('j', a['j'].astype('u1')), ('w', a['w'].astype('u1'))] if 'j' in a else [])):
            blob += b'\0' * (-len(blob) % 4); d[key] = len(blob); blob += arr.tobytes()
        J['parts'][k] = d
    if 'anim' in meta: blob += b'\0' * (-len(blob) % 4); J['anim'] = dict(meta['anim'], at=len(blob)); blob += meta['mats'].astype('<f4').tobytes(); J.pop('mats')
    open(f'{OUT}/{name}.bin', 'wb').write(blob); json.dump(J, open(f'{OUT}/{name}.json', 'w'), separators=(',', ':')); print(name, {k: v['ni'] // 3 for k, v in J['parts'].items()}, len(blob) // 1024, 'KB')
