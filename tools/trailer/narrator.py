# the narrator: a voice made from a written description (no real person's voice is copied), VoxCPM2, Apache-2.0
# python narrator.py modeldir outdir takes [reads]   writes outdir/r<read>_<take>.wav; the first run also makes outdir/ref.wav, the voice every line follows
import json, os, sys, time, torch, soundfile as sf
if not hasattr(torch.jit, 'script'): torch.jit.script = lambda f=None, *a, **k: f
from voxcpm import VoxCPM
J = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'narrator.json'))); D, O, K = sys.argv[1], sys.argv[2], sys.argv[3].split('-'); os.makedirs(O, exist_ok=True); only = sys.argv[4].split(',') if len(sys.argv) > 4 else None
torch.set_num_threads(4); m = VoxCPM.from_pretrained(D, load_denoiser=False, optimize=False); R = O + '/ref.wav'; RT = 'Gising na, rider. Paandarin na. Ikaw ang pipili ng booking. May araw na talo. May araw na panalo.'; sr = m.tts_model.sample_rate
def say(f, seed, **k): torch.manual_seed(seed); w = m.generate(retry_badcase=True, cfg_value=2.0, inference_timesteps=10, **k); sf.write(f, w, sr); return len(w) / sr
if not os.path.exists(R): say(R, 11, text=f"({J['voice']}){RT}")
L = {l['id']: l['say'] for l in J['lines']}
for k in range(int(K[0]), int(K[-1]) + 1):  # whole passages in one breath, so the voice stays the same person; narrator_cut.py cuts them into lines
    for i, g in enumerate(J['reads']):
        if only and str(i) not in only: continue
        t = time.time(); d = say(f"{O}/r{i}_{k}.wav", 100 * k + i + 7, text=' '.join(L[q] for q in g), prompt_wav_path=R, prompt_text=RT, reference_wav_path=R); print(i, k, round(d, 2), 's, took', round(time.time() - t), flush=True)
