import { execFileSync } from 'child_process'; import fs from 'fs';
import { AREAS } from '../game/js/areas.js'; import { convert, tilesFor } from '../game/js/mapdata.js';
const url = JSON.parse(execFileSync('curl', ['-sS', '--retry', '3', 'https://tiles.openfreemap.org/planet'], { maxBuffer: 1e9 })).tiles[0];
const C = '/tmp/tiles/'; fs.mkdirSync(C, { recursive: true });
for (const a of AREAS) { if (process.argv[2] && a.id !== process.argv[2]) continue;
  const tiles = tilesFor(a.lon, a.lat).map(([x, y]) => { const f = `${C}${x}_${y}.pbf`; if (!fs.existsSync(f)) execFileSync('curl', ['-sS', '--fail', '--compressed', '--retry', '4', '-o', f, url.replace('{z}', 14).replace('{x}', x).replace('{y}', y)]); const b = fs.readFileSync(f); return { x, y, buf: new Uint8Array(b) }; });
  const m = convert(tiles, a.lon, a.lat);
  const lines = Object.entries(m).map(([k, v]) => JSON.stringify(k) + ':' + (Array.isArray(v) && Array.isArray(v[0]) ? '[\n' + v.map(r => JSON.stringify(r)).join(',\n') + '\n]' : JSON.stringify(v)));
  const s = '{' + lines.join(',\n') + '}'; fs.writeFileSync(new URL(`../game/map/${a.id}.json`, import.meta.url), s);
  const food = m.poi.filter(p => ['restaurant', 'fast_food', 'cafe', 'bakery'].includes(p[1])).length, tall = m.bld.filter(b => b[0] > 25).length;
  console.log(a.id.padEnd(12), (s.length / 1e6).toFixed(2) + 'MB roads', m.roads.length, 'bld', m.bld.length, 'tall', tall, 'poi', m.poi.length, 'food', food, 'fuel', m.poi.filter(p => p[1] === 'fuel').length, 'rail', m.rail.length, 'names', m.names.length, 'oneway', m.roads.filter(r => r[1]).length);
}
