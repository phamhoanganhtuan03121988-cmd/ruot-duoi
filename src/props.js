// Dựng hình khối: gạch, cột, tượng, cây cối, nhân vật, quái thú
import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import { M, rnd, fireMat, glowTex } from './materials.js';

const V = (x, y, z) => new THREE.Vector3(x, y, z);
const mtx = (p = [0, 0, 0], r = [0, 0, 0], s = 1) => new THREE.Matrix4().compose(V(...p), new THREE.Quaternion().setFromEuler(new THREE.Euler(...r)), Array.isArray(s) ? V(...s) : V(s, s, s));

function boxUV(g, k = .42) {
  const p = g.attributes.position, n = g.attributes.normal, uv = new Float32Array(p.count * 2), ox = rnd(), oy = rnd();
  for (let i = 0; i < p.count; i++) {
    const ax = Math.abs(n.getX(i)), ay = Math.abs(n.getY(i)), az = Math.abs(n.getZ(i));
    let u, v; if (ay > ax && ay > az) { u = p.getX(i); v = p.getZ(i); } else if (ax > az) { u = p.getZ(i); v = p.getY(i); } else { u = p.getX(i); v = p.getY(i); }
    uv[i * 2] = u * k + ox; uv[i * 2 + 1] = v * k + oy;
  }
  g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); return g;
}
const C = new THREE.Color();
// chuẩn hoá geometry: không index, có màu đỉnh; fn(x,y,z)->hệ số sáng
function T(g, col = 0xffffff, m, fn) {
  if (g.index) g = g.toNonIndexed();
  if (m) g.applyMatrix4(m);
  for (const k of Object.keys(g.attributes)) if (!['position', 'normal', 'uv'].includes(k)) g.deleteAttribute(k);
  const p = g.attributes.position, c = new Float32Array(p.count * 3); C.set(col);
  for (let i = 0; i < p.count; i++) { const f = fn ? fn(p.getX(i), p.getY(i), p.getZ(i)) : 1; c[i * 3] = C.r * f; c[i * 3 + 1] = C.g * f; c[i * 3 + 2] = C.b * f; }
  g.setAttribute('color', new THREE.BufferAttribute(c, 3)); return g;
}
const merge = (a) => mergeGeometries(a, false);
const block = (w, h, d, r = .05) => boxUV(new RoundedBoxGeometry(w, h, d, 1, Math.min(r, w * .3, h * .3, d * .3)));
const ball = (r, s, d = 14) => { const g = new THREE.SphereGeometry(r, d, Math.max(8, d * .7 | 0)); g.applyMatrix4(mtx([0, 0, 0], [0, 0, 0], s)); g.computeVertexNormals(); return g; };
const cyl = (a, b, h, n = 12) => new THREE.CylinderGeometry(a, b, h, n);
const cap = (r, l, n = 10) => new THREE.CapsuleGeometry(r, l, 4, n);
const grey = () => { const v = .72 + rnd() * .4; return new THREE.Color(v * (1 + rnd() * .06), v, v * (.94 + rnd() * .05)); };
function rough(g, k) { // làm méo nhẹ cho tự nhiên (giữ các đỉnh trùng nhau dính liền)
  const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i); const q = Math.sin(x * 3.1 + y * 5.7 + z * 4.3) + Math.sin(x * 7.3 - z * 6.1 + y * 2.2) * .5; p.setXYZ(i, x + q * k, y + Math.sin(q * 3 + x) * k * .6, z + Math.cos(q * 2 + z) * k); }
  g.computeVertexNormals(); return g;
}

export const LANE = 2.1, HW = 3.15, ROW = 2;

// ---------- nền đường ----------
function paving() { // ô 1 làn × 2m
  const a = []; const rows = rnd() < .5 ? [.95, 1.05] : [1.12, .88]; let z = -1;
  for (const d of rows) {
    const cut = [[2.1], [1.2, .9], [.8, 1.3], [1.05, 1.05]][1 + (rnd() * 3 | 0)]; let x = -1.05;
    for (const w of cut) { a.push(T(block(w - .035, .5, d - .035, .07), grey(), mtx([x + w / 2, -.25 - rnd() * .045, z + d / 2], [(rnd() - .5) * .012, 0, (rnd() - .5) * .012]))); x += w; }
    z += d;
  }
  return merge(a);
}
function planks() {
  const a = []; for (let i = 0; i < 4; i++) { const v = .5 + rnd() * .35; a.push(T(block(2.06, .13, .44, .03), new THREE.Color(v, v * .82, v * .62), mtx([(rnd() - .5) * .08, -.07 - rnd() * .03, -.75 + i * .5], [0, (rnd() - .5) * .05, (rnd() - .5) * .02]))); }
  return merge(a);
}
function rubbleEdge() { const a = []; for (let i = 0; i < 5; i++) a.push(T(rough(block(.4 + rnd() * .4, .4, .3 + rnd() * .3, .08), .04), grey(), mtx([-.9 + i * .45, -.3 - rnd() * .3, rnd() * .25], [rnd(), rnd(), rnd()]))); return merge(a); }

// ---------- kiến trúc ----------
function wallSeg(h, broken) { // lan can 2m
  const a = []; let y = 0; const rows = Math.max(1, Math.round(h / .42));
  for (let r = 0; r < rows; r++) { let z = -1; while (z < .98) { const w = Math.min(1 - z, .5 + rnd() * .5); if (!(broken && r >= rows - 2 && rnd() < .55)) a.push(T(block(.52, .41, w - .03, .05), grey(), mtx([(rnd() - .5) * .05, y + .2, z + w / 2]))); z += w; } y += .42; }
  if (!broken) a.push(T(block(.72, .18, 2, .05), grey(), mtx([0, y + .08, 0]))); return merge(a);
}
function baseSeg() { // thân đê đá phía dưới, 4m
  const a = []; const shade = (x, y) => .5 + .5 * Math.min(1, Math.max(0, (y + 7) / 6));
  for (const s of [-1, 1]) {
    for (let r = 0; r < 6; r++) { let z = -2; while (z < 1.98) { const w = Math.min(2 - z, .9 + rnd() * .8); a.push(T(block(.7, 1.02, w - .04, .06), grey(), mtx([s * (3.05 + r * .07 + rnd() * .05), -.75 - r * 1.05, z + w / 2]), shade)); z += w; } }
    a.push(T(block(.9, 7, .8, .08), grey(), mtx([s * 3.5, -3.9, -1.6]), shade), T(block(1.1, .35, 1.0, .06), grey(), mtx([s * 3.52, -.5, -1.6])));
    a.push(T(block(.34, .34, 4, .05), grey(), mtx([s * 3.5, -.2, 0])));
  }
  return merge(a);
}
const lathe = (pts, n = 14) => boxUV(new THREE.LatheGeometry(pts.map(p => new THREE.Vector2(p[0], p[1])), n));
function pillar(h, broken) {
  const a = [T(block(1.1, .35, 1.1), grey(), mtx([0, .17, 0])), T(block(.92, .25, .92), grey(), mtx([0, .46, 0]))]; let y = .58;
  while (y < h - .4) { const q = .7 + rnd() * .3; a.push(T(lathe([[0, 0], [.33, 0], [.37, .05], [.37, q - .05], [.33, q], [0, q]]), grey(), mtx([(rnd() - .5) * .05, y, (rnd() - .5) * .05], [0, rnd() * 3, 0]))); y += q; }
  if (broken) a.push(T(rough(block(.7, .5, .7, .1), .06), grey(), mtx([.05, y + .1, 0], [.3, .4, .25]))); else a.push(T(block(.95, .22, .95), grey(), mtx([0, y + .1, 0])), T(block(1.2, .3, 1.2), grey(), mtx([0, y + .35, 0])));
  return merge(a);
}
function arch() { // cổng đá bắc ngang đường
  const a = [];
  for (const s of [-1, 1]) {
    a.push(T(block(1.5, .5, 1.7), grey(), mtx([s * 4.1, .25, 0])));
    for (let r = 0; r < 6; r++) a.push(T(block(1.15 + rnd() * .08, .84, 1.3 + rnd() * .1, .07), grey(), mtx([s * 4.1, .9 + r * .85, 0])));
    a.push(T(block(1.5, .3, 1.6), grey(), mtx([s * 4.1, 5.55, 0])));
    a.push(T(block(.35, 3.6, .25), grey(), mtx([s * 4.1, 2.6, .75])));
  }
  for (let i = 0; i < 6; i++) a.push(T(block(1.68, .95, 1.4 + rnd() * .1, .08), grey(), mtx([-4.15 + i * 1.66, 6.15, 0])));
  a.push(T(block(10.6, .3, 1.8), grey(), mtx([0, 6.78, 0])));
  for (let r = 0; r < 4; r++) a.push(T(block(6.4 - r * 1.6, .62, 1.3 - r * .12, .08), grey(), mtx([0, 7.2 + r * .62, 0])));
  a.push(T(ball(.5, [1, 1.5, 1]), grey(), mtx([0, 10, 0])));
  for (const s of [-1, 1]) a.push(T(lathe([[0, 0], [.5, 0], [.55, .3], [.3, .6], [.36, .9], [.12, 1.6], [0, 1.9]], 10), grey(), mtx([s * 4.3, 6.9, 0])));
  return merge(a);
}
function face() { // tượng mặt đá cười (cao ~8m)
  const a = [], g = new THREE.Color(.95, .92, .86), k = (y) => .75 + .25 * Math.min(1, y / 5);
  const add = (geo, p, r, s) => a.push(T(boxUV(geo, .3), g, mtx(p, r, s)));
  for (let r = 0; r < 4; r++) for (let i = 0; i < 6; i++) add(block(1.62, 1, 1.6, .08), [-4 + i * 1.6, .5 + r, -1.1]);
  add(ball(2.3, [.95, 1.18, .8], 28), [0, 4.1, .1]);
  add(ball(1.5, [1.05, .7, .7], 20), [0, 2.4, .75]);             // hàm
  add(ball(.42, [.72, 1.75, 1.15], 14), [0, 4.0, 1.95]);          // sống mũi
  add(ball(.36, [1.75, .75, 1], 12), [0, 3.42, 2.12]);            // cánh mũi
  for (const s of [-1, 1]) {
    add(ball(.58, [1.25, .52, .6], 16), [s * .92, 4.32, 1.58], [0, s * .3, s * -.06]);  // mí mắt
    add(new THREE.TorusGeometry(.78, .13, 7, 14, 2.3), [s * .92, 4.18, 1.55], [-.15, s * .32, .42]); // lông mày
    add(ball(.4, [.55, 2.3, .8], 12), [s * 2.25, 3.7, .3]);         // tai dài
    add(ball(.75, [.9, .8, .7], 14), [s * 1.12, 3.2, 1.2]);         // má
  }
  add(new THREE.TorusGeometry(1.15, .17, 8, 20, 1.5), [0, 3.78, 1.55], [.12, 0, -2.32]);  // môi trên cười
  add(new THREE.TorusGeometry(1.0, .2, 8, 18, 1.15), [0, 3.52, 1.6], [.2, 0, -2.15]);     // môi dưới
  add(new THREE.CylinderGeometry(2.0, 2.2, .55, 20), [0, 5.75, .05]);
  for (let i = 0; i < 13; i++) { const t = (i / 12 - .5) * 2.6; add(ball(.2, [1, 1.3, .8], 8), [Math.sin(t) * 2.1, 5.75, Math.cos(t) * 2.05]); }
  [[1.9, .5], [1.6, .5], [1.25, .5], [.85, .55], [.4, .8]].reduce((y, [r, h]) => { add(lathe([[0, 0], [r, 0], [r * 1.08, h * .4], [r * .85, h], [0, h]], 18), [0, y, 0]); return y + h; }, 6);
  const m = merge(a), c = m.attributes.color, p = m.attributes.position; for (let i = 0; i < c.count; i++) { const f = k(p.getY(i)); c.setXYZ(i, c.getX(i) * f, c.getY(i) * f, c.getZ(i) * f); } return m;
}
function tower() { // tháp Chăm gạch đỏ
  const a = [], br = () => new THREE.Color(.98 + rnd() * .12, .5 + rnd() * .08, .32 + rnd() * .06); let y = 0, w = 7;
  a.push(T(block(9, 1.4, 9, .1), grey(), mtx([0, .7, 0]))); y = 1.4;
  for (let t = 0; t < 4; t++) {
    const h = t ? 2.6 - t * .3 : 6.2; a.push(T(block(w, h, w, .06), br(), mtx([0, y + h / 2, 0])));
    for (const [x, z] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) for (let q = -1; q <= 1; q++) a.push(T(block(x ? .5 : w * .16, h * .96, x ? w * .16 : .5, .05), br(), mtx([x ? x * w * .5 : q * w * .36, y + h / 2, z ? z * w * .5 : q * w * .36])));
    if (!t) for (const r of [0, 1.571, 3.1416, -1.571]) { const m = mtx([0, 0, 0], [0, r, 0]); a.push(T(block(2.2, 4.4, 1.2), br(), m.clone().multiply(mtx([0, 3.4, 3.7])))); a.push(T(block(1.2, 3, .1), 0x120a06, m.clone().multiply(mtx([0, 2.9, 4.32])))); a.push(T(lathe([[0, 0], [1.3, 0], [1.1, .7], [.4, 1.5], [0, 2.1]], 4), br(), m.clone().multiply(mtx([0, 5.6, 3.7], [0, .785, 0], [1, 1, .6])))); }
    y += h; for (let c = 0; c < 3; c++) a.push(T(block(w + .3 + c * .3, .24, w + .3 + c * .3, .04), br(), mtx([0, y + c * .24, 0]))); y += .72;
    for (const x of [-1, 1]) for (const z of [-1, 1]) a.push(T(lathe([[0, 0], [.42, 0], [.46, .4], [.2, 1], [0, 1.7]], 6), br(), mtx([x * w * .46, y, z * w * .46]))); w *= .74;
  }
  a.push(T(lathe([[0, 0], [1.1, 0], [1.3, .7], [.7, 1.8], [0, 3]], 8), br(), mtx([0, y, 0]))); return merge(a);
}
function lantern() { // trụ đèn đá, lửa đặt ở y≈1.62
  return merge([T(block(.62, .25, .62), grey(), mtx([0, .12, 0])), T(cyl(.16, .22, .85, 8), grey(), mtx([0, .65, 0])), T(block(.6, .14, .6), grey(), mtx([0, 1.14, 0])), T(lathe([[0, 0], [.2, 0], [.38, .22], [.42, .3], [.34, .3], [.22, .12], [0, .12]], 12), grey(), mtx([0, 1.2, 0]))]);
}
function ropePost() { return merge([T(cyl(.1, .13, 1.5, 8), 0x9a7650, mtx([0, .45, 0])), T(new THREE.TorusGeometry(.13, .04, 6, 10), 0xc9b483, mtx([0, 1.0, 0], [1.57, 0, 0])), T(new THREE.TorusGeometry(.13, .04, 6, 10), 0xc9b483, mtx([0, 1.08, 0], [1.57, 0, 0]))]); }
function rope() { const a = []; for (const y0 of [1.02, .5]) { const c = new THREE.CatmullRomCurve3([0, 1, 2, 3, 4].map(i => V(0, y0 - Math.sin(i / 4 * 3.1416) * .22, -i))); a.push(T(new THREE.TubeGeometry(c, 10, .035, 5), 0xc9b483)); } return merge(a); }
function bridgeBeam() { return merge([-1, 1].map(s => T(block(.28, .34, 4, .04), 0x8a6a48, mtx([s * 2.4, -.34, 0]))).concat([T(block(6.6, .2, .24, .03), 0x7a5c3c, mtx([0, -.24, -1.9])), T(cyl(.2, .24, 8, 8), 0x6b5236, mtx([-2.7, -4.3, -1.9])), T(cyl(.2, .24, 8, 8), 0x6b5236, mtx([2.7, -4.3, -1.9]))])); }

// ---------- chướng ngại ----------
function log() { // thân cây đổ
  const g = rough(boxUV(new THREE.CylinderGeometry(.42, .5, 7.2, 14, 10), .5), .035); const a = [T(g, 0xb58a5e, mtx([0, .42, 0], [0, 0, 1.5708]))];
  for (const s of [-1, 1]) a.push(T(cyl(.44, .44, .03, 14), 0xf0c890, mtx([s * 3.62, .42, 0], [0, 0, 1.5708])));
  a.push(T(rough(cyl(.07, .14, .8, 7), .02), 0xa07850, mtx([1.4, .95, .1], [.3, 0, -.5])), T(rough(cyl(.06, .12, .7, 7), .02), 0xa07850, mtx([-2, .9, -.1], [-.3, 0, .6]))); return merge(a);
}
function beam() { // xà đá thấp: phải trượt
  const a = []; for (const s of [-1, 1]) { a.push(T(block(.8, .3, .9), grey(), mtx([s * 3.35, .15, 0]))); for (let r = 0; r < 4; r++) a.push(T(block(.6, .72, .66, .06), grey(), mtx([s * 3.35, .66 + r * .73, 0]))); }
  for (let i = 0; i < 4; i++) a.push(T(block(1.78, .85, .8, .07), grey(), mtx([-2.7 + i * 1.8, 1.72, 0]))); a.push(T(block(7.6, .28, 1, .06), grey(), mtx([0, 2.3, 0])));
  for (let i = 0; i < 9; i++) a.push(T(lathe([[0, 0], [.05, .02], [.15, .34], [0, .34]], 6), 0xd9c9a4, mtx([-2.8 + i * .7, 1.02, 0]))); return merge(a);
}
function blocker() { // tượng nghê đá chắn 1 làn
  const c = new THREE.Color(.95, .93, .9), a = []; const add = (g, p, r, s) => a.push(T(boxUV(g, .5), c, mtx(p, r, s)));
  add(block(1.7, .4, 1.5), [0, .2, 0]); add(block(1.45, .25, 1.25), [0, .52, 0]);
  add(ball(.55, [.95, 1.15, 1]), [0, 1.2, -.12], [-.25, 0, 0]); add(ball(.5, [1, .95, 1]), [0, 1.95, .16]); add(ball(.3, [1.15, .75, .9], 10), [0, 1.8, .55]);
  for (const s of [-1, 1]) { add(cap(.15, .55), [s * .32, .98, .42]); add(ball(.18, [1, .6, 1.4], 8), [s * .32, .72, .52]); add(ball(.3, [.8, 1, 1.4], 10), [s * .45, .9, -.2]); add(lathe([[0, 0], [.13, 0], [0, .4]], 6), [s * .34, 2.25, .05], [-.2, 0, s * -.35]); add(ball(.09, 1, 8), [s * .2, 2.05, .6]); }
  for (let i = 0; i < 9; i++) { const t = i / 8 * 5 - 2.5; add(ball(.17, 1, 7), [Math.sin(t) * .5, 1.95 + Math.cos(t) * .42, -.02]); } add(ball(.16, [.7, 2.2, .7], 8), [0, 1.35, -.72], [-.4, 0, 0]);
  return merge(a);
}
function vent() { return merge([T(block(1.7, .16, 1.1, .05), 0x8d8580, mtx([0, .05, 0])), T(cyl(.62, .7, .22, 14), 0x4a4340, mtx([0, .14, 0], [0, 0, 0], [1.15, 1, .7])), T(new THREE.TorusGeometry(.55, .09, 6, 16), 0x6a5c50, mtx([0, .26, 0], [1.57, 0, 0], [1.2, .7, 1]))]); }
function flames(n = 3, w = 1.1, h = 1.7) { const a = []; for (let i = 0; i < n; i++) { const g = new THREE.PlaneGeometry(w, h).toNonIndexed(); g.applyMatrix4(mtx([0, h / 2, 0], [0, i / n * 3.1416, 0])); a.push(g); } return merge(a); }
function coin() { // tiền đồng cổ lỗ vuông "Quang Trung thông bảo": chữ và gờ nằm ở texture
  const R = .36, q = .088, s = new THREE.Shape(); s.absarc(0, 0, R, 0, Math.PI * 2); const o = new THREE.Path(); o.moveTo(-q, -q); o.lineTo(-q, q); o.lineTo(q, q); o.lineTo(q, -q); o.lineTo(-q, -q); s.holes.push(o);
  const g = new THREE.ExtrudeGeometry(s, { depth: .05, bevelEnabled: true, bevelSize: .012, bevelThickness: .012, bevelSegments: 1, curveSegments: 20 }); g.translate(0, 0, -.025);
  const a = [T(g, 0xffcc52)]; for (const z of [-1, 1]) { a.push(T(new THREE.TorusGeometry(R - .008, .028, 6, 32), 0xffe08a, mtx([0, 0, z * .03]))); for (let i = 0; i < 4; i++) { const t = i * Math.PI / 2; a.push(T(new THREE.BoxGeometry(.226, .03, .03), 0xffe08a, mtx([Math.cos(t + 1.5708) * .104, Math.sin(t + 1.5708) * .104, z * .036], [0, 0, t]))); } }
  const m = merge(a), p = m.attributes.position, uv = m.attributes.uv, n = m.attributes.normal; for (let i = 0; i < p.count; i++) uv.setXY(i, .5 + (n.getZ(i) < -.2 ? -1 : 1) * p.getX(i) / (R * 2 + .024), .5 + p.getY(i) / (R * 2 + .024)); return m;
}
function gem() {
  // Hai lớp facet lệch nhau tạo cảm giác lõi ngọc đang phát sáng nhưng vẫn dùng một draw call.
  const outer = new THREE.OctahedronGeometry(.39, 1); outer.scale(.78, 1.34, .78);
  const core = new THREE.OctahedronGeometry(.24, 0); core.scale(.82, 1.38, .82); core.rotateY(Math.PI / 4); core.translate(0, 0, .035);
  const crown = new THREE.ConeGeometry(.16, .20, 6); crown.rotateX(Math.PI); crown.translate(0, .60, 0);
  return merge([T(outer, 0xff315f), T(core, 0xff6b92), T(crown, 0xffd6f3)]);
}

// ---------- thực vật ----------
function sph(g, c, k = .8) { // pháp tuyến toả tròn để tán lá mềm
  const p = g.attributes.position, n = g.attributes.normal, v = new THREE.Vector3(), o = new THREE.Vector3();
  for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).sub(c).normalize(); o.fromBufferAttribute(n, i).lerp(v, k).normalize(); n.setXYZ(i, o.x, o.y, o.z); } return g;
}
function limb(pts, r0, r1, seg = 10, rad = 8) {
  const c = new THREE.CatmullRomCurve3(pts), g = new THREE.TubeGeometry(c, seg, 1, rad), p = g.attributes.position, uv = g.attributes.uv, q = new THREE.Vector3();
  for (let i = 0; i <= seg; i++) { c.getPointAt(i / seg, q); const r = r0 + (r1 - r0) * Math.pow(i / seg, .7); for (let j = 0; j <= rad; j++) { const k = i * (rad + 1) + j; p.setXYZ(k, q.x + (p.getX(k) - q.x) * r, q.y + (p.getY(k) - q.y) * r, q.z + (p.getZ(k) - q.z) * r); uv.setXY(k, j / rad * 2, i / seg * 5); } }
  g.computeVertexNormals(); return g;
}
function tree(h, spread) {
  const tr = [], lf = [], bk = 0x9c8468, top = V((rnd() - .5) * 2, h, (rnd() - .5) * 2);
  tr.push(T(limb([V(0, -1, 0), V(.2, h * .3, -.1), V(top.x * .5, h * .65, top.z * .4), top], .62, .22, 12, 9), bk));
  for (let i = 0; i < 6; i++) { const a = i / 6 * 6.28 + rnd(); tr.push(T(limb([V(Math.cos(a) * .3, 1.4, Math.sin(a) * .3), V(Math.cos(a) * .9, .5, Math.sin(a) * .9), V(Math.cos(a) * 2, -.8, Math.sin(a) * 2)], .3, .08, 6, 6), bk)); }
  const blobs = [[top.x, h + .6, top.z, spread * .62]];
  for (let i = 0; i < 6; i++) { const a = i / 6 * 6.28 + rnd() * .7, r = spread * (.55 + rnd() * .35), y = h * (.72 + rnd() * .26); const e = V(Math.cos(a) * r, y, Math.sin(a) * r); blobs.push([e.x, e.y + .3, e.z, spread * (.36 + rnd() * .16)]); tr.push(T(limb([V(top.x * .5, h * .55, top.z * .4), V(e.x * .5, h * .68, e.z * .5), e], .2, .06, 6, 6), bk)); }
  const cen = V(0, h * .8, 0);
  for (const [x, y, z, r] of blobs) for (let k = 0; k < 13; k++) {
    const d = V(rnd() - .5, (rnd() - .35) * .8, rnd() - .5).normalize().multiplyScalar(r * (.45 + rnd() * .5)), s = r * (1 + rnd() * .5);
    const g = new THREE.PlaneGeometry(s, s); g.applyMatrix4(mtx([x + d.x, y + d.y * .8, z + d.z], [rnd() * 3, rnd() * 6, rnd() * 3]));
    lf.push(sph(T(g, 0xffffff, null, (px, py) => .5 + .62 * Math.max(0, Math.min(1, (py - h * .62) / (h * .5)))), cen));
  }
  return { bark: merge(tr), leaf: merge(lf) };
}
function frond(len, w, droop, up) { // tàu lá cong
  const n = 7, g = new THREE.PlaneGeometry(w, len, 2, n), p = g.attributes.position;
  for (let i = 0; i < p.count; i++) { const t = p.getY(i) / len + .5, x = p.getX(i); p.setXYZ(i, x, Math.sin(up) * len * t - droop * t * t * len - Math.abs(x) * .35, Math.cos(up) * len * t * (1 - .15 * t)); }
  g.computeVertexNormals(); return g;
}
function palm(h) {
  const lx = (rnd() - .5) * 3, tr = [T(limb([V(0, -1, 0), V(lx * .15, h * .4, 0), V(lx * .5, h * .75, 0), V(lx, h, 0)], .3, .17, 14, 9), 0xb09a7c)], lf = [];
  for (let i = 0; i < 17; i++) { const g = frond(3.6 + rnd(), 1.5, .5 + rnd() * .55, .75 - (i % 3) * .35); lf.push(sph(T(g, 0xffffff, mtx([lx, h, 0], [0, i * 2.4, 0])), V(lx, h - 1.5, 0), .5)); }
  for (let i = 0; i < 4; i++) tr.push(T(ball(.17, 1, 8), 0x8a6a35, mtx([lx + Math.cos(i * 1.6) * .25, h - .2, Math.sin(i * 1.6) * .25]))); return { bark: merge(tr), frond: merge(lf) };
}
function fern(n, l) { const a = []; for (let i = 0; i < n; i++) a.push(sph(T(frond(l * (.8 + rnd() * .4), l * .42, .55 + rnd() * .3, .95 - rnd() * .35), 0xffffff, mtx([0, 0, 0], [0, i / n * 6.28 + rnd() * .4, 0]), (x, y) => .55 + .6 * Math.min(1, Math.max(0, y / l * 1.6))), V(0, -1, 0), .5)); return merge(a); }
function grass() { const a = []; for (let i = 0; i < 3; i++) { const g = new THREE.PlaneGeometry(.95, .7); g.translate(0, .33, 0); a.push(sph(T(g, 0xffffff, mtx([0, 0, 0], [0, i * 1.05, 0]), (x, y) => .5 + y), V(0, -2, 0), .9)); } return merge(a); }
function vine(w, l) { const g = new THREE.PlaneGeometry(w, l, 1, 4); g.translate(0, -l / 2, 0); const p = g.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, Math.sin(p.getY(i) * 1.3) * .08); return T(g); }
function rock(s) { return T(boxUV(rough(rough(new THREE.IcosahedronGeometry(s, 3), s * .13), s * .05), .3), grey(), mtx([0, 0, 0], [0, 0, 0], [1, .8, 1.1])); }
function karst(h, r) { // cột núi đá vôi
  const g = new THREE.CylinderGeometry(r * .55, r, h, 22, 16), p = g.attributes.position;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i) / h + .5, z = p.getZ(i), a = Math.atan2(z, x); const k = (1 + .17 * Math.sin(a * 3 + y * 5) + .1 * Math.sin(a * 7 - y * 9) + .08 * Math.sin(y * 23 + a * 2)) * (y > .9 ? .72 : 1); p.setXYZ(i, x * k, (y - .5) * h + (y > .99 ? Math.sin(a * 2) * .8 : 0), z * k); }
  g.computeVertexNormals(); return T(boxUV(g, .14), grey(), mtx([0, h / 2 - 9, 0]));
}

export const G = {}; export const TREES = [], PALMS = [];
export function buildProps() {
  G.pave = [0, 1, 2, 3, 4].map(paving); G.plank = [planks(), planks()]; G.rubble = [rubbleEdge(), rubbleEdge()];
  G.wallLo = [wallSeg(.85), wallSeg(.85)]; G.wallBr = [wallSeg(.85, 1), wallSeg(1.3, 1)]; G.wallHi = [wallSeg(2.9), wallSeg(2.9, 1)];
  G.base = [baseSeg(), baseSeg()]; G.pillar = [pillar(4.8), pillar(3, 1), pillar(2, 1)]; G.arch = [arch()]; G.face = [face()]; G.tower = [tower()];
  G.lantern = [lantern()]; G.rpost = [ropePost()]; G.rope = [rope()]; G.bbeam = [bridgeBeam()];
  G.log = [log()]; G.beam = [beam()]; G.blocker = [blocker()]; G.vent = [vent()]; G.flame = [flames()]; G.torch = [flames(2, .7, .95)];
  G.coin = [coin()]; G.gem = [gem()];
  for (let i = 0; i < 3; i++) TREES.push(tree(9 + i * 2.2, 4.6 + i * .8)); for (let i = 0; i < 2; i++) PALMS.push(palm(8 + i * 3));
  G.treeB = TREES.map(t => t.bark); G.treeL = TREES.map(t => t.leaf); G.palmB = PALMS.map(t => t.bark); G.palmF = PALMS.map(t => t.frond);
  G.fern = [fern(9, 1.5), fern(7, 1.1)]; G.grass = [grass()]; G.vine = [vine(1.5, 3.4), vine(1.1, 2.2)]; G.rock = [rock(1), rock(1.5)]; G.karst = [karst(34, 8), karst(26, 6), karst(46, 9)];
}

export { V, mtx, T, merge, block, ball, cyl, cap, lathe, limb, boxUV };
