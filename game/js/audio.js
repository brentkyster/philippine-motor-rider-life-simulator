// Sound engine: real recordings only (see CREDITS.md). Two engine layers, street ambience, weather and effects. No music.
const KEY = 'broom-audio';
export class Audio {
  constructor() { this.fx = 1; this.eng = .6; this.muted = false; try { const o = JSON.parse(localStorage.getItem(KEY)) || {}; for (const k of ['fx', 'eng', 'muted']) if (k in o) this[k] = o[k]; } catch { } this.buf = {}; this.last = {}; this.at = 4; this.L = {}; this.raw = {}; for (const f of ['sfx', 'loops']) this.fetch(f); this.map = fetch('audio/sfx.json').then(r => r.json()).then(j => { this.sp = j.sfx; this.lp = j.loops; }).catch(() => { }); }
  keep() { try { localStorage.setItem(KEY, JSON.stringify({ fx: this.fx, eng: this.eng, muted: this.muted })); } catch { } }
  fetch(f) { return this.raw[f] ||= fetch(`audio/${f}.mp3`).then(r => { if (!r.ok) throw 0; return r.arrayBuffer(); }); }
  async load(f) { try { const a = await this.fetch(f), c = this.c; this.buf[f] = await new Promise((r, x) => { const p = c.decodeAudioData(a.slice(0), r, x); p?.catch?.(x); }); this.raw[f] = null; } catch { this.raw[f] = null; } }
  start() {
    if (this.c) { if (this.c.state === 'suspended' && !document.hidden) this.c.resume(); return; } const A = window.AudioContext || window.webkitAudioContext; if (!A) return;
    try {
      const c = this.c = new A({ latencyHint: 'interactive' }), G = (v, to) => { const g = c.createGain(); g.gain.value = v; g.connect(to); return g; }, cp = c.createDynamicsCompressor(); cp.threshold.value = -12; cp.ratio.value = 6; cp.attack.value = .004; cp.connect(c.destination);
      this.m = G(this.muted ? 0 : .9, cp); this.sg = G(this.fx, this.m); this.duck = c.createBiquadFilter(); this.duck.type = 'lowpass'; this.duck.frequency.value = 18000; this.duck.connect(this.sg); this.eb = G(this.eng, this.duck); this.ef = c.createBiquadFilter(); this.ef.type = 'lowpass'; this.ef.frequency.value = 1200; this.ef.Q.value = .5; this.ef.connect(this.eb);
      // an electric bike hums instead of firing
      this.ev = c.createOscillator(); this.ev.type = 'sine'; this.ev2 = c.createOscillator(); this.ev2.type = 'sine'; this.evg = G(0, this.eb); this.ev.connect(this.evg); const h = G(.3, this.evg); this.ev2.connect(h); this.ev.start(); this.ev2.start();
      this.load('sfx'); Promise.all([this.load('loops'), this.map]).then(() => { const b = this.buf.loops; if (!b || !this.lp) return; for (const [n, [a, d]] of Object.entries(this.lp)) { const s = c.createBufferSource(), g = G(0, n === 'idle' || n === 'rev' ? this.ef : this.duck); s.buffer = b; s.loop = true; s.loopStart = a; s.loopEnd = a + d; s.connect(g); s.start(0, a + Math.random() * d); this.L[n] = { s, g }; } this.bed(this.hr ?? 12); });
      document.addEventListener('visibilitychange', () => document.hidden ? c.suspend() : c.resume());
    } catch (e) { console.warn(e); this.c = null; }
  }
  mute(v) { this.muted = v; this.keep(); if (this.c) this.m.gain.setTargetAtTime(v ? 0 : .9, this.c.currentTime, .05); }
  vol(k, v) { this[k] = v; if (v) this.mute(false); this.keep(); if (!this.c) return; const g = k === 'eng' ? this.eb : this.sg; g.gain.setTargetAtTime(v, this.c.currentTime, .05); if (k === 'fx') this.sfx('ok'); else this.sfx('start', { v: v * .8 }); }
  g(n, v, k = .15) { this.L[n]?.g.gain.setTargetAtTime(v, this.c.currentTime, k); }
  // the street itself: city by day, crickets by night
  bed(hour, low = 1) { this.hr = hour; if (!this.c) return; const n = hour > 19 || hour < 5.3, late = hour > 22.5 || hour < 4.5; this.g('city', (late ? .1 : n ? .2 : .32) * low, .8); this.g('night', (late ? .2 : n ? .09 : 0) * low, 1.2); }
  soft(on) { if (this.c && this.sf !== on) { this.sf = on; this.duck.frequency.setTargetAtTime(on ? 700 : 18000, this.c.currentTime, .12); } }
  // ----- effects -----
  sfx(n, { v = 1, p = 1, pan = 0, d = 0, gap = .03 } = {}) { const c = this.c, b = this.buf.sfx, k = this.sp?.[n]; if (!c || !b || !k) return; const t = c.currentTime + d; if (!d && t - (this.last[n] || -9) < gap) return; this.last[n] = t; const s = c.createBufferSource(), g = c.createGain(); s.buffer = b; s.playbackRate.value = p; g.gain.value = v; s.connect(g); if (pan && c.createStereoPanner) { const q = c.createStereoPanner(); q.pan.value = pan; g.connect(q).connect(this.sg); } else g.connect(this.sg); s.start(t, k[0], k[1]); }
  any(a, o) { this.sfx(a[Math.random() * a.length | 0], o); }
  horn(p = 1) { if (p >= 1) return this.sfx('horn', { v: .8, gap: .2 }); this.any(['car', 'car2', 'horn2', 'truck'], { p: .95 + Math.random() * .12, v: .4, pan: Math.random() - .5, gap: .5 }); }
  click() { this.sfx('click', { v: .8, p: .95 + Math.random() * .1 }); } coin() { this.sfx('coin', { v: .8 }); } ping() { this.sfx('ping'); } win() { this.sfx('win'); } thud() { this.sfx('thud', { gap: .2 }); } crash() { this.sfx('crash'); } thunder() { this.sfx('thunder', { d: .4 + Math.random() }); } bark() { this.any(['bark', 'bark2'], { gap: .8, v: .8 }); }
  hush() { if (!this.c) return; for (const n of ['idle', 'rev', 'rain', 'wind']) this.g(n, 0); this.evg.gain.setTargetAtTime(0, this.c.currentTime, .1); }
  // engine note from speed through four gears, eased so the shifts are felt and not heard as jumps
  frame(v, gas, vmax, wx, ev, paused, x = {}) {
    if (!this.c) return; const t = this.c.currentTime, S = (p, a, k = .07) => p.setTargetAtTime(a, t, k), k = Math.min(1, Math.abs(v) / vmax), gr = Math.min(3, Math.floor(Math.sqrt(k) * 4)), lo = (gr / 4) ** 2, hi = ((gr + 1) / 4) ** 2, r = (k - lo) / (hi - lo); if (gr !== this.gr) { if (this.gr !== undefined && !paused && !ev && k > .03) this.sfx('kick', { v: .3, gap: .4 }); this.gr = gr; }
    const rpm = k < .015 ? .95 + gas * .45 : 1.05 + gr * .1 + r * .75 + gas * .12, w = Math.min(1, Math.max(0, (rpm - 1.05) / .75)), lv = paused ? .12 : .34 + gas * .22;
    if (this.L.idle) { S(this.L.idle.s.playbackRate, rpm, .1); S(this.L.rev.s.playbackRate, .62 + (rpm - 1) * .62, .1); this.g('idle', ev ? 0 : lv * Math.cos(w * 1.45), .1); this.g('rev', ev ? 0 : lv * .8 * Math.sin(w * 1.45), .1); } S(this.ef.frequency, 900 + gas * 1900 + k * 1500, .12);
    S(this.ev.frequency, 120 + k * 520); S(this.ev2.frequency, 363 + k * 1570); S(this.evg.gain, ev && !paused ? (k > .01 ? .015 + k * .04 + gas * .02 : 0) : 0, .15); this.g('wind', paused ? 0 : Math.max(0, k - .25) ** 1.5 * .55); this.g('rain', wx === 3 ? .5 : wx === 2 ? .28 : 0, .6);
    if (x.slide && !paused) this.sfx('screech', { v: .5, gap: 1.2, p: .92 + Math.random() * .16 }); if (x.flood > .12 && Math.abs(v) > 3 && !paused) this.sfx('splash', { v: .7, gap: .6, p: .9 + Math.random() * .2 });
  }
  // sounds of vehicles that really pass close by, plus the odd dog, rooster, bell and horn
  traffic(P, T) { if (!this.c) return; for (const o of T.v) { const dx = o.x - P.x, dy = o.y - P.y, d = Math.hypot(dx, dy), was = o.pd ?? 99; o.pd = d; if (o.v < 3 || d > 11 || was < 11 || this.c.currentTime < (o.pt || 0)) continue; o.pt = this.c.currentTime + 6; const rel = Math.abs(o.v - P.v * Math.cos(o.h - P.h)); if (rel < 2.5) continue; this.sfx(o.t === 'moto' || o.t === 'tricycle' ? 'pass2' : o.t === 'jeepney' || o.t === 'bus' || o.t === 'truck' ? 'pass' : 'pass3', { v: Math.min(.55, .2 + rel * .03), pan: Math.max(-.8, Math.min(.8, -(dx * Math.cos(P.h) - dy * Math.sin(P.h)) / 8)), p: .9 + Math.random() * .25, gap: .35 }); } }
  street(dt, hour) { this.bed(hour); this.at -= dt; if (this.at > 0) return; this.at = 6 + Math.random() * 10; const L = hour < 5 || hour > 21 ? ['bark', 'bark2', 'horn2'] : hour < 7.5 ? ['rooster', 'rooster', 'jeep', 'bark2', 'car'] : ['jeep', 'car', 'car2', 'horn2', 'truck', 'bark', hour % 6 < .4 ? 'bell' : 'car']; this.any(L, { v: .1 + Math.random() * .14, pan: Math.random() * 1.4 - .7, p: .94 + Math.random() * .12 }); }
}
