// Texture sinh bằng thuật toán + vật liệu PBR dùng chung (rêu, sương mù theo độ cao, gió...)
import * as THREE from 'three';
import { paintFace } from './face.js';

let seed = 1337;
export const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };

// ---------- nhiễu lặp được ----------
function makeNoise(period, s) {
  const g = new Float32Array(period * period);
  let q = s * 7919 + 17;
  for (let i = 0; i < g.length; i++) { q = (q * 1664525 + 1013904223) >>> 0; g[i] = q / 4294967296; }
  return (x, y) => {
    x = ((x % period) + period) % period; y = ((y % period) + period) % period;
    const xi = x | 0, yi = y | 0; let fx = x - xi, fy = y - yi;
    fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy);
    const x1 = (xi + 1) % period, y1 = (yi + 1) % period;
    const a = g[yi * period + xi], b = g[yi * period + x1], c = g[y1 * period + xi], d = g[y1 * period + x1];
    return a + (b - a) * fx + (c - a) * fy + (a - b - c + d) * fx * fy;
  };
}
function fbmField(size, base, oct, s, sx = 1, sy = 1) {
  const f = new Float32Array(size * size); let amp = 1, tot = 0;
  for (let o = 0; o < oct; o++) {
    const p = base << o, n = makeNoise(p * Math.max(sx, sy), s + o);
    for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) f[y * size + x] += amp * n(x / size * p * sx, y / size * p * sy);
    tot += amp; amp *= 0.5;
  }
  for (let i = 0; i < f.length; i++) f[i] /= tot;
  return f;
}
function dataTex(size, fill, srgb) {
  const d = new Uint8Array(size * size * 4);
  for (let i = 0; i < size * size; i++) { const c = fill(i, i % size, (i / size) | 0); d[i * 4] = c[0]; d[i * 4 + 1] = c[1]; d[i * 4 + 2] = c[2]; d[i * 4 + 3] = c[3] ?? 255; }
  const t = new THREE.DataTexture(d, size, size);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.generateMipmaps = true;
  t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.anisotropy = 8;
  if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  t.needsUpdate = true; return t;
}
function normalFrom(h, size, k) {
  return dataTex(size, (i, x, y) => {
    const l = h[y * size + (x + size - 1) % size], r = h[y * size + (x + 1) % size];
    const u = h[((y + size - 1) % size) * size + x], d = h[((y + 1) % size) * size + x];
    let nx = (l - r) * k, ny = (u - d) * k; const m = 1 / Math.hypot(nx, ny, 1);
    return [(nx * m * .5 + .5) * 255, (ny * m * .5 + .5) * 255, (m * .5 + .5) * 255];
  });
}
const lerp = (a, b, t) => a + (b - a) * t, clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x;

const S = 512;
function stoneTex() {
  const a = fbmField(S, 4, 6, 3), b = fbmField(S, 8, 5, 21), c = fbmField(S, 32, 3, 9), d = fbmField(S, 64, 2, 63), h = new Float32Array(S * S);
  for (let i = 0; i < h.length; i++) {
    const crack = clamp(Math.abs(a[i] - .5) * 26), pit = clamp((c[i] - .3) * 6);
    // Các vệt tầng đá mảnh giúp mặt đền bớt cảm giác "noise" phẳng khi chạy nhanh.
    const strata = Math.abs(Math.sin((b[i] * 5.2 + c[i] * 1.7) * 9.5));
    h[i] = b[i] * .48 + c[i] * .22 + crack * .18 + pit * .19 + strata * .09;
  }
  return {
    map: dataTex(S, i => {
      const v = clamp(.57 + (h[i] - .58) * .68 + (a[i] - .5) * .13);
      const mineral = clamp((d[i] - .72) * 5.2), damp = clamp((c[i] - .7) * 3.8);
      return [v * (205 + mineral * 34), v * (194 + mineral * 28 - damp * 18), v * (158 + mineral * 22 - damp * 30)];
    }, true),
    normalMap: normalFrom(h, S, 8.5),
  };
}
function woodTex() {
  const g = fbmField(S, 2, 6, 40, 12, 1), b = fbmField(S, 4, 4, 44);
  const h = g.map((v, i) => v * .8 + Math.sin((g[i] * 9 + b[i] * 3) * 6) * .06);
  return {
    map: dataTex(S, i => { const v = clamp(.2 + h[i] * .9 + (b[i] - .5) * .3); return [v * 235, v * 205, v * 170]; }, true),
    normalMap: normalFrom(h, S, 9),
  };
}
const canvasTex = (w, h, draw, srgb = true) => {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
};
function leaf(g, x, y, len, wid, ang, col) {
  g.save(); g.translate(x, y); g.rotate(ang);
  const gr = g.createLinearGradient(0, 0, len, 0); gr.addColorStop(0, col[0]); gr.addColorStop(1, col[1]);
  g.fillStyle = gr; g.beginPath(); g.moveTo(0, 0); g.quadraticCurveTo(len * .4, -wid, len, 0); g.quadraticCurveTo(len * .4, wid, 0, 0); g.fill();
  g.strokeStyle = 'rgba(230,255,170,.28)'; g.lineWidth = 1.5; g.beginPath(); g.moveTo(0, 0); g.lineTo(len * .92, 0); g.stroke(); g.restore();
}
const green = (l, s = 45, h = 92) => { const hh = h + rnd() * 26 - 13; return [`hsl(${hh},${s}%,${l * .62}%)`, `hsl(${hh - 10},${s + 8}%,${l}%)`]; };

function leafCluster() {
  return canvasTex(512, 512, (g) => {
    for (let k = 0; k < 230; k++) {
      const t = k / 230, a = rnd() * 6.283, r = Math.sqrt(rnd()) * 185 * (1 - t * .25);
      leaf(g, 256 + Math.cos(a) * r, 256 + Math.sin(a) * r, 40 + rnd() * 34, 11 + rnd() * 8, a + (rnd() - .5) * 1.8, green(20 + t * 26 + rnd() * 8));
    }
  });
}
function frondTex() { // tàu lá cọ / dương xỉ, dọc theo V
  return canvasTex(256, 512, (g) => {
    for (let k = 0; k < 46; k++) {
      const y = 500 - k * 10.4, l = Math.sin(Math.min(1, (k + 5) / 20) * 1.57) * (1 - Math.pow(k / 48, 3)) * 122;
      const c = green(26 + rnd() * 12, 46, 88);
      leaf(g, 128, y, l, 6.5, -.42 - k * .012, c); leaf(g, 128, y, l, 6.5, Math.PI + .42 + k * .012, c);
    }
    g.strokeStyle = '#7c8a3e'; g.lineWidth = 5; g.beginPath(); g.moveTo(128, 512); g.lineTo(128, 22); g.stroke();
  });
}
function grassTex() {
  return canvasTex(256, 256, (g) => { for (let k = 0; k < 60; k++) { const x = 30 + rnd() * 196; leaf(g, x, 256, 110 + rnd() * 130, 6 + rnd() * 4, -1.57 + (x - 128) / 260 + (rnd() - .5) * .5, green(24 + rnd() * 18, 48, 86)); } });
}
function vineTex() {
  return canvasTex(128, 512, (g) => {
    for (let v = 0; v < 5; v++) {
      const x0 = 24 + v * 20, len = 300 + rnd() * 200; g.strokeStyle = '#39401f'; g.lineWidth = 3; g.beginPath(); g.moveTo(x0, 0);
      for (let y = 0; y < len; y += 10) g.lineTo(x0 + Math.sin(y * .03 + v) * 6, y); g.stroke();
      for (let y = 4; y < len; y += 9) leaf(g, x0 + Math.sin(y * .03 + v) * 6, y, 20 + rnd() * 12, 6, rnd() * 3.1, green(22 + rnd() * 18));
    }
  });
}
function hatTex() {
  return canvasTex(512, 128, (g, w, h) => {
    g.fillStyle = '#e8cf92'; g.fillRect(0, 0, w, h);
    for (let x = 0; x < w; x += 4) { g.fillStyle = `rgba(120,80,30,${rnd() * .22})`; g.fillRect(x, 0, 2, h); }
    for (let y = 6; y < h; y += 11) { g.fillStyle = 'rgba(110,70,25,.5)'; g.fillRect(0, y, w, 2); g.fillStyle = 'rgba(255,245,200,.4)'; g.fillRect(0, y + 2, w, 1.5); }
  });
}
function relicTex() {
  return canvasTex(512, 512, (g, w, h) => {
    const bg = g.createRadialGradient(w * .5, h * .42, 8, w * .5, h * .5, w * .7);
    bg.addColorStop(0, '#ffe99c'); bg.addColorStop(.42, '#d88c22'); bg.addColorStop(1, '#7a3007');
    g.fillStyle = bg; g.fillRect(0, 0, w, h);
    g.strokeStyle = 'rgba(82,34,5,.68)'; g.lineWidth = 13; g.strokeRect(24, 24, w - 48, h - 48);
    g.strokeStyle = 'rgba(255,235,145,.6)'; g.lineWidth = 4; g.strokeRect(39, 39, w - 78, h - 78);
    g.translate(w / 2, h / 2); g.strokeStyle = 'rgba(92,38,5,.75)'; g.lineWidth = 14;
    for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2; g.beginPath(); g.moveTo(Math.cos(a) * 68, Math.sin(a) * 68); g.lineTo(Math.cos(a) * 144, Math.sin(a) * 144); g.stroke(); }
    g.fillStyle = '#8b3908'; g.beginPath(); g.arc(0, 0, 76, 0, Math.PI * 2); g.fill();
    g.fillStyle = '#ffd870'; g.beginPath(); g.arc(0, 0, 51, 0, Math.PI * 2); g.fill();
    g.fillStyle = '#8b3908'; g.beginPath(); g.arc(0, 0, 21, 0, Math.PI * 2); g.fill();
  });
}
export const glowTex = canvasTex(128, 128, (g) => {
  const r = g.createRadialGradient(64, 64, 0, 64, 64, 64); r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(.25, 'rgba(255,255,255,.45)'); r.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = r; g.fillRect(0, 0, 128, 128);
});
export const mistTex = canvasTex(256, 256, (g) => {
  for (let k = 0; k < 40; k++) {
    const a = rnd() * 6.28, r = rnd() * 62, x = 128 + Math.cos(a) * r * 1.1, y = 128 + Math.sin(a) * r * .6, R = 26 + rnd() * 36;
    const q = g.createRadialGradient(x, y, 0, x, y, R); q.addColorStop(0, 'rgba(255,255,255,.10)'); q.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = q; g.fillRect(0, 0, 256, 256);
  }
});

const nA = fbmField(256, 4, 5, 77), nB = fbmField(256, 8, 4, 99), nC = fbmField(256, 4, 6, 123);
export const noiseTex = dataTex(256, i => [clamp((nA[i] - .5) * 2 + .5) * 255, clamp((nB[i] - .5) * 2 + .5) * 255, clamp(1 - Math.abs(nC[i] - .5) * 14) * 255]);

// ---------- uniform dùng chung toàn cảnh ----------
export const U = {
  uTime: { value: 0 }, uFogY: { value: 0 }, uFogK: { value: 1 }, uSunDir: { value: new THREE.Vector3(0, .4, -1).normalize() }, uSunFog: { value: new THREE.Color() },
  uNoise: { value: noiseTex }, uWarm: { value: 1 }, uPlayer: { value: new THREE.Vector3() }, uCrack: { value: null },
};

export const FOG_GLSL = `
uniform float uFogY, uFogK;
vec3 applyFog(vec3 col, vec3 wp, vec3 fc, float dens){
  vec3 rd = wp - cameraPosition; float d = length(rd); rd /= d;
  float f = 1. - exp(-d*d*dens*dens);
  float hy = wp.y - uFogY, cy = cameraPosition.y - uFogY; // độ cao so với mặt đất đang chạy (suối đổ dốc dần không làm sương dày lên)
  float hh = exp(-max((hy + cy)*.5 + 6., 0.)*.30);
  float low = exp(-max(hy + 7., 0.)*.42);
  f = max(f, 1. - exp(-d*(.012*low + .02*hh)*uFogK));
  float s = max(dot(rd, uSunDir), 0.);
  vec3 c = mix(fc, uSunFog, pow(s, 5.)*.75);
  return mix(col, c, clamp(f, 0., 1.));
}`;

export function patch(m, o = {}) {
  m.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, U);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', `#include <common>
      varying vec3 vWp; varying vec3 vWn; uniform float uTime;`)
      .replace('#include <beginnormal_vertex>', `#include <beginnormal_vertex>
      ${o.spin ? `float sa=uTime*3.4; mat2 sm=mat2(cos(sa),-sin(sa),sin(sa),cos(sa)); objectNormal.xz = sm*objectNormal.xz;` : ''}`)
      .replace('#include <begin_vertex>', `#include <begin_vertex>
      ${o.spin ? `transformed.xz = sm*transformed.xz;` : ''}
      ${o.wind ? `{ vec3 ip = vec3(modelMatrix[3].xyz);
        #ifdef USE_INSTANCING
        ip += instanceMatrix[3].xyz;
        #endif
        float w = uTime*1.7 + ip.x*.37 + ip.z*.29;
        transformed.x += (sin(w) + .4*sin(w*2.3 + position.y*2.))*${o.wind.toFixed(3)}*max(position.y,0.);
        transformed.z += cos(w*.8 + position.x)*${(o.wind * .6).toFixed(3)}*max(position.y,0.);
        transformed.y += sin(uTime*3. + position.x*4. + position.z*3.)*${(o.wind * .5).toFixed(3)}; }` : ''}`)
      .replace('#include <project_vertex>', `#include <project_vertex>
      vWp = transpose(mat3(viewMatrix))*mvPosition.xyz + cameraPosition;
      vec3 wn = normal;
      #ifdef USE_INSTANCING
      wn = mat3(instanceMatrix)*wn;
      #endif
      vWn = mat3(modelMatrix)*wn;`)
      .replace('#include <fog_vertex>', '').replace('#include <fog_pars_vertex>', '');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>
      varying vec3 vWp; varying vec3 vWn; uniform float uTime, uWarm; uniform vec3 uSunDir, uSunFog; uniform sampler2D uNoise, uCrack; float gWet = 0.; ${FOG_GLSL}`)
      .replace('#include <color_fragment>', `#include <color_fragment>
      ${o.moss ? `{ vec3 N = normalize(vWn); vec4 n1 = texture2D(uNoise, vWp.xz*.045 + vWp.y*.03); vec4 n2 = texture2D(uNoise, vWp.zx*.31 + vWp.y*.17);
        diffuseColor.rgb *= .72 + .56*n1.g; diffuseColor.rgb *= mix(vec3(1.), vec3(1.09,.98,.84), n1.r);
        float up = smoothstep(-.35, .85, N.y);
        float ms = smoothstep(.5, .78, n1.r*.62 + n2.g*.5 + up*.16 - .06 + ${(o.moss - 1).toFixed(2)}*.2) * (.3 + .7*up);
        diffuseColor.rgb = mix(diffuseColor.rgb, mix(vec3(.052,.085,.018), vec3(.17,.21,.045), n2.r), ms*.88);
        gWet = smoothstep(.56, .74, n1.b*.25 + n1.g*.75)*(1.-ms)*smoothstep(.8,1.,N.y)*${(o.wet || 0).toFixed(2)};
        diffuseColor.rgb *= 1. - .45*gWet;
        diffuseColor.rgb *= mix(.42, 1., smoothstep(-7., -3.5, vWp.y)); }` : ''}`)
      .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>
      roughnessFactor = mix(roughnessFactor, .16, gWet);`)
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
      ${o.lava ? `{ vec2 cu = vMapUv*.62; float e = texture2D(uCrack, cu).r, m = texture2D(uNoise, cu*.23).r;
        float on = smoothstep(${(o.lava0 ?? .40).toFixed(2)},${(o.lava1 ?? .66).toFixed(2)},m), w = mix(.03,${(o.lavaW ?? .15).toFixed(2)},on); float core = 1.-smoothstep(0.,w,e), halo = 1.-smoothstep(0.,.42,e);
        diffuseColor.rgb *= 1.-.75*core; float pl = .75+.45*sin(uTime*3.2 - vMapUv.y*2.5 + m*9.);
        totalEmissiveRadiance += (vec3(3.4,.72,.08)*core*core + vec3(.5,.05,.004)*halo*halo)*on*pl; }` : ''}
      ${o.rim ? `{ vec3 V = normalize(cameraPosition - vWp); float fr = pow(1.-max(dot(normalize(normal), normalize(vViewPosition)),0.), 3.); float bk = .35+.65*max(dot(-V,uSunDir),0.);
        totalEmissiveRadiance += (uSunFog*.55 + diffuseColor.rgb*.5)*fr*bk*${o.rim.toFixed(2)}; ${o.sss ? 'totalEmissiveRadiance += diffuseColor.rgb*vec3(.13,.035,.02);' : ''} }` : ''}
      ${o.trans ? `{ vec3 V = normalize(vWp - cameraPosition); float b = pow(max(dot(V, uSunDir),0.), 3.); totalEmissiveRadiance += diffuseColor.rgb*uSunFog*(b*1.5 + .10); }` : ''}`)
      .replace('#include <opaque_fragment>', `${o.wb ? 'outgoingLight = outgoingLight*vec3(.97,1.05,1.24)*1.10 + diffuseColor.rgb*vec3(.045,.05,.06);' : ''}
#include <opaque_fragment>`)
      .replace('#include <fog_pars_fragment>', `
      #ifdef USE_FOG
      uniform vec3 fogColor; uniform float fogDensity;
      #endif`)
      .replace('#include <fog_fragment>', `
      #ifdef USE_FOG
      gl_FragColor.rgb = applyFog(gl_FragColor.rgb, vWp, fogColor, fogDensity);
      #endif`);
  };
  m.customProgramCacheKey = () => JSON.stringify(o);
  return m;
}

// vết nứt: khoảng cách tới cạnh ô Voronoi
{
  const n = 256, c = 9, pt = []; for (let i = 0; i < c * c; i++) pt.push([rnd(), rnd()]);
  const wx = fbmField(n, 8, 4, 301), wy = fbmField(n, 8, 4, 333);
  U.uCrack.value = dataTex(n, (i, x, y) => {
    const u = x / n * c + (wx[i] - .5) * .9, v = y / n * c + (wy[i] - .5) * .9, a = Math.floor(u), b = Math.floor(v); let d1 = 9, d2 = 9;
    for (let q = -2; q <= 2; q++) for (let w = -2; w <= 2; w++) { const p = pt[((b + q + c * 2) % c) * c + (a + w + c * 2) % c], d = Math.hypot(a + w + p[0] - u, b + q + p[1] - v); if (d < d1) { d2 = d1; d1 = d; } else if (d < d2) d2 = d; }
    const e = clamp((d2 - d1) * 1.3) * 255; return [e, e, e];
  });
}
function weaveTex() {
  const n = 128, a = fbmField(n, 4, 4, 401), h = new Float32Array(n * n);
  for (let i = 0; i < h.length; i++) { const x = i % n, y = (i / n) | 0, q = ((x >> 2) + (y >> 2)) & 1; h[i] = (q ? Math.sin((x % 4 + .5) / 4 * Math.PI) : Math.sin((y % 4 + .5) / 4 * Math.PI)) * .5 + a[i] * .5; }
  return { map: dataTex(n, i => { const v = clamp(.86 + (h[i] - .5) * .24 + (a[i] - .5) * .10) * 255; return [v, v, v]; }, true), normalMap: normalFrom(h, n, 1.6) };
}
function leatherTex() { const n = 256, a = fbmField(n, 32, 3, 451), b = fbmField(n, 4, 4, 470), h = a.map((v, i) => Math.abs(v - .5) * 1.6 + b[i] * .3); return { map: dataTex(n, i => { const v = clamp(.72 + (b[i] - .5) * .6 + (a[i] - .5) * .3) * 255; return [v, v, v]; }, true), normalMap: normalFrom(h, n, 3) }; }
function hairTex() { const n = 256, a = fbmField(n, 2, 5, 501, 24, 1); return { map: dataTex(n, i => { const v = clamp(.62 + a[i] * .4) * 255; return [v, v, v]; }, true), normalMap: normalFrom(a, n, 5) }; }
function skinTex() { const n = 128, a = fbmField(n, 32, 2, 551); return { normalMap: normalFrom(a, n, .7), map: dataTex(n, () => [255, 255, 255], true) }; }
function scarfTex() { // khăn rằn: ô vuông đan
  const t = canvasTex(256, 1024, (g, w, h) => { g.fillStyle = '#fff'; g.fillRect(0, 0, w, h); g.fillStyle = 'rgba(0,0,0,.58)'; const s = 32;
    for (let x = 0; x < w; x += s) g.fillRect(x, 0, s * .5, h); for (let y = 0; y < h; y += s) g.fillRect(0, y, w, s * .5);
    g.globalCompositeOperation = 'destination-out'; g.fillStyle = '#000'; for (let x = 0; x < w; x += 8) g.fillRect(x, h - 60 - (x % 16) * 2, 4.5, 80); });
  return t;
}
const st = stoneTex(), wd = woodTex(), wv = weaveTex(), lt = leatherTex(), hr = hairTex(), sk = skinTex();
const std = (p, o) => patch(new THREE.MeshStandardMaterial(p), o);
export const M = {
  stone: std({ ...st, vertexColors: true, roughness: .88, normalScale: new THREE.Vector2(1.1, 1.1) }, { moss: 1 }),
  floor: std({ ...st, vertexColors: true, roughness: .82, normalScale: new THREE.Vector2(1.2, 1.2) }, { moss: .75, wet: 1 }),
  wood: std({ ...wd, vertexColors: true, roughness: .85 }, {}),
  bark: std({ ...wd, vertexColors: true, roughness: .95, normalScale: new THREE.Vector2(2, 2) }, { moss: 1.1 }),
  leaf: std({ map: leafCluster(), alphaTest: .45, side: THREE.DoubleSide, vertexColors: true, roughness: .72 }, { wind: .012, trans: 1 }),
  frond: std({ map: frondTex(), alphaTest: .4, side: THREE.DoubleSide, vertexColors: true, roughness: .65 }, { wind: .02, trans: 1 }),
  grass: std({ map: grassTex(), alphaTest: .4, side: THREE.DoubleSide, vertexColors: true, roughness: .8 }, { wind: .09, trans: 1 }),
  vine: std({ map: vineTex(), alphaTest: .4, side: THREE.DoubleSide, vertexColors: true, roughness: .8 }, { trans: 1 }),
  gold: std({ vertexColors: true, color: 0xffdc8a, metalness: .82, roughness: .26, emissive: 0xc87a10, emissiveIntensity: .30 }, { spin: 1 }),
  goldStill: std({ color: 0xffb93a, metalness: 1, roughness: .33, vertexColors: true, emissive: 0x7a3c00, emissiveIntensity: .25 }, {}),
  gem: std({ color: 0xff315d, vertexColors: true, metalness: .42, roughness: .12, emissive: 0xff0030, emissiveIntensity: .82, flatShading: true }, { spin: 1, rim: .45 }),
  beast: std({ ...st, vertexColors: true, roughness: .74, color: 0xc4bfca, emissive: 0x000000 }, { lava: 1 }),
  plain: std({ vertexColors: true, roughness: .8 }, {}),
  ember: patch(new THREE.MeshBasicMaterial({ color: new THREE.Color(5, 1.7, .35) }), {}),
  cloth: std({ ...wv, vertexColors: true, roughness: .92, normalScale: new THREE.Vector2(.55, .55) }, { wb: 1, rim: .5 }),
  leather: std({ ...lt, vertexColors: true, roughness: .58, normalScale: new THREE.Vector2(.7, .7) }, { wb: 1, rim: .4 }),
  hair: std({ ...hr, vertexColors: true, roughness: .64, normalScale: new THREE.Vector2(.35, .35) }, { wb: 1, rim: .35 }),
  skin: std({ ...sk, vertexColors: true, roughness: .56, normalScale: new THREE.Vector2(.42, .42) }, { wb: 1, rim: .2, sss: 1 }),
  metal: std({ normalMap: lt.normalMap, vertexColors: true, roughness: .36, metalness: .94, normalScale: new THREE.Vector2(.18, .18) }, { wb: 1, rim: .4 }),
  bone: std({ ...lt, vertexColors: true, roughness: .45, normalScale: new THREE.Vector2(.5, .5) }, { wb: 1, rim: .3 }),
  scarf: std({ map: scarfTex(), side: THREE.DoubleSide, alphaTest: .5, roughness: .85 }, {}),
  eye: std({ map: canvasTex(256, 256, (g) => {
    g.fillStyle = '#e9dfd6'; g.fillRect(0, 0, 256, 256); const v = g.createRadialGradient(128, 128, 60, 128, 128, 128); v.addColorStop(0, 'rgba(190,90,70,0)'); v.addColorStop(1, 'rgba(170,80,65,.55)'); g.fillStyle = v; g.fillRect(0, 0, 256, 256);
    const q = g.createRadialGradient(128, 134, 12, 128, 128, 64); q.addColorStop(0, '#5a3218'); q.addColorStop(.5, '#4a2812'); q.addColorStop(.82, '#2c160a'); q.addColorStop(1, '#0d0604'); g.fillStyle = q; g.beginPath(); g.arc(128, 128, 62, 0, 7); g.fill(); g.lineWidth = 1.4; for (let i = 0; i < 90; i++) { const a = rnd() * 6.283; g.strokeStyle = `rgba(${150 + rnd() * 60},${90 + rnd() * 30},45,${rnd() * .3})`; g.beginPath(); g.moveTo(128 + Math.cos(a) * 27, 128 + Math.sin(a) * 27); g.lineTo(128 + Math.cos(a) * (44 + rnd() * 12), 128 + Math.sin(a) * (44 + rnd() * 12)); g.stroke(); }
    g.fillStyle = '#050302'; g.beginPath(); g.arc(128, 128, 25, 0, 7); g.fill(); g.fillStyle = 'rgba(255,255,255,.9)'; g.beginPath(); g.ellipse(112, 108, 8, 6, -.5, 0, 7); g.fill(); const u = g.createLinearGradient(0, 66, 0, 122); u.addColorStop(0, 'rgba(30,12,8,.75)'); u.addColorStop(1, 'rgba(30,12,8,0)'); g.fillStyle = u; g.fillRect(0, 0, 256, 122);
  }), roughness: .12 }, {}),
  glare: patch(new THREE.MeshBasicMaterial({ color: new THREE.Color(2.6, .85, .14) }), {}),
  hat: std({ map: hatTex(), roughness: .75, side: THREE.DoubleSide }, { wb: 1 }),
};
// da mặt: vẽ trực diện, độ nét cao
export function faceMat(f, skin, hair) { const n = 1536, t = canvasTex(n, n, (g) => paintFace(g, n, f, skin, hair, rnd)); t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; t.anisotropy = 8; return std({ map: t, vertexColors: true, roughness: .54 }, { rim: .15, sss: 1 }); }
// vải may áo: nền + hoạ tiết thêu
export function fabric(base, accent, kind, rough = .82) {
  const n = 512, t = canvasTex(n, n, (g) => {
    g.fillStyle = base; g.fillRect(0, 0, n, n); for (let i = 0; i < n; i += 2) { g.fillStyle = `rgba(${i % 4 ? '255,255,255' : '0,0,0'},${.03 + rnd() * .05})`; g.fillRect(i, 0, 1, n); g.fillStyle = `rgba(${i % 4 ? '0,0,0' : '255,255,255'},${.03 + rnd() * .05})`; g.fillRect(0, i, n, 1); }
    const wrap = (x, y, f) => { for (const a of [-n, 0, n]) for (const b of [-n, 0, n]) { g.save(); g.translate(x + a, y + b); f(); g.restore(); } };
    g.strokeStyle = g.fillStyle = accent; g.lineCap = 'round';
    if (kind === 'flower') for (const [x, y, s, a] of [[110, 120, 1, .3], [370, 60, .7, 1.2], [300, 290, 1.15, 2.2], [70, 400, .75, .8], [450, 430, .9, 3]]) wrap(x, y, () => { g.rotate(a); g.scale(s, s); g.lineWidth = 3; g.beginPath(); g.moveTo(0, 0); g.bezierCurveTo(30, 40, 20, 70, 60, 92); g.stroke(); for (const [u, v, q] of [[24, 42, .6], [30, 66, 2.6], [50, 84, .9]]) { g.save(); g.translate(u, v); g.rotate(q); g.beginPath(); g.moveTo(0, 0); g.quadraticCurveTo(12, -9, 26, 0); g.quadraticCurveTo(12, 9, 0, 0); g.fill(); g.restore(); } for (let i = 0; i < 5; i++) { g.save(); g.rotate(i * 1.2566); g.beginPath(); g.moveTo(0, -4); g.bezierCurveTo(-20, -16, -14, -36, 0, -30); g.bezierCurveTo(14, -36, 20, -16, 0, -4); g.fill(); g.restore(); } g.fillStyle = base; g.beginPath(); g.arc(0, 0, 6, 0, 7); g.fill(); g.fillStyle = accent; });
    if (kind === 'cloud') for (const [x, y, s] of [[120, 110, 1], [380, 230, 1.1], [130, 370, .95], [400, 470, .8]]) wrap(x, y, () => { g.scale(s, s); g.lineWidth = 6; for (const m of [-1, 1]) { g.beginPath(); for (let i = 0; i <= 40; i++) { const q = i / 40, a = q * 9.5, r = 34 * (1 - q * .85), u = m * (30 + Math.cos(a + 2.2) * r), v = Math.sin(a + 2.2) * r; i ? g.lineTo(u, v) : g.moveTo(u, v); } g.stroke(); } g.beginPath(); g.moveTo(-74, 34); g.quadraticCurveTo(0, 62, 74, 34); g.stroke(); g.beginPath(); g.arc(0, -36, 9, 0, 7); g.fill(); });
    if (kind === 'check') { const m = 16, s = n / m; for (let i = 0; i < m; i++) for (let j = 0; j < m; j++) { g.globalAlpha = i % 2 && j % 2 ? .95 : i % 2 || j % 2 ? .42 : .04; g.fillRect(i * s, j * s, s, s); } g.globalAlpha = 1; g.fillStyle = 'rgba(0,0,0,.16)'; for (let i = 0; i < n; i += 4) { g.fillRect(i, 0, 1.4, n); g.fillRect(0, i, n, 1.4); } }
    if (kind === 'linen') for (let i = 0; i < 130; i++) { g.globalAlpha = .06 + rnd() * .14; const h = rnd() < .5; g.fillRect(rnd() * n, rnd() * n, h ? 40 + rnd() * 120 : 1.6, h ? 1.6 : 40 + rnd() * 120); }
  }); t.wrapS = t.wrapT = THREE.RepeatWrapping;
  const nm = wv.normalMap.clone(); nm.repeat.set(3, 3); nm.needsUpdate = true;
  return std({ map: t, normalMap: nm, normalScale: new THREE.Vector2(.5, .5), vertexColors: true, roughness: rough }, { rim: .4 });
}
// ngọn lửa
export const fireMat = new THREE.ShaderMaterial({
  uniforms: { uTime: U.uTime, uNoise: U.uNoise }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
  vertexShader: `varying vec2 vUv; varying float vS; void main(){ vUv=uv; vec4 p=vec4(position,1.);
    #ifdef USE_INSTANCING
    p = instanceMatrix*p; vS = instanceMatrix[3].x*3.1+instanceMatrix[3].z;
    #endif
    gl_Position = projectionMatrix*modelViewMatrix*p; }`,
  fragmentShader: `varying vec2 vUv; varying float vS; uniform float uTime; uniform sampler2D uNoise;
    void main(){ vec2 u=vUv; float n=texture2D(uNoise, vec2(u.x*.35+vS, u.y*.28-uTime*.75)).r; float n2=texture2D(uNoise, vec2(u.x*.8-vS, u.y*.5-uTime*1.3)).g;
      float x=abs(u.x-.5+(n-.5)*.5*u.y)*2.; float sh=(1.-smoothstep(.15,.95-.65*u.y,x))*(1.-smoothstep(.35,1.,u.y+(n2-.5)*.75));
      sh*=smoothstep(0.,.08,u.y); vec3 c=mix(vec3(1.8,.22,.02),vec3(3.2,1.7,.45),smoothstep(.3,.95,sh)); gl_FragColor=vec4(c*sh,sh); }`,
});

export { std, normalFrom, canvasTex, fbmField, dataTex, lt as leatherT, wv as weaveT, st as stoneT, hr as hairT };
