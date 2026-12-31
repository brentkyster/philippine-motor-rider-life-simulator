# the trailer's sound: the game's own recordings placed on the cuts, with the song (music.py) and the narrator (narrator.py) on top. python sound.py out.wav musicdir narratordir
import json, subprocess, sys, os
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000; H = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(H, '../../game/audio/'); N = SR * 30; rng = np.random.default_rng(4)
def dec(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(A, f), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(float)
S, L, M = dec('sfx.mp3'), dec('loops.mp3'), json.load(open(A + 'sfx.json')); fx = np.zeros((N, 2)); amb = np.zeros((N, 2)); eng = np.zeros((N, 2)); drum = np.zeros((N, 2)); send = np.zeros((N, 2))
def flt(x, k, f): return sosfilt(butter(2, f, k, fs=SR, output='sos'), x, axis=0)
def put(bus, x, t, v=1, pan=0):
    i = int(t * SR); x = x[:max(0, N - i)]; bus[i:i + len(x), 0] += x * v * min(1, 1 - pan); bus[i:i + len(x), 1] += x * v * min(1, 1 + pan)
def sfx(n, t, v=.7, p=1, pan=0, cut=None):
    a, d = M['sfx'][n]; x = S[int(a * SR):int((a + d) * SR)]; x = np.interp(np.arange(0, len(x) - 1, p), np.arange(len(x)), x)
    if cut: x = x[:int(cut * SR)].copy(); k = min(len(x), int(.12 * SR)); x[-k:] *= np.linspace(1, 0, k)
    pk = np.abs(x).max() or 1; put(fx, x / pk * .6, t, v, pan)
def loop(bus, n, t0, t1, v=.3, rate=1., f=.12, lp=None):
    a, d = M['loops'][n]; x = L[int(a * SR):int((a + d) * SR)]; m = int((t1 - t0) * SR); r = np.interp(np.linspace(0, 1, m), np.linspace(0, 1, len(np.atleast_1d(rate))) if np.ndim(rate) else [0, 1], rate if np.ndim(rate) else [rate, rate]); ph = np.cumsum(r) % (len(x) - 1); y = np.interp(ph, np.arange(len(x)), x); y = y / (np.sqrt((x ** 2).mean()) + 1e-9) * .12; k = int(f * SR); y[:k] *= np.linspace(0, 1, k); y[-k:] *= np.linspace(1, 0, k)
    if lp: y = flt(y, 'low', lp)
    put(bus, y, t0, v)
def ride(t0, t1, lo, hi, v=.8): r = np.linspace(lo, hi, 12); loop(eng, 'rev', t0, t1, v, r, .06, 2600); loop(eng, 'idle', t0, t1, v * .5, r * 1.15, .06, 1800); loop(amb, 'wind', t0, t1, .25, 1, .1)
# ---- the day ----
loop(amb, 'city', 0, 2.5, .25); sfx('rooster', .25, .75, 1, -.2); sfx('bark2', 1.5, .18, 1, .5)
sfx('kick', 2.5, .8); sfx('start', 2.55, .95, 1.1, 0, 1.0); loop(eng, 'idle', 2.95, 3.2, .7, 1.1, .05, 2200); ride(3.05, 4.5, .75, 1.25, .8); loop(amb, 'city', 2.5, 4.5, .35)
ride(4.5, 7, 1.05, 1.3); loop(amb, 'city', 4.5, 7, .8); sfx('pass3', 4.7, .6, 1, -.5, 1.8); sfx('jeep', 5.3, .4, 1, -.6); sfx('horn2', 6.4, .3, 1, .5)
ride(7, 9.5, .85, 1.0, .55); loop(amb, 'city', 7, 9.5, .5); sfx('ping', 7.25, .95); sfx('ok', 8.55, .95)
loop(amb, 'city', 9.5, 14.5, .5); sfx('knock', 9.95, .35, 1.3); sfx('close', 10.62, .9); sfx('good', 11.6, .55); sfx('coin', 12.05, .8)
sfx('click', 12.95, .9, .75); sfx('knock', 13.75, .35, 1.6); sfx('horn2', 14.0, .22, 1, -.6)
sfx('screech', 14.38, .75, 1.05, 0, .55); sfx('crash', 14.62, .8, 1, .1, 1.35)
ride(16, 17.5, 1.1, 1.3); loop(amb, 'city', 16, 17.5, .8); sfx('pass3', 16.0, .75, 1, -.6, 1.4); sfx('horn', 16.5, .6); sfx('car', 17.0, .4, 1, .6)
loop(amb, 'rain', 17.5, 19, 1.9, 1, .05); ride(17.5, 19, .95, 1.05, .55); sfx('thunder', 17.52, .75, 1, 0, 2.6); sfx('splash', 18.35, .5, 1, .3)
sfx('whistle', 19.0, .6, 1, -.3); loop(eng, 'idle', 19, 20, .5, 1, .05, 1500); loop(amb, 'city', 19, 21.5, .3)
sfx('eat', 20.15, .6, 1, 0, 1.3); sfx('knock', 20.05, .25, 1.7); ride(21.5, 23.5, 1.2, 1.5); loop(amb, 'night', 21.5, 23.5, .5); sfx('pass2', 22.3, .4, 1, .5, 1.2)
loop(amb, 'night', 23.5, 27, .55); sfx('door', 23.4, .5, 1, 0, 1.0); sfx('bark', 24.4, .12, .9, .6); sfx('cash', 25.05, .9)
loop(amb, 'city', 27, 30, .9, 1, .5); loop(eng, 'idle', 27, 30, 1.1, 1, .3, 1600); sfx('horn', 29.0, .5)
# ---- one deep hit for the fall and one for the logo; the song has its own drums ----
t = np.arange(int(.6 * SR)) / SR; hit = np.sin(2 * np.pi * (38 * t + 50 * .06 * (1 - np.exp(-t / .06)))) * np.exp(-t / .3)
for T, v in ((14.62, .6), (27, .25)): put(drum, hit, T, v); put(send, hit, T, v * .4)
# ---- narrator: silence trimmed, same loudness for every line, a little body and presence ----
J = json.load(open(os.path.join(H, 'narrator.json'))); vo = np.zeros((N, 2)); gate = np.zeros(N)
for l in J['lines']:
    x = dec(os.path.abspath(f"{sys.argv[3]}/{l['id']}_{l.get('take', 0)}.wav")); e = np.sqrt(np.convolve(x ** 2, np.ones(960) / 960, 'same')); on = np.where(e > e.max() * .035)[0]; x = x[max(0, on[0] - 1200):on[-1] + 3400].copy(); k = 960; x[:240] *= np.linspace(0, 1, 240); x[-k:] *= np.linspace(1, 0, k)
    x = flt(x, 'high', 75); x = x + .18 * flt(x, 'bandpass', [2500, 6000]) + .12 * flt(x, 'bandpass', [110, 260]); e = np.sqrt(np.convolve(x ** 2, np.ones(960) / 960, 'same')); x = x / np.sqrt((x[e > e.max() * .2] ** 2).mean()) * .17; x = np.tanh(x * 1.6) / 1.6; d = len(x) / SR; i = int(l['at'] * SR); put(vo, x, l['at'], l.get('gain', 1)); put(send, x, l['at'], .16); gate[max(0, i - 4000):i + len(x)] = 1; print(l['id'], 'take', l.get('take', 0), round(l['at'], 2), '-', round(l['at'] + d, 2), 'LATE' if d > l['max'] + .12 else '')
w = np.hanning(9600); duck = fftconvolve(gate, w / w.sum(), 'same').clip(0, 1)[:, None]; mus = np.load(sys.argv[2] + '/music.npy').astype(float)[:N]
ir = rng.standard_normal((int(1.6 * SR), 2)) * np.exp(-np.arange(int(1.6 * SR)) / SR / .35)[:, None]; ir = flt(flt(ir, 'low', 5000), 'high', 250); ir /= np.sqrt((ir ** 2).sum(0)); wet = np.stack([fftconvolve(send[:, c] + fx[:, c] * .12, ir[:, c])[:N] for c in (0, 1)], 1)
bed = (fx * .72 + amb * .4 + eng * .34) * (1 - .42 * duck) + mus * .78 * (1 - .45 * duck); mix = bed + drum * .6 + wet * .45; mix = flt(mix, 'high', 28); mix[:int(.15 * SR)] *= np.linspace(0, 1, int(.15 * SR))[:, None]; k = int(.45 * SR); mix[-k:] *= np.linspace(1, 0, k)[:, None]; mix = np.tanh((mix + vo) * 1.25) * .89
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'loudnorm=I=-15:TP=-1.2:LRA=9,aresample=48000', sys.argv[1]], input=mix.astype(np.float32).tobytes(), check=True)
for i in range(0, 30, 2): s = mix[i * SR:(i + 2) * SR]; print(i, 'rms', round(20 * np.log10(np.sqrt((s ** 2).mean()) + 1e-9), 1), 'peak', round(np.abs(s).max(), 2))
on = duck[:, 0] > .95; db = lambda x: round(20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9), 1); print('while speaking: voice', db(vo[on]), 'song', db((mus * .78 * .55)[on]), 'game', db(((fx * .72 + amb * .4 + eng * .34) * .58)[on]), '| between lines: song', db((mus * .78)[~on]), 'game', db((fx * .72 + amb * .4 + eng * .34)[~on]))
