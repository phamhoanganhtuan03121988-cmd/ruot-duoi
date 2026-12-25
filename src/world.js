// Sinh đường chạy vô tận: từng đoạn thẳng nối nhau bằng khúc cua
import * as THREE from 'three';
import { M, rnd, fireMat, mistTex, glowTex } from './materials.js';
import { G, LANE, HW, ROW } from './props.js';
import { PARTS, MAT } from './codo.js';

const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _e = new THREE.Euler(), _p = new THREE.Vector3(), _s = new THREE.Vector3(), _c = new THREE.Color();
const R = (a, b) => a + Math.random() * (b - a), pick = (a) => a[Math.random() * a.length | 0], chance = (p) => Math.random() < p;
export const WATER_Y = -7;

const MATS = {
  pave: 'clay', way: 'slab', plank: 'cane', rubble: 'clay', wallLo: 'stone', wallBr: 'stone', wallHi: 'stone', base: 'stone', pillar: 'stone', arch: 'stone', face: 'stone', tower: 'stone', lantern: 'stone',
  rpost: 'wood', rope: 'wood', bbeam: 'wood', log: 'bark', beam: 'stone', blocker: 'stone', vent: 'stone', treeB: 'bark', treeL: 'leaf', palmB: 'bark', palmF: 'frond', fern: 'frond', grass: 'grass', vine: 'vine', rock: 'stone', karst: 'stone',
};
const TINT = new Set(['treeL', 'palmF', 'fern', 'grass', 'vine', 'bamL', 'phuL', 'lotus']);
const matOf = (n) => MAT[n] || MATS[n];
const NOSHADOW = new Set(['pave', 'way', 'lotus', 'hall_bond', 'pagoda_bond', 'base', 'karst', 'grass', 'rubble', 'vent', 'rock', 'bbeam', 'tower']);
const mistMat = new THREE.SpriteMaterial({ map: mistTex, transparent: true, depthWrite: false, opacity: .5, fog: false });
const haloMat = new THREE.SpriteMaterial({ map: glowTex, color: new THREE.Color(1.5, .55, .15), transparent: true, depthWrite: false, opacity: .4, blending: THREE.AdditiveBlending, fog: false });
const lampMat = haloMat.clone(); lampMat.color.setRGB(1.5, .42, .12);
export { mistMat, haloMat, lampMat };

export class Segment {
  constructor(o) { Object.assign(this, { obs: [], coins: [], items: [], exits: {}, built: false }, o); this.f = new THREE.Vector3(-Math.sin(this.th), 0, -Math.cos(this.th)); this.r = new THREE.Vector3(Math.cos(this.th), 0, -Math.sin(this.th)); }
  world(s, x, y, out) { return out.set(this.o.x + this.f.x * s + this.r.x * x, y, this.o.z + this.f.z * s + this.r.z * x); }
}

// một bản của mỗi loại vật liệu để biên dịch shader trước khi vào game
export function warmup(scene) {
  const g = new THREE.Group(), seen = new Set(); const add = (geo, mat, col) => { const im = new THREE.InstancedMesh(geo, mat, 1); im.setMatrixAt(0, _m.makeTranslation(0, -30, 0)); if (col) im.setColorAt(0, _c.set(0xffffff)); im.receiveShadow = true; im.castShadow = true; g.add(im); };
  for (const n of [...Object.keys(MATS), ...Object.keys(MAT)]) { if (!G[n]) continue; const m = matOf(n), c = TINT.has(n); if (!seen.has(m)) { seen.add(m); add(G[n][0], M[m], c); } }
  add(G.flame[0], fireMat); add(G.coin[0], M.gold); scene.add(g); return g;
}

export class World {
  constructor(scene) { this.scene = scene; this.queue = []; this.segs = new Set(); this.itemProto = null; }
  reset() { for (const s of [...this.segs]) this.dispose(s); this.queue.length = 0; this.nGem = 260; this.nPow = 180; this.lastTurns = []; const s = this.make(null, null); this.fillAll(s); return s; }
  make(parent, side) { // side 'L'|'R'
    let th = 0, o = new THREE.Vector3(), dist = 0, turns = [];
    if (parent) { th = parent.th + (side === 'L' ? Math.PI / 2 : -Math.PI / 2); o = parent.world(parent.L, 0, 0, new THREE.Vector3()); dist = parent.dist + parent.L; turns = parent.turns.concat(side); }
    const L = parent ? Math.round(R(66, 104 + Math.min(40, dist * .012)) / 4) * 4 : 92;
    // không cho 3 cua cùng chiều liên tiếp (đường sẽ tự cắt)
    const l2 = turns.slice(-2), noL = l2[0] === 'L' && l2[1] === 'L', noR = l2[0] === 'R' && l2[1] === 'R';
    let ex = noL ? 'R' : noR ? 'L' : (!parent || parent.exit === 'T' || l2[0] === l2[1] || !chance(.24)) ? pick(['L', 'R']) : 'T';
    const last = turns[turns.length - 1]; if (ex === 'T' && l2.length < 2) ex = pick(['L', 'R']); if (noL && last === 'L') ex = 'R'; if (noR && last === 'R') ex = 'L';
    const kind = !parent ? 'temple' : pick(['causeway', 'causeway', 'temple', 'bridge'].filter(k => k !== parent.kind || k === 'causeway'));
    return new Segment({ th, o, L, dist, turns, exit: ex, side, kind, parent });
  }
  canTurn(seg, side) { return seg.exit === 'T' || seg.exit === side; }
  ensure(seg, depth) { if (!seg.built && !this.queue.includes(seg)) this.queue.push(seg); if (depth <= 0) return; for (const s of ['L', 'R']) if (this.canTurn(seg, s)) { seg.exits[s] ??= this.make(seg, s); this.ensure(seg.exits[s], depth - 1); } }
  fillAll(seg) { this.ensure(seg, 2); while (this.queue.length) this.build(this.queue.shift()); }
  tick() { if (this.queue.length) this.build(this.queue.shift()); }
  prune(cur, prev) { const keep = new Set([prev]); const w = (s) => { keep.add(s); for (const k in s.exits) if (s.exits[k]) w(s.exits[k]); }; w(cur); for (const s of [...this.segs]) if (!keep.has(s)) this.dispose(s); this.queue = this.queue.filter(s => keep.has(s)); }
  dispose(s) { s.g?.traverse(o => { if (o.isInstancedMesh) o.dispose(); }); if (s.g) this.scene.remove(s.g); this.segs.delete(s); s.built = false; s.dead = true; }

  build(seg) {
    if (seg.built || seg.dead) return; seg.built = true; this.segs.add(seg); const g = seg.g = new THREE.Group(); g.position.copy(seg.o); g.rotation.y = seg.th; this.scene.add(g);
    const inst = new Map();
    const put = (n, v, x, y, s, ry = 0, sc = 1, col = null, rx = 0, rz = 0) => { const k = n + '|' + v; let a = inst.get(k); if (!a) inst.set(k, a = []); _e.set(rx, ry, rz, 'YXZ'); a.push({ m: new THREE.Matrix4().compose(_p.set(x, y, -s), _q.setFromEuler(_e), Array.isArray(sc) ? _s.set(...sc) : _s.set(sc, sc, sc)), c: col }); };
    const kit = (n, v, ...a) => { for (const k of PARTS[n]) if (G[k][v]) put(k, v, ...a); };
    const any = (n, ...a) => PARTS[n] ? kit(n, Math.random() * Math.max(...PARTS[n].map(k => G[k].length)) | 0, ...a) : put(n, Math.random() * G[n].length | 0, ...a);
    const glows = [];
    const L = seg.L, kind = seg.kind, first = !seg.parent, s0 = first ? -14 : HW + .35, s1 = L - HW - .35, v = 11 + Math.min(14, seg.dist * .0052);
    const torches = [], pits = [];
    this.obstacles(seg, v, pits, put, torches, kit);
    const isPit = (s, l) => pits.some(p => s > p.a && s < p.b && (p.lanes & (1 << l)));
    // --- mặt đường ---
    const grid0 = Math.ceil(s0 / ROW) * ROW;
    for (let s = grid0 + 1; s < s1 + .5; s += ROW) for (let l = 0; l < 3; l++) { if (isPit(s, l)) continue; const x = (l - 1) * LANE; any(kind === 'bridge' ? 'plank' : l === 1 ? 'way' : 'pave', x, 0, s, chance(.5) ? Math.PI : 0); if (kind !== 'bridge' && (isPit(s + ROW, l) || isPit(s - ROW, l))) any('rubble', x, 0, s + (isPit(s + ROW, l) ? 1.05 : -1.05), isPit(s + ROW, l) ? 0 : Math.PI); }
    const corner = (cs) => { for (let i = 0; i < 4; i++) for (let l = 0; l < 3; l++) any(l === 1 ? 'way' : 'pave', (l - 1) * LANE, 0, cs - 3 + i * 2, chance(.5) ? Math.PI : 0); for (const q of [-1.7, 1.7]) any('base', 0, 0, cs + q); };
    corner(L);
    const full = (s) => pits.some(p => p.lanes === 7 && s > p.a - .5 && s < p.b + .5);
    if (kind === 'bridge') { for (let s = grid0; s < s1; s += 4) { kit('bbeam', 0, 0, 0, s + 2); for (const x of [-1, 1]) { kit('rpost', 0, x * 3.2, 0, s, 0); kit('rope', 0, x * 3.2, 0, s); } } }
    else {
      for (let s = grid0 + 2; s < s1 + 2; s += 4) if (!full(s)) any('base', 0, 0, s); else if (!full(s - 1.6) || !full(s + 1.6)) any('base', 0, 0, full(s - 1.6) ? s + 1.2 : s - 1.2);
      const hi = kind === 'temple';
      for (let s = grid0 + 1; s < s1; s += 2) for (const x of [-1, 1]) { if (full(s)) continue; const t = Math.random(); if (hi && !first) { if (t < .9) any('wallHi', x * 3.62, 0, s); else any('wallBr', x * 3.6, 0, s); } else if (t < .86) any('wallLo', x * 3.5, 0, s); else any('wallBr', x * 3.5, 0, s); }
      if (hi) { for (let s = first ? 26 : 16; s < s1 - 8; s += R(20, 30)) if (!full(s) && !seg.obs.some(o => o.t === 'beam' && Math.abs((o.a + o.b) / 2 - s) < 5)) { if (chance(.62)) { kit('gate', 0, 0, 0, s); for (const x of [-1, 1]) glows.push([x * 2.65, 4.95, s, 2.6]); } else { kit('pai', 0, 0, 0, s); for (const x of [-1, 1]) glows.push([x * 2.4, 4.8, s, 2.5]); } } }
      else for (let s = 10; s < s1 - 6; s += R(9, 16)) for (const x of [-1, 1]) if (!full(s) && chance(.55)) { const p = Math.random(); if (p < .3) kit('pillar', Math.random() * 3 | 0, x * 4.35, -.05, s); else if (p < .78) { kit('post', 0, x * 3.95, 0, s, x > 0 ? 0 : Math.PI); glows.push([x * 2.95, 3.0, s, 2.4]); } else { put('lantern', 0, x * 3.6, .9, s); torches.push([x * 3.6, 2.15, s, .55]); } }
    }
    if (kind === 'causeway') for (let s = R(20, 30); s < s1 - 10; s += R(24, 36)) if (!full(s) && !seg.obs.some(o => o.t === 'beam' && Math.abs((o.a + o.b) / 2 - s) < 4)) { kit('string', 0, 0, 0, s); for (const x of [-1.4, 1.4]) glows.push([x, 5.0, s, 1.8]); }
    for (const x of [-1, 1]) { put('lantern', 0, x * 3.55, 0, L - HW - .8); torches.push([x * 3.55, 1.24, L - HW - .8, .7]); }
    // --- tường & tượng ở khúc cua ---
    kit('screen', 0, 0, -.1, L + HW + 2.4, 0, 1); for (const x of [-1, 1]) { kit('pillar', 0, x * 6.6, 0, L + HW + 1.4, 0, 1.15); if (!this.canTurn(seg, x < 0 ? 'L' : 'R')) for (let i = 0; i < 3; i++) any('wallHi', x * 3.62, 0, L - 2 + i * 2); torches.push([x * 5.2, .2, L + HW + .9, 1.5]); }
    // --- cây cỏ sát đường ---
    const gcol = () => _c.setHSL(R(.17, .29), R(.35, .6), R(.5, .78)).clone();
    if (kind !== 'bridge') for (let s = grid0; s < s1; s += .8) for (const x of [-1, 1]) { if (full(s)) continue; if (chance(.10)) any('grass', x * R(2.85, 3.3), -.04, s, R(0, 6), R(.4, .95), gcol()); if (chance(.12)) any('fern', x * R(3.9, 4.3), -.3, s, R(0, 6), R(.7, 1.25), gcol()); if (chance(.05)) any('vine', x * 4.02, R(-.1, .3), s, x * Math.PI / 2, R(.7, 1.4), gcol()); }
    // --- rừng hai bên ---
    const ok = (x, s, r) => !((s < 13 + r && seg.parent) || s > L - 13 - r) || (s > L && Math.abs(x) < 0);
    const tcol = () => _c.setHSL(R(.13, .30), R(.3, .55), R(.52, .8)).clone();
    const tr = (x, s, sc) => { const i = Math.random() * 3 | 0, a = R(0, 6), col = tcol(); put('treeB', i, x, WATER_Y, s, a, sc); put('treeL', i, x, WATER_Y, s, a, sc, col); };
    const ph = (x, s, sc) => { const i = Math.random() * 3 | 0, a = R(0, 6); put('treeB', i, x, WATER_Y, s, a, sc); put('phuL', i, x, WATER_Y, s, a, sc, _c.setHSL(R(.04, .12), .25, R(.8, .95)).clone()); };
    const ba = (x, s, sc) => { const i = Math.random() * 2 | 0, a = R(0, 6); put('cane', i, x, WATER_Y, s, a, sc); put('bamL', i, x, WATER_Y, s, a, sc, _c.setHSL(R(.17, .24), R(.25, .5), R(.72, .92)).clone()); };
    const lo = (x, s) => put('lotus', Math.random() * 3 | 0, x, WATER_Y + .05, s, R(0, 6), R(1.0, 1.7), _c.setHSL(0, 0, R(.85, 1)).clone());
    const pa = (x, s, sc) => { const i = Math.random() * 2 | 0, a = R(0, 6), col = tcol(); put('palmB', i, x, WATER_Y, s, a, sc); put('palmF', i, x, WATER_Y, s, a, sc, col); };
    for (const x of [-1, 1]) {
      for (let s = first ? -20 : 8; s < L - 8; s += R(6, 10)) { const d = R(9.5, 14); if (!ok(x, s, 0)) continue; { const q = Math.random(); if (q < .36) ba(x * R(8, 11), s, R(1, 1.35)); else if (q < .58) ph(x * d, s, R(.95, 1.3)); else if (q < .76) pa(x * R(8, 11), s, R(.95, 1.35)); else if (q < .86) tr(x * d, s, R(.95, 1.3)); } for (let i = 0; i < 3; i++) lo(x * R(5.5, 13), s + R(-4, 4)); if (chance(.5)) any('rock', x * R(6.2, 9), WATER_Y + R(-.3, .5), s + R(-3, 3), R(0, 6), R(.8, 2.2)); any('fern', x * R(6.5, 9), WATER_Y + R(.2, .7), s + R(-2, 2), R(0, 6), R(1.3, 2.4), gcol()); }
      for (let s = first ? -14 : 14; s < L - 14; s += R(10, 16)) { const q = Math.random(); (q < .45 ? tr : q < .7 ? ph : ba)(x * R(18, 27), s, R(1.2, 1.8)); }
      if (chance(.6) && L > 70) chance(.5) ? kit('pagoda', 0, x * R(24, 28), WATER_Y - .3, R(28, L - 28), 0, R(1.0, 1.25)) : kit('hall', 0, x * R(23, 26), WATER_Y - .3, R(28, L - 28), Math.PI / 2, R(.85, 1)); else any('karst', x * R(27, 33), 0, R(26, L - 26), R(0, 6), R(.7, .95));
    }
    if (seg.exit !== 'T') for (let i = 0; i < 4; i++) { const x = (seg.exit === 'L' ? 1 : -1) * R(8, 22), s = L + R(-6, 16); (i & 1 ? ba : ph)(x, s, R(1.1, 1.5)); }
    for (let i = 0; i < 5; i++) pick([tr, ba, ph])(R(-24, 24), L + R(15, 28), R(1.1, 1.7)); any('karst', R(-14, 14), 0, L + R(36, 44), R(0, 6), 1.05);
    if (first) { kit('house', 0, 0, -.1, -19, Math.PI, 1); for (const x of [-1, 1]) glows.push([x * 3.3, 4.55, -16.1, 4]); kit('pagoda', 0, -21, WATER_Y, -20, 0, 1.15); kit('pagoda', 0, 24, WATER_Y, -24, 0, 1.0); }
    // --- xuất InstancedMesh ---
    for (const [k, a] of inst) {
      const [n, vi] = k.split('|'), im = new THREE.InstancedMesh(G[n][vi], M[matOf(n)], a.length); const red = TINT.has(n);
      a.forEach((e, i) => { im.setMatrixAt(i, e.m); if (red) im.setColorAt(i, e.c || _c.set(0xb8c890)); }); im.castShadow = !NOSHADOW.has(n) && !/^(base|hall|pagoda|bbeam)/.test(n); im.receiveShadow = true; im.matrixAutoUpdate = false; g.add(im);
    }
    if (torches.length) { const im = new THREE.InstancedMesh(G.torch[0], fireMat, torches.length); torches.forEach((t, i) => { im.setMatrixAt(i, _m.compose(_p.set(t[0], t[1], -t[2]), _q.identity(), _s.setScalar(t[3]))); const h = new THREE.Sprite(haloMat); h.position.set(t[0], t[1] + t[3] * .4, -t[2]); h.scale.setScalar(t[3] * 3.4); g.add(h); }); g.add(im); }
    for (const [x, y, s, z] of glows) { const h = new THREE.Sprite(lampMat); h.position.set(x, y, -s); h.scale.setScalar(z); g.add(h); }
    const fl = seg.obs.filter(o => o.t === 'fire'); if (fl.length) { const im = new THREE.InstancedMesh(G.flame[0], fireMat, fl.length); fl.forEach((o, i) => { im.setMatrixAt(i, _m.compose(_p.set((o.x0 + o.x1) / 2, .2, -(o.a + o.b) / 2), _q.identity(), _s.set(1.35, 1, 1.35))); const h = new THREE.Sprite(haloMat); h.position.set((o.x0 + o.x1) / 2, .9, -(o.a + o.b) / 2); h.scale.setScalar(4.5); g.add(h); }); g.add(im); }
    for (let s = 8; s < L; s += 13) for (const x of [-1, 1]) { const m = new THREE.Sprite(mistMat); m.position.set(x * R(9, 19), WATER_Y + R(1.2, 3), -s); m.scale.set(R(20, 30), R(6, 9), 1); g.add(m); }
    if (seg.coins.length) { const im = seg.coinMesh = new THREE.InstancedMesh(G.coin[0], M.gold, seg.coins.length); seg.coins.forEach((q, i) => { q.i = i; im.setMatrixAt(i, _m.makeTranslation(q.x, q.y, -q.s)); }); im.frustumCulled = false; im.castShadow = true; g.add(im); }
    for (const it of seg.items) { const o = this.itemProto(it.t); o.position.set(it.x, it.y, -it.s); g.add(o); it.obj = o; }
    g.updateMatrixWorld(true);
  }

  obstacles(seg, v, pits, put, torches, kit) {
    const L = seg.L, first = !seg.parent, dist = seg.dist, O = seg.obs, X = (l) => (l - 1) * LANE, even = (s) => Math.round(s / ROW) * ROW;
    const coin = (s, x, y = .85) => seg.coins.push({ s, x, y });
    const line = (a, b, l) => { for (let s = a; s <= b; s += 1.55) coin(s, X(l)); };
    const arc = (c, l, w) => { for (let i = -3; i <= 3; i++) coin(c + i * w / 3.4, X(l), .85 + 1.35 * (1 - (i / 3.6) ** 2)); };
    const end = L - HW - 11 - v * .28, react = Math.max(.82, 1.28 - dist * .00012); let s = first ? 30 : HW + 9 + v * .25, prev = '';
    if (first) line(12, 24, 1);
    while (s < end) {
      const ops = [['log', 3], ['gap', dist > 60 ? 2.6 : 0], ['beam', first ? 1.4 : 2.6], ['block1', 2.4], ['block2', dist > 250 ? 1.8 : .3], ['half', dist > 160 ? 1.8 : 0], ['fire', dist > 120 && seg.kind !== 'bridge' ? 2.2 : 0], ['coins', 1.3], ['combo', dist > 700 ? 1.6 : 0]].filter(o => o[0] !== prev && !(seg.kind === 'bridge' && o[0] === 'block2'));
      let w = Math.random() * ops.reduce((a, o) => a + o[1], 0), t = 'log'; for (const o of ops) if ((w -= o[1]) <= 0) { t = o[0]; break; } prev = t; let len = 1; const l = Math.random() * 3 | 0;
      const jumpable = (tp, at) => { kit('log', 0, 0, 0, at, 0, 1); O.push({ t: 'log', a: at - .4, b: at + .4, x0: -HW, x1: HW, y0: 0, y1: .72 }); };
      const slider = (at) => { kit('beam', 0, 0, 0, at); O.push({ t: 'beam', a: at - .4, b: at + .4, x0: -HW, x1: HW, y0: 1.12, y1: 3 }); };
      const block = (at, q) => { put('blocker', 0, X(q), 0, at, 0, 1.12); O.push({ t: 'block', a: at - .6, b: at + .6, x0: X(q) - .82, x1: X(q) + .82, y0: 0, y1: 2.6 }); };
      const pit = (a, b, lanes) => { pits.push({ a, b, lanes }); for (let q = 0; q < 3; q++) if (lanes & (1 << q)) O.push({ t: 'pit', a, b, x0: X(q) - LANE / 2, x1: X(q) + LANE / 2, full: lanes === 7 }); };
      if (t === 'log') { jumpable(0, s); if (chance(.7)) arc(s, l, v * .3); }
      else if (t === 'beam') { slider(s); if (chance(.7)) for (let i = -3; i <= 3; i++) coin(s + i * 1.4, X(l), .55); }
      else if (t === 'gap') { const g = v > 19 ? 6 : 4, a = even(s); pit(a, a + g, 7); if (chance(.75)) arc(a + g / 2, l, g * .95); len = g; }
      else if (t === 'block1') { block(s, l); const o = (l + 1 + (Math.random() * 2 | 0)) % 3; line(s - 5, s + 5, o); }
      else if (t === 'block2') { for (let q = 0; q < 3; q++) if (q !== l) block(s + R(-.4, .4), q); line(s - 5, s + 5, l); }
      else if (t === 'half') { const a = even(s), g = even(R(6, 10)), side = pick([1, 2]); const lanes = side === 1 ? pick([3, 1]) : pick([6, 4]); pit(a, a + g, lanes); const fr = [0, 1, 2].filter(q => !(lanes & (1 << q))); line(a - 3, a + g + 1, side === 1 ? fr[fr.length - 1] : fr[0]); len = g; }
      else if (t === 'fire') { const n = chance(.5) ? 2 : 1; for (let q = 0; q < 3; q++) if (n === 2 ? q !== l : q === l) { kit('vent', 0, X(q), 0, s); O.push({ t: 'fire', a: s - .4, b: s + .4, x0: X(q) - .85, x1: X(q) + .85, y0: 0, y1: 1.05 }); } if (n === 2) line(s - 4, s + 4, l); }
      else if (t === 'combo') { const d = v * .92; if (chance(.5)) { jumpable(0, s); slider(s + d); } else { slider(s); jumpable(0, s + d); } len = d; }
      else { const b = Math.min(s + 11, end); line(s, b, l); len = 9; }
      const at = seg.dist + s;
      if (at > this.nPow) { this.nPow = at + R(260, 380); seg.items.push({ t: pick(['magnet', 'shield', 'x2', 'boost']), s: s + len + v * react * .5, x: X(Math.random() * 3 | 0), y: 1.05 }); }
      else if (at > this.nGem) { this.nGem = at + R(300, 520); seg.items.push({ t: 'gem', s: s + len + v * react * .5, x: X(Math.random() * 3 | 0), y: 1.1 }); }
      s += len + v * react * R(1, 1.3) + 2.5;
    }
    seg.coins = seg.coins.filter(c => c.s < L - HW - 1 && !O.some(o => (o.t === 'block' || o.t === 'fire') && Math.abs(c.s - (o.a + o.b) / 2) < 1.4 && c.x > o.x0 - .2 && c.x < o.x1 + .2 && c.y < 1.6) && !O.some(o => o.t === 'pit' && c.y < 1 && c.s > o.a && c.s < o.b && c.x > o.x0 && c.x < o.x1));
  }
}
