// Learn by doing: each step waits until the player has really done it.
import { $, ic, esc } from './ui.js';
export class Tutorial {
  constructor(g, ui, P, inp, touch) { Object.assign(this, { g, ui, P, inp, touch }); this.i = -1; this.v = 0; this.on = true; g.tut = this; const T = touch, S = this.steps = [
    { h: 'Umandar', p: T ? 'Hawakan ang malaking Gas sa kanan.' : 'Hawakan ang W o ang pataas na arrow para umandar.', k: ['W', '↑'], el: 'gas', f: dt => P.v > 3 ? dt / 1.2 : 0 },
    { h: 'Lumiko', p: T ? 'Pindutin nang matagal ang arrow sa kaliwa para lumiko.' : 'Pindutin ang A at D, o ang kaliwa at kanang arrow.', k: ['A', 'D', '←', '→'], el: 'knob', f: dt => Math.abs(inp.steer) > .25 && P.v > 1 ? dt / 1.2 : 0 },
    { h: 'Huminto', p: T ? 'Pindutin ang Preno hanggang tumigil ang motor.' : 'Pindutin ang S o Space hanggang tumigil ang motor.', k: ['S', 'Space'], el: 'brake', f: dt => Math.abs(P.v) < .6 && (inp.brake || this.v > 0) ? dt / .5 : 0 },
    { h: 'Umatras', p: T ? 'Habang nakahinto, pindutin ulit ang Preno para umatras.' : 'Habang nakahinto, pindutin ulit ang S o Space para umatras.', k: ['S', 'Space'], el: 'brake', f: dt => P.v < -.8 ? dt / .7 : 0 },
    { h: 'Mag-online', p: T ? 'Buksan ang Phone, tapos pindutin ang Mag-online.' : 'Buksan ang Phone gamit ang P, tapos pindutin ang Mag-online.', k: ['P'], el: 'bph', f: () => g.online || g.job ? 1 : 0, go: () => { ui.tab = 'jobs'; } },
    { h: 'Tanggapin ang booking', p: 'Nakasulat ang bayad, layo at pupuntahan. Pindutin ang Tanggapin.', k: ['Enter'], el: 'offer', f: () => g.job ? 1 : 0, go: () => { g.offerT = Math.min(g.offerT, 1); } },
    { h: 'Sundan ang mga arrow', p: 'Dalhin ka ng mga arrow sa kalsada at ng sulat sa itaas. Iwasan ang bangga.', el: 'nv', f: dt => !g.job ? -1 : this.st ? 1 : g.ds < 45 ? 1 : 0, bar: () => g.route ? Math.min(1, (g.rs || 0) / Math.max(1, g.route.len - 45)) : 0 },
    { h: 'Huminto sa bilog', p: 'Tumigil sa loob ng maliwanag na bilog para kunin ang order o pasahero.', el: 'brake', f: () => !g.job ? -2 : g.job.i > 0 || g.busy ? 1 : 0 },
    { h: 'Gasolina, gutom at lakas', p: 'Lalabas lang ito kapag mababa na. Magpa-gas, kumain at umuwi bago maubos. Ngayon, ihatid mo na!', el: 'bars', f: dt => g.busy ? 0 : dt / 8 }]; this.next(); }
  mark(on) { const s = this.steps[this.i]; if (s?.el) $(s.el)?.classList.toggle('hint', on); if (!on) document.querySelectorAll('.hint').forEach(e => e.classList.remove('hint')); }
  next(n = 1) { this.mark(false); if (this.i >= 0 && n > 0) this.g.audio.sfx('good'); this.i += n; this.v = 0; const s = this.steps[this.i]; if (!s) return this.end(true); s.go?.(); this.mark(true); const q = $('tut'); q.hidden = false; q.innerHTML = `<div class="bx"><h3>${esc(s.h)}</h3><p>${esc(s.p)}</p>${!this.touch && s.k ? `<div class="k">${s.k.map(k => `<kbd>${k}</kbd>`).join('')}</div>` : ''}<div class="pb"><i id="tub"></i></div><button>Laktawan ang tutorial</button></div>`; q.querySelector('button').onclick = () => this.end(); }
  tick(dt) { if (!this.on) return; const s = this.steps[this.i], d = s.f(dt); if (d < 0) return this.next(d === -1 ? -1 : -2); this.v += d; if (this.g.online) this.g.offerCd = 0; const b = $('tub'); if (b) b.style.width = (s.bar ? s.bar() : Math.min(1, this.v)) * 100 + '%'; if (this.v >= 1) this.next(); }
  show(v) { $('tut').hidden = !v || !this.on; }
  end(ok) { this.mark(false); this.on = false; $('tut').hidden = true; $('tut').innerHTML = ''; this.g.S.tut = 1; this.g.tut = null; this.g.save(); if (ok) { this.g.audio.sfx('level'); this.ui.toast('Handa ka na! Ingat sa kalsada, rider.', 'good'); } }
}
