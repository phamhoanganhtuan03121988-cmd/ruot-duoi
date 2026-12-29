// Nhân vật dựng trong Blender (tools/blender-ti): lưới + ảnh chất liệu + xương. Cử động dùng chung với Hero.
import * as THREE from 'three';
import { Hero, Ribbon } from './cast.js';
import { stripCheck } from './weave.js';
import { bone } from './sculpt.js';
import mesh from '../assets/ti/pack.bin';
import headC from '../assets/ti/head_c.jpg'; import headN from '../assets/ti/head_n.jpg'; import eyeC from '../assets/ti/eye_c.jpg'; import bodyC from '../assets/ti/body_c.jpg'; import bodyN from '../assets/ti/body_n.jpg'; import shirtC from '../assets/ti/shirt_c.jpg'; import shirtN from '../assets/ti/shirt_n.jpg'; import pantsC from '../assets/ti/pants_c.jpg'; import pantsN from '../assets/ti/pants_n.jpg'; import propsC from '../assets/ti/props_c.jpg'; import propsN from '../assets/ti/props_n.jpg'; import propsR from '../assets/ti/props_r.jpg'; import hairC from '../assets/ti/hair_c.jpg'; import hairN from '../assets/ti/hair_n.jpg';

import teethC from '../assets/ti/teeth_c.jpg'; import hLC from '../assets/ti/handL_c.jpg'; import hLN from '../assets/ti/handL_n.jpg'; import hRC from '../assets/ti/handR_c.jpg'; import hRN from '../assets/ti/handR_n.jpg';
import lanMesh from '../assets/lan/pack.bin';
import lHeadC from '../assets/lan/head_c.jpg'; import lHeadN from '../assets/lan/head_n.jpg'; import lEyeC from '../assets/lan/eye_c.jpg'; import lBodyC from '../assets/lan/body_c.jpg'; import lBodyN from '../assets/lan/body_n.jpg'; import lShirtC from '../assets/lan/shirt_c.jpg'; import lShirtN from '../assets/lan/shirt_n.jpg'; import lPantsC from '../assets/lan/pants_c.jpg'; import lPantsN from '../assets/lan/pants_n.jpg'; import lPropsC from '../assets/lan/props_c.jpg'; import lPropsN from '../assets/lan/props_n.jpg'; import lPropsR from '../assets/lan/props_r.jpg'; import lHairC from '../assets/lan/hair_c.jpg'; import lHairN from '../assets/lan/hair_n.jpg';
import anMesh from '../assets/an/pack.bin';
import anHeadC from '../assets/an/head_c.jpg'; import anHeadN from '../assets/an/head_n.jpg'; import anEyeC from '../assets/an/eye_c.jpg'; import anBodyC from '../assets/an/body_c.jpg'; import anBodyN from '../assets/an/body_n.jpg'; import anShirtC from '../assets/an/shirt_c.jpg'; import anShirtN from '../assets/an/shirt_n.jpg'; import anPantsC from '../assets/an/pants_c.jpg'; import anPantsN from '../assets/an/pants_n.jpg'; import anPropsC from '../assets/an/props_c.jpg'; import anPropsN from '../assets/an/props_n.jpg'; import anPropsR from '../assets/an/props_r.jpg'; import anHairC from '../assets/an/hair_c.jpg'; import anHairN from '../assets/an/hair_n.jpg';
import hgMesh from '../assets/hung/pack.bin';
import hgHeadC from '../assets/hung/head_c.jpg'; import hgHeadN from '../assets/hung/head_n.jpg'; import hgEyeC from '../assets/hung/eye_c.jpg'; import hgBodyC from '../assets/hung/body_c.jpg'; import hgBodyN from '../assets/hung/body_n.jpg'; import hgShirtC from '../assets/hung/shirt_c.jpg'; import hgShirtN from '../assets/hung/shirt_n.jpg'; import hgPantsC from '../assets/hung/pants_c.jpg'; import hgPantsN from '../assets/hung/pants_n.jpg'; import hgPropsC from '../assets/hung/props_c.jpg'; import hgPropsN from '../assets/hung/props_n.jpg'; import hgPropsR from '../assets/hung/props_r.jpg'; import hgHairC from '../assets/hung/hair_c.jpg'; import hgHairN from '../assets/hung/hair_n.jpg';
const packs = {}, tex = async (url, srgb) => { const t = await new THREE.TextureLoader().loadAsync(url); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t; };
const V = (a) => new THREE.Vector3(...a), DOWN = new THREE.Vector3(0, -1, 0);

// răng trên (nửa trên ảnh), răng dưới (nửa dưới), lưỡi (dải giữa)
const teethTex = () => { const c = document.createElement('canvas'); c.width = 384; c.height = 128; const x = c.getContext('2d'); x.fillStyle = '#efe8dc'; x.fillRect(0, 0, 384, 128); for (const [y0, y1, gum] of [[4, 58, 58], [70, 124, 124]]) for (let i = 0; i <= 10; i++) { const u = 7.7 + i / 10 * 368.6; const g = x.createLinearGradient(u - 5, 0, u + 5, 0); g.addColorStop(0, 'rgba(120,84,60,0)'); g.addColorStop(.5, 'rgba(140,104,80,.42)'); g.addColorStop(1, 'rgba(120,84,60,0)'); x.fillStyle = g; x.fillRect(u - 5, y0, 10, y1 - y0); } let g = x.createLinearGradient(0, 40, 0, 60); g.addColorStop(0, 'rgba(184,73,60,0)'); g.addColorStop(1, 'rgba(184,73,60,1)'); x.fillStyle = g; x.fillRect(0, 40, 384, 19); x.fillStyle = '#b8493c'; x.fillRect(0, 59, 384, 9); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; };

// mí mắt: cột trái mí trên, cột phải mí dưới; từ dưới lên: mi, mép mí, da
const lidTex = (k, liner) => { const c = document.createElement('canvas'); c.width = 64; c.height = 128; const x = c.getContext('2d'), st = (r, g, b) => new THREE.Color().setRGB(Math.min(1, k[0] * r), Math.min(1, k[1] * g), Math.min(1, k[2] * b)).getStyle(); [[0, [[0, '#120a07'], [.17, '#1c100b'], [liner ? .275 : .235, liner ? '#1c100b' : '#38201a'], [liner ? .315 : .29, st(.80, .66, .60)], [.42, st(1, .95, .92)], ...(liner ? [[.54, st(.98, .90, .85)], [.585, st(.66, .44, .36)], [.63, st(.96, .89, .84)]] : []), [.68, liner ? st(.95, .87, .81) : st(1, .97, .95)], [1, liner ? st(.82, .66, .56) : st(.74, .56, .48)]]], [32, [[0, '#3a211a'], [.08, st(.9, .55, .5)], [.17, st(1, .72, .66)], [.26, st(.86, .68, .60)], [.40, st(1, .92, .88)], [1, liner ? st(.96, .92, .88) : st(.86, .70, .62)]]]].forEach(([u, g]) => { const q = x.createLinearGradient(0, 128, 0, 0); g.forEach(a => q.addColorStop(...a)); x.fillStyle = q; x.fillRect(u, 0, 32, 128); }); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; };

const SRC = { tun: [mesh, [headC, headN, eyeC, bodyC, bodyN, shirtC, shirtN, pantsC, pantsN, propsC, propsN, propsR, hairC, hairN, teethC, hLC, hLN, hRC, hRN]], lan: [lanMesh, [lHeadC, lHeadN, lEyeC, lBodyC, lBodyN, lShirtC, lShirtN, lPantsC, lPantsN, lPropsC, lPropsN, lPropsR, lHairC, lHairN]], guide: [anMesh, [anHeadC, anHeadN, anEyeC, anBodyC, anBodyN, anShirtC, anShirtN, anPantsC, anPantsN, anPropsC, anPropsN, anPropsR, anHairC, anHairN]], hung: [hgMesh, [hgHeadC, hgHeadN, hgEyeC, hgBodyC, hgBodyN, hgShirtC, hgShirtN, hgPantsC, hgPantsN, hgPropsC, hgPropsN, hgPropsR, hgHairC, hgHairN]] };
export const loadActors = () => Promise.all(Object.keys(SRC).map(id => loadActor(id).catch((e) => console.error(id, e))));
async function loadActor(id) {
  const { MeshoptDecoder: D } = await import('meshoptimizer'); await D.ready; const [mesh, imgs] = SRC[id], LA = id === 'lan' || id === 'guide';
  const buf = new Uint8Array(await new Response(new Blob([mesh]).stream().pipeThrough(new DecompressionStream('deflate-raw'))).arrayBuffer()), hl = new DataView(buf.buffer).getUint32(0, true), head = JSON.parse(new TextDecoder().decode(buf.subarray(4, 4 + hl))); let o = 4 + hl;
  const parts = head.parts.map(h => {
    const v = new Uint8Array(h.v * 28), ix = new Uint8Array(h.i * 4); D.decodeVertexBuffer(v, h.v, 28, buf.subarray(o, o += h.bv)); D.decodeIndexBuffer(ix, h.i, 4, buf.subarray(o, o += h.bi));
    const n = h.v, u16 = new Uint16Array(v.buffer), i8 = new Int8Array(v.buffer), P = new Float32Array(n * 3), N = new Float32Array(n * 3), U = new Float32Array(n * 2), C = new Float32Array(n * 3), SI = new Uint16Array(n * 4), SW = new Float32Array(n * 4);
    for (let i = 0; i < n; i++) { const b = i * 28; for (let c = 0; c < 3; c++) { P[i * 3 + c] = h.lo[c] + u16[i * 14 + c] / 65535 * h.sz[c]; N[i * 3 + c] = i8[b + 12 + c] / 127; C[i * 3 + c] = v[b + 24] / 200; } for (let c = 0; c < 2; c++) U[i * 2 + c] = h.lo[3 + c] + u16[i * 14 + 4 + c] / 65535 * h.sz[3 + c]; for (let c = 0; c < 4; c++) { SI[i * 4 + c] = v[b + 16 + c]; SW[i * 4 + c] = v[b + 20 + c] / 255; } }
    const g = new THREE.BufferGeometry(); for (const [k, a, s] of [['position', P, 3], ['normal', N, 3], ['uv', U, 2], ['color', C, 3], ['skinIndex', SI, 4], ['skinWeight', SW, 4]]) g.setAttribute(k, new THREE.BufferAttribute(a, s)); g.setIndex(new THREE.BufferAttribute(new Uint32Array(ix.buffer), 1)); g.computeBoundingSphere();
    if (h.m) { const mp = [], mn = []; for (let t = 0; t < h.m; t++) { const a = new Float32Array(n * 3), b = new Float32Array(n * 3), L = n * 3, k = h.ms[t] / 32767; for (let i = 0; i < n; i++) for (let c = 0; c < 3; c++) { const j = o + c * n + i; a[i * 3 + c] = ((buf[j] | buf[j + L] << 8) << 16 >> 16) * k; b[i * 3 + c] = (buf[j + L * 2] << 24 >> 24) / 63; } o += L * 3; mp.push(new THREE.BufferAttribute(a, 3)); mn.push(new THREE.BufferAttribute(b, 3)); } g.morphAttributes.position = mp; g.morphAttributes.normal = mn; g.morphTargetsRelative = true; }
    return { n: h.n, g };
  });
  const [hc, hn, ec, bc, bn, sc, sn, pc, pn, qc, qn, qr, rc, rn, tc, lc, ln, xc, xn] = await Promise.all(imgs.map((u, i) => tex(u, [1, 0, 1, 1, 0, 1, 0, 1, 0, 1, 0, 0, 1, 0, 1, 1, 0, 1, 0][i])));
  const wet = { value: 0 }, S = (o) => new THREE.MeshStandardMaterial(o), T = teethTex(),
    // da: ánh sáng thấm nhẹ (viền sáng tối ửng đỏ), sáng đều dưới vành nón, không bóng như sáp; đồ vải chỉ nâng sáng nhẹ
    lit = (m, fill, skin) => { m.onBeforeCompile = (s) => { s.uniforms.uWet = wet; s.fragmentShader = 'uniform float uWet;\n' + s.fragmentShader.replace('#include <map_fragment>', `#include <map_fragment>
      ${skin ? 'float lm = dot(diffuseColor.rgb, vec3(.3, .59, .11)); diffuseColor.rgb = mix(vec3(lm), diffuseColor.rgb, .80) * vec3(1.03, 1.06, 1.12);' : ''}`).replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
      { vec3 V_ = normalize(vViewPosition), up_ = normalize((viewMatrix * vec4(0., 1., 0., 0.)).xyz); float rim = pow(1. - saturate(dot(normal, V_)), 3.);
        reflectedLight.indirectDiffuse += diffuseColor.rgb * vec3(1., .97, .92) * ${fill.toFixed(2)} * (.72 + .28 * dot(normal, up_));
        ${skin ? `float nl = dot(normal, directionalLights[0].direction); reflectedLight.directDiffuse += diffuseColor.rgb * vec3(1., .34, .20) * directionalLights[0].color * .045 * exp(-pow((nl - .02) / .26, 2.)); reflectedLight.indirectDiffuse += diffuseColor.rgb * vec3(1., .62, .48) * rim * .22; reflectedLight.directSpecular *= .55 + uWet * 1.1; reflectedLight.indirectSpecular *= .6 + uWet * .9;` : ''} }`); }; m.customProgramCacheKey = () => 'a' + fill + skin; return m; }, ns = (k) => new THREE.Vector2(k, k);
  const mats = { head: lit(S({ map: hc, normalMap: hn, normalScale: ns(.6), roughness: .60 }), .20, 1), eye: lit(S({ map: ec, color: '#fff3e6', roughness: .25, envMapIntensity: .12 }), .22, 0), lid: lit(S({ map: lidTex(head.lid, LA), roughness: .60, side: THREE.DoubleSide }), .20, 1), strap: lit(S({ color: '#8c3a30', roughness: .75 }), .12, 0), teeth: S({ map: T, roughness: .32, envMapIntensity: .5, side: THREE.DoubleSide }), body: lit(S({ map: bc, normalMap: bn, normalScale: ns(.6), roughness: .62 }), .18, 1), shirt: lit(S({ map: sc, normalMap: sn, roughness: .92, side: THREE.DoubleSide }), .10, 0), pants: lit(S({ map: pc, normalMap: pn, roughness: .94, side: THREE.DoubleSide }), .16, 0), props: lit(S({ map: qc, normalMap: qn, roughnessMap: qr, metalnessMap: qr, roughness: 1, metalness: 1 }), .10, 0), hair: (LA ? m => lit(m, .22, 0) : m => m)(S({ map: rc, normalMap: rn, roughness: .46, vertexColors: true, side: THREE.DoubleSide })) };
  if (tc) { // Tí: đầu, tay, răng, mi từ Humanoit
    mats.teeth = S({ map: tc, roughness: .28, envMapIntensity: .5, side: THREE.DoubleSide }); mats.lash = S({ color: '#0d0807', roughness: .7, side: THREE.DoubleSide }); mats.head.vertexColors = true; mats.eye.roughness = .12; mats.eye.envMapIntensity = .35;
    mats.handL = lit(S({ map: lc, normalMap: ln, normalScale: ns(.6), roughness: .62 }), .18, 1); mats.handR = lit(S({ map: xc, normalMap: xn, normalScale: ns(.6), roughness: .62 }), .18, 1); }
  packs[id] = { head, parts, mats, wet };
}
export const hasActor = (id) => !!packs[id];

export class Actor {
  constructor(d) {
    this.id = d.id; const { head: H, parts, mats } = packs[d.id], J = Object.fromEntries(Object.entries(H.joints).map(([k, a]) => [k, V(a)])), root = this.root = new THREE.Group(), rel = (a, b) => J[a].clone().sub(J[b]).toArray(), B = {};
    B.hips = this.hips = bone(root, J.hips.toArray()); B.spine = this.spine = bone(B.hips, rel('spine', 'hips')); B.chest = this.chest = bone(B.spine, rel('chest', 'spine')); B.head = this.head = bone(B.chest, rel('head', 'chest')); this.hy0 = B.head.position.y;
    // tay chân: xương duỗi thẳng xuống, lúc gắn da thì xoay cho trùng tư thế trong Blender
    const chain = (par, pn, [a, b, c], K, s) => { const u = B[a + K] = bone(par, rel(a + K, pn)), f = B[b + K] = bone(u, [0, -J[b + K].distanceTo(J[a + K]), 0]), e = B[c + K] = bone(f, [0, -J[c + K].distanceTo(J[b + K]), 0]); const d1 = J[b + K].clone().sub(J[a + K]).normalize(), d2 = J[c + K].clone().sub(J[b + K]).normalize(); u.quaternion.setFromUnitVectors(DOWN, d1); f.quaternion.setFromUnitVectors(DOWN, d2.applyQuaternion(u.quaternion.clone().invert())); return { u, f, e, s }; };
    const arm = (K, s) => { const { u, f, e } = chain(B.chest, 'chest', ['u', 'f', 'h'], K, s); return { u, f, h: e, s }; }, leg = (K, s) => { const { u, f, e } = chain(B.hips, 'hips', ['t', 'k', 'a'], K, s); e.quaternion.copy(u.quaternion).multiply(f.quaternion).invert(); return { u, f, t: e, s }; };
    this.aL = arm('L', -1); this.aR = arm('R', 1); this.lL = leg('L', -1); this.lR = leg('R', 1); B.pack = this.pack = bone(B.chest, [0, .05, .10]); this.eR = B.eyeR = bone(B.head, rel('eyeR', 'head')); this.eL = B.eyeL = bone(B.head, rel('eyeL', 'head')); this.face = [];
    if (J.p0) { // Lan, An: tà váy đi theo đùi, đuôi khăn, túi đeo, tóc đuôi ngựa 6 khớp
      delete B.pack; const add = (n, p) => (B[n] = bone(B[p], rel(n, p))); this.skirt = ['sFL', 'sFR', 'sBL', 'sBR'].map(n => add(n, 'hips')); this.sash = [add('sash', 'hips'), add('sash2', 'sash')]; this.bag = add('bag', 'hips'); this.tail = [0, 1, 2, 3, 4, 5].map(i => add('p' + i, i ? 'p' + (i - 1) : 'head')); if (J.k0) this.knot = [add('k0', 'head'), add('k1', 'k0')]; }
    root.updateMatrixWorld(true); const skel = new THREE.Skeleton(H.bones.map(n => B[n]));
    for (const { n, g } of parts) { const m = new THREE.SkinnedMesh(g, mats[n]); m.castShadow = m.receiveShadow = true; if (n === 'eye') m.castShadow = false; m.frustumCulled = false; if (n === 'teeth' || n === 'lid' || n === 'lash') m.castShadow = false; if (g.morphAttributes.position) { m.morphTargetInfluences = Array(g.morphAttributes.position.length).fill(0); this.face.push(m.morphTargetInfluences); } root.add(m); m.bind(skel, new THREE.Matrix4()); }
    for (const l of [this.aL, this.aR, this.lL, this.lR]) for (const k of ['u', 'f', 'h', 't']) l[k]?.quaternion.identity();
    // giọt mồ hôi: lăn theo đường đo sẵn trên mặt
    this.wet = packs[d.id].wet; this.drops = (H.sweat || []).map((s, i) => ({ p: s.p.map(a => V(a).sub(J.head)), n: s.p.map(a => V(a.slice(3)).normalize()), r: s.r, t: (i * .37) % 1, v: s.p.length && s.p[0][1] - s.p[s.p.length - 1][1] > .015 ? .16 + (i % 4) * .05 : .05 }));
    const dg = new THREE.LatheGeometry([[0, -1], [.5, -.88], [.86, -.5], [1, 0], [.84, .5], [.5, 1], [.2, 1.5], [0, 1.8]].map(a => new THREE.Vector2(...a)), 10), dm = this.dm = new THREE.InstancedMesh(dg, new THREE.MeshStandardMaterial({ color: '#fff6ec', roughness: .06, metalness: 0, transparent: true, opacity: .5, envMapIntensity: 1.6, depthWrite: false }), Math.max(1, this.drops.length)); dm.frustumCulled = false; dm.visible = false; this.head.add(dm);
    this.ribs = []; this.pans = []; this.sway = []; this.ph = 0; this.blend = { run: 0, jump: 0, slide: 0, fall: 0 };
    if (d.id !== 'tun') return;
    this.fitBody(J);
    const sm = stripCheck('#ecd9c6', '#a23d3a'), sf = stripCheck('#ecd9c6', '#a23d3a', 5, .95), rib = (w, f, m = sm) => { const r = new Ribbon(w, m); if (m === sf) r.wave = .18; this.chest.add(r.m); this.ribs.push([r, f]); }, at = (y, T) => { let i = 0; while (i < T.length - 2 && y < T[i + 1][0]) i++; const [a, b] = [T[i], T[i + 1]], k = Math.max(0, Math.min(1, (y - a[0]) / (b[0] - a[0]))); return a[1] + (b[1] - a[1]) * k; };
    // hai đuôi khăn thả trước ngực (bám mặt áo), gió thổi thì áp vào người và phất nhẹ sang bên
    const chestZ = [[.21, -.100], [.15, -.118], [.09, -.140], [.03, -.154], [-.06, -.156], [-.12, -.158]];
    const front = (w, x, y, len, ph, lean) => rib(w, (q, t, wi, sp) => { const Y = y - q * len * (1 - .06 * wi); return [x + lean * q + Math.sin(q * 3.4 - t * sp * .55 + ph) * (.004 + .020 * wi) * q, Y, at(Y, chestZ) - .019 + Math.max(0, Y - .176) * 1.5 - Math.abs(Math.sin(q * 4 - t * sp * .6 + ph)) * .022 * q * wi, .80 + q * .25, Math.sin(ph) * .06]; }, sf);
    front(.098, .058, .240, .335, .3, .016); front(.080, -.066, .240, .282, 2.1, -.012);
    // đuôi dài sau lưng chỉ bung ra khi chạy
    const back = (w, x, y, z, len, ph, dx) => rib(w, (q, t, wi, sp, lift) => { const o = Math.min(1, wi * 1.4), h = q * len * o; return [x + (dx * Math.min(1, q * 2.2) + Math.sin(q * 4 - t * sp * .7 + ph) * .08 * q) * o, y + (-q * (.10 + .16 * q) * wi * len / .7 + Math.sin(q * 5.2 - t * sp + ph) * .09 * q * wi + q * lift) * o, z + h * .95, (.80 + q * .35) * o, .9 + Math.sin(q * 3 - t * sp * .5 + ph) * .28 * q * wi]; });
    back(.15, .060, .235, .02, .58, 0, .15); back(.13, .050, .225, .0, .42, 1.4, .12);
  }
}
// ---- biểu cảm: 0 vui, 1 ngạc nhiên, 2 gan dạ, 3 lo lắng, 4 mệt, 5 chớp mắt ----
export const FACES = ['happy', 'surprise', 'angry', 'worry', 'tired'];
const rnd = (a, b) => a + Math.random() * (b - a);
Actor.prototype.feel = function (name, sec = 1.2, k = 1) { this.burst = { i: FACES.indexOf(name), t: sec, k }; };
Actor.prototype.express = function (dt, st, t) {
  const F = this.fx ??= { w: [0, 0, 0, 0, 0], v: [0, 0, 0, 0, 0], bl: 2, bt: -1, gx: 0, gy: 0, tx: 0, ty: 0, gt: 1, mt: 3, mi: 0, tilt: 0 }, M = this.mood || {}, tg = [0, 0, 0, 0, 0];
  if (st === 'idle') { // sảnh chờ: tự đổi nét mặt, phần lớn là tươi hoặc thản nhiên
    F.mt -= dt; if (F.mt < 0) { const S = [[0, .95, 3], [-1, 0, 2.4], [2, .8, 2.4], [0, .45, 3], [-1, 0, 2], [1, .75, 1.3], [0, .85, 2.6], [3, .6, 2], [-1, 0, 2], [4, .95, 3.4]]; F.mi = (F.mi + 1) % S.length; F.cur = S[F.mi]; F.mt = F.cur[2]; } if (F.cur && F.cur[0] >= 0) tg[F.cur[0]] = F.cur[1];
  } else if (st === 'fall') tg[1] = 1; else if (M.dead) { tg[M.deadT < .9 ? 1 : 4] = 1; }
  else if (M.boost) tg[0] = 1;
  else { const c = M.chase || 0, y = (M.tired || 0) * (1 - c); tg[3] = c * .85; tg[4] = y * .75; tg[2] = (1 - c) * (1 - y) * .75; if (st === 'jump') { tg[1] = .45; tg[2] *= .4; tg[4] *= .4; } if (st === 'slide') { tg[2] = Math.max(tg[2], .9); tg[4] *= .3; } }
  if (this.burst) { const b = this.burst; b.t -= dt; for (let i = 0; i < 5; i++) tg[i] *= .1; tg[b.i] = b.k; if (b.t < 0) this.burst = null; }
  for (let i = 0; i < 5; i++) { F.v[i] += ((tg[i] - F.w[i]) * 150 - F.v[i] * 21) * Math.min(dt, .033); F.w[i] = Math.max(0, Math.min(1.08, F.w[i] + F.v[i] * Math.min(dt, .033))); }
  // chớp mắt, thỉnh thoảng chớp đôi
  F.bl -= dt; if (F.bl < 0) { F.bt = 0; F.bl = Math.random() < .18 ? .28 : rnd(1.6, 4.4); } let b = 0; if (F.bt >= 0) { F.bt += dt; const q = F.bt; b = q < .06 ? q / .06 : q < .10 ? 1 : 1 - (q - .10) / .12; if (b <= 0) { b = 0; F.bt = -1; } }
  const w = F.w, open = Math.max(0, 1 + w[1] * .45 - w[4] * .50 - w[0] * .28 - w[2] * .1), br = Math.sin(t * (st === 'idle' ? 2.2 : 9)), pant = w[4] * .14 * br, eps = .03 * Math.sin(t * 1.3);
  for (const m of this.face) { for (let i = 0; i < 5; i++) m[i] = w[i]; m[4] = Math.max(0, w[4] + pant); m[0] = Math.max(0, w[0] + (st === 'idle' ? (this.knot ? .22 : this.tail ? .06 : .15) * (1 - w[2] - w[3] * .8 - w[1] * .8) + eps : 0)); m[5] = b * open; }
  F.sw = (F.sw || 0) + (Math.min(1, w[4] * 1.2) - (F.sw || 0)) * (1 - Math.exp(-dt * (w[4] > .3 ? 2.2 : 1.2))); this.sweat(F.sw, dt);
  // mắt liếc từng nhịp ngắn như người thật
  F.gt -= dt; if (F.gt < 0) { const wide = M.chase > .5 ? .24 : .15; F.tx = Math.random() < .4 ? 0 : rnd(-wide, wide); F.ty = rnd(-.07, .06); F.gt = rnd(.5, 2.2); } const s = 1 - Math.exp(-dt * 32); F.gx += (F.tx - F.gx) * s; F.gy += (F.ty - F.gy) * s;
  for (const e of [this.eL, this.eR]) e.rotation.set(F.gy, F.gx, 0);
  // đầu nghiêng, gật theo cảm xúc và nhìn theo hướng mắt
  F.tilt += ((w[0] * .07 - w[3] * .05) - F.tilt) * (1 - Math.exp(-dt * 6)); F.hx = (F.hx || 0) + (F.gx - (F.hx || 0)) * (1 - Math.exp(-dt * 3)); this.head.rotation.x += w[4] * .10 - w[1] * .07 + w[2] * .05 + F.gy * .3; this.head.rotation.y += F.hx * .5; this.head.rotation.z += F.tilt + Math.sin(t * .9) * .012;
};
// vải và tóc của Lan: mỗi khớp là một lò xo nhỏ đuổi theo góc đích nên đung đưa trễ nhịp
Actor.prototype.flow = function (dt, t) {
  const B = this.blend, w = Math.min(1, B.run + B.jump + B.slide + B.fall), p = this.ph, tl = this.lL.u.rotation.x, tr = this.lR.u.rotation.x, h = Math.min(dt, .033), P = this.sp ??= new Map();
  const go = (b, ax, goal, k = 140, c = 15) => { const key = b.uuid + ax, s = P.get(key) || { x: b.rotation[ax], v: 0 }; for (let i = 0; i < 2; i++) { s.v += ((goal - s.x) * k - s.v * c) * h / 2; s.x += s.v * h / 2; } b.rotation[ax] = s.x; P.set(key, s); };
  const [FL, FR, BL, BR] = this.skirt, kn = (l) => Math.min(0, l.f.rotation.x + .6) * .22;
  for (const [b, a, s] of [[FL, tl, -1], [FR, tr, 1]]) { b.rotation.x = Math.max(a * 1.04, -.05 - .03 * w); go(b, 'z', s * (.03 * w) + Math.sin(p + s) * .03 * w); }
  for (const [b, l, a, s] of [[BL, this.lL, tl, -1], [BR, this.lR, tr, 1]]) { go(b, 'x', Math.max(-1.05, Math.min(a * .95, .03) - .10 * w + kn(l) - B.jump * .15 - B.fall * .5 + Math.sin(p * 2 + s) * .04 * w), 320, 26); go(b, 'z', s * .04 * w + Math.sin(p - .6) * .04 * w); }
  if (this.knot) return this.flowAn(go, w, p, t, tl); if (this.id === 'hung') return this.flowHung(go, w, p, t, tl);
  const [s1, s2] = this.sash; s1.rotation.x = Math.max(0, tr * .62, tl * .55) + .03 * w; go(s1, 'z', Math.sin(p - .5) * .07 * w + Math.sin(t * 1.3) * .012, 60, 7); s2.rotation.x = Math.max(0, tr - s1.rotation.x) * .8; go(s2, 'z', Math.sin(p - 1.3) * .16 * w + Math.sin(t * 1.3 - .6) * .02, 60, 6);
  this.bag.rotation.x = Math.max(0, tr) * .22 + Math.sin(p * 2) * .035 * w; go(this.bag, 'z', (.05 + Math.max(0, tr) * .10) * w + Math.sin(p) * .04 * w, 90, 8);
  const lean = -(this.hips.rotation.x + this.spine.rotation.x + this.chest.rotation.x + this.head.rotation.x) * .55;
  this.tail.forEach((b, i) => { go(b, 'x', (i ? 0 : Math.max(-.9, Math.min(.25, lean * w))) + w * [-.24, -.15, -.12, -.08, -.02, .04][i] + Math.sin(p * 2 - i * .85) * (.05 + .022 * i) * w - B.fall * [1.1, .3, .2, .1, 0, 0][i] + Math.sin(t * 1.3 - i * .55) * .014, 110 - i * 10, 11 - i * .8); go(b, 'z', Math.sin(p - i * .6) * (.05 + .02 * i) * w + Math.sin(t * .9 - i * .5) * .016 - (i ? 0 : this.head.rotation.z * .6), 90 - i * 8, 9); });
};
// An: khăn đỏ thả sau hông trái, đuôi khăn trùm và bím tóc
Actor.prototype.flowAn = function (go, w, p, t, tl) {
  const B = this.blend, [s1, s2] = this.sash, [k0, k1] = this.knot, lean = -(this.hips.rotation.x + this.spine.rotation.x + this.chest.rotation.x + this.head.rotation.x) * .6;
  go(s1, 'x', Math.min(0, tl * .55) - .42 * w - B.jump * .25 - B.fall * .7 + Math.sin(p * 2) * .06 * w, 120, 13); go(s1, 'z', Math.sin(p - .4) * .08 * w + Math.sin(t * 1.2) * .012, 70, 8);
  go(s2, 'x', -.38 * w + Math.sin(p * 2 - 1.1) * .16 * w - B.fall * .5 + Math.sin(t * 1.3 - .6) * .02, 90, 8); go(s2, 'z', Math.sin(p - 1.2) * .14 * w, 60, 7);
  go(k0, 'x', .42 * (1 - w) + lean * .4 * w + Math.sin(p * 2) * .12 * w - B.fall * .8 + Math.sin(t * 1.5) * .03, 110, 9); go(k0, 'y', Math.sin(p - .5) * .16 * w, 80, 8); go(k1, 'x', .40 * (1 - w) + Math.sin(p * 2 - 1.2) * .24 * w + Math.sin(t * 1.5 - .7) * .04, 90, 7); go(k1, 'y', Math.sin(p - 1.4) * .26 * w, 70, 7);
  this.tail.forEach((b, i) => { go(b, 'x', (i ? 0 : Math.max(-.5, Math.min(.35, lean * w))) + w * [-.10, -.07, -.05, -.03, 0, .03][i] + Math.sin(p * 2 - i * .8) * (.03 + .014 * i) * w - B.fall * [.7, .3, .2, .1, 0, 0][i] + Math.sin(t * 1.3 - i * .55) * .008, 120 - i * 10, 12 - i * .8); go(b, 'z', w * [.10, .03, 0, -.03, -.03, 0][i] + Math.sin(p - i * .6) * (.035 + .012 * i) * w + Math.sin(t * .9 - i * .5) * .010, 90 - i * 8, 10); });
};
// Hùng: hai đuôi đai đỏ bay sau hông trái, chỏm lông mũ
Actor.prototype.flowHung = function (go, w, p, t, tl) {
  const B = this.blend, [s1, s2] = this.sash, lean = -(this.hips.rotation.x + this.spine.rotation.x + this.chest.rotation.x + this.head.rotation.x) * .5;
  go(s1, 'x', Math.min(0, tl * .5) - .62 * w - B.jump * .25 - B.fall * .7 + Math.sin(p * 2) * .07 * w, 110, 12); go(s1, 'z', Math.sin(p - .4) * .08 * w + Math.sin(t * 1.2) * .012, 70, 8);
  go(s2, 'x', -.42 * w + Math.sin(p * 2 - 1.1) * .22 * w - B.fall * .5 + Math.sin(t * 1.3 - .6) * .025, 80, 7); go(s2, 'z', Math.sin(p - 1.2) * .16 * w + Math.sin(t * .9) * .015, 60, 7);
  this.tail.forEach((b, i) => { go(b, 'x', (i ? 0 : Math.max(-.6, Math.min(.2, lean * w))) + w * [-.05, .10, -.12, -.20, -.22, -.14][i] + Math.sin(p * 2 - i * .85) * (.05 + .026 * i) * w - B.fall * [.6, .3, .2, .1, 0, 0][i] + Math.sin(t * 1.3 - i * .55) * .016, 110 - i * 10, 11 - i * .8); go(b, 'z', Math.sin(p - i * .6) * (.05 + .024 * i) * w + Math.sin(t * .9 - i * .5) * .018 - (i ? 0 : this.head.rotation.z * .5), 90 - i * 8, 9); });
};
const _m = new THREE.Matrix4(), _p = new THREE.Vector3(), _n = new THREE.Vector3(), _x = new THREE.Vector3(), _y = new THREE.Vector3();
Actor.prototype.sweat = function (w, dt) {
  this.wet.value = w; this.dm.visible = w > .03; if (!this.dm.visible) return;
  this.drops.forEach((d, i) => { d.t += dt * d.v; if (d.t > 1) d.t -= 1; const f = Math.min(.999, d.t) * (d.p.length - 1), k = f | 0, u = f - k; _p.lerpVectors(d.p[k], d.p[k + 1], u); _n.lerpVectors(d.n[k], d.n[k + 1], u).normalize(); _y.set(0, 1, 0).addScaledVector(_n, -_n.y).normalize(); _x.crossVectors(_y, _n);
    const s = d.r * Math.min(1, w * 1.3) * Math.min(1, d.t * 7) * Math.min(1, (1 - d.t) * 8); _p.addScaledVector(_n, s * .15); _m.makeBasis(_x.multiplyScalar(s), _y.multiplyScalar(s * 1.25), _n.multiplyScalar(s * .6)).setPosition(_p); this.dm.setMatrixAt(i, _m); }); this.dm.instanceMatrix.needsUpdate = true;
};
Actor.prototype.update = function (dt, st, speed, t) { Hero.prototype.update.call(this, dt, st, speed, t); if (this.skirt) this.flow(dt, t); if (this.id === 'tun') { this.stride(); this.stand(); } this.express(dt, st, t); };
// Tí đứng chờ: tay buông hơi dang, lòng bàn tay úp vào người
Actor.prototype.stand = function () { const B = this.blend, id = Math.max(0, 1 - B.run - B.jump - B.slide - B.fall); for (const a of [this.aL, this.aR]) { a.u.rotation.z += a.s * .13 * id; a.f.rotation.z += a.s * .10 * id; a.f.rotation.x -= .16 * id; a.h.rotation.y = a.s * .7 * id; } };
// ---- Tí: tỉ lệ thân và nhịp chạy ----
// khoá một chu kỳ chân: [thời điểm, đùi so với phương đứng (+ ra trước), gối gập, bàn chân so với mặt đất]; 0 = chạm đất, ~.38 = rời đất
const GAIT = [[0, .44, .22, .08], [.09, .28, .94, 0], [.22, -.16, .80, -.10], [.35, -.62, .14, -.98], [.48, -.58, 1.05, -1.45], [.63, .14, 1.98, -1.30], [.78, 1.12, 1.72, -.50], [.90, .98, .86, .10]];
const gait = (u, c) => { // nội suy vòng, mượt
  u -= Math.floor(u); const n = GAIT.length; let i = n - 1; while (i > 0 && GAIT[i][0] > u) i--; const K = (j) => { const w = Math.floor(j / n), g = GAIT[j - w * n]; return [g[0] + w, g[c]]; };
  const a = K(i - 1), b = K(i), d = K(i + 1), e = K(i + 2), h = d[0] - b[0], t = (u - b[0]) / h, m0 = (d[1] - a[1]) / (d[0] - a[0]) * h, m1 = (e[1] - b[1]) / (e[0] - b[0]) * h, t2 = t * t, t3 = t2 * t;
  return (2 * t3 - 3 * t2 + 1) * b[1] + (t3 - 2 * t2 + t) * m0 + (3 * t2 - 2 * t3) * d[1] + (t3 - t2) * m1; };
// độ cao hông trong nửa chu kỳ, đo trên lưới dép thật (tools/blender-ti/do-nhip-chay.mjs): đổi GAIT hay tỉ lệ chân thì đo lại
const BOB = [0.809, 0.82, 0.835, 0.833, 0.821, 0.815, 0.817, 0.82, 0.82, 0.819, 0.815, 0.809, 0.803, 0.802, 0.814, 0.825, 0.825, 0.832, 0.848, 0.858, 0.861, 0.857, 0.844, 0.824];
const LEG = .95, FOOT = .87, OFF = .61, LEAN = -.25;
Actor.prototype.fitBody = function (J) {
  for (const l of [this.lL, this.lR]) { l.u.scale.setScalar(LEG); l.t.scale.setScalar(FOOT); }
  for (const a of [this.aL, this.aR]) { a.u.position.x *= 1.10; a.u.scale.setScalar(1.05); a.h.scale.setScalar(.98); }
  this.pack.scale.setScalar(.90); this.head.scale.setScalar(1.05);
  this.bob = BOB; this.legDrop = (J.tL.y - J.aL.y) * (1 - LEG) + J.aL.y * (1 - LEG * FOOT);
};
Actor.prototype.stride = function () {
  const B = this.blend, r = B.run, id = Math.max(0, 1 - r - B.jump - B.slide - B.fall), p = this.ph, H = this.hips, add = (o, k, now, old) => { o[k] += (now - old) * r; };
  H.position.y -= this.legDrop * id; if (r < .001) return;
  add(H.rotation, 'x', LEAN, -.14); add(this.spine.rotation, 'x', -.19, -.07); add(this.chest.rotation, 'x', -.17, -.09); add(this.head.rotation, 'x', .50, .22);
  const v = ((p / (2 * Math.PI) + OFF) % .5) * 2 * this.bob.length, i = Math.floor(v) % this.bob.length, n = (i + 1) % this.bob.length; add(H.position, 'y', this.bob[i] + (this.bob[n] - this.bob[i]) * (v % 1), .9 + Math.abs(Math.cos(p)) * .085);
  for (const [o, ph] of [[this.lL, p], [this.lR, p + Math.PI]]) { const q = Math.sin(ph), kn = Math.max(0, Math.sin(ph - 1.75)), u = ph / (2 * Math.PI) + OFF, a = gait(u, 1), k = gait(u, 2); add(o.u.rotation, 'x', a - LEAN, q * .98 + .22); add(o.f.rotation, 'x', -k, -(.22 + kn * 1.75)); add(o.t.rotation, 'x', Math.max(-.75, Math.min(.45, gait(u, 3) - a + k)), -.15 + q * .35 - kn * .5); }
  for (const [o, ph] of [[this.aL, p + Math.PI], [this.aR, p]]) { const q = Math.sin(ph); add(o.u.rotation, 'x', q * 1.08 - .06, q - .12); add(o.f.rotation, 'x', 1.62 + q * .26, 1.45 + q * .35); }
};
