// Cố đô Việt cổ: gạch Bát Tràng, tường thành, cổng tam quan mái ngói cong, đèn lồng, hồ sen, tre, phượng
import * as THREE from 'three';
import xuC from '../assets/xu_c.jpg'; import xuN from '../assets/xu_n.jpg';
import { M, rnd, std, canvasTex, dataTex, fbmField, normalFrom } from './materials.js';
import { G, V, mtx, T, merge, block, ball, cyl, lathe, limb, boxUV, LANE } from './props.js';

const cl = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, hsl = (h, s, l) => new THREE.Color().setHSL(h, s, l);
const vary = (hex, k = .1) => { const c = new THREE.Color(hex), v = 1 - k + rnd() * k * 2; return c.multiplyScalar(v); };
const RED = 0xa81f16, GOLD = 0xf2b238, CREAM = 0xf3e2b8, YEL = 0xe8ae52, JADE = 0x2f9a86, WOOD = 0x5a2415, TILE = 0xc65a2c, ROYAL = 0xe59a24, STONE = 0xb9b2a0;

// ---------- chất liệu ----------
const S = 512;
function clayTex() { // đất nung mịn, có vết mòn
  const a = fbmField(S, 4, 6, 611), b = fbmField(S, 32, 3, 623), h = a.map((v, i) => v * .6 + b[i] * .4);
  return { map: dataTex(S, i => { const v = cl(.80 + (a[i] - .5) * .62 + (b[i] - .5) * .28), w = cl((a[i] - .6) * 4); return [v * 250, v * (240 - w * 10), v * (228 - w * 26)]; }, true), normalMap: normalFrom(h, S, 4) };
}
function bondTex() { // gạch vồ xây so le, mạch vữa
  const R = 10, N = 5, a = fbmField(S, 4, 5, 641), b = fbmField(S, 32, 3, 653), t = Array.from({ length: 200 }, rnd), h = new Float32Array(S * S), id = new Uint8Array(S * S), mo = new Float32Array(S * S);
  for (let i = 0; i < h.length; i++) { const x = i % S / S, y = (i / S | 0) / S, r = y * R | 0, u = x * N + (r & 1) * .5, k = (u | 0) % N, fx = u % 1, fy = y * R % 1, wob = (b[i] - .5) * .10; const e = Math.min(Math.min(fx, 1 - fx) * 2.2, Math.min(fy, 1 - fy)) + wob; mo[i] = cl((e - .05) / .09); id[i] = r * N + k; h[i] = mo[i] * .75 + b[i] * .3 + t[id[i]] * .12; }
  return { map: dataTex(S, i => { const v = cl(.62 + t[id[i]] * .26 + (a[i] - .5) * .5 + (b[i] - .5) * .25), m = mo[i], q = t[id[i] + 60]; return [(v * (250 - q * 26)) * m + (1 - m) * 205, (v * (240 - q * 10)) * m + (1 - m) * 200, (v * 228) * m + (1 - m) * 186]; }, true), normalMap: normalFrom(h, S, 5) };
}
function plasterTex() { // vôi cũ: loang mưa mềm, vài mảng bạc màu
  const a = fbmField(S, 2, 6, 671), b = fbmField(S, 5, 5, 683), c = fbmField(S, 24, 3, 691);
  return { map: dataTex(S, i => { const st = cl((a[i] - .54) * 3.2) * .20, pe = cl((b[i] - .60) * 5) * .10, v = cl(.90 + (b[i] - .5) * .20 + (c[i] - .5) * .09 - st + pe); return [v * 252, v * (247 - st * 26 + pe * 20), v * (238 - st * 40 + pe * 60)]; }, true), normalMap: normalFrom(c.map((v, i) => v * .35 + b[i] * .65), S, 2.4) };
}
function roofTex() { // ngói ống: hàng dọc + bậc chồng
  const C = 8, R = 6, a = fbmField(S, 8, 4, 701), t = Array.from({ length: 200 }, rnd), h = new Float32Array(S * S), k = new Float32Array(S * S);
  for (let i = 0; i < h.length; i++) { const x = (i % S) / S * C, y = (i / S | 0) / S * R, u = x % 1, v = y % 1, tube = u < .56 ? Math.sin(u / .56 * Math.PI) : .12 * Math.sin((u - .56) / .44 * Math.PI); h[i] = tube * .9 + (1 - v) * .22; const id = (x | 0) + (y | 0) * C; k[i] = cl((.50 + .55 * tube) * (v < .10 ? .5 : 1) * (.86 + t[id] * .28) + (a[i] - .5) * .34); }
  return { map: dataTex(S, i => { const v = k[i] * 255; return [v, v, v]; }, true), normalMap: normalFrom(h, S, 7) };
}
function leaf(g, x, y, l, w, a, c) { g.save(); g.translate(x, y); g.rotate(a); g.fillStyle = c; g.beginPath(); g.moveTo(0, 0); g.quadraticCurveTo(l * .35, -w, l, 0); g.quadraticCurveTo(l * .35, w, 0, 0); g.fill(); g.restore(); }
const bamTex = () => canvasTex(512, 512, (g) => { for (let k = 0; k < 46; k++) { const q = k / 46, a = rnd() * 6.28, r = Math.sqrt(rnd()) * 170, x = 256 + Math.cos(a) * r, y = 256 + Math.sin(a) * r, d = .5 + rnd() * 1.6; g.strokeStyle = '#6d7a30'; g.lineWidth = 2; g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(d) * 60, y + Math.sin(d) * 60); g.stroke(); for (let i = 0; i < 6; i++) leaf(g, x + Math.cos(d) * i * 11, y + Math.sin(d) * i * 11, 58 + rnd() * 40, 7 + rnd() * 3, d + (i % 2 ? .55 : -.55) + (rnd() - .5) * .4, `hsl(${74 + rnd() * 22},${44 + rnd() * 14}%,${22 + q * 22 + rnd() * 8}%)`); } });
const phuTex = () => canvasTex(512, 512, (g) => { for (let k = 0; k < 170; k++) { const a = rnd() * 6.28, r = Math.sqrt(rnd()) * 190; leaf(g, 256 + Math.cos(a) * r, 256 + Math.sin(a) * r, 34 + rnd() * 26, 9, a + rnd() - .5, `hsl(${88 + rnd() * 24},46%,${17 + rnd() * 16}%)`); }
  for (let k = 0; k < 130; k++) { const a = rnd() * 6.28, r = Math.sqrt(rnd()) * 195, x = 256 + Math.cos(a) * r, y = 256 + Math.sin(a) * r, R = 13 + rnd() * 13, h = 4 + rnd() * 14, l = 40 + rnd() * 16; for (let i = 0; i < 5; i++) { const q = i * 1.257 + a; g.fillStyle = `hsl(${h},90%,${l + (i % 2) * 5}%)`; g.beginPath(); g.ellipse(x + Math.cos(q) * R * .55, y + Math.sin(q) * R * .55, R * .6, R * .42, q, 0, 7); g.fill(); } g.fillStyle = '#ffd25a'; g.beginPath(); g.arc(x, y, R * .18, 0, 7); g.fill(); } });
const lampTex = () => canvasTex(256, 128, (g, w, h) => { const v = g.createLinearGradient(0, 0, 0, h); v.addColorStop(0, '#7a0d06'); v.addColorStop(.45, '#ff7a30'); v.addColorStop(.6, '#ff8a3a'); v.addColorStop(1, '#8a1006'); g.fillStyle = v; g.fillRect(0, 0, w, h); g.fillStyle = 'rgba(90,6,2,.55)'; for (let x = 0; x < w; x += 16) g.fillRect(x, 0, 3, h); });

export function materials() {
  const xt = (u, c) => { const t = new THREE.TextureLoader().load(u); t.anisotropy = 8; if (c) t.colorSpace = THREE.SRGBColorSpace; return t; };
  // xu vàng: mặt xám của ảnh gốc → vàng đậm, chữ và gờ nổi (sáng) → vàng chanh sáng
  const gx = new THREE.CanvasTexture(document.createElement('canvas')); gx.colorSpace = THREE.SRGBColorSpace; gx.anisotropy = 8;
  { const im = new Image(); im.onload = () => { const cv = gx.image; cv.width = im.width; cv.height = im.height; const g = cv.getContext('2d'); if (!g) return; g.drawImage(im, 0, 0); const d = g.getImageData(0, 0, cv.width, cv.height), p = d.data, lo = [201, 132, 18], hi = [255, 232, 120];
      for (let i = 0; i < p.length; i += 4) { const l = (p[i] * .3 + p[i + 1] * .59 + p[i + 2] * .11) / 255, k = Math.min(1, Math.max(0, (l - .3) / .55)); for (let c = 0; c < 3; c++) p[i + c] = lo[c] + (hi[c] - lo[c]) * k; } g.putImageData(d, 0, 0); gx.needsUpdate = true; }; im.src = xuC; }
  Object.assign(M.gold, { map: gx, normalMap: xt(xuN), normalScale: new THREE.Vector2(1.1, 1.1), color: new THREE.Color(0xffffff), metalness: .55, roughness: .3, emissive: new THREE.Color(0xffb020), emissiveIntensity: .32, vertexColors: false }); M.gold.needsUpdate = true;
  const cy = clayTex(), bd = bondTex(), pl = plasterTex(), rf = roofTex(), n2 = (x) => new THREE.Vector2(x, x), lm = lampTex();
  M.clay = std({ ...cy, vertexColors: true, roughness: .74, normalScale: n2(.8) }, { moss: -.9, wet: 1 });
  M.slab = std({ ...cy, vertexColors: true, roughness: .7, normalScale: n2(1.1) }, { moss: -.7, wet: .8 });
  M.bond = std({ ...bd, vertexColors: true, roughness: .9, normalScale: n2(1) }, { moss: .15 });
  M.plaster = std({ ...pl, vertexColors: true, roughness: .92, normalScale: n2(.7) }, { moss: -.7 });
  M.roof = std({ ...rf, vertexColors: true, roughness: .46, normalScale: n2(1.1) }, { moss: -1.2 });
  M.lacq = std({ ...cy, vertexColors: true, roughness: .36, normalScale: n2(.25) }, { rim: .12 });
  M.bronze = std({ ...cy, vertexColors: true, roughness: .42, metalness: .72, normalScale: n2(.5) }, {});
  M.lamp = std({ map: lm, emissiveMap: lm, emissive: 0xff7a40, emissiveIntensity: 1, vertexColors: true, roughness: .6 }, {});
  M.lotus = std({ vertexColors: true, side: THREE.DoubleSide, roughness: .58 }, { trans: 1 });
  M.cane = std({ ...cy, vertexColors: true, roughness: .5, normalScale: n2(.3) }, {});
  M.bamL = std({ map: bamTex(), alphaTest: .42, side: THREE.DoubleSide, vertexColors: true, roughness: .7 }, { wind: .014, trans: 1 });
  M.phuL = std({ map: phuTex(), alphaTest: .45, side: THREE.DoubleSide, vertexColors: true, roughness: .72 }, { wind: .012, trans: 1 });
}

// ---------- khối cơ bản ----------
const bx = (w, h, d, k = .42) => boxUV(new THREE.BoxGeometry(w, h, d), k);
function slab(w, h, d, b = .03) { // viên lát vát cạnh, 18 tam giác
  const x = w / 2, z = d / 2, X = x - b, Z = z - b, y = -b, P = [], q = (a, b1, c, e) => P.push(...a, ...b1, ...c, ...a, ...c, ...e);
  const t = [[-X, 0, Z], [X, 0, Z], [X, 0, -Z], [-X, 0, -Z]], m = [[-x, y, z], [x, y, z], [x, y, -z], [-x, y, -z]], l = m.map(p => [p[0], -h, p[2]]);
  q(...t); for (let i = 0; i < 4; i++) { const j = (i + 1) % 4; q(m[i], m[j], t[j], t[i]); q(l[i], l[j], m[j], m[i]); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.computeVertexNormals(); return boxUV(g);
}
class Kit { // gom khối theo chất liệu, mỗi chất liệu một lệnh vẽ
  constructor() { this.p = {}; }
  add(m, g, col, p, r, s) { (this.p[m] ??= []).push(T(g, col, mtx(p, r, s))); return this; }
  roof(w, d, h, rl, up, y, x = 0, z = 0, col = TILE, trim = CREAM, rs = 1) { // mái cong bốn góc đao
    const pt = (f, a, t) => { const e = 1 - t, c = Math.pow(Math.abs(a), 3.2) * e * e, k = 1 + .07 * c, W = (w / 2) * e + (rl / 2) * t, D = d / 2 * e, yy = h * Math.pow(t, 1.32) + up * c; return f === 0 ? [a * W * k, yy, D * k] : f === 1 ? [W * k, yy, -a * D * k] : f === 2 ? [-a * W * k, yy, -D * k] : [-W * k, yy, a * D * k]; };
    const A = 10, B = 5, sl = Math.hypot(d / 2, h), P = [], U = [], Q = [], E = [];
    for (let f = 0; f < 4; f++) { const hw = f % 2 ? d / 2 : w / 2; for (let i = 0; i < A; i++) { const a0 = i / A * 2 - 1, a1 = (i + 1) / A * 2 - 1;
      for (let j = 0; j < B; j++) { const t0 = j / B, t1 = (j + 1) / B, a = pt(f, a0, t0), b = pt(f, a1, t0), c = pt(f, a1, t1), e = pt(f, a0, t1), wt = (q, t) => f % 2 ? q * hw * (1 - t) : q * (hw * (1 - t) + rl / 2 * t), uv = (q, t) => [wt(q, t) * .55, t * sl * .55];
        P.push(...a, ...b, ...c, ...a, ...c, ...e); U.push(...uv(a0, t0), ...uv(a1, t0), ...uv(a1, t1), ...uv(a0, t0), ...uv(a1, t1), ...uv(a0, t1)); const dn = (q) => [q[0] * .985, q[1] - .13, q[2] * .985]; Q.push(...dn(a), ...dn(c), ...dn(b), ...dn(a), ...dn(e), ...dn(c)); }
      const a = pt(f, a0, 0), b = pt(f, a1, 0), lo = (q) => [q[0] * .992, q[1] - .15, q[2] * .992]; E.push(...lo(a), ...lo(b), ...b, ...lo(a), ...b, ...a); } }
    const mk = (R, uv) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(R, 3)); g.computeVertexNormals(); if (uv) g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); else boxUV(g); return g; };
    this.add('roof', mk(P, U), col, [x, y, z]); this.add('lacq', mk(Q), WOOD, [x, y, z]); this.add('plaster', mk(E), trim, [x, y, z]);
    const s = Math.min(1, w / 8) * .10 + .03; for (let f = 0; f < 4; f++) { const c = [0, .25, .5, .75, 1].map(t => { const q = pt(f, 1, t); return V(q[0], q[1] + .03, q[2]); }), o = c[0].clone().multiply(V(1, 0, 1)).normalize(); c.unshift(c[0].clone().addScaledVector(o, .28 + s).add(V(0, .3 + up * .5, 0))); this.add('plaster', limb(c, s * .45, s, 9, 5), trim, [x, y, z]); }
    this.add('plaster', bx(rl + .3, s * 3.4 * rs, s * 2.4), trim, [x, y + h + s * rs, z]); for (const q of [-1, 1]) this.add('plaster', limb([V(0, 0, 0), V(q * .3, .16, 0), V(q * .42, .5, 0), V(q * .18, .72, 0)], s * 1.5, s * .5, 7, 5), trim, [x + q * rl / 2, y + h + s * rs, z], [0, 0, 0], rs);
    return this;
  }
  lamp(x, y, z, s = 1) { this.add('lamp', new THREE.SphereGeometry(.36, 14, 9), 0xffffff, [x, y - .62 * s, z], [0, 0, 0], [s, s * .86, s]); for (const [h, q] of [[-.30, 1], [-.94, 1]]) this.add('lacq', cyl(.17, .17, .09, 10), GOLD, [x, y + h * s, z], [0, 0, 0], [s * q, s, s * q]); this.add('lacq', cyl(.012, .012, .32, 4), WOOD, [x, y - .12 * s, z], [0, 0, 0], s); this.add('lacq', cyl(.035, .06, .34, 6), RED, [x, y - 1.14 * s, z], [0, 0, 0], s); return this; }
  sun(x, y, z, s) { // mặt nguyệt lửa giữa đôi rồng mây
    this.add('bronze', cyl(.42, .42, .16, 22), GOLD, [x, y, z], [1.5708, 0, 0], s); this.add('bronze', new THREE.TorusGeometry(.5, .07, 6, 22), GOLD, [x, y, z], [0, 0, 0], s);
    for (let i = 0; i < 7; i++) { const a = i / 6 * 3.1416; this.add('bronze', new THREE.ConeGeometry(.1, .42, 5), GOLD, [x + Math.cos(a) * .72 * s, y + Math.sin(a) * .72 * s, z], [0, 0, a - 1.5708], s); } return this;
  }
  dragon(x, y, z, q, s) { const c = []; for (let i = 0; i < 9; i++) c.push(V(q * i * .3, Math.sin(i * 1.25) * .24 * (1 - i * .05) + .1, 0)); const c0 = c[0]; this.add('plaster', limb(c.reverse(), .05, .17, 22, 6), JADE, [x, y, z], [0, 0, 0], s); this.add('plaster', ball(.24, [1.35, .9, .8], 8), JADE, [x + (c0.x - q * .16) * s, y + (c0.y + .12) * s, z], [0, 0, q * .3], s); for (let i = 1; i < 8; i++) this.add('plaster', new THREE.ConeGeometry(.07, .26, 4), GOLD, [x + q * i * .3 * s, y + (Math.sin(i * 1.25) * .24 + .34) * s, z], [0, 0, q * -.35], s); return this; }
  done(name) { for (const m in this.p) { const k = name + '_' + m; (G[k] ??= []).push(merge(this.p[m])); MAT[k] = m; (PARTS[name] ??= []).includes(k) || PARTS[name].push(k); } }
}
export const PARTS = {}, MAT = {};

// ---------- mặt đường ----------
function brickPave() { const a = []; for (let r = 0; r < 3; r++) { const o = r % 2 ? .35 : 0; let x = -1.05; for (const w of o ? [.35, .7, .7, .35] : [.7, .7, .7]) { a.push(T(slab(w - .022, .5, .645, .022), vary(rnd() < .12 ? 0xa8583a : 0xc4714c, .13), mtx([x + w / 2, -rnd() * .022, -.667 + r * .667], [(rnd() - .5) * .008, 0, (rnd() - .5) * .008]))); x += w; } } return merge(a); }
function wayPave() { const a = []; for (let r = 0; r < 2; r++) a.push(T(slab(1.62, .5, .97, .035), vary(STONE, .09), mtx([0, -rnd() * .015, -.5 + r]))); for (const s of [-1, 1]) for (let r = 0; r < 3; r++) a.push(T(slab(.2, .5, .645, .02), vary(0x9c4a30, .1), mtx([s * .94, .012, -.667 + r * .667]))); return merge(a); } // lối thần đạo
function plank() { const a = []; for (let i = 0; i < 5; i++) a.push(T(slab(2.08, .13, .375, .02), vary(0xb4703f, .16), mtx([0, -rnd() * .02, -.8 + i * .4], [0, (rnd() - .5) * .02, 0]))); return merge(a); }
function edge() { const a = []; for (let i = 0; i < 7; i++) a.push(T(bx(.26 + rnd() * .22, .22, .2 + rnd() * .2), vary(0xb0603f, .16), mtx([-.95 + i * .31, -.16 - rnd() * .3, rnd() * .28], [rnd(), rnd() * 3, rnd()]))); return merge(a); }

// ---------- công trình ----------
export function buildCity() {
  materials(); G.pave = [0, 1, 2, 3].map(brickPave); G.way = [wayPave(), wayPave(), wayPave()]; G.plank = [plank(), plank()]; G.rubble = [edge(), edge()];
  for (let v = 0; v < 2; v++) { // lan can gạch hoa chanh tráng men
    const k = new Kit(); k.add('bond', bx(.46, .26, 2), 0xb5694b, [0, .13, 0]); const c = v ? JADE : 0xe0a030; for (let i = 0; i < 4; i++) for (let j = 0; j < 1; j++) { const z = -.75 + i * .5, y = .52; for (const r of [.785, -.785]) k.add('roof', bx(.16, .52, .085, .05), c, [0, y, z], [r, 0, 0]); k.add('roof', ball(.085, [1.2, 1, 1], 6), GOLD, [0, y, z]); }
    for (const z of [-1, 0]) k.add('plaster', bx(.40, .56, .13), CREAM, [0, .53, z + .06]); k.add('plaster', slab(.62, .15, 2, .05), 0xead6a4, [0, .95, 0]); k.done('wallLo');
  }
  { const k = new Kit(); k.add('bond', bx(.46, .26, 2), 0xb5694b, [0, .13, 0]); for (let i = 0; i < 6; i++) if (rnd() < .7) k.add('bond', bx(.40, .24 + rnd() * .3, .31), vary(0xb5694b, .1), [(rnd() - .5) * .05, .36, -.83 + i * .33], [0, (rnd() - .5) * .1, 0]); k.add('plaster', bx(.42, .8, .3), CREAM, [0, .4, -.85]); k.done('wallBr'); }
  for (let v = 0; v < 2; v++) { // tường thành vôi vàng, mũ ngói
    const k = new Kit(); k.add('bond', bx(.62, .85, 2), 0xb5694b, [0, .42, 0]).add('plaster', bx(.5, 1.6, 2), YEL, [0, 1.65, 0]).add('plaster', bx(.66, .12, 2), CREAM, [0, .9, 0]).add('plaster', bx(.66, .16, 2), CREAM, [0, 2.4, 0]).add('plaster', bx(.62, 1.5, .2), CREAM, [0, 1.65, -.9]);
    for (const s of [-1, 1]) { k.add('roof', bx(.62, .07, 2, .55), TILE, [s * .25, 2.62, 0], [0, 0, s * -.55]); if (v) { k.add('plaster', bx(.04, .95, 1.1), 0xd98a2a, [s * .255, 1.62, .1]); k.add('roof', new THREE.TorusGeometry(.3, .05, 5, 16), JADE, [s * .285, 1.62, .1], [0, 1.5708, 0]); for (const r of [.785, -.785]) k.add('roof', bx(.04, .58, .06, .05), JADE, [s * .285, 1.62, .1], [r, 0, 0]); } }
    k.add('plaster', cyl(.1, .1, 2, 6), CREAM, [0, 2.80, 0], [1.5708, 0, 0]); k.done('wallHi');
  }
  for (let v = 0; v < 2; v++) { // thân đường thành
    const k = new Kit(), sh = (x, y) => .55 + .45 * cl((y + 7) / 6), put = (m, g, c, p) => (k.p[m] ??= []).push(T(g, c, mtx(p), sh)); for (const s of [-1, 1]) { put('bond', bx(.8, 6.6, 4), 0xb06247, [s * 3.15, -3.75, 0]); put('bond', bx(1.05, 6.6, .75), 0xa95b41, [s * 3.35, -3.9, -1.6]); put('plaster', bx(.95, .2, 4), CREAM, [s * 3.22, -.42, 0]); put('slab', bx(.5, .34, 4), STONE, [s * 3.4, -.18, 0]); put('plaster', bx(1.2, .22, .95), CREAM, [s * 3.38, -.62, -1.6]); } k.done('base');
  }
  for (const [h, br] of [[4.6, 0], [3.2, 0], [2, 1]]) { // trụ biểu nụ sen
    const k = new Kit(); k.add('slab', bx(1.1, .34, 1.1), STONE, [0, .17, 0]).add('bond', bx(.82, h * .32, .82), 0xb5694b, [0, .34 + h * .16, 0]); const y0 = .34 + h * .32, H = br ? h * .35 : h * .52; k.add('plaster', bx(.7, H, .7), YEL, [0, y0 + H / 2, 0]); for (const s of [-1, 1]) k.add('plaster', bx(.44, H * .74, .03), 0xb23a22, [0, y0 + H / 2, s * .36]).add('plaster', bx(.03, H * .74, .44), 0xb23a22, [s * .36, y0 + H / 2, 0]);
    k.add('plaster', bx(.88, .12, .88), CREAM, [0, y0, 0]); if (!br) { const y = y0 + H; k.add('plaster', bx(.95, .14, .95), CREAM, [0, y + .06, 0]).roof(1.35, 1.35, .32, .1, .16, y + .16).add('roof', lathe([[0, 0], [.16, 0], [.30, .20], [.27, .42], [.10, .66], [0, .80]], 8), 0xe8808a, [0, y + .5, 0]); for (let i = 0; i < 6; i++) k.add('roof', ball(.12, [.8, 1.6, .5], 6), JADE, [Math.sin(i * 1.047) * .24, y + .6, Math.cos(i * 1.047) * .24], [0, i * 1.047, 0]); } else k.add('bond', bx(.5, .3, .5), 0xb5694b, [.06, y0 + H + .1, 0], [.2, .4, .15]); k.done('pillar');
  }
  { // cổng tam quan hai tầng mái
    const k = new Kit(); for (const s of [-1, 1]) { k.add('slab', bx(1.7, .4, 1.9), STONE, [s * 4.2, .2, 0]).add('bond', bx(1.35, 2.2, 1.5), 0xb5694b, [s * 4.2, 1.5, 0]).add('plaster', bx(1.5, .16, 1.65), CREAM, [s * 4.2, 2.65, 0]).add('plaster', bx(1.2, 3.0, 1.35), YEL, [s * 4.2, 4.2, 0]); for (const q of [-1, 1]) k.add('plaster', bx(.72, 2.3, .05), 0xb23a22, [s * 4.2, 4.2, q * .68]).add('bronze', cyl(.24, .24, .07, 14), GOLD, [s * 4.2, 4.2, q * .71], [1.5708, 0, 0]); k.add('lacq', cyl(.17, .19, 5.6, 12), RED, [s * 3.32, 2.8, .45]).add('lacq', cyl(.17, .19, 5.6, 12), RED, [s * 3.32, 2.8, -.45]).add('slab', cyl(.26, .3, .25, 10), STONE, [s * 3.32, .12, .45]); k.add('lacq', bx(.9, .16, .14), GOLD, [s * 2.85, 5.36, 0], [0, 0, s * .5]); }
    k.add('lacq', bx(9.8, .34, .9), RED, [0, 5.78, 0]).add('plaster', bx(9.6, .7, 1.2), YEL, [0, 6.28, 0]).add('lacq', bx(2.9, .62, 1.34), 0x7c120c, [0, 6.28, 0]); for (const q of [-1, 1]) { k.add('bronze', bx(3.0, .05, .05), GOLD, [0, 6.6, q * .68]).add('bronze', bx(3.0, .05, .05), GOLD, [0, 5.97, q * .68]); for (let i = 0; i < 3; i++) k.add('bronze', new THREE.TorusGeometry(.17, .035, 5, 12), GOLD, [-.8 + i * .8, 6.28, q * .69]).add('bronze', bx(.2, .2, .04), GOLD, [-.8 + i * .8, 6.28, q * .69], [0, 0, .785]); for (const s of [-1, 1]) for (let i = 0; i < 3; i++) k.add('roof', bx(.62, .4, .05, .1), i % 2 ? JADE : 0xd8502a, [s * (2.1 + i * .85), 6.28, q * .62]); }
    k.roof(11.6, 3.5, 1.15, 7.4, .62, 6.68).add('plaster', bx(5.0, .9, 1.1), YEL, [0, 8.05, 0]).add('lacq', bx(5.2, .16, 1.24), RED, [0, 8.46, 0]); for (let i = 0; i < 6; i++) k.add('lacq', cyl(.09, .09, .95, 8), RED, [-2.3 + i * .92, 8.05, .6]).add('lacq', cyl(.09, .09, .95, 8), RED, [-2.3 + i * .92, 8.05, -.6]); k.roof(6.8, 2.8, 1.1, 3.6, .6, 8.55).sun(0, 10.25, 0, .8); for (const q of [-1, 1]) k.dragon(q * .85, 9.85, 0, q, .62);
    for (const s of [-1, 1]) k.lamp(s * 2.65, 5.62, 0, 1.1); k.done('gate');
  }
  { // phường môn: hai hàng cột sơn son, ô men màu
    const k = new Kit(); for (const s of [-1, 1]) for (const [x, h] of [[3.75, 6.9], [5.0, 5.2]]) { k.add('slab', lathe([[0, 0], [.52, 0], [.56, .2], [.38, .42], [0, .42]], 12), STONE, [s * x, 0, 0]).add('lacq', cyl(.2, .23, h, 14), RED, [s * x, h / 2, 0]).add('bronze', lathe([[0, 0], [.2, 0], [.33, .18], [.24, .42], [0, .72]], 10), GOLD, [s * x, h, 0]); for (const y of [.9, 2.4, h - .5]) k.add('bronze', cyl(.245, .245, .12, 14), GOLD, [s * x, y, 0]); }
    for (const y of [5.55, 6.55]) k.add('lacq', bx(7.6, .22, .3), RED, [0, y, 0]); for (const s of [-1, 1]) for (const y of [4.0, 4.8]) k.add('lacq', bx(1.3, .16, .22), RED, [s * 4.4, y, 0]); for (let i = 0; i < 7; i++) { k.add('roof', bx(.92, .74, .12, .06), [JADE, YEL, 0x2f6aa8, YEL, 0x2f6aa8, YEL, JADE][i], [-3.06 + i * 1.02, 6.05, 0]); for (const q of [-1, 1]) k.add('bronze', new THREE.TorusGeometry(.2, .04, 5, 10), GOLD, [-3.06 + i * 1.02, 6.05, q * .08]); }
    k.sun(0, 7.35, 0, .9); for (const q of [-1, 1]) k.dragon(q * .9, 6.85, 0, q, .85).lamp(q * 2.4, 5.44, 0, 1.05); k.done('pai');
  }
  { // bình phong ở khúc cua
    const k = new Kit(); k.add('slab', bx(9.6, .7, 1.9), STONE, [0, .35, 0]).add('bond', bx(9.0, .9, 1.4), 0xb5694b, [0, 1.15, 0]).add('plaster', bx(9.2, .16, 1.55), CREAM, [0, 1.66, 0]).add('plaster', bx(5.4, 4.4, .9), YEL, [0, 3.9, 0]); for (const s of [-1, 1]) k.add('plaster', bx(1.7, 3.2, .8), YEL, [s * 3.5, 3.3, 0]).add('roof', bx(1.1, 2.2, .05, .06), JADE, [s * 3.5, 3.25, .42]).add('plaster', bx(.9, 2.0, .05), 0xf6dda0, [s * 3.5, 3.25, .44]).add('plaster', limb([V(-.2, -.8, 0), V(.1, -.2, 0), V(-.1, .3, 0), V(.15, .8, 0)], .07, .03, 10, 5), 0x2e7a4c, [s * 3.5, 3.25, .48]).roof(2.4, 1.7, .5, 1.2, .3, 4.95, s * 3.5);
    for (let i = 0; i < 5; i++) for (const s of [-1, 1]) k.add('plaster', ball(.17, [1, 1, .4], 7), i % 2 ? 0xe8606a : 0xf6b8c0, [s * 3.5 + Math.sin(i * 2.1) * .24, 2.6 + i * .33, .5]); k.add('plaster', bx(4.6, 3.5, .05), 0xa5301c, [0, 3.85, .46]).add('roof', new THREE.TorusGeometry(1.42, .13, 7, 30), JADE, [0, 3.9, .52]).add('bronze', cyl(1.02, 1.02, .16, 30), GOLD, [0, 3.9, .5], [1.5708, 0, 0]);
    for (let i = 0; i < 12; i++) { const a = i / 12 * 6.283; k.add('bronze', new THREE.ConeGeometry(.13, .42, 4), GOLD, [Math.cos(a) * 1.2, 3.9 + Math.sin(a) * 1.2, .52], [0, 0, a - 1.5708], [1, 1, .4]); } k.add('plaster', new THREE.TorusGeometry(.62, .07, 5, 22), 0xa5301c, [0, 3.9, .59]).add('plaster', bx(.62, .62, .06), 0xa5301c, [0, 3.9, .58], [0, 0, .785]).add('bronze', ball(.2, [1, 1, .5], 10), GOLD, [0, 3.9, .62]);
    for (const [x, y] of [[-1.85, 2.45], [1.85, 2.45], [-1.85, 5.3], [1.85, 5.3]]) for (const [a, b, r] of [[0, 0, .22], [.27, .05, .16], [-.27, .05, .16]]) k.add('plaster', new THREE.TorusGeometry(r, .055, 5, 12), CREAM, [x + a, y + b, .5]); k.roof(6.8, 2.2, .9, 4.2, .55, 6.1).sun(0, 7.65, 0, .85); for (const q of [-1, 1]) k.dragon(q * .85, 7.25, 0, q, .8); k.done('screen');
  }
  { // cửa thành có lầu
    const k = new Kit(), B = 0xb06247; for (const s of [-1, 1]) k.add('bond', bx(6.4, 6.4, 5), B, [s * 5.3, 3.2, 0]); k.add('bond', bx(4.3, 1.8, 5), B, [0, 5.5, 0]).add('lacq', bx(4.2, 4.8, .3), 0x5c130c, [0, 2.4, -.8]); for (const s of [-1, 1]) { k.add('lacq', bx(1.9, 4.5, .2), RED, [s * 1.0, 2.25, 1.2]); for (let i = 0; i < 4; i++) for (let j = 0; j < 7; j++) k.add('bronze', ball(.075, 1, 5), GOLD, [s * (.35 + i * .42), .6 + j * .58, 1.33]); }
    const g = new THREE.TorusGeometry(2.1, .22, 6, 20, Math.PI); k.add('plaster', g, CREAM, [0, 4.1, 2.5], [0, 0, 0], [1, .9, 1]); for (const s of [-1, 1]) k.add('plaster', bx(.4, 4.1, .4), CREAM, [s * 2.12, 2.05, 2.5]); k.add('plaster', bx(17.4, .3, 5.4), CREAM, [0, 6.5, 0]); for (let i = 0; i < 12; i++) k.add('bond', bx(.95, .75, .5), B, [-8 + i * 1.455, 7.0, 2.4]);
    for (const [y, w, d, h] of [[6.6, 11, 4, 2.7], [10.7, 6.6, 2.8, 1.7]]) { k.add('plaster', bx(w * .8, h, d * .62), YEL, [0, y + h / 2, 0]); const n = Math.round(w / 1.6); for (let i = 0; i <= n; i++) for (const s of [-1, 1]) k.add('lacq', cyl(.15, .15, h, 8), RED, [-w * .46 + i / n * w * .92, y + h / 2, s * d * .44]); for (let i = 0; i < n; i++) k.add('lacq', bx(w / n * .62, h * .62, .08), 0x7c1a10, [-w * .46 + (i + .5) / n * w * .92, y + h * .42, d * .32]).add('roof', bx(w / n * .42, h * .3, .1, .3), GOLD, [-w * .46 + (i + .5) / n * w * .92, y + h * .5, d * .325]); k.add('lacq', bx(w * .96, .22, d * .94), RED, [0, y + h - .05, 0]).roof(w * 1.32, d * 1.65, h * .55, w * .62, .95, y + h, 0, 0, ROYAL); }
    k.sun(0, 14.1, 0, 1).dragon(.9, 13.6, 0, 1, .8).dragon(-.9, 13.6, 0, -1, .8); for (const s of [-1, 1]) k.lamp(s * 3.3, 5.6, 2.9, 1.7); k.done('house');
  }
  { // tháp bát giác bảy tầng
    const k = new Kit(); k.add('bond', cyl(4.6, 4.8, 1.2, 8), 0xb06247, [0, .6, 0]); let y = 1.2, r = 3.3; for (let t = 0; t < 7; t++) { const h = 2.9 - t * .2; k.add('plaster', cyl(r, r * 1.02, h, 8), t % 2 ? 0xe9b98a : 0xdf9a70, [0, y + h / 2, 0], [0, .3927, 0]); for (let i = 0; i < 8; i++) { const a = i * .7854; k.add('lacq', bx(r * .32, h * .56, .12), 0x4a120b, [Math.sin(a) * r * .93, y + h * .42, Math.cos(a) * r * .93], [0, a, 0]).add('plaster', bx(r * .1, h, .14), CREAM, [Math.sin(a + .3927) * r, y + h / 2, Math.cos(a + .3927) * r], [0, a + .3927, 0]); } y += h; const g = new THREE.CylinderGeometry(r * .86, r * 1.32, .55, 8, 1, true), p = g.attributes.position; k.add('roof', g, TILE, [0, y + .2, 0], [0, .3927, 0]).add('plaster', cyl(r * 1.32, r * 1.24, .12, 8), CREAM, [0, y - .1, 0], [0, .3927, 0]); y += .42; r *= .86; } k.add('roof', new THREE.ConeGeometry(r * 1.2, 1.5, 8), TILE, [0, y + .7, 0], [0, .3927, 0]).add('bronze', lathe([[0, 0], [.4, 0], [.5, .4], [.18, .8], [.3, 1.1], [.06, 1.9], [0, 2.4]], 10), GOLD, [0, y + 1.3, 0]); k.done('pagoda');
  }
  { // điện hai tầng mái bên hồ
    const k = new Kit(); k.add('bond', bx(15, 6.2, 9), 0xb06247, [0, 3.1, 0]).add('slab', bx(15.6, .4, 9.6), STONE, [0, 6.3, 0]).add('plaster', bx(11, 3.2, 5.4), YEL, [0, 8, 0]); for (let i = 0; i < 8; i++) for (const s of [-1, 1]) k.add('lacq', cyl(.2, .2, 3.2, 8), RED, [-6.3 + i * 1.8, 8.1, s * 3.8]); for (let i = 0; i < 7; i++) for (const s of [-1, 1]) k.add('lacq', bx(1.15, 2.3, .1), 0x7c1a10, [-5.4 + i * 1.8, 7.8, s * 2.74]); for (const s of [-1, 1]) for (let i = 0; i < 4; i++) k.lamp(-4.5 + i * 3, 9.6, s * 4, 1.4); k.add('lacq', bx(13.4, .3, 8.2), RED, [0, 9.7, 0]).roof(17, 11, 1.9, 11, 1.0, 9.85, 0, 0, ROYAL).add('plaster', bx(9.6, 1.1, 4), YEL, [0, 11.9, 0]).roof(12.2, 6.4, 2.2, 7.4, 1.0, 12.4, 0, 0, ROYAL).sun(0, 15.6, 0, 1.2).dragon(1.1, 15, 0, 1, 1.1).dragon(-1.1, 15, 0, -1, 1.1); k.done('hall');
  }
  { const k = new Kit(); k.add('lacq', cyl(.075, .1, 3.5, 8), RED, [0, 1.75, 0]).add('slab', cyl(.2, .26, .3, 8), STONE, [0, .15, 0]).add('lacq', limb([V(0, 3.3, 0), V(-.3, 3.75, 0), V(-.8, 3.8, 0), V(-1.05, 3.6, 0)], .07, .04, 8, 6), RED, [0, 0, 0]).add('bronze', ball(.12, 1, 7), GOLD, [0, 3.55, 0]).lamp(-1.0, 3.62, 0, 1.0); k.done('post'); } // cột đèn, tay đèn hướng -x
  { const k = new Kit(), c = [0, 1, 2, 3, 4, 5, 6].map(i => V(-4.2 + i * 1.4, 6.3 - Math.sin(i / 6 * Math.PI) * .75, 0)); k.add('lacq', new THREE.TubeGeometry(new THREE.CatmullRomCurve3(c), 20, .018, 4), WOOD); for (const s of [-1, 1]) k.add('lacq', cyl(.09, .13, 6.5, 8), RED, [s * 4.2, 3.25, 0]).add('bronze', ball(.15, 1, 8), GOLD, [s * 4.2, 6.55, 0]); for (let i = 1; i < 6; i++) k.lamp(c[i].x, c[i].y, 0, .72); k.done('string'); }

  // ---------- cầu son ----------
  { const k = new Kit(); k.add('lacq', bx(.2, 1.35, .2), RED, [0, .5, 0]).add('bronze', lathe([[0, 0], [.1, 0], [.17, .1], [.12, .24], [0, .4]], 8), GOLD, [0, 1.17, 0]); k.done('rpost'); }
  { const k = new Kit(); for (const y of [1.0, .28]) k.add('lacq', bx(.13, .1, 4), RED, [0, y, -2]); k.add('lacq', bx(.08, .07, 4), GOLD, [0, .78, -2]); for (let i = 0; i < 8; i++) k.add('lacq', bx(.06, .72, .06), RED, [0, .62, -.25 - i * .5]); for (let i = 1; i < 2; i++) k.add('lacq', bx(.15, 1.05, .15), RED, [0, .5, -2]); k.done('rope'); }
  { const k = new Kit(); for (const s of [-1, 1]) k.add('lacq', bx(.3, .34, 4), 0x8c1d14, [s * 2.4, -.34, 0]).add('lacq', cyl(.18, .22, 8, 8), 0x8c1d14, [s * 2.7, -4.3, -1.9]).add('lacq', bx(.16, 3.6, .14), 0x8c1d14, [s * 1.35, -2, -1.9], [0, 0, s * -.95]); k.add('lacq', bx(6.6, .22, .26), 0x8c1d14, [0, -.26, -1.9]); k.done('bbeam'); }

  // ---------- chướng ngại (kích thước va chạm như cũ) ----------
  { const k = new Kit(), z = [0, 0, 1.5708]; k.add('lacq', cyl(.40, .43, 7.0, 18), RED, [0, .43, 0], z); for (const x of [-3.1, -1.1, 1.1, 3.1]) k.add('bronze', cyl(.455, .455, .16, 18), GOLD, [x, .43, 0], z); for (const x of [-2.1, 0, 2.1]) for (const q of [-1, 1]) k.add('bronze', new THREE.TorusGeometry(.17, .035, 5, 12), GOLD, [x, .52, q * .40], [0, 0, 0]).add('bronze', new THREE.TorusGeometry(.09, .03, 5, 10), GOLD, [x + .26, .5, q * .40]); for (const s of [-1, 1]) k.add('lacq', cyl(.36, .36, .03, 16), 0xd8a070, [s * 3.52, .43, 0], z).add('slab', bx(.5, .3, .95), STONE, [s * 2.2, .1, .1], [0, .2 * s, 0]); k.done('log'); }
  { const k = new Kit(); for (const s of [-1, 1]) k.add('slab', cyl(.38, .42, .3, 10), STONE, [s * 3.3, .15, 0]).add('lacq', cyl(.23, .25, 3.0, 12), RED, [s * 3.3, 1.7, 0]).add('bronze', cyl(.265, .265, .12, 12), GOLD, [s * 3.3, .7, 0]); k.add('lacq', bx(7.4, .2, .5), RED, [0, 1.30, 0]).add('lacq', bx(7.4, .2, .5), RED, [0, 2.12, 0]).add('lacq', bx(6.4, .66, .3), 0x7c120c, [0, 1.71, 0]); for (const q of [-1, 1]) for (let i = 0; i < 5; i++) k.add('bronze', new THREE.TorusGeometry(.2, .045, 5, 14), GOLD, [-2.4 + i * 1.2, 1.71, q * .17]).add('roof', bx(.3, .3, .05, .05), i % 2 ? JADE : ROYAL, [-2.4 + i * 1.2, 1.71, q * .16], [0, 0, .785]).add('bronze', bx(.05, .6, .05), GOLD, [-1.8 + i * 1.2 - (i > 3 ? 4.8 : 0), 1.71, q * .17]); for (let i = 0; i < 13; i++) k.add('bronze', new THREE.ConeGeometry(.07, .2, 5), GOLD, [-2.9 + i * .483, 1.11, 0], [3.1416, 0, 0]); k.roof(8.6, 1.7, .26, 7.0, .16, 2.24, 0, 0, TILE, CREAM, .3); k.done('beam'); }
  { const k = new Kit(); k.add('slab', bx(1.6, .14, 1.0), STONE, [0, .05, 0]).add('bronze', lathe([[0, .1], [.4, .1], [.62, .24], [.66, .42], [.58, .52], [.68, .58], [.68, .64], [.54, .62], [.5, .45], [0, .4]], 18), 0xa8742c, [0, .06, 0], [0, 0, 0], [1.1, 1, .78]); for (const s of [-1, 1]) k.add('bronze', new THREE.TorusGeometry(.13, .04, 6, 12), 0xc08a34, [s * .72, .72, 0], [0, 1.5708, 0]); for (let i = 0; i < 3; i++) k.add('bronze', cyl(.08, .05, .26, 6), 0x8a5c22, [Math.sin(i * 2.09) * .45, .16, Math.cos(i * 2.09) * .3]); k.done('vent'); }

  // ---------- cây cối ----------
  for (let v = 0; v < 2; v++) { // bụi tre
    const cn = [], lf = [], N = 9 + v * 3, cen = V(0, 7, 0); for (let i = 0; i < N; i++) { const a = i * 2.4, r = .3 + rnd() * 1.1, h = 9 + rnd() * 5, lx = Math.cos(a) * (1.2 + rnd() * 2.4), lz = Math.sin(a) * (1.2 + rnd() * 2.4), x0 = Math.cos(a) * r, z0 = Math.sin(a) * r, at = (t) => V(x0 + lx * t * t, h * t - 1.2 * t * t * t, z0 + lz * t * t), col = hsl(.17 + rnd() * .06, .5, .30 + rnd() * .12);
      const g = limb([0, .25, .5, .75, 1].map(at), .115, .03, 16, 6), p = g.attributes.position; cn.push(T(g, col, null, (x, y) => (y * 1.7 % 1) < .16 ? .62 : 1)); for (let j = 0; j < 7; j++) { const t = .38 + j * .1, q = at(Math.min(t, 1.0)), s = 1.7 + rnd() * 1.1; const pl = new THREE.PlaneGeometry(s, s), m = mtx([q.x + (rnd() - .5) * .9, q.y + (rnd() - .5) * .5, q.z + (rnd() - .5) * .9], [rnd() * 3, rnd() * 6, rnd() * 3]); const L = T(pl, 0xffffff, m, (x, y) => .6 + .5 * cl(y / 11)), n = L.attributes.normal, P = L.attributes.position; for (let e = 0; e < n.count; e++) { const d = V(P.getX(e), P.getY(e), P.getZ(e)).sub(cen).normalize().lerp(V(n.getX(e), n.getY(e), n.getZ(e)), .25).normalize(); n.setXYZ(e, d.x, d.y, d.z); } lf.push(L); } }
    (G.cane ??= []).push(merge(cn)); (G.bamL ??= []).push(merge(lf));
  }
  MAT.cane = 'cane'; MAT.bamL = 'bamL'; G.phuL = G.treeL; MAT.phuL = 'phuL';
  const petal = (l, w, up, a, y0 = .02, r0 = .05) => { const g = new THREE.PlaneGeometry(w, l, 2, 4), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const t = p.getY(i) / l + .5, x = p.getX(i) * Math.sin(Math.PI * (.12 + t * .84)); p.setXYZ(i, x, y0 + Math.sin(up) * l * t + t * t * l * .25 + x * x * .9, r0 + Math.cos(up) * l * t * (1 - .25 * t)); } g.computeVertexNormals(); g.applyMatrix4(mtx([0, 0, 0], [0, a, 0])); return g; };
  for (let v = 0; v < 3; v++) { // cụm sen
    const a = []; for (let i = 0; i < 9; i++) { const q = i * 2.4 + v, r = .5 + Math.sqrt(i) * .85, R = .55 + rnd() * .5, y = i % 3 ? .06 : .35 + rnd() * .5, g = new THREE.CircleGeometry(R, 14, .12, 6.05); g.rotateX(-1.5708); const p = g.attributes.position; for (let e = 0; e < p.count; e++) { const d = Math.hypot(p.getX(e), p.getZ(e)) / R, an = Math.atan2(p.getZ(e), p.getX(e)); p.setY(e, d * d * (.10 + .05 * Math.sin(an * 5)) * (y > .2 ? 1.6 : .5)); } g.computeVertexNormals(); a.push(T(g, hsl(.29 + rnd() * .05, .5, .24 + rnd() * .1), mtx([Math.cos(q) * r, y, Math.sin(q) * r], [0, rnd() * 6, 0]), (x, yy, z) => 1.05)); if (y > .2) a.push(T(cyl(.025, .03, y, 5), 0x5d7a35, mtx([Math.cos(q) * r, y / 2, Math.sin(q) * r]))); }
    for (let f = 0; f < 3; f++) { const x = Math.cos(f * 2.2 + v) * 1.15, z = Math.sin(f * 2.2 + v) * 1.15, y = .75 + rnd() * .5, m = mtx([x, y, z], [(rnd() - .5) * .3, rnd() * 6, (rnd() - .5) * .3], 1.25); a.push(T(cyl(.028, .035, y, 5), 0x5d7a35, mtx([x, y / 2, z]))); const op = f === 2 ? .35 : 1; for (const [n, l, w, up, h] of [[8, .46, .26, .45, .62], [7, .42, .22, .85, .72], [5, .34, .18, 1.2, .82]]) for (let i = 0; i < n; i++) a.push(T(petal(l, w, up + (1 - op) * .6, i / n * 6.283 + l * 5), new THREE.Color().setHSL(.94, .75, h - .06), m, (X, Y) => 1)); a.push(T(cyl(.11, .06, .14, 10), 0xe8c23a, m.clone().multiply(mtx([0, .14, 0])))); } (G.lotus ??= []).push(merge(a));
  } MAT.lotus = 'lotus';
}
