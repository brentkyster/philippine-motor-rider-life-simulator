// A live body rig on top of the baked skeletons: walks and idles come from the motion clips, while reaching,
// carrying, sitting, climbing and eating are solved every frame with two-bone IK.
import * as THREE from 'three';
import * as A from './assets.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), Q = () => new THREE.Quaternion();
const NAMES = ['hips', 'spine', 'chest', 'neck', 'head', 'uL', 'lL', 'hL', 'uR', 'lR', 'hR', 'tL', 'kL', 'fL', 'tR', 'kR', 'fR'], PAR = [-1, 0, 1, 2, 3, 2, 5, 6, 2, 8, 9, 0, 11, 12, 0, 14, 15], I = Object.fromEntries(NAMES.map((n, i) => [n, i]));
const RIGS = {};
// Rest joints are not stored with the clips, but parent and child agree on where a joint is in every baked pose:
// (Rp - Rc) J = tc - tp. Least squares over all rows recovers them exactly.
function rig(who) {
  if (RIGS[who]) return RIGS[who]; const d = A.bones(who).image.data, rows = d.length / (17 * 12), m = (r, b) => d.subarray((r * 17 + b) * 12, (r * 17 + b) * 12 + 12), J = [];
  for (let b = 1; b < 17; b++) {
    const N = new THREE.Matrix3().set(1e-6, 0, 0, 0, 1e-6, 0, 0, 0, 1e-6), e = N.elements, y = [0, 0, 0]; for (let r = 0; r < rows; r++) { const p = m(r, PAR[b]), c = m(r, b); for (let i = 0; i < 3; i++) { const a = [0, 1, 2].map(k => p[i * 4 + k] - c[i * 4 + k]), t = c[i * 4 + 3] - p[i * 4 + 3]; for (let j = 0; j < 3; j++) { y[j] += a[j] * t; for (let k = 0; k < 3; k++) e[k * 3 + j] += a[j] * a[k]; } } }
    J[b] = V(...y).applyMatrix3(N.invert());
  }
  J[0] = V(0, .94, J[1].z); const q = [], h = [], M = new THREE.Matrix4(); for (let r = 0; r < rows; r++) { q[r] = []; for (let b = 0; b < 17; b++) { const a = m(r, b); M.set(a[0], a[1], a[2], 0, a[4], a[5], a[6], 0, a[8], a[9], a[10], 0, 0, 0, 0, 1); q[r][b] = Q().setFromRotationMatrix(M); } const a = m(r, 0); h[r] = V(J[0].x * a[0] + J[0].y * a[1] + J[0].z * a[2] + a[3], J[0].x * a[4] + J[0].y * a[5] + J[0].z * a[6] + a[7], J[0].x * a[8] + J[0].y * a[9] + J[0].z * a[10] + a[11]); }
  const L = (a, b) => J[I[a]].distanceTo(J[I[b]]); return RIGS[who] = { J, q, h, arm: [L('uL', 'lL'), L('lL', 'hL')], leg: [L('tL', 'kL'), L('kL', 'fL')], off: J.map((j, b) => PAR[b] < 0 ? V() : j.clone().sub(J[PAR[b]])) };
}
const t1 = V(), t2 = V(), t3 = V(), t4 = V(), qa = Q(), qb = Q(), E = new THREE.Euler();
const ease = k => k * k * (3 - 2 * k);
export class Actor {
  // look: {shirt, pants, helmet: colour of a full-face helmet, half: colour of a passenger helmet}
  constructor(parent, who, { shirt = '#8c2f2b', pants = '#33496b', helmet, half, shadow = true } = {}) {
    this.who = who; this.r = rig(who); this.g = new THREE.Group(); parent.add(this.g); this.d = new Float32Array(17 * 12); this.tex = new THREE.DataTexture(this.d, 51, 1, THREE.RGBAFormat, THREE.FloatType); this.R = NAMES.map(() => Q()); this.H = V(0, .94, 0); this.P = NAMES.map(() => V()); this.fR = null; this.t = 0; this.items = []; this.h = 0; this.th = 0;
    this.mats = []; const mk = (n, t, u) => { const m = new THREE.Mesh(A.geo(n), A.mat(n, { skin: who, t1: t, t2: u })), k = m.customDepthMaterial = A.depth(who, false); for (const x of [m.material, k]) { x.userData.u.bT.value = this.tex; this.mats.push(x); } m.castShadow = shadow; m.frustumCulled = false; this.g.add(m); return m; };
    this.body = mk(who, shirt, pants); if (helmet) this.lid = mk('helmet', helmet, '#ffffff'); if (half) { this.lid = mk('halfface', half, '#ffffff'); this.lid.visible = false; } this.do(() => ({ clip: 'idle', ph: this.t * .12 }), 0); this.update(0);
  }
  at(x, z, h = this.h, y = 0) { this.g.position.set(x, y, z); this.h = this.th = h; this.g.rotation.set(0, h, 0); return this; }
  face(x, z) { this.th = Math.atan2(x - this.g.position.x, z - this.g.position.z); return this; }
  // switch to a new motion, melting out of whatever the body is doing now
  do(fn, fade = .32) { if (fade) { this.fR = this.R.map(q => q.clone()); this.fH = this.H.clone(); this.ft = 0; this.fd = fade; } else this.fR = null; this.fn = fn; this.t = 0; return this; }
  still(s, fade) { return this.do(() => s, fade); }
  idle(o = {}) { return this.do(t => ({ clip: 'idle', ph: t * .12, ...o }), o.fade ?? .32); }
  hold(obj, side, off = [0, -.06, 0], free) { this.items = this.items.filter(i => i.obj !== obj); this.items.push({ obj, b: I['h' + side], s: side === 'L' ? 1 : -1, off, free }); if (obj.parent !== this.g) this.g.add(obj); obj.visible = true; return obj; }
  drop(obj) { this.items = this.items.filter(i => i.obj !== obj); return obj; }
  bone(n, off = [0, 0, 0]) { return V(...off).applyQuaternion(this.R[I[n]]).add(this.P[I[n]]); }
  fk() { const { R, P, r } = this; P[0].copy(this.H); for (let b = 1; b < 17; b++) P[b].copy(r.off[b]).applyQuaternion(R[PAR[b]]).add(P[PAR[b]]); }
  limb(a, b, c, tg, len, pole, dir) { // aim a two-bone chain at tg
    const { R, P, r } = this, s = P[a], d = t1.copy(tg).sub(s), L = Math.max(.12, Math.min(d.length(), (len[0] + len[1]) * .995)), u = d.normalize(), x = (len[0] ** 2 - len[1] ** 2 + L * L) / (2 * L), h = Math.sqrt(Math.max(0, len[0] ** 2 - x * x)), p = t2.copy(pole).addScaledVector(u, -pole.dot(u)).normalize(), mid = t3.copy(s).addScaledVector(u, x).addScaledVector(p, h), end = t4.copy(s).addScaledVector(u, L);
    R[a].setFromUnitVectors(qv(r.off[b]), mid.clone().sub(s).normalize()); R[b].setFromUnitVectors(qv(r.off[c]), end.clone().sub(mid).normalize()); if (dir) R[c].setFromUnitVectors(qv(dir[0]), dir[1].clone().normalize()); else R[c].copy(R[b]);
  }
  update(dt) {
    this.t += dt; { let d = this.th - this.h; d = Math.atan2(Math.sin(d), Math.cos(d)); this.h += d * Math.min(1, dt * 7); this.g.rotation.y = this.h; } const s = this.fn(this.t), { R, r, H } = this, pit = s.pitch || 0, tw = s.twist || 0, rl = s.roll || 0;
    if (s.clip) { const [a, b, f] = A.phase(this.who, s.clip, s.ph || 0); for (let i = 0; i < 17; i++) R[i].copy(r.q[a][i]).slerp(r.q[b][i], f); H.copy(r.h[a]).lerp(r.h[b], f); if (s.dy) H.y += s.dy; } else { for (const q of R) q.identity(); H.set(...s.H); if (s.tilt) R[0].setFromEuler(E.set(s.tilt, s.turn || 0, 0)); }
    qa.setFromEuler(E.set(pit, tw, rl, 'YXZ')); qb.identity().slerp(qa, .5); R[1].premultiply(qb); for (const b of [2, 3, 5, 6, 7, 8, 9, 10]) R[b].premultiply(qa); R[4].premultiply(qb.identity().slerp(qa, .55)); R[4].premultiply(qa.setFromEuler(E.set(s.nod || 0, s.look || 0, s.cock || 0, 'YXZ'))); this.fk();
    const mouth = this.bone('head', [0, .02, .12]);
    for (const k of ['L', 'R']) { const T = s[k], sg = k === 'L' ? 1 : -1, m = s[k + 'm'] || 0; if (!T && !m) continue; const g = T ? V(...T) : V(sg * .22, 1.0, .25), o = s[k + 'o'] || [sg * .035, -.05, .15]; if (m) g.lerp(t4.copy(mouth).add(V(...o)), m); const pole = s[k + 'p'] ? V(...s[k + 'p']) : V(sg * .75, -.75, -.35), dir = s[k + 'd'] ? V(...s[k + 'd']) : g.y > 1.72 ? V(-sg * .15, 1, .05) : V(-sg * .12, -.12, 1); if (m) dir.normalize().lerp(mouth.clone().sub(g).normalize(), m); this.limb(I['u' + k], I['l' + k], I['h' + k], g, r.arm, pole, [V(sg, 0, 0), dir]); }
    for (const k of ['L', 'R']) { const T = s['F' + k]; if (!T) continue; const sg = k === 'L' ? 1 : -1; this.limb(I['t' + k], I['k' + k], I['f' + k], V(...T), r.leg, s['K' + k] ? V(...s['K' + k]) : V(sg * .18, .3, 1), [V(0, 0, 1), s.toe ? V(...s.toe) : V(sg * .1, 0, 1)]); }
    if (this.fR) { this.ft += dt; const k = Math.min(1, this.ft / this.fd); if (k >= 1) this.fR = null; else { const e = ease(k); for (let i = 0; i < 17; i++) R[i].copy(qa.copy(this.fR[i]).slerp(R[i], e)); H.lerpVectors(this.fH, H, e); } }
    this.fk(); const M = new THREE.Matrix4(); for (let b = 0; b < 17; b++) { M.makeRotationFromQuaternion(R[b]); const e = M.elements, j = r.J[b], p = this.P[b], o = b * 12; for (let i = 0; i < 3; i++) { this.d[o + i * 4] = e[i]; this.d[o + i * 4 + 1] = e[4 + i]; this.d[o + i * 4 + 2] = e[8 + i]; this.d[o + i * 4 + 3] = p.getComponent(i) - (e[i] * j.x + e[4 + i] * j.y + e[8 + i] * j.z); } } this.tex.needsUpdate = true;
    for (const it of this.items) { const p = V(it.s * .085, 0, 0).applyQuaternion(R[it.b]).add(this.P[it.b]); it.obj.position.set(p.x + it.off[0], p.y + it.off[1], p.z + it.off[2]); if (it.free) it.obj.quaternion.copy(R[it.b]); }
  }
  dispose() { this.g.removeFromParent(); this.tex.dispose(); for (const m of this.mats) m.dispose(); }
}
const Vq = V(), qv = v => Vq.copy(v).normalize().clone();
export { ease };
