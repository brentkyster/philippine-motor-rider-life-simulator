// Philippine roads: worn asphalt and jointed concrete that follow the lane, real lane paint, medians with
// black-and-yellow kerbs, concrete barriers, footbridges, MRT-style piers, billboards and green guide signs.
import { paintGround } from './ground.js'; import * as THREE from 'three'; import { buildRail, buildSky } from './elevated.js'; import { B, loadAtlas } from './pinoy.js'; import { canvasTex } from './facade.js';
const hash = (x, y) => { let h = Math.imul(x * 374761393 + y * 668265263 | 0, 1274126177); return ((h ^ h >>> 16) >>> 0) / 4294967296; };
const nameHash = s => { let h = 7; for (let i = 0; i < s.length; i++) h = Math.imul(h, 31) + s.charCodeAt(i) | 0; return hash(h, 3); };
export const loadRoad = () => loadAtlas('tex/high.json', 'h.');
// 0 lots, 1 green, 2 walk, 3 kerb, 4 concrete slabs, 5 asphalt, 6 paint
export const isAsphalt = e => (e.c < 2 || !e.br && nameHash(e.name || 'x' + e.id) < (e.c === 2 ? .55 : .25));

// is a point on the pavement of another road?
export const onRoad = (W, x, y, self, g = 0, f) => { let hit = null; W.segG.near(x, y, 12, s => { if (s.e === self || (f && !f(s.e)) || (s.e.hi && !self?.hi)) return; const t = Math.max(0, Math.min(1, ((x - s.ax) * s.dx + (y - s.ay) * s.dy) / (s.l * s.l || 1))); if (Math.hypot(x - s.ax - t * s.dx, y - s.ay - t * s.dy) < s.e.w / 2 + g) { hit = s.e; return true; } }); return hit; };

// divided roads: note the gap to the opposite carriageway on the left
export function prepMedians(W) {
  for (const e of W.edges) {
    e.med = 0; if (e.hi || !e.ow || e.c > 2 || e.rp || e.len < 14) continue; let n = 0, sum = 0; for (const k of [.25, .5, .75]) {
      const [x, y, dx, dy] = W.at(e, e.len * k); let best = 99; W.segG.near(x, y, 34, s => { if (s.e === e || !s.e.ow || s.e.c > 2 || s.e.rp || s.e.br !== e.br) return; const d = (s.dx * dx + s.dy * dy) / (s.l || 1); if (d > -.86) return; const t = ((x - s.ax) * s.dx + (y - s.ay) * s.dy) / (s.l * s.l || 1); if (t < -.05 || t > 1.05) return; const qx = s.ax + t * s.dx - x, qy = s.ay + t * s.dy - y, lat = qx * dy - qy * dx; if (lat < 2) return; const gap = lat - e.w / 2 - s.e.w / 2; if (gap < best) { best = gap; } });
      if (best > .3 && best < 22) { n++; sum += best; }
    } if (n > 1) e.med = sum / n;
  }
}

// kerbs, barriers, lamps and warning signs, placed as streamed props
export function prepFurniture(W, put) {
  const N = W.nodes, taken = new Map(), key = (x, y) => Math.floor(x / 2) * 9973 + Math.floor(y / 2), busy = (x, y) => { for (let i = -1; i < 2; i++) for (let j = -1; j < 2; j++) if (taken.has(key(x + i * 2, y + j * 2))) return true; return false; };
  buildRail(W); buildSky(W); const piers = W.piers;
  for (const e of W.edges) {
    const m0 = N[e.a].arms > 2 ? e.w * .5 + 7 : 2, m1 = e.len - (N[e.b].arms > 2 ? e.w * .5 + 7 : 2);
    if (e.med) {
      const wide = e.med > 3.2, t = wide ? 'h_kerb' : 'h_bar', off = -(e.w / 2 + (wide ? .28 : Math.min(.45, e.med / 2))); let k = 0;
      for (let s = m0 + 2; s < m1; s += 4, k++) {
        const [x, y, dx, dy] = W.at(e, s), a = Math.atan2(dx, dy), px = x - dy * off, py = y + dx * off; if (onRoad(W, px, py, e, -.1)) continue; if (!wide && busy(px, py)) continue; if (!wide) taken.set(key(px, py), 1);
        put(t, px, py, a, 1); for (const q of [-1.4, 0, 1.4]) W.colG.add(px + dx * q, py + dy * q, [px + dx * q, py + dy * q, .3]);
        const gx = x + dy * (e.w / 2 + e.med / 2), gy = y - dx * (e.w / 2 + e.med / 2), first = !busy(gx, gy);
        if (wide && first && !piers.some(p => Math.hypot(p[0] - gx, p[1] - gy) < 3)) { taken.set(key(gx, gy), 1); if (k % 9 === 4) put('h_lamp2', gx, gy, a, 1, .2); else if (k % 9 === 0 && hash(e.id, k) < .5) put('h_tawid', gx, gy, a, 1); else if (k % 9 !== 5) put(k % 3 ? 'h_plant' : 'bush', gx, gy, a + (k % 3 ? 0 : hash(k, 2) * 6), k % 3 ? 1 : .5); }
        else if (!wide && k % 9 === 4) put('h_lamp2', px, py, a, 1);
      }
    }
    if (e.br && !e.hi && e.c < 4) for (const sd of [-1, 1]) for (let s = 1.5; s < e.len - 1; s += 4) { const [x, y, dx, dy] = W.at(e, s), o = (e.w / 2 + .2) * sd, px = x - dy * o, py = y + dx * o; if (onRoad(W, px, py, e, -.1)) continue; put('h_par', px, py, Math.atan2(dx, dy), 1); for (const q of [-1.4, 0, 1.4]) W.colG.add(px + dx * q, py + dy * q, [px + dx * q, py + dy * q, .3]); }
    if (e.br || e.c > 3 || e.rp) continue; const pink = hash(W.area.id.length, 4) < .5 ? 'h_fpink' : 'h_fgreen';
    for (const sd of e.med ? [1] : [-1, 1]) {
      const at = (s, g) => { const [x, y, dx, dy] = W.at(e, s), o = (e.w / 2 + g) * sd; return [x - dy * o, y + dx * o, dx, dy]; };
      // steel railings keep people off the kerb near busy corners
      if (e.c < 2 && e.len > 60) for (const [n, s0, d] of [[N[e.a], e.w * .5 + 9, 1], [N[e.b], e.len - e.w * .5 - 9, -1]]) if (n.arms > 2) for (let k = 0; k < 4; k++) { const [x, y, dx, dy] = at(s0 + d * k * 2.4, .55); if (!W.free(x, y, .3)) break; put(pink, x, y, Math.atan2(dx, dy), 1); W.colG.add(x, y, [x, y, .5]); W.colG.add(x + dx, y + dy, [x + dx, y + dy, .5]); }
      for (let s = 20 + hash(e.id, sd + 3) * 30; s < e.len - 14; s += 34 + hash(e.id, s | 0) * 46) { const q = hash(e.id * 3 + sd, s | 0), [x, y, dx, dy] = at(s, .75), t = q < .2 ? 'h_notow' : q < .36 ? 'h_speed' : q < .5 && e.c < 3 ? 'h_sakay' : q < .62 ? 'h_hydr' : q < .72 ? 'h_umihi' : q < .82 ? 'h_bins' : ''; if (!t || !W.free(x, y, .35)) continue; put(t, x, y, Math.atan2(-dx * sd, -dy * sd), 1); W.colG.add(x, y, [x, y, .2]); }
    }
  }
  // sidewalk diggings, police checkpoints and traffic enforcers
  const R = W.R, L = W.edges.filter(e => e.main && !e.br && !e.rp && e.len > 70), pick = (c0, c1, n, f, d) => { const o = []; for (let g = 0; g < 500 && o.length < n; g++) { const e = L[R() * L.length | 0]; if (!e || e.c < c0 || e.c > c1) continue; const s = 28 + R() * (e.len - 56), [x, y, dx, dy] = W.at(e, s), g0 = o.every(q => Math.hypot(q[0] - x, q[1] - y) > d); if (g0 && Math.abs(x) < 1400 && Math.abs(y) < 1400 && f(e, s, x, y, dx, dy)) o.push([x, y]); } };
  pick(1, 3, 7, (e, s) => { const P = []; for (let k = -3; k < 4; k++) { const [x, y, dx, dy] = W.at(e, s + k * 1.9), o = e.w / 2 + .5; P.push([x - dy * o, y + dx * o, dx, dy]); } if (!P.every(q => W.free(q[0], q[1], .3))) return false; P.forEach(([x, y, dx, dy], k) => { put(k % 6 ? 'h_plas' : 'h_cone', x, y, Math.atan2(dx, dy) + (R() - .5) * .16, 1); W.colG.add(x, y, [x, y, .7]); }); const [x, y, dx, dy] = P[0]; put('h_works', x - dx * 1.6 - dy * .5, y - dy * 1.6 + dx * .5, Math.atan2(-dx, -dy), 1); put('h_heap', P[3][0] - P[3][3] * 1.5, P[3][1] + P[3][2] * 1.5, R() * 6, 1); return true; }, 260);
  W.officers = []; W.checks = []; pick(1, 3, 5, (e, s) => { const [x, y, dx, dy] = W.at(e, s), o = e.w / 2, q = (f, r) => [x + dx * f - dy * (o + r), y + dy * f + dx * (o + r)], a = Math.atan2(dx, dy); for (const [f, r, g] of [[-14, .7, .4], [0, 1.9, 1.3], [7, 1.3, 1], [-5, .8, .4]]) { const c = q(f, r); if (!W.free(c[0], c[1], g)) return false; } const P = (t, f, r, an, c = 0) => { const k = q(f, r); put(t, k[0], k[1], an, 1, c); }; P('h_chk', -14, .7, a + Math.PI, .3); P('h_tent', 0, 1.95, a, .2); P('suv', 7, 1.3, a, 1.1); P('h_siren', 7, 1.3, a); for (let k = -4; k < 5; k++) P('h_cone', k * 2.2 - 1, .25, k); W.officers.push([...q(-4, .55), a + Math.PI, 'pnp'], [...q(1.5, .9), a - 1.6 + Math.PI, 'pnp']); W.checks.push({ x, y, e, s, id: W.checks.length }); return true; }, 420);
  for (const g of W.signals) { const c = Math.min(...g.app.map(a => a.e.c)); if (!g.app.length || hash(g.x | 0, g.y | 0) > (c < 2 ? .75 : .4)) continue; const a = g.app[hash(g.y | 0, 9) * g.app.length | 0], o = a.e.w / 2 + .75; g.off = 1; W.officers.push([a.x + a.dx * 2.2 - a.dy * o, a.y + a.dy * 2.2 + a.dx * o, Math.atan2(-a.dx, -a.dy), 'mmda']); }
}

export function buildGround(W) {
  const S = 400, L = Array.from({ length: 7 }, () => new Map()), bin = (l, x, y) => { const k = Math.floor(x / S) * 100 + Math.floor(y / S), m = L[l]; let b = m.get(k); if (!b) m.set(k, b = { p: [], c: [], u: [] }); return b; }, col = {}, C = h => col[h] ||= new THREE.Color(h).toArray();
  const tri = (b, pts, c, us = .16, vs = us) => { for (const [x, y] of pts) { b.p.push(x, 0, y); b.c.push(...c); b.u.push(x * us, y * vs); } };
  const quad = (b, a, q, w, c) => { const dx = q[0] - a[0], dy = q[1] - a[1], l = Math.hypot(dx, dy) || 1, nx = -dy / l * w / 2, ny = dx / l * w / 2; const A = [a[0] + nx, a[1] + ny], B = [q[0] + nx, q[1] + ny], D = [q[0] - nx, q[1] - ny], E = [a[0] - nx, a[1] - ny]; tri(b, [A, B, D, A, D, E], c); };
  const disc = (b, p, r, c, us, vs) => { const n = r > 3 ? 14 : 10; for (let i = 0; i < n; i++) { const a = i / n * 6.2832, d = (i + 1) / n * 6.2832; tri(b, [p, [p[0] + Math.cos(a) * r, p[1] + Math.sin(a) * r], [p[0] + Math.cos(d) * r, p[1] + Math.sin(d) * r]], c, us, vs); } };
  const E = 2600, gc = C(W.area.id === 'baguio' ? '#8f9a78' : '#bdb6a8'), g0 = { p: [], c: [], u: [] }; tri(g0, [[-E, -E], [E, -E], [E, E], [-E, -E], [E, E], [-E, E]], gc, .026); W.addGround(g0, 0);
  const poly = (p, c, l) => { const v = p.map(q => new THREE.Vector2(q[0], q[1])), b = { p: [], c: [], u: [] }; for (const f of THREE.ShapeUtils.triangulateShape(v, [])) tri(b, f.map(i => p[i]), c); W.addGround(b, l); };
  for (const g of W.greenP) poly(g.p, C(['#7f9a58', '#b9744f', '#6d8a50', '#90a06c', '#d8c79a'][g.k]), 1); water(W);
  const side = C('#d9d4c9'), curb = C('#e2ddd2'), gut = C('#4a4844');
  const rib = (l, e, w, c) => { const p = e.p; for (let i = 0; i + 1 < p.length; i++) { const b = bin(l, (p[i][0] + p[i + 1][0]) / 2, (p[i][1] + p[i + 1][1]) / 2); quad(b, p[i], p[i + 1], w, c); disc(b, p[i], w / 2, c); } const q = p[p.length - 1]; disc(bin(l, q[0], q[1]), q, w / 2, c); };
  // pavement with mitred bends; u counts lanes, v runs along the road
  const lane = (l, e, c) => {
    const p = e.p, n = p.length, h = e.w / 2, U = Math.max(1, Math.round(e.w / 3.4)) / 2, o = Math.floor(nameHash(e.name || '') * 2) / 2, D = [], P = []; for (let i = 0; i + 1 < n; i++) { const a = p[i], b = p[i + 1], k = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; D.push([(b[0] - a[0]) / k, (b[1] - a[1]) / k]); }
    for (let i = 0; i < n; i++) { const a = D[Math.max(0, i - 1)], b = D[Math.min(n - 2, i)]; let mx = -(a[1] + b[1]), my = a[0] + b[0]; const m = Math.hypot(mx, my) || 1; mx /= m; my /= m; const cs = Math.max(.45, mx * -b[1] + my * b[0]), r = h / cs; P.push([p[i][0] + mx * r, p[i][1] + my * r, p[i][0] - mx * r, p[i][1] - my * r]); }
    for (let i = 0; i + 1 < n; i++) { const b = bin(l, (p[i][0] + p[i + 1][0]) / 2, (p[i][1] + p[i + 1][1]) / 2), A = P[i], Z = P[i + 1], v0 = e.cum[i] / 13.6, v1 = e.cum[i + 1] / 13.6; for (const [x, y, u, v] of [[A[0], A[1], U, v0], [Z[0], Z[1], U, v1], [Z[2], Z[3], 0, v1], [A[0], A[1], U, v0], [Z[2], Z[3], 0, v1], [A[2], A[3], 0, v0]]) { b.p.push(x, 0, y); b.c.push(...c); b.u.push(u + o, v); } if (i) { const q = D[i - 1], d = D[i]; if (q[0] * d[0] + q[1] * d[1] < .8) disc(b, p[i], h, c, 1 / 6.8, 1 / 13.6); } }
  };
  for (const r of W.paths) r.p.length > 1 && rib(2, r, 4, C('#c8b9a0'));
  const srt = W.edges.filter(e => !e.hi || (e.ext && rib(2, e, e.w + 4, side), false)).sort((a, b) => b.c - a.c), as = e => isAsphalt(e) ? 5 : 4, tone = e => { const k = nameHash((e.name || '') + e.c), v = isAsphalt(e) ? .86 + k * .34 : .8 + k * .26; return [v, v, v * (1 - k * .03)]; };
  for (const e of srt) if (e.c < 5) { if (!e.br) rib(2, e, e.w + (e.c < 3 ? 5.8 : 4), side); rib(3, e, e.w + .5, curb); rib(3, e, e.w + .12, gut); }
  for (const n of W.nodes) { let w = 0, best = null; for (const [i] of [...n.out, ...n.in]) { const e = W.edges[i]; if (!e.hi && e.w > w) { w = e.w; best = e; } } if (best) disc(bin(as(best), n.x, n.y), [n.x, n.y], w / 2, tone(best), 1 / 6.8, 1 / 13.6); }
  for (const e of srt) lane(as(e), e, tone(e));

  paintGround(W, bin, tri);
  // paint
  const wh = C('#d9d6cc'), ye = C('#c99a34'), N = W.nodes, M = 6, seg = (e, s, off, len, w, c) => { const [x, y, dx, dy] = W.at(e, s), h = len / 2; quad(bin(M, x, y), [x - dx * h - dy * off, y - dy * h + dx * off], [x + dx * h - dy * off, y + dy * h + dx * off], w, c); };
  for (const e of W.edges) {
    if (e.c > 3 || e.hi) continue; const a0 = N[e.a].arms > 2 ? e.w * .5 + 5 : 0, a1 = e.len - (N[e.b].arms > 2 ? e.w * .5 + 5 : 0), clear = (s, off, f, g = -.25) => { const [x, y, dx, dy] = W.at(e, s); return !onRoad(W, x - dy * off, y + dx * off, e, g, f); };
    const dash = (off, c, on, gap, w, f) => { for (let s = a0; s + on < a1; s += on + gap) if (!f || f(s + on / 2, off)) seg(e, s + on / 2, off, on, w, c); }, lower = (s, off) => clear(s, off, q => q.c < 4 && q.id < e.id), any = (s, off) => clear(s, off, q => q.c < 4);
    if (e.ow) { const n = Math.max(1, Math.round(e.w / 3.4)); for (let k = 1; k < n; k++) dash(e.w * (k / n - .5), wh, 3, e.c < 2 ? 6 : 4.5, .15, lower); }
    else if (e.c < 2) { dash(.16, ye, 6, .01, .13, any); dash(-.16, ye, 6, .01, .13, any); dash(e.w * .25, wh, 3, 4.5, .15, any); dash(-e.w * .25, wh, 3, 4.5, .15, any); } else dash(0, e.c === 2 ? ye : wh, 3, 4.5, .14, any);
    if (e.c < 3) for (const sd of [-1, 1]) { dash(sd * (e.w / 2 - .4), sd < 0 && e.ow ? ye : wh, 6, .01, .14, any); if (!e.br && !(sd < 0 && e.med)) for (let s = a0, k = 0; s + 1.4 < a1; s += 1.4, k++) { const o = (e.w / 2 + .13) * sd; if (any(s + .7, o)) seg(e, s + .7, o, 1.4, .24, k & 1 ? C('#55534f') : C('#c2a24c')); } }
    // direction arrows ahead of the stop line
    if (e.c < 3 && e.len > 46) for (const d of e.ow ? [1] : [1, -1]) { const n = N[d > 0 ? e.b : e.a]; if (n.arms < 3) continue; const k = e.ow ? Math.max(1, Math.round(e.w / 3.4)) : Math.max(1, Math.round(e.w / 6.8)), lw = (e.ow ? e.w : e.w / 2) / k; for (let i = 0; i < k; i++) { const off = e.ow ? (i + .5) * lw - e.w / 2 : ((i + .5) * lw) * d, s0 = d > 0 ? e.len - e.w * .5 - 19 : e.w * .5 + 19; if (!lower(s0, off)) continue; const [x, y, ex, ey] = W.at(e, s0), fx = ex * d, fy = ey * d, rx = -fy, ry = fx, q = (f, r) => [x - ey * off + fx * f + rx * r, y + ex * off + fy * f + ry * r], b = bin(M, x, y); const turn = i === k - 1 ? 1 : i === 0 && k > 1 ? -1 : 0; quad(b, q(-2.4, 0), q(1.1, 0), .17, wh); tri(b, [q(1.0, -.42), q(2.6, 0), q(1.0, .42)], wh); if (turn) { quad(b, q(-.9, 0), q(-.2, turn * .75), .17, wh); tri(b, [q(-.75, turn * .8), q(.35, turn * 1.25), q(.25, turn * .45)], wh); } } }
    if (!e.br && e.len > 20) { const s = e.len * (.3 + hash(e.id, 5) * .4), [x, y, dx, dy] = W.at(e, s), o = e.w * .22, p = [x - dy * o, y + dx * o]; disc(bin(M, x, y), p, .46, C('#39393a')); disc(bin(M, x, y), p, .39, C('#5b5854')); disc(bin(M, x, y), p, .30, C('#48463f')); }
    for (const [n, s, d] of [[N[e.a], e.w * .5 + 1.6, 1], [N[e.b], e.len - e.w * .5 - 1.6, -1]]) if (n.arms > 2 && !W.stopE.has(e.id * 2 + (d < 0 ? 1 : 0)) && e.len > 26 && hash(e.id, d + 9) < .6) { const [x, y, dx, dy] = W.at(e, s), h = e.w / 2 - .3; for (let o = -h; o < h; o += 1.05) if (lower(s, o)) quad(bin(M, x, y), [x - dx * 1.5 - dy * o, y - dy * 1.5 + dx * o], [x + dx * 1.5 - dy * o, y + dy * 1.5 + dx * o], .5, wh); }
  }
  for (const s of W.signals) for (const a of s.app) { const nx = -a.dy, ny = a.dx, half = a.e.w / 2 - .3, l0 = a.e.ow ? -half : .2; quad(bin(M, a.x, a.y), [a.x + nx * l0, a.y + ny * l0], [a.x + nx * half, a.y + ny * half], .45, wh); for (let o = -half; o < half; o += 1.1) quad(bin(M, a.x, a.y), [a.x + a.dx * 1.3 + nx * o, a.y + a.dy * 1.3 + ny * o], [a.x + a.dx * 4.3 + nx * o, a.y + a.dy * 4.3 + ny * o], .55, wh); }
  L.forEach((m, l) => { for (const b of m.values()) W.addGround(b, l); });
  highway(W);
}

// rivers and the bay: ripples that mirror the sky of the hour
export const WU = { zen: { value: new THREE.Color() }, hor: { value: new THREE.Color() }, sunC: { value: new THREE.Color() }, sunD: { value: new THREE.Vector3(0, 1, 0) }, t: { value: 0 } };
function water(W) {
  if (!W.waterP.length) return; const p = []; for (const w of W.waterP) { const v = w.p.map(q => new THREE.Vector2(q[0], q[1])); for (const f of THREE.ShapeUtils.triangulateShape(v, [])) { const [a, b, c] = f.map(i => w.p[i]), up = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) < 0; for (const q of up ? [a, b, c] : [a, c, b]) p.push(q[0], .036, q[1]); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: WU, vertexShader: 'varying vec3 w; void main(){ w=position; gl_Position=projectionMatrix*viewMatrix*vec4(position,1.); }', fragmentShader: `varying vec3 w; uniform vec3 zen,hor,sunC,sunD; uniform float t;
    float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);} float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
    void main(){ vec3 d=w-cameraPosition; float l=length(d); d/=l; float k=.5/(1.+l*.03); vec2 q=w.xz*vec2(2.1,3.1); float a=n(q*.9+t*.5)+n(q*2.3-t*.7)*.5, b=n(q.yx*.9-t*.45+9.)+n(q.yx*2.3+t*.6+3.)*.5; vec3 N=normalize(vec3((a-.75)*.5*k,1.,(b-.75)*.5*k)), r=reflect(d,N); float y=max(r.y,0.), F=.06+.94*pow(1.-max(dot(-d,N),0.),4.); vec3 s=mix(hor,zen,pow(y,.42)), c=mix(mix(vec3(.045,.075,.06),zen,.16)*(.25+dot(hor,vec3(.5))),s*.86,F); c+=sunC*pow(max(dot(r,sunD),0.),240.)*.5; gl_FragColor=vec4(mix(c,hor,smoothstep(150.,520.,l)),1.);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }` })); m.matrixAutoUpdate = false; W.root.add(m);
}
const nearHi = (W, x, y, r) => { let h = false; W.segG.near(x, y, r, s => { if (s.e.hi) return h = true; }); return h; };
// large one-off structures
function highway(W) {
  const mesh = b => { if (!b.p.length) return; const m = new THREE.Mesh(b.geo(), W.highM); m.castShadow = W.q > 0; m.receiveShadow = W.q > 0; m.matrixAutoUpdate = false; W.root.add(m); };
  W.pillars = W.piers;
  const seen = [], far = (x, y, d, k) => seen.every(q => q[2] !== k || Math.hypot(q[0] - x, q[1] - y) > d), posh = W.herit, cand = W.edges.filter(e => !e.br && !e.rp && e.c < 3 && e.len > 34).sort((a, b) => a.c - b.c || hash(a.id, 71) - hash(b.id, 71));
  // footbridges
  const F = new B(); let nf = 0; for (const e of cand) {
    if (nf > 9 || posh) break; if (e.c > 1 && !e.med) continue; for (const k of [.5, .35, .65]) {
      const [x, y, dx, dy] = W.at(e, e.len * k), R = [-dy, dx]; if (nearHi(W, x, y, 26) || !far(x, y, 330, 'f') || Math.abs(x) > 1450 || Math.abs(y) > 1450) continue; let r1 = e.w / 2, l1 = e.w / 2; const cover = (o) => onRoad(W, x + R[0] * o, y + R[1] * o, e, .2); for (let g = 0; g < 60; g++) if (cover(r1 + .6)) r1 += .6; else break; let gap = 0, reach = l1; for (let o = l1; o < l1 + 34; o += .6) if (cover(-o)) { reach = o + .6; gap = 0; } else if ((gap += .6) > (e.med ? e.med + 2 : 1)) break; l1 = reach; const w = r1 + l1 + 4.4, mid = (r1 - l1) / 2; if (w > 60 || w < 12) continue;
      const cx = x + R[0] * mid, cy = y + R[1] * mid, ends = [w / 2 - .9, -w / 2 + .9]; let ok = true; for (const s of ends) for (let f = -1.5; f < 11; f += 2) if (!W.free(cx + R[0] * s + dx * f, cy + R[1] * s + dy * f, .8)) ok = false; const steps = ok; if (!ok) { ok = ends.every(s => W.free(cx + R[0] * s, cy + R[1] * s, .7)); if (!ok) continue; }
      F.at(cx, cy, Math.atan2(R[0], R[1]) - Math.PI / 2); // local x runs across the road
      const z = 5.5, dW = 1.25; F.box('h.conc', 0, z, 0, w, .5, dW * 2, { front: 'h.deck', back: 'h.deck' }); for (let q = -w / 2; q < w / 2 - .2; q += 3.2) { const q1 = Math.min(w / 2, q + 3.2); for (const s of [1, -1]) for (const o of [0, .02]) F.quad('h.f_green', ...(o ? [[q, z + .5, dW * s], [q1, z + .5, dW * s], [q1, z + 1.75, dW * s], [q, z + 1.75, dW * s]] : [[q1, z + .5, dW * s], [q, z + .5, dW * s], [q, z + 1.75, dW * s], [q1, z + 1.75, dW * s]])); }
      F.box('h.galv', 0, z + 3.0, 0, w, .06, dW * 2 + .5, { top: 'h.deck' }); for (let q = -w / 2 + .2; q <= w / 2; q += (w - .4) / Math.max(2, Math.round(w / 5))) for (const s of [-1, 1]) F.box('h.galv', q, z + .5, dW * s, .08, 2.5, .08);
      const cols = [...ends]; if (e.med > 2) cols.push(-(e.w / 2 + e.med / 2) - mid); for (const s of cols) { F.box('h.conc', s, 0, 0, .8, z, .9); F.box('h.conc', s, z - .5, 0, 1.4, .5, 2.4); }
      if (steps) for (const s of ends) for (const u of [0]) { const L = 9.6, wd = .75; F.quad('h.steps', [s - wd, 0, -dW - L], [s + wd, 0, -dW - L], [s + wd, z + .5, -dW], [s - wd, z + .5, -dW]); F.quad('h.conc', [s + wd, -.4, -dW - L], [s - wd, -.4, -dW - L], [s - wd, z, -dW], [s + wd, z, -dW]); for (const o of [-wd, wd]) for (const f of [0, 1]) { const A = [s + o, 0, -dW - L], B1 = [s + o, z + .5, -dW], C1 = [s + o, z + 1.6, -dW], D1 = [s + o, 1.1, -dW - L]; f ? F.quad('h.f_green', A, B1, C1, D1) : F.quad('h.f_green', B1, A, D1, C1); } F.box('h.conc', s, 0, -dW - L * .5, .5, z * .46, .5); }
      const tw = Math.min(8, w * .4); [[-1, -w * .22], [1, w * .22]].forEach(([s, o], i) => { const t = 'h.o' + (1 + (nf * 2 + i) % 4); F.quad(t, [o - tw / 2 * s, z - .1, (dW + .06) * s], [o + tw / 2 * s, z - .1, (dW + .06) * s], [o + tw / 2 * s, z + 1.5, (dW + .06) * s], [o - tw / 2 * s, z + 1.5, (dW + .06) * s]); });
      for (const s of cols) W.colG.add(cx + R[0] * s, cy + R[1] * s, [cx + R[0] * s, cy + R[1] * s, .7]); seen.push([x, y, 'f']); nf++; break;
    }
  } mesh(F);
  // roadside billboards on steel frames
  const A = new B(); let na = 0; for (const e of cand) { if (na > 15 || posh) break; for (const k of [.3, .7]) { const s = e.len * k, [x, y, dx, dy] = W.at(e, s), sd = hash(e.id, k * 10 | 0) < .5 && !e.med ? -1 : 1, o = e.w / 2 + 6.2, px = x - dy * o * sd, py = y + dx * o * sd; if (!far(px, py, 170, 'a') || !W.free(px, py, 4.2)) continue; const tw = (hash(e.id, 3) - .5) * .3; A.at(px, py, Math.atan2(-dx, -dy) + tw + sd * .22); const z = 8.6, w = 11.4, h = 6.4, i = na % 4 + 1; for (const q of [-3.6, 3.6]) A.box('h.galv', q, 0, -.7, .5, z + h, .5); for (let u = 1; u < z + h; u += 2.4) A.box('h.galv', 0, u, -.7, 7.2, .12, .12); A.box('h.dark', 0, z, -.2, w, h, .3, { front: 'h.ad' + i, back: 'h.ad' + (i % 4 + 1) }); A.box('h.dark', 0, z - .5, .7, w, .08, 1.3); for (const q of [-4, 0, 4]) { A.box('h.dark', q, z - .3, 1.2, .3, .16, .3); } for (const q of [-3.6, 3.6]) { const c = Math.cos(A.T[2]), n = Math.sin(A.T[2]); W.colG.add(px + q * c, py - q * n, [px + q * c - .7 * n, py - q * n - .7 * c, .5]); } seen.push([px, py, 'a']); na++; break; } } mesh(A);
  guides(W, cand, far, seen);
}

// green guide signs with the real names of the crossing streets
function guides(W, cand, far, seen) {
  const N = W.nodes, G = new B(), list = [], max = W.q ? 20 : 12; for (const e of cand) {
    if (list.length >= max) break; const n = N[e.b]; if (n.arms < 3 || e.len < 48) continue; const [x, y, dx, dy] = W.at(e, e.len - e.w * .5 - 30), pick = { s: '', l: '', r: '' }; for (const [i, d] of n.out) { const q = W.edges[i]; if (!q.name || (q === e && d < 0)) continue; const [, , ux, uy] = W.at(q, d > 0 ? Math.min(6, q.len / 2) : q.len - Math.min(6, q.len / 2), d), dot = ux * dx + uy * dy, cr = ux * -dy + uy * dx, k = dot > .8 ? 's' : dot < -.8 ? '' : cr > 0 ? 'r' : 'l'; if (k && !pick[k] && !(k !== 's' && q.name === e.name)) pick[k] = q.name; }
    const rows = [['↑', pick.s], ['←', pick.l], ['→', pick.r]].filter(r => r[1]); if (!rows.length || !(pick.l || pick.r) || !far(x, y, 190, 'g')) continue; const o = e.w / 2 + 1, px = x - dy * o, py = y + dx * o; if (onRoad(W, px, py, e, .1)) continue; seen.push([x, y, 'g']); if (nearHi(W, px, py, 6)) continue; list.push({ rows, px, py, h: Math.atan2(-dx, -dy) });
  } if (!list.length) return;
  const cw = 512, ch = 200, R = Math.ceil(list.length / 2), tex = canvasTex(1024, 2048, g => { g.fillStyle = '#5d6063'; g.fillRect(0, 0, 1024, 2048); list.forEach((q, i) => { const X = i % 2 * cw, Y = (i >> 1) * ch, H = ch - 8; g.save(); g.translate(X, Y); g.fillStyle = '#0d5a38'; g.fillRect(2, 2, cw - 4, H); g.strokeStyle = '#eef1ec'; g.lineWidth = 5; g.beginPath(); g.roundRect(10, 10, cw - 20, H - 16, 12); g.stroke(); g.fillStyle = '#f3f5f0'; g.textBaseline = 'middle'; const lh = (H - 30) / q.rows.length; q.rows.forEach(([a, t], j) => { const cy = 18 + lh * (j + .5), fs = Math.min(50, lh * .72); const ar = 46, ax = a === '→' ? cw - 48 : 50; g.save(); g.translate(ax, cy); g.rotate(a === '↑' ? 0 : a === '→' ? Math.PI / 2 : -Math.PI / 2); g.beginPath(); g.moveTo(0, -ar * .46); g.lineTo(ar * .36, -ar * .02); g.lineTo(ar * .12, -ar * .02); g.lineTo(ar * .12, ar * .46); g.lineTo(-ar * .12, ar * .46); g.lineTo(-ar * .12, -ar * .02); g.lineTo(-ar * .36, -ar * .02); g.closePath(); g.fill(); g.restore(); g.font = `600 ${fs}px "Barlow Condensed",Kanit,sans-serif`; g.textAlign = a === '→' ? 'right' : 'left'; g.fillText(t.replace(/\bAvenue\b/, 'Ave.').replace(/\bStreet\b/, 'St.').replace(/\bBoulevard\b/, 'Blvd.').replace(/\bHighway\b/, 'Hwy.'), a === '→' ? cw - 88 : 88, cy + 2, cw - 120); }); g.restore(); }); });
  const mat = W.guideM = new THREE.MeshLambertMaterial({ map: tex, emissive: '#ffffff', emissiveMap: tex, emissiveIntensity: .05 }), P = new B(); W.guideM.userData.own = 1;
  list.forEach((q, i) => { P.at(q.px, q.py, q.h); P.box('h.galv', 0, 0, 0, .24, 7.4, .24); for (const z of [5.6, 7.1]) P.box('h.galv', 1.9, z, 0, 3.8, .14, .14); P.box('h.galv', 2.1, 5.35, .06, 4.5, 1.9, .05, { front: null }); G.at(q.px, q.py, q.h); const u0 = i % 2 * cw / 1024, v1 = 1 - (i >> 1) * ch / 2048, v0 = v1 - (ch - 8) / 2048; G.uvq([u0 + .002, v0, u0 + .498, v1], [-.15, 5.35, .11], [4.35, 5.35, .11], [4.35, 7.25, .11], [-.15, 7.25, .11]); W.colG.add(q.px, q.py, [q.px, q.py, .25]); });
  const m = new THREE.Mesh(G.geo(), mat), s = new THREE.Mesh(P.geo(), W.highM); for (const o of [m, s]) { o.matrixAutoUpdate = false; o.castShadow = W.q > 0; W.root.add(o); }
}
