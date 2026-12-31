import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0]); from common import *
V3 = lambda *a: np.array(a, 'f8')
# uid, yaw, tris, texture, top z-range, colour rules
P = {
 'rider': ('866f9140', 0, 6000, 1024, dict(top='brown', waist=.86, band=1, hair=1)),
 'guy': ('793953c6', 0, 3400, 768, dict(top='any', waist=.95, hair=.6)),
 'big': ('156163af', 0, 3400, 768, dict(top='dark', waist=.9, hair=1)),
 'lady': ('53e877e1', 0, 3400, 768, dict(top='any', waist=.9, hair=1)),
 'ate': ('c9d2cc4b', 0, 3400, 768, dict(top='teal', waist=.8, hair=1, bare=1)),
 'dalaga': ('ef634412', 180, 3400, 768, dict(top='any', waist=1.09, hair=1, bare=1)),
}
BONES = ['hips', 'spine', 'chest', 'neck', 'head', 'uL', 'lL', 'hL', 'uR', 'lR', 'hR', 'tL', 'kL', 'fL', 'tR', 'kR', 'fR']; PAR = dict(hips=None, spine='hips', chest='spine', neck='chest', head='neck', uL='chest', lL='uL', hL='lL', uR='chest', lR='uR', hR='lR', tL='hips', kL='tL', fL='kL', tR='hips', kR='tR', fR='kR')
# game (z forward, y up) contact points of every bike: hip, grips, foot
RIDE = { 'alon': dict(hip=(-.2, .87), grip=(.2, 1.02, .31), foot=(.02, .33, .19)), 'klik': dict(hip=(-.3, .93), grip=(.22, 1.09, .29), foot=(.12, .45, .13)), 'munti': dict(hip=(-.2, .80), grip=(.17, 1.09, .33), foot=(.14, .28, .13)), 'bilis': dict(hip=(-.27, .88), grip=(.28, 1.06, .3), foot=(-.17, .47, .21)), 'ekuryente': dict(hip=(-.32, .92), grip=(.3, 1.1, .33), foot=(-.1, .48, .21)), 'maxi': dict(hip=(-.24, .91), grip=(.22, .99, .29), foot=(.13, .39, .13)) }
def swing(a, b):
    a = a / np.linalg.norm(a); b = b / np.linalg.norm(b); v = np.cross(a, b); c = a @ b
    if c < -.9999: return np.diag([-1., 1, -1])
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)
def rx(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def rz(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def ik(a, t, l1, l2, pole):
    d = t - a; L = min(np.linalg.norm(d), (l1 + l2) * .995); u = d / np.linalg.norm(d); x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(0, l1 * l1 - x * x)); p = pole - u * (pole @ u); p /= np.linalg.norm(p); return a + u * x + p * h, a + u * L
class Rig:
    def __init__(s, J, T): s.J, s.T = J, T; s.L = lambda a, b: np.linalg.norm(J[b] - J[a])
    # R: global rotation per bone; hp: hip position
    def mats(s, R, hp):
        P_ = {}; out = []; C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], 'f8')
        for b in BONES:
            p = PAR[b]; P_[b] = hp if p is None else P_[p] + R[p] @ (s.J[b] - s.J[p]); t = P_[b] - R[b] @ s.J[b]; out.append(np.concatenate([C @ R[b] @ C.T, (C @ t)[:, None]], 1))
        s.P = P_; return np.array(out)
    def ride(s, hip, grip, foot, lean=None, down=False, back=False, roll=0):
        J = s.J; H = V3(0, -hip[0], hip[1]); G = {k: V3(sg * grip[2], -grip[0] + (0 if back else .085), grip[1] + (0 if back else .035)) for k, sg in (('L', 1), ('R', -1))}; F = {k: V3(sg * foot[2], -foot[0], foot[1]) for k, sg in (('L', 1), ('R', -1))}
        if down: F['L'] = V3(.33, -hip[0] - .16, .085)
        la = s.L('uL', 'lL') + s.L('lL', 'hL'); a = math.radians(4 if lean is None else lean)
        while True:
            R = {}; R['hips'] = rx(a * .3); R['spine'] = rx(a * .7); R['chest'] = rx(a); R['neck'] = rx(a * .6); R['head'] = rx(math.radians(4)); s.pose_rest(R); s.mats(R, H)
            if np.linalg.norm(s.P['uL'] - G['L']) < la * (.9 if not back else .97) or a > .7: break
            a += .03
        R0 = R['chest']
        for k, sg in (('L', 1), ('R', -1)):
            sh = s.P['u' + k]; e, w = ik(sh, G[k], s.L('u' + k, 'l' + k), s.L('l' + k, 'h' + k), V3(sg * .55, .35, -.8)); R['u' + k] = swing(J['l' + k] - J['u' + k], e - sh); R['l' + k] = swing(J['h' + k] - J['l' + k], w - e); R['h' + k] = swing(s.T['h' + k] - J['h' + k], V3(-sg * .12, -.88, -.42) if not back else V3(-sg * .5, -1, -.1))
            if not back: R['m' + k] = swing(s.T['h' + k] - J['h' + k], V3(-sg * .05, .25, -.97))  # fingers close over the grip
            th = s.P['t' + k]; n, w = ik(th, F[k], s.L('t' + k, 'k' + k), s.L('k' + k, 'f' + k), V3(sg * (.55 if back else .22), -1, .5)); R['t' + k] = swing(J['k' + k] - J['t' + k], n - th); R['k' + k] = swing(J['f' + k] - J['k' + k], w - n); R['f' + k] = swing(s.T['f' + k] - J['f' + k], V3(sg * .12, -1, -.28))
        return s.mats(R, H)
    def pose_rest(s, R):
        for b in BONES: R.setdefault(b, np.eye(3))
    def mocap(s, f, hail=0, text=0, k=1):
        J = s.J; g = {a: V3(*v) for a, v in f.items()}; R = {}; up = V3(0, 0, 1); sp = g['chest'] - g['hips']; q = s.L('hips', 'tL'); R['hips'] = rz(math.atan2(-(g['tL'] - g['tR'])[1] * -1, (g['tL'] - g['tR'])[0])); yaw = math.atan2((g['uL'] - g['uR'])[1], (g['uL'] - g['uR'])[0]); R['spine'] = rz(yaw * .5); R['chest'] = rz(yaw); R['neck'] = rz(yaw * .4); R['head'] = np.eye(3) if not text else rx(.42)
        for a in 'LR':
            sg = 1 if a == 'L' else -1; u = g['l' + a] - g['u' + a]; l = g['h' + a] - g['l' + a]; u = u * [.75, 1, 1]; h = l
            if hail and a == 'R': u, l, h = V3(-.75, -.25, .5 + .1 * hail), V3(-.12 - .18 * hail, -.1, 1), V3(-.1 - .3 * hail, -.1, 1)
            if text and a == 'R': u, l, h = V3(-.12, -.32, -1), V3(.32, -.85, .45), V3(.3, -.8, .3)
            R['u' + a] = swing(J['l' + a] - J['u' + a], u); R['l' + a] = swing(J['h' + a] - J['l' + a], l); R['h' + a] = swing(s.T['h' + a] - J['h' + a], h)
            t = g['k' + a] - g['t' + a]; c = g['f' + a] - g['k' + a]; ft = g['t' + a + 'oe'] - g['f' + a]; t = t * [.6, 1, 1]; R['t' + a] = swing(J['k' + a] - J['t' + a], t); R['k' + a] = swing(J['f' + a] - J['k' + a], c); R['f' + a] = swing(s.T['f' + a] - J['f' + a], ft)
        s.pose_rest(R); m = s.mats(R, J['hips'].copy()); low = min(s.P['fL'][2] + min(0, (R['fL'] @ (s.T['fL'] - J['fL']))[2]), s.P['fR'][2] + min(0, (R['fR'] @ (s.T['fR'] - J['fR']))[2])); rest = min(J['fL'][2], s.T['fL'][2]); return s.mats(R, J['hips'] + V3(0, 0, rest - low))
def landmarks(o):
    a = verts(o); xm = np.abs(a[:, 0]).max(); arm = a[np.abs(a[:, 0]) > xm - .25]; az, ay = np.median(arm[:, 2]), np.median(arm[:, 1]); J = {}; T = {}
    mid = lambda z, w=.06, s=None: (lambda q: (np.percentile(q, 4, 0) + np.percentile(q, 96, 0)) / 2)(a[(np.abs(a[:, 2] - z) < w) & ((a[:, 0] * s > .02) & (a[:, 0] * s < .3) if s else (np.abs(a[:, 0]) < .2))])
    ty = mid(1.1)[1]; J['hips'] = V3(0, ty + .01, .94); J['spine'] = V3(0, ty + .02, 1.04); J['chest'] = V3(0, ty + .02, 1.2); J['neck'] = V3(0, ty + .02, 1.42); J['head'] = V3(0, ty, 1.5)
    for k, s in (('L', 1), ('R', -1)):
        J['u' + k] = V3(s * .165, ty + .01, az + .012); w = xm - .175; J['h' + k] = V3(s * w, ay, az); J['l' + k] = (J['u' + k] + J['h' + k]) / 2 + [0, .008, 0]; T['h' + k] = V3(s * xm, ay, az)
        c = mid(.5, .04, s); J['t' + k] = V3(s * .085, ty + .01, .91); J['k' + k] = V3(c[0], c[1], .49); c = mid(.12, .03, s); J['f' + k] = V3(c[0], c[1], .085); f = a[(a[:, 2] < .05) & (a[:, 0] * s > 0)]; T['f' + k] = V3(np.median(f[:, 0]), f[:, 1].min(), .03)
    return J, T
def weights(o, J, T):
    b = o.copy(); b.data = o.data.copy(); bpy.context.collection.objects.link(b); bpy.ops.object.select_all(action='DESELECT'); b.select_set(True); bpy.context.view_layer.objects.active = b; m = b.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = .018; bpy.ops.object.modifier_apply(modifier='r')
    A = bpy.data.armatures.new('A'); ao = bpy.data.objects.new('A', A); bpy.context.collection.objects.link(ao); bpy.context.view_layer.objects.active = ao; bpy.ops.object.mode_set(mode='EDIT'); tail = dict(hips=J['spine'], spine=J['chest'], chest=J['neck'], neck=J['head'], head=V3(0, J['head'][1], 1.7), uL=J['lL'], lL=J['hL'], hL=T['hL'], uR=J['lR'], lR=J['hR'], hR=T['hR'], tL=J['kL'], kL=J['fL'], fL=T['fL'], tR=J['kR'], kR=J['fR'], fR=T['fR'])
    for n in BONES: e = A.edit_bones.new(n); e.head = J[n]; e.tail = tail[n]; e.parent = A.edit_bones[PAR[n]] if PAR[n] else None
    bpy.ops.object.mode_set(mode='OBJECT'); bpy.ops.object.select_all(action='DESELECT'); b.select_set(True); ao.select_set(True); bpy.context.view_layer.objects.active = ao; bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    gi = {g.index: BONES.index(g.name) for g in b.vertex_groups}; W = np.zeros((len(b.data.vertices), 17))
    for v in b.data.vertices:
        for g in v.groups: W[v.index, gi[g.group]] = g.weight
    print('  unweighted', int((W.sum(1) < .01).sum()), 'of', len(W)); from mathutils.kdtree import KDTree; ok = np.where(W.sum(1) > .01)[0]; t = KDTree(len(ok))
    for i in ok: t.insert(b.data.vertices[i].co, int(i))
    t.balance(); X = verts(o); R = np.zeros((len(X), 17))
    for i, x in enumerate(X):
        for co, j, d in t.find_n(x, 4): R[i] += W[j] / W[j].sum() / (d + .004)
    hz = X[:, 2] > 1.5; R[hz] = 0; R[hz, 4] = 1; bpy.data.objects.remove(b); return R / R.sum(1, keepdims=True)
def top3(R):
    j = np.argsort(-R, 1)[:, :4]; w = np.take_along_axis(R, j, 1); w = np.round(w / w.sum(1, keepdims=True) * 255); w[:, 0] += 255 - w.sum(1); return j, w
def paint(n, o, S, opt):
    c = srgb(bake(o, 'col', S)[..., :3]); al = bake(o, 'alpha', S)[..., 0]; pos = bake(o, 'pos', S)[..., :3]; bpy.context.scene.world.light_settings.distance = .12; ao = bake(o, 'AO', S, 20)[..., 0]; x, y, z = np.abs(pos[..., 0]), pos[..., 1], pos[..., 2]
    mx, mn = c.max(-1), c.min(-1); s = (mx - mn) / np.maximum(mx, 1e-3); r, g, b = c[..., 0], c[..., 1], c[..., 2]; xm = x.max(); skinc = (r > g) & (g >= b * .92) & (s > .16) & (s < .78) & (mx > .28)
    reg = (z > 1.43) | (x > xm - .24) | ((x > .2) & (z > 1.2) if opt.get('bare') else False) | (z < .2) | ((z > 1.3) & (x < .1) & (y < 0)); skin = skinc & reg & (z > .03)
    if n == 'ate': skin |= skinc & (z > 1.24)
    if n == 'rider': skin &= ~((x > .3) & (x < xm - .19)) 
    xh = .13 if n in ('rider', 'guy', 'big') else .155; head = (z > 1.4) & (x < xh); hair = head & ~skin & (mx < .62) & (s > .1 if n != 'dalaga' else True) & ((z > 1.56) | ((y > -.02) & (z > (1.47 if n in ('rider', 'guy', 'big', 'dalaga') else 1.4))) | (n in ('lady', 'ate')) | ((n == 'dalaga') & (z > 1.46)))
    if n == 'rider': hair |= (z > 1.615) | ((z > 1.5) & (y > .0) & (r - b > .12)); skin &= ~hair
    if skin.any(): med = np.median(c[skin], 0); tgt = V3(.70, .50, .375) if n not in ('lady', 'dalaga') else V3(.78, .585, .45); k = (tgt / med); f = np.clip(c * k, 0, 1); c = np.where(skin[..., None], f, c)
    l = c.mean(-1); hc = np.stack([l * .30 + .015, l * .25 + .012, l * .22 + .012], -1); c = np.where(hair[..., None], hc * 1.0, c)
    top = (z > opt['waist']) & (z < 1.47) & (x < xm - .17) & ~skin & ~hair
    if opt['top'] == 'brown': top &= (r > b * 1.35) & (r > .2)
    if opt['top'] == 'dark': top &= mx < .5
    if opt['top'] == 'teal': top &= (b > r * 1.05)
    pants = (z < opt['waist'] + .02) & (z > .12) & (x < .4) & ~skin & ~top; w = np.zeros_like(c); rough = np.full(z.shape, .82); rough[skin] = .5; rough[hair] = .42; rough[top] = .74
    for m in (top, pants):
        if m.any(): l = c.max(-1); q = np.median(l[m]); v = np.clip(.62 + (l - q) / max(q, .12) * .55, .12, 1) if q > .12 else np.clip(.6 + (l - q) * 1.6, .2, 1); c = np.where(m[..., None], v[..., None], c)
    T1, T2 = top.astype('f'), pants.astype('f')
    if opt.get('band'):  # stitched reflective tape, like real rider jackets
        bd = top & (((z > 1.085) & (z < 1.125) & (x < .3)) | ((x > .42) & (x < .455))); c[bd] = (.86, .88, .86); T1[bd] = 0; rough[bd] = .22
    f_ = np.where(z > 1.46, .15, .5); c = c * (1 - f_ + f_ * np.clip(ao, 0, 1))[..., None]; print('  masks', *[round(float(m.mean()), 3) for m in (skin, hair, top, pants)]); a = save(n, c, al if (al < .5).any() else None, q=84); b_ = save(n + '_m', np.dstack([T1, rough, T2])[::2, ::2], q=80); print('  tex', a // 1024, b_ // 1024)
def helmets(yoff):
    for n, uid, yaw, nt, rx_, w in (('helmet', '6c4c2330', 0, 2600, r'shell|black|body|helmet|001|paint', .285), ('halfface', 'a4d4ef2f', 0, 1500, None, .28)):
        reset(); o = load(uid); print(n, tris(o), [m.name for m in o.data.materials]); 
        if n == 'helmet': glassy(o, 'visor|glass|screen')
        place(o, yaw); a = verts(o); k = w / (a[:, 0].max() - a[:, 0].min()); a *= k; a[:, 2] += 1.735 - a[:, 2].max() + .015; setv(o, a); weld(o, 1e-4); hidden(o, 30); decimate(o, nt); smooth(o, 50); uvs(o); S = 512; c = srgb(bake(o, 'col', S)[..., :3]); r = bake(o, 'rough', S)[..., 0]; me = bake(o, 'metal', S)[..., 0]; pos = bake(o, 'pos', S)[..., :3]
        if n == 'helmet': m = ((pos[..., 2] > 1.46) & (c.max(-1) < .5) & ~((pos[..., 1] < -.03) & (pos[..., 2] < 1.665))) * 1.0; c = np.where(m[..., None] > .5, .8, c); r = np.where(m > .5, .16, r)
        else: s = (c.max(-1) - c.min(-1)) / np.maximum(c.max(-1), .01); m = np.clip((s - .35) / .2, 0, 1) * (c[..., 0] > c[..., 1] * 1.6); c = c * (1 - m[..., None]) + np.clip(c.max(-1) * 2, 0, 1)[..., None] * m[..., None]
        save(n, c, q=84); save(n + '_m', np.dstack([m, r, me * (1 - m)]), q=74); A = mesh_arrays(o); A['j'] = np.tile([4, 0, 0, 0], (len(A['p']), 1)); A['w'] = np.tile([255, 0, 0, 0], (len(A['p']), 1)); write(n, {'body': A}, {}); a = verts(o); print('  box', a.min(0).round(2), a.max(0).round(2))
def go(n):
    uid, yaw, nt, S, opt = P[n]; reset(); o = load(uid); place(o, yaw, height=1.7); a = verts(o); h = a[a[:, 2] > 1.52]; 
    if n in ('ate', 'lady', 'dalaga'): h = h[h[:, 1] < 0] if 0 else h
    a[:, 1] -= (h[:, 1].min() + .085); a[:, 0] -= np.median(a[a[:, 2] < .1][:, 0]) * 0; setv(o, a); weld(o, 1e-4); decimate(o, nt); smooth(o, 65); uvs(o); J, T = landmarks(o); R = weights(o, J, T); paint(n, o, S, opt); j, w = top3(R); A = mesh_arrays(o); A['j'] = j[A['src']]; A['w'] = w[A['src']]
    G = Rig(J, T); mc = json.load(open(f'{OUT}/mocap.json')); rows, clip = [], {}
    def add(k, L): clip[k] = [len(rows), len(L)]; rows.extend(L)
    add('walk', [G.mocap(f) for f in mc['man_walk_in_place']]); idle = mc['man_idle']; add('idle', [G.mocap(f) for f in idle]); add('hail', [G.mocap(idle[0], hail=q) for q in (0, .5, 1, .5)]); add('text', [G.mocap(idle[i], text=1) for i in (0, 4)]); add('sit', [G.ride((0, .54), (.22, .62, .14), (.4, .085, .13), lean=2)])
    for b, q in RIDE.items():
        hp, ft = q['hip'], q['foot']; add(b, [G.ride(hp, q['grip'], ft)]); add(b + '_stop', [G.ride(hp, q['grip'], ft, down=True)]); add(b + '_back', [G.ride((hp[0] - .36, hp[1] + .05), (hp[0] - .05, hp[1] + .12, .17), (hp[0] - .2, .40, .22), back=True)])
    write(n, {'body': A}, {'ds': 1, 'anim': {'clips': clip, 'rows': len(rows), 'bones': 17}, 'mats': np.array(rows)}); print('  J', {k: [round(float(x), 2) for x in v] for k, v in J.items() if k in ('uL', 'hL', 'tL', 'kL', 'fL', 'head')})
if __name__ == '__main__': helmets(0) if sys.argv[1] == 'helmets' else go(sys.argv[1])
