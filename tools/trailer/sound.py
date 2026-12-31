# the trailer's sound: the game's own recordings placed on the cuts, plus a light drum pulse at 120 bpm. python sound.py out.wav
import json, subprocess, sys, os
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000; H = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(H, '../../game/audio/'); N = SR * 30; rng = np.random.default_rng(4)
def dec(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', A + f, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(float)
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
# ---- drums, half a second a beat; silent for the crash and the bad day ----
t = np.arange(int(.6 * SR)) / SR; kick = np.sin(2 * np.pi * (46 * t + 60 * .045 * (1 - np.exp(-t / .045)))) * np.exp(-t / .17) + flt(rng.standard_normal(len(t)), 'high', 1500) * np.exp(-t / .004) * .12
rim = (np.sin(2 * np.pi * 410 * t) + .6 * np.sin(2 * np.pi * 655 * t)) * np.exp(-t / .022) * .5 + flt(rng.standard_normal(len(t)), 'bandpass', [1200, 5200]) * np.exp(-t / .045) * .35; shk = flt(rng.standard_normal(len(t)), 'high', 6500) * np.exp(-t / .028); tom = np.sin(2 * np.pi * (92 * t + 40 * .06 * (1 - np.exp(-t / .06)))) * np.exp(-t / .2)
hit = np.sin(2 * np.pi * (38 * t + 50 * .06 * (1 - np.exp(-t / .06)))) * np.exp(-t / .3)
for b in range(5, 60):
    T = b * .5
    if 14.4 <= T < 16 or 23.4 <= T < 25 or T >= 27: continue
    on = b - 5; put(drum, kick, T, .5 if on % 4 in (0,) or (on % 4 == 2 and T > 7) else .0)
    if on % 2 == 1: put(drum, rim, T, .3); put(send, rim, T, .3)
    for q in (0, .25): put(drum, shk, T + q, .06 if q else .1, .25)
    if T >= 16 and on % 4 == 1: put(drum, tom, T + .25, .35, -.2); put(drum, tom, T + .375, .3, .2)
for T, v in ((14.62, .6), (27, .85)): put(drum, hit, T, v); put(send, hit + rim, T, v * .5)
for k, q in enumerate(np.arange(26.5, 27, .125)): put(drum, tom, q, .25 + .1 * k)
ir = rng.standard_normal((int(1.6 * SR), 2)) * np.exp(-np.arange(int(1.6 * SR)) / SR / .35)[:, None]; ir = flt(flt(ir, 'low', 5000), 'high', 250); ir /= np.sqrt((ir ** 2).sum(0)); wet = np.stack([fftconvolve(send[:, c] + fx[:, c] * .12, ir[:, c])[:N] for c in (0, 1)], 1)
mix = fx * .95 + amb * .55 + eng * .5 + drum * .75 + wet * .5; mix = flt(mix, 'high', 28); mix[:int(.15 * SR)] *= np.linspace(0, 1, int(.15 * SR))[:, None]; k = int(.45 * SR); mix[-k:] *= np.linspace(1, 0, k)[:, None]; mix = np.tanh(mix * 1.25) * .89
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'loudnorm=I=-15:TP=-1.2:LRA=9,aresample=48000', sys.argv[1]], input=mix.astype(np.float32).tobytes(), check=True)
for i in range(0, 30, 2): s = mix[i * SR:(i + 2) * SR]; print(i, 'rms', round(20 * np.log10(np.sqrt((s ** 2).mean()) + 1e-9), 1), 'peak', round(np.abs(s).max(), 2))
print({n: round(float(np.sqrt((b ** 2).mean())), 4) for n, b in dict(fx=fx * .95, amb=amb * .55, eng=eng * .5, drum=drum * .75, wet=wet * .5).items()})
