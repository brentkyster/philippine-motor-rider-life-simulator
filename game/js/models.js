// Loads models.json (exported from Blender by tools/models.py) and builds geometry + the shared material.
import * as THREE from 'three';
export const uniforms = { uTime: { value: 0 }, uGlow: { value: 0 } };
let data = null, slots = {};
const b64 = (s, T) => { const r = atob(s), u = new Uint8Array(r.length); for (let i = 0; i < r.length; i++) u[i] = r.charCodeAt(i); return new T(u.buffer); };
export async function loadModels(url) { data = await (await fetch(url)).json(); data.pal.forEach((p, i) => slots[p[5]] = i); }
export const hasModel = n => !!data.models[n];
const tmpC = new THREE.Color();
// parts: list of part names, or null for all merged into one geometry
export function buildGeo(name, parts = null, swing = false, skip = null) {
  const m = data.models[name], ps = parts || Object.keys(m), pos = [], nor = [], col = [], mat = [], idx = [], sw = [], slot = []; let base = 0;
  for (const pn of ps) {
    const p = m[pn], P = p._p ||= b64(p.p, Int16Array), N = p._n ||= b64(p.n, Int8Array), S = p._s ||= b64(p.s, Uint8Array), I = p._i ||= b64(p.i, Uint16Array);
    const piv = parts && ps.length === 1 ? [0, 0, 0] : p.piv, leg = { legL: 1, legR: -1, armL: -.8, armR: .8 }[pn] || 0;
    for (let i = 0; i < S.length; i++) {
      pos.push(P[i * 3] / 1000 + piv[0], P[i * 3 + 1] / 1000 + piv[1], P[i * 3 + 2] / 1000 + piv[2]); nor.push(N[i * 3], N[i * 3 + 1], N[i * 3 + 2]);
      const q = data.pal[S[i]]; tmpC.set(q[0]); col.push(tmpC.r, tmpC.g, tmpC.b); mat.push(q[1] * 255, q[2] * 255, q[3] * 255, q[4] * 255); slot.push(S[i]); if (swing) sw.push(leg, p.piv[1]);
    }
    for (let i = 0; i < I.length; i += 3) if (!skip || !skip.test(data.pal[S[I[i]]][5])) idx.push(I[i] + base, I[i + 1] + base, I[i + 2] + base); base += S.length;
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Int8Array(nor), 3, true));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.setAttribute('aMat', new THREE.BufferAttribute(new Uint8Array(mat), 4, true));
  if (swing) g.setAttribute('aSwing', new THREE.Float32BufferAttribute(sw, 2));
  g.setIndex(idx); g.userData.slot = new Uint8Array(slot); g.computeBoundingSphere(); return g;
}
export const partPivot = (name, part) => data.models[name][part].piv;
export const partNames = name => Object.keys(data.models[name]);
export function recolor(g, map) {
  const c = g.attributes.color, s = g.userData.slot;
  for (const [n, hex] of Object.entries(map)) { const id = slots[n]; tmpC.set(hex); for (let i = 0; i < s.length; i++) if (s[i] === id) c.setXYZ(i, tmpC.r, tmpC.g, tmpC.b); }
  c.needsUpdate = true; return g;
}
// towers dissolve into the sky behind them, not into the horizon colour
export const fogU = { value: new THREE.Color() };
THREE.ShaderChunk.fog_pars_vertex = '#ifdef USE_FOG\n varying float vFogDepth; varying float vFogUp;\n#endif'; THREE.ShaderChunk.fog_vertex = '#ifdef USE_FOG\n vFogDepth = -mvPosition.z; vFogUp = dot(mvPosition.xyz,(viewMatrix*vec4(0.,1.,0.,0.)).xyz)/max(length(mvPosition.xyz),.01);\n#endif';
THREE.ShaderChunk.fog_pars_fragment = '#ifdef USE_FOG\n uniform vec3 fogColor; uniform vec3 fogZen; varying float vFogDepth; varying float vFogUp; uniform float fogNear; uniform float fogFar;\n#endif';
THREE.ShaderChunk.fog_fragment = '#ifdef USE_FOG\n float fogFactor = smoothstep(fogNear,fogFar,vFogDepth); gl_FragColor.rgb = mix(gl_FragColor.rgb, mix(fogColor,fogZen,pow(clamp(vFogUp,0.,1.),.42)), fogFactor);\n#endif';
THREE.Material.prototype.onBeforeCompile = function (s) { s.uniforms.fogZen = fogU; };
export function makeMaterial({ pbr = false, swing = false } = {}) {
  const m = pbr ? new THREE.MeshPhysicalMaterial({ vertexColors: true, roughness: 1, metalness: 1, envMapIntensity: 1.15, clearcoat: 1, clearcoatRoughness: .06 }) : new THREE.MeshLambertMaterial({ vertexColors: true });
  if (swing) m.defines = { SWING: 1 };
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, uniforms, { fogZen: fogU });
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>
      attribute vec4 aMat; varying vec4 vMat; uniform float uTime;
      #ifdef SWING
      attribute vec2 aSwing; attribute vec2 aPhase;
      #endif`)
      .replace('#include <color_vertex>', `vMat = aMat; vColor = color;
      #ifdef USE_INSTANCING_COLOR
      vColor.xyz = mix(color.xyz, instanceColor.xyz, aMat.w);
      #endif`)
      .replace('#include <begin_vertex>', `#include <begin_vertex>
      #ifdef SWING
      if (aSwing.x != 0.) { float a = sin(uTime*7.5+aPhase.x)*.62*aPhase.y*aSwing.x; if (aPhase.y > 1.5 && aSwing.x > .7 && aSwing.x < .9) a = -2.7+sin(uTime*9.)*.3; vec3 q = transformed-vec3(0.,aSwing.y,0.); transformed = vec3(q.x, aSwing.y+q.y*cos(a)-q.z*sin(a), q.y*sin(a)+q.z*cos(a)); }
      #endif`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\n varying vec4 vMat; uniform float uGlow;')
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = vMat.x;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = vMat.y;')
      .replace('#include <clearcoat_normal_fragment_begin>', '#include <clearcoat_normal_fragment_begin>').replace('#include <lights_physical_fragment>', '#include <lights_physical_fragment>\n#ifdef USE_CLEARCOAT\n material.clearcoat *= smoothstep(.45,.3,vMat.x);\n#endif')
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n totalEmissiveRadiance += vColor * vMat.z * uGlow * 1.6;');
  };
  m.customProgramCacheKey = () => 'mdl' + pbr + swing; return m;
}
