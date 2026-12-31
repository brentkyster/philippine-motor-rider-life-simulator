// Turns OpenStreetMap vector tiles (OpenMapTiles schema, served by OpenFreeMap) into a compact
// game map. Used by tools/bake.mjs to pre-build cities, and in the browser for "any address" mode.

// ---- minimal protobuf / MVT reader ----
class PB {
  constructor(b, p = 0, e = b.length) { this.b = b; this.p = p; this.e = e; }
  varint() { let r = 0, s = 1, c; do { c = this.b[this.p++]; r += (c & 127) * s; s *= 128; } while (c & 128); return r; }
  sub() { const n = this.varint(), s = new PB(this.b, this.p, this.p + n); this.p += n; return s; }
  str() { const n = this.varint(), s = new TextDecoder().decode(this.b.subarray(this.p, this.p + n)); this.p += n; return s; }
  skip(w) { if (w === 0) this.varint(); else if (w === 1) this.p += 8; else if (w === 2) { const n = this.varint(); this.p += n; } else this.p += 4; }
  each(f) { while (this.p < this.e) { const t = this.varint(), w = t & 7, k = t >> 3; if (f(k, w) !== true) this.skip(w); } }
}
const zig = n => (n % 2 ? -(n + 1) / 2 : n / 2);
function readValue(pb) {
  let v = null; const dv = new DataView(pb.b.buffer, pb.b.byteOffset);
  pb.each((k) => {
    if (k === 1) { v = pb.str(); return true; }
    if (k === 2) { v = dv.getFloat32(pb.p, true); pb.p += 4; return true; }
    if (k === 3) { v = dv.getFloat64(pb.p, true); pb.p += 8; return true; }
    if (k === 4 || k === 5) { v = pb.varint(); return true; }
    if (k === 6) { v = zig(pb.varint()); return true; }
    if (k === 7) { v = !!pb.varint(); return true; }
  });
  return v;
}
export function readTile(buf, want) {
  const out = {}, pb = new PB(new Uint8Array(buf));
  pb.each((k) => {
    if (k !== 3) return;
    const l = pb.sub(); let name = '', keys = [], vals = [], feats = [], extent = 4096;
    l.each((k2) => {
      if (k2 === 1) { name = l.str(); return true; }
      if (k2 === 2) { feats.push(l.sub()); return true; }
      if (k2 === 3) { keys.push(l.str()); return true; }
      if (k2 === 4) { vals.push(readValue(l.sub())); return true; }
      if (k2 === 5) { extent = l.varint(); return true; }
    });
    if (!want.includes(name)) return true;
    out[name] = feats.map(f => {
      const props = {}; let type = 0, geo = [];
      f.each((k3) => {
        if (k3 === 2) { const s = f.sub(); while (s.p < s.e) { const a = s.varint(), b = s.varint(); props[keys[a]] = vals[b]; } return true; }
        if (k3 === 3) { type = f.varint(); return true; }
        if (k3 === 4) { const s = f.sub(); while (s.p < s.e) geo.push(s.varint()); return true; }
      });
      const parts = []; let x = 0, y = 0, cur = null, i = 0;
      while (i < geo.length) {
        const c = geo[i++], cmd = c & 7, n = c >> 3;
        if (cmd === 7) continue;
        for (let j = 0; j < n; j++) { x += zig(geo[i++]); y += zig(geo[i++]); if (cmd === 1) { cur = []; parts.push(cur); } cur.push([x * 4096 / extent, y * 4096 / extent]); }
      }
      return { props, type, parts };
    });
    return true;
  });
  return out;
}

// ---- conversion ----
const Z = 14, R = 6378137, CIRC = 2 * Math.PI * R;
export const HALF = 1600;           // playable half-size in metres
export const U = 4;                 // stored units per metre
const area = p => { let a = 0; for (let i = 0, j = p.length - 1; i < p.length; j = i++) a += (p[j][0] - p[i][0]) * (p[j][1] + p[i][1]); return a / 2; };
export function lonLatToTile(lon, lat) {
  const s = Math.sin(lat * Math.PI / 180), n = 2 ** Z;
  return [(lon + 180) / 360 * n, (0.5 - Math.log((1 + s) / (1 - s)) / (4 * Math.PI)) * n];
}
export function tilesFor(lon, lat) {
  const [tx, ty] = lonLatToTile(lon, lat), tm = CIRC / 2 ** Z * Math.cos(lat * Math.PI / 180), h = HALF / tm, l = [];
  for (let x = Math.floor(tx - h); x <= Math.floor(tx + h); x++) for (let y = Math.floor(ty - h); y <= Math.floor(ty + h); y++) l.push([x, y]);
  return l;
}
function clipLine(pts, x0, y0, x1, y1) {
  const out = []; let cur = null;
  for (let i = 0; i + 1 < pts.length; i++) {
    let [ax, ay] = pts[i], [bx, by] = pts[i + 1], t0 = 0, t1 = 1; const dx = bx - ax, dy = by - ay; let ok = true;
    for (const [p, q] of [[-dx, ax - x0], [dx, x1 - ax], [-dy, ay - y0], [dy, y1 - ay]]) {
      if (p === 0) { if (q < 0) ok = false; } else { const r = q / p; if (p < 0) { if (r > t1) ok = false; else if (r > t0) t0 = r; } else { if (r < t0) ok = false; else if (r < t1) t1 = r; } }
    }
    if (!ok) { cur = null; continue; }
    const a = [ax + t0 * dx, ay + t0 * dy], b = [ax + t1 * dx, ay + t1 * dy];
    if (!cur || t0 > 0) { cur = [a]; out.push(cur); }
    cur.push(b); if (t1 < 1) cur = null;
  }
  return out;
}
function clipPoly(pts, x0, y0, x1, y1) {
  let p = pts;
  for (const [ax, lim, sgn] of [[0, x0, 1], [0, x1, -1], [1, y0, 1], [1, y1, -1]]) {
    const o = [];
    for (let i = 0; i < p.length; i++) {
      const a = p[i], b = p[(i + 1) % p.length], ia = (a[ax] - lim) * sgn >= 0, ib = (b[ax] - lim) * sgn >= 0;
      if (ia) o.push(a);
      if (ia !== ib) { const t = (lim - a[ax]) / (b[ax] - a[ax]); o.push([a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])]); }
    }
    p = o; if (!p.length) break;
  }
  return p;
}
function simplify(p, tol, closed) {
  // drop nearly collinear points
  let ch = true; p = p.slice(); const min = closed ? 4 : 2;
  while (ch && p.length > min) {
    ch = false;
    for (let i = closed ? 0 : 1; i < p.length - (closed ? 0 : 1) && p.length > min; i++) {
      const a = p[(i + p.length - 1) % p.length], b = p[i], c = p[(i + 1) % p.length], l = Math.hypot(c[0] - a[0], c[1] - a[1]);
      const d = l < .01 ? Math.hypot(b[0] - a[0], b[1] - a[1]) : Math.abs((c[0] - a[0]) * (a[1] - b[1]) - (a[0] - b[0]) * (c[1] - a[1])) / l;
      if (d < tol) { p.splice(i, 1); i--; ch = true; }
    }
  }
  return p;
}
const enc = p => { const o = []; let px = 0, py = 0; for (const [x, y] of p) { const a = Math.round(x * U), b = Math.round(y * U); o.push(a - px, b - py); px = a; py = b; } return o; };
export const dec = (a, s = 0) => { const o = []; let x = 0, y = 0; for (let i = s; i < a.length; i += 2) { x += a[i]; y += a[i + 1]; o.push([x / U, y / U]); } return o; };
export const CLS = ['trunk', 'primary', 'secondary', 'tertiary', 'minor', 'service', 'path'];
const clsOf = p => { const c = p.class; if (c === 'motorway' || c === 'trunk') return 0; if (c === 'service' && p.service) return p.service === 'alley' ? 5 : -1; const i = CLS.indexOf(c); if (c === 'path') return p.subclass === 'pedestrian' ? 6 : -1; return i; };

export function convert(tiles, lon, lat) {
  // tiles: [{x, y, buf}] -> compact map centred on lon/lat, x east, y south, metres * U
  const [cx, cy] = lonLatToTile(lon, lat), tm = CIRC / 2 ** Z * Math.cos(lat * Math.PI / 180);
  const names = [], nidx = new Map(), nm = s => { if (!s) return -1; if (!nidx.has(s)) { nidx.set(s, names.length); names.push(s); } return nidx.get(s); };
  const out = { lon, lat, names, roads: [], bld: [], poi: [], water: [], green: [], rail: [], place: [] }, B = HALF;
  const seen = new Set(), labels = [];
  for (const { x, y, buf } of tiles) {
    const t = readTile(buf, ['transportation', 'transportation_name', 'building', 'poi', 'water', 'landcover', 'landuse', 'park', 'place']);
    const m = ([a, b]) => [(x + a / 4096 - cx) * tm, (y + b / 4096 - cy) * tm];
    for (const f of t.transportation_name || []) if (f.type === 2 && (f.props['name:latin'] || f.props.name)) for (const p of f.parts) labels.push([f.props['name:latin'] || f.props.name, p.map(m)]);
    for (const f of t.transportation || []) {
      if (f.type !== 2) continue; const p = f.props;
      const isRail = (p.class === 'rail' || p.class === 'transit') && !p.service && p.brunnel !== 'tunnel', c = clsOf(p);
      if (!isRail && c < 0) continue;
      for (const part of f.parts) for (const q of clipLine(part, 0, 0, 4096, 4096)) for (const r of clipLine(q.map(m), -B, -B, B, B)) {
        if (r.length < 2) continue; const s = simplify(r, .35, false);
        if (isRail) out.rail.push([p.brunnel === 'bridge' ? 1 : 0, ...enc(s)]);
        else if (p.brunnel !== 'tunnel') out.roads.push({ c, o: p.oneway | 0, b: p.brunnel === 'bridge' ? 1 : 0, l: p.layer | 0, r: p.ramp ? 1 : 0, s });
      }
    }
    for (const f of t.building || []) {
      if (f.type !== 3 || !f.parts.length || f.props.hide_3d) continue;
      for (const part of f.parts) {
        if (area(part) * area(f.parts[0]) <= 0) continue; // holes
        let ax = 0, ay = 0; for (const q of part) { ax += q[0]; ay += q[1]; } ax /= part.length; ay /= part.length;
        if (ax < 0 || ay < 0 || ax >= 4096 || ay >= 4096) continue;
        let p = part.map(m); const [gx, gy] = m([ax, ay]); if (Math.abs(gx) > B || Math.abs(gy) > B) continue;
        if (Math.abs(area(p)) < 14) continue;
        p = simplify(p, .7, true); if (p.length < 3) continue; if (area(p) < 0) p.reverse();
        out.bld.push([Math.round(f.props.render_height || 0), ...enc(p)]);
      }
    }
    for (const f of t.poi || []) {
      const n = f.props['name:latin'] || f.props.name; if (!n || f.type !== 1) continue;
      const [px, py] = m(f.parts[0][0]); if (Math.abs(px) > B - 30 || Math.abs(py) > B - 30) continue;
      const k = n + Math.round(px / 20) + '_' + Math.round(py / 20); if (seen.has(k)) continue; seen.add(k);
      out.poi.push([n, f.props.class, f.props.subclass, Math.round(px), Math.round(py)]);
    }
    for (const [lay, key] of [['water', 'water'], ['landcover', 'green'], ['park', 'green'], ['landuse', 'green']]) for (const f of t[lay] || []) {
      if (f.type !== 3 || f.props.brunnel === 'tunnel') continue; const c = f.props.class;
      if (lay === 'landcover' && !['grass', 'wood', 'farmland', 'wetland', 'sand'].includes(c)) continue;
      if (lay === 'landuse' && !['cemetery', 'pitch', 'playground', 'stadium', 'track'].includes(c)) continue;
      for (const part of f.parts) {
        if (area(part) * area(f.parts[0]) <= 0) continue;
        const p = simplify(clipPoly(clipPoly(part, 0, 0, 4096, 4096).map(m), -B, -B, B, B), 1.5, true);
        if (p.length > 2 && Math.abs(area(p)) > 60) out[key].push(key === 'water' ? enc(p) : [c === 'pitch' ? 1 : c === 'wood' ? 2 : c === 'cemetery' ? 3 : c === 'sand' ? 4 : 0, ...enc(p)]);
      }
    }
    for (const f of t.place || []) { const n = f.props['name:latin'] || f.props.name; if (n && f.type === 1) { const [px, py] = m(f.parts[0][0]); if (Math.abs(px) < B && Math.abs(py) < B && !out.place.some(q => q[0] === n)) out.place.push([n, f.props.class, Math.round(px), Math.round(py)]); } }
  }
  // give every road the street name whose label line runs closest along it
  const G = 60, grid = new Map(), add = (k, v) => { const a = grid.get(k); a ? a.push(v) : grid.set(k, [v]); };
  for (const [n, p] of labels) for (let i = 0; i + 1 < p.length; i++) {
    const a = p[i], b = p[i + 1], L = Math.hypot(b[0] - a[0], b[1] - a[1]), k = Math.max(1, Math.ceil(L / 30)); let last = '';
    for (let j = 0; j <= k; j++) { const key = Math.floor((a[0] + (b[0] - a[0]) * j / k) / G) + ',' + Math.floor((a[1] + (b[1] - a[1]) * j / k) / G); if (key !== last) add(key, [n, a, b]); last = key; }
  }
  out.roads = out.roads.map(r => {
    let L = 0; const s = r.s; for (let i = 1; i < s.length; i++) L += Math.hypot(s[i][0] - s[i - 1][0], s[i][1] - s[i - 1][1]);
    let best = null, bd = 2.2, h = L / 2;
    for (let i = 1; i < s.length; i++) {
      const l = Math.hypot(s[i][0] - s[i - 1][0], s[i][1] - s[i - 1][1]); if (h > l) { h -= l; continue; }
      const t = h / (l || 1), x = s[i - 1][0] + (s[i][0] - s[i - 1][0]) * t, y = s[i - 1][1] + (s[i][1] - s[i - 1][1]) * t;
      for (let gx = -1; gx < 2; gx++) for (let gy = -1; gy < 2; gy++) for (const [n, a, b] of grid.get((Math.floor(x / G) + gx) + ',' + (Math.floor(y / G) + gy)) || []) {
        const dx = b[0] - a[0], dy = b[1] - a[1], q = dx * dx + dy * dy || 1, u = Math.max(0, Math.min(1, ((x - a[0]) * dx + (y - a[1]) * dy) / q));
        const d = Math.hypot(x - a[0] - u * dx, y - a[1] - u * dy); if (d < bd) { bd = d; best = n; }
      }
      break;
    }
    return [r.c, r.o, r.b, r.l, nm(best), r.r, ...enc(s)];
  });
  return out;
}
export const TILEJSON = 'https://tiles.openfreemap.org/planet';
export async function fetchArea(lon, lat, onProgress = () => { }) {
  const tj = await (await fetch(TILEJSON)).json(), url = tj.tiles[0], list = tilesFor(lon, lat); let n = 0;
  const tiles = await Promise.all(list.map(async ([x, y]) => { const r = await fetch(url.replace('{z}', Z).replace('{x}', x).replace('{y}', y)); if (!r.ok) throw Error('tile ' + r.status); const buf = await r.arrayBuffer(); onProgress(++n / list.length); return { x, y, buf }; }));
  return convert(tiles, lon, lat);
}
