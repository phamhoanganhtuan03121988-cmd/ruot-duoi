// Sinh đường chạy vô tận: từng đoạn thẳng nối nhau bằng khúc cua
import * as THREE from 'three';
import { M, rnd, fireMat, mistTex, glowTex } from './materials.js';
import { G, LANE, HW, ROW } from './props.js';
import { PARTS, MAT } from './codo.js';
import { TH } from './levels.js';
import { registerProps, buildStream, buildAlley, buildSnow, buildWall, buildRoof, DYN_GEO, VC, ICE, WHIRL, WHIRL_GEO, FOAM, SHADE, alleyRoad, pitWell, SNOWROAD } from './scene2.js';

const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _e = new THREE.Euler(), _p = new THREE.Vector3(), _s = new THREE.Vector3(), _c = new THREE.Color();
const R = (a, b) => a + Math.random() * (b - a), pick = (a) => a[Math.random() * a.length | 0], chance = (p) => Math.random() < p;
export const WATER_Y = -7;

const MATS = {
  pave: 'clay', way: 'slab', plank: 'cane', rubble: 'clay', wallLo: 'stone', wallBr: 'stone', wallHi: 'stone', base: 'stone', pillar: 'stone', arch: 'stone', face: 'stone', tower: 'stone', lantern: 'stone',
  rpost: 'wood', rope: 'wood', bbeam: 'wood', log: 'bark', beam: 'stone', blocker: 'stone', vent: 'stone', treeB: 'bark', treeL: 'leaf', palmB: 'bark', palmF: 'frond', fern: 'frond', grass: 'grass', vine: 'vine', rock: 'stone', karst: 'stone',
};
const TINT = new Set(['treeL', 'palmF', 'fern', 'grass', 'vine', 'bamL', 'phuL', 'lotus']);
const matOf = (n) => MAT[n] || MATS[n];
registerProps(G, MATS, M, TINT);
const NOSHADOW = new Set(['pave', 'way', 'lotus', 'hall_bond', 'pagoda_bond', 'base', 'karst', 'grass', 'rubble', 'vent', 'rock', 'bbeam', 'tower']);
const mistMat = new THREE.SpriteMaterial({ map: mistTex, transparent: true, depthWrite: false, opacity: .5, fog: false });
const haloMat = new THREE.SpriteMaterial({ map: glowTex, color: new THREE.Color(1.5, .55, .15), transparent: true, depthWrite: false, opacity: .4, blending: THREE.AdditiveBlending, fog: false });
const lampMat = haloMat.clone(); lampMat.color.setRGB(1.5, .42, .12);
export { mistMat, haloMat, lampMat };
const dropMat = new THREE.MeshStandardMaterial({ color: 0x8a7a6a, roughness: .95, flatShading: true });
// biển "VỀ ĐÍCH" treo trên cổng cuối vòng
const finTex = (() => { const cv = document.createElement('canvas'); cv.width = 512; cv.height = 128; const g = cv.getContext('2d'); if (!g || !g.createLinearGradient) return null; const gr = g.createLinearGradient(0, 0, 0, 128); gr.addColorStop(0, '#3a1408'); gr.addColorStop(1, '#1e0a04'); g.fillStyle = gr; g.fillRect(0, 0, 512, 128); g.strokeStyle = '#f0c35a'; g.lineWidth = 6; g.strokeRect(8, 8, 496, 112); g.fillStyle = '#ffe2a0'; g.font = '800 76px Phudu, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('VỀ ĐÍCH', 256, 70); const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; return t; })();
const finMat = new THREE.MeshBasicMaterial({ map: finTex, side: THREE.DoubleSide, fog: false }), finLine = new THREE.MeshBasicMaterial({ color: new THREE.Color(2.2, 1.6, .5), transparent: true, opacity: .9, fog: false });
document.fonts?.load?.('800 76px Phudu', 'VỀ ĐÍCH').then(() => { if (!finTex) return; const g = finTex.image.getContext('2d'); g.fillStyle = '#2a0e06'; g.fillRect(14, 14, 484, 100); g.fillStyle = '#ffe2a0'; g.font = '800 76px Phudu, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('VỀ ĐÍCH', 256, 70); finTex.needsUpdate = true; }).catch(() => {});

export class Segment {
  constructor(o) { Object.assign(this, { obs: [], coins: [], items: [], dyn: [], exits: {}, built: false, y0: 0, tk: null, bu: [], surf: [], ice: [], roof: null }, o); this.f = new THREE.Vector3(-Math.sin(this.th), 0, -Math.cos(this.th)); this.r = new THREE.Vector3(Math.cos(this.th), 0, -Math.sin(this.th)); }
  world(s, x, y, out) { return out.set(this.o.x + this.f.x * s + this.r.x * x, y + this.y0 + this.prof(s), this.o.z + this.f.z * s + this.r.z * x); }
  // cao độ nền: tk = các mốc [s, h] (dốc, thác, đồi), bu = khúc nâng lên rồi hạ xuống (bậc lên mặt tường thành)
  trend(s) { const k = this.tk; if (!k) return 0; if (s <= k[0][0]) return k[0][1]; for (let i = 1; i < k.length; i++) if (s <= k[i][0]) { const a = k[i - 1], b = k[i]; return a[1] + (b[1] - a[1]) * (s - a[0]) / Math.max(1e-6, b[0] - a[0]); } return k[k.length - 1][1]; }
  bump(s) { for (const b of this.bu) if (s > b.a && s < b.b) return s < b.a + b.r ? b.H * (s - b.a) / b.r : b.H; return 0; }
  prof(s) { return this.trend(s) + this.bump(s); }
  // tầng phía trên (mái tôn, dốc thùng): mặt cao nhất mà người đang ở độ cao yr bước lên được
  ground(s, x, yr) { let g = 0; for (const p of this.surf) if (s > p.a && s < p.b && x > p.x0 && x < p.x1) { const h = p.h(s); if (h <= yr + .4 && h > g) g = h; } return g; }
  over(s) { const r = this.roof; return r && s > r.a && s < r.b ? r.H : 0; }
}

// một bản của mỗi loại vật liệu để biên dịch shader trước khi vào game
export function warmup(scene) {
  const g = new THREE.Group(), seen = new Set(); const add = (geo, mat, col) => { const im = new THREE.InstancedMesh(geo, mat, 1); im.setMatrixAt(0, _m.makeTranslation(0, -30, 0)); if (col) im.setColorAt(0, _c.set(0xffffff)); im.receiveShadow = true; im.castShadow = true; g.add(im); };
  for (const n of [...Object.keys(MATS), ...Object.keys(MAT)]) { if (!G[n]) continue; const m = matOf(n), c = TINT.has(n); if (!seen.has(m)) { seen.add(m); add(G[n][0], M[m], c); } }
  add(G.flame[0], fireMat); add(G.coin[0], M.gold); add(G.rock[0], dropMat); scene.add(g); return g;
}

export class World {
  constructor(scene) { this.scene = scene; this.queue = []; this.segs = new Set(); this.itemProto = null; this.lv = { dens: 1, fire: 1, tee: .24 }; this.th = TH.codo; this.d0 = 0; this.goal = null; }
  reset() { for (const s of [...this.segs]) this.dispose(s); this.queue.length = 0; this.nGem = 260; this.nPow = 180; this.lastTurns = []; const s = this.make(null, null); this.fillAll(s); return s; }
  make(parent, side) { // side 'L'|'R'
    let th = 0, o = new THREE.Vector3(), dist = 0, turns = [];
    if (parent) { th = parent.th + (side === 'L' ? Math.PI / 2 : -Math.PI / 2); o = parent.world(parent.L, 0, 0, new THREE.Vector3()); o.y = 0; dist = parent.dist + parent.L; turns = parent.turns.concat(side); }
    const L = parent ? Math.round(R(66, 104 + Math.min(40, dist * .012)) / 4) * 4 : 92;
    // không cho 3 cua cùng chiều liên tiếp (đường sẽ tự cắt)
    const l2 = turns.slice(-2), noL = l2[0] === 'L' && l2[1] === 'L', noR = l2[0] === 'R' && l2[1] === 'R';
    let ex = noL ? 'R' : noR ? 'L' : (!parent || parent.exit === 'T' || l2[0] === l2[1] || !chance(this.lv.tee ?? .24)) ? pick(['L', 'R']) : 'T';
    const last = turns[turns.length - 1]; if (ex === 'T' && l2.length < 2) ex = pick(['L', 'R']); if (noL && last === 'L') ex = 'R'; if (noR && last === 'R') ex = 'L';
    const kinds = this.th.kinds, kf = parent ? kinds.filter(k => k !== parent.kind || k === 'causeway') : [], kind = !parent ? (this.th.first || 'temple') : pick(kf.length ? kf : kinds);
    const seg = new Segment({ th, o, L, dist, turns, exit: ex, side, kind, parent, y0: parent ? parent.y0 + parent.trend(parent.L) : 0 }), G0 = this.goal, md = this.th.mode;
    // suối: dốc nhẹ xuống và 1-2 thác; tuyết: một quả đồi lên xuống
    if (parent && md === 'raft') { let h = 0, p = HW + 9; const e = L - HW - 10, tk = [[0, 0], [p, 0]], fl = []; const n = chance(.6) ? 2 : 1; for (let i = 0; i < n; i++) fl.push(R(p + 12, e - 6)); fl.sort((a, b) => a - b); seg.falls = [];
      for (const q of fl) { if (q - p < 40) continue; h -= (q - p) * .03; tk.push([q, h]); const dh = R(1.3, 2.2); h -= dh; tk.push([q + .3, h]); seg.falls.push({ s: q, dh }); p = q + .3; } h -= Math.max(0, e - p) * .03; tk.push([e, h]); seg.tk = tk; }
    else if (parent && md === 'snow' && L > 70 && chance(.85)) { const a = HW + 10, b = L - HW - 12, A = R(1.4, 2.8) * (chance(.7) ? 1 : -.7), tk = []; for (let q = a; q <= b + .1; q += 3) tk.push([q, A * Math.sin(Math.PI * (q - a) / (b - a))]); tk[tk.length - 1][1] = 0; seg.tk = tk; }
    // cổng đích nằm trên đoạn chứa mốc quãng đường của vòng; các đoạn sau đích để trống
    if (G0 != null) { if (dist > G0) seg.past = true; else if (G0 < dist + L) seg.goal = Math.max(parent ? 22 : 40, Math.min(G0 - dist, L - HW - 9)); }
    if (parent && !seg.past && seg.goal == null && this.lv.ambS && L > 76 && chance(this.lv.ambS)) seg.amb = 'S';
    return seg;
  }
  canTurn(seg, side) { return seg.exit === 'T' || seg.exit === side; }
  ensure(seg, depth) { if (!seg.built && !this.queue.includes(seg)) this.queue.push(seg); if (depth <= 0) return; for (const s of ['L', 'R']) if (this.canTurn(seg, s)) { seg.exits[s] ??= this.make(seg, s); } if (seg.exit === 'T' && this.lv.ambT && !seg.ambSet && seg.exits.L && seg.exits.R) { seg.ambSet = 1; const b = seg.exits[pick(['L', 'R'])]; if (!b.past) b.amb = 'T'; } for (const s of ['L', 'R']) if (seg.exits[s]) this.ensure(seg.exits[s], depth - 1); }
  fillAll(seg) { this.ensure(seg, 2); while (this.queue.length) this.build(this.queue.shift()); }
  tick() { if (this.queue.length) this.build(this.queue.shift()); }
  prune(cur, prev) { const keep = new Set([prev]); const w = (s) => { keep.add(s); for (const k in s.exits) if (s.exits[k]) w(s.exits[k]); }; w(cur); for (const s of [...this.segs]) if (!keep.has(s)) this.dispose(s); this.queue = this.queue.filter(s => keep.has(s)); }
  dispose(s) { s.g?.traverse(o => { if (o.isInstancedMesh) o.dispose(); else if (o.userData.own) { o.geometry.dispose(); if (o.userData.ownMat) o.material.dispose(); } }); if (s.g) this.scene.remove(s.g); this.segs.delete(s); s.built = false; s.dead = true; }

  build(seg) {
    if (seg.built || seg.dead) return; seg.built = true; this.segs.add(seg); const g = seg.g = new THREE.Group(); g.position.copy(seg.o); g.position.y = seg.y0; g.rotation.y = seg.th; this.scene.add(g); const md = this.th.mode || 'run', PF = (x, s) => Math.abs(x) < 6.5 ? seg.prof(s) : seg.trend(s);
    const inst = new Map();
    const put = (n, v, x, y, s, ry = 0, sc = 1, col = null, rx = 0, rz = 0) => { const k = n + '|' + v; let a = inst.get(k); if (!a) inst.set(k, a = []); y += PF(x, s); _e.set(rx, ry, rz, 'YXZ'); a.push({ m: new THREE.Matrix4().compose(_p.set(x, y, -s), _q.setFromEuler(_e), Array.isArray(sc) ? _s.set(...sc) : _s.set(sc, sc, sc)), c: col }); };
    const kit = (n, v, ...a) => { for (const k of PARTS[n]) if (G[k][v]) put(k, v, ...a); };
    const any = (n, ...a) => PARTS[n] ? kit(n, Math.random() * Math.max(...PARTS[n].map(k => G[k].length)) | 0, ...a) : put(n, Math.random() * G[n].length | 0, ...a);
    const glows = [];
    const L = seg.L, kind = seg.kind, first = !seg.parent, s0 = first ? -14 : HW + .35, s1 = L - HW - .35, v = 11 + Math.min(14, (seg.dist + this.d0) * .0052);
    const torches = [], pits = [];
    const ctx = { seg, g, put, kit, any, glows, torches, s0, night: (this.th.night || 0) > .5, canTurn: (k) => this.canTurn(seg, k) };
    // Cố đô: bậc thang lên mặt tường thành, chạy trên tường rồi nhảy xuống
    if (this.th.wall && kind !== 'bridge' && L > 82 && !seg.past && chance(this.th.wall)) { const a = R(first ? 40 : 22, L * .35), b = Math.min(a + R(30, 46), L - HW - 18); if (b - a > 20) seg.bu.push({ a, b, H: 2.4, r: 5 }); }
    // hẻm: mái tôn phía trên, leo lên bằng đống thùng ở một làn, có khe hở rơi xuống hẻm
    if (this.th.roofs && L > 82 && !seg.past && chance(this.th.roofs)) { const a = R(first ? 46 : 28, 36), b = Math.min(a + R(36, 56), L - HW - 14), H = 4.2, rl = Math.random() * 3 | 0, X = (rl - 1) * LANE; if (b - a > 24) { const gaps = []; for (let q = a + R(9, 14); q < b - 10; q += R(14, 20)) gaps.push(q); seg.roof = { a, b, H, rl, gaps, gw: 5 };
      seg.surf.push({ a: a - 6, b: a + .05, x0: X - 1.05, x1: X + 1.05, h: (q) => H * Math.max(0, q - (a - 6)) / 6 }); let p = a; for (const q of gaps) { seg.surf.push({ a: p, b: q, x0: -HW - .4, x1: HW + .4, h: () => H }); p = q + 5; } seg.surf.push({ a: p, b, x0: -HW - .4, x1: HW + .4, h: () => H });
      seg.obs.push({ t: 'block', a: a - 4.4, b: a, x0: X - .95, x1: X + .95, y0: 0, y1: H, fl: 1 }); } }
    this.obstacles(seg, v, pits, put, torches, kit);
    for (const b of seg.bu) buildWall(ctx, b); if (seg.roof) buildRoof(ctx, seg.roof);
    if (md === 'raft') buildStream(ctx); else if (kind === 'alley') buildAlley(ctx); if (md === 'snow') buildSnow(ctx);
    const plain = kind !== 'stream' && kind !== 'alley' && kind !== 'snow';
    const isPit = (s, l) => pits.some(p => s > p.a && s < p.b && (p.lanes & (1 << l)));
    // --- mặt đường ---
    const grid0 = Math.ceil(s0 / ROW) * ROW;
    if (kind === 'alley' || kind === 'snow') { const sn = kind === 'snow', mat = sn ? SNOWROAD : undefined; for (const m of alleyRoad(seg, grid0, s1 + 1.5, isPit, LANE, mat, !sn)) g.add(m); for (const m of alleyRoad(seg, L - 4, L + 4, () => false, LANE, mat, false)) g.add(m);
      const w = pitWell(seg, pits, LANE, kind); if (w) g.add(w); } // hố: vách và đáy thay cho khoảng trống nhìn xuống nước
    else if (kind !== 'stream') for (let s = grid0 + 1; s < s1 + .5; s += ROW) for (let l = 0; l < 3; l++) { if (isPit(s, l) || seg.bu.some(u => s > u.a - .6 && s < u.a + u.r + .6)) continue; const x = (l - 1) * LANE; any(kind === 'bridge' ? 'plank' : l === 1 ? 'way' : 'pave', x, 0, s, chance(.5) ? Math.PI : 0); if (kind !== 'bridge' && (isPit(s + ROW, l) || isPit(s - ROW, l))) any('rubble', x, 0, s + (isPit(s + ROW, l) ? 1.05 : -1.05), isPit(s + ROW, l) ? 0 : Math.PI); }
    const corner = (cs) => { for (let i = 0; i < 4; i++) for (let l = 0; l < 3; l++) any(l === 1 ? 'way' : 'pave', (l - 1) * LANE, 0, cs - 3 + i * 2, chance(.5) ? Math.PI : 0); for (const q of [-1.7, 1.7]) any('base', 0, 0, cs + q); };
    if (plain || kind === 'bridge') corner(L);
    const full = (s) => pits.some(p => p.lanes === 7 && !p.keep && s > p.a - .5 && s < p.b + .5);
    if (!plain) { } else if (kind === 'bridge') { for (let s = grid0; s < s1; s += 4) { kit('bbeam', 0, 0, 0, s + 2); for (const x of [-1, 1]) { kit('rpost', 0, x * 3.2, 0, s, 0); kit('rope', 0, x * 3.2, 0, s); } } }
    else {
      for (let s = grid0 + 2; s < s1 + 2; s += 4) if (!full(s)) any('base', 0, 0, s); else if (!full(s - 1.6) || !full(s + 1.6)) any('base', 0, 0, full(s - 1.6) ? s + 1.2 : s - 1.2);
      const hi = kind === 'temple';
      for (let s = grid0 + 1; s < s1; s += 2) for (const x of [-1, 1]) { if (full(s)) continue; const t = Math.random(); if (hi && !first) { if (t < .9) any('wallHi', x * 3.62, 0, s); else any('wallBr', x * 3.6, 0, s); } else if (t < .86) any('wallLo', x * 3.5, 0, s); else any('wallBr', x * 3.5, 0, s); }
      if (hi) { for (let s = first ? 26 : 16; s < s1 - 8; s += R(20, 30)) if (!full(s) && !seg.obs.some(o => o.t === 'beam' && Math.abs((o.a + o.b) / 2 - s) < 5)) { if (chance(.62)) { kit('gate', 0, 0, 0, s); for (const x of [-1, 1]) glows.push([x * 2.65, 4.95, s, 2.6]); } else { kit('pai', 0, 0, 0, s); for (const x of [-1, 1]) glows.push([x * 2.4, 4.8, s, 2.5]); } } }
      else for (let s = 10; s < s1 - 6; s += R(9, 16)) for (const x of [-1, 1]) if (!full(s) && chance(.55)) { const p = Math.random(); if (p < .3) kit('pillar', Math.random() * 3 | 0, x * 4.35, -.05, s); else if (p < .78) { kit('post', 0, x * 3.95, 0, s, x > 0 ? 0 : Math.PI); glows.push([x * 2.95, 3.0, s, 2.4]); } else { put('lantern', 0, x * 3.6, .9, s); torches.push([x * 3.6, 2.15, s, .55]); } }
    }
    const LI = this.th.lights ?? 1; if (plain && (kind === 'causeway' || (kind === 'temple' && LI > 1.5))) for (let s = R(20, 30); s < s1 - 10; s += R(24, 36) / LI) if (!full(s) && !seg.obs.some(o => o.t === 'beam' && Math.abs((o.a + o.b) / 2 - s) < 4)) { kit('string', 0, 0, 0, s); for (const x of [-1.4, 1.4]) glows.push([x, 5.0, s, 1.8]); }
    if (plain) for (const x of [-1, 1]) { put('lantern', 0, x * 3.55, 0, L - HW - .8); torches.push([x * 3.55, 1.24, L - HW - .8, .7]); }
    if (seg.goal != null) { const q = seg.goal; kit('gate', 0, 0, 0, q); for (const x of [-1, 1]) { glows.push([x * 2.65, 4.95, q, 3.2]); torches.push([x * 3.3, 1.3, q + 1.2, .8]); put('lantern', 0, x * 3.3, 0, q + 1.2); } const b = new THREE.Mesh(new THREE.PlaneGeometry(4.6, 1.15), finMat); b.position.set(0, 3.55 + seg.prof(q), -q + .25); g.add(b); const ln = new THREE.Mesh(new THREE.PlaneGeometry(7.6, .45), finLine); ln.rotation.x = -Math.PI / 2; ln.position.set(0, .06 + seg.prof(q), -q); g.add(ln); }
    // --- tường & tượng ở khúc cua ---
    if (plain) { kit('screen', 0, 0, -.1, L + HW + 2.4, 0, 1); for (const x of [-1, 1]) { kit('pillar', 0, x * 6.6, 0, L + HW + 1.4, 0, 1.15); if (!this.canTurn(seg, x < 0 ? 'L' : 'R')) for (let i = 0; i < 3; i++) any('wallHi', x * 3.62, 0, L - 2 + i * 2); torches.push([x * 5.2, .2, L + HW + .9, 1.5]); } }
    // --- cây cỏ sát đường ---
    const gcol = () => _c.setHSL(R(.17, .29), R(.35, .6), R(.5, .78)).clone();
    if (plain && kind !== 'bridge' && md !== 'snow') for (let s = grid0; s < s1; s += .8) for (const x of [-1, 1]) { if (full(s)) continue; if (chance(.10)) any('grass', x * R(2.85, 3.3), -.04, s, R(0, 6), R(.4, .95), gcol()); if (chance(.12)) any('fern', x * R(3.9, 4.3), -.3, s, R(0, 6), R(.7, 1.25), gcol()); if (chance(.05)) any('vine', x * 4.02, R(-.1, .3), s, x * Math.PI / 2, R(.7, 1.4), gcol()); }
    // --- rừng hai bên ---
    const ok = (x, s, r) => !((s < 13 + r && seg.parent) || s > L - 13 - r) || (s > L && Math.abs(x) < 0);
    const TT = this.th, VG = TT.veg, FR = TT.far, wpick = (w, fs) => { let r = Math.random(); for (let i = 0; i < w.length; i++) if ((r -= w[i]) < 0) return fs[i]; return null; };
    const tcol = () => _c.setHSL(R(.13, .30), R(.3, .55), R(.52, .8)).clone();
    const tr = (x, s, sc) => { const i = Math.random() * 3 | 0, a = R(0, 6), col = tcol(); put('treeB', i, x, WATER_Y, s, a, sc); put('treeL', i, x, WATER_Y, s, a, sc, col); };
    const ph = (x, s, sc) => { const i = Math.random() * 3 | 0, a = R(0, 6); put('treeB', i, x, WATER_Y, s, a, sc); put('phuL', i, x, WATER_Y, s, a, sc, _c.setHSL(R(.04, .12), .25, R(.8, .95)).clone()); };
    const ba = (x, s, sc) => { const i = Math.random() * 2 | 0, a = R(0, 6); put('cane', i, x, WATER_Y, s, a, sc); put('bamL', i, x, WATER_Y, s, a, sc, _c.setHSL(R(.17, .24), R(.25, .5), R(.72, .92)).clone()); };
    const lo = (x, s) => put('lotus', Math.random() * 3 | 0, x, WATER_Y + .05, s, R(0, 6), R(1.0, 1.7), _c.setHSL(0, 0, R(.85, 1)).clone());
    const pa = (x, s, sc) => { const i = Math.random() * 2 | 0, a = R(0, 6), col = tcol(); put('palmB', i, x, WATER_Y, s, a, sc); put('palmF', i, x, WATER_Y, s, a, sc, col); };
    if (kind !== 'alley' && md !== 'snow') for (const x of [-1, 1]) {
      for (let s = first ? -20 : 8; s < L - 8; s += R(6, 10)) { const d = R(9.5, 14); if (!ok(x, s, 0)) continue; { const fn = wpick(VG, [ba, ph, pa, tr]); if (fn === ba || fn === pa) fn(x * R(8, 11), s, R(1, 1.35)); else if (fn) fn(x * d, s, R(.95, 1.3)); if (fn === ba && VG[0] > .6) ba(x * R(6.5, 8), s + R(2, 5), R(.9, 1.2)); } for (let i = 0; i < (TT.lotus ?? 3); i++) lo(x * R(5.5, 13), s + R(-4, 4)); if (TT.karst && chance(.5)) any('karst', x * R(13, 18), 0, s, R(0, 6), R(.4, .7)); if (chance((TT.rocks ?? 1) * .5)) any('rock', x * R(6.2, 9), WATER_Y + R(-.3, .5), s + R(-3, 3), R(0, 6), R(.8, 2.2)); any('fern', x * R(6.5, 9), WATER_Y + R(.2, .7), s + R(-2, 2), R(0, 6), R(1.3, 2.4), gcol()); }
      for (let s = first ? -14 : 14; s < L - 14; s += R(10, 16)) { (wpick(FR, [tr, ph, ba]) || tr)(x * R(18, 27), s, R(1.2, 1.8)); }
      if (chance(TT.temples ?? .6) && L > 70) chance(.5) ? kit('pagoda', 0, x * R(24, 28), WATER_Y - .3, R(28, L - 28), 0, R(1.0, 1.25)) : kit('hall', 0, x * R(23, 26), WATER_Y - .3, R(28, L - 28), Math.PI / 2, R(.85, 1)); else any('karst', x * R(27, 33), 0, R(26, L - 26), R(0, 6), R(.7, .95));
    }
    if (kind !== 'alley' && md !== 'snow') { if (seg.exit !== 'T') for (let i = 0; i < 4; i++) { const x = (seg.exit === 'L' ? 1 : -1) * R(8, 22), s = L + R(-6, 16); (i & 1 ? ba : ph)(x, s, R(1.1, 1.5)); } }
    if (kind !== 'alley' && md !== 'snow') { for (let i = 0; i < 5; i++) pick([tr, ba, ph])(R(-24, 24), L + R(15, 28), R(1.1, 1.7)); any('karst', R(-14, 14), 0, L + R(36, 44), R(0, 6), 1.05); }
    if (first && plain) { kit('house', 0, 0, -.1, -19, Math.PI, 1); for (const x of [-1, 1]) glows.push([x * 3.3, 4.55, -16.1, 4]); kit('pagoda', 0, -21, WATER_Y, -20, 0, 1.15); kit('pagoda', 0, 24, WATER_Y, -24, 0, 1.0); }
    // --- xuất InstancedMesh ---
    for (const [k, a] of inst) {
      const [n, vi] = k.split('|'), im = new THREE.InstancedMesh(G[n][vi], M[matOf(n)], a.length); const red = TINT.has(n);
      a.forEach((e, i) => { im.setMatrixAt(i, e.m); if (red) im.setColorAt(i, e.c || _c.set(0xb8c890)); }); im.castShadow = !NOSHADOW.has(n) && !/^(base|hall|pagoda|bbeam)/.test(n); im.receiveShadow = true; im.matrixAutoUpdate = false; if (n === 'nha') (seg.occ ??= []).push(im); g.add(im);
    }
    if (torches.length) { const im = new THREE.InstancedMesh(G.torch[0], fireMat, torches.length); torches.forEach((t, i) => { im.setMatrixAt(i, _m.compose(_p.set(t[0], t[1] + PF(t[0], t[2]), -t[2]), _q.identity(), _s.setScalar(t[3]))); const h = new THREE.Sprite(haloMat); h.position.set(t[0], t[1] + PF(t[0], t[2]) + t[3] * .4, -t[2]); h.scale.setScalar(t[3] * 3.4); g.add(h); }); g.add(im); }
    for (const [x, y, s, z] of glows) { const h = new THREE.Sprite(lampMat); h.position.set(x, y + PF(x, s), -s); h.scale.setScalar(z); g.add(h); }
    const fl = seg.obs.filter(o => o.t === 'fire'); if (fl.length) { const im = new THREE.InstancedMesh(G.flame[0], fireMat, fl.length); fl.forEach((o, i) => { im.setMatrixAt(i, _m.compose(_p.set((o.x0 + o.x1) / 2, .2 + seg.prof((o.a + o.b) / 2), -(o.a + o.b) / 2), _q.identity(), _s.set(1.35, 1, 1.35))); const h = new THREE.Sprite(haloMat); h.position.set((o.x0 + o.x1) / 2, .9 + seg.prof((o.a + o.b) / 2), -(o.a + o.b) / 2); h.scale.setScalar(4.5); g.add(h); }); g.add(im); }
    for (let s = 8; s < L; s += 13) for (const x of [-1, 1]) { const m = new THREE.Sprite(mistMat); m.position.set(x * R(9, 19), WATER_Y + R(1.2, 3) + seg.trend(s), -s); m.scale.set(R(20, 30), R(6, 9), 1); g.add(m); }
    if (seg.coins.length) { const im = seg.coinMesh = new THREE.InstancedMesh(G.coin[0], M.gold, seg.coins.length); seg.coins.forEach((q, i) => { q.i = i; im.setMatrixAt(i, _m.makeTranslation(q.x, q.y + seg.prof(q.s), -q.s)); }); im.frustumCulled = false; im.castShadow = true; g.add(im); }
    for (const it of seg.items) { const o = this.itemProto(it.t); it.py = seg.prof(it.s); o.position.set(it.x, it.y + it.py, -it.s); g.add(o); it.obj = o; }
    g.updateMatrixWorld(true);
  }

  // vật chuyển động. Trả về sự kiện để game phát tiếng / bụi
  dynStep(seg, ps, speed, T, dt, out) {
    for (const d of seg.dyn) {
      const o = d.o, mid = o ? (o.a + o.b) / 2 : d.s, ahead = ps == null ? 1e9 : mid - ps;
      switch (d.k) {
        case 'mover': { const x = d.c + d.h * Math.sin(T * d.w + d.ph); d.m.position.x = x; o.x0 = x - .82; o.x1 = x + .82; break; }
        case 'spin': d.m.rotation.z += dt * 4.2; break;
        case 'crush': { // búa / cửa sập theo nhịp: lên cao, đập xuống, nằm yên, kéo lên
          const c = ((T / d.per + d.ph) % 1 + 1) % 1, H = 3.3; let b; if (c < .42) b = H; else if (c < .5) b = H * (1 - ((c - .42) / .08) ** 2); else if (c < .76) b = 0; else b = H * (c - .76) / .24;
          if (b === 0 && !d.down && ahead < 40 && ahead > -4) out.push({ k: 'slam', seg, s: mid, x: 0 }); d.down = b === 0; o.y0 = b; o.y1 = b + d.th; d.m.position.y = d.py + b + d.th / 2; break; }
        case 'topple': if (d.st === 2) break; if (!d.st && ahead < speed * 2.3 + 4) d.m.rotation.x = Math.sin(T * 30) * .05;
          if (!d.st && ahead < speed * 1.3 + 3) { d.st = 1; d.t = 0; out.push({ k: 'creak', seg, s: mid, x: d.side * 3 }); }
          if (d.st === 1) { d.t += dt; const q = Math.min(1, (d.t / .55) ** 2); d.m.rotation.z = -d.side * Math.PI / 2 * (1 - q); d.m.rotation.x = 0; if (q >= 1) { d.st = 2; o.y0 = 0; o.y1 = .72; out.push({ k: 'thud', seg, s: mid, x: 0 }); } } break;
        case 'drop': if (d.st === 2) break; if (!d.st && ahead < speed * 1.75 + 4) { d.st = 1; d.t = 0; d.m.visible = true; d.sh.visible = true; out.push({ k: 'fall', seg, s: mid, x: d.x }); }
          if (d.st === 1) { d.t += dt; const h = Math.max(d.land, 13 - 13 * d.t * d.t); d.m.position.y = d.py + h; d.m.rotation.x += dt * 4; const q = 1 - (h - d.land) / (13 - d.land); d.sh.scale.setScalar(.45 + .8 * q); d.sh.material.opacity = .4 + .5 * q; if (h <= d.land) { d.st = 2; o.y0 = 0; o.y1 = d.top; d.sh.visible = false; out.push({ k: 'smash', seg, s: mid, x: d.x }); } } break;
        case 'moto': if (d.st === 2) break; if (!d.st && ahead < speed * 2.2 + 16) { d.st = 1; out.push({ k: 'moto', seg, s: mid, x: d.x }); }
          if (d.st === 1) { d.s -= d.v * dt; o.a = d.s - .95; o.b = d.s + .95; d.m.position.z = -d.s; d.m.position.y = seg.prof(d.s); if (ps != null && d.s < ps - 25) { d.st = 2; d.m.visible = false; o.x0 = o.x1 = 99; } } break;
        case 'roll': if (d.st === 2) break; if (!d.st && ahead < speed * 1.35 + 5) { d.st = 1; out.push({ k: 'roll', seg, s: mid, x: d.x }); }
          if (d.st === 1) { d.x -= d.side * 8.5 * dt; o.x0 = d.x - 1.05; o.x1 = d.x + 1.05; d.m.position.x = d.x; d.m.rotation.z += d.side * 8.5 * dt / 1.1; if (Math.abs(d.x) > 8) { d.st = 2; o.x0 = o.x1 = 99; d.m.visible = false; } } break;
        case 'collapse': if (d.st === 2) break; if (!d.st && ahead < speed * .95 + 4) { d.st = 1; d.t = 0; for (const p of d.pits) p.off = 0; out.push({ k: 'crack', seg, s: mid, x: 0 }); }
          if (d.st === 1) { d.t += dt; for (const tl of d.tiles) { const u = tl.userData, q = Math.max(0, d.t - u.dl); tl.position.y = u.y0 - 9 * q * q; if (q > 0) { tl.rotation.x += u.rx * dt; tl.rotation.z += u.rz * dt; } } if (d.t > 1.6) { d.st = 2; for (const tl of d.tiles) tl.visible = false; } } break;
      }
    }
  }

  obstacles(seg, v, pits, put, torches, kit) {
    const L = seg.L, first = !seg.parent, dist = seg.dist + this.d0, O = seg.obs, X = (l) => (l - 1) * LANE, even = (s) => Math.round(s / ROW) * ROW, md = this.th.mode || 'run', lv = this.lv;
    const coin = (s, x, y = .85) => seg.coins.push({ s, x, y });
    const line = (a, b, l, y = .85) => { for (let s = a; s <= b; s += 1.55) coin(s, X(l), y); };
    const arc = (c, l, w, y = 0) => { for (let i = -3; i <= 3; i++) coin(c + i * w / 3.4, X(l), y + .85 + 1.35 * (1 - (i / 3.6) ** 2)); };
    if (seg.past) return; const D = (lv.dens ?? 1) * (seg.amb ? .8 : 1), FI = lv.fire ?? 1; const end = Math.min(L - HW - 11 - v * .28, seg.goal != null ? seg.goal - 12 : 1e9), react = Math.max(.82, 1.28 - dist * .00012); let s = first ? 30 : HW + 9 + v * .25, prev = '';
    if (first) line(12, 24, 1);
    const PY = (q) => seg.prof(q), raft = md === 'raft', alley = md === 'alley', snow = md === 'snow';
    const own = (m) => { m.castShadow = true; m.receiveShadow = true; m.userData.own = 1; return m; };
    const mk = (n, vi = 0) => { const grp = new THREE.Group(); for (const k of PARTS[n] || [n]) if (G[k]?.[vi]) { const m = new THREE.Mesh(G[k][vi], M[matOf(k)]); m.castShadow = true; m.receiveShadow = true; grp.add(m); } return grp; };
    const DG = this.dg ??= {}, dg = (k) => DG[k + md] ??= DYN_GEO[k](md);
    // vẻ ngoài của chướng ngại theo kiểu đường: vật phải nhảy, vật phải cúi, vật chắn làn
    const skinJ = (at) => raft || snow ? put('gocsuoi', 0, 0, 0, at) : alley ? put('raochan', 0, 0, 0, at) : kit('log', 0, 0, 0, at, 0, 1);
    const skinS = (at) => raft ? put('canh', 0, 0, 0, at) : alley ? put('bangron', 0, 0, 0, at) : snow ? put('canhtuyet', 0, 0, 0, at) : kit('beam', 0, 0, 0, at);
    const skinB = (at, q) => { const r = Math.random(); if (raft) put('tang', Math.random() * 3 | 0, X(q), 0, at, R(0, 6), R(.85, 1)); else if (alley) { if (r < .45) put('xe', 0, X(q), 0, at, R(-.4, .4) + (chance(.5) ? Math.PI : 0), 1.25, _c.setHSL(Math.random(), .55, .5).clone()); else if (r < .75) put('thung', 0, X(q), 0, at, R(-.2, .2)); else put('xebm', 0, X(q), 0, at, Math.PI / 2 * (chance(.5) ? 1 : -1)); }
      else if (snow) { if (r < .5) put('nguoituyet', 0, X(q), 0, at, R(-.5, .5), 1.05); else put('dongtuyet', 0, X(q), .45, at, R(0, 6), [.7, 2.6, .9]); } else put('blocker', 0, X(q), 0, at, 0, 1.12); };
    // trên suối: vòng bọt quanh vật nổi, bóng sẫm dưới cành cây ngang
    const flat = (mat, x, at, sx, sz, par) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(sx, sz), mat); m.userData.own = 1; m.rotation.x = -Math.PI / 2; if (par) { m.position.set(0, .04, 0); par.add(m); } else { m.position.set(x, PY(at) + .035, -at); seg.g.add(m); } return m; };
    const foam = (x, at, sx, sz, par) => raft && flat(FOAM, x, at, sx, sz, par);
    const jumpable = (at) => { skinJ(at); foam(0, at, 7.9, 2); O.push({ t: 'log', a: at - .4, b: at + .4, x0: -HW, x1: HW, y0: 0, y1: .72 }); };
    const slider = (at) => { skinS(at); if (raft) flat(SHADE, 0, at, 7.2, 1.1); O.push({ t: 'beam', a: at - .4, b: at + .4, x0: -HW, x1: HW, y0: 1.12, y1: 3 }); };
    const block = (at, q) => { skinB(at, q); foam(X(q), at, 3.1, 3.1); O.push({ t: 'block', a: at - .6, b: at + .6, x0: X(q) - .82, x1: X(q) + .82, y0: 0, y1: 2.6 }); };
    const pit = (a, b, lanes, keep) => { pits.push({ a, b, lanes, keep }); const r = []; for (let q = 0; q < 3; q++) if (lanes & (1 << q)) { const o = { t: 'pit', a, b, x0: X(q) - LANE / 2, x1: X(q) + LANE / 2, full: lanes === 7 }; O.push(o); r.push(o); } return r; };
    // khúc đã có bậc tường / dốc lên mái thì không đặt hố
    const busy = (a, b) => seg.bu.some(u => b > u.a - 4 && a < u.b + 10) || (seg.falls || []).some(f => b > f.s - 12 && a < f.s + 12) || (seg.roof && b > seg.roof.a - 8 && a < seg.roof.b + 2);
    while (s < end) {
      for (const u of seg.bu) { if (s > u.a - 3 && s < u.a + u.r + 3) s = u.a + u.r + 3; if (s > u.b - 3 && s < u.b + v * .5) s = u.b + v * .5; }
      if (seg.roof && s > seg.roof.a - 4.4 - v * .95 && s < seg.roof.a + v * .6) s = seg.roof.a + v * .6; // chừa chỗ leo thùng lên mái
      for (const f of seg.falls || []) if (s > f.s - 4 - v * .7 && s < f.s + 3 + v * .9) s = f.s + 3 + v * .9; // thác: trước mép thác và chỗ bè rơi xuống phải trống
      if (s >= end) break;
      const w2 = (lv.combo2 ?? 0) * 1.8;
      const ops = [['log', 3], ['gap', !raft && dist > 60 ? 2.6 : 0], ['beam', first ? 1.4 : 2.6], ['block1', 2.4], ['block2', dist > 250 ? 1.8 : .3], ['half', dist > 160 ? (raft ? 2.4 : 1.8) : 0], ['fire', !raft && !snow && (dist > 120 || FI > 2) && seg.kind !== 'bridge' ? 2.2 * FI : 0], ['coins', 1.3], ['combo', dist > 700 ? 1.6 : 0],
        ['mover', dist > 200 && !snow ? (lv.mover ?? 0) : 0], ['topple', dist > 200 && seg.kind !== 'bridge' ? (lv.topple ?? 0) : 0], ['drop', dist > 200 ? (lv.drop ?? 0) : 0], ['moto', alley && dist > 150 ? (lv.moto ?? 0) * 2 : 0], ['roll', snow && dist > 150 ? (lv.roll ?? 0) * 2 : 0],
        ['crush', !raft && dist > 200 ? (lv.crush ?? 0) * 2 : 0], ['collapse', !raft && seg.kind !== 'bridge' && dist > 250 ? (lv.collapse ?? 0) * 2.2 : 0], ['combo2', dist > 300 ? w2 : 0], ['zig', dist > 300 ? w2 * .8 : 0], ['ice', snow && dist > 120 ? (lv.ice ?? 1.4) : 0]].filter(o => o[0] !== prev && !(seg.kind === 'bridge' && o[0] === 'block2'));
      let w = Math.random() * ops.reduce((a, o) => a + o[1], 0), t = 'log'; for (const o of ops) if ((w -= o[1]) <= 0) { t = o[0]; break; } if (['gap', 'half', 'collapse', 'ice'].includes(t) && busy(s, s + 16)) t = 'log'; prev = t; if (t === 'moto') { s += 8; if (s >= end) break; } let len = 1; const l = Math.random() * 3 | 0;
      if (t === 'log') { jumpable(s); if (chance(.7)) arc(s, l, v * .3); }
      else if (t === 'beam') { slider(s); if (chance(.7)) for (let i = -3; i <= 3; i++) coin(s + i * 1.4, X(l), .55); }
      else if (t === 'gap') { const g = v > 19 ? 6 : 4, a = even(s); pit(a, a + g, 7); if (chance(.75)) arc(a + g / 2, l, g * .95); len = g; }
      else if (t === 'block1') { block(s, l); const o = (l + 1 + (Math.random() * 2 | 0)) % 3; line(s - 5, s + 5, o); }
      else if (t === 'block2') { for (let q = 0; q < 3; q++) if (q !== l) block(s + R(-.4, .4), q); line(s - 5, s + 5, l); }
      else if (t === 'half') { const a = even(s), g = even(R(6, 10)), side = pick([1, 2]); const lanes = side === 1 ? pick([3, 1]) : pick([6, 4]); pit(a, a + g, lanes); const fr = [0, 1, 2].filter(q => !(lanes & (1 << q))); line(a - 3, a + g + 1, side === 1 ? fr[fr.length - 1] : fr[0]); len = g;
        if (raft) for (let q = 0; q < 3; q++) if (lanes & (1 << q)) for (let z = a + 1.3, n = Math.max(1, Math.round((g - .2) / 2.6)), st = (g - .2) / n, k = 0; k < n; k++, z += st) { const m = own(new THREE.Mesh(WHIRL_GEO, WHIRL)); m.castShadow = m.receiveShadow = false; m.renderOrder = 1; m.rotation.x = -Math.PI / 2; m.position.set(X(q), PY(z) + .03, -(a + .1 + st * (k + .5))); seg.g.add(m); seg.dyn.push({ k: 'spin', m, s: z }); } }
      else if (t === 'fire') { const n = chance(.5) ? 2 : 1; for (let q = 0; q < 3; q++) if (n === 2 ? q !== l : q === l) { kit('vent', 0, X(q), 0, s); O.push({ t: 'fire', a: s - .4, b: s + .4, x0: X(q) - .85, x1: X(q) + .85, y0: 0, y1: 1.05 }); } if (n === 2) line(s - 4, s + 4, l); }
      else if (t === 'combo') { const d = Math.max(10, v * .95); if (chance(.5)) { jumpable(s); slider(s + d); } else { slider(s); jumpable(s + d); } len = d; }
      else if (t === 'mover') { const r = Math.random(), sp = r < .35 && dist > 1200 ? [0, 2] : r < .67 ? [0, 1] : [1, 2], m = alley ? mk('xebm') : raft ? mk('tang') : mk('blocker'); if (alley) m.rotation.y = Math.PI / 2; if (!alley && !raft) m.scale.setScalar(1.12); m.position.set(X(sp[0]), PY(s), -s); seg.g.add(m); foam(0, s, 3.1, 3.1, m); const o = { t: 'block', a: s - .6, b: s + .6, x0: X(sp[0]) - .82, x1: X(sp[1]) + .82, y0: 0, y1: 2.6 }; O.push(o); seg.dyn.push({ k: 'mover', o, m, c: (X(sp[0]) + X(sp[1])) / 2, h: (X(sp[1]) - X(sp[0])) / 2, w: R(1.7, 2.5) * (lv.mspd ?? 1), ph: R(0, 6) }); if (sp[1] - sp[0] === 1) line(s - 5, s + 5, sp[0] === 0 ? 2 : 0); len = 2; }
      else if (t === 'topple') { const side = pick([-1, 1]), grp = new THREE.Group(), m = md === 'run' ? mk('log') : mk('gocsuoi'); grp.position.set(side * 3.75, PY(s), -s); m.position.x = -side * 3.75; grp.add(m); grp.rotation.z = -side * Math.PI / 2; seg.g.add(grp); O.push({ t: 'log', a: s - .4, b: s + .4, x0: -HW, x1: HW, y0: 99, y1: 99 }); seg.dyn.push({ k: 'topple', o: O[O.length - 1], m: grp, side, st: 0 }); arc(s, l, v * .3); }
      else if (t === 'drop') { const q = l; let m, land = 1, top = 2.2; if (alley) { m = mk('chau'); m.scale.setScalar(1.4); land = 0; top = 1.6; } else if (snow) { m = mk('cautuyet'); m.scale.setScalar(.75); land = 0; top = 1.65; } else { m = mk('rock'); m.scale.setScalar(1.1); m.traverse(c => { if (c.isMesh) c.material = dropMat; }); }
        const py = PY(s); m.position.set(X(q), py + 13, -s); m.visible = false; seg.g.add(m); const sh = own(new THREE.Mesh(new THREE.CircleGeometry(1.1, 20), new THREE.MeshBasicMaterial({ color: 0x1a0402, transparent: true, opacity: .4, depthWrite: false }))); sh.userData.ownMat = 1; sh.castShadow = false; sh.rotation.x = -Math.PI / 2; sh.position.set(X(q), py + .05, -s); sh.visible = false; seg.g.add(sh);
        O.push({ t: 'block', a: s - .75, b: s + .75, x0: X(q) - .9, x1: X(q) + .9, y0: 99, y1: 99 }); seg.dyn.push({ k: 'drop', o: O[O.length - 1], m, sh, x: X(q), st: 0, py, land, top }); line(s - 5, s + 5, (q + 1 + (Math.random() * 2 | 0)) % 3); }
      else if (t === 'moto') { const q = l, grp = new THREE.Group(), bike = mk('xe'), man = mk('nguoi'); const bm = bike.children[0]; if (bm) { bm.material = bm.material.clone(); bm.material.color.setHSL(Math.random(), .6, .55); bm.userData.own = 0; } grp.add(bike, man); grp.rotation.y = Math.PI; grp.position.set(X(q), PY(s), -s); seg.g.add(grp);
        const o = { t: 'block', a: s - .95, b: s + .95, x0: X(q) - .6, x1: X(q) + .6, y0: 0, y1: 2 }; O.push(o); seg.dyn.push({ k: 'moto', o, m: grp, s, x: X(q), v: 9 + (lv.b2 ?? 0), st: 0 }); line(s - 8, s + 4, (q + 1 + (Math.random() * 2 | 0)) % 3); len = 2; }
      else if (t === 'roll') { const side = pick([-1, 1]), grp = new THREE.Group(), m = mk('cautuyet'); m.position.y = -1.1; grp.add(m); grp.position.set(side * 7, PY(s) + 1.1, -s); seg.g.add(grp); const o = { t: 'block', a: s - 1, b: s + 1, x0: 99, x1: 99, y0: 0, y1: 2.2 }; O.push(o); seg.dyn.push({ k: 'roll', o, m: grp, x: side * 7, side, st: 0 }); arc(s, l, v * .35); len = 2; }
      else if (t === 'crush') { const th = alley ? 2.9 : snow ? 1.6 : 1.5, py = PY(s), fr = own(new THREE.Mesh(dg('frame'), VC)), sl = own(new THREE.Mesh(dg('slab'), alley ? VC : snow ? VC : VC)); fr.userData.own = 0; sl.userData.own = 0; fr.position.set(0, py, -s); sl.position.set(0, py + 3.3 + th / 2, -s); seg.g.add(fr, sl);
        const o = { t: 'block', a: s - .5, b: s + .5, x0: -HW - .2, x1: HW + .2, y0: 3.3, y1: 3.3 + th }; O.push(o); seg.dyn.push({ k: 'crush', o, m: sl, py, th, per: 2.1 / (lv.mspd ?? 1), ph: Math.random() }); for (let i = -3; i <= 3; i++) coin(s + i * 1.4, X(1), .55); len = 2; }
      else if (t === 'collapse') { const g = 4, a = even(s), ps = pit(a, a + g, 7, 1); for (const p of ps) p.off = 1; const tiles = []; for (let r = 0; r < g / 2; r++) for (let q = 0; q < 3; q++) { const m = own(new THREE.Mesh(dg('tile'), VC)); m.userData.own = 0; m.position.set(X(q), PY(a + 1 + r * 2), -(a + 1 + r * 2)); m.userData.y0 = m.position.y; m.userData.dl = r * .07 + Math.random() * .05; m.userData.rx = R(-3, 3); m.userData.rz = R(-3, 3); seg.g.add(m); tiles.push(m); }
        seg.dyn.push({ k: 'collapse', o: { a, b: a + g }, pits: ps, tiles, st: 0 }); arc(a + g / 2, l, g * 1.2); len = g; }
      else if (t === 'combo2') { const d = Math.max(10, v * .8); for (let q = 0; q < 3; q++) if (q !== l) block(s, q); slider(s + d); jumpable(s + 2 * d); line(s - 5, s + 2 * d + 2, l); len = 2 * d; }
      else if (t === 'zig') { const d = Math.max(10, v * .85), f2 = l === 1 ? pick([0, 2]) : 1; for (let q = 0; q < 3; q++) if (q !== l) block(s, q); for (let q = 0; q < 3; q++) if (q !== f2) block(s + d, q); line(s - 5, s + 1, l); line(s + 3, s + d + 3, f2); len = d; }
      else if (t === 'ice') { const a = s, n = 14; seg.ice.push({ a, b: a + n }); const m = own(new THREE.Mesh(new THREE.PlaneGeometry(3 * LANE + .4, n), ICE)); m.castShadow = false; m.rotation.x = -Math.PI / 2; m.position.set(0, PY(a + n / 2) + .04, -(a + n / 2)); seg.g.add(m); for (let q = 0; q < 3; q++) if (q !== l) block(a + n - 2.5, q); line(a - 4, a + n - 3, l); len = n; }
      else { const b = Math.min(s + 11, end); line(s, b, l); len = 9; }
      const at = seg.dist + s;
      if (at > this.nPow) { this.nPow = at + R(260, 380); seg.items.push({ t: pick(['magnet', 'shield', 'x2', 'boost']), s: s + len + v * react * .5, x: X(Math.random() * 3 | 0), y: 1.05 }); }
      else if (at > this.nGem) { this.nGem = at + R(300, 520); seg.items.push({ t: 'gem', s: s + len + v * react * .5, x: X(Math.random() * 3 | 0), y: 1.1 }); }
      // khoảng trống tối thiểu ~1 giây chạy (mật độ vòng sau không ép thấp hơn), xe máy lao ngược chiều cần thêm quãng
      s += len + Math.max(v * 1.1 + 3, (v * react * R(1.05, 1.35) + 3) / D) + (t === 'moto' ? 10 : 0);
    }
    // trên mái tôn: xu ở làn giữa, máy lạnh chắn ở hai làn bên, xu vòng qua khe hở
    if (seg.roof) { const r = seg.roof, inGap = (q, m = 1) => r.gaps.some(gp => q > gp - m && q < gp + r.gw + m);
      for (let q = r.a + 2; q < r.b - 2; q += 1.6) if (!inGap(q)) coin(q, 0, r.H + .85); for (const gp of r.gaps) arc(gp + r.gw / 2, 1, r.gw * 1.5, r.H);
      for (let q = r.a + 6; q < r.b - 4; q += R(8, 13)) { if (inGap(q, 3)) continue; const ln = pick([0, 2]); put('maylanh', 0, X(ln), r.H, q, 0, 1.7); O.push({ t: 'block', a: q - .5, b: q + .5, x0: X(ln) - .85, x1: X(ln) + .85, y0: r.H, y1: r.H + 1.1 }); } }
    seg.coins = seg.coins.filter(c => c.s < L - HW - 1 && !O.some(o => (o.t === 'block' || o.t === 'fire') && o.y0 < 2 && Math.abs(c.s - (o.a + o.b) / 2) < 1.4 && c.x > o.x0 - .2 && c.x < o.x1 + .2 && c.y < 1.6) && !O.some(o => o.t === 'pit' && c.y < 1 && c.s > o.a && c.s < o.b && c.x > o.x0 && c.x < o.x1));
  }
}
