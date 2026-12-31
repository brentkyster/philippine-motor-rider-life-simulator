# the trailer's own song: 120 bpm in G, written to the cuts, played by the FluidR3 sampled instruments (MIT). python music.py outdir
import mido, random, subprocess, sys, os, numpy as np
O = sys.argv[1]; os.makedirs(O, exist_ok=True); random.seed(8); SF = '/usr/share/sounds/sf2/FluidR3_GM.sf2'
T = {}  # stem -> notes (time, dur, pitch, velocity)
def n(st, t, d, p, v): T.setdefault(st, []).append((max(0, t + random.gauss(0, .004)), d, p, int(max(8, min(127, v + random.gauss(0, 3))))))
CH = {'G': (43, [43, 50, 55, 59, 62, 67]), 'D': (38, [50, 57, 62, 66, 69]), 'Em': (40, [40, 47, 52, 55, 59, 64]), 'C': (36, [48, 52, 55, 60, 64, 67]), 'Dsus': (38, [50, 57, 62, 67, 69])}
def strum(t, c, d, v, up=0):
    x = CH[c][1]; x = x[::-1][:4] if up else x
    for i, p in enumerate(x): n('gtr', t + i * .011, d, p, v - i * 2)
def bar(t, c, beats=4, lv=1., drums=1, busy=1):  # one bar of strumming, bass and drums
    for b, up, v in ((0, 0, 92), (1, 0, 70), (1.5, 1, 62), (2.5, 1, 66), (3, 0, 80), (3.5, 1, 62)):
        if b < beats: strum(t + b * .5, c, .42, v * lv, up)
    r = CH[c][0]
    for b, p, d, v in ((0, r, .7, 100), (1.5, r, .22, 78), (2, r + 7, .4, 88), (3, r, .3, 84), (3.5, r + (12 if busy else 7), .2, 74)):
        if b < beats: n('bass', t + b * .5, d, p, v * lv)
    if drums:
        for b, p, v in ((0, 36, 108), (1.5, 36, 78), (2, 36, 98), (1, 38, 96), (3, 38, 100)):
            if b < beats: n('drum', t + b * .5, .1, p, v * lv)
        for h in range(8):
            if h * .5 < beats: n('drum', t + h * .25, .1, 42 if h % 8 != 7 else 46, (64 if h % 2 == 0 else 46) * lv)
def tune(t, seq, v=78):  # the bandurria line: every held note is picked over and over
    for b, d, p in seq:
        a, e = t + b * .5, t + (b + d) * .5 - .03; k = 0
        while a < e: n('band', a, .075, p, v * (.8 + .2 * min(1, k / 5)) - (6 if k % 2 else 0)); a += .0667; k += 1
def pad(t, d, ps, v): [n('str', t, d, p, v) for p in ps]
# morning: one guitar, finger-picked
for i, p in enumerate((43, 59, 62, 67, 71, 67, 62, 59, 55)): n('gtr', .1 + i * .25, 1.1, p, 88 + i * 1.5)
for i, v in enumerate((50, 64, 78, 94)): n('drum', 2.0 + i * .125, .1, 38 if i % 2 else 45, v)
# out on the road
n('drum', 2.5, 1, 49, 96); bar(2.5, 'G'); bar(4.5, 'D'); bar(6.5, 'Em'); bar(8.5, 'C'); bar(10.5, 'G'); bar(12.5, 'D')
tune(4.5, [(0, 1, 69), (1, 1, 74), (2, 1.5, 78), (3.5, .5, 76)], 88); tune(6.5, [(0, 1.5, 79), (1.5, .5, 78), (2, 2, 76)], 80); tune(8.5, [(0, 1, 76), (1, 1, 74), (2, 1, 72), (3, 1, 76)]); tune(10.5, [(0, 3, 74), (3, 1, 71)]); tune(12.5, [(0, 1, 69), (1, 1, 74), (2, 2, 78)])
pad(6.5, 1.95, (52, 59, 64), 50); pad(8.5, 1.95, (48, 55, 64), 52); pad(10.5, 1.95, (55, 59, 62), 54); pad(12.5, 1.9, (54, 57, 62), 58)
# the fall: everything stops, one low note is left
pad(14.6, 1.35, (40, 47, 52), 56); n('pno', 15.25, .8, 64, 46); n('pno', 15.5, .8, 67, 50)
for i in range(4): n('drum', 15.5 + i * .125, .1, (45, 45, 47, 38)[i], 62 + i * 12)
# back up
n('drum', 16, 1, 49, 100); bar(16, 'Em', lv=1.04); bar(18, 'C', lv=1.04); tune(16, [(0, 1.5, 79), (1.5, .5, 78), (2, 1, 76), (3, 1, 79)], 84); tune(18, [(0, 1, 76), (1, 1, 79), (2, 2, 84)], 84); pad(16, 1.95, (52, 59, 64), 60); pad(18, 1.95, (48, 55, 64), 62)
bar(20, 'G', 3, .72, 0, 0); [n('drum', 20 + i * .25, .1, 42, 44) for i in range(6)]; tune(20, [(0, 3, 74)], 58); pad(20, 1.5, (55, 59, 62), 46)
n('drum', 21.5, 1, 49, 92); bar(21.5, 'D', 4, 1.0); tune(21.5, [(0, 2, 81), (2, 2, 78)], 80); pad(21.5, 1.9, (54, 57, 62, 69), 62)
# a losing day: piano alone. a winning one: the whole band comes home
for t, p in ((23.5, 52), (23.5, 71), (24.0, 67), (24.25, 64), (24.5, 60), (24.5, 48)): n('pno', t, 1.0, p, 58)
n('drum', 25, 1, 49, 108); bar(25, 'C', 2, 1.1); bar(26, 'D', 2, 1.12); tune(25, [(0, 1, 79), (1, 1, 84), (2, 1, 81), (3, 1, 86)], 92); pad(25, .98, (48, 55, 64, 72), 74); pad(26, .98, (50, 57, 66, 74), 78); [n('drum', 26.5 + i * .125, .1, (38, 45, 47, 38)[i], 84 + i * 9) for i in range(4)]
n('drum', 27, 2, 49, 84); n('drum', 27, .1, 36, 112); strum(27, 'G', 2.8, 100); n('bass', 27, 2.6, 43, 100); pad(27, 2.5, (43, 55, 62, 71), 66); tune(27, [(0, 3.4, 79)], 84); [n('pno', 27 + i * .25, 2, p, 62) for i, p in enumerate((67, 71, 74, 79, 83))]; strum(29, 'G', 1, 58)
PR = dict(gtr=25, bass=33, band=25, str=48, pno=0, drum=0); mix = np.zeros((48000 * 30, 2)); LV = dict(gtr=.95, bass=1.15, band=.9, str=.8, pno=.9, drum=.85); PAN = dict(gtr=-.28, band=.32, pno=-.1, bass=0, str=.05, drum=0)
for st, L in T.items():
    m = mido.MidiFile(ticks_per_beat=960); tr = mido.MidiTrack(); m.tracks.append(tr); c = 9 if st == 'drum' else 0; tr.append(mido.Message('program_change', channel=c, program=PR[st])); ev = []
    for t, d, p, v in L: ev += [(t, 1, p, v), (t + d, 0, p, 0)]
    last = 0
    for t, on, p, v in sorted(ev, key=lambda e: (e[0], e[1])): k = round(t * 1920); tr.append(mido.Message('note_on', channel=c, note=p, velocity=v, time=k - last)); last = k
    f = f'{O}/{st}'; m.save(f + '.mid'); subprocess.run(['fluidsynth', '-ni', '-g', '0.6', '-r', '48000', '-o', 'synth.reverb.room-size=0.45', '-o', 'synth.reverb.level=0.35', '-o', 'synth.chorus.active=0', '-O', 'float', '-F', f + '.wav', SF, f + '.mid'], check=True, capture_output=True)
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f + '.wav', '-ac', '2', '-ar', '48000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)[:len(mix)].astype(float); r = np.sqrt((x ** 2).mean()) or 1; g = LV[st] * .05 / r if st != 'pno' else LV[st] * .02 / r; mix[:len(x)] += x * g * [min(1, 1 - PAN[st]), min(1, 1 + PAN[st])]; print(st, len(L), 'notes, peak', round(float(np.abs(x * g).max()), 2))
mix = np.tanh(mix * 1.1); np.save(O + '/music.npy', mix.astype(np.float32)); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', '48000', '-ac', '2', '-i', '-', O + '/music.wav'], input=mix.astype(np.float32).tobytes(), check=True)
print('level every second', [round(20 * np.log10(np.sqrt((mix[i * 48000:(i + 1) * 48000] ** 2).mean()) + 1e-9)) for i in range(30)])
