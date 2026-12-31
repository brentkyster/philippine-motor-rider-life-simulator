import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0]); from common import *
# name: uid, yaw, length|height, tris, texture size, options
A = {
 'taxi': ('72f36689', 0, dict(length=4.2), 7000, 1024, dict(car=1, mask='^paint', drop=r'interior|bolts|wire|radiator|pedals|wiper|_int|brake|axis|logo|bulb|antenna|lock|air_l|exhaust')), 'sedan': ('72f36689', 0, dict(length=4.2), 7000, 1024, dict(car=1, mask='^paint', drop=r'interior|bolts|wire|radiator|pedals|wiper|_int|brake|axis|logo|bulb|antenna|lock|air_l|exhaust')), 'suv': ('7674a3bd', 0, dict(length=4.47), 6500, 1024, dict(car=1, mask='varnish', drop='interior|driving_wheel|brakes')),
 'l300': ('24e13a99', 0, dict(length=4.7), 2886, 1024, dict(car=1, keepall=1, ds=1)), 'multicab': ('5ed2b4a8', 180, dict(length=4.2), 5200, 1024, dict(scan=1)), 'fbvan': ('7106c7f7', 180, dict(length=5.2), 6500, 1024, dict(scan=1, ds=1)), 'jeepney': ('0b8bcde5', 0, dict(length=6.9), 9000, 1024, dict(car=1)),
 'bus': ('14fe03d7', -90, dict(length=11), 7000, 1024, dict(car=1)), 'carry': ('5c0007c0', 0, dict(length=3.4), 6500, 1024, dict(car=1, drop='Zemin|logo', mask='S_Boya', crop=lambda c, f: abs(c[0]) < .86)),
 'aircon': ('b56f9ca5', 0, dict(height=1.1), 700, 512, dict(scan=1)), 'tires': ('0df04619', 0, dict(height=1.75), 3000, 512, dict(scan=1)), 'chair': ('3f63a5ab', 0, dict(height=.82), 700, 256, dict(mask='.')), 'signa': ('1b69b527', 0, dict(height=.95), 700, 512, dict(scan=1)),
 'trash': ('cd134204', 0, dict(height=.62), 1500, 512, dict(crop=lambda c, f: c[2] > .02 or f.calc_area() < .02)), 'coco': ('26e787f2', 0, dict(height=8), 3200, 1024, dict(leaf=1, drop='rock')), 'banana': ('97a50ee6', 0, dict(height=3), 2600, 512, dict(leaf=1)), 'epole': ('eb2344a2', 0, dict(height=9.2), 1500, 512, dict()), 'lamp': ('f8b3249e', 0, dict(height=7.6), 700, 512, dict()),
 'askal': ('a89b49b3', -90, dict(height=.55), 1500, 512, dict()), 'fcart': ('c2106d6c', 0, dict(height=2.1), 6000, 1024, dict(drop='wire|cable|pole|ground|floor|plane|light')),
}
which = sys.argv[1].split(',')
for n in which:
    uid, yaw, dim, nt, size, opt = A[n]; reset(); o = load(uid, opt.get('drop'), opt.get('keep')); print(n, 'in', tris(o), [round(x, 2) for x in (verts(o).max(0) - verts(o).min(0))], [m.name for m in o.data.materials][:60])
    place(o, yaw, **dim); 
    if opt.get('car'): glassy(o); weld(o); opt.get('keepall') or hidden(o)
    if opt.get('crop'): crop(o, opt['crop'])
    if opt.get('flip'): o.data.flip_normals()
    place(o, 0, **dim); decimate(o, nt); smooth(o); uvs(o)
    c = bake(o, 'col', size); bpy.context.scene.world.light_settings.distance = .8; ao = bake(o, 'AO', size, 20)[..., 0]; r = bake(o, 'rough', size)[..., 0]; me = bake(o, 'metal', size)[..., 0]
    mk = bake(o, 'mask', size, rx=opt['mask'])[..., 0] if 'mask' in opt else np.zeros_like(r)
    if opt.get('drop0'): pass
    np.savez_compressed(f'{OUT}/{n}.npz', c=c[..., :3].astype('f2'), ao=ao.astype('f2'), r=r.astype('f2'), m=me.astype('f2'))
    k = (.35 + .65 * np.clip(ao, 0, 1))[..., None] if not opt.get('scan') else 1; al = bake(o, 'alpha', size)[..., 0] if opt.get('leaf') else None; s1 = save(n, srgb(c[..., :3] * k), al); s2 = save(n + '_m', np.dstack([mk, r, me])[::2, ::2], q=80); a = mesh_arrays(o); write(n, {'body': a}, {'ds': 1} if opt.get('ds') or opt.get('leaf') else {}); print('  tex', s1 // 1024, s2 // 1024)
