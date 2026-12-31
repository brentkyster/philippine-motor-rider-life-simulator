import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0]); from common import *
# uid, yaw, length, front axle (z,y,r), rear axle, bars start (y,z), tint rule, rake
B = {
 'alon': ('518a7d5a', 0, 1.92, (.696, .295, .29), (-.61, .29, .29), (.93, .1), 'red', 26),
 'klik': ('5e3ba095', 90, 1.78, (.673, .21, .215), (-.59, .21, .215), (.99, .1), 'body', 27),
 'munti': ('70c5fe31', -90, 1.55, (.571, .206, .21), (-.544, .206, .21), (.78, .1), 'red', 24),
 'bilis': ('693e83d8', 180, 2.1, (.765, .286, .29), (-.703, .286, .29), (1.0, .1), 'yellow', 26),
 'ekuryente': ('e9aa8595', -90, 1.9, (.617, .307, .31), (-.607, .307, .31), (.98, .1), 'tank', 26),
 'maxi': ('bf369977', 180, 1.8, (.666, .23, .235), (-.607, .23, .235), (.9, .05), 'red', 25) }
def mask_of(rule, rgb, pos):
    import colorsys; r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]; mx = rgb.max(-1); mn = rgb.min(-1); s = (mx - mn) / np.maximum(mx, 1e-3)
    if rule == 'red': m = np.clip((s - .42) / .2, 0, 1) * (r >= mx) * (g < r * .55) * (mx > .16)
    elif rule == 'yellow': m = np.clip((s - .3) / .2, 0, 1) * (r >= b * 1.4) * (g > r * .5) * (mx > .2)
    elif rule == 'body': m = ((pos[..., 2] > .3) & (pos[..., 2] < 1.12) & (s > .1) & (b >= r * .95) & (mx < .62) & ~((pos[..., 2] > .74) & (-pos[..., 1] < .02))) * 1.0
    elif rule == 'tank': m = ((pos[..., 2] > .5) & (pos[..., 2] < .98) & (s > .1) & (g >= r) & (np.abs(pos[..., 1] + .05) < .42)) * 1.0
    m = m.astype('f')
    if rule in ('body', 'tank'):  # photoscans are noisy: vote over the neighbourhood
        from PIL import Image, ImageFilter; k = m.shape[0] // 80 | 1; m = np.asarray(Image.fromarray((m * 255).astype('u1')).filter(ImageFilter.BoxBlur(k)), 'f') / 255; m = np.clip((m - (.22 if rule == 'body' else .4)) / .12, 0, 1)
    return m
def go(n, lo):
    uid, yaw, L, F, R, H, rule, rake = B[n]; reset(); o = load(uid); place(o, yaw, length=L)
    if n == 'ekuryente':  # the scan sits diagonally: turn it straight along its own long axis
        a = verts(o); q = a[a[:, 2] < .75][:, :2]; q = q - q.mean(0); w, v = np.linalg.eigh(q.T @ q); d = v[:, 1] * np.sign(v[1, 1]); print('  skew', round(math.degrees(math.atan2(d[0], d[1])), 1)); place(o, math.degrees(math.atan2(d[0], d[1])), length=L)
    weld(o, 2e-4)
    if n == 'maxi': glassy(o)
    a = verts(o); q = a[(np.hypot(-a[:, 1] - F[0], a[:, 2] - F[1]) < F[2] * .8) & (a[:, 2] < F[1])]; a[:, 0] -= np.median(q[:, 0]); print('  centre', round(float(np.median(q[:, 0])), 3)); setv(o, a); hidden(o, 30) if tris(o) < 120000 and not lo else None; decimate(o, 3000 if lo else 15000); smooth(o, 45); uvs(o); S = 512 if lo else 1024
    c = srgb(bake(o, 'col', S)[..., :3]); pos = bake(o, 'pos', S)[..., :3]; r = bake(o, 'rough', S)[..., 0]; me = bake(o, 'metal', S)[..., 0]; bpy.context.scene.world.light_settings.distance = .35; ao = bake(o, 'AO', S, 24)[..., 0]
    m = mask_of(rule, c, pos); scan = n in ('alon', 'klik', 'ekuryente'); r = np.clip(r, .18, .95)
    if scan: r = np.where(m > .5, .34, .62); me = np.zeros_like(me)
    if rule in ('red', 'yellow') and n != 'alon': r = np.where(m > .5, .22, r)
    # tinted paint keeps its shading: store brightness only, the game multiplies in the chosen colour
    l = c.max(-1) if rule != 'body' and rule != 'tank' else c.mean(-1); med = np.median(l[m > .5]) if (m > .5).any() else 1; g = np.clip(l / max(med, .05) * .8, 0, 1); c = c * (1 - m[..., None]) + g[..., None] * m[..., None]
    print(n, 'tint', round(float(m.mean()), 3), 'med', round(float(med), 2)); c = c * (.45 + .55 * np.clip(ao, 0, 1))[..., None]; name = n + ('_lo' if lo else ''); s1 = save(name, c, q=84); s2 = save(name + '_m', np.dstack([m, r, me])[::2, ::2], q=80)
    if lo: write(name, {'body': mesh_arrays(o)}, {}); return
    me_ = o.data; C = np.array([p.center for p in me_.polygons]); x, z, y = C[:, 0], -C[:, 1], C[:, 2]; w = .11 if n != 'ekuryente' else .1
    fw = (np.hypot(z - F[0], y - F[1]) < F[2] * 1.02) & (np.abs(x) < w); rw = (np.hypot(z - R[0], y - R[1]) < R[2] * 1.02) & (np.abs(x) < w * .8)
    # keep forks and swingarm still: only thin discs around the axle spin
    st = ~fw & (((y > H[0]) & (z > H[1])) | ((np.hypot(z - F[0], y - F[1]) < F[2] * 1.42) & (z > F[0] - F[2] * 1.05) & (y < F[1] + F[2] * 1.4) & (np.abs(x) < .16)))
    ra = math.radians(rake); piv = (0, H[0], F[0] - (H[0] - F[1]) * math.tan(ra)); parts = {}
    for k, f, p in (('body', ~(fw | rw | st), (0, 0, 0)), ('steer', st, piv), ('fwheel', fw, (0, F[1], F[0])), ('rwheel', rw, (0, R[1], R[0]))):
        A = mesh_arrays(o, f); A['p'] = A['p'] - np.array(p); A['piv'] = p; parts[k] = A
    write(name, parts, {'rake': round(ra, 3)}); print('  tex', s1 // 1024, s2 // 1024)
if __name__ == '__main__': n = sys.argv[1]; go(n.replace('_lo', ''), n.endswith('_lo'))
