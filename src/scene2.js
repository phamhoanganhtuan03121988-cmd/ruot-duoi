// Đồ vật và cảnh dựng bằng code cho các kiểu đường mới: suối (bè tre), hẻm phố, đèo tuyết, tường thành
import * as THREE from 'three';
import { mergeGeometries, mergeVertices } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { mistTex } from './materials.js';
import { LANE, HW } from './props.js';

const C = new THREE.Color();
const tint = (g, hex) => { C.set(hex); const n = g.attributes.position.count, a = new Float32Array(n * 3); for (let i = 0; i < n; i++) { a[i * 3] = C.r; a[i * 3 + 1] = C.g; a[i * 3 + 2] = C.b; } g.setAttribute('color', new THREE.BufferAttribute(a, 3)); return g; };
const box = (w, h, d, x, y, z, hex, ry = 0, rx = 0, rz = 0) => tint(new THREE.BoxGeometry(w, h, d).rotateX(rx).rotateZ(rz).rotateY(ry).translate(x, y, z), hex);
const cyl = (rt, rb, h, n, x, y, z, hex, rx = 0, rz = 0) => tint(new THREE.CylinderGeometry(rt, rb, h, n).rotateX(rx).rotateZ(rz).translate(x, y, z), hex);
const ball = (r, x, y, z, hex, sx = 1, sy = 1, sz = 1, d = 1) => tint(new THREE.IcosahedronGeometry(r, d).scale(sx, sy, sz).translate(x, y, z), hex);
const cone = (r, h, n, x, y, z, hex) => tint(new THREE.ConeGeometry(r, h, n).translate(x, y, z), hex);
const strip = (g) => { g.deleteAttribute('uv'); return g.index ? g.toNonIndexed() : g; };
const merge = (a) => { const m = mergeGeometries(a.map(strip)); m.computeVertexNormals(); return m; };
// ghép giữ pháp tuyến mượt (cho tre, đá cuội): các khối phải có index
const mergeS = (a) => { const m = mergeGeometries(a.map(g => { g.deleteAttribute('uv'); if (!g.index) g = mergeVertices(g); return g; })); m.computeVertexNormals(); return m; };
// nhiễu 3D rẻ cho bề mặt đá
const nz = (x, y, z) => Math.sin(x * 1.7 + Math.sin(y * 2.3 + z * .7) * 1.3) * Math.cos(z * 1.9 + Math.sin(x * 1.1) * 1.7) * Math.sin(y * 1.3 + x * .6 + 2.1);
// đá cuội suối: tròn trơn hơi dẹt, gồ nhẹ; xám nâu loang, chân sẫm ướt, rêu xanh loang trên đỉnh
function pebble(r, sx, sy, sz, x, y, z, seed, moss = 1) {
  let g = new THREE.SphereGeometry(1, 30, 20); g.deleteAttribute('uv'); g.deleteAttribute('normal'); g = mergeVertices(g);
  const p = g.attributes.position, col = new Float32Array(p.count * 3), c = new THREE.Color(), base = new THREE.Color(), wet = new THREE.Color(0x24221e), mo = new THREE.Color(0x46602a), hi = new THREE.Color(0xb4ab98);
  base.setHSL(.08 + (seed % 5) * .01, .07 + (seed % 3) * .02, .4 + (seed % 4) * .03); // đá sáng trên mặt nước tối → nổi khối
  for (let i = 0; i < p.count; i++) { const X = p.getX(i), Y = p.getY(i), Z = p.getZ(i), s = seed * 1.37, k = 1 + .1 * nz(X * 1.6 + s, Y * 1.6, Z * 1.6 - s) + .035 * nz(X * 4.5, Y * 4.5 + s, Z * 4.5), wy = Y;
    p.setXYZ(i, X * k * sx * r + x, Y * k * sy * r + y, Z * k * sz * r + z);
    const v = .5 + .5 * nz(X * 3 + s, Y * 3, Z * 3); c.copy(base).lerp(hi, v * v * .45).lerp(wet, THREE.MathUtils.smoothstep(-wy, -.25, .35) * .85);
    if (moss) c.lerp(mo, THREE.MathUtils.smoothstep(wy + .45 * nz(X * 3.1 - s, Y * 2.6, Z * 3.1), .55, .8) * .75 * moss);
    col[i * 3] = c.r; col[i * 3 + 1] = c.g; col[i * 3 + 2] = c.b; }
  g.setAttribute('color', new THREE.BufferAttribute(col, 3)); return g;
}
const R = (a, b) => a + Math.random() * (b - a);

export const VC = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .8, metalness: .04 });
export const STONE2 = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .5, metalness: .02 }); // đá cuội ướt bóng
export const VCF = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .92, flatShading: true });
export const VCS = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .55, metalness: .1, emissive: 0xff9a40, emissiveIntensity: 0 }); // đèn lồng: sáng lên ban đêm
export const ICE = new THREE.MeshStandardMaterial({ color: 0xbfe6ff, roughness: .08, metalness: .2, transparent: true, opacity: .62, depthWrite: false });

const canvas = (w, h, fn) => { const cv = document.createElement('canvas'); cv.width = w; cv.height = h; const g = cv.getContext('2d'); if (!g || !g.createLinearGradient) return null; fn(g, w, h); const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; return t; };

// ---- nước suối chảy: vân bọt trắng cuộn theo chiều dòng (uv.v = s/4) ----
// u chạy ngang lòng suối (0 bờ trái → 1 bờ phải), v theo chiều dòng: giữa dòng sâu xanh, sát bờ sẫm và sủi bọt
const flowTex = canvas(256, 512, (g, w, h) => {
  const gr = g.createLinearGradient(0, 0, w, 0); gr.addColorStop(0, '#0d3f47'); gr.addColorStop(.14, '#155a63'); gr.addColorStop(.5, '#1f7680'); gr.addColorStop(.86, '#155a63'); gr.addColorStop(1, '#0d3f47'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 70; i++) { const x = Math.random() * w, y = Math.random() * h, r = 10 + Math.random() * 30; const q = g.createRadialGradient(x, y, 0, x, y, r); q.addColorStop(0, `rgba(8,40,48,${.18 + Math.random() * .2})`); q.addColorStop(1, 'rgba(8,40,48,0)'); g.fillStyle = q; for (const dy of [-h, 0, h]) g.fillRect(x - r, y - r + dy, r * 2, r * 2); }
  for (let i = 0; i < 260; i++) { const x = w * (.08 + Math.random() * .84), y = Math.random() * h, l = 14 + Math.random() * 60, c = Math.abs(x / w - .5) < .3 ? 1 : .6; g.strokeStyle = `rgba(210,245,250,${(.08 + Math.random() * .28) * c})`; g.lineWidth = .8 + Math.random() * 2.2; for (const dy of [-h, 0, h]) { g.beginPath(); g.moveTo(x, y + dy); g.bezierCurveTo(x + 5, y + dy + l * .3, x - 5, y + dy + l * .7, x + (Math.random() - .5) * 6, y + dy + l); g.stroke(); } }
  for (const side of [0, 1]) for (let i = 0; i < 520; i++) { const d = Math.pow(Math.random(), 2.2) * w * .1, x = side ? w - d : d, y = Math.random() * h; g.fillStyle = `rgba(240,252,255,${.25 + Math.random() * .55})`; g.beginPath(); g.ellipse(x, y, 1 + Math.random() * 3, 2 + Math.random() * 7, 0, 0, 7); g.fill(); }
});
if (flowTex) { flowTex.wrapS = flowTex.wrapT = THREE.RepeatWrapping; flowTex.anisotropy = 4; }
// nắng gắt làm nước bạc màu sau tone-mapping: giảm phần ánh sáng chiếu, giữ màu bằng emissive theo cùng vân
export const FLOW = new THREE.MeshStandardMaterial({ color: 0x6f7f82, map: flowTex, emissive: 0xffffff, emissiveMap: flowTex, emissiveIntensity: .5, roughness: .7, metalness: 0, envMapIntensity: .2 });
// vòng bọt quanh vật nhô lên giữa dòng: nhìn là biết đó là chướng ngại
const foamTex = canvas(128, 128, (g, w, h) => { g.translate(w / 2, h / 2); const gl = g.createRadialGradient(0, 0, 20, 0, 0, 62); gl.addColorStop(0, 'rgba(255,255,255,0)'); gl.addColorStop(.45, 'rgba(255,255,255,.55)'); gl.addColorStop(.7, 'rgba(255,255,255,.35)'); gl.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gl; g.fillRect(-64, -64, 128, 128); for (let i = 0; i < 260; i++) { const a = Math.random() * 6.283, r = 34 + Math.random() * 26; g.fillStyle = `rgba(255,255,255,${.4 + Math.random() * .6})`; g.beginPath(); g.arc(Math.cos(a) * r, Math.sin(a) * r, .8 + Math.random() * 2.6, 0, 7); g.fill(); } });
// mặt đường hẻm: nhựa đường sẫm, sạn li ti, vá vết, nứt — tương phản mạnh với vỉa hè sáng và vạch trắng
const asphaltTex = canvas(512, 512, (g, w, h) => { g.fillStyle = '#3e4043'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 16000; i++) { const v = 40 + Math.random() * 60 | 0; g.fillStyle = `rgba(${v},${v},${v + 3},.55)`; g.fillRect(Math.random() * w, Math.random() * h, 1 + Math.random() * 2, 1 + Math.random() * 2); }
  for (let i = 0; i < 5; i++) { g.fillStyle = `rgba(${Math.random() < .5 ? '30,31,33' : '70,71,72'},.45)`; g.fillRect(Math.random() * w, Math.random() * h, 40 + Math.random() * 90, 30 + Math.random() * 70); }
  for (let i = 0; i < 10; i++) { const x = Math.random() * w, y = Math.random() * h, r = 20 + Math.random() * 50, q = g.createRadialGradient(x, y, 0, x, y, r); q.addColorStop(0, 'rgba(20,20,20,.3)'); q.addColorStop(1, 'rgba(20,20,20,0)'); g.fillStyle = q; g.fillRect(x - r, y - r, r * 2, r * 2); }
  g.strokeStyle = 'rgba(18,18,18,.7)'; g.lineWidth = 1.5; for (let i = 0; i < 5; i++) { let x = Math.random() * w, y = Math.random() * h; g.beginPath(); g.moveTo(x, y); for (let k = 0; k < 7; k++) { x += (Math.random() - .5) * 46; y += (Math.random() - .5) * 46; g.lineTo(x, y); } g.stroke(); } });
if (asphaltTex) { asphaltTex.wrapS = asphaltTex.wrapT = THREE.RepeatWrapping; asphaltTex.anisotropy = 8; }
export const ASPHALT = new THREE.MeshStandardMaterial({ map: asphaltTex, roughness: .92, metalness: 0 });
export const PAINT = new THREE.MeshStandardMaterial({ color: 0xf4f2e8, roughness: .6, emissive: 0x3a3a36 }); // vạch sơn: hơi tự sáng để đêm vẫn thấy
// mặt đường tuyết nén: nền trắng ngà ánh xanh, hai vệt bánh xe sẫm dọc làn (u = 0..1 ngang một làn), hạt lấp lánh
const snowTex = canvas(256, 512, (g, w, h) => { g.fillStyle = '#8b867f'; g.fillRect(0, 0, w, h); // tuyết nén lẫn cát rải đường: xám nâu, sẫm hơn hẳn tuyết hai bên
  for (let i = 0; i < 7000; i++) { const v = 110 + Math.random() * 70 | 0; g.fillStyle = `rgba(${v + 6},${v},${v - 8},.5)`; g.fillRect(Math.random() * w, Math.random() * h, 1 + Math.random() * 3, 1 + Math.random() * 3); }
  for (let i = 0; i < 40; i++) { const x = Math.random() * w, y = Math.random() * h, r = 8 + Math.random() * 26; const q = g.createRadialGradient(x, y, 0, x, y, r); q.addColorStop(0, 'rgba(240,244,248,.22)'); q.addColorStop(1, 'rgba(240,244,248,0)'); g.fillStyle = q; g.fillRect(x - r, y - r, r * 2, r * 2); } // mảng tuyết còn sót, viền mờ
  for (const cx of [.27, .73]) { const x = cx * w, lg = g.createLinearGradient(x - 24, 0, x + 24, 0); lg.addColorStop(0, 'rgba(90,82,74,0)'); lg.addColorStop(.35, 'rgba(90,82,74,.32)'); lg.addColorStop(.5, 'rgba(80,72,66,.42)'); lg.addColorStop(.65, 'rgba(90,82,74,.32)'); lg.addColorStop(1, 'rgba(90,82,74,0)'); g.fillStyle = lg; g.fillRect(x - 24, 0, 48, h); } // vệt bánh xe mờ, không vân ngang (khỏi giống đường ray)
  for (const ex of [0, w]) { g.fillStyle = 'rgba(248,250,253,.95)'; g.fillRect(ex ? ex - 7 : 0, 0, 7, h); const lg = g.createLinearGradient(ex ? ex - 7 : 7, 0, ex ? ex - 26 : 26, 0); lg.addColorStop(0, 'rgba(245,248,252,.6)'); lg.addColorStop(1, 'rgba(245,248,252,0)'); g.fillStyle = lg; g.fillRect(ex ? ex - 26 : 7, 0, 19, h); } }); // gờ tuyết trắng rõ giữa các làn
if (snowTex) { snowTex.wrapS = snowTex.wrapT = THREE.RepeatWrapping; snowTex.anisotropy = 8; }
export const SNOWROAD = new THREE.MeshStandardMaterial({ map: snowTex, roughness: .55, metalness: 0 }); // hơi bóng: tuyết nén ướt
// hố trên đường: hẻm = hố đào thi công (vách đất, đáy sình, vạch sọc vàng đen quanh miệng); tuyết = khe nứt băng xanh sẫm
export function pitWell(seg, pits, LANE_, kind) {
  const parts = [], y0 = (s) => seg.prof ? seg.prof(s) : 0, D = 2.6, snow = kind === 'snow', wall = snow ? 0x8fb8d4 : 0x6e4a2c, wall2 = snow ? 0x6f9cbc : 0x5a3a22, bot = snow ? 0x1d3a55 : 0x3a281a;
  for (const p of pits) { const ls = [0, 1, 2].filter(q => p.lanes & (1 << q)); if (!ls.length) continue; const x0 = (ls[0] - 1) * LANE_ - LANE_ / 2, x1 = (ls[ls.length - 1] - 1) * LANE_ + LANE_ / 2, w = x1 - x0, cx = (x0 + x1) / 2, len = p.b - p.a, cz = -(p.a + len / 2), y = y0(p.a + len / 2);
    parts.push(box(w, .2, len, cx, y - D, cz, bot)); // đáy
    for (const [z, c] of [[-p.a, wall], [-p.b, wall2]]) parts.push(box(w, D, .12, cx, y - D / 2, z + (z === -p.a ? -.06 : .06), c)); // vách trước / sau
    for (const x of [x0, x1]) parts.push(box(.12, D, len, x + (x === x0 ? .06 : -.06), y - D / 2, cz, wall2)); // vách hai bên
    if (snow) { for (let i = 0; i < 6; i++) parts.push(ball(R(.25, .5), R(x0 + .3, x1 - .3), y - D + .1, -(p.a + R(.3, len - .3)), 0xdde9f2, 1, .5, 1, 1)); }
    else { for (let i = 0; i < 7; i++) parts.push(ball(R(.15, .35), R(x0 + .3, x1 - .3), y - D + .12, -(p.a + R(.3, len - .3)), i & 1 ? 0x7a6a58 : 0x8a5a36, 1, .6, 1, 0)); // đá vụn, cục đất dưới đáy
      for (const z of [p.a - .14, p.b + .14]) for (let k = 0; k * .5 < w; k++) { const xx = x0 + .25 + k * .5; if (xx > x1 - .2) break; parts.push(box(.5, .02, .24, xx, y + .015, -z, k & 1 ? 0x1a1a1a : 0xf2c21a)); }
      for (const z of [p.a - .5, p.b + .5]) for (const sx of [-1, 1]) { const xx = sx * (HW + .3); parts.push(cone(.2, .62, 10, xx, y + .47, -z, 0xff6a12), cone(.15, .13, 10, xx, y + .52, -z, 0xf4f4f4), box(.42, .05, .42, xx, y + .185, -z, 0x2a2a2a)); } } } // vạch sọc vàng đen sát miệng hố + cọc giao thông cam trên vỉa hè
  if (!parts.length) return null; const m = new THREE.Mesh(merge(parts), VC); m.receiveShadow = true; m.userData.own = 1; m.userData.keepMat = 1; return m;
}
// dãy núi tuyết vòng quanh chân trời (bám theo camera) + tuyết rơi nhẹ: chỉ bật ở vòng tuyết
const mountTex = canvas(2048, 256, (g, w, h) => {
  const range = (base, amp, col, snow, seed) => { const pts = []; for (let x = 0; x <= w; x += 8) { const y = base - amp * (.55 * Math.abs(Math.sin(x * .0042 + seed)) + .3 * Math.abs(Math.sin(x * .011 + seed * 2)) + .15 * Math.sin(x * .031 + seed * 3)); pts.push([x, y]); }
    g.fillStyle = col; g.beginPath(); g.moveTo(0, h); for (const [x, y] of pts) g.lineTo(x, y); g.lineTo(w, h); g.fill();
    g.fillStyle = snow; g.beginPath(); for (let i = 0; i < pts.length; i++) { const [x, y] = pts[i]; i ? g.lineTo(x, y) : g.moveTo(x, y); } for (let i = pts.length - 1; i >= 0; i--) { const [x, y] = pts[i]; g.lineTo(x, y + Math.max(4, (y - (base - amp * .45)) * -.9 + 6 + 8 * Math.sin(x * .05 + seed))); } g.fill(); }; // tuyết phủ dày trên đỉnh cao, mỏng dần xuống sườn
  range(175, 125, '#7d93ab', '#e8f0f8', 1.3); range(215, 115, '#55687d', '#f4f8fc', 4.1); range(252, 80, '#3e4d5e', '#eef4fa', 7.7); });
export function snowDecor() {
  const g = new THREE.Group(), m = new THREE.Mesh(new THREE.CylinderGeometry(320, 320, 120, 48, 1, true), new THREE.MeshBasicMaterial({ map: mountTex, transparent: true, side: THREE.BackSide, fog: false, depthWrite: false }));
  if (mountTex) { mountTex.wrapS = THREE.RepeatWrapping; mountTex.repeat.x = 3; }
  m.position.y = 30; m.renderOrder = -1; g.add(m);
  const N = 700, pos = new Float32Array(N * 3); for (let i = 0; i < N; i++) { pos[i * 3] = (Math.random() - .5) * 50; pos[i * 3 + 1] = Math.random() * 22; pos[i * 3 + 2] = (Math.random() - .5) * 50; }
  const pg = new THREE.BufferGeometry(); pg.setAttribute('position', new THREE.BufferAttribute(pos, 3)); const flakes = new THREE.Points(pg, new THREE.PointsMaterial({ color: 0xffffff, size: .07, transparent: true, opacity: .7, depthWrite: false })); flakes.frustumCulled = false; g.add(flakes);
  g.update = (cam, dt, groundY) => { g.position.set(cam.position.x, groundY, cam.position.z); const p = pg.attributes.position.array; for (let i = 0; i < N; i++) { p[i * 3 + 1] -= dt * (1.2 + (i % 5) * .25); p[i * 3] += Math.sin(i + p[i * 3 + 1]) * dt * .3; if (p[i * 3 + 1] < -1) p[i * 3 + 1] += 23; } pg.attributes.position.needsUpdate = true; };
  g.visible = false; return g;
}
// cọc tiêu, nhà gỗ
const marker = () => merge([box(.14, 1.1, .14, 0, .55, 0, 0xf4f4f0), box(.15, .22, .15, 0, .98, 0, 0xd8262a), box(.155, .06, .155, 0, .8, 0, 0xffc21a)]);
const cabin = () => { const a = [box(3.6, 2.4, 3, 0, 1.2, 0, 0x7a5232), box(3.7, .14, 3.1, 0, .07, 0, 0x5a3a22)]; for (let i = 0; i < 6; i++) a.push(box(3.62, .06, 3.02, 0, .3 + i * .38, 0, 0x5e3e26)); // vách ván
  a.push(tint(new THREE.CylinderGeometry(2.5, 2.5, 4.1, 3, 1).rotateZ(Math.PI / 2).rotateX(Math.PI / 6 * 0).scale(1, .55, 1).translate(0, 3.2, 0), 0xf3f7fb)); // mái phủ tuyết
  a.push(box(.9, 1.5, .08, 0, .75, -1.54, 0x3a2416), box(.7, .6, .06, 1.1, 1.4, -1.53, 0xffd27a), box(.7, .6, .06, -1.1, 1.4, -1.53, 0xffd27a), box(.4, 1.4, .4, 1.1, 3.6, .6, 0x6a5a50)); return merge(a); };
export const SNOW = { marker, cabin };
// mặt đường liền khối cho từng làn (bỏ khúc hố), kèm vạch phân làn đứt và vạch mép liền
export function alleyRoad(seg, s0, s1, isPit, LANE_, mat = ASPHALT, lines = true) {
  const road = [], paint = [], y0 = (s) => seg.prof ? seg.prof(s) : 0, lane = mat !== ASPHALT;
  for (let l = 0; l < 3; l++) { let a = null; const x = (l - 1) * LANE_;
    const flush = (b) => { if (a === null || b - a < .2) { a = null; return; } const len = b - a, gb = new THREE.BoxGeometry(LANE_, .5, len, 1, 1, Math.max(1, Math.ceil(len / 1.5))), uv = gb.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, lane ? uv.getX(i) : uv.getX(i) * LANE_ / 3 + l * .7, uv.getY(i) * len / (lane ? 4 : 3)); gb.translate(x, -.25, -(a + len / 2)); const ps = gb.attributes.position; for (let i = 0; i < ps.count; i++) ps.setY(i, ps.getY(i) + y0(-ps.getZ(i))); gb.computeVertexNormals(); road.push(gb); a = null; }; // mặt đường bám theo dốc (trước đây phẳng nên nhân vật chìm xuống)
    for (let s = s0; s < s1; s += .5) { const pit = isPit(s + .25, l); if (!pit && a === null) a = s; if (pit && a !== null) flush(s); } flush(s1); }
  if (lines) for (const xd of [-LANE_ / 2, LANE_ / 2]) for (let s = s0 + 1; s < s1 - 1; s += 3.2) { const l = xd < 0 ? 0 : 1; if (isPit(s, l) || isPit(s, l + 1) || isPit(s + 1.4, l) || isPit(s + 1.4, l + 1)) continue; paint.push(new THREE.PlaneGeometry(.13, 1.5).rotateX(-Math.PI / 2).translate(xd, y0(s) + .012, -(s + .75))); }
  if (lines) for (const e of [-1, 1]) { const l = e < 0 ? 0 : 2; let a = null; for (let s = s0; s <= s1; s += .5) { const ok = s < s1 && !isPit(s + .25, l); if (ok && a === null) a = s; if (!ok && a !== null) { if (s - a > .3) { const pg = new THREE.PlaneGeometry(.12, s - a, 1, Math.max(1, Math.ceil((s - a) / 1.5))).rotateX(-Math.PI / 2).translate(e * (HW - .14), .012, -(a + s) / 2), pp = pg.attributes.position; for (let i = 0; i < pp.count; i++) pp.setY(i, pp.getY(i) + y0(-pp.getZ(i))); paint.push(pg); } a = null; } } }
  const out = []; if (road.length) { const m = new THREE.Mesh(mergeGeometries(road), mat); m.receiveShadow = true; m.userData.own = 1; m.userData.keepMat = 1; out.push(m); }
  if (paint.length) { const m = new THREE.Mesh(mergeGeometries(paint), PAINT); m.receiveShadow = true; m.userData.own = 1; m.userData.keepMat = 1; out.push(m); } return out;
}
export const FOAM = new THREE.MeshBasicMaterial({ map: foamTex, transparent: true, depthWrite: false, opacity: .95 });
export const SHADE = new THREE.MeshBasicMaterial({ color: 0x041a1e, transparent: true, depthWrite: false, opacity: .38 });
const fallFoam = new THREE.SpriteMaterial({ map: mistTex, color: 0xffffff, transparent: true, depthWrite: false, opacity: .6 });
const foamMat = new THREE.SpriteMaterial({ map: mistTex, color: 0xffffff, transparent: true, depthWrite: false, opacity: .8 });
// nước trắng dưới chân thác: vệt bọt dày, dọc theo dòng
const rapidTex = canvas(256, 128, (g, w, h) => { for (let i = 0; i < 1400; i++) { const x = Math.random() * w, y = Math.random() * h, e = Math.min(x, w - x) / (w / 2), ey = Math.min(y, h - y) / (h / 2); g.fillStyle = `rgba(255,255,255,${(.35 + Math.random() * .6) * Math.min(1, e * 4) * Math.pow(ey, .8)})`; g.beginPath(); g.ellipse(x, y, 2 + Math.random() * 5, 1 + Math.random() * 2.5, 0, 0, 7); g.fill(); } });
export const RAPID = new THREE.MeshBasicMaterial({ map: rapidTex, transparent: true, depthWrite: false, opacity: .95 });
// xoáy nước
const whirlTex = canvas(256, 256, (g) => { g.translate(128, 128);
  const bg = g.createRadialGradient(0, 0, 0, 0, 0, 128); bg.addColorStop(0, 'rgba(1,8,10,1)'); bg.addColorStop(.18, 'rgba(3,22,27,1)'); bg.addColorStop(.55, 'rgba(9,55,62,.9)'); bg.addColorStop(.85, 'rgba(16,84,92,.5)'); bg.addColorStop(1, 'rgba(20,95,100,0)'); g.fillStyle = bg; g.fillRect(-128, -128, 256, 256);
  for (let k = 0; k < 7; k++) { g.rotate(Math.PI * 2 / 7); for (let a = .5; a < 4.4; a += .03) { const r = 12 + a * 25, fade = Math.min(1, (a - .5) / 1.4) * Math.min(1, (4.4 - a) / 1.2); g.fillStyle = `rgba(215,240,240,${.55 * fade})`; g.beginPath(); g.arc(Math.cos(a) * r, Math.sin(a) * r, 1.2 + a * .9, 0, 7); g.fill(); } }
  for (let i = 0; i < 260; i++) { const a = Math.random() * 6.28, r = 95 + Math.random() * 26; g.fillStyle = `rgba(240,252,255,${.5 + Math.random() * .4})`; g.beginPath(); g.arc(Math.cos(a) * r, Math.sin(a) * r, 1 + Math.random() * 2.6, 0, 7); g.fill(); } }); // vành bọt quanh miệng xoáy
export const WHIRL = new THREE.MeshBasicMaterial({ map: whirlTex, transparent: true, depthWrite: false, opacity: 1, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4 });
// phễu xoáy: đĩa lõm nhẹ nằm trên mặt nước, độ sâu do texture tạo; UV phẳng để vệt xoắn chạy vào tâm
export const WHIRL_GEO = (() => { const g = new THREE.RingGeometry(.03, 1.3, 48, 10), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const r = Math.hypot(p.getX(i), p.getY(i)) / 1.3; p.setZ(i, .06 - .1 * Math.pow(1 - r, 2)); } g.computeVertexNormals(); return g; })();
// mái tôn
const tinTex = canvas(64, 64, (g, w, h) => { for (let x = 0; x < w; x++) { const v = 150 + 60 * Math.sin(x / w * Math.PI * 4); g.fillStyle = `rgb(${v * .78 | 0},${v * .86 | 0},${v * .9 | 0})`; g.fillRect(x, 0, 1, h); } g.fillStyle = 'rgba(120,70,40,.25)'; for (let i = 0; i < 14; i++) g.fillRect(Math.random() * w, Math.random() * h, 3 + Math.random() * 8, 2 + Math.random() * 6); });
if (tinTex) { tinTex.wrapS = tinTex.wrapT = THREE.RepeatWrapping; }
export const TIN = new THREE.MeshStandardMaterial({ map: tinTex, roughness: .45, metalness: .55, side: THREE.DoubleSide });
// biển hiệu: 8 ô chữ trong một tấm
const SIGNS = [['PHỞ BÒ', '#b4231c', '#ffe38a'], ['CƠM TẤM', '#1f5e9e', '#ffffff'], ['TẠP HÓA', '#2e7d32', '#fff3c0'], ['SỬA XE', '#e8b21e', '#2a1a08'], ['BÁNH MÌ', '#c2491a', '#fff6d8'], ['CÀ PHÊ', '#4a2a18', '#f4d7a0'], ['BÚN CHẢ', '#8e1e3c', '#ffe0a0'], ['HỦ TIẾU', '#0e6e6a', '#fff8c8']];
const drawSigns = (g) => { SIGNS.forEach(([t, bg, fg], i) => { const x = (i % 4) * 256, y = (i / 4 | 0) * 128; g.fillStyle = bg; g.fillRect(x + 4, y + 4, 248, 120); g.strokeStyle = fg; g.lineWidth = 5; g.strokeRect(x + 12, y + 12, 232, 104); g.fillStyle = fg; g.font = '800 54px Phudu, "Be Vietnam Pro", sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(t, x + 128, y + 68); }); };
const signTex = canvas(1024, 256, drawSigns);
document.fonts?.load?.('800 54px Phudu', 'PHỞ').then(() => { if (!signTex) return; drawSigns(signTex.image.getContext('2d')); signTex.needsUpdate = true; }).catch(() => {});
export const SIGN = new THREE.MeshStandardMaterial({ map: signTex, emissiveMap: signTex, emissive: 0xffffff, emissiveIntensity: .15, roughness: .6 });
const signGeo = (i) => { const g = new THREE.PlaneGeometry(2.4, 1.1), uv = g.attributes.uv, u0 = (i % 4) / 4, v0 = 1 - ((i / 4 | 0) + 1) / 2; for (let k = 0; k < uv.count; k++) uv.setXY(k, u0 + uv.getX(k) / 4, v0 + uv.getY(k) / 2); return g; };

// ---- hình khối dùng chung (đăng ký vào G để world.js đặt bằng instancing) ----
// quy ước: trục x ngang đường, -z là hướng chạy; nhà ống có mặt tiền ở x = 0, thân kéo ra +x
function house(floors, w) {
  const a = [], H = floors * 3.1;
  a.push(box(6, H, w, 3, H / 2, 0, 0xffffff)); // thân (được nhuộm màu từng căn)
  a.push(box(6.2, .3, w + .1, 3, H + .15, 0, 0xd8d0c0));
  // tầng trệt: cửa cuốn hoặc cửa kính
  a.push(box(.12, 2.5, w * .8, -.04, 1.25, 0, Math.random() < .5 ? 0x9aa3a8 : 0x3a4a52));
  for (let i = 0; i < 6; i++) a.push(box(.14, .04, w * .8, -.07, .3 + i * .4, 0, 0x6c767c));
  a.push(box(.9, .1, w * .92, -.42, 2.75, 0, [0x2f6aa8, 0xb8423a, 0x3d8a4a, 0xd08a2a, 0x8a5aa8][Math.random() * 5 | 0], 0, 0, .25)); // mái hiên ngắn, mỗi nhà một màu
  a.push(box(.5, .14, w * .8, -.25, .07, 0, 0x9a948a)); // bậc thềm trước cửa
  for (let f = 1; f < floors; f++) { const y = f * 3.1;
    a.push(box(.1, 1.5, w * .55, -.04, y + 1.2, 0, 0x2a3036)); a.push(box(.14, 1.62, .1, -.05, y + 1.2, -w * .28, 0xe8e2d6)); a.push(box(.14, 1.62, .1, -.05, y + 1.2, w * .28, 0xe8e2d6));
    if (Math.random() < .7) { a.push(box(.9, .12, w * .9, -.45, y + .05, 0, 0xcfc8bc)); a.push(box(.06, .8, w * .9, -.9, y + .45, 0, 0x3c3c3c)); for (let k = -2; k <= 2; k++) a.push(box(.05, .8, .05, -.9, y + .45, k * w * .2, 0x3c3c3c)); }
    if (Math.random() < .5) { a.push(box(.25, 1.4, .5, -.2, y + 1.3, w * .38, 0x4e7a3a)); } }
  return merge(a);
}
const moto = () => merge([box(.42, .42, 1.25, 0, .62, 0, 0xffffff), box(.38, .14, .6, 0, .9, .18, 0x1a1a1a), box(.34, .5, .2, 0, .82, -.58, 0xffffff), cyl(.03, .03, .7, 6, 0, 1.12, -.6, 0x222222, 0, Math.PI / 2), ball(.09, 0, .98, -.7, 0xfff4c0), cyl(.3, .3, .1, 14, 0, .3, -.6, 0x1c1c1c, 0, Math.PI / 2), cyl(.3, .3, .1, 14, 0, .3, .55, 0x1c1c1c, 0, Math.PI / 2), cyl(.12, .12, .12, 8, 0, .3, -.6, 0x9a9a9a, 0, Math.PI / 2), cyl(.12, .12, .12, 8, 0, .3, .55, 0x9a9a9a, 0, Math.PI / 2)]);
const rider = () => merge([box(.42, .55, .3, 0, 1.35, .15, 0xffffff), ball(.17, 0, 1.78, .1, 0xd8a878), ball(.2, 0, 1.84, .1, 0xc23a2a, 1, .8, 1.05), box(.12, .45, .12, -.18, 1.2, -.15, 0x2a2a3a, 0, -.9), box(.12, .45, .12, .18, 1.2, -.15, 0x2a2a3a, 0, -.9)]);
const cart = () => merge([box(1.5, .9, .9, 0, .95, 0, 0xf2f0e8), box(1.5, .7, .9, 0, 1.75, 0, 0xbfe2ee), box(1.55, .08, .95, 0, 2.12, 0, 0xc0281c), box(1.4, .3, .06, 0, 2.3, -.45, 0xd8301e), cyl(.22, .22, .08, 12, -.55, .25, -.45, 0x222222, Math.PI / 2), cyl(.22, .22, .08, 12, .55, .25, -.45, 0x222222, Math.PI / 2), cyl(.22, .22, .08, 12, -.55, .25, .45, 0x222222, Math.PI / 2), cyl(.22, .22, .08, 12, .55, .25, .45, 0x222222, Math.PI / 2)]);
const crates = () => merge([box(1.2, 1, 1, 0, .5, 0, 0xa87a46), box(1.1, .9, .95, .1, 1.45, .05, 0xb98a52), box(1, .8, .9, -.05, .4, -.9, 0x8f6638), box(1.22, .08, 1.02, 0, 1.0, 0, 0x6b4a28)]);
const barrier = () => { const a = []; for (let i = 0; i < 8; i++) a.push(box(.95, .32, .1, -3.3 + .475 + i * .95, .52, 0, i & 1 ? 0xffffff : 0xd8281c)); for (const x of [-3, -1, 1, 3]) { a.push(box(.08, .7, .08, x, .35, 0, 0x555555)); a.push(box(.08, .06, .6, x, .02, 0, 0x555555)); } return merge(a); };
const banner = () => merge([box(6.8, .85, .08, 0, 1.75, 0, 0xc4261c), box(6.4, .1, .09, 0, 2.05, 0, 0xffd84a), box(6.4, .1, .09, 0, 1.45, 0, 0xffd84a), cyl(.05, .05, 2.4, 6, -3.45, 1.2, 0, 0x5a5a5a), cyl(.05, .05, 2.4, 6, 3.45, 1.2, 0, 0x5a5a5a)]);
const pole = () => merge([cyl(.13, .17, 8.5, 8, 0, 4.25, 0, 0x9c9a94), box(1.6, .1, .1, 0, 7.6, 0, 0x6a6a6a), box(.5, .7, .4, .25, 6.6, 0, 0x6a7078), cyl(.06, .06, .3, 6, -.6, 7.8, 0, 0xdddddd), cyl(.06, .06, .3, 6, .6, 7.8, 0, 0xdddddd)]);
const ac = () => merge([box(.9, .65, .4, 0, .33, 0, 0xe8e8e2), cyl(.25, .25, .05, 14, 0, .35, -.21, 0x777777, Math.PI / 2)]);
const pot = () => merge([cyl(.32, .22, .5, 10, 0, .25, 0, 0xb5532c), ball(.42, 0, .75, 0, 0x3f7a32, 1, .8, 1)]);
const stool = () => merge([box(.42, .05, .42, 0, .45, 0, 0xffffff), box(.38, .42, .38, 0, .22, 0, 0xffffff)]);
const shirt = () => merge([box(.55, .65, .02, 0, 0, 0, 0xffffff), box(.85, .2, .02, 0, .22, 0, 0xffffff)]);
const cone2 = () => merge([cone(.22, .7, 10, 0, .35, 0, 0xff6a1a), box(.5, .05, .5, 0, .02, 0, 0x2a2a2a), cyl(.17, .14, .1, 10, 0, .35, 0, 0xffffff)]);
// suối
const raft = () => { // bè tre: 8 cây tre có đốt, đầu vát sáng màu, 3 thanh ngang buộc dây, cây sào và tay nải
  const a = [], cols = [0xa8925a, 0x9a8650, 0xa39457, 0x8e8650, 0xae9a60, 0x968552, 0xa48f58, 0x918a52];
  for (let i = 0; i < 8; i++) { const x = -.7 + i * .2, r = .094 + (i % 3) * .006, L = 2.62 + (i % 2 ? .12 : -.04), z0 = (i % 3 - 1) * .05, c = cols[i];
    a.push(cyl(r, r, L, 12, x, .06, z0, c, Math.PI / 2));
    for (let z = -L / 2 + .3; z < L / 2 - .1; z += .42 + (i % 2) * .05) a.push(cyl(r * 1.09, r * 1.09, .035, 12, x, .06, z0 + z, 0x6e5e30, Math.PI / 2)); // đốt tre
    for (const e of [-1, 1]) a.push(cyl(r * .93, r * .93, .012, 12, x, .06, z0 + e * L / 2, 0xcdbf90, Math.PI / 2)); } // mặt cắt
  for (const z of [-.95, 0, .95]) { a.push(cyl(.06, .06, 1.78, 10, 0, .21, z, 0x9c8a42, 0, Math.PI / 2)); for (let i = 0; i < 8; i++) a.push(cyl(.072, .072, .055, 8, -.7 + i * .2 + .1 * (i % 2 ? 1 : -1) * 0, .21, z, 0x5c4226, 0, Math.PI / 2)); }
  a.push(cyl(.035, .03, 3.1, 8, .58, .3, .05, 0x8a7a40, Math.PI / 2 - .04)); // cây sào
  a.push(box(.34, .2, .3, -.48, .38, .85, 0x6e5a3e, .3)); a.push(box(.36, .05, .06, -.48, .49, .85, 0x4a3626, .3)); // tay nải
  return mergeS(a); };
const flog = () => merge([cyl(.34, .34, 6.9, 12, 0, .32, 0, 0x6e4a2e, 0, Math.PI / 2), cyl(.28, .28, .04, 12, -3.47, .32, 0, 0xc8a070, 0, Math.PI / 2), cyl(.28, .28, .04, 12, 3.47, .32, 0, 0xc8a070, 0, Math.PI / 2), ball(.22, 1.2, .6, .1, 0x4f7a32), ball(.18, -1.9, .58, -.1, 0x4f7a32)]);
const branch = (snow) => { const a = [cyl(.16, .24, 7.4, 8, 0, 1.78, 0, 0x5e4228, 0, Math.PI / 2 - .05), cyl(.3, .4, 3.4, 8, 3.7, 1.0, 0, 0x5e4228)]; for (let i = 0; i < 6; i++) a.push(ball(R(.35, .55), -3 + i * 1.15, 2.05 + R(-.1, .2), R(-.2, .2), snow ? 0xf4f8ff : 0x3e7a30, 1, .7, 1)); return merge(a); };
const boulder = () => { const s = Math.random() * 100 | 0; return mergeS([pebble(1, 1.12, .78, 1, 0, .58, 0, s), pebble(.32, 1.2, .7, 1, .95, .14, .35, s + 1, .3), pebble(.24, 1.1, .7, 1.2, -.85, .1, -.3, s + 2, .2), pebble(.18, 1, .7, 1, .3, .08, .95, s + 3, 0), pebble(.2, 1.2, .65, 1, -.4, .08, .9, s + 4, 0)]); };
// tuyết
const pine = (h) => { const a = [cyl(.18, .26, h * .3, 7, 0, h * .15, 0, 0x5a3e28)]; for (let i = 0; i < 4; i++) { const y = h * (.25 + i * .19), r = h * (.32 - i * .06); a.push(cone(r, h * .3, 9, 0, y + h * .15, 0, 0x284e36)); a.push(cone(r * .82, h * .12, 9, 0, y + h * .25, 0, 0xf2f6fb)); } return merge(a); };
const bank = () => merge([ball(1, 0, 0, 0, 0xf4f7fb, 1.6, .55, 1.2, 1)]);
const snowman = () => merge([ball(.6, 0, .55, 0, 0xf6f8fc), ball(.42, 0, 1.4, 0, 0xf6f8fc), ball(.3, 0, 2.0, 0, 0xf6f8fc), cone(.07, .4, 8, 0, 2.0, -.45, 0xff7a1a).rotateX(-Math.PI / 2), cyl(.24, .26, .32, 10, 0, 2.38, 0, 0x2a2a2a), cyl(.36, .36, .04, 12, 0, 2.23, 0, 0x2a2a2a), box(1, .14, .14, 0, 1.75, 0, 0xc8262a)]);
const sball = () => merge([ball(1.1, 0, 1.1, 0, 0xf2f5fa, 1, 1, 1, 2)]);
// tường thành: lỗ châu mai
const merlon = () => merge([box(.5, .7, .9, 0, .35, 0, 0xb8a88a)]);
const lamp = () => merge([cyl(.22, .22, .5, 10, 0, 0, 0, 0xd8301e), cyl(.08, .08, .1, 8, 0, .3, 0, 0xe8c040), cyl(.08, .08, .1, 8, 0, -.3, 0, 0xe8c040)]);

export function registerProps(G, MATS, M, TINT) {
  M.vc = VC; M.vcf = VCF; M.stone2 = STONE2; M.vcs = VCS; M.sign = SIGN;
  const add = (n, list, mat, tinted) => { G[n] = list; MATS[n] = mat; if (tinted) TINT.add(n); };
  add('nha', [house(2, 4.2), house(2, 4.6), house(3, 4.2), house(2, 3.8)], 'vc', true);
  add('xe', [moto()], 'vc', true); add('nguoi', [rider()], 'vc', true); add('xebm', [cart()], 'vc'); add('thung', [crates()], 'vc'); add('raochan', [barrier()], 'vc'); add('bangron', [banner()], 'vc');
  add('cotdien', [pole()], 'vc'); add('maylanh', [ac()], 'vc'); add('chau', [pot()], 'vc'); add('ghe', [stool()], 'vc', true); add('ao', [shirt()], 'vc', true); add('non', [cone2()], 'vc');
  add('bien', SIGNS.map((_, i) => signGeo(i)), 'sign');
  add('be', [raft()], 'vc'); add('gocsuoi', [flog()], 'vc'); add('canh', [branch(false)], 'vc'); add('canhtuyet', [branch(true)], 'vc'); add('coctieu', [marker()], 'vc'); add('nhago', [cabin()], 'vc'); add('tang', [boulder(), boulder(), boulder()], 'stone2');
  add('thong', [pine(6), pine(9)], 'vc'); add('dongtuyet', [bank()], 'vcf'); add('nguoituyet', [snowman()], 'vc'); add('cautuyet', [sball()], 'vcf');
  add('chaumai', [merlon()], 'vcf'); add('lantern2', [lamp()], 'vcs');
}

// ---- đoạn dựng riêng cho từng kiểu đường ----
// dòng suối: dải nước theo cao độ, bờ đá hai bên, bọt trắng ở chân thác
export function buildStream(ctx) {
  const { seg, g, put, any, s0 } = ctx, L = seg.L, end = L + HW + 3, ss = new Set();
  for (let s = Math.min(s0, 0) - 2; s <= end; s += 1.5) ss.add(+s.toFixed(2)); for (const k of seg.tk || []) { ss.add(k[0]); ss.add(+(k[0] + .05).toFixed(2)); }
  const S = [...ss].sort((a, b) => a - b), W = HW + 2.6, pos = [], uv = [], idx = [];
  S.forEach((s, i) => { const y = seg.trend(s) - .06; for (const x of [-W, 0, W]) { pos.push(x, y, -s); uv.push((x + W) / (2 * W), s / 7); } if (i) { const a = (i - 1) * 3, b = i * 3; idx.push(a, a + 1, b, a + 1, b + 1, b, a + 1, a + 2, b + 1, a + 2, b + 2, b + 1); } });
  // vũng nước ở khúc cua
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); geo.setIndex(idx); geo.computeVertexNormals();
  const w = new THREE.Mesh(geo, FLOW); w.receiveShadow = true; w.userData.own = 1; g.add(w);
  const pool = new THREE.Mesh(new THREE.PlaneGeometry(W * 2 + 8, W * 2 + 8).rotateX(-Math.PI / 2), FLOW); pool.position.set(0, seg.trend(L) - .07, -L); pool.userData.own = 1; g.add(pool);
  // bờ đá
  for (let s = s0 - 2; s < L - HW - 1; s += 1.4) for (const x of [-1, 1]) { if (seg.exit !== 'T' && false) continue; any('rock', x * R(HW + 2.7, HW + 3.4), R(-.6, -.1), s, R(0, 6), R(.7, 1.2)); if (Math.random() < .35) any('rock', x * R(HW + 4.2, HW + 5.5), R(-2.5, -.5), s, R(0, 6), R(1.4, 2.2)); }
  for (const x of [-1, 1]) if (!ctx.canTurn(x < 0 ? 'L' : 'R')) for (let s = L - HW - 1; s < L + HW + 3; s += 1.3) any('rock', x * R(HW + 2.7, HW + 3.4), -.3, s, R(0, 6), R(.8, 1.3));
  for (let x = -W - 2; x < W + 2; x += 1.5) any('rock', x, -.2, L + HW + R(2.4, 3.2), R(0, 6), R(.9, 1.5));
  if (!seg.parent) { for (let x = -W - 3; x < W + 3; x += 1.6) any('rock', x, R(1, 3.5), -16 - R(0, 2), R(0, 6), R(2, 3.2)); for (let i = 0; i < 8; i++) { const m = new THREE.Sprite(foamMat); m.position.set(R(-3, 3), R(.3, 1), 15.5 - R(0, 1.5)); m.scale.set(R(3, 5), R(1.2, 2), 1); g.add(m); } }
  // thác
  for (const f of seg.falls || []) { for (let i = 0; i < 5; i++) { const m = new THREE.Sprite(fallFoam); m.position.set(-3.2 + i * 1.6 + R(-.3, .3), seg.trend(f.s + 1) + R(.15, .4), -(f.s + R(.2, .9))); m.scale.set(R(1.8, 2.6), R(.6, .95), 1); g.add(m); } for (const x of [-1, 1]) any('rock', x * (HW + 2.9), seg.trend(f.s) - .4, f.s, R(0, 6), 1.6);
    // mép thác sáng trắng + vùng nước trắng dưới chân: nhìn từ xa biết ngay có thác
    for (const [s1, len, y] of [[f.s - .5, 1, seg.trend(f.s - .5) + .04], [f.s + 1.6, 3.2, seg.trend(f.s + 1.6) + .05]]) { const m = new THREE.Mesh(new THREE.PlaneGeometry(2 * HW + 3.2, len), RAPID); m.rotation.x = -Math.PI / 2; m.position.set(0, y, -s1); m.renderOrder = 2; g.add(m); } }
}

// hẻm: nhà ống hai bên, cột điện dây chằng chịt, biển hiệu, xe đậu, ghế nhựa
// màu nhà ống: đậm, khác hẳn nhau (vàng, xanh ngọc, xanh trời, hồng, cam đất, kem, xanh lá nhạt) — không trùng nhà bên cạnh
const HOUSE = [0xf0c24a, 0x6fc3a4, 0x6fa8dc, 0xe99aa6, 0xd9825a, 0xefe3c6, 0xa8cf6a, 0xb59ad8];
export function buildAlley(ctx) {
  const { seg, g, put, s0, night } = ctx, L = seg.L, X = HW + .85, lines = [];
  const side = (x, a, b) => { let s = a, last = -1; while (s < b) { const v = Math.random() * 4 | 0, w = [4.2, 4.6, 4.2, 3.8][v]; if (s + w > b + 1) break; let k; do k = Math.random() * HOUSE.length | 0; while (k === last); last = k; const c = new THREE.Color(HOUSE[k]); put('nha', v, x * X, 0, s + w / 2, x < 0 ? Math.PI : 0, 1, c);
      if (Math.random() < .45) put('bien', Math.random() * 8 | 0, x * (X - .2), 3.25, s + w / 2, x < 0 ? Math.PI / 2 : -Math.PI / 2, 1);
      s += w; } };
  // đoạn sau khúc cua: nhà bắt đầu sau ngã rẽ, không lấn lên đường cũ
  for (const x of [-1, 1]) { const turn = ctx.canTurn(x < 0 ? 'L' : 'R'), a = seg.parent ? HW + .7 : s0 - 3, b = turn ? L - HW - 1.5 : L + HW + 4.5; side(x, a, b);
    // vỉa hè xi măng cao hơn mặt đường + bó vỉa sáng màu: tách rõ đường chạy với mặt tiền nhà
    const len = b - a, mid = (a + b) / 2, walk = tint(new THREE.BoxGeometry(X - HW - .1, .16, len), 0xd6d1c4).translate(x * (HW + .05 + (X - HW - .1) / 2), .08, -mid), curbs = []; for (let s = a, k = 0; s < b; s += 1, k++) curbs.push(tint(new THREE.BoxGeometry(.16, .2, Math.min(1, b - s)), k % 2 ? 0xf2f0ea : 0xc8322a).translate(x * (HW + .02), .1, -(s + Math.min(1, b - s) / 2))); // bó vỉa sơn đỏ trắng
    const m = new THREE.Mesh(merge([walk, ...curbs]), VC); m.receiveShadow = true; m.userData.own = 1; g.add(m); }
  // đoạn đầu: dãy nhà chắn sau lưng (quái phá cửa cuốn căn giữa lao ra)
  if (!seg.parent) for (const x of [-4.4, 0, 4.4]) put('nha', x ? 1 : 2, x, 0, s0 - 3.1, -Math.PI / 2, 1, new THREE.Color().setHSL(R(.05, .12), .35, R(.66, .78)));
  // mặt nhà chắn cuối hẻm
  for (const x of [-4.5, 0, 4.5]) put('nha', Math.random() * 4 | 0, x, 0, L + HW + 2.2, Math.PI / 2, 1, new THREE.Color().setHSL(R(.05, .15), .4, R(.65, .8)));
  // cột điện và dây
  const poles = []; for (let s = s0 + 4; s < L - 6; s += R(11, 16)) { const x = (Math.random() < .5 ? -1 : 1) * (HW + .45); put('cotdien', 0, x, 0, s, 0, 1); poles.push([x, s]); }
  for (let i = 1; i < poles.length; i++) { const [x0, a] = poles[i - 1], [x1, b] = poles[i]; for (let k = 0; k < 2; k++) lines.push([x0 + (k - 1) * .3, 7.5 - k * .25, a, x1 + (k - 1) * .3, 7.5 - k * .25, b, .9 + k * .3]); }
  for (const [x, s] of poles) for (let k = 0; k < 1; k++) lines.push([x, 7.3 - k * .3, s, -x, 6 + R(0, 1.2), s + R(-2, 2), .6]);
  // dây phơi áo
  const rf = seg.roof, onRoof = s => rf && s > rf.a - 6 && s < rf.b + 6;
  // dây phơi áo: chạy dọc trước ban công, ngoài các làn chạy
  for (let s = s0 + 8; s < L - 10; s += R(12, 20)) { if (onRoof(s)) continue; const x = (Math.random() < .5 ? -1 : 1) * (X - .7), y = R(3.9, 4.3), len = R(3, 5); lines.push([x, y, s, x, y, s + len, .2]); for (let q = s + .5; q < s + len - .3; q += R(.6, .9)) put('ao', 0, x, y - .4, q, Math.PI / 2, 1, new THREE.Color().setHSL(Math.random(), .6, .6)); }
  // đèn lồng: treo dọc hai bên mặt nhà, không giăng ngang tầm nhìn
  if (night) for (const x of [-1, 1]) { const xx = x * (X - .55); let a = s0 + 4; while (a < L - 8) { const b = Math.min(a + R(8, 12), L - 6), y = R(5.3, 5.7), sag = .35; lines.push([xx, y + .3, a, xx, y + .3, b, sag]); let i = 0; for (let s = a + .8; s < b - .6; s += 1.5, i++) { const t = (s - a) / (b - a), yy = y + .3 - Math.sin(Math.PI * t) * sag - .35; put('lantern2', 0, xx, yy, s, 0, 1); if (i % 2 === 0) ctx.glows.push([xx, yy, s, 1.3]); } a = b + R(2, 5); } }
  // dây: đường cong võng xuống
  const pts = []; for (const [xa, ya, sa, xb, yb, sb, sag] of lines) { let px, py, pz; for (let i = 0; i <= 10; i++) { const t = i / 10, x = xa + (xb - xa) * t, z = -(sa + (sb - sa) * t), y = ya + (yb - ya) * t - Math.sin(Math.PI * t) * sag; if (i) pts.push(px, py, pz, x, y, z); px = x; py = y; pz = z; } }
  const lg = new THREE.BufferGeometry(); lg.setAttribute('position', new THREE.Float32BufferAttribute(pts, 3)); const ls = new THREE.LineSegments(lg, wireMat); ls.userData.own = 1; ls.userData.keepMat = 1; g.add(ls);
  // nhà cao phía xa: chỉ ở giữa khúc, vì đầu/cuối khúc là chỗ đường rẽ chạy ngang qua
  if (L > 50) for (let i = 0; i < 6; i++) { const x = (Math.random() < .5 ? -1 : 1) * R(14, 30), s = R(HW + 10, L - HW - 16); put('nha', 2, x, -1, s, x < 0 ? Math.PI : 0, R(1.4, 2), new THREE.Color().setHSL(R(.05, .15), .25, R(.55, .75))); }
}
const wireMat = new THREE.LineBasicMaterial({ color: 0x15171a });

// đèo tuyết: nền tuyết hai bên theo dốc đường, ụ tuyết ven lề, cọc tiêu đỏ trắng, rừng thông, nhà gỗ, cột điện gỗ
const SNOWFIELD = new THREE.MeshStandardMaterial({ color: 0xe8eef5, roughness: .9, vertexColors: true });
const SNOWFLAT = new THREE.MeshStandardMaterial({ color: 0xe8eef5, roughness: .9 });
// biển mũi tên rẽ (vàng nền, mũi tên đen): L = rẽ trái, R = rẽ phải, T = ngã ba hai phía
const chevTex = (dir) => canvas(512, 96, (g, w, h) => { g.fillStyle = '#f5c518'; g.fillRect(0, 0, w, h); g.fillStyle = '#16130f'; g.fillRect(0, 0, w, 7); g.fillRect(0, h - 7, w, 7);
  const arrow = (cx, d) => { g.beginPath(); g.moveTo(cx - 22 * d, h / 2); g.lineTo(cx + 10 * d, 14); g.lineTo(cx + 34 * d, 14); g.lineTo(cx + 2 * d, h / 2); g.lineTo(cx + 34 * d, h - 14); g.lineTo(cx + 10 * d, h - 14); g.closePath(); g.fill(); };
  if (dir === 'T') { for (const cx of [60, 140, 220]) arrow(cx, 1); for (const cx of [292, 372, 452]) arrow(cx, -1); } else for (let cx = 50; cx < w; cx += 82) arrow(cx, dir === 'L' ? 1 : -1); });
const CHEV = {}; for (const d of ['L', 'R', 'T']) { const tx = chevTex(d); CHEV[d] = new THREE.MeshStandardMaterial({ map: tx, roughness: .6, emissive: 0x3a2c00, emissiveIntensity: .5 }); }
const WOOD_EDGE = new THREE.MeshStandardMaterial({ color: 0x3a2a1c, roughness: .8 });
export function buildSnow(ctx) {
  const { seg, g, put, s0 } = ctx, L = seg.L, end = L - 8, y0 = (s) => seg.prof ? seg.prof(s) : 0, kofs = .05 + (seg.dist || 0) % 4 * .012;
  // nền tuyết: dải lưới hai bên, sát lề phẳng, xa dần nhấp nhô thành đồi (đồi chỉ ở giữa khúc, đầu/cuối khúc là chỗ đường rẽ đi qua)
  for (const side of [-1, 1]) { const ex = seg.exit === 'T' || seg.exit === (side < 0 ? 'L' : 'R'), sa = seg.parent ? HW : s0 - 6, sb = ex ? L - HW : L + HW + 6, // không phủ lên đường của khúc trước/sau ở ngã rẽ
    nS = Math.ceil((sb - sa) / 3), xs = [HW + .1, HW + 1.5, HW + 4, 8, 13, 20, 28, 38], pos = [], col = [], idx = [];
    for (let i = 0; i <= nS; i++) { const s = sa + (sb - sa) * i / nS, mid = THREE.MathUtils.smoothstep(s, HW + 8, HW + 22) * (1 - THREE.MathUtils.smoothstep(s, L - HW - 24, L - HW - 10));
      for (let k = 0; k < xs.length; k++) { const x = xs[k], hill = k < 3 ? 0 : mid * (Math.sin(s * .09 + x * .3 + side) * .5 + .5) * (x - 6) * .22, y = y0(s) - kofs + (k === 1 ? .12 : 0) + hill; pos.push(side * x, y, -s); const c = .9 + .1 * Math.random() - (k === 0 ? .06 : 0); col.push(c * .97, c * .985, c); } }
    const n = xs.length; for (let i = 0; i < nS; i++) for (let k = 0; k < n - 1; k++) { const a = i * n + k, b = a + n; if (side < 0) idx.push(a, b, a + 1, a + 1, b, b + 1); else idx.push(a, a + 1, b, a + 1, b + 1, b); }
    const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); geo.setIndex(idx); geo.computeVertexNormals();
    const m = new THREE.Mesh(geo, SNOWFIELD); m.receiveShadow = true; m.userData.own = 1; m.userData.keepMat = 1; g.add(m); }
  // ụ tuyết dọc lề (thấp, không che tầm nhìn) + cọc tiêu mỗi 6 m: mép đường rõ ràng
  const sN = seg.parent ? Math.max(s0, HW + 1.5) : s0, sP = seg.parent ? Math.max(s0, HW + 5) : s0; // đầu khúc sau ngã rẽ: không đặt gì lên đường khúc trước
  for (let s = sN; s < end; s += R(1.4, 2.4)) for (const x of [-1, 1]) if (Math.random() < .75) put('dongtuyet', 0, x * R(HW + .8, HW + 1.3), R(-.3, -.1), s, R(0, 6), R(.45, .8));
  for (let s = Math.max(sN, 2) + 3; s < end; s += 6) for (const x of [-1, 1]) put('coctieu', 0, x * (HW + .45), 0, s, 0, 1);
  // rừng thông: hàng gần và cụm xa
  for (let s = sP; s < end; s += R(3.5, 6)) for (const x of [-1, 1]) if (Math.random() < .8) put('thong', Math.random() * 2 | 0, x * R(HW + 3.2, HW + 7), -.2, s, R(0, 6), R(.8, 1.25));
  for (let s = Math.max(s0, HW + 6); s < L - HW - 8; s += R(4, 7)) for (const x of [-1, 1]) put('thong', 1, x * R(11, 30), -.3, s, R(0, 6), R(1.1, 1.9)); // thông xa: tránh đầu/cuối khúc (đường rẽ đi qua)
  // nhà gỗ ven đèo (giữa khúc), khói trắng nhẹ từ ống khói
  // cuối khúc (chỗ phải rẽ): vách chặn gồm ụ tuyết, biển mũi tên vàng đen chỉ hướng rẽ và hai hàng thông dày, để nhìn là biết đường cụt
  if (seg.exit) { const ew = L + HW + .8, yE = y0(L);
    { const pl = new THREE.Mesh(new THREE.PlaneGeometry(HW * 2 + 30, 16).rotateX(-Math.PI / 2), SNOWFLAT); pl.position.set(0, yE - .03, -(L + HW + 8)); pl.receiveShadow = true; g.add(pl); } // nền tuyết phía sau vách
    for (let x = -(HW + 5); x <= HW + 5; x += R(.8, 1.1)) put('dongtuyet', 0, x, -.15, ew + R(0, .4), R(0, 6), R(.85, 1.15));
    for (let x = -(HW + 7); x <= HW + 7; x += R(1.3, 1.8)) put('thong', Math.random() * 2 | 0, x, -.2, ew + 1.8 + R(0, 1), R(0, 6), R(1.1, 1.45));
    for (let x = -(HW + 9); x <= HW + 9; x += R(1.8, 2.6)) put('thong', 1, x, -.3, ew + 5 + R(0, 1.5), R(0, 6), R(1.4, 1.9));
    const bd = new THREE.Mesh(new THREE.BoxGeometry(HW * 2 - .6, 1.2, .12), [WOOD_EDGE, WOOD_EDGE, WOOD_EDGE, WOOD_EDGE, CHEV[seg.exit] || CHEV.T, WOOD_EDGE]); bd.position.set(0, yE + 1.45, -(ew - .1)); bd.castShadow = true; g.add(bd);
    for (const x of [-(HW - .5), HW - .5]) { const p = new THREE.Mesh(new THREE.BoxGeometry(.14, 2, .14), WOOD_EDGE); p.position.set(x, yE + 1, -(ew - .05)); p.castShadow = true; g.add(p); } }
  if (L > 60) for (let i = 0; i < 2; i++) if (Math.random() < .6) { const x = (Math.random() < .5 ? -1 : 1), s = R(HW + 14, L - HW - 18); put('nhago', 0, x * R(HW + 8, HW + 11), 0, s, x < 0 ? -Math.PI / 2 : Math.PI / 2, R(1, 1.25)); ctx.glows?.push([x * (HW + 8), 1.4, s, 1.6]); }
}

// tường thành: bậc thang lên, thân tường dưới lối đi, lỗ châu mai hai bên
export function buildWall(ctx, b) {
  const { seg, g, put } = ctx, W = HW + .55, base = seg.trend(b.a);
  const body = new THREE.Mesh(new THREE.BoxGeometry(W * 2, b.H + 2, b.b - b.a - b.r), wallMat); body.position.set(0, base + b.H / 2 - 1 - .02, -(b.a + b.r + (b.b - b.a - b.r) / 2)); body.receiveShadow = body.castShadow = true; body.userData.own = 1; body.userData.keepMat = 1; g.add(body);
  const n = 7; for (let i = 0; i < n; i++) { const st = new THREE.Mesh(new THREE.BoxGeometry(W * 2, b.H * (i + 1) / n, b.r / n + .02), wallMat); st.position.set(0, base + b.H * (i + 1) / n / 2, -(b.a + (i + .5) * b.r / n)); st.receiveShadow = st.castShadow = true; st.userData.own = 1; st.userData.keepMat = 1; g.add(st); }
  for (let s = b.a + b.r + .6; s < b.b - .4; s += 1.3) for (const x of [-1, 1]) put('chaumai', 0, x * (W - .25), b.H, s, 0, 1);
  for (let s = b.a + b.r + 3; s < b.b - 2; s += 9) for (const x of [-1, 1]) { put('lantern2', 0, x * (W - .25), b.H + 1.6, s, 0, 1); ctx.glows.push([x * (W - .25), b.H + 1.6, s, 2]); }
}
const wallMat = new THREE.MeshStandardMaterial({ color: 0xa8957a, roughness: .9 });

// mái tôn trong hẻm: tầng chạy phía trên, có khe hở, leo lên bằng đống thùng ở một làn
export function buildRoof(ctx, r) {
  const { seg, g, put } = ctx, W = HW + .7;
  const parts = []; let a = r.a; for (const gp of r.gaps) { parts.push([a, gp]); a = gp + r.gw; } parts.push([a, r.b]);
  for (const [p, q] of parts) { const len = q - p, geo = new THREE.BoxGeometry(W * 2, .14, len), uv = geo.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * 6, uv.getY(i) * len / 2); const m = new THREE.Mesh(geo, TIN); m.position.set(0, seg.prof(p) + r.H - .07, -(p + len / 2)); m.receiveShadow = m.castShadow = true; m.userData.own = 1; m.userData.keepMat = 1; g.add(m);
    for (let s = p + .5; s < q; s += 4) for (const x of [-1, 1]) { const c = new THREE.Mesh(postGeo, wallMat); c.scale.y = r.H; c.position.set(x * (W - .15), seg.prof(s), -s); c.castShadow = true; g.add(c); } }
  // cầu thang sắt lên mái: 6 bậc, mặt bậc sáng, mũi bậc sơn vàng, thành bên sẫm, tay vịn hai bên
  const x = (r.rl - 1) * LANE, parts2 = [], base = seg.prof(r.a - 6), H = r.H;
  for (let i = 0; i < 6; i++) { const z0 = r.a - 6 + i, h = H * (i + 1) / 6, y = seg.prof(z0) - base;
    parts2.push(box(1.84, h - .08, .98, x, y + (h - .08) / 2, -(z0 + .5), 0x4b4f55)); // thân bậc (xám thép)
    parts2.push(box(1.9, .08, 1.02, x, y + h - .04, -(z0 + .5), 0xc9ccd0)); // mặt bậc sáng
    parts2.push(box(1.9, .1, .12, x, y + h - .03, -(z0 + .06), 0xf2c21a)); } // mũi bậc vàng
  for (const e of [-1, 1]) { const ln = Math.hypot(6, H); // thành bên + tay vịn
    const sg = tint(new THREE.BoxGeometry(.08, .32, ln).rotateX(Math.atan2(H, 6)).translate(x + e * .98, H / 2 + .05, -(r.a - 3)), 0x2b2e33); parts2.push(sg);
    const rl = tint(new THREE.CylinderGeometry(.035, .035, ln, 6).rotateX(Math.PI / 2 + Math.atan2(H, 6)).translate(x + e * .98, H / 2 + 1, -(r.a - 3)), 0xe23b2e); parts2.push(rl);
    for (let i = 0; i <= 3; i++) { const z = r.a - 6 + i * 2, hy = H * i * 2 / 6; parts2.push(cyl(.03, .03, 1, 6, x + e * .98, hy + .5, -z, 0x2b2e33)); } }
  const st = new THREE.Mesh(merge(parts2), VC); st.position.y = base; st.castShadow = st.receiveShadow = true; st.userData.own = 1; st.userData.keepMat = 1; g.add(st);
}
const postGeo = new THREE.CylinderGeometry(.08, .08, 1, 6).translate(0, .5, 0);
const crateMat = new THREE.MeshStandardMaterial({ color: 0xa87a46, roughness: .85 });

// ---- vật chuyển động (mỗi cái là một Mesh riêng) ----
export const DYN_GEO = {
  slab: (mode) => mode === 'alley' ? merge([box(6.9, 2.9, .22, 0, 0, 0, 0x8d979c), ...Array.from({ length: 12 }, (_, i) => box(6.9, .05, .26, 0, -1.4 + i * .24, 0, 0x6c767c)), box(7, .2, .3, 0, -1.45, 0, 0x4a4f52)])
    : mode === 'snow' ? merge([box(6.9, 1.6, .8, 0, 0, 0, 0xcfeaff), ...Array.from({ length: 9 }, (_, i) => cone(.18, .9, 6, -3.2 + i * .8, -1.2, 0, 0xe6f6ff).rotateX(Math.PI))])
    : merge([box(6.9, 1.5, .9, 0, 0, 0, 0x8a8172), box(7, .18, .95, 0, -.6, 0, 0xd4a23a), box(7, .18, .95, 0, .6, 0, 0xd4a23a), box(1.2, .9, .96, 0, 0, 0, 0xa8281e)]),
  frame: (mode) => merge([box(.4, 6.4, .5, -3.75, 3.2, 0, mode === 'alley' ? 0x6c767c : mode === 'snow' ? 0x6b4a2e : 0x8a3a24), box(.4, 6.4, .5, 3.75, 3.2, 0, mode === 'alley' ? 0x6c767c : mode === 'snow' ? 0x6b4a2e : 0x8a3a24), box(8.1, .5, .6, 0, 6.4, 0, mode === 'alley' ? 0x5a6064 : 0xb03a24)]),
  tile: (mode) => merge([box(2.05, .28, 1.95, 0, -.14, 0, mode === 'snow' ? 0xdde8f2 : mode === 'alley' ? 0x8a8a86 : 0xa8684a)]),
  shutter: () => merge([box(3.4, 3, .16, 0, 1.5, 0, 0x8d979c), ...Array.from({ length: 12 }, (_, i) => box(3.4, .05, .2, 0, .15 + i * .24, 0, 0x6c767c))]),
};
export { foamMat };
