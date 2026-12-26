// Thuồng luồng (theo ảnh tham chiếu): thân rắn liền một ống vảy ngọc bích, bụng khoanh vàng kem,
// vây lửa đỏ cam chạy dọc sống lưng, đuôi xoè lửa; đầu kiểu rồng Lý: mõm dài hếch, sừng ngà cong, bờm lửa, râu vàng
import * as THREE from 'three';

const canvas = (w, h, fn) => { const cv = document.createElement('canvas'); cv.width = w; cv.height = h; const g = cv.getContext('2d'); if (!g || !g.createLinearGradient) return null; fn(g, w, h); const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 4; return t; };

// ---- vân: u chạy vòng quanh thân (0.25 lưng, 0.75 bụng), v dọc thân ----
const skinTex = canvas(512, 256, (g, w, h) => {
  g.fillStyle = '#163a33'; g.fillRect(0, 0, w, h);
  const r = 22, rows = Math.ceil(h / (r * .62)) + 2;
  for (let row = -1; row < rows; row++) for (let col = -1; col < w / r + 1; col++) { // vảy cung chồng lớp, hàng sau che hàng trước
    const x = col * r + (row % 2 ? r / 2 : 0), y = row * r * .62, gr = g.createRadialGradient(x, y - r * .25, 2, x, y - r * .1, r * .72);
    const hv = 158 + Math.random() * 14 - (Math.random() < .12 ? 30 : 0), lv = Math.random() * 6 - 3; gr.addColorStop(0, `hsl(${hv},50%,${19 + lv}%)`); gr.addColorStop(.55, `hsl(${hv},52%,${27 + lv}%)`); gr.addColorStop(.86, `hsl(${hv - 4},40%,${44 + lv}%)`); gr.addColorStop(1, '#0a1f1a'); // mỗi vảy lệch màu một chút, vài vảy ngả vàng rêu
    g.fillStyle = gr; g.beginPath(); g.moveTo(x - r * .62, y - r * .35); g.quadraticCurveTo(x - r * .62, y + r * .55, x, y + r * .62); g.quadraticCurveTo(x + r * .62, y + r * .55, x + r * .62, y - r * .35); g.closePath(); g.fill();
    g.strokeStyle = 'rgba(8,24,20,.7)'; g.lineWidth = 1.4; g.stroke(); }
  // sống lưng sẫm (đổ bóng ngược như cá thật) + đốm loang tối dọc thân
  { const dg = g.createLinearGradient(0, 0, w * .6, 0); dg.addColorStop(0, 'rgba(4,16,13,.25)'); dg.addColorStop(.42, 'rgba(4,16,13,.62)'); dg.addColorStop(1, 'rgba(4,16,13,0)'); g.fillStyle = dg; g.fillRect(0, 0, w * .6, h);
    for (let i = 0; i < 14; i++) { const x = w * (.1 + Math.random() * .4), y = Math.random() * h, rr = 14 + Math.random() * 26, q = g.createRadialGradient(x, y, 0, x, y, rr); q.addColorStop(0, 'rgba(6,20,14,.45)'); q.addColorStop(1, 'rgba(6,20,14,0)'); g.fillStyle = q; g.fillRect(x - rr, y - rr, rr * 2, rr * 2); } }
  // dải bụng: khoanh vàng kem có rãnh
  const a = w * .6, b = w * .9; const bg = g.createLinearGradient(a, 0, b, 0); bg.addColorStop(0, '#b89a52'); bg.addColorStop(.15, '#cdb57c'); bg.addColorStop(.5, '#dccb98'); bg.addColorStop(.85, '#cdb57c'); bg.addColorStop(1, '#b89a52'); g.fillStyle = bg; g.fillRect(a, 0, b - a, h);
  for (let y = 0; y < h; y += 16) { const lg = g.createLinearGradient(0, y, 0, y + 16); lg.addColorStop(0, 'rgba(120,90,40,.0)'); lg.addColorStop(.75, 'rgba(120,90,40,.25)'); lg.addColorStop(1, 'rgba(90,62,24,.75)'); g.fillStyle = lg; g.fillRect(a, y, b - a, 16); }
  g.fillStyle = '#c9a24a'; g.fillRect(a - 3, 0, 4, h); g.fillRect(b - 1, 0, 4, h); // viền vàng giữa vảy và bụng
});
// độ nổi của vảy (cùng lưới với skinTex): mỗi vảy là một vòm, rãnh giữa các vảy sâu; bụng có rãnh khoanh
const bumpTex = canvas(512, 256, (g, w, h) => { g.fillStyle = '#202020'; g.fillRect(0, 0, w, h); const r = 22, rows = Math.ceil(h / (r * .62)) + 2;
  for (let row = -1; row < rows; row++) for (let col = -1; col < w / r + 1; col++) { const x = col * r + (row % 2 ? r / 2 : 0), y = row * r * .62, gr = g.createRadialGradient(x, y - r * .2, 1, x, y, r * .66); gr.addColorStop(0, '#ffffff'); gr.addColorStop(.7, '#9a9a9a'); gr.addColorStop(1, '#151515');
    g.fillStyle = gr; g.beginPath(); g.moveTo(x - r * .62, y - r * .35); g.quadraticCurveTo(x - r * .62, y + r * .55, x, y + r * .62); g.quadraticCurveTo(x + r * .62, y + r * .55, x + r * .62, y - r * .35); g.closePath(); g.fill(); }
  const a = w * .6, b = w * .9; for (let y = 0; y < h; y += 16) { const lg = g.createLinearGradient(0, y, 0, y + 16); lg.addColorStop(0, '#d0d0d0'); lg.addColorStop(.8, '#8a8a8a'); lg.addColorStop(1, '#101010'); g.fillStyle = lg; g.fillRect(a, y, b - a, 16); } });
if (bumpTex) bumpTex.colorSpace = THREE.NoColorSpace;
// lưỡi lửa: gốc vàng, giữa cam, ngọn đỏ thẫm; v = 0 gốc → 1 ngọn
const flame = (g, x0, w, h, c) => { const gr = g.createLinearGradient(0, h, 0, 0); gr.addColorStop(0, c[0]); gr.addColorStop(.45, c[1]); gr.addColorStop(1, c[2]); g.fillStyle = gr; g.beginPath(); g.moveTo(x0, h); g.bezierCurveTo(x0 - w * .05, h * .55, x0 + w * .35, h * .35, x0 + w * .78, 0); g.bezierCurveTo(x0 + w * .62, h * .3, x0 + w * 1.02, h * .62, x0 + w, h); g.closePath(); g.fill(); g.strokeStyle = 'rgba(255,230,150,.35)'; g.lineWidth = 1.5; for (let k = 1; k < 4; k++) { const q = k / 4; g.beginPath(); g.moveTo(x0 + w * q, h); g.quadraticCurveTo(x0 + w * (q + .12), h * .5, x0 + w * (.6 + q * .2), h * (.15 + q * .1)); g.stroke(); } };
const RED = ['#f4c242', '#ec6a22', '#a81a16'], CREAM = ['#fff2cc', '#efd9a0', '#c9a868'];
const finTex = canvas(256, 128, (g, w, h) => { for (let i = 0; i < 3; i++) flame(g, i * w / 3 - 6, w / 3 + 10, h, RED); g.fillStyle = RED[0]; g.fillRect(0, h - 10, w, 10); });
const tuftTex = canvas(128, 256, (g, w, h) => flame(g, w * .12, w * .72, h, RED));
const creamTex = canvas(128, 256, (g, w, h) => flame(g, w * .12, w * .72, h, CREAM));
const hornTex = canvas(64, 256, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#fff6dc'); gr.addColorStop(1, '#c9a462'); g.fillStyle = gr; g.fillRect(0, 0, w, h); for (let y = 6; y < h; y += 18) { g.fillStyle = 'rgba(120,84,30,.45)'; g.fillRect(0, y, w, 3); g.fillStyle = 'rgba(255,255,255,.35)'; g.fillRect(0, y + 3, w, 2); } });

// bọt nước quanh chỗ thân cắt mặt nước
const wakeTex = canvas(128, 256, (g, w, h) => { for (let i = 0; i < 900; i++) { const x = Math.random() * w, e = Math.min(x, w - x) / (w / 2), a = (1 - e) * .9 + .1; g.fillStyle = `rgba(255,255,255,${a * Math.random()})`; g.beginPath(); g.ellipse(x, Math.random() * h, 1 + Math.random() * 3, 2 + Math.random() * 6, 0, 0, 7); g.fill(); } });
const WAKE = new THREE.MeshBasicMaterial({ map: wakeTex, transparent: true, depthWrite: false, opacity: .5, side: THREE.DoubleSide });
const SKIN = new THREE.MeshPhysicalMaterial({ map: skinTex, bumpMap: bumpTex, bumpScale: 3.2, roughness: .42, metalness: .08, clearcoat: .7, clearcoatRoughness: .25, sheen: .4, sheenColor: new THREE.Color(0x6fe0c0), sheenRoughness: .5 }); // da ướt: lớp bóng nước + ánh ngọc
const flameMat = (map) => new THREE.MeshPhysicalMaterial({ map, alphaTest: .4, side: THREE.DoubleSide, roughness: .55, transmission: 0, sheen: .6, sheenColor: new THREE.Color(0xffc080), emissive: 0xffffff, emissiveMap: map, emissiveIntensity: .07 }); // màng vây: ánh nắng xuyên nhẹ, không tự phát sáng
const FIN = flameMat(finTex), TUFT = flameMat(tuftTex), BEARD = flameMat(creamTex);
const HORN = new THREE.MeshStandardMaterial({ map: hornTex, roughness: .45, metalness: .05 });
const GOLD = new THREE.MeshStandardMaterial({ color: 0xe0b450, roughness: .35, metalness: .65 });
const TOOTH = new THREE.MeshStandardMaterial({ color: 0xfaf4e4, roughness: .35 });
const MOUTH = new THREE.MeshStandardMaterial({ color: 0x8a1c1c, roughness: .6 });
const EYE = new THREE.MeshStandardMaterial({ color: 0xffb428, emissive: 0xff7a00, emissiveIntensity: .55, roughness: .12 });
const PUPIL = new THREE.MeshStandardMaterial({ color: 0x120804, roughness: .3 });

// lưới dạng vòng: rings × segs, mặt hướng ra ngoài; điền đỉnh bằng fillRing
function ringGeo(rings, segs) {
  const n = rings * (segs + 1), g = new THREE.BufferGeometry(), uv = new Float32Array(n * 2), idx = [];
  for (let i = 0; i < rings; i++) for (let j = 0; j <= segs; j++) { const k = i * (segs + 1) + j; uv[k * 2] = j / segs; uv[k * 2 + 1] = 0; if (i < rings - 1 && j < segs) { const a = k, b = k + 1, c = k + segs + 1, d = c + 1; idx.push(a, b, c, b, d, c); } }
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); g.setIndex(idx); return g;
}
const _R = new THREE.Vector3(), _U = new THREE.Vector3(), _T = new THREE.Vector3(), UP = new THREE.Vector3(0, 1, 0);
function frame(T, up = UP) { _T.copy(T).normalize(); _U.copy(up).addScaledVector(_T, -up.dot(_T)); if (_U.lengthSq() < 1e-6) _U.set(1, 0, 0).addScaledVector(_T, -_T.x); _U.normalize(); _R.crossVectors(_U, _T); }
function fillRing(geo, i, segs, C, w, h, v, flat = .8) {
  const p = geo.attributes.position.array, uv = geo.attributes.uv.array;
  for (let j = 0; j <= segs; j++) { const a = j / segs * Math.PI * 2, c = Math.cos(a), s = Math.sin(a), hh = s < 0 ? h * flat : h, k = (i * (segs + 1) + j);
    p[k * 3] = C.x + _R.x * c * w + _U.x * s * hh; p[k * 3 + 1] = C.y + _R.y * c * w + _U.y * s * hh; p[k * 3 + 2] = C.z + _R.z * c * w + _U.z * s * hh; uv[k * 2 + 1] = v; }
}
// khối đắp theo các mặt cắt [z, y, rộng, cao] nội suy mềm (đầu nhìn về -z)
function loft(secs, segs, steps, vk, flat) {
  const n = (secs.length - 1) * steps + 1, geo = ringGeo(n, segs), C = new THREE.Vector3(), lerp = (q, k) => { const t = q * (secs.length - 1), i = Math.min(secs.length - 2, Math.floor(t)), f = t - i, a = secs[Math.max(0, i - 1)][k], b = secs[i][k], c = secs[i + 1][k], d = secs[Math.min(secs.length - 1, i + 2)][k]; return b + .5 * f * (c - a + f * (2 * a - 5 * b + 4 * c - d + f * (3 * (b - c) + d - a))); };
  let len = 0, pz = lerp(0, 0), py = lerp(0, 1);
  for (let i = 0; i < n; i++) { const q = i / (n - 1), z = lerp(q, 0), y = lerp(q, 1), q2 = Math.min(1, q + .01), q1 = Math.max(0, q - .01); frame(new THREE.Vector3(0, lerp(q2, 1) - lerp(q1, 1), lerp(q2, 0) - lerp(q1, 0))); len += Math.hypot(z - pz, y - py); pz = z; py = y; C.set(0, y, z); fillRing(geo, i, segs, C, Math.max(.004, lerp(q, 2)), Math.max(.004, lerp(q, 3)), len * vk, flat); }
  geo.computeVertexNormals(); return geo;
}
// ống thon theo đường cong (sừng)
function taper(pts, r0, r1, segs = 10, steps = 24, vk = 1) {
  const cur = new THREE.CatmullRomCurve3(pts), geo = ringGeo(steps + 1, segs), C = new THREE.Vector3();
  for (let i = 0; i <= steps; i++) { const q = i / steps; cur.getPointAt(q, C); frame(cur.getTangentAt(q)); const r = r0 + (r1 - r0) * Math.pow(q, .9); fillRing(geo, i, segs, C, r, r, q * vk, 1); }
  geo.computeVertexNormals(); return geo;
}
// tấm lửa: gốc tại base, ngọn theo dir, mặt tấm vuông góc với nrm
function card(par, mat, base, dir, nrm, w, len) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, len).translate(0, len / 2, 0), mat), Y = new THREE.Vector3(...dir).normalize(), Z = new THREE.Vector3(...nrm); Z.addScaledVector(Y, -Z.dot(Y)).normalize(); const X = new THREE.Vector3().crossVectors(Y, Z);
  m.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(X, Y, Z)); m.position.set(...base); m.castShadow = true; par.add(m); return m;
}
// lửa chéo hai tấm: nhìn hướng nào cũng thấy
const tuft = (par, mat, base, dir, w, len) => { card(par, mat, base, dir, [1, 0, 0], w, len); card(par, mat, base, dir, [0, 1, 0], w, len); };

const NS = 72, SP = .14, L = NS * SP; // số vòng dọc thân, bước, chiều dài thân
const radius = (t) => t < .05 ? .27 + .12 * t / .05 : .05 + .34 * Math.pow(1 - (t - .05) / .95, .8) * (t < .2 ? 1 + .1 * Math.sin((t - .05) / .15 * Math.PI) : 1);
const finH = (t) => t < .02 ? 0 : (t < .1 ? (t - .02) / .08 : 1) * (.62 - .34 * t);

export class Serpent {
  constructor() {
    const root = this.root = new THREE.Group(); this.ph = 0; const inner = this.inner = new THREE.Group(); inner.scale.setScalar(.92); inner.position.z = -1.1; root.add(inner); // đầu ngang chỗ đầu nghê để góc máy mở đầu vẫn đúng
    const mesh = (geo, mat, par, x = 0, y = 0, z = 0) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = true; m.receiveShadow = true; par.add(m); return m; };
    const ellip = (r, sx, sy, sz) => new THREE.SphereGeometry(r, 20, 14).scale(sx, sy, sz);
    // ---------------- đầu ----------------
    const head = this.head = new THREE.Group(); inner.add(head);
    // sọ + mõm: cao ở trán, thắt ở giữa mõm, mũi hếch phình ở đầu
    mesh(loft([[.42, .04, .31, .32], [.22, .12, .38, .42], [-.02, .14, .37, .42], [-.26, .08, .3, .32], [-.5, .02, .22, .22], [-.72, .05, .21, .22], [-.9, .08, .19, .21], [-1.02, .06, .11, .13], [-1.08, .04, .01, .01]], 22, 6, 1.6, .5), SKIN, head);
    for (const s of [-1, 1]) {
      mesh(ellip(.13, 1.2, .75, 2.4), SKIN, head, s * .2, .34, -.24).rotation.set(.22, s * -.12, s * .3); // gờ mày
      mesh(ellip(.085, 1, .9, 1.3), SKIN, head, s * .085, .28, -.9).rotation.x = .5; // mũi hếch
      mesh(ellip(.085, .7, 1, 1.25), PUPIL, head, s * .245, .23, -.32); const e = mesh(ellip(.068, .7, .9, 1.1), EYE, head, s * .262, .23, -.33); mesh(ellip(.022, .5, 1.5, .7), PUPIL, e, s * .045, 0, -.01); // viền mắt, mắt, con ngươi dọc
      mesh(taper([new THREE.Vector3(s * .15, .27, -.12), new THREE.Vector3(s * .2, .45, .1), new THREE.Vector3(s * .24, .58, .42), new THREE.Vector3(s * .22, .62, .78), new THREE.Vector3(s * .17, .7, .98)], .115, .014, 12, 26, 3), HORN, head); // sừng ngà cong ra sau
      mesh(taper([new THREE.Vector3(s * .08, .26, -.46), new THREE.Vector3(s * .12, .37, -.36), new THREE.Vector3(s * .14, .43, -.22)], .035, .008, 8, 10, 1), HORN, head); // gai mày
      const c = new THREE.CatmullRomCurve3([new THREE.Vector3(s * .14, .06, -1.0), new THREE.Vector3(s * .4, .02, -.92), new THREE.Vector3(s * .62, -.18, -.6), new THREE.Vector3(s * .74, -.42, -.1), new THREE.Vector3(s * .9, -.6, .45), new THREE.Vector3(s * 1.1, -.55, .9)]);
      mesh(new THREE.TubeGeometry(c, 40, .02, 6), GOLD, head); // râu dài
      // bờm lửa hai bên má, toả ra sau
      for (let k = 0; k < 5; k++) tuft(head, TUFT, [s * (.26 + k * .02), -.06 + k * .09, .02 + k * .07], [s * (.6 + k * .05), .1 + k * .22, .7], .42, .75 + (k % 2) * .2);
      // răng nanh trên + răng nhỏ
      mesh(new THREE.ConeGeometry(.035, .2, 8).rotateX(Math.PI), TOOTH, head, s * .12, -.12, -.86); mesh(new THREE.ConeGeometry(.03, .16, 8).rotateX(Math.PI), TOOTH, head, s * .16, -.1, -.45);
      for (let i = 0; i < 4; i++) mesh(new THREE.ConeGeometry(.018, .08, 6).rotateX(Math.PI), TOOTH, head, s * (.13 + i * .015), -.09, -.75 + i * .08);
    }
    for (let k = 0; k < 4; k++) tuft(head, TUFT, [0, .3 + k * .02, .05 + k * .12], [0, .7 - k * .1, .6 + k * .15], .32, .55 + k * .05); // bờm giữa hai sừng
    mesh(ellip(.2, 1, .25, 2.1), MOUTH, head, 0, -.07, -.52); // vòm miệng đỏ
    // hàm dưới
    const jaw = this.jaw = new THREE.Group(); jaw.position.set(0, -.1, .05); head.add(jaw);
    mesh(loft([[.25, -.02, .24, .12], [0, -.08, .22, .13], [-.35, -.1, .18, .1], [-.7, -.07, .14, .08], [-.88, -.05, .1, .06], [-.95, -.04, .01, .01]], 18, 6, 1.6, 1), SKIN, jaw);
    mesh(ellip(.15, 1, .22, 2.6), MOUTH, jaw, 0, -.02, -.42); // lưỡi
    for (const s of [-1, 1]) { mesh(new THREE.ConeGeometry(.03, .16, 8), TOOTH, jaw, s * .1, .03, -.82); for (let i = 0; i < 4; i++) mesh(new THREE.ConeGeometry(.016, .07, 6), TOOTH, jaw, s * (.12 + i * .01), .0, -.68 + i * .1); }
    for (let k = 0; k < 3; k++) tuft(jaw, BEARD, [(k - 1) * .06, -.14, -.55 + k * .12], [(k - 1) * .15, -1, .55], .22, .38 + k * .06); // râu cằm vàng kem
    // ---------------- thân, vây lưng, đuôi: lưới cập nhật mỗi khung hình ----------------
    this.body = mesh(ringGeo(NS, 18), SKIN, inner); this.body.frustumCulled = false;
    this.fin = mesh(ringGeo(NS, 1), FIN, inner); this.fin.frustumCulled = false; this.fin.castShadow = false;
    { const fu = this.fin.geometry.attributes.uv.array; for (let i = 0; i < NS; i++) { fu[i * 4] = i * SP / .85; fu[i * 4 + 1] = 0; fu[i * 4 + 2] = i * SP / .85; fu[i * 4 + 3] = 1; } }
    this.wake = new THREE.Mesh(ringGeo(NS, 1), WAKE); this.wake.frustumCulled = false; this.wake.renderOrder = 2; inner.add(this.wake);
    { const wu = this.wake.geometry.attributes.uv.array; for (let i = 0; i < NS; i++) { wu[i * 4] = 0; wu[i * 4 + 1] = i * SP / 1.4; wu[i * 4 + 2] = 1; wu[i * 4 + 3] = i * SP / 1.4; } }
    this.tail = new THREE.Group(); inner.add(this.tail);
    for (let k = -3; k <= 3; k++) { const a = Math.PI / 2 - k * .26, len = .95 - Math.abs(k) * .09; card(this.tail, TUFT, [0, k * .02, 0], [0, Math.cos(a), Math.sin(a)], [1, 0, 0], .36, len); }
    this.P = Array.from({ length: NS }, () => new THREE.Vector3()); this.update(0, 0, 0);
  }
  // cùng giao diện với nghê: speed điều khiển nhịp bơi, roar mở hàm
  update(dt, speed, t, roar = 0) {
    const run = Math.min(1, speed / 10); this.ph += dt * (2.2 + speed * .2); if (wakeTex) wakeTex.offset.y += dt * (.6 + speed * .05); const p = this.ph, P = this.P;
    const hy = 1.5 + Math.sin(p * .9 + .6) * .1, hz = -.15, hx = Math.sin(p * .55) * .12;
    this.head.position.set(hx, hy, hz); this.head.rotation.set(-.06 + roar * .22 + Math.sin(p * .9) * .05, Math.sin(p * .55 - .4) * .16, Math.sin(p * .5) * .05);
    this.jaw.rotation.x = -(.17 + roar * .3 + .04 * Math.sin(t * 3)); // há miệng
    // sống thân: cổ chúi từ đầu xuống nước rồi uốn bướu nhấp nhô, lắc ngang mạnh dần về đuôi
    for (let i = 0; i < NS; i++) { const s = i * SP, k = THREE.MathUtils.smoothstep(s, 0, 1.7), u = s / L;
      const neck = hy - .05 - s * 1.05, wave = -.14 + .26 * Math.sin(p - s * 1.35) * (1 - u * .5) - u * .1;
      P[i].set(hx * (1 - k) + Math.sin(p * .9 - s * .75) * (.18 + .62 * u) * (.7 + .3 * run) * k, neck + (wave - neck) * k, hz + .28 + s); }
    const bg = this.body.geometry, fg = this.fin.geometry, fp = fg.attributes.position.array, T = new THREE.Vector3(), C = new THREE.Vector3();
    for (let i = 0; i < NS; i++) { T.subVectors(P[Math.min(NS - 1, i + 1)], P[Math.max(0, i - 1)]); frame(T); const u = i / (NS - 1), r = radius(u);
      fillRing(bg, i, 18, P[i], r, r * .95, i * SP / .9, .82);
      C.copy(P[i]).addScaledVector(_U, r * .78); fp[i * 6] = C.x; fp[i * 6 + 1] = C.y; fp[i * 6 + 2] = C.z; const h = finH(u); C.addScaledVector(_U, h * .9).addScaledVector(_T, h * .35); fp[i * 6 + 3] = C.x; fp[i * 6 + 4] = C.y; fp[i * 6 + 5] = C.z;
      { const y = P[i].y, hw = r * r > y * y ? Math.sqrt(r * r - y * y) * 1.25 + .06 : 0, wp = this.wake.geometry.attributes.position.array, rx = _R.x, rz = _R.z, rl = Math.hypot(rx, rz) || 1; // bọt chỉ có ở đoạn thân đang cắt mặt nước
        wp[i * 6] = P[i].x - rx / rl * hw; wp[i * 6 + 1] = .03; wp[i * 6 + 2] = P[i].z - rz / rl * hw; wp[i * 6 + 3] = P[i].x + rx / rl * hw; wp[i * 6 + 4] = .03; wp[i * 6 + 5] = P[i].z + rz / rl * hw; }
      if (i === NS - 1) { this.tail.position.copy(P[i]); this.tail.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(_R, _U, _T)); } }
    bg.attributes.position.needsUpdate = true; bg.attributes.uv.needsUpdate = true; bg.computeVertexNormals(); fg.attributes.position.needsUpdate = true; fg.computeVertexNormals(); this.wake.geometry.attributes.position.needsUpdate = true;
  }
}
