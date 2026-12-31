# cuts the passages into lines at the pauses, and prints what a speech recogniser hears, the length and the pitch of every line, to choose takes by. python narrator_cut.py whispermodel dir takes
import sys, json, os, difflib, re, numpy as np, soundfile as sf
from scipy.signal import resample_poly
from faster_whisper import WhisperModel
J = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'narrator.json'))); L = {l['id']: l for l in J['lines']}; m = WhisperModel(sys.argv[1], device='cpu', compute_type='int8', cpu_threads=4); D = sys.argv[2]; a, *b = map(int, sys.argv[3].split('-')); az = lambda s: re.sub('[^a-z]', '', s.lower())
for k in range(a, (b or [a])[-1] + 1):
    for i, g in enumerate(J['reads']):
        x, sr = sf.read(f'{D}/r{i}_{k}.wav', dtype='float32'); y = resample_poly(x, 1, 3).astype('float32'); s, _ = m.transcribe(y, language='tl', beam_size=3, word_timestamps=True); W = [w for q in s for w in q.words]
        ch, tm = '', []
        for w in W: c = az(w.word); ch += c; tm += [w.start + (w.end - w.start) * (j + .5) / max(1, len(c)) for j in range(len(c))]
        full = ''.join(az(L[q]['say']) for q in g); mp = {p + j: tm[r + j] for p, r, n in difflib.SequenceMatcher(None, full, ch, False).get_matching_blocks() for j in range(n)}
        e = np.sqrt(np.convolve(y ** 2, np.ones(480) / 480, 'same')); cuts = [0]; p = 0
        for q in g[:-1]:
            p += len(az(L[q]['say'])); t0 = max((mp[z] for z in mp if z < p), default=0); t1 = min((mp[z] for z in mp if z >= p), default=len(y) / 16000); u, v = int(t0 * 16000), max(int(t0 * 16000) + 1600, int(t1 * 16000)); seg = e[u:v]; low = np.where(seg <= seg.min() + .1 * (seg.max() - seg.min()))[0]; run = np.split(low, np.where(np.diff(low) > 1)[0] + 1); run = max(run, key=len); cuts.append(u + int(run.mean()))
        cuts.append(len(y))
        for q, u, v in zip(g, cuts, cuts[1:]):
            z = y[u:v]; ee = e[u:v]; on = np.where(ee > ee.max() * .035)[0]; P = []; sf.write(f'{D}/{q}_{k}.wav', x[u * 3:v * 3], sr)
            for j in range(on[0], on[-1] - 800, 400):
                w = z[j:j + 800]
                if len(w) < 800 or np.sqrt((w ** 2).mean()) < .02: continue
                c = np.correlate(w, w, 'full')[799:]; h = 50 + c[50:229].argmax()
                if c[h] > .45 * c[0]: P.append(16000 / h)
            h = [w for w in W if u / 16000 <= (w.start + w.end) / 2 < v / 16000]; d = (on[-1] - on[0]) / 16000; print(q, 'take', k, f'{d:.2f}s', 'long' if d > L[q]['max'] else '    ', round(float(np.median(P))) if P else 0, 'Hz', f"{np.mean([w.probability for w in h] or [0]):.2f}", ''.join(w.word for w in h), flush=True)
