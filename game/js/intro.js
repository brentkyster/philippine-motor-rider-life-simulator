// The opening film: 24 seconds of real gameplay footage with the sound of the street under it.
import * as THREE from 'three';
import { $, ic, esc } from './ui.js'; import { APPS } from './data.js';
const SH = [ // start, end, hour, weather, wet, speed, route offset, outfit, caption
  [0, 4, 5.75, 0, .5, 0, 0, 'food', 'Alas-singko pa lang ng umaga.'], [4, 8, 6.4, 0, .5, 0, 0, 'food', 'Gising na ang mga rider.'], [8, 12, 10.5, 0, 0, 12, 10, 'food', 'May naghihintay ng tanghalian,'], [12, 16, 15.5, 2, 1, 10, 40, 'ride', 'may humahabol sa oras,'], [16, 20, 19.4, 0, 1, 11, 20, 'ride', 'at may umaasang uuwi ka.'], [20, 21, 18.1, 0, 1, 5, 60, 'food', '', 'Sipag.'], [21, 22, 10, 0, 0, 14, 80, 'food', '', 'Diskarte.'], [22, 24.05, 18.3, 0, 1, 14, 95, 'food', '', 'Pangarap.']];
// what is heard in each shot: name, volume, delay, pan
const SND = [[['rooster', .7, .5, -.3], ['bark', .3, 2.4, .5]], [['kick', .6, .05, 0], ['start', 1, .3, 0]], [['jeep', .35, .6, -.5], ['pass', .5, 1.6, .4]], [['thunder', .5, 0, 0], ['horn2', .3, 2.2, .5]], [['pass3', .5, .3, -.4], ['car', .3, 2, .6]], [['pass2', .6, 0, .3]], [['horn', .5, .15, 0]], [['pass2', .7, .4, -.4], ['win', .5, 1.2, 0]]];
export async function playIntro({ stage, W, P, T, audio, look }) {
  const o = { x: P.x, y: P.y, h: P.h }; let R = null; for (let i = 0; i < 14 && !R; i++) { const a = P.h + (i & 1 ? 1 : -1) * i * .3, r = W.route(P.x, P.y, P.x + Math.sin(a) * 420, P.y + Math.cos(a) * 420, Math.sin(P.h), Math.cos(P.h)); if (r && r.len > 240) R = r; }
  const at = s => { if (!R) return [o.x, o.y, o.h]; s = Math.max(0, Math.min(R.len - 1, s)); let i = 0; while (i < R.cum.length - 2 && R.cum[i + 1] < s) i++; const a = R.pts[i], b = R.pts[i + 1], l = R.cum[i + 1] - R.cum[i] || 1, t = (s - R.cum[i]) / l, dx = (b[0] - a[0]) / l, dy = (b[1] - a[1]) / l; return [a[0] + (b[0] - a[0]) * t - dy * 1.5, a[1] + (b[1] - a[1]) * t + dx * 1.5, Math.atan2(dx, dy)]; };
  const box = document.createElement('div'); box.id = 'cine'; box.innerHTML = `<button class="btn w sk">${esc('Laktawan')} <kbd>Esc</kbd></button><div class="x"></div>`; document.body.append(box); const lay = box.querySelector('.x'); let cur = -1, t = 0, end, app = '', s0 = 0; const done = new Promise(r => end = r);
  audio.start(); audio.hush(); const w0 = performance.now();
  let skip = false; const stop = () => { skip = true; end(); }; box.querySelector('.sk').onclick = stop; const kd = e => { if (['Escape', 'Enter', ' '].includes(e.key)) { e.preventDefault(); stop(); } }; addEventListener('keydown', kd);
  const v = new THREE.Vector3(), cam = stage.cam; let ph = 0;
  const film = {
    get hour() { return this.s[2]; }, get wx() { return this.s[3]; }, s: SH[0],
    step(dt) {
      t = (performance.now() - w0) / 1000; if (t >= 24) { end(); t = 23.99; } let i = SH.findIndex(s => t < s[1]); if (i < 0) i = SH.length - 1; const s = this.s = SH[i];
      if (i !== cur) { cur = i; stage.cl = s[3] ? .95 : .25; stage.wet = s[4]; if (app !== s[7]) { app = s[7]; P.dress(look(app)); } lay.innerHTML = `<div class="fl1" style="opacity:.8"></div>${s[8] ? `<div class="cp">${esc(s[8])}</div>` : `<div class="hit">${esc(s[9])}</div>`}`; s0 = s[6]; ph = 0; audio.bed(s[2]); for (const [n, v, d, pan] of SND[i]) audio.sfx(n, { v, d, pan, gap: 0 }); }
      stage.wet = s[4]; const u = this.u = (t - s[0]) / (s[1] - s[0]), sp = s[5] || (i === 1 && u > .72 ? (u - .72) * 22 : 0); s0 += sp * dt; const [x, y, h] = at(s0), dh = Math.atan2(Math.sin(h - P.h), Math.cos(h - P.h)), jump = Math.hypot(x - P.x, y - P.y) > 4; P.x = x; P.y = y; P.h = jump ? h : P.h + dh * Math.min(1, dt * 6); P.camH = P.h; P.v = sp; P.park = sp < .1 ? 1 : 0; P.ln += ((jump ? 0 : Math.max(-.4, Math.min(.4, dh * 1.6))) - P.ln) * Math.min(1, dt * 5); P.spin = (P.spin || 0) + sp * dt / .28; P.on = 1; audio.frame(sp, sp > 4 && u < .7 ? .7 : 0, 22, s[3], false, i === 0); return Math.max(0, Math.min(1, (sp - 8) / 12));
    },
    camera() {
      const u = this.u, i = cur, f = [Math.sin(P.h), Math.cos(P.h)], r = [Math.cos(P.h), -Math.sin(P.h)], set = (a, b, y, la, lb, ly, fov) => { cam.position.set(P.x + f[0] * a + r[0] * b, y, P.y + f[1] * a + r[1] * b); v.set(P.x + f[0] * la + r[0] * lb, ly, P.y + f[1] * la + r[1] * lb); cam.up.set(0, 1, 0); cam.lookAt(v); cam.fov = fov * (cam.aspect < 1 ? 1.35 : 1); cam.updateProjectionMatrix(); }, e = u * u * (3 - 2 * u);
      if (i === 0) set(-30 + e * 17, 1 - e * 1.5, 24 - e * 17, 30, 0, 4 - e * 2, 52); if (i === 1) set(2.5 - e * .7, 1.5 - e * 2.6, .36 + e * .3, .1, 0, .75, 40); if (i === 2) set(.9 - e * 1.8, 3.3, .85 + e * .35, .1, 0, .95, 46); if (i === 3) set(4.6 - e, -1.2 + e * 2.2, .75, 0, 0, 1.05, 42); if (i === 4) set(-4.4 - e * 5, .7, 1.1 + e * 3.4, 12, 0, 1.6 + e * 1.2, 58); if (i === 5) set(1.7 - u * .25, .75, 1.45, 0, .05, 1.42, 34); if (i === 6) set(.9, 1.5, .28, .45, 0, .42, 44); if (i === 7) set(5.5 - u * 9, -2.2, .45, 0, 0, 1, 50);
    },
  };
  film.done = done.then(() => { removeEventListener('keydown', kd); box.remove(); P.put(o.x, o.y, o.h); P.v = 0; P.park = 1; audio.hush(); return skip; }); return film;
}
