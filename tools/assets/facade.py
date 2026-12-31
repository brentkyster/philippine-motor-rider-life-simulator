# Models Philippine shopfronts and house walls in 3D with photo materials, then renders them straight on into the
# building texture atlases: colour, night light, and normal + paint mask. usage: facade.py <shops|homes|office|glass>
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0]); from common import *
import random, glob
from PIL import Image, ImageDraw, ImageFont, ImageFilter
KIND = sys.argv[-1]; TEX = SRC + '/../tex/'; TTF = SRC + '/../../ttf/'; R = random.Random({'shops': 5, 'homes': 9, 'office': 3, 'glass': 4, 'food': 8}[KIND]); reset(); G = {}; M = {}; OUTD = OUT
NX, NZ, CW, CH = (2, 4, 10.8, 5.4) if KIND == 'food' else (8, 4, 3.6, 3.5) if KIND == 'shops' else (8, 4, 3.6, 3.2) if KIND == 'homes' else (4, 4, 3.5, 3.4 if KIND == 'office' else 3.5)
def hexc(h): return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5))
def mat(name, tex=None, tint='#ffffff', rough=.6, metal=0., sc=1., cls=.5, emit=0, img=None, spec=.3):
    if name in M: return name
    m = flat(name, hexc(tint), rough, metal); t = m.node_tree; b = pbsdf(m); m['cls'] = cls; m['emit'] = emit; b.inputs['Specular IOR Level'].default_value = spec
    if tex or img:
        i = t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(img or sorted(glob.glob(TEX + tex + '_1K*_Color.jpg'))[0]); src = i.outputs[0]
        if tex: i.projection = 'BOX'; i.projection_blend = .1; g = t.nodes.new('ShaderNodeTexCoord'); k = t.nodes.new('ShaderNodeMapping'); k.inputs['Scale'].default_value = (sc,) * 3; t.links.new(g.outputs['Object'], k.inputs[0]); t.links.new(k.outputs[0], i.inputs[0])
        if tint != '#ffffff': x = t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; t.links.new(src, x.inputs[6]); x.inputs[7].default_value = (*hexc(tint), 1); src = x.outputs[2]
        t.links.new(src, b.inputs['Base Color'])
        if emit or img: t.links.new(src, b.inputs['Emission Color'])
    elif emit: b.inputs['Emission Color'].default_value = (*hexc(tint), 1)
    b.inputs['Emission Strength'].default_value = emit; M[name] = m; return name
def put(m, vs, fs): g = G.setdefault(m, ([], [])); n = len(g[0]); g[0].extend(vs); g[1].extend([tuple(n + i for i in f) for f in fs])
def box(m, x, y, z, w, d, h, rz=0, rx=0):  # x centre, y front, z bottom
    c, s = math.cos(rz), math.sin(rz); a, b = math.cos(rx), math.sin(rx); v = []
    for k in (0, h):
        for X, Y in ((-w / 2, 0), (w / 2, 0), (w / 2, d), (-w / 2, d)): X, Z = X * c - k * s, X * s + k * c; v.append((x + X, y + Y * a - Z * b, z + Y * b + Z * a))
    put(m, v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)])
def cyl(m, x, y, z, r, h, r2=None, n=12, axis='z'):
    r2 = r if r2 is None else r2; v = []
    for k, q in ((0, r), (h, r2)):
        for i in range(n): a = i * math.tau / n; p = (math.cos(a) * q, math.sin(a) * q, k); v.append((x + p[0], y + p[1], z + p[2]) if axis == 'z' else (x + p[0], y + p[2], z + p[1]) if axis == 'y' else (x + p[2], y + p[0], z + p[1]))
    f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n, 2 * n)), tuple(reversed(range(n)))]; put(m, v, f)
def ring(m, x, y, z, R_, r, n=18, k=6): v = [(x + (R_ + r * math.cos(b)) * math.cos(a), y + r * math.sin(b), z + (R_ + r * math.cos(b)) * math.sin(a)) for a in (i * math.tau / n for i in range(n)) for b in (j * math.tau / k for j in range(k))]; put(m, v, [(i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + (j + 1) % k, i * k + (j + 1) % k) for i in range(n) for j in range(k)])
def ball(m, x, y, z, r, sz=1): n, k = 10, 6; v = [(x + r * math.sin(p) * math.cos(a), y + r * math.sin(p) * math.sin(a), z + r * sz * math.cos(p)) for p in (math.pi * i / k for i in range(k + 1)) for a in (j * math.tau / n for j in range(n))]; put(m, v, [(i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n) for i in range(k) for j in range(n)])
def quad(m, x, y, z, w, h, lean=0):  # own mesh, 0-1 uv
    me = bpy.data.meshes.new('q'); me.from_pydata([(x - w / 2, y, z), (x + w / 2, y, z), (x + w / 2, y - lean, z + h), (x - w / 2, y - lean, z + h)], [], [(0, 1, 2, 3)]); u = me.uv_layers.new()
    for l, q in zip(u.data, ((0, 0), (1, 0), (1, 1), (0, 1))): l.uv = q
    me.materials.append(M[m]); o = bpy.data.objects.new('q', me); bpy.context.collection.objects.link(o)
ST = mat('steel', 'Metal038', '#c9cccf', .4, .8, 1); AL = mat('alu', None, '#c4c8ca', .35, .6); DK = mat('dark', None, '#1b1c1e', .6); RUST = mat('rust', 'Rust004', '#ffffff', .8, .2, .8); CON = mat('con', 'Concrete034', '#a9a59c', .9, 0, .5); FLOOR = mat('floor', 'Concrete044D', '#ffffff', .8, 0, .5); WOOD = mat('wood', 'Planks002', '#d9c3a5', .6, 0, .7); WHT = mat('white', None, '#e4e2dc', .5); INW = mat('inwall', 'PaintedPlaster017', '#d9d2c0', .8, 0, .4); INB = mat('inblue', 'PaintedPlaster017', '#9fb8b8', .8, 0, .4)
GLS = mat('glass', None, '#33424a', .05, 0, cls=0, spec=1.); RUB = mat('rubber', None, '#151516', .8); LAMP = mat('lamp', None, '#fff4dc', 1, emit=9); COOL = mat('lampc', None, '#e8f2ff', 1, emit=9)
WALL = mat('wall', 'PaintedPlaster017', '#ffffff', .8, 0, .42, cls=1); GRN = [mat(f'leaf{i}', None, c, .6) for i, c in enumerate(('#3e6a2c', '#5c8438', '#2c5126', '#7a9a45'))]; POT = mat('pot', None, '#8c4a30', .8)
PK = [mat(f'pk{i}', None, c, .35, spec=.5) for i, c in enumerate(('#b5232b', '#d8a21c', '#1f4f93', '#2c7a45', '#e9e6dc', '#c65a1f', '#7a2a62', '#d9707f', '#3b9aa8', '#4a2c1c', '#e8d9a8', '#97ab2f', '#1d1e22', '#a7bfd0'))]
CL = [mat(f'cl{i}', 'Fabric030', c, .9, 0, 3) for i, c in enumerate(('#7c8fa8', '#b8483f', '#e6e1d4', '#2f3c55', '#c99a4a', '#5b7a57', '#a9627e', '#3b3b3f', '#8fb0b0', '#d9b9a0'))]
def light(x, y, z, e, c, s=1.2): L = bpy.data.lights.new('l', 'AREA'); L.energy = e; L.color = c; L.size = s; o = bpy.data.objects.new('L', L); o.location = (x, y, z); bpy.context.collection.objects.link(o); o['in'] = 1
def shutter(x0, x1, z0, z1, m, y=.05): 
    for k in range(int((z1 - z0) / .075)): box(m, (x0 + x1) / 2, y, z0 + k * .075, x1 - x0, .02, .05, 0, -.28)
    box(m, (x0 + x1) / 2, y + .025, z0, x1 - x0, .02, z1 - z0); box(ST, (x0 + x1) / 2, y - .02, z0, x1 - x0, .04, .06)
SHUT = [mat('sh0', 'Metal038', '#b9bec0', .45, .5, .6), mat('sh1', 'PaintedMetal010', '#8fa39a', .5, 0, .5), mat('sh2', 'PaintedMetal010', '#c8b98a', .5, 0, .5), mat('sh3', 'PaintedMetal010', '#6f8ea8', .5, 0, .5)]
def grille(x0, x1, z0, z1, y, m, st):
    w, h = x1 - x0, z1 - z0
    if st == 0: 
        for k in range(int(w / .115) + 1): box(m, x0 + k * w / int(w / .115), y, z0, .014, .014, h)
        for k in range(4): box(m, (x0 + x1) / 2, y, z0 + k * h / 3, w, .016, .016)
    elif st == 1:
        for k in range(int(w / .3) + 1):
            for j in range(int(h / .3) + 1): X, Z = x0 + .15 + k * .3, z0 + .15 + j * .3; X < x1 and Z < z1 and ring(m, X, y, Z, .125, .008, 14, 4)
        for k in range(int(w / .3) + 1): box(m, x0 + k * .3, y, z0, .013, .013, h)
        for k in range(int(h / .3) + 1): box(m, (x0 + x1) / 2, y, z0 + k * .3, w, .013, .013)
    else:
        for k in range(int((w + h) / .19)):
            for s in (1, -1): L = h * 1.414; X = x0 - h + k * .19 if s > 0 else x0 + k * .19 + 0; a = max(0, (x0 - X)) if s > 0 else 0; pts = []; 
        n = int(w / .16)
        for k in range(n + 1): X = x0 + k * w / n; box(m, X, y, z0, .012, .012, h * .32); box(m, X, y, z0 + h * .68, .012, .012, h * .32)
        for k in range(n): X = x0 + (k + .5) * w / n; ring(m, X, y, z0 + h / 2, w / n * .5, .008, 12, 4)
        for q in (0, .32, .68, 1): box(m, (x0 + x1) / 2, y, z0 + q * h, w, .015, .015)
def plant(x, y, z, s=1):
    cyl(POT, x, y, z, .1 * s, .18 * s, .14 * s)
    for k in range(16): a = R.random() * 6.3; r = R.random() * .16 * s; ball(R.choice(GRN), x + math.cos(a) * r, y + math.sin(a) * r, z + (.25 + R.random() * .35) * s, .07 * s, .7)
def hang(x, y, z):  # a shirt on a hanger
    c = R.choice(CL); w = .3 + R.random() * .12; h = .42 + R.random() * .22; box(c, x, y, z - h, w * .8, .03, h, R.uniform(-.04, .04)); box(c, x, y + .002, z - .2, w * 1.35, .025, .17); 
def split(x, y, z, b=1): box(WHT, x, y - .3, z, .78, .3, .54); ring(DK, x - .1, y - .302, z + .27, .2, .012); cyl(DK, x - .1, y - .302, z + .27, .19, .004, axis='y'); [box(ST, x - .1, y - .31, z + .11 + k * .055, .36, .006, .008) for k in range(7)]; box(RUST, x - .3, y - .3, z - .04, .03, .32, .03); box(RUST, x + .3, y - .3, z - .04, .03, .32, .03); cyl(WHT, x + .36, y - .03, z - .7, .022, .72, n=8)
FN = {'a': 'Anton-Regular', 'b': 'ArchivoBlack-Regular', 's': 'AlfaSlabOne-Regular', 'l': 'Lobster-Regular', 'k': 'Kanit-Bold', 'i': 'Kanit-ExtraBoldItalic', 'c': 'BarlowCondensed-Bold', 'm': 'PermanentMarker-Regular'}
def sign(i, name, sub, bg, fg, f, w, h):  # printed tarpaulin or lightbox art, aged
    S = 300; W, H = int(w * S), int(h * S); im = Image.new('RGB', (W, H), bg); d = ImageDraw.Draw(im); st = i % 5
    if st == 1: d.rectangle((0, int(H * .72), W, H), fill=fg)
    if st == 2: d.polygon([(0, 0), (int(W * .24), 0), (int(W * .16), H), (0, H)], fill=fg)
    if st == 3: d.rectangle((14, 14, W - 14, H - 14), outline=fg, width=7)
    def fit(t, fn, mw, mh):
        s = int(mh * 1.4)
        while True:
            F = ImageFont.truetype(TTF + FN[fn] + '.ttf', s); b = d.textbbox((0, 0), t, font=F)
            if (b[2] - b[0] <= mw and b[3] - b[1] <= mh) or s < 9: return F, b
            s = int(s * .95)
    X0 = int(W * .26) if st == 2 else 30; F, b = fit(name, f, W - X0 - 30, H * (.52 if sub else .66)); y = H * (.36 if sub else .5) - (b[1] + b[3]) / 2; x = X0 + (W - X0 - 30 - (b[2] - b[0])) / 2 - b[0]; 
    if st in (0, 4): d.text((x + 4, y + 4), name, font=F, fill=tuple(int(v * .45) for v in Image.new('RGB', (1, 1), bg).getpixel((0, 0))))
    d.text((x, y), name, font=F, fill=fg)
    if sub: F, b = fit(sub, 'k' if '₱' in sub else 'c', W - X0 - 40, H * .17); d.text((X0 + (W - X0 - 30 - (b[2] - b[0])) / 2 - b[0], H * .84 - (b[1] + b[3]) / 2), sub, font=F, fill=bg if st == 1 else fg)
    a = np.asarray(im, 'f') / 255; g = np.asarray(Image.open(sorted(glob.glob(TEX + 'Leaking002_1K*_Opacity.jpg'))[0]).convert('L').resize((W, H)), 'f') / 255; n = np.random.default_rng(i).normal(0, .012, (H, W)); fo = np.sin(np.arange(W) / W * (9 + i % 7)) * .02; l = a.mean(-1, keepdims=True); a = (l + (a - l) * .82) * .93 + .035; a = a * (1 - .34 * g[..., None]) + (n + fo)[..., None]; p = f'/tmp/claude-0/s/365713776089/scratchpad/obj/sg_{i}.png'; Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')).save(p); return p
def goods(x0, x1, z, y, h, kind, d=.22):  # a filled shelf row
    x = x0
    while x < x1 - .05:
        c = R.choice(PK); w = R.uniform(.07, .16); n = 1 if R.random() < .4 else 2
        if x + w > x1: break
        for _ in range(R.randint(1, 3)):
            if x + w > x1: break
            if kind == 'can': cyl(c, x + .04, y + .05, z, .036, .11); R.random() < .7 and cyl(c, x + .04, y + .05, z + .115, .036, .11); cyl(PK[4], x + .04, y + .0495, z + .035, .0365, .04); x += .08
            elif kind == 'bot': cyl(c, x + .04, y + .05, z, .034, .17, n=10); cyl(c, x + .04, y + .05, z + .17, .034, .06, .012, 10); cyl(PK[4], x + .04, y + .05, z + .23, .013, .02, n=8); cyl(PK[R.randrange(14)], x + .04, y + .0498, z + .05, .0345, .07, n=10); x += .08
            else: H = min(h, R.uniform(.12, .24)); box(c, x + w / 2, y + R.random() * .03, z, w - .008, .1, H, R.uniform(-.03, .03)); box(PK[R.randrange(14)], x + w / 2, y - .003, z + H * .3, w * .7, .01, H * .3); x += w
def sachets(x0, x1, z, y):
    x = x0
    while x < x1: c = R.choice(PK); c2 = R.choice(PK); n = R.randint(4, 9); [(box(c, x, y, z - k * .085, .062, .008, .08, R.uniform(-.03, .03)), box(c2, x, y - .002, z - k * .085 + .025, .04, .004, .03)) for k in range(n)]; x += .075
def person_shadow(): pass
SHOPS = [("ALING NENA'S STORE", 'SOFTDRINKS · BIGAS · LOAD', 'sari', '#c3272d', '#ffffff', 'k'), ('PISONET', 'COMPUTER SHOP · PRINT · SCAN', 'pc', '#1c2f66', '#ffd23a', 'a'), ('LABADA EXPRESS', 'WASH · DRY · FOLD   ₱65/KILO', 'wash', '#e9eef0', '#1b5fa3', 'i'), ('PAN DE SAL', 'MAINIT-INIT TUWING UMAGA', 'bread', '#6a2f16', '#ffe2a0', 's'), ('UKAY-UKAY', '₱35 LAHAT · BAGONG BUKAS', 'cloth', '#f2efe6', '#b3202a', 'm'), ("MANG BERTING BARBERO", 'GUPIT ₱80', 'barber', '#ece8de', '#14356e', 's'), ('LUGAWAN', 'BUKAS 24 ORAS · TOKWA · GOTO', 'food', '#e2a51a', '#7a1216', 'b'), ('BIGASAN NG BAYAN', 'BIGAS · ITLOG · UGA', 'rice', '#23643c', '#f5edd0', 'k'),
 ('', '', 'shut', 0, 0, 0), ('E-LOAD & CELLPHONE REPAIR', 'SIM · CHARGER · CASE', 'phone', '#f0d21e', '#1a1a1c', 'b'), ('BOTIKA NG BARANGAY', 'GAMOT NA MURA', 'pharm', '#e8efe9', '#13713f', 'k'), ('J.R. HARDWARE', 'PINTURA · TUBO · SEMENTO', 'hard', '#d8621c', '#fff8e8', 'a'), ('AQUA LINIS', 'WATER REFILLING STATION', 'water', '#1a78ae', '#ffffff', 'i'), ('TAPSIHAN SA KANTO', 'TAPSILOG ₱89 · UNLI RICE', 'food', '#a11d22', '#ffe28a', 'a'), ('SANGLAAN', 'PAWNSHOP · PADALA', 'pawn', '#123a2c', '#e6c763', 's'), ('', '', 'gate', 0, 0, 0),
 ('MILKTEA HAUS', 'MURA AT MASARAP', 'cafe', '#e9dccb', '#5a3a24', 'l'), ('', '', 'shut', 0, 0, 0), ('INIHAW & VIDEOKE', 'BUKAS HANGGANG 12MN', 'food', '#1c1d22', '#f0b03a', 'b'), ('XEROX · PRINT · ID PHOTO', 'RUSH ID ₱50', 'pc', '#e8e8e4', '#b01f2c', 'b'), ('MANG TOMAS VULCANIZING', 'GOMA · HANGIN · 24 HRS', 'tire', '#d6b01c', '#1b1b1d', 'a'), ('ISAWAN NI KUYA', 'ISAW · BETAMAX · BARBECUE', 'food', '#8e2118', '#fbe9c4', 'm'), ('PANSITAN', 'PALABOK · BIHON · CANTON', 'food', '#efe6cf', '#9a2320', 'l'), ('', '', 'gate', 0, 0, 0),
 ('HALO-HALO ESPESYAL', '₱65 · MAIS CON YELO', 'cafe', '#7c3a78', '#fff3dc', 'l'), ('SALON DE LUZ', 'REBOND · KULOT · MANICURE', 'barber', '#d9a6b4', '#4a1c30', 'l'), ('TINDAHAN NI MANG BOY', 'YELO · ULING · LOAD', 'sari', '#1f5a94', '#ffffff', 'k'), ('', '', 'shut', 0, 0, 0), ('LECHON MANOK', 'LIEMPO · SISIG', 'roast', '#e0b422', '#a01a1e', 's'), ('BULAKLAKAN', 'FLOWERS · WREATHS', 'flower', '#ebe6dc', '#8a2a5c', 'l'), ('OPTIKAL', 'EYE CHECK-UP · SALAMIN', 'pharm', '#17627a', '#ffffff', 'b'), ('SIOMAI HOUSE', '4 PCS ₱30 · GULAMAN', 'food', '#b32a26', '#fff4d0', 'k')]
def shop(i, x, z):
    name, sub, t, bg, fg, f = SHOPS[i]; T = 2.48; W2 = 1.62; col = mat(f'col{i % 5}', 'PaintedPlaster017', ('#c9bfa8', '#b9c2bd', '#d2c9bb', '#a9a294', '#c4ad92')[i % 5], .8, 0, .42)
    for s in (-1, 1): box(col, x + s * 1.71, -.02, z, .18, 2.4, 3.5); box(CON, x + s * 1.71, -.035, z, .18, .02, .45)
    box(col, x, 0, z + T, 3.24, .3, 3.5 - T); box(CON, x, -.05, z, 3.24, .3, .12)
    if t in ('shut', 'gate'):
        if t == 'gate':
            g = mat(f'gate{i}', 'PaintedMetal010', ('#3d6156', '#7a3029')[(i // 8) % 2], .5, 0, .5)
            for s in (-1, 1): box(g, x + s * .81, .06, z + .14, 1.58, .03, 2.3); [box(g, x + s * .81 + (k - 3) * .22, .035, z + .14, .03, .03, 2.3) for k in range(7)]; [box(g, x + s * .81, .03, z + q, 1.58, .035, .05) for q in (.14, 1.2, 2.38)]; ring(RUST, x + s * .1, .02, z + 1.2, .05, .009)
            [cyl(RUST, x - 1.6 + k * .16, .1, z + T, .012, .3, .001, 5) for k in range(21)]; box(WALL if 0 else CON, x, .18, z + T, 3.24, .06, .55); box(WHT, x + 1.1, .02, z + 1.55, .3, .01, .22)
        else:
            shutter(x - W2, x + W2, z + .12, z + T, SHUT[(i // 4) % 4]); box(col, x, -.06, z + T - .02, 3.24, .1, .34); box(ST, x, .02, z + .12, .06, .05, T - .12); p = sign(i, 'BAWAL UMIHI DITO', 'MULTA ₱500', '#ece6d6', '#a5202a', 'b', .8, .42); quad(mat(f'n{i}', None, img=p), x + .8, -.0, z + 1.3, .8, .42)
            if i % 3 == 0: p = sign(40 + i, 'FOR RENT', 'INQUIRE WITHIN', '#f0eee6', '#b01c24', 'a', 1.2, .6); quad(mat(f'r{i}', None, img=p), x - .7, -.0, z + 1.4, 1.2, .6)
        return
    p = sign(i, name, sub, bg, fg, f, 3.3, .86); lit = i % 3 != 1; box(ST if i % 2 else DK, x, -.17, z + T + .06, 3.4, .16, .92); sm = mat(f'sg{i}', None, img=p, emit=.0, rough=.35); M[sm]['emit'] = .85 if lit else .16; quad(sm, x, -.175, z + T + .09, 3.3, .86)
    inw = INB if t in ('pharm', 'water', 'wash', 'pc', 'phone') else INW; D = 2.1; box(inw, x, D, z, 3.24, .05, T); box(FLOOR, x, .02, z + .08, 3.24, D, .04); box(inw, x, .3, z + T - .06, 3.24, D, .04)
    cool = inw == INB or i % 4 == 2; box(COOL if cool else LAMP, x, .9, z + T - .1, 1.2, .05, .035); light(x, .8, z + T - .16, 42 if cool else 36, (.86, .94, 1) if cool else (1, .84, .62)); L, Rr = x - W2, x + W2
    if t in ('sari', 'rice', 'hard', 'phone', 'pharm'):
        for k in range(5): box(WOOD if t != 'pharm' else WHT, x, D - .32, z + .55 + k * .37, 3.2, .3, .025); goods(L + .05, Rr - .05, z + .575 + k * .37, D - .3, .3, ('can', 'box', 'bot', 'box', 'can')[(k + i) % 5])
        if t in ('sari', 'rice'):
            box(WOOD, x, .12, z + .12, 3.24, .06, .82); box(WOOD, x, .02, z + .94, 3.24, .5, .04); sachets(L + .08, Rr - .08, z + T - .22, .16)
            if t == 'sari': grille(L, Rr, z + .98, z + T, .06, mat('gr', None, '#5b6e66', .5, .3), 0); [(cyl(mat(f'jar', None, '#b8c4c0', .1, spec=.8), L + .3 + k * .33, .2, z + .98, .085, .2), cyl(R.choice(PK), L + .3 + k * .33, .2, z + 1.18, .09, .04), cyl(R.choice(PK), L + .3 + k * .33, .195, z + .985, .083, .13)) for k in range(8)]
            else: [(cyl(mat('sack', 'Fabric030', '#d9d2ba', .9, 0, 3), L + .35 + k * .5, .0, z + .12, .22, .5, .24), ball(mat('rice', None, '#efeadb', .9), L + .35 + k * .5, .0, z + .6, .225, .35), box(WHT, L + .35 + k * .5, -.12, z + .74, .2, .01, .14)) for k in range(6)]
        elif t == 'hard': [cyl(R.choice(PK), L + .25 + (k % 7) * .42, .1, z + .12 + k // 7 * .3, .14, .28) for k in range(14)]; [cyl(R.choice((WHT, PK[13], RUST)), Rr - .15 - k * .06, .5, z + .1, .025, 2.2, n=8) for k in range(6)]; [ring(R.choice(PK), L + .4 + k * .42, .25, z + 2.05, .14, .03) for k in range(5)]
        else:
            box(AL, x, .25, z + .12, 3.2, .5, .1); box(GLS, x, .24, z + .22, 3.2, .02, .7); box(WHT, x, .22, z + .92, 3.24, .6, .04); goods(L + .1, Rr - .1, z + .35, .28, .2, 'box'); goods(L + .1, Rr - .1, z + .96, .4, .2, 'box')
            if t == 'pharm': box(GLS, x - 1.1, .06, z + .12, .02, .02, T - .12); box(AL, x - .55, .05, z + .12, .05, .05, T - .12); box(AL, x, .05, z + 2.2, 3.24, .05, .05)
    elif t == 'wash':
        for a in range(2):
            for k in range(4): X = L + .42 + k * .8; Z = z + .14 + a * .92; box(WHT, X, .9, Z, .68, .6, .88); ring(ST, X, .89, Z + .42, .2, .025); cyl(GLS, X, .9, Z + .42, .19, .01, axis='y'); box(DK, X, .895, Z + .74, .6, .01, .1); ball(R.choice(CL), X + .03, .93, Z + .35, .12, .6)
        box(WHT, x + .9, .2, z + .12, 1.2, .5, .85); [box(R.choice(CL), x + .6 + k * .32, .25, z + .97 + j * .06, .28, .3, .055) for k in range(3) for j in range(R.randint(2, 5))]
    elif t == 'cloth':
        for a, y in ((1.95, .15), (1.95, .9), (1.12, .35)): box(ST, x, y + .02, z + a, 3.1, .03, .03); X = L + .15; [hang(L + .15 + k * .115, y + (k % 3) * .02, z + a) for k in range(27)]
    elif t == 'barber':
        for k in range(3): X = L + .55 + k * 1.05; box(AL, X, D - .05, z + 1.05, .8, .04, 1.05); box(mat('mir', None, '#a7b4b8', .03, .95, cls=0), X, D - .06, z + 1.08, .74, .01, .99); box(WOOD, X, D - .35, z + .9, .9, .3, .05); box(DK, X, D - 1.0, z + .5, .5, .5, .12); box(PK[0] if k % 2 else DK, X, D - .62, z + .6, .5, .1, .62); cyl(ST, X, D - .8, z + .12, .06, .4); goods(X - .3, X + .3, z + .95, D - .33, .15, 'bot')
        box(AL, x, .05, z + .12, 3.24, .05, .06); [box(AL, L + k * 1.08, .05, z + .12, .05, .05, T - .12) for k in range(4)]; box(WHT, L + .02, -.08, z + 1.1, .13, .1, .1); [box(PK[(0, 4, 2)[k % 3]], L + .1, -.1, z + 1.2 + k * .07, .13, .1, .07) for k in range(9)]
    elif t == 'tire':
        for k in range(22): ring(RUB, L + .35 + (k % 6) * .52, .12 + (k // 6) * .12, z + .42 + (k // 6) * .5, .21, .085)
        cyl(PK[0], x + 1.0, .6, z + .3, .22, .8); box(PK[2], x - 1.1, .9, z + .12, .6, .5, .9); [ring(RUB, L + .4 + k * .4, D - .1, z + 2.05, .16, .04) for k in range(7)]
    elif t == 'water':
        wt = mat('gal', None, '#5ea6cf', .12, spec=.8)
        for a in range(4): box(ST, x, .8, z + .3 + a * .52, 3.1, .45, .03); [(cyl(wt, L + .24 + k * .345, 1.0, z + .33 + a * .52, .14, .3), cyl(wt, L + .24 + k * .345, 1.0, z + .63 + a * .52, .14, .07, .04), cyl(PK[2], L + .24 + k * .345, 1.0, z + .7 + a * .52, .045, .04)) for k in range(9)]
        box(WHT, x - .6, .2, z + .12, 1.7, .45, .9); [cyl(wt, x + .75 + k * .36, .25, z + .12, .14, .36) for k in range(3)]
    elif t == 'pc':
        for a, y in ((0, .5), (1, 1.4)): box(WOOD, x, y, z + .74, 3.1, .5, .04); [(box(DK, L + .35 + k * .62, y + .25, z + .82, .5, .04, .32), box(mat(f's{(k + a + i) % 3}', None, ('#6fa8d8', '#a5d08a', '#d8a56f')[(k + a + i) % 3], .3, emit=.0), L + .35 + k * .62, y + .245, z + .84, .46, .01, .27), box(R.choice((DK, PK[0], PK[2])), L + .35 + k * .62, y - .25, z + .45, .4, .08, .62)) for k in range(5)]
        for k in range(3): M[f's{k}']['emit'] = 1.6
    elif t in ('food', 'bread', 'cafe', 'roast', 'flower'):
        tl = mat('tile', 'Tiles074' if t == 'bread' else 'Tiles093', '#ffffff', .25, 0, 1.2) if glob.glob(TEX + 'Tiles093_1K*') else WHT; cc = mat(f'ct{i}', 'PaintedPlaster017', ('#b84a35', '#d9b64a', '#4e8a70', '#c9c2b0')[i % 4], .6, 0, .5); box(cc, x - .35, .1, z + .12, 2.5, .05, .8); box(ST, x - .35, .02, z + .92, 2.5, .6, .04)
        if t == 'flower':
            for k in range(26): X = L + .2 + R.random() * 2.9; Y = R.uniform(-.0, .5); Z = z + .12 + (R.random() < .4) * .82; cyl(R.choice((PK[4], POT, PK[2])), X, Y, Z, .1, .26, .13); [ball(R.choice((PK[0], PK[1], PK[4], PK[7], PK[6], GRN[1], GRN[0])), X + R.uniform(-.14, .14), Y + R.uniform(-.1, .1), Z + .36 + R.random() * .22, .05) for _ in range(12)]
        else:
            fc = [mat(f'f{k}', None, c, .45, spec=.5) for k, c in enumerate(('#6b3214', '#a8641f', '#c98f45', '#8c2a16', '#d9b26b', '#5d6b2b', '#e6ddc6'))]; box(GLS, x - .35, .04, z + .96, .02, .02, .42); box(AL, x - .35, .03, z + 1.36, 2.5, .5, .03)
            for k in range(7):
                X = x - 1.42 + k * .355; box(ST, X, .1, z + .965, .32, .38, .06)
                if t == 'bread': [ball(fc[(1, 2, 4)[k % 3]], X + R.uniform(-.11, .11), .16 + R.random() * .25, z + 1.05 + R.random() * .07, .045, .7) for _ in range(20)]; [ball(fc[(1, 2, 4)[k % 3]], X + R.uniform(-.11, .11), .16 + R.random() * .25, z + 1.42 + R.random() * .06, .045, .7) for _ in range(14)]
                elif t == 'roast': [(ball(fc[(1, 3)[k % 2]], X, .3, z + 1.5 + j * .27, .1, 1.25), ball(fc[3], X, .25, z + 1.05, .1, .8)) for j in range(2)]
                else: [ball(fc[k], X + R.uniform(-.12, .12), .12 + R.random() * .3, z + 1.02 + R.random() * .02, .035, .7) for _ in range(26)]
            mp = sign(60 + i, R.choice(('MENU', 'TODAY', 'UNLI RICE', 'BEST SELLER')), 'TAPSILOG 89 · LONGSILOG 79 · SISIG 95 · GOTO 45', R.choice(('#ece4cf', '#1d2a22', '#f0c93a')), R.choice(('#a01c22', '#c8341f')), 'a', 1.6, .55); quad(mat(f'mn{i}', None, img=mp), x - .4, D - .02, z + 1.72, 1.9, .62); goods(L + .2, x + .8, z + 1.35, D - .25, .2, 'bot'); box(WOOD, x - .4, D - .3, z + 1.32, 2.3, .28, .03); ch = R.choice((PK[0], PK[2], PK[4], PK[3])); [(box(ch, x + 1.25, .35 + q, z + .52, .38, .36, .03), box(ch, x + 1.25, .7 + q, z + .55, .38, .03, .38), *[cyl(ch, x + 1.25 + a, .37 + q + b, z + .12, .018, .4, n=6) for a in (-.16, .16) for b in (0, .3)]) for q in (0, .9)]
            if t == 'cafe': [(cyl(R.choice((fc[2], fc[1], PK[7], PK[6])), x - 1.3 + k * .16, .12, z + .965, .042, .16, .05), ) for k in range(14)]
    elif t == 'pawn':
        box(INB, x, .3, z + .12, 3.24, .08, .95); box(GLS, x, .32, z + 1.07, 3.24, .02, 1.1); [box(AL, L + k * .81, .29, z + 1.07, .05, .05, 1.2) for k in range(5)]; grille(L, Rr, z + 1.1, z + T - .1, .27, ST, 0); [box(WHT, L + .4 + k * .81, .2, z + 1.05, .5, .3, .03) for k in range(4)]
    for k in range(R.randint(1, 3)): p = sign(100 + i * 4 + k, R.choice(('GCASHLESS OK', 'NO SMOKING', 'BUKAS KAMI', 'WANTED: HELPER', 'LOAD NA DITO', 'PALIT PISO', 'YELO 5')).replace('GCASHLESS', 'CASHLESS'), '', R.choice(('#e9e4d6', '#d9b52a', '#b8242c', '#2a5c94')), '#17181a' if k else '#f7f2e4', 'b', .5, .3); quad(mat(f'st{i}{k}', None, img=p), x - 1.1 + k * .95 + R.uniform(-.15, .15), -.004 * k, z + R.uniform(.3, .55), .5, .3)
def wall_with_hole(m, x, z, x0, x1, z0, z1, d=.18):
    h = CW / 2; box(m, x - (h + (x - x0)) / 2 - 0, 0, z, 0, 0, 0) if 0 else None
    box(m, (x - h + x0) / 2, 0, z, x0 - x + h, d, CH); box(m, (x + h + x1) / 2, 0, z, x + h - x1, d, CH); box(m, (x0 + x1) / 2, 0, z, x1 - x0, d, z0 - z); box(m, (x0 + x1) / 2, 0, z1, x1 - x0, d, z + CH - z1)
CUR = [mat(f'cu{i}', 'Fabric030', c, .9, 0, 3) for i, c in enumerate(('#c9b48f', '#9c4a44', '#6d8a94', '#d9d3c4', '#7a8c5c'))]
def room(x0, x1, z0, z1, i): 
    on = R.random() < .5; box(CUR[3], (x0 + x1) / 2, 1.2, z0 - .2, x1 - x0 + .4, .05, z1 - z0 + .4); c = CUR[i % 5]
    w = x1 - x0; k0 = R.uniform(.2, .5) * w; n = 14
    for a, b in ((x0, x0 + k0), (x1 - R.uniform(.1, .4) * w, x1)): m = max(3, int((b - a) / .06)); [cyl(c, a + (k + .5) * (b - a) / m, .32 + (k % 2) * .02, z0, .036, z1 - z0, n=8) for k in range(m)]
    if on: light((x0 + x1) / 2, .8, z1 - .1, 16, (1, .8, .55) if R.random() < .75 else (.85, .93, 1), .8)
    return on
def slide(x0, x1, z0, z1, n=2, fr=AL):
    w = (x1 - x0) / n
    for k in range(n): a = x0 + k * w; y = .1 + (k % 2) * .03; [box(fr, X, y, z0, .045, .03, z1 - z0) for X in (a + .022, a + w - .022)]; [box(fr, a + w / 2, y, Z, w, .03, .045) for Z in (z0, z1 - .045)]; box(TGL, a + w / 2, y + .012, z0, w, .004, z1 - z0)
def clearglass():
    m = bpy.data.materials.new('tgl'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputMaterial'); g = t.nodes.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = .02; g.inputs['Color'].default_value = (.75, .85, .9, 1); tr = t.nodes.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (.62, .68, .68, 1); x = t.nodes.new('ShaderNodeMixShader'); x.inputs[0].default_value = .13; t.links.new(tr.outputs[0], x.inputs[1]); t.links.new(g.outputs[0], x.inputs[2]); t.links.new(x.outputs[0], o.inputs[0]); m['cls'] = 0.; m['emit'] = 0.; M['tgl'] = m; return 'tgl'
TGL = clearglass()
def home(i, x, z):
    c, r = i % 8, i // 8; g = mat(f'gg{c % 4}', None, ('#e2ddd0', '#2b2d30', '#6d7f78', '#8a5a3c')[c % 4], .5, .3); line = lambda zz, h=.1, d=.06, m=WALL: box(m, x, -d, zz, 3.6, d, h)
    if r == 0:  # old timber house: siding, capiz panes, ventanilla
        w = mat('oldwood' + str(c % 3), 'Planks002', ('#8a6a4c', '#a39a86', '#6f7f74')[c % 3], .75, 0, .6, cls=.75); [box(w, x, .02 - .0, z + k * .2, 3.6, .03, .2, 0, -.06) for k in range(16)]; box(w, x, .06, z, 3.6, .1, 3.2); fr = mat('fr' + str(c % 3), 'Planks002', ('#5a4230', '#e0dccf', '#4c5c52')[c % 3], .6, 0, .8); [box(fr, x + s * 1.76, -.05, z, .1, .09, 3.2) for s in (-1, 1)]; line(z, .16, .06, fr); line(z + 3.04, .16, .07, fr); cp = mat('capiz', None, '#d9d2bd', .3, spec=.5)
        if c % 3 == 2: box(fr, x, -.04, z + .55, 1.9, .06, 2.1); [(box(cp, x + (k - 3.5) * .2, -.045, z + .75 + j * .2, .17, .01, .17)) for k in range(8) for j in range(8)]; box(fr, x, -.05, z + .62, .06, .02, 1.95)
        else:
            box(fr, x, -.05, z + .95, 3.1, .07, 1.7); op = c % 4
            for k in range(4):
                X = x - 1.14 + k * .76
                if k == op: box(DK, X, -.055, z + 1.05, .68, .01, 1.5); [cyl(CUR[c % 5], X - .28 + q * .06, -.06, z + 1.05, .03, 1.5, n=8) for q in range(4 + c % 3)]
                else: [box(cp, X + (a - 1.5) * .17, -.06, z + 1.06 + b * .168, .145, .01, .145) for a in range(4) for b in range(9)]
                box(fr, X + .38, -.07, z + 1.0, .05, .03, 1.6)
            [(box(fr, x - 1.4 + k * .175, -.05, z + .25, .035, .03, .6)) for k in range(17)]; line(z + .86, .07, .13, fr)
        if c % 2: [box(RUST, x, -.42 + 0, z + 2.72, 3.2, .44, .015, 0, .35)]
        return
    if r == 1: x0, x1, z0, z1 = ((x - 1.1, x + 1.1, z + .95, z + 2.35), (x - .8, x + .8, z + .9, z + 2.4), (x - 1.35, x + .35, z + .95, z + 2.3))[c % 3]
    elif r == 2: x0, x1, z0, z1 = ((x - 1.2, x + 1.2, z + 1.0, z + 2.3), (x - 1.35, x - .15, z + .9, z + 2.35))[c % 2]
    else: x0, x1, z0, z1 = x - 1.15, x + .95, z + .12, z + 2.45
    wm = WALL if c % 4 != 3 or r == 3 else mat('rawcon', 'Concrete046', '#b9b5aa', .9, 0, .4, cls=.6); wall_with_hole(wm, x, z, x0, x1, z0, z1); room(x0, x1, z0, z1, i + c)
    if r == 1:
        slide(x0, x1, z0, z1, 2 + c % 2 * 0 + (c % 3 == 0)); grille(x0 - .04, x1 + .04, z0 - .04, z1 + .04, -.1 if c % 2 else .02, g, c % 3); line(z + 3.02, .18, .05); box(CON, (x0 + x1) / 2, -.12, z0 - .1, x1 - x0 + .3, .14, .07); c % 2 and box(wm, (x0 + x1) / 2, -.38, z1 + .1, x1 - x0 + .4, .4, .07)
        if c % 3 == 2: split(x + 1.05, 0, z + 1.2)
        if c == 4: [plant(x0 + .2 + k * .3, -.0, z0 - .04, .55) for k in range(5)]
    elif r == 2:
        jl = mat('jal', None, '#8fa3a4', .1, 0, cls=.1, spec=.9); n = int((z1 - z0) / .1)
        nb = 3 if c % 2 == 0 else 2; w = (x1 - x0) / nb
        for b in range(nb): [box(jl, x0 + (b + .5) * w, .02, z0 + k * .1, w - .07, .075, .008, 0, -.75) for k in range(n)]; box(AL, x0 + b * w, .01, z0, .05, .1, z1 - z0)
        box(AL, x1, .01, z0, .05, .1, z1 - z0); grille(x0, x1, z0, z1, -.04, g, (c + 1) % 3); [box(RUST if c % 4 < 2 else SHUT[1], (x0 + x1) / 2, -.52, z1 + .02, x1 - x0 + .5, .56, .015, 0, .4)]
        if c % 2: bb = mat('bb', 'Concrete034', '#c9c2b2', .9, 0, .5, cls=.9); [(ring(bb, x + .35 + a * .3, -.0, z + .95 + b * .3, .11, .03, 14, 6), box(bb, x + .35 + a * .3 + .15, -.02, z + .8 + b * .3, .03, .05, .3), box(bb, x + .35 + a * .3, -.02, z + 1.1 + b * .3, .3, .05, .03)) for a in range(4) for b in range(5)]; box(DK, x + .8, -.001, z + .8, 1.2, .003, 1.5)
        line(z, .12, .05)
        if c % 4 == 2: box(ST, x, -.1, z + .75, 3.1, .01, .01); [hang(x - 1.4 + k * .4, -.12, z + .78) for k in range(8)]
    else:
        slide(x0, x1, z0, z1, 3 if c % 2 else 2, AL if c % 3 else mat('brn', None, '#3a2c22', .4, .3)); box(CON, x, -.3, z, 3.4, .32, .1); rl = g
        if c % 3 == 0: [cyl(mat('balu', 'PaintedPlaster017', '#ded8c8', .7, cls=.9), x - 1.6 + k * .2, -.24, z + .1, .045, .75, .055, 10) for k in range(17)]
        else: [box(rl, x - 1.65 + k * .11, -.27, z + .1, .014, .014, .85) for k in range(31)]; box(rl, x, -.275, z + .5, 3.3, .02, .02)
        box(rl if c % 3 else WALL, x, -.3, z + .88, 3.4, .1, .06); c % 2 == 0 and [plant(x + 1.3 - k * .33, -.12, z + .1, .9) for k in range(2 + c % 3)]
        if c % 4 == 1: box(ST, x, -.15, z + 1.9, 3.2, .012, .012); [hang(x - 1.4 + k * .36, -.16, z + 1.88) for k in range(8)]
        if c % 4 == 3: split(x + 1.35, 0, z + 1.9)
        line(z + 3.0, .2, .08)
def tower(i, x, z):
    if KIND == 'office':
        c = mat('ofc', 'Concrete034', '#ffffff', .8, 0, .3, cls=1); wall_with_hole(c, x, z, x - 1.45, x + 1.45, z + .85, z + 2.55); room(x - 1.45, x + 1.45, z + .85, z + 2.55, 3); slide(x - 1.45, x + 1.45, z + .85, z + 2.55, 3); box(c, x, -.08, z + 2.7, 3.5, .08, .1); box(c, x, -.1, z + .7, 3.5, .1, .1); R.random() < .4 and box(WHT, x, .2, z + 1.4 + R.random() * .7, 2.8, .02, 1.6); R.random() < .35 and split(x + .7, .05, z + .16)
    else:
        box(mat('cg', None, '#4c6470', .05, .3, cls=0, spec=1), x, .1, z + .7, 3.5, .02, 2.8) if 0 else None; gl = mat(f'cg{R.randrange(3)}', None, R.choice(('#3f5560', '#4a626c', '#364a56')), .04, .2, cls=0, spec=1.); box(gl, x, .06, z, 3.5, .02, 3.5); box(mat('sp', None, '#27343c', .15, .3, cls=.1), x, .04, z, 3.5, .03, .7); [box(AL, x - 1.75 + k * 1.167, -.03, z, .06, .1, 3.5) for k in range(4)]; [box(AL, x, 0, z + q, 3.5, .06, .05) for q in (0, .7, 2.4)]; R.random() < .5 and box(WHT, x + R.choice((-1.16, 0, 1.16)), .055, z + .7 + R.random() * 1.5, 1.05, .004, 1.6); 
# eight fictional Filipino-style food chains, each a full lot front: 10.8 m wide, 5.4 m tall
CHAINS = [('Manok Masaya', 'CRISPY MANOK · SPAGHETTI · BUKO PIE', '#c4161c', '#ffd21f', '#ffffff', 'i', [('2-pc Manok + Rice', 189), ('Manok at Spaghetti', 155), ('Bucket ng 6', 519), ('Kanin', 25)]),
 ('BURGER BARKADA', 'BURGERS · FRIES · FLOAT', '#f2b705', '#7a1512', '#7a1512', 'b', [('Barkada Burger', 89), ('Double Cheese', 135), ('Fries', 60), ('Coke Float', 55)]),
 ('Inasal ni Toto', 'UNLI RICE · INIHAW SA ULING', '#1d5b34', '#f6d44a', '#fff3cf', 'l', [('Pecho Inasal', 179), ('Paa Inasal', 159), ('Unli Rice', 45), ('Halo-halo', 89)]),
 ('PIZZA PIYESTA', 'PIZZA · PASTA · WINGS', '#b3261e', '#f7ead0', '#fff6e0', 's', [('Hawaiian 10"', 269), ('Longganisa Pizza', 299), ('Baked Mac', 129), ('Wings 6 pcs', 219)]),
 ('GOTO BARAKO', 'GOTO · LUGAW · TOKWA\'T BABOY · 24 ORAS', '#e2851b', '#4a1208', '#4a1208', 'a', [('Goto Special', 85), ('Lugaw Itlog', 55), ("Tokwa't Baboy", 90), ('Tapsilog', 110)]),
 ('Pansit House', 'MAMI · SIOPAO · CHAO FAN · SIOMAI', '#a3141d', '#f2c44c', '#f7d774', 's', [('Beef Mami', 139), ('Siopao Asado', 65), ('Chao Fan', 99), ('Siomai 4 pcs', 60)]),
 ('Kape Tala', 'COFFEE · MILK TEA · CAKE', '#2b2622', '#d9b98a', '#f0e2c8', 'l', [('Kapeng Barako', 75), ('Spanish Latte', 130), ('Milk Tea', 99), ('Ube Cake', 145)]),
 ('Tinapay ni Lola', 'CAKES · ENSAYMADA · PANDESAL', '#f1e6cf', '#8c2a3a', '#8c2a3a', 'l', [('Pandesal 10s', 50), ('Ensaymada', 45), ('Ube Roll', 280), ('Birthday Cake', 650)])]
FOODC = [('#c98a3c', '#8c4a16'), ('#c99a55', '#5a2c14'), ('#b96a22', '#f0e9d8'), ('#d9a23a', '#a62a1c'), ('#e9dfc4', '#7a4a22'), ('#d8b070', '#f0ead8'), ('#6a4326', '#eee4d2'), ('#d6a55c', '#6b3f8c')]
def board(i, w, h, promo=0):  # lit menu board or window poster
    name, sub, c1, c2, c3, f, menu = CHAINS[i]; S = 220; W, H = int(w * S), int(h * S); im = Image.new('RGB', (W, H), c1 if promo else '#17140f'); d = ImageDraw.Draw(im); rr = random.Random(i * 7 + promo)
    def plate(cx, cy, r):
        d.ellipse((cx - r * 1.15, cy - r * .8, cx + r * 1.15, cy + r * .8), fill='#efece4'); d.ellipse((cx - r * 1.0, cy - r * .66, cx + r * 1.0, cy + r * .66), fill='#d9d4c8')
        for _ in range(150): a = rr.random() * 6.28; q = rr.random() ** .5 * r * .78; e = rr.uniform(.05, .19) * r; c = np.array(Image.new('RGB', (1, 1), rr.choice(FOODC[i])).getpixel((0, 0))) * rr.uniform(.72, 1.18); d.ellipse((cx + math.cos(a) * q - e, cy + math.sin(a) * q * .62 - e * .8 - r * .06, cx + math.cos(a) * q + e, cy + math.sin(a) * q * .62 + e * .7 - r * .06), fill=tuple(int(min(255, v)) for v in c))
    F = lambda fn, s: ImageFont.truetype(TTF + FN[fn] + '.ttf', max(8, int(s)))
    if promo:
        n, p = menu[(promo - 1) % len(menu)]; plate(W / 2, H * .43, W * .33); d.text((W / 2, H * .13), n, font=F('c', W * .15), fill=c3, anchor='mm'); d.text((W / 2, H * .79), f'₱{p}', font=F('k', W * .34), fill=c2 if c2 != c1 else c3, anchor='mm')
    else:
        k = len(menu); cw = W / k
        for j, (n, p) in enumerate(menu): d.rectangle((j * cw + 5, 5, (j + 1) * cw - 5, H - 5), fill=c1 if j % 2 else '#2a241d'); plate((j + .5) * cw, H * .46, min(cw * .3, H * .27)); d.text(((j + .5) * cw, H * .14), n, font=F('c', min(H * .15, cw / len(n) * 1.9)), fill='#fff6e4', anchor='mm'); d.text(((j + .5) * cw, H * .83), f'₱{p}', font=F('k', H * .2), fill='#ffd75a', anchor='mm')
    p = f'/tmp/claude-0/s/365713776089/scratchpad/obj/bd_{i}_{promo}.png'; im.save(p); return p
def chain(i, x, z):
    name, sub, c1, c2, c3, f, menu = CHAINS[i]; T = 3.0; opn = i == 4; Lx, Rx = x - 5.4, x + 5.4; A = mat(f'c1{i}', 'PaintedPlaster017' if i in (4, 7) else None, c1, .45, 0, .42, cls=.2); B = mat(f'c2{i}', None, c2, .4, cls=.2); warm = i in (2, 4, 6, 7)
    D = 4.2; inw = mat(f'iw{i}', 'PaintedPlaster017', ('#f0e2c4', '#efe4c8', '#d8c49c', '#e4d2b4', '#dbc39c', '#e2c9a4', '#a8978a', '#f0e6d4')[i], .8, 0, .42); woodw = mat('wplank', 'Planks002', '#b9875a', .6, 0, .7)
    box(CON, x, -.35, z, 10.8, .9, .14); box(FLOOR, x, .3, z + .1, 10.4, D, .05); box(inw, x, D, z, 10.6, .05, T); box(WHT, x, .2, z + T - .05, 10.6, D, .05)
    pil = woodw if i in (2, 6) else mat('stone', 'Bricks076A', '#c9a98a', .8, 0, .6) if i == 3 else A
    for s in (-1, 1): box(pil, x + s * 5.05, -.06, z, .7, .5, 5.4)
    box(A, x, -.04, z + T, 9.5, .4, 2.0); box(B, x, -.2, z + T - .02, 10.8, .26, .2); box(B, x, -.14, z + 4.98, 10.8, .3, .16); box(CON, x, .05, z + 5.1, 10.8, .3, .3)
    if i in (2, 6): [box(woodw, x - 4.6 + k * .2, -.1, z + T + .2, .1, .08, 1.78) for k in range(47)]
    if i in (0, 1, 5): [box(B, x + s * (3.9 + k * .22), -.07, z + T + .2, .08, .04, 1.78) for s in (-1, 1) for k in range(4)]
    p = sign(200 + i * 5, name, '', c1 if i != 7 else c1, c3, f, 6.6, 1.32); box(ST, x, -.34, z + T + .4, 6.8, .22, 1.44); m = mat(f'cs{i}', None, img=p, rough=.3); M[m]['emit'] = 1.0; quad(m, x, -.345, z + T + .46, 6.6, 1.32)
    p = sign(200 + i * 5 + 1 - 1 + 300, sub, '', c2 if i not in (3, 6) else c1, c1 if i not in (3, 6) else c3, 'c', 7.6, .3); m = mat(f'cb{i}', None, img=p); M[m]['emit'] = .5; quad(m, x, -.21, z + T - .01, 7.6, .18)
    for q in (-3.6, 0, 3.6): box(LAMP if warm else COOL, x + q, 1.6, z + T - .1, 1.6, .22, .04); light(x + q, 1.5, z + T - .2, 230, (1, .84, .62) if warm else (1, .95, .88), 1.6)
    # counter, menu boards, kitchen
    box(woodw if warm else A, x + .6, 3.1, z + .12, 7.4, .5, .98); box(WHT, x + .6, 3.02, z + 1.1, 7.5, .66, .05); [(box(DK, x - 2 + k * 2.3, 3.2, z + 1.15, .4, .06, .32), box(ST, x - 2 + k * 2.3, 3.25, z + 1.12, .1, .1, .1)) for k in range(3)]
    p = board(i, 6.8, .85); m = mat(f'mb{i}', None, img=p); M[m]['emit'] = 1.3; box(DK, x + .5, D - .5, z + 1.98, 7.0, .08, .95); quad(m, x + .5, D - .51, z + 2.03, 6.8, .85)
    goods(x - 3, x + 4, z + 1.15, D - .3, .3, 'box'); [box(ST, x - 2.6 + k * 1.5, D - .4, z + 1.15, .9, .3, .5) for k in range(5)]
    # tables and chairs
    for k in range(5):
        X = x - 4.0 + k * 2.0; Y = .95 + (k % 2) * .75
        if abs(X - x) < .8: continue
        cyl(ST, X, Y + .3, z + .14, .035, .7); box(woodw if warm else WHT, X, Y, z + .84, .72, .62, .04); cyl(PK[k % 6], X + .1, Y + .2, z + .88, .035, .16); box(PK[4], X - .15, Y + .2, z + .88, .2, .16, .03)
        for s in (-1, 1): ch = f'c2{i}' if i != 6 else 'dark'; box(ch, X + s * .58, Y + .1, z + .56, .4, .4, .05); box(ch, X + s * .76, Y + .1, z + .6, .05, .4, .5); [box(ST, X + s * .58 + a * .16, Y + .12 + b * .34, z + .14, .025, .025, .42) for a in (-1, 1) for b in (0, 1)]
    if warm: [(cyl(DK, x - 3.4 + k * 1.7, 1.5, z + 2.3, .012, .7), cyl(B, x - 3.4 + k * 1.7, 1.5, z + 2.12, .2, .2, .06), ball(LAMP, x - 3.4 + k * 1.7, 1.5, z + 2.12, .07)) for k in range(5)]
    if not opn:
        g = clearglass(); fr = DK if i in (3, 6) else AL
        box(g, x, .12, z + .14, 9.4, .015, T - .16)
        for k in range(8): X = x - 4.7 + k * 9.4 / 7; box(fr, X, .06, z + .14, .07, .1, T - .16)
        for q in (.14, 2.3, T - .08): box(fr, x, .07, z + q, 9.4, .08, .07)
        for s in (-1, 1): box(fr, x + s * .08, .02, z + .14, .07, .06, 2.16); cyl(ST, x + s * .16, -.02, z + .9, .016, .6, n=8)
        box(A, x, .1, z + .16, 9.4, .012, .34)
        for k, X in enumerate((-4.03, -2.69, 2.69)): p = board(i, .95, 1.35, k + 1); m = mat(f'ps{i}{k}', None, img=p); M[m]['emit'] = .25; quad(m, x + X, .1, z + .74, .95, 1.35)
        p = sign(900 + i * 5, 'RIDER PICK-UP', 'DITO PO ANG ORDER', '#f4f2ec', '#1b1b1d', 'k', 1.1, .5); m = mat(f'rp{i}', None, img=p); quad(m, x + 4.03, .1, z + 1.35, 1.1, .5)
    else:
        for k in range(4): X = x - 4.4 + k * 1.05; cyl(ST, X, .3, z + 1.02, .3, .34, .33, 18); cyl(mat('gt', None, '#e6dcb8', .5), X, .3, z + 1.3, .3, .02, n=18)
        box(woodw, x - 2.8, 0, z + .12, 4.4, .6, .86); box(WHT, x - 2.8, -.05, z + .98, 4.5, .7, .05); p = board(i, 3.4, .62); m = mat(f'mt{i}', None, img=p); quad(m, x - 2.8, -.02, z + .2, 3.4, .62); M[m]['emit'] = .2
    plant(x - 4.55, -.2, z + .14, 1.4); plant(x + 4.6, -.2, z + .14, 1.4); box(DK, x + 3.6, -.25, z + .14, .4, .3, .8) if i % 2 else None
for i in range(NX * NZ): x = (i % NX + .5) * CW; z = (NZ - 1 - i // NX) * CH; (chain if KIND == 'food' else shop if KIND == 'shops' else home if KIND == 'homes' else tower)(i, x, z)
KIND not in ('shops', 'food') and box(DK, NX * CW / 2, 2.4, -1, NX * CW + 2, .02, NZ * CH + 2)
for m, (v, f) in G.items(): me = bpy.data.meshes.new(m); me.from_pydata(v, [], f); me.materials.append(M[m]); o = bpy.data.objects.new(m, me); bpy.context.collection.objects.link(o)
sc = bpy.context.scene; W_, H_ = (3072, 1536) if NX == 8 else (2048, 2048) if KIND == 'food' else (1024, 1024); cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; co = bpy.data.objects.new('c', cam); co.location = (NX * CW / 2, -20, NZ * CH / 2); co.rotation_euler = (math.pi / 2, 0, 0); bpy.context.collection.objects.link(co); sc.camera = co; cam.ortho_scale = NX * CW; H0 = round(W_ * NZ * CH / (NX * CW)); sc.render.resolution_x = W_; sc.render.resolution_y = H0; sc.render.resolution_percentage = 100
if H0 > W_: cam.ortho_scale = NZ * CH
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3; sc.cycles.diffuse_bounces = 1; sc.cycles.adaptive_threshold = .04; sc.render.use_persistent_data = True; sc.view_settings.view_transform = 'Standard'; sc.render.film_transparent = False; sc.render.image_settings.file_format = 'PNG'
w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; t = w.node_tree; bg = t.nodes['Background']; gr = t.nodes.new('ShaderNodeTexGradient'); mp = t.nodes.new('ShaderNodeMapping'); tc = t.nodes.new('ShaderNodeTexCoord'); mp.inputs['Rotation'].default_value = (0, math.pi / 2, 0); rp = t.nodes.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].color = (.42, .39, .35, 1); rp.color_ramp.elements[1].color = (1.42, 1.38, 1.32, 1); rp.color_ramp.elements[0].position = .35; rp.color_ramp.elements[1].position = .65
sx = t.nodes.new('ShaderNodeSeparateXYZ'); ma = t.nodes.new('ShaderNodeMath'); ma.operation = 'MULTIPLY_ADD'; ma.inputs[1].default_value = .5; ma.inputs[2].default_value = .5; t.links.new(tc.outputs['Generated'], sx.inputs[0]); t.links.new(sx.outputs[2], ma.inputs[0]); t.links.new(ma.outputs[0], rp.inputs[0]); t.links.new(rp.outputs[0], bg.inputs[0])
def render(p, s, k=100): sc.render.resolution_percentage = k; sc.cycles.samples = s; import time; t0 = time.time(); sc.render.filepath = p; bpy.ops.render.render(write_still=True); print(p, round(time.time() - t0), 's', flush=True); return np.asarray(Image.open(p).convert('RGB').resize((W_, H_), Image.LANCZOS), 'f') / 255
IN = [o for o in bpy.data.objects if o.get('in')]; T = OUT + '/fc_' + KIND
def emits(on):
    for m in M.values():
        b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if b: b.inputs['Emission Strength'].default_value = m['emit'] * on
bg.inputs[1].default_value = 1.05; emits(.12)
for o in IN: o.data.energy *= .5
a = render(T + '_d.png', 14)
bg.inputs[1].default_value = 0; emits(1)
for o in IN: o.data.energy *= 1.6
e = render(T + '_e.png', 24, 50) * (1.3 if KIND in ('shops', 'food') else 3.2)
# normals + paint mask in one emissive pass
for m in M.values():
    t = m.node_tree; o = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL'); g = t.nodes.new('ShaderNodeNewGeometry'); s = t.nodes.new('ShaderNodeSeparateXYZ'); c = t.nodes.new('ShaderNodeCombineXYZ'); em = t.nodes.new('ShaderNodeEmission'); t.links.new(g.outputs['Normal'], s.inputs[0])
    for k, src in ((0, 0), (1, 2)): q = t.nodes.new('ShaderNodeMath'); q.operation = 'MULTIPLY_ADD'; q.inputs[1].default_value = .5; q.inputs[2].default_value = .5; t.links.new(s.outputs[src], q.inputs[0]); t.links.new(q.outputs[0], c.inputs[k])
    c.inputs[2].default_value = m['cls']; t.links.new(c.outputs[0], em.inputs[0]); t.links.new(em.outputs[0], o.inputs[0])
sc.cycles.use_denoising = False; sc.view_settings.view_transform = 'Raw'; n = render(T + '_n.png', 4)
# age: rain streaks and dust, strongest under ledges and at street level
yy = np.linspace(0, NZ, H_, endpoint=False) % 1; lk = np.asarray(Image.open(sorted(glob.glob(TEX + 'Leaking002_1K*_Opacity.jpg'))[0]).convert('L').resize((H_ // NZ * 2, H_ // NZ)), 'f') / 255; lk = np.tile(lk, (NZ, W_ // lk.shape[1] + 1))[:, :W_]; dirt = lk * (.55 if KIND == 'homes' else .1 if KIND == 'food' else .28) * (n[..., 2] > .55); a *= 1 - dirt[..., None] * np.array([.42, .47, .55])
if KIND == 'shops': a *= 1 - (np.clip((yy - .8) / .2, 0, 1) ** 2 * .3)[:, None, None]
q = lambda v: Image.fromarray((np.clip(v, 0, 1) * 255).astype('u1')); D = '/home/user/pasada/game/tex/'; q(a).save(D + KIND + '.webp', quality=82); q(e).resize((W_ // 2, H_ // 2)).save(D + KIND + '_e.webp', quality=78); q(n).resize((W_ // 2, H_ // 2)).save(D + KIND + '_n.webp', quality=84); print(KIND, 'done', a.mean(), e.mean())
