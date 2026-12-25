import * as THREE from 'three';
import { U, M } from './materials.js';
import { buildProps, G, LANE, HW } from './props.js';
import { Hero, HEROES } from './cast.js';
import { Actor, hasActor } from './actor.js';
import { Beast } from './nghe.js';
import { Env } from './env.js';
import { World, warmup, WATER_Y, mistMat, haloMat, lampMat } from './world.js';
import { Particles, Post } from './fx.js';
import { Audio } from './audio.js';
import { UI } from './ui.js';
import { buildCity } from './codo.js';
import { Title } from './title.js';
import { animateDetails } from './character-detail.js';

const KEY = 'ruot-duoi-v1';
const save = Object.assign({ coins: 0, gems: 3, best: 0, bestDist: 0, runs: 0, hero: 'tun', owned: ['tun'], up: { magnet: 0, shield: 0, x2: 0, boost: 0 }, music: true, sfx: true, q: 'high' }, (() => { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch { return {}; } })());
const persist = () => { try { localStorage.setItem(KEY, JSON.stringify(save)); } catch { /* chế độ riêng tư */ } };

const renderer = new THREE.WebGLRenderer({ canvas: document.getElementById('c'), antialias: false, powerPreference: 'high-performance' });
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap; renderer.toneMapping = THREE.ACESFilmicToneMapping;
const mark = (n) => (window.MK ??= []).push([n, performance.now() | 0]); mark('modules');
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(62, 1, .1, 600);
buildProps(); buildCity(); mark('props');
const env = new Env(scene, renderer), world = new World(scene), fx = new Particles(scene), post = new Post(renderer, scene, cam), audio = new Audio(save), title = new Title(scene);

// ---- vật phẩm ----
const glow = (col, s) => { const m = haloMat.clone(); m.color.set(col).multiplyScalar(1.3); m.opacity = .6; const p = new THREE.Sprite(m); p.scale.setScalar(s); return p; };
const itemMat = (c) => new THREE.MeshStandardMaterial({ color: c, metalness: .5, roughness: .25, emissive: c, emissiveIntensity: .55 });
const ITEM = {
  magnet: { c: 0xff3344, make() { const g = new THREE.Group(); g.add(new THREE.Mesh(new THREE.TorusGeometry(.3, .11, 12, 24, Math.PI), itemMat(0xff2233))); for (const s of [-1, 1]) { const a = new THREE.Mesh(new THREE.CylinderGeometry(.11, .11, .26, 12), itemMat(0xff2233)), b = new THREE.Mesh(new THREE.CylinderGeometry(.112, .112, .14, 12), itemMat(0xf4f4ff)); a.position.set(s * .3, -.13, 0); b.position.set(s * .3, -.32, 0); g.add(a, b); } g.rotation.z = .3; return g; } },
  shield: { c: 0x38b6ff, make() { const s = new THREE.Shape(); s.moveTo(0, .45); s.quadraticCurveTo(.2, .36, .38, .36); s.quadraticCurveTo(.4, -.15, 0, -.45); s.quadraticCurveTo(-.4, -.15, -.38, .36); s.quadraticCurveTo(-.2, .36, 0, .45); const g = new THREE.Group(); g.add(new THREE.Mesh(new THREE.ExtrudeGeometry(s, { depth: .1, bevelSize: .04, bevelThickness: .04, bevelSegments: 2 }), itemMat(0x2090ff))); const o = new THREE.Mesh(new THREE.OctahedronGeometry(.15), itemMat(0xffffff)); o.position.z = .12; g.add(o); return g; } },
  x2: { c: 0xffc020, make() { const s = new THREE.Shape(); for (let i = 0; i < 10; i++) { const r = i % 2 ? .2 : .46, a = i * .6283 + 1.571; s[i ? 'lineTo' : 'moveTo'](Math.cos(a) * r, Math.sin(a) * r); } const g = new THREE.Group(); const m = new THREE.Mesh(new THREE.ExtrudeGeometry(s, { depth: .1, bevelSize: .04, bevelThickness: .05, bevelSegments: 2 }), itemMat(0xffb010)); m.position.z = -.05; g.add(m); return g; } },
  boost: { c: 0x50ff90, make() { const s = new THREE.Shape(); [[.1, .5], [-.28, -.05], [-.03, -.05], [-.12, -.5], [.28, .1], [.03, .1]].forEach((p, i) => s[i ? 'lineTo' : 'moveTo'](...p)); const g = new THREE.Group(); g.add(new THREE.Mesh(new THREE.ExtrudeGeometry(s, { depth: .1, bevelSize: .03, bevelThickness: .03 }), itemMat(0x20ff70))); return g; } },
  gem: { c: 0xff2050, make() { const g = new THREE.Group(); g.add(new THREE.Mesh(G.gem[0], M.gem)); return g; } },
};
const protos = {}; for (const k in ITEM) { const g = new THREE.Group(), i = ITEM[k].make(); i.name = 'i'; i.traverse(o => { o.castShadow = o.isMesh; }); g.add(i, glow(ITEM[k].c, 2.4)); protos[k] = g; }
world.itemProto = (t) => protos[t].clone();
const DUR = (k) => ({ magnet: 9, shield: 12, x2: 11, boost: 4.5 }[k] + save.up[k] * ({ magnet: 3, shield: 4, x2: 3, boost: 1.2 }[k]));

// ---- nhân vật, quái ----
let hero; const heroes = {}, heroG = new THREE.Group(); scene.add(heroG);
const setHero = (id) => { const data = HEROES.find(h => h.id === id) || HEROES[0]; if (!heroes[data.id]) { heroes[data.id] = new (hasActor(data.id) ? Actor : Hero)(data); } if (hero) heroG.remove(hero.root); hero = heroes[data.id]; hero.root.scale.setScalar(1.06); heroG.add(hero.root); };
setHero(save.hero);
const bubble = new THREE.Mesh(new THREE.SphereGeometry(1.15, 32, 20), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { t: U.uTime, a: { value: 0 }, c: { value: new THREE.Color(.2, .7, 1.6) }, n: U.uNoise }, vertexShader: `varying vec3 vN,vV,vP; void main(){ vP=position; vN=normalMatrix*normal; vec4 m=modelViewMatrix*vec4(position,1.); vV=-m.xyz; gl_Position=projectionMatrix*m; }`, fragmentShader: `varying vec3 vN,vV,vP; uniform float t,a; uniform vec3 c; uniform sampler2D n; void main(){ float f=pow(1.-abs(dot(normalize(vN),normalize(vV))),2.6); float k=texture2D(n,vP.xy*.3+t*.12).b; gl_FragColor=vec4(c*(f*1.3+k*.18)*a,1.); }` })); bubble.position.y = .95; heroG.add(bubble);
const beast = new Beast(); scene.add(beast.root);

// ---- trạng thái ----
const S = { mode: 'menu', t: 0, speed: 0, dist: 0, coins: 0, gems: 0, bonus: 0, seg: null, prev: null, s: 0, x: 0, y: 0, vy: 0, lane: 1, slide: 0, buf: null, pw: { magnet: 0, shield: 0, x2: 0, boost: 0 }, gap: 9, chase: 0, inv: 0, dead: null, deadT: 0, revives: 0, yaw: 0, hYaw: 0, shake: 0, combo: 0, comboT: 0, lastStep: 0, lean: 0, trail: [] };
const pos = new THREE.Vector3(), fwd = new THREE.Vector3(0, 0, -1), tmp = new THREE.Vector3(), camP = new THREE.Vector3(), look = new THREE.Vector3();
const damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt));
const angd = (a, b) => { let d = (b - a) % 6.28319; if (d > Math.PI) d -= 6.28319; if (d < -Math.PI) d += 6.28319; return d; };
const PAL_LEN = 850; let palName = '';

function resetRun() {
  const dayStart = save.runs % 4 === 2 ? 3 : 0;
  Object.assign(S, { t: 0, speed: 0, dist: 0, coins: 0, gems: 0, bonus: 0, s: 0, x: 0, y: 0, vy: 0, lane: 1, slide: 0, buf: null, gap: 3.4, chase: 3.2, inv: 0, dead: null, deadT: 0, revives: 0, shake: 0, combo: 0, comboT: 0, lean: 0, yaw: 0, hYaw: 0, trail: [], pal0: dayStart, prev: null });
  S.pw = { magnet: 0, shield: 0, x2: 0, boost: 0 }; S.seg = world.reset(); pos.set(0, 0, 0); fwd.copy(S.seg.f); heroG.visible = true; hero.root.rotation.set(0, 0, 0); env.set(S.pal0); palName = '';
}
function toMenu() { resetRun(); S.mode = 'menu'; S.menuT = 0; audio.mode('menu'); ui.show('menu'); }
function start() { audio.unlock(); resetRun(); S.mode = 'run'; S.speed = 6; save.runs++; persist(); cam.position.set(0, 3.4, 9); audio.mode('run'); audio.play('gong'); setTimeout(() => S.mode === 'run' && audio.play('roar1'), 350); ui.show('hud'); ui.toast('CHẠY ĐI!', 'big'); }
function pause(b) { if (b && S.mode === 'run') { S.mode = 'pause'; audio.hold(true); ui.show('pause'); } else if (!b && S.mode === 'pause') { audio.hold(false); ui.show('hud'); ui.countdown(() => { if (S.mode === 'pause') S.mode = 'run'; }); } }
const score = () => Math.floor(S.dist * 5 + S.bonus);
function gain(n) { S.bonus += n * (S.pw.x2 > 0 ? 2 : 1); }

function die(kind) {
  if (S.dead) return; S.dead = kind; S.deadT = 0; S.mode = 'dying'; S.shake = 1; audio.danger(0); audio.mode('over');
  if (kind === 'hit') { audio.play('hit'); audio.play('smash', 1, .6); S.vy = 4; fx.dust(pos, 26, 5); } else if (kind === 'fall') { audio.play('scream'); } else if (kind === 'fire') { audio.play('boost'); audio.play('scream', 1.1); fx.burst(tmp.copy(pos).setY(1), 40, [2.5, .9, .2], 4, .3, .8, -2); } else if (kind === 'eat') { audio.play('roar2'); audio.play('scream', 1.05); }
  setTimeout(() => kind !== 'eat' && audio.play('roar2'), 700);
}
function finish() {
  S.mode = 'over'; const sc = score(), rec = sc > save.best; save.best = Math.max(sc, save.best); save.bestDist = Math.max(save.bestDist, Math.floor(S.dist)); save.coins += S.coins; save.gems += S.gems; S.banked = true; persist();
  ui.over({ sc, rec, dist: Math.floor(S.dist), coins: S.coins, gems: S.gems, kind: S.dead, cost: 1 + S.revives * 2 }); S.coinsBanked = S.coins; S.gemsBanked = S.gems;
}
function revive() {
  const cost = 1 + S.revives * 2; if (save.gems < cost || S.mode !== 'over') return; save.gems -= cost; save.coins -= S.coinsBanked; save.gems -= S.gemsBanked; persist(); // hoàn lại phần đã cộng, sẽ cộng khi kết thúc lượt
  if (save.gems < 0) { S.gems += save.gems; save.gems = 0; }
  S.revives++; S.dead = null; S.mode = 'run'; S.y = 0; S.vy = 0; S.slide = 0; S.inv = 3.2; S.gap = 12; S.chase = 0; S.x = THREE.MathUtils.clamp(S.x, -LANE, LANE); S.lane = Math.round(S.x / LANE) + 1; S.s = Math.min(S.s, S.seg.L - 6); hero.root.rotation.set(0, 0, 0); heroG.visible = true; audio.mode('run'); audio.play('power'); ui.show('hud'); ui.toast('HỒI SINH!');
}
function stumble() {
  if (S.inv > 0 || S.pw.boost > 0) return; if (useShield()) return; audio.play('hit', 1.2, .6); audio.play('roar1', .95 + Math.random() * .1); S.shake = .6; fx.dust(pos, 12, 3);
  if (S.chase > 0 && S.t > 4) { S.gap = 1.4; return die('eat'); } hero.feel?.('surprise', .9); S.chase = 6.5; S.speed *= .82; ui.toast('Coi chừng! Nó sát sau lưng!');
}
function useShield() { if (S.pw.shield > 0) { S.pw.shield = 0; S.inv = 1.3; audio.play('break'); fx.burst(tmp.copy(pos).setY(pos.y + 1), 46, [.4, 1.3, 2.6], 6, .22, .7, 2); S.shake = .5; return true; } return false; }

// ---- điều khiển ----
const near = () => S.seg.L - S.s < Math.max(9, S.speed * .72);
function input(k) {
  if (S.mode !== 'run') return;
  if (k === 'L' || k === 'R') {
    if (near() && world.canTurn(S.seg, k)) { S.buf = k; return; }
    const n = S.lane + (k === 'L' ? -1 : 1); if (n < 0 || n > 2) { if (S.pw.boost <= 0 && S.seg.L - S.s > 14 && S.seg.kind !== 'bridge') { audio.play('hit', 1.5, .25, .3); S.shake = .25; } return; } S.lane = n; audio.play('turn', 1.25, .5);
  } else if (k === 'U') { if (S.y <= .05 && S.vy <= 0) { S.vy = 9.9; S.slide = 0; S.y = .06; audio.play('jump', .95 + Math.random() * .1); fx.dust(pos, 5); } else S.jb = .16; }
  else if (k === 'D') { if (S.y > .05) { S.vy = -17; S.sb = 1; } else if (S.slide <= .1) { S.slide = .78; audio.play('slide', .95 + Math.random() * .1); } }
}
const KM = { ArrowLeft: 'L', KeyA: 'L', ArrowRight: 'R', KeyD: 'R', ArrowUp: 'U', KeyW: 'U', Space: 'U', ArrowDown: 'D', KeyS: 'D' };
addEventListener('keydown', (e) => { audio.unlock(); if (KM[e.code]) { if (S.mode === 'run') e.preventDefault(); if (!e.repeat) input(KM[e.code]); } if (e.repeat) return; if (e.code === 'Escape' || e.code === 'KeyP') pause(S.mode === 'run'); if ((e.code === 'Enter' || e.code === 'Space') && !(e.target instanceof HTMLButtonElement)) { if (S.mode === 'menu' && ui.cur === 'menu') start(); else if (S.mode === 'over' && S.deadT > 1.8) start(); } });
let td = null; const cv = document.body;
cv.addEventListener('pointerdown', (e) => { audio.unlock(); if (!e.target.closest('button')) td = { x: e.clientX, y: e.clientY }; });
cv.addEventListener('pointermove', (e) => { if (!td) return; const dx = e.clientX - td.x, dy = e.clientY - td.y; if (Math.hypot(dx, dy) > 28) { input(Math.abs(dx) > Math.abs(dy) ? (dx < 0 ? 'L' : 'R') : (dy < 0 ? 'U' : 'D')); td = null; } });
addEventListener('pointerup', () => { td = null; }); addEventListener('blur', () => pause(true)); document.addEventListener('visibilitychange', () => document.hidden && pause(true));

// ---- rẽ ----
function doTurn(k) {
  const old = S.seg, n = old.exits[k]; if (!n) return; const d = S.s - old.L, x = S.x; S.prev = old; S.seg = n; if (k === 'R') { S.s = x; S.x = -d; } else { S.s = -x; S.x = d; }
  S.lane = THREE.MathUtils.clamp(Math.round(S.x / LANE) + 1, 0, 2); S.buf = null; if (old.parent) { old.parent.exits = {}; old.parent = null; } old.exits = { [k]: n }; world.ensure(n, 2); world.prune(n, old); audio.play('turn'); fx.dust(pos, 9, 3); S.lean = k === 'L' ? .35 : -.35; gain(25);
}

const _im = new THREE.Matrix4();
function collectCoin(c, seg) { c.got = 1; _im.makeScale(0, 0, 0); seg.coinMesh.setMatrixAt(c.i, _im); seg.coinMesh.instanceMatrix.needsUpdate = true; S.coins += S.pw.x2 > 0 ? 2 : 1; gain(10); S.combo = S.comboT > 0 ? Math.min(S.combo + 1, 12) : 0; S.comboT = .7; audio.play('coin', 1 + S.combo * .045, 1, .04); seg.world(c.s, c.x, c.y, tmp); fx.burst(tmp, 6, [2.4, 1.5, .4], 2.4, .13, .4, 3); ui.bump(); }

function runStep(dt) {
  const P = S.pw; S.t += dt; for (const k in P) if (P[k] > 0) { P[k] = Math.max(0, P[k] - dt); if (k === 'boost' && P[k] === 0) S.inv = Math.max(S.inv, 1.6); } S.inv = Math.max(0, S.inv - dt); S.comboT -= dt; S.jb = Math.max(0, (S.jb || 0) - dt);
  const base = 11.5 + 14.5 * (1 - Math.exp(-S.dist / 2600)), tgt = P.boost > 0 ? Math.max(base * 1.75, 27) : base; S.speed = damp(S.speed, tgt, S.speed > tgt ? 3 : 1.6, dt);
  const ds = S.speed * dt; S.s += ds; S.dist += ds; const seg = S.seg, god = P.boost > 0 || S.inv > 0, auto = P.boost > 0 || (S.inv > 0 && S.revives > 0);
  if (auto && seg.L - S.s < 1 && !S.buf) S.buf = seg.exit === 'T' ? (Math.random() < .5 ? 'L' : 'R') : seg.exit;
  if (S.buf && S.s >= seg.L - .35 && S.s < seg.L + HW - .7) { doTurn(S.buf); return; }
  if (S.s > seg.L + HW - .75) { S.s = seg.L + HW - .75; if (useShield()) { doTurn(seg.exit === 'T' ? 'L' : seg.exit); return; } return die('hit'); }
  const tx = (S.lane - 1) * LANE, px = S.x; S.x = damp(S.x, tx, 11 + S.speed * .12, dt); S.lean = damp(S.lean, THREE.MathUtils.clamp((S.x - px) / dt * -.035, -.32, .32), 9, dt);
  // nhảy / rơi
  const pits = seg.obs.filter(o => o.t === 'pit'), over = pits.some(o => S.s > o.a + .25 && S.s < o.b - .25 && S.x > o.x0 + .12 * (o.full ? 0 : 1) - (o.full ? 9 : 0) && S.x < o.x1 - .12 + (o.full ? 9 : 0)) || (seg.obs.length && false);
  if (S.y > 0 || S.vy > 0) { S.vy -= 27 * dt; S.y += S.vy * dt; if (S.y <= 0 && !(over && !god)) { S.y = 0; if (S.vy < -4) { fx.dust(pos, 7, 2); audio.play('step2', .8, 1.6); } S.vy = 0; if (S.sb) { S.sb = 0; S.slide = .72; audio.play('slide'); } else if (S.jb > 0) input('U'); } }
  if (S.y <= 0 && over && !god) { if (P.shield > 0) { useShield(); S.vy = 10.5; S.y = .05; } else return die('fall'); }
  if (P.boost > 0) S.y = damp(S.y, .35 + Math.sin(S.t * 9) * .08, 6, dt), S.vy = 0;
  S.slide = Math.max(0, S.slide - dt);
  // va chạm
  const y0 = S.y, y1 = S.y + (S.slide > 0 ? .75 : 1.7);
  for (const o of seg.obs) { if (o.t === 'pit' || o.done || S.s < o.a - .3 || S.s - ds > o.b + .1) continue; if (S.x + .27 < o.x0 || S.x - .27 > o.x1 || y0 + .12 > o.y1 || y1 - .08 < o.y0) continue;
    if (P.boost > 0) { o.done = 1; if (o.t === 'block') { audio.play('smash', 1.2, .5, .1); fx.dust(pos, 16, 6); S.shake = .4; } continue; } if (S.inv > 0) { continue; }
    o.done = 1; if (useShield()) break; if (o.t === 'log') { stumble(); if (S.mode !== 'run') return; S.vy = 5; S.y = .06; break; }
    if (o.t === 'block' && Math.abs(S.x - tx) > .5 && Math.abs((o.x0 + o.x1) / 2 - S.x) > .55) { stumble(); S.lane = THREE.MathUtils.clamp(Math.round((S.x + Math.sign(S.x - (o.x0 + o.x1) / 2) * 1.1) / LANE) + 1, 0, 2); if (S.mode !== 'run') return; break; }
    return die(o.t === 'fire' ? 'fire' : 'hit'); }
  // nhặt xu & vật phẩm
  for (const sg of [seg, ...(P.magnet > 0 ? [seg.exits.L, seg.exits.R] : [])]) { if (!sg?.coinMesh) continue; const loc = sg === seg; for (const c of sg.coins) { if (c.got || !loc) continue; const dz = c.s - S.s; if (dz > 16 || dz < -2.5) continue; if (P.magnet > 0 || P.boost > 0) { if (dz < 13) c.pull = 1; } if (c.pull) { const k = 1 - Math.exp(-dt * 11); c.s += (S.s + .6 - c.s) * k + ds * .9; c.x += (S.x - c.x) * k; c.y += (S.y + .95 - c.y) * k; _im.makeTranslation(c.x, c.y, -c.s); sg.coinMesh.setMatrixAt(c.i, _im); sg.coinMesh.instanceMatrix.needsUpdate = true; } if (Math.abs(c.s - S.s) < .75 && Math.abs(c.x - S.x) < .85 && Math.abs(c.y - S.y - .75) < 1.05) collectCoin(c, sg); } }
  for (const it of seg.items) { if (it.got || Math.abs(it.s - S.s) > .9 || Math.abs(it.x - S.x) > 1 || S.y > 2) continue; it.got = 1; it.obj.visible = false; seg.world(it.s, it.x, it.y, tmp); const c = new THREE.Color(ITEM[it.t].c); fx.burst(tmp, 34, [c.r * 2.5 + .3, c.g * 2.5 + .3, c.b * 2.5 + .3], 5, .2, .8, 2);
    if (it.t === 'gem') { S.gems++; hero.feel?.('happy', 1.3); gain(100); audio.play('gem'); ui.toast('+1 Ngọc'); } else { P[it.t] = DUR(it.t); gain(50); audio.play(it.t === 'boost' ? 'boost' : 'power'); ui.toast({ magnet: 'Nam châm!', shield: 'Khiên thần!', x2: 'Nhân đôi!', boost: 'Phi nước đại!' }[it.t]); if (it.t === 'boost') { S.slide = 0; S.y = Math.max(S.y, .06); } } }
  // quái
  S.chase = Math.max(0, S.chase - dt); S.gap = damp(S.gap, S.chase > 0 && P.boost <= 0 ? 2.6 : 15, S.chase > 0 ? 3.2 : .55, dt); audio.danger(THREE.MathUtils.clamp((8 - S.gap) / 5, 0, 1));
  if (S.y <= 0 && S.slide <= 0) { const ph = Math.floor(hero.ph / Math.PI); if (ph !== S.lastStep) { S.lastStep = ph; audio.play(ph & 1 ? 'step1' : 'step2', .94 + Math.random() * .12); fx.dust(pos, 2, .9); } } if (S.slide > 0 && S.y <= 0) fx.dust(pos, 1, 2);
  const mk = Math.floor(S.dist / 500); if (mk > (S.mk || 0)) { ui.toast(mk * 500 + ' m', 'big'); audio.play('gem', .85, .5); } S.mk = mk;
}

function step(dt) {
  U.uTime.value += dt; const T = U.uTime.value; world.tick();
  if (S.mode === 'run') runStep(dt);
  const seg = S.seg; let st = 'run';
  if (S.mode === 'menu') { S.menuT = (S.menuT || 0) + dt; st = 'idle'; }
  if (S.mode === 'dying' || S.mode === 'over') {
    S.deadT += dt; st = S.dead === 'fall' ? 'fall' : 'jump';
    if (S.dead === 'fall') { if (S.y > WATER_Y - 2) { S.vy -= 22 * dt; S.y += S.vy * dt; S.s += Math.min(S.speed, 6) * .5 * dt; if (S.y <= WATER_Y && !S.spl) { S.spl = 1; audio.play('splash'); for (let i = 0; i < 60; i++) { const a = Math.random() * 6.28; fx.emit(pos.x, WATER_Y, pos.z, Math.cos(a) * 2.5 * Math.random(), 4 + Math.random() * 5, Math.sin(a) * 2.5 * Math.random(), 1, .4, .55, .7, .75, 0, 12, .5); } } } else heroG.visible = false; }
    else { if (S.deadT < .45 && S.dead === 'hit') S.s -= 5 * dt * (1 - S.deadT); S.vy -= 24 * dt; S.y = Math.max(0, S.y + S.vy * dt); hero.root.rotation.x = damp(hero.root.rotation.x, 1.45, 7, dt); }
    S.gap = damp(S.gap, S.dead === 'fall' ? 4.5 : 1.9, 2.4, dt); S.speed = damp(S.speed, 0, 4, dt); if (S.mode === 'dying' && S.deadT > 1.7) finish();
  } else S.spl = 0;
  if (S.y > .05 && S.mode === 'run') st = 'jump'; else if (S.slide > 0 && S.mode === 'run') st = 'slide';
  if (S.mode === 'run' && S.pw.boost > 0) st = 'run';
  // vị trí thế giới
  seg.world(S.s, S.x, S.y, pos); S.hYaw += angd(S.hYaw, seg.th) * (1 - Math.exp(-dt * 15)); S.yaw += angd(S.yaw, seg.th) * (1 - Math.exp(-dt * 6.8)); fwd.set(-Math.sin(S.yaw), 0, -Math.cos(S.yaw));
  heroG.position.copy(pos); heroG.rotation.set(0, S.hYaw + S.lean * .8, S.lean * .55); hero.mood = { chase: S.mode === 'run' && S.t > 3.5 ? THREE.MathUtils.clamp((8 - S.gap) / 4, 0, 1) : 0, tired: THREE.MathUtils.smoothstep(S.dist, 900, 2200), boost: S.pw.boost > 0, dead: S.dead, deadT: S.deadT }; hero.update(dt, st, S.mode === 'menu' ? 0 : S.speed, T); U.uPlayer.value.copy(pos);
  bubble.material.uniforms.a.value = damp(bubble.material.uniforms.a.value, S.pw.shield > 0 ? (S.pw.shield < 2.5 ? .5 + .5 * Math.sin(T * 14) : 1) : 0, 10, dt); bubble.visible = bubble.material.uniforms.a.value > .02;
  if (S.inv > 0 && S.mode === 'run' && S.pw.boost <= 0) hero.root.visible = Math.sin(T * 32) > -.45; else hero.root.visible = true;
  if (S.pw.boost > 0) for (let i = 0; i < 2; i++) fx.emit(pos.x + (Math.random() - .5) * .7, pos.y + Math.random() * 1.6, pos.z + (Math.random() - .5) * .7, -fwd.x * 3, .4, -fwd.z * 3, .4, .16, .3, 1.5, .6);
  if (S.pw.magnet > 0 && Math.random() < .5) { const a = Math.random() * 6.28; fx.emit(pos.x + Math.cos(a) * 1.4, pos.y + 1 + Math.sin(a) * 1.2, pos.z, -Math.cos(a) * 2 + fwd.x * S.speed, -Math.sin(a) * 2, fwd.z * S.speed, .45, .16, 2, .3, .4); }
  // vệt chạy cho quái bám theo
  const tr = S.trail; if (!tr.length || tr[0].p.distanceToSquared(pos) > .06) { tr.unshift({ p: pos.clone().setY(0), y: S.hYaw }); if (tr.length > 160) tr.pop(); }
  let acc = 0, bi = tr[tr.length - 1]; for (let i = 1; i < tr.length; i++) { acc += tr[i].p.distanceTo(tr[i - 1].p); if (acc >= S.gap) { bi = tr[i]; break; } }
  const bp = beast.root.position; if (S.mode === 'menu') { beast.root.visible = false; } else { beast.root.visible = S.gap < 13; if (acc < S.gap) { tmp.copy(bi.p).addScaledVector(seg.f, -(S.gap - acc)); } else tmp.copy(bi.p); S.side = damp(S.side ?? 1, S.dead === 'eat' ? 0 : S.x > .8 ? -1 : S.x < -.8 ? 1 : (S.side ?? 1) >= 0 ? 1 : -1, 2.5, dt); tmp.x += Math.cos(bi.y) * S.side * 1.75; tmp.z -= Math.sin(bi.y) * S.side * 1.75; if (S.t < .1) bp.copy(tmp); bp.x = damp(bp.x, tmp.x, 22, dt); bp.z = damp(bp.z, tmp.z, 22, dt); beast.root.rotation.y += angd(beast.root.rotation.y, bi.y) * (1 - Math.exp(-dt * 10)); beast.update(dt, S.mode === 'run' ? S.speed : S.gap > 2.2 ? 8 : 0, T, S.chase > 0 || S.dead ? .5 + .5 * Math.sin(T * 6) : 0); if (Math.random() < .25 && S.gap < 9 && S.mode === 'run') fx.dust(bp, 1, 3); }
  animateDetails(hero, beast, T, S.mode === 'run' ? S.speed : 0);
  // camera
  S.shake = Math.max(0, S.shake - dt * 1.6); const sh = S.shake * S.shake * .35;
  if (S.mode === 'menu') { const a = -.55 + Math.sin(S.menuT * .12) * .5, wide = innerWidth > innerHeight * 1.15, c = hero.face ? THREE.MathUtils.smoothstep(Math.sin(S.menuT * .42 - .9), -.1, .75) : 0, R = (wide ? 4.1 : 6.6) * (1 - c * (wide ? .56 : .46)); camP.set(pos.x + Math.sin(a) * -R, 1.35 + c * .20 + Math.sin(S.menuT * .2) * .15, pos.z - Math.cos(a) * R); cam.position.copy(camP); look.set(pos.x, 1.2 + c * .30, pos.z); if (wide) { tmp.set(-Math.cos(a), 0, Math.sin(a)); look.addScaledVector(tmp, -1.15 * (1 - c * .52)); } else look.y = 1.0 + c * .26; cam.lookAt(look); cam.fov = 48; heroG.rotation.y = a * .8 - .15; title.place(cam, cam.position.distanceTo(tmp.set(pos.x, cam.position.y, pos.z)) + .9, wide); }
  else {
    const close = THREE.MathUtils.clamp((7.5 - S.gap) / 4.5, 0, 1), dist = 5.4 + close * 3.4 + (S.pw.boost > 0 ? .9 : 0), hgt = 3.05 + close * 2.0; const lx = S.x * .62; seg.world(S.s, lx, 0, tmp); if (S.dead === 'fall') tmp.y = Math.max(S.y * .4, -2.4);
    camP.copy(tmp).addScaledVector(fwd, -dist); camP.y += hgt + Math.max(0, S.y) * .28; const k = S.camInit === S.seg ? 1 : 1; cam.position.x = damp(cam.position.x, camP.x, 26 * k, dt); cam.position.z = damp(cam.position.z, camP.z, 26 * k, dt); cam.position.y = damp(cam.position.y, camP.y, 9, dt);
    look.copy(cam.position).addScaledVector(fwd, 10); look.y = cam.position.y - 2.25 - close * 1.5 - (S.dead ? 2.2 * Math.min(1, S.deadT) : 0); if (S.dead) { look.lerp(pos, .5); } look.x += (Math.random() - .5) * sh * 6; look.y += (Math.random() - .5) * sh * 6; if (S.dead === 'eat') { const q = THREE.MathUtils.smoothstep(S.deadT, 0, .9), a = 2.45 * q, r = 5.6 - 1.2 * q; cam.position.set(pos.x - Math.sin(S.yaw + a) * -r, 3.2 - 1.9 * q, pos.z + Math.cos(S.yaw + a) * r); look.set(bp.x, 1.5, bp.z).lerp(pos, .4); look.y = 1.25; look.x += (Math.random() - .5) * sh * 3; } cam.lookAt(look); cam.rotateZ(S.lean * -.10); const f = 60 + (S.speed - 11) * .85 + (S.pw.boost > 0 ? 9 : 0); cam.fov = damp(cam.fov, cam.aspect < 1 ? f + 12 : f, 5, dt);
  }
  title.front(hero.root, S.mode === 'menu'); title.mesh.visible = !!title.ready && S.mode === 'menu' && ui.cur === 'menu';
  cam.updateProjectionMatrix();
  // thời gian trong ngày
  const kp = S.pal0 + S.dist / PAL_LEN, nm = env.set(kp); if (nm !== palName) { if (palName && S.mode === 'run') ui.toast(nm); palName = nm; }
  mistMat.color.copy(env.cur.hor).lerp(env.cur.sunFog, .3); mistMat.opacity = .24; M.lamp.emissiveIntensity = .55 + 1.5 * env.cur.night; lampMat.opacity = .10 + .42 * env.cur.night; env.follow(S.mode === 'menu' ? tmp.set(0, 0, 14) : pos, fwd);
  // lá rơi / đom đóm
  if (Math.random() < dt * 26) { const a = (Math.random() - .5) * 18, d = 6 + Math.random() * 26, x = cam.position.x + fwd.x * d - fwd.z * a, z = cam.position.z + fwd.z * d + fwd.x * a; if (Math.random() < env.cur.night) fx.emit(x, Math.random() * 3.5, z, Math.random() - .5, (Math.random() - .3) * .6, Math.random() - .5, 3, .16, 1.1, 1.9, .4); else fx.emit(x, 3 + Math.random() * 5, z, Math.random() - .5, -.7, Math.random() - .5, 4, .12, ...(Math.random() < .7 ? [.95, .22, .16] : [1, .55, .6]), 0, 0, .9); }
  for (const s of world.segs) for (const it of s.items) if (it.obj && !it.got) { const i = it.obj.getObjectByName('i'); i.rotation.y = T * 2.6; it.obj.position.y = it.y + Math.sin(T * 3 + it.s) * .12; }
  fx.update(dt);
}

// ---- hiển thị ----
const Q = { low: { pr: .75, sh: 1024, ms: 0 }, med: { pr: 1, sh: 2048, ms: 4 }, high: { pr: 1.5, sh: 2048, ms: 4 } }; let dyn = 1;
function resize() { const q = Q[save.q], w = innerWidth, h = innerHeight, pr = Math.min(devicePixelRatio || 1, q.pr) * dyn; renderer.setPixelRatio(pr); renderer.setSize(w, h, false); for (const t of [post.c.renderTarget1, post.c.renderTarget2]) if (t.samples !== q.ms) { t.samples = q.ms; t.dispose(); } post.size(w, h, pr); cam.aspect = w / h; cam.updateProjectionMatrix(); fx.mat.uniforms.h.value = h * pr * .9; const m = env.sun.shadow; if (m.mapSize.x !== q.sh) { m.mapSize.set(q.sh, q.sh); m.map?.dispose(); m.map = null; } }
addEventListener('resize', resize);
const draw = () => post.render(S.mode === 'run' || S.dead ? THREE.MathUtils.clamp((7 - S.gap) / 4.5, 0, 1) * (S.t > 3 || S.dead ? 1 : .3) : 0, S.mode === 'run' ? (S.pw.boost > 0 ? 1.6 : THREE.MathUtils.clamp((S.speed - 13) / 14, 0, .7)) : 0);
const ui = new UI({ save, persist, S, score, DUR, HEROES, audio, start, toMenu, revive, pause, setHero, resize: () => { dyn = 1; resize(); } });
let last = performance.now(), ft = 0, fn = 0;
function loop(now) {
  requestAnimationFrame(loop); const raw = (now - last) / 1000; last = now; const dt = Math.min(raw, .05);
  if (S.mode !== 'pause') { let r = dt; while (r > 1e-5) { const d = Math.min(r, 1 / 50); step(d); r -= d; } } draw(); ui.hud();
  // tự giảm độ phân giải khi máy yếu
  if (raw < .2 && S.mode === 'run') { ft += raw; if (++fn === 90) { const a = ft / fn; if (a > 1 / 42 && dyn > .55) { dyn = Math.max(.55, dyn - .12); resize(); } ft = fn = 0; } }
}
window.G_ = { T0: performance.now(),  S, step, draw, input, start, toMenu, world, env, cam, renderer, scene, die, finish, save, ui, audio, fx, beast, get hero() { return hero; } };
mark('objs'); resize(); toMenu(); mark('world');
requestAnimationFrame(async () => {
  const w = warmup(scene); for (const k in protos) { protos[k].position.y = -30; w.add(protos[k]); } step(.016);
  renderer.setRenderTarget(post.c.renderTarget1); const job = renderer.compileAsync(scene, cam); renderer.setRenderTarget(null); await Promise.race([job, new Promise(r => setTimeout(r, 15000))]); mark('shader'); draw(); for (const k in protos) { w.remove(protos[k]); protos[k].position.y = 0; } scene.remove(w); step(.016); draw(); mark('draw'); document.getElementById('load').classList.add('gone'); requestAnimationFrame((t) => { last = t; loop(t); }); });
