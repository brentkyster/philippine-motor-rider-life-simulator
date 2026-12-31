# blank side walls (4x2), blade signs (8x2), roof sheets, from ambientCG photo textures. run after facade.py
import sys, glob, numpy as np; from PIL import Image, ImageDraw, ImageFont, ImageFilter
B = '/tmp/claude-0/s/365713776089/scratchpad/'; T = B + 'obj/tex/'; D = '/home/user/pasada/game/tex/'; rg = np.random.default_rng(4)
def tx(n, k='Color', s=768): return np.asarray(Image.open(sorted(glob.glob(f'{T}{n}_1K*_{k}.jpg'))[0]).convert('RGB').resize((s, s)), 'f') / 255
def gray(a, m): l = a.mean(-1, keepdims=True); return l * m / l.mean()
S = 768; leak = tx('Leaking002', 'Opacity')[..., :1]; leak2 = tx('Leaking001', 'Opacity')[..., :1]; con = tx('Concrete034'); con2 = tx('Concrete046'); pl = tx('PaintedPlaster017'); yy = np.linspace(0, 1, S)[:, None, None]
def blocks(base, rows=26, mort=.62):  # hollow blocks 40x20 cm
    h = S / rows; w = S / 13; Y, X = np.mgrid[0:S, 0:S].astype('f'); r = (Y // h).astype(int); x = (X + (r % 2) * w / 2) % S; c = (x // w).astype(int); t = rg.uniform(.82, 1.08, (rows + 1, 14))[r, c]; fy = Y % h; fx = x % w; e = np.minimum(np.minimum(fy, h - fy), np.minimum(fx, w - fx)) + rg.normal(0, .35, (S, S)); m = np.clip((e - 1.1) / 1.6, 0, 1); return base * (t * (mort + (1 - mort) * m))[..., None]
def age(a, k, g=.45): 
    d = np.clip((yy - .72) / .28, 0, 1) ** 1.6 * g + np.clip((.12 - yy) / .12, 0, 1) * .2; n = np.asarray(Image.fromarray((rg.random((9, 9)) * 255).astype('u1')).resize((S, S), Image.BICUBIC), 'f')[..., None] / 255; return a * (1 - k * leak) * (1 - d * (.8 + .35 * n)) * (.86 + .24 * n) * (1 - .25 * k * np.roll(leak2, 200, 1))
dirtc = np.array([.96, .93, .86], 'f')
def paint_ad(txts, bg, fg):
    im = Image.new('RGB', (S, S), bg); d = ImageDraw.Draw(im); y = 210
    for t, f, s in txts: F = ImageFont.truetype(B + f'ttf/{f}.ttf', s); b = d.textbbox((0, 0), t, font=F); d.text(((S - b[2] + b[0]) / 2, y), t, font=F, fill=fg); y += int(s * 1.12)
    a = np.asarray(im, 'f') / 255; w = np.clip((pl.mean(-1, keepdims=True) / pl.mean() - .97) * 9 + .75, .25, 1); return a * w + gray(con, .72) * dirtc * (1 - w)
C = [age(blocks(gray(con2, .74) * dirtc), .5, .3), age(gray(con, .66) * dirtc, .8), age(gray(pl, .82) * dirtc, .75), age(paint_ad([('BAHAY', 'ArchivoBlack-Regular', 128), ('AT LUPA', 'ArchivoBlack-Regular', 104), ('HULUGAN', 'Anton-Regular', 90)], '#d9d3c2', '#8e2a2c'), .5),
     age(blocks(gray(con2, .68) * dirtc), .35, .35), age(paint_ad([('POST NO BILL', 'ArchivoBlack-Regular', 80)], '#cfd0c8', '#39434f'), .7), age(gray(pl, .9) * np.ones(3, 'f'), .6), age(gray(pl, .88) * np.where(yy > .62, np.array([.62, .66, .64]), 1), .85)]
a = np.concatenate([np.concatenate(C[:4], 1), np.concatenate(C[4:], 1)], 0); Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')).resize((2048, 1024), Image.LANCZOS).save(D + 'walls.webp', quality=80)
BL = [('VIDEOKE', 'INIHAW', '#17181d', '#eab43a'), ('HOTEL', '24 HRS', '#e9e6dc', '#1d4a86'), ('TAPSILOG', '₱89', '#a3222a', '#fbeecb'), ('LUGAW', '24 ORAS', '#dca41e', '#74161a'), ('BILYAR', '2ND FLR', '#1d5139', '#efe9d6'), ('DENTISTA', 'DR. REYES', '#eef0ee', '#1a7a86'), ('BOTIKA', 'GAMOT', '#e9efe9', '#157043'), ('SANGLA', 'PAWNSHOP', '#133c2d', '#dcbf65'), ('BULALO', 'TAGAYTAY', '#5e2417', '#f3dfb0'), ('PIZZA', 'DELIVERY', '#b3261f', '#fff'), ('SALON', 'REBOND', '#e2c3cb', '#5a2338'), ('MAMI', 'SIOPAO', '#efe9da', '#a82026'), ('KAPE', 'WIFI', '#3a261b', '#ead9bd'), ('PATAHIAN', 'REPAIR', '#dfe3e6', '#26355e'), ('SEAFOOD', 'PALUTO', '#17597a', '#f5f1e2'), ('BARBERO', '₱80', '#f0eee8', '#a52129')]
im = Image.new('RGB', (1024, 1024))
for i, (t, s, bg, fg) in enumerate(BL):
    p = Image.new('RGB', (128, 512), bg); d = ImageDraw.Draw(p); d.rectangle((0, 0, 127, 511), outline='#6d7276', width=6); F = ImageFont.truetype(B + 'ttf/' + ('Anton-Regular', 'ArchivoBlack-Regular', 'Kanit-Bold')[i % 3] + '.ttf', 86); q = Image.new('L', (430, 120)); e = ImageDraw.Draw(q); b = e.textbbox((0, 0), t, font=F); w = Image.new('L', (b[2] - b[0] + 4, b[3] - b[1] + 4)); ImageDraw.Draw(w).text((2 - b[0], 2 - b[1]), t, font=F, fill=255); w = w.resize((350, 74), Image.LANCZOS).rotate(-90, expand=True); p.paste(Image.new('RGB', w.size, fg), (27, 22), w); d.rectangle((8, 392, 119, 503), fill=fg); f = ImageFont.truetype(B + 'ttf/BarlowCondensed-Bold.ttf', 54)
    while d.textlength(s, font=f) > 98: f = ImageFont.truetype(B + 'ttf/BarlowCondensed-Bold.ttf', f.size - 2)
    d.text((64, 447), s, font=f, fill=bg, anchor='mm'); im.paste(p, (i % 8 * 128, i // 8 * 512))
b = np.asarray(im, 'f') / 255; l = b.mean(-1, keepdims=True); g = np.tile(leak[:512, :512], (2, 2, 1)); b = (l + (b - l) * .84) * .94 * (1 - .4 * g); Image.fromarray((np.clip(b, 0, 1) * 255).astype('u1')).save(D + 'blades.webp', quality=82)
def tone(n, o, mean, sat, s=1024, nrm=1, extra=None):
    c = tx(n, 'Color', s); l = c.mean(-1, keepdims=True); c = (l + (c - l) * sat); c *= mean / c.mean()
    if extra is not None: c *= extra
    Image.fromarray((np.clip(c, 0, 1) * 255).astype('u1')).save(D + o + '.webp', quality=80)
    if nrm: N = tx(n, 'NormalGL', s // 2); Image.fromarray((np.clip(N, 0, 1) * 255).astype('u1')).save(D + o + '_n.webp', quality=80)
tone('Asphalt022', 'asphalt', .52, .4); w = tx('Concrete034', 'Color', 1024); Y, X = np.mgrid[0:1024, 0:1024]; j = np.minimum(np.minimum(X % 256, 256 - X % 256), np.minimum(Y % 256, 256 - Y % 256)); tone('Concrete034', 'walk', .66, .8, extra=(.62 + .38 * np.clip((j - 1) / 3, 0, 1) - .1 * np.clip(1 - j / 24, 0, 1))[..., None] * dirtc)
tone('Ground054', 'dirt', .55, .8); tone('Concrete046', 'lot', .62, .5)
r = Image.new('RGB', (512, 512)); X = np.arange(512); wv = .5 + .5 * np.cos(X / 512 * 2 * np.pi * 24); base = tx('PaintedMetal010', 'Color', 512); base = base / base.mean() * .74; lk = tx('Leaking001', 'Opacity', 512); a = base * (.66 + .34 * wv)[None, :, None] * (1 - .3 * lk); seam = (np.arange(512) % 256 < 4); a[seam] *= .6; Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')).save(D + 'roof.webp', quality=80)
import os; print({f: os.path.getsize(D + f) // 1024 for f in sorted(os.listdir(D))})
