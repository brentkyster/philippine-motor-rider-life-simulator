// Photo-textured models (scans and hand-made meshes, see CREDITS) plus GPU skinning for instanced people.
import * as THREE from 'three';
import { fogU } from './models.js';
let J = null, B = null, Q = 1, base = 'pack/'; const TX = {}, GEO = {}, BT = {};
export async function loadPack(url, q) { Q = q; base = url; const [j, b] = await Promise.all([fetch(url + 'pack.json').then(r => r.json()), fetch(url + 'bin.json').then(r => r.json()).then(([t]) => { const c = atob(t), u = new Uint8Array(c.length); for (let i = 0; i < c.length; i++) u[i] = c.charCodeAt(i); return u.buffer; })]); J = j; B = b; }
export const has = n => !!J?.[n];
export const info = n => J[n];
// textures arrive in the background; a neutral grey stands in until then
function tex(file, srgb) {
  if (TX[file]) return TX[file]; const c = document.createElement('canvas'); c.width = c.height = 4; const g = c.getContext('2d'); g.fillStyle = srgb ? '#77736c' : '#00c000'; g.fillRect(0, 0, 4, 4); const t = TX[file] = new THREE.Texture(c); t.flipY = false; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = Q ? 8 : 2; if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true;
  t.userData = { ready: new Promise(ok => { const im = new Image(); im.onload = () => { let s = im; const cap = Q ? 1024 : 512; if (im.width > cap) { s = document.createElement('canvas'); s.width = s.height = cap; s.getContext('2d').drawImage(im, 0, 0, cap, cap); } t.dispose(); t.image = s; t.needsUpdate = true; ok(); }; im.onerror = ok; im.src = base + file + '.webp'; }) }; return t;
}
export const ready = names => Promise.all(names.flatMap(n => [tex(n, 1).userData.ready, tex(n + '_m').userData.ready]));
export function geo(name, part) {
  const k = name + ':' + (part || '*'); if (GEO[k]) return GEO[k]; const m = J[name], ps = part ? [part] : Object.keys(m.parts), g = new THREE.BufferGeometry(); let nv = 0, ni = 0; for (const p of ps) { nv += m.parts[p].nv; ni += m.parts[p].ni; }
  const P = new Float32Array(nv * 3), N = new Int8Array(nv * 3), U = new Uint16Array(nv * 2), I = nv > 65535 ? new Uint32Array(ni) : new Uint16Array(ni), skin = m.parts[ps[0]].j != null, JJ = skin && new Uint8Array(nv * 4), W = skin && new Uint8Array(nv * 4); let v = 0, q = 0;
  for (const pn of ps) { const p = m.parts[pn], o = m.at, src = new Int16Array(B, o + p.p, p.nv * 3), off = part ? [0, 0, 0] : p.piv; for (let i = 0; i < p.nv; i++) for (let a = 0; a < 3; a++) P[(v + i) * 3 + a] = src[i * 3 + a] / 2000 + off[a]; N.set(new Int8Array(B, o + p.n, p.nv * 3), v * 3); U.set(new Uint16Array(B, o + p.u, p.nv * 2), v * 2); const ii = p.nv > 65535 ? new Uint32Array(B, o + p.i, p.ni) : new Uint16Array(B, o + p.i, p.ni); for (let i = 0; i < p.ni; i++) I[q + i] = ii[i] + v; if (skin) { JJ.set(new Uint8Array(B, o + p.j, p.nv * 4), v * 4); W.set(new Uint8Array(B, o + p.w, p.nv * 4), v * 4); } v += p.nv; q += p.ni; }
  g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 3, true)); g.setAttribute('uv', new THREE.BufferAttribute(U, 2, true)); if (skin) { g.setAttribute('aJ', new THREE.BufferAttribute(JJ, 4)); g.setAttribute('aW', new THREE.BufferAttribute(W, 4, true)); } g.setIndex(new THREE.BufferAttribute(I, 1)); g.computeBoundingSphere(); g.userData.shared = 1; return GEO[k] = g;
}
export const pivot = (n, p) => J[n].parts[p].piv;
export const clip = (n, c) => J[n].anim.clips[c];
export function bones(name) { if (BT[name]) return BT[name]; const m = J[name], a = m.anim, s = new Float32Array(B, m.at + a.at, a.rows * a.bones * 12), t = new THREE.DataTexture(s, a.bones * 3, a.rows, THREE.RGBAFormat, THREE.FloatType); t.needsUpdate = true; return BT[name] = t; }
// position of a joint in a given animation row: used to hang things on people
export function joint(name, row, b, p) { const m = J[name], a = m.anim, s = new Float32Array(B, m.at + a.at + (row * a.bones + b) * 48, 12); return [0, 1, 2].map(i => s[i * 4] * p[0] + s[i * 4 + 1] * p[1] + s[i * 4 + 2] * p[2] + s[i * 4 + 3]); }
const SKIN_H = inst => `attribute vec4 aJ,aW; uniform highp sampler2D bT; ${inst ? 'attribute vec3 aA;' : 'uniform vec3 aA;'}
 mat4 bm(float r,float j){ ivec2 p=ivec2(int(j+.5)*3,int(r+.5)); vec4 a=texelFetch(bT,p,0),b=texelFetch(bT,p+ivec2(1,0),0),c=texelFetch(bT,p+ivec2(2,0),0); return mat4(a.x,b.x,c.x,0.,a.y,b.y,c.y,0.,a.z,b.z,c.z,0.,a.w,b.w,c.w,1.); }
 mat4 sk(){ mat4 m=mat4(0.); for(int i=0;i<${Q ? 3 : 2};i++){ float w=i==0?aW.x:i==1?aW.y:aW.z, j=i==0?aJ.x:i==1?aJ.y:aJ.z; if(w>.004){ mat4 q=bm(aA.x,j); if(aA.z>.01) q=q*(1.-aA.z)+bm(aA.y,j)*aA.z; m+=q*w; } } return m/max(m[3][3],.01); }`;
const skinVS = (vs, inst) => vs.replace('#include <common>', '#include <common>\n' + SKIN_H(inst)).replace('void main() {', 'void main() {\n mat4 SK = sk();').replace('#include <beginnormal_vertex>', '#include <beginnormal_vertex>\n objectNormal = mat3(SK)*objectNormal;').replace('#include <begin_vertex>', '#include <begin_vertex>\n transformed = (SK*vec4(transformed,1.)).xyz;');
// inst: per-instance colours/poses; skin: name of the skeleton to follow
export function mat(name, { inst = false, skin = null, coat = 0, env = 1, t1 = '#ffffff', t2 = '#ffffff', tx = name } = {}) {
  const ds = J[name].ds, C = coat && Q > 1 ? THREE.MeshPhysicalMaterial : THREE.MeshStandardMaterial, m = new C({ map: tex(tx, 1), side: ds ? THREE.DoubleSide : THREE.FrontSide, roughness: 1, metalness: 1, envMapIntensity: env, ...(coat && Q > 1 ? { clearcoat: .7, clearcoatRoughness: .1 } : {}) }); if (skin) m.alphaTest = .45;
  const u = m.userData.u = { orm: { value: tex(tx + '_m') }, T1: { value: new THREE.Color(t1) }, T2: { value: new THREE.Color(t2) } }; if (skin) { u.bT = { value: bones(skin) }; if (!inst) u.aA = { value: new THREE.Vector3() }; }
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, u, { fogZen: fogU }); if (skin) s.vertexShader = skinVS(s.vertexShader, inst);
    if (inst) s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n varying vec3 vT1,vT2; attribute vec3 aT2;').replace('#include <color_vertex>', '#ifdef USE_INSTANCING_COLOR\n vT1 = instanceColor.rgb;\n #else\n vT1 = vec3(1.);\n #endif\n vT2 = aT2;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\n uniform sampler2D orm; ${inst ? 'varying vec3 vT1,vT2;' : 'uniform vec3 T1,T2;'} vec3 oM;`).replace('#include <color_fragment>', `oM = texture2D(orm, vMapUv).rgb; diffuseColor.rgb *= mix(vec3(1.), ${inst ? 'vT1' : 'T1'}, oM.r); ${skin ? `diffuseColor.rgb *= mix(vec3(1.), ${inst ? 'vT2' : 'T2'}, oM.b);` : ''}`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = clamp(oM.g,.05,1.);').replace('#include <metalnessmap_fragment>', `float metalnessFactor = ${skin ? '0.' : 'oM.b'};`).replace('#include <lights_physical_fragment>', `#include <lights_physical_fragment>${coat && Q > 1 ? '\n material.clearcoat *= smoothstep(.5,.25,oM.g);' : ''}`);
  }; m.customProgramCacheKey = () => 'pk' + inst + !!skin + coat + Q; return m;
}
export function depth(skin, inst) { const d = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking }), u = d.userData.u = { bT: { value: bones(skin) } }; if (!inst) u.aA = { value: new THREE.Vector3() }; d.onBeforeCompile = s => { Object.assign(s.uniforms, u); s.vertexShader = skinVS(s.vertexShader, inst); }; d.customProgramCacheKey = () => 'pkd' + inst + Q; return d; }
// a pool of identical models; people pools take a pose per instance
export class Pool {
  constructor(name, n, { skin = null, shadow = true, coat = 0, env = 1, part, tx } = {}) {
    const g = new THREE.BufferGeometry(), s = geo(name, part); g.index = s.index; Object.assign(g.attributes, s.attributes); g.boundingSphere = s.boundingSphere; this.n = n; this.c = 0; this.name = name; this.sk = skin; g.setAttribute('aT2', this.t2 = new THREE.InstancedBufferAttribute(new Float32Array(n * 3).fill(1), 3)); if (skin) g.setAttribute('aA', this.a = new THREE.InstancedBufferAttribute(new Float32Array(n * 3), 3));
    const m = this.mesh = new THREE.InstancedMesh(g, mat(name, { inst: true, skin, coat, env, tx }), n); m.castShadow = shadow; m.receiveShadow = false; m.frustumCulled = false; m.count = 0; m.setColorAt(0, new THREE.Color(1, 1, 1)); if (skin) m.customDepthMaterial = depth(skin, true); m.instanceMatrix.setUsage(THREE.DynamicDrawUsage); m.userData.keep = 1;
  }
  begin() { this.c = 0; }
  add(M, c1, c2, ra = 0, rb = 0, k = 0) { if (this.c >= this.n) return; const i = this.c++; this.mesh.setMatrixAt(i, M); this.mesh.setColorAt(i, c1); if (c2) this.t2.setXYZ(i, c2.r, c2.g, c2.b); if (this.a) this.a.setXYZ(i, ra, rb, k); }
  end() { const m = this.mesh; m.count = this.c; m.visible = this.c > 0; if (!this.c) return; m.instanceMatrix.needsUpdate = m.instanceColor.needsUpdate = this.t2.needsUpdate = true; if (this.a) this.a.needsUpdate = true; }
}
// frame pair of a looping clip at phase 0..1
export function phase(name, c, p) { const [r, n] = clip(name, c), f = (p - Math.floor(p)) * n, i = Math.floor(f) % n; return [r + i, r + (i + 1) % n, f - Math.floor(f)]; }
