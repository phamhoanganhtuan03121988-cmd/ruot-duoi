import * as THREE from 'three';
import { U, M } from './materials.js';
import { buildProps, G, LANE, HW } from './props.js';
import { Hero, HEROES } from './cast.js';
import { Actor, hasActor } from './actor.js';
import { Beast } from './nghe.js';
import { Serpent } from './serpent.js';
import { Env } from './env.js';
import { World, warmup, WATER_Y, mistMat, haloMat, lampMat } from './world.js';
import { Particles, Post } from './fx.js';
import { Audio } from './audio.js';
import { UI } from './ui.js';
import { Quests } from './quest.js';
import { LEVELS, ENDLESS, TH, levelById, nextLevel } from './levels.js';
import { MiniMap } from './minimap.js';
import { DYN_GEO, VC, FLOW, VCS, snowDecor } from './scene2.js';
import { buildCity } from './codo.js';
import { animateDetails } from './character-detail.js';

const KEY = 'ruot-duoi-v1';
const save = Object.assign({ coins: 0, gems: 3, best: 0, bestDist: 0, runs: 0, hero: 'tun', owned: ['tun'], up: { magnet: 0, shield: 0, x2: 0, boost: 0 }, music: true, sfx: true, q: 'high' }, (() => { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch { return {}; } })());
const quests = new Quests(save);
const persist = () => { try { localStorage.setItem(KEY, JSON.stringify(save)); } catch { /* chế độ riêng tư */ } };

const renderer = new THREE.WebGLRenderer({ canvas: document.getElementById('c'), antialias: false, powerPreference: 'high-performance' });
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap; renderer.toneMapping = THREE.ACESFilmicToneMapping;
const mark = (n) => (window.MK ??= []).push([n, performance.now() | 0]); mark('modules');
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(62, 1, .1, 600);
buildProps(); buildCity(); mark('props');
const env = new Env(scene, renderer), world = new World(scene), fx = new Particles(scene), post = new Post(renderer, scene, cam), audio = new Audio(save);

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
// vòng suối: thuồng luồng thay nghê đá (gắn chung root nên mọi chỗ bám theo quái vẫn dùng được)
const serp = new Serpent(); beast.root.add(serp.root); serp.root.visible = false; const ngheParts = beast.root.children.filter(c => c !== serp.root), ngheUpd = beast.update.bind(beast);
beast.update = (dt, sp, t, r) => serp.root.visible ? serp.update(dt, sp, t, r) : ngheUpd(dt, sp, t, r);
const beastForm = (water) => { serp.root.visible = water; for (const c of ngheParts) c.visible = !water; };
// quái thứ hai: phục ở một nhánh ngã ba hoặc lao ngược chiều trên đường thẳng
const beast2 = new Beast(); beast2.root.scale.setScalar(.9); beast2.root.visible = false; scene.add(beast2.root); const B2 = { on: false };

// ---- trạng thái ----
const S = { lv: ENDLESS, hits: 0, mode: 'menu', t: 0, speed: 0, dist: 0, coins: 0, gems: 0, bonus: 0, seg: null, prev: null, s: 0, x: 0, y: 0, vy: 0, lane: 1, slide: 0, buf: null, pw: { magnet: 0, shield: 0, x2: 0, boost: 0 }, gap: 9, chase: 0, inv: 0, dead: null, deadT: 0, revives: 0, yaw: 0, hYaw: 0, shake: 0, combo: 0, comboT: 0, lastStep: 0, lean: 0, trail: [], gl: 0, vx: 0 };
const pos = new THREE.Vector3(), fwd = new THREE.Vector3(0, 0, -1), tmp = new THREE.Vector3(), camP = new THREE.Vector3(), look = new THREE.Vector3();
const damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt));
const angd = (a, b) => { let d = (b - a) % 6.28319; if (d > Math.PI) d -= 6.28319; if (d < -Math.PI) d += 6.28319; return d; };
const PAL_LEN = 850; let palName = '';
const INTRO_END = 2.45, ss = THREE.MathUtils.smoothstep;
// khung máy quay cảnh mở đầu: [giây, vị trí máy, điểm nhìn], tính từ chỗ nhân vật đứng (sau lưng là +z)
const IK = [[0, [.22, 1.62, -1.5], [0, 1.58, 0]], [.72, [.5, 1.6, -2.7], [0, 1.45, 0]], [1.3, [4.4, 2.1, -1.6], [-.3, 1.7, 2.4]], [1.87, [5.2, 2.6, .2], [-.4, 1.7, 2.6]], [INTRO_END, [0, 4.7, 8.4], [0, 1.0, -3]]];
// bè tre (vòng suối) và tấm cửa cuốn bị quái phá bay ra (vòng hẻm)
const snowFx = snowDecor(); scene.add(snowFx);
const raftM = new THREE.Mesh(G.be[0], VC); raftM.castShadow = raftM.receiveShadow = true; raftM.visible = false; heroG.add(raftM);
const shutter = new THREE.Mesh(DYN_GEO.shutter(), VC); shutter.castShadow = true; shutter.visible = false; scene.add(shutter); const shV = new THREE.Vector3();
const MODE = () => S.lv.endless ? 'run' : (TH[S.lv.th]?.mode || 'run');
const kp3 = (t, j) => { let i = 0; while (i < IK.length - 2 && t > IK[i + 1][0]) i++; const a = IK[i], b = IK[i + 1], q = ss(t, a[0], b[0]); return [0, 1, 2].map(c => a[j][c] + (b[j][c] - a[j][c]) * q); };

function resetRun() {
  const L = S.lv, dayStart = L.endless ? (save.runs % 4 === 2 ? 3 : 0) : L.pal; world.lv = L.mod; world.th = TH[L.th] || TH.codo; world.d0 = L.mod.d0 || 0; setTheme(world.th); world.goal = L.endless ? null : L.len; S.hits = 0; B2.on = false; B2.wait = null; beast2.root.visible = false;
  Object.assign(S, { t: 0, speed: 0, dist: 0, coins: 0, gems: 0, bonus: 0, s: 0, x: 0, y: 0, vy: 0, lane: 1, slide: 0, buf: null, gap: 3.4, chase: 3.2, inv: 0, dead: null, deadT: 0, revives: 0, shake: 0, combo: 0, comboT: 0, lean: 0, yaw: 0, hYaw: 0, trail: [], pal0: dayStart, prev: null, gl: 0, vx: 0, pp: 0, ppSeg: null, md: MODE() }); raftM.visible = S.md === 'raft'; snowFx.visible = S.md === 'snow'; beastForm(S.md === 'raft'); shutter.visible = false;
  S.pw = { magnet: 0, shield: 0, x2: 0, boost: 0 }; S.seg = world.reset(); pos.set(0, 0, 0); fwd.copy(S.seg.f); heroG.visible = true; hero.root.rotation.set(0, 0, 0); U.uFogY.value = 0; env.fogMul = S.md === 'raft' ? .4 : S.md === 'alley' ? .45 : S.md === 'snow' ? .3 : 1; U.uFogK.value = S.md === 'snow' ? .25 : 1; post.setClear(S.md === 'snow'); env.set(S.pal0, true); palName = ''; // suối, hẻm: bớt sương để nhìn rõ đường xa
}
// nhuộm vật liệu theo bối cảnh (giữ màu gốc để trả lại)
const TINTK = ['clay', 'slab', 'stone', 'bark'], TINT0 = {};
// lerp: phủ màu (vd. tuyết trắng) lên vật liệu, giữ một ít màu gốc
const LERPK = ['clay', 'slab', 'stone', 'bond', 'plaster', 'roof', 'wood', 'cane', 'lacq'];
function setTheme(th) { for (const k of new Set([...TINTK, ...LERPK])) { if (!M[k]) continue; TINT0[k] ??= M[k].color.clone(); M[k].color.copy(TINT0[k]); if (th.tint?.[k] != null) M[k].color.multiply(new THREE.Color(th.tint[k])); if (th.lerp?.[k]) M[k].color.lerp(new THREE.Color(th.lerp[k][0]), th.lerp[k][1]); const vc = TINT0[k + '_vc'] ??= !!M[k].vertexColors, want = vc && !(th.lerp?.[k]?.[1] > .7); if (M[k].vertexColors !== want) { M[k].vertexColors = want; M[k].needsUpdate = true; } } }
const DYN = [];
function dynFx(e) { e.seg.world(e.s, e.x, 0, tmp); const near = Math.max(0, 1 - tmp.distanceTo(pos) / 40);
  if (e.k === 'creak') { audio.play('step2', .45, 2.2 * near + .3); fx.dust(tmp, 8, 2); }
  else if (e.k === 'thud') { audio.play('smash', .75, near + .2); fx.dust(tmp, 34, 5); S.shake = Math.max(S.shake, .45 * near); }
  else if (e.k === 'fall') { audio.play('turn', .55, 1.4 * near + .2); }
  else if (e.k === 'smash') { audio.play(S.md === 'alley' ? 'break' : 'smash', 1, near + .3); fx.dust(tmp, 40, 6, S.md === 'snow' ? [.92, .95, 1] : undefined); S.shake = Math.max(S.shake, .6 * near); }
  else if (e.k === 'slam') { audio.play('smash', S.md === 'alley' ? 1.5 : .9, near * .9 + .1, .2); fx.dust(tmp, 16, 3); S.shake = Math.max(S.shake, .3 * near); }
  else if (e.k === 'moto') { audio.play('boost', .55, .9 * near + .2); audio.play('turn', 1.6, .6); ui.toast('Xe máy chạy ngược chiều!'); }
  else if (e.k === 'roll') { audio.play('roar1', .5, .5 * near + .1, 0, e.x > 0 ? .7 : -.7); fx.dust(tmp, 20, 4, [.92, .95, 1]); }
  else if (e.k === 'crack') { audio.play('break', .6, near + .3); audio.play('smash', .5, .6 * near); S.shake = Math.max(S.shake, .4 * near); ui.toast('Nền sập!'); } }
const setLevel = (id) => { S.lv = levelById(id); save.lvLast = S.lv.id; };
function toMenu() { quests.check(); S.lv = ENDLESS; resetRun(); S.mode = 'menu'; S.menuT = 0; S.snap = S.snap ?? 1; beast.root.position.y = 0; audio.mode('menu'); ui.show('menu'); }
function begin(smooth) { S.mode = 'run'; S.speed = 6; save.runs++; persist(); if (!smooth) cam.position.set(0, 3.4, 9); audio.mode('run'); audio.play('gong'); setTimeout(() => S.mode === 'run' && audio.play('roar1'), 350); ui.show('hud'); ui.toast('CHẠY ĐI!', 'big'); }
function start() { audio.unlock(); resetRun(); begin(false); }
// cảnh mở đầu: đất rung, quái đá trồi lên sau lưng, nhân vật ngoái lại rồi bỏ chạy
function intro() { audio.unlock(); resetRun(); S.mode = 'intro'; S.introT = 0; S.ib = 0; S.gap = S.md === 'alley' && !S.lv.endless ? 15.6 : 6.5; S.side = -1; audio.mode('intro'); ui.show('intro'); }
function skipIntro() { if (S.mode !== 'intro' || S.introT < .25) return; const smooth = S.introT > INTRO_END - .5; S.gap = 3.4; shutter.visible = false; ui.cap(''); if (!smooth) ui.flash(); begin(smooth); }
const spin = () => { S.spinU = 0; S.spinT = 0; };
function pause(b) { if (b && S.mode === 'run') { S.mode = 'pause'; audio.hold(true); ui.show('pause'); } else if (!b && S.mode === 'pause') { audio.hold(false); ui.show('hud'); ui.countdown(() => { if (S.mode === 'pause') S.mode = 'run'; }); } }
const flash = (r, g, b, a) => { if (S.md === 'snow') a *= .35; post.fl.set(r, g, b, Math.max(post.fl.w, a)); }; // nền tuyết đã sáng: chớp nhẹ thôi kẻo loá trắng
const slow = (sec, k) => { S.slow = sec; S.slowK = k; };
const qa = (k, n = 1) => { const h = quests.add(k, n); if (h) ui.quest(h); };
function win() {
  S.mode = 'win'; S.winT = 0; S.buf = null; audio.play('gong'); audio.play('gem', 1.1); audio.danger(0); audio.mode('over'); ui.show('none'); ui.toast('VỀ ĐÍCH!', 'big'); hero.feel?.('happy', 3); B2.on = false;
  for (let i = 0; i < 90; i++) { const a = Math.random() * 6.28, q = 2 + Math.random() * 5, c = [[2.4, 1.7, .4], [2.2, .4, .3], [2.6, 2.2, 1.6]][i % 3]; fx.emit(pos.x + fwd.x * 3, 3 + Math.random() * 2, pos.z + fwd.z * 3, Math.cos(a) * q, 2 + Math.random() * 6, Math.sin(a) * q, 1.6, .16, ...c, 1, 7); }
}
function finishLevel() {
  S.mode = 'over'; const L = S.lv, sc = score(), m = 1 | (S.coins >= L.coins ? 2 : 0) | (S.hits === 0 ? 4 : 0), old = save.lv?.[L.id] || 0; (save.lv ??= {})[L.id] = old | m;
  save.best = Math.max(sc, save.best); save.bestDist = Math.max(save.bestDist, Math.floor(S.dist)); save.coins += S.coins + (old ? 0 : 100); save.gems += S.gems; persist();
  const nx = nextLevel(L); ui.win({ lv: L, mask: m, old, sc, dist: Math.floor(S.dist), coins: S.coins, gems: S.gems, bonus: old ? 0 : 100, next: nx && nx.loc === L.loc ? nx : null });
}
const score = () => Math.floor(S.dist * 5 + S.bonus);
function gain(n) { S.bonus += n * (S.pw.x2 > 0 ? 2 : 1); }

function die(kind) {
  if (S.dead) return; S.dead = kind; S.deadT = 0; S.mode = 'dying'; S.shake = 1; slow(.5, .3); if (kind === 'eat') flash(.75, .04, .02, .5); else if (kind === 'fire') flash(1, .5, .1, .5); else if (kind === 'hit') flash(1, .95, .9, .45); audio.danger(0); audio.mode('over');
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
  S.revives++; S.dead = null; S.mode = 'run'; S.y = 0; S.vy = 0; S.gl = 0; S.vx = 0; S.slide = 0; S.inv = 3.2; S.gap = 12; S.chase = 0; S.x = THREE.MathUtils.clamp(S.x, -LANE, LANE); S.lane = Math.round(S.x / LANE) + 1; S.s = Math.min(S.s, S.seg.L - 6); hero.root.rotation.set(0, 0, 0); heroG.visible = true; audio.mode('run'); audio.play('power'); ui.show('hud'); ui.toast('HỒI SINH!');
}
function stumble() {
  if (S.inv > 0 || S.pw.boost > 0) return; if (useShield()) return; S.hits++; audio.play('hit', 1.2, .6); audio.play('roar1', .95 + Math.random() * .1); S.shake = .6; fx.dust(pos, 12, 3); slow(.12, .15); flash(.8, .1, .05, .3);
  if (S.chase > 0 && S.t > 4) { S.gap = 1.4; return die('eat'); } hero.feel?.('surprise', .9); S.chase = 6.5; S.speed *= .82; ui.toast('Coi chừng! Nó sát sau lưng!');
}
function useShield() { if (S.pw.shield > 0) { S.hits++; S.pw.shield = 0; S.inv = 1.3; audio.play('break'); flash(.3, .7, 1, .4); slow(.1, .2); fx.burst(tmp.copy(pos).setY(pos.y + 1), 46, [.4, 1.3, 2.6], 6, .22, .7, 2); S.shake = .5; return true; } return false; }

// ---- điều khiển ----
const near = () => S.seg.L - S.s < Math.max(9, S.speed * .72);
function input(k) {
  if (S.mode !== 'run') return;
  if (k === 'L' || k === 'R') {
    if (near() && world.canTurn(S.seg, k)) { S.buf = k; return; }
    if (S.seg.ice.some(q => S.s > q.a && S.s < q.b) && S.pw.boost <= 0) { audio.play('slide', 1.4, .35, .25); return; }
    const n = S.lane + (k === 'L' ? -1 : 1); if (n < 0 || n > 2) { if (S.pw.boost <= 0 && S.seg.L - S.s > 14 && S.seg.kind !== 'bridge' && S.md !== 'raft') { audio.play('hit', 1.5, .25, .3); S.shake = .25; } return; } S.lane = n; audio.play('turn', 1.25, .5);
  } else if (k === 'U') { if (S.y <= .05 && S.vy <= 0) { S.vy = 9.9; S.slide = 0; S.y = .06; audio.play('jump', .95 + Math.random() * .1); fx.dust(pos, 5); qa('jump'); } else S.jb = .16; }
  else if (k === 'D') { if (S.y > .05) { S.vy = -17; S.sb = 1; } else if (S.slide <= .1) { S.slide = .78; audio.play('slide', .95 + Math.random() * .1); qa('slide'); } }
}
const KM = { ArrowLeft: 'L', KeyA: 'L', ArrowRight: 'R', KeyD: 'R', ArrowUp: 'U', KeyW: 'U', Space: 'U', ArrowDown: 'D', KeyS: 'D' };
addEventListener('keydown', (e) => { audio.unlock(); if (S.mode === 'intro') { if (!e.repeat) skipIntro(); e.preventDefault(); return; } if ((S.mode === 'menu' || S.mode === 'over') && !e.repeat && ui.key(e)) { e.preventDefault(); return; } if (KM[e.code]) { if (S.mode === 'run') e.preventDefault(); if (!e.repeat) input(KM[e.code]); } if (e.repeat) return; if (e.code === 'Escape' || e.code === 'KeyP') pause(S.mode === 'run'); if ((e.code === 'Enter' || e.code === 'Space') && !(e.target instanceof HTMLButtonElement)) { if (S.mode === 'over' && S.deadT > 1.8) start(); } });
let td = null; const cv = document.body;
cv.addEventListener('pointerdown', (e) => { audio.unlock(); if (S.mode === 'intro' && !e.target.closest('button')) return skipIntro(); if (!e.target.closest('button')) td = { x: e.clientX, y: e.clientY, sx: e.clientX }; });
cv.addEventListener('pointermove', (e) => { if (!td) return; if (S.mode === 'menu') { if (ui.cur === 'select') { S.spinU = (S.spinU || 0) + (e.clientX - td.sx) * .012; td.sx = e.clientX; } return; } const dx = e.clientX - td.x, dy = e.clientY - td.y; if (Math.hypot(dx, dy) > 28) { input(Math.abs(dx) > Math.abs(dy) ? (dx < 0 ? 'L' : 'R') : (dy < 0 ? 'U' : 'D')); td = null; } });
addEventListener('pointerup', () => { td = null; }); addEventListener('blur', () => pause(true)); document.addEventListener('visibilitychange', () => document.hidden && pause(true));

// ---- rẽ ----
function doTurn(k) {
  const old = S.seg, n = old.exits[k]; if (!n) return; const d = S.s - old.L, x = S.x; S.prev = old; S.seg = n; if (k === 'R') { S.s = x; S.x = -d; } else { S.s = -x; S.x = d; }
  S.lane = THREE.MathUtils.clamp(Math.round(S.x / LANE) + 1, 0, 2); S.buf = null; S.ppSeg = null; S.gl = 0; S.vx = 0; if (old.parent) { old.parent.exits = {}; old.parent = null; } old.exits = { [k]: n }; world.ensure(n, 2); world.prune(n, old); audio.play('turn'); fx.dust(pos, 9, 3); S.lean = k === 'L' ? .35 : -.35; gain(25); qa('turn');
}

const _im = new THREE.Matrix4();
function collectCoin(c, seg) { c.got = 1; _im.makeScale(0, 0, 0); seg.coinMesh.setMatrixAt(c.i, _im); seg.coinMesh.instanceMatrix.needsUpdate = true; S.coins += S.pw.x2 > 0 ? 2 : 1; gain(10); qa('coin', S.pw.x2 > 0 ? 2 : 1); S.combo = S.comboT > 0 ? Math.min(S.combo + 1, 12) : 0; S.comboT = .7; audio.play('coin', 1 + S.combo * .045, 1, .04); seg.world(c.s, c.x, c.y, tmp); fx.burst(tmp, 6, [2.4, 1.5, .4], 2.4, .13, .4, 3); ui.bump(); }

function runStep(dt) {
  const P = S.pw; S.t += dt; for (const k in P) if (P[k] > 0) { P[k] = Math.max(0, P[k] - dt); if (k === 'boost' && P[k] === 0) S.inv = Math.max(S.inv, 1.6); } S.inv = Math.max(0, S.inv - dt); S.comboT -= dt; S.jb = Math.max(0, (S.jb || 0) - dt);
  const base = 11.5 + 14.5 * (1 - Math.exp(-(S.dist + (S.lv.mod.d0 || 0)) / 2600)), tgt = P.boost > 0 ? Math.max(base * 1.75, 27) : base; S.speed = damp(S.speed, tgt, S.speed > tgt ? 3 : 1.6, dt);
  const ds = S.speed * dt; S.s += ds; S.dist += ds; qa('dist', ds); { const h = quests.peak('best', S.dist); if (h) ui.quest(h); } const seg = S.seg, god = P.boost > 0 || S.inv > 0, auto = P.boost > 0 || (S.inv > 0 && S.revives > 0);
  if (auto && seg.L - S.s < 1 && !S.buf) S.buf = seg.exit === 'T' ? (Math.random() < .5 ? 'L' : 'R') : seg.exit;
  if (seg.goal != null && S.s >= seg.goal) return win();
  if (S.buf && S.s >= seg.L - .35 && S.s < seg.L + HW - .7) { doTurn(S.buf); return; }
  { DYN.length = 0; world.dynStep(seg, S.s, S.speed, U.uTime.value, dt, DYN); for (const k of ['L', 'R']) if (seg.exits[k]?.built) world.dynStep(seg.exits[k], null, S.speed, U.uTime.value, dt, DYN); for (const e of DYN) dynFx(e); }
  if (stepB2(dt, ds)) return;
  if (S.s > seg.L + HW - .75) { S.s = seg.L + HW - .75; if (useShield()) { doTurn(seg.exit === 'T' ? 'L' : seg.exit); return; } return die('hit'); }
  const tx = (S.lane - 1) * LANE, px = S.x; if (S.md === 'snow' && P.boost <= 0) { S.vx += ((tx - S.x) * 46 - S.vx * 6.2) * dt; S.x += S.vx * dt; } else { S.x = damp(S.x, tx, (S.md === 'raft' ? 8 : 11) + S.speed * .12, dt); S.vx = 0; } S.lean = damp(S.lean, THREE.MathUtils.clamp((S.x - px) / dt * -.035, -.32, .32), 9, dt);
  // nhảy / rơi
  { const pf = seg.prof(S.s); if (S.ppSeg === seg && S.pp - pf > .25) { S.y += S.pp - pf; S.vy = Math.min(S.vy, 0); } S.pp = pf; S.ppSeg = seg;
    const feet = S.gl + S.y, g = seg.ground(S.s, S.x, feet); if (g !== S.gl) { S.gl = g; S.y = Math.max(0, feet - g); if (S.y > 0 && S.vy === 0) S.vy = -.1; if (feet < g + .05) S.vy = Math.max(0, S.vy); } }
  const pits = seg.obs.filter(o => o.t === 'pit' && !o.off && S.gl < .1), over = pits.some(o => S.s > o.a + .25 && S.s < o.b - .25 && S.x > o.x0 + .12 * (o.full ? 0 : 1) - (o.full ? 9 : 0) && S.x < o.x1 - .12 + (o.full ? 9 : 0)) || (seg.obs.length && false);
  if (S.y > 0 || S.vy > 0) { S.vy -= 27 * dt; S.y += S.vy * dt; if (S.y <= 0 && !(over && !god)) { S.y = 0; if (S.vy < -4) { if (S.md === 'raft') { audio.play('splash', 1.3, .7); for (let i = 0; i < 26; i++) { const q = Math.random() * 6.28, v = 1 + Math.random() * 2.5; fx.emit(pos.x + Math.cos(q), pos.y, pos.z + Math.sin(q), Math.cos(q) * v, 2 + Math.random() * 3, Math.sin(q) * v, .8, .22, .85, .95, 1, 0, 12, .8); } } else fx.dust(pos, 7, 2, S.md === 'snow' ? [.92, .95, 1] : undefined); audio.play('step2', .8, 1.6); S.kick = Math.min(.3, -S.vy * .018); } S.vy = 0; if (S.sb) { S.sb = 0; S.slide = .72; audio.play('slide'); } else if (S.jb > 0) input('U'); } }
  if (S.y <= 0 && over && !god) { if (P.shield > 0) { useShield(); S.vy = 10.5; S.y = .05; } else return die('fall'); }
  if (P.boost > 0) S.y = damp(S.y, .35 + Math.sin(S.t * 9) * .08, 6, dt), S.vy = 0;
  S.slide = Math.max(0, S.slide - dt);
  // va chạm
  const y0 = S.gl + S.y, y1 = y0 + (S.slide > 0 ? .75 : 1.7);
  for (const o of seg.obs) { if (o.t === 'pit' || o.done || (o.fl && S.gl > .3) || S.s < o.a - .3 || S.s - ds > o.b + .1) continue; if (S.x + .27 < o.x0 || S.x - .27 > o.x1 || y0 + .12 > o.y1 || y1 - .08 < o.y0) continue;
    if (P.boost > 0) { o.done = 1; if (o.t === 'block') { audio.play('smash', 1.2, .5, .1); fx.dust(pos, 16, 6); S.shake = .4; } continue; } if (S.inv > 0) { continue; }
    o.done = 1; if (useShield()) break; if (o.t === 'log') { stumble(); if (S.mode !== 'run') return; S.vy = 5; S.y = .06; break; }
    if (o.t === 'block' && Math.abs(S.x - tx) > .5 && Math.abs((o.x0 + o.x1) / 2 - S.x) > .55) { stumble(); S.lane = THREE.MathUtils.clamp(Math.round((S.x + Math.sign(S.x - (o.x0 + o.x1) / 2) * 1.1) / LANE) + 1, 0, 2); if (S.mode !== 'run') return; break; }
    return die(o.t === 'fire' ? 'fire' : 'hit'); }
  // nhặt xu & vật phẩm
  for (const sg of [seg, ...(P.magnet > 0 ? [seg.exits.L, seg.exits.R] : [])]) { if (!sg?.coinMesh) continue; const loc = sg === seg; for (const c of sg.coins) { if (c.got || !loc) continue; const dz = c.s - S.s; if (dz > 16 || dz < -2.5) continue; if (P.magnet > 0 || P.boost > 0) { if (dz < 13) c.pull = 1; } if (c.pull) { const k = 1 - Math.exp(-dt * 11); c.s += (S.s + .6 - c.s) * k + ds * .9; c.x += (S.x - c.x) * k; c.y += (S.gl + S.y + .95 - c.y) * k; _im.makeTranslation(c.x, c.y + sg.prof(c.s), -c.s); sg.coinMesh.setMatrixAt(c.i, _im); sg.coinMesh.instanceMatrix.needsUpdate = true; } if (Math.abs(c.s - S.s) < .75 && Math.abs(c.x - S.x) < .85 && Math.abs(c.y - S.gl - S.y - .75) < 1.05) collectCoin(c, sg); } }
  for (const it of seg.items) { if (it.got || Math.abs(it.s - S.s) > .9 || Math.abs(it.x - S.x) > 1 || S.gl + S.y > 2) continue; it.got = 1; it.obj.visible = false; seg.world(it.s, it.x, it.y, tmp); const c = new THREE.Color(ITEM[it.t].c); fx.burst(tmp, 34, [c.r * 2.5 + .3, c.g * 2.5 + .3, c.b * 2.5 + .3], 5, .2, .8, 2);
    flash(c.r, c.g, c.b, .22); if (it.t === 'gem') { qa('gem'); S.gems++; hero.feel?.('happy', 1.3); gain(100); audio.play('gem'); ui.toast('+1 Ngọc'); } else { qa('power'); P[it.t] = DUR(it.t); gain(50); audio.play(it.t === 'boost' ? 'boost' : 'power'); ui.toast({ magnet: 'Nam châm!', shield: 'Khiên thần!', x2: 'Nhân đôi!', boost: 'Phi nước đại!' }[it.t]); if (it.t === 'boost') { S.slide = 0; S.y = Math.max(S.y, .06); } } }
  // quái
  S.chase = Math.max(0, S.chase - dt); S.gap = damp(S.gap, S.chase > 0 && P.boost <= 0 ? 2.6 : (S.lv.mod.idle ?? 15), S.chase > 0 ? 3.2 : .55, dt); audio.danger(THREE.MathUtils.clamp((8 - S.gap) / 5, 0, 1));
  if (S.md === 'raft') { if (S.y <= 0 && Math.random() < .8) { for (const q of [-1, 1]) fx.emit(pos.x + seg.r.x * q * .9, pos.y + .1, pos.z + seg.r.z * q * .9, seg.r.x * q * 1.5 - fwd.x * 2, 1.2 + Math.random(), seg.r.z * q * 1.5 - fwd.z * 2, .45, .16, .85, .95, 1, 0, 9, .7); } }
  else if (S.y <= 0 && S.slide <= 0) { const ph = Math.floor(hero.ph / Math.PI); if (ph !== S.lastStep) { S.lastStep = ph; audio.play(ph & 1 ? 'step1' : 'step2', .94 + Math.random() * .12); fx.dust(pos, 2, .9); } } if (S.slide > 0 && S.y <= 0 && S.md !== 'raft') fx.dust(pos, 1, 2, S.md === 'snow' ? [.92, .95, 1] : undefined); if (S.md === 'snow' && S.y <= 0 && Math.random() < .5) fx.dust(pos, 1, 1.2, [.92, .95, 1]);
  const mk = Math.floor(S.dist / 500); if (mk > (S.mk || 0)) { ui.toast(mk * 500 + ' m', 'big'); audio.play('gem', .85, .5); flash(1, .8, .35, .18); } S.mk = mk;
}

// mỗi kiểu vòng một cách quái xuất hiện: tượng đá nứt sống dậy, nhảy từ trên thác xuống, phá cửa cuốn lao ra, trồi lên từ tuyết
function introStep(dt) {
  const t = S.introT += dt, ev = (k, at) => { if (t >= at && !(S.ib & k)) { S.ib |= k; return true; } return false; }, bp = beast.root.position, md = S.lv.endless ? 'endless' : S.md, snow = md === 'snow', gy = bp.y;
  const DC = snow ? [.92, .95, 1] : undefined, CAP = { endless: 'QUÁI ĐÁ THỨC GIẤC!', run: 'TƯỢNG ĐÁ SỐNG DẬY!', raft: 'THUỒNG LUỒNG TRỒI LÊN!', alley: 'QUÁI PHÁ CỬA LAO RA!', snow: 'QUÁI TRỒI LÊN TỪ TUYẾT!' };
  if (ev(1, .24)) { audio.play(md === 'raft' ? 'roar2' : 'smash', md === 'raft' ? .6 : .45, .7); audio.play('roar1', .6, .35); S.shake = .55; ui.cap(S.lv.endless ? 'Mặt đất rung chuyển…' : 'Vòng ' + S.lv.n + ' · ' + S.lv.name); hero.feel?.('surprise', 1.6); }
  if (md !== 'raft' && md !== 'alley' && t > .24 && t < 1.3 && Math.random() < dt * 30) { const q = Math.random() * 6.28, r = 1 + Math.random() * 4; fx.dust(tmp.set(pos.x + Math.cos(q) * r, pos.y, pos.z + Math.sin(q) * r), 2, 1.6, DC); }
  if (md === 'alley') { // cửa cuốn rung bần bật rồi bung ra
    if (t < .82) { S.seg.world(-16.7, -1.75, 0, shutter.position); shutter.rotation.set(0, S.seg.th, 0); shutter.visible = true; shutter.position.x += Math.sin(t * 60) * .03 * (t > .24 ? 1 : 0); shV.copy(S.seg.f).multiplyScalar(10); shV.y = 5.5; }
    else { shutter.position.addScaledVector(shV, dt); shV.y -= 22 * dt; shutter.rotateX(-dt * 5); if (shutter.position.y < S.seg.y0 - 1) shutter.visible = false; S.gap = damp(S.gap, 6.2, 2.6, dt); } }
  if (ev(2, .82)) { audio.play('roar2', .9); audio.play(md === 'alley' ? 'break' : md === 'raft' ? 'splash' : 'smash', .7, 1); S.shake = 1.1; flash(.9, .85, .75, .35); ui.cap(CAP[md], 'big');
    if (md === 'raft') { for (let i = 0; i < 90; i++) { const q = Math.random() * 6.28, v = 1 + Math.random() * 4; fx.emit(bp.x + Math.cos(q) * .8, pos.y + .2, bp.z + Math.sin(q) * .8, Math.cos(q) * v, 4 + Math.random() * 7, Math.sin(q) * v, 1.1, .3 + Math.random() * .25, .8, .92, 1, 0, 14, .8); } }
    else if (md === 'alley') { fx.dust(tmp.copy(bp), 30, 5); for (let i = 0; i < 30; i++) fx.emit(bp.x, gy + 1 + Math.random() * 2, bp.z, (Math.random() - .5) * 6, 2 + Math.random() * 4, (Math.random() - .5) * 6, 1, .12, .5, .55, .58, 0, 14, 1); }
    else { fx.dust(tmp.copy(bp), snow ? 70 : 40, 6, DC); const c = snow ? [.9, .93, .98] : [.22, .19, .16]; for (let i = 0; i < (snow ? 80 : 46); i++) { const q = Math.random() * 6.28, v = 1 + Math.random() * 3; fx.emit(bp.x + Math.cos(q) * .8, gy + .3, bp.z + Math.sin(q) * .8, Math.cos(q) * v, 4 + Math.random() * 5, Math.sin(q) * v, 1.2, .22 + Math.random() * .2, ...c, 0, 14, 1); } } }
  if (md !== 'raft' && t > .82 && t < 1.33 && Math.random() < dt * 40) fx.dust(tmp.copy(bp), 2, 4, DC);
  if (ev(4, 1.3)) hero.feel?.('worry', 1.8);
  if (ev(8, 1.87)) { audio.play('roar1', 1, .8); ui.cap(S.lv.endless ? ui.name(save.hero) + ', chạy mau!' : S.lv.intro.replace('{n}', ui.name(save.hero))); }
  if (t >= INTRO_END) skipIntro();
}
function stepB2(dt, ds) {
  const seg = S.seg, X = (l) => (l - 1) * LANE, god = S.pw.boost > 0 || S.inv > 0;
  // báo trước: gần tới ngã ba mà một nhánh có quái phục
  const ab = seg.exit === 'T' ? ['L', 'R'].find(k => seg.exits[k]?.amb === 'T') : null; B2.wait = ab && seg.L - S.s < 70 ? seg.exits[ab] : null;
  if (B2.wait && !seg.warned && seg.L - S.s < 55) { seg.warned = 1; audio.play('roar1', .85, .9, 0, ab === 'L' ? -.8 : .8); ui.toast(ab === 'L' ? 'Quái phục ở nhánh TRÁI!' : 'Quái phục ở nhánh PHẢI!'); }
  if (!B2.on && seg.amb && !seg.ambGo && S.s > (seg.amb === 'T' ? 2 : seg.L * .22)) { const at = seg.amb === 'T' ? 42 : Math.min(S.s + 50 + S.speed * .8, seg.L - HW - 3); seg.ambGo = 1; if (at - S.s > 26) { Object.assign(B2, { on: true, seg, s: at, lane: S.lane, x: X(S.lane), t: 0 }); audio.play('roar2', 1.05, .9); S.shake = Math.max(S.shake, .45); ui.toast('Quái thứ hai lao tới!'); hero.feel?.('surprise', 1.2); } }
  if (!B2.on) return false;
  if (B2.seg !== seg) { B2.on = false; return false; }
  B2.t += dt; B2.s -= (9.5 + (S.lv.mod.b2 || 0)) * dt; if (B2.s - S.s > 11) B2.x = damp(B2.x, S.x, 2.4, dt); // bám theo làn người chơi tới sát mới thôi
  if (B2.s < S.s - 7) { B2.on = false; gain(150); ui.toast('Né đẹp!'); return false; }
  if (Math.abs(B2.s - S.s) < 1.3 && Math.abs(B2.x - S.x) < 1.15 && S.gl + S.y < 2.4) { if (S.pw.boost > 0) { B2.on = false; audio.play('smash'); fx.dust(pos, 30, 6); S.shake = .6; gain(200); return false; } if (useShield()) { B2.on = false; return false; } if (!god) { B2.on = false; die('eat'); return true; } }
  return false;
}
function step(dt) {
  U.uTime.value += dt; const T = U.uTime.value; world.tick(); if (snowFx.visible) snowFx.update(cam, dt, pos.y - 2); U.uFogY.value = THREE.MathUtils.damp(U.uFogY.value, Math.min(0, pos.y), 2, dt); // sương bám theo mặt đất đang chạy
  if (S.mode === 'run') runStep(dt);
  const seg = S.seg; let st = 'run';
  if (S.mode === 'menu') { S.menuT = (S.menuT || 0) + dt; st = 'idle'; }
  if (S.mode === 'intro') { introStep(dt); st = 'idle'; if (S.mode !== 'intro') st = 'run'; }
  if (S.mode === 'win') { S.winT += dt; S.speed = damp(S.speed, 0, 1.6, dt); S.s = Math.min(S.s + S.speed * dt, S.seg.L - HW - 2); S.dist += S.speed * dt; S.gap = damp(S.gap, 30, 1, dt); st = S.speed > 2 ? 'run' : 'idle'; if (S.winT > 2.4 && !S.winDone) { S.winDone = 1; finishLevel(); } } else S.winDone = 0;
  if (S.mode === 'dying' || S.mode === 'over') {
    S.deadT += dt; st = S.dead === 'fall' ? 'fall' : 'jump';
    if (S.dead === 'fall') { const pitM = S.md === 'alley' || S.md === 'snow', SY = S.md === 'raft' ? -.25 : pitM ? -2.3 : WATER_Y; if (S.y > SY - 2) { S.vy -= 22 * dt; S.y += S.vy * dt; S.s += Math.min(S.speed, 6) * .5 * dt; if (S.y <= SY && !S.spl) { S.spl = 1; if (pitM) { audio.play('smash', .5, .8); fx.dust(pos, 30, 3, S.md === 'snow' ? [.92, .95, 1] : [.55, .42, .3]); } else audio.play('splash'); if (!pitM) for (let i = 0; i < 60; i++) { const a = Math.random() * 6.28; fx.emit(pos.x, pos.y, pos.z, Math.cos(a) * 2.5 * Math.random(), 4 + Math.random() * 5, Math.sin(a) * 2.5 * Math.random(), 1, .4, .55, .7, .75, 0, 12, .5); } } } else heroG.visible = false; }
    else { if (S.deadT < .45 && S.dead === 'hit') S.s -= 5 * dt * (1 - S.deadT); S.vy -= 24 * dt; S.y = Math.max(0, S.y + S.vy * dt); if (S.y > 0 && S.gl > 0) { const g = S.seg.ground(S.s, S.x, S.gl + S.y); if (g < S.gl) { S.y += S.gl - g; S.gl = g; } } hero.root.rotation.x = damp(hero.root.rotation.x, 1.45, 7, dt); }
    S.gap = damp(S.gap, S.dead === 'fall' ? 4.5 : 1.9, 2.4, dt); S.speed = damp(S.speed, 0, 4, dt); if (S.mode === 'dying' && S.deadT > 1.7) finish();
  } else S.spl = 0;
  if (S.y > .05 && S.mode === 'run') st = 'jump'; else if (S.slide > 0 && S.mode === 'run') st = 'slide'; else if (S.md === 'raft' && (S.mode === 'run' || S.mode === 'win')) st = 'idle';
  if (S.mode === 'run' && S.pw.boost > 0) st = 'run';
  // vị trí thế giới
  seg.world(S.s, S.x, S.gl + S.y, pos); S.hYaw += angd(S.hYaw, seg.th) * (1 - Math.exp(-dt * 15)); S.yaw += angd(S.yaw, seg.th) * (1 - Math.exp(-dt * 6.8)); fwd.set(-Math.sin(S.yaw), 0, -Math.cos(S.yaw));
  heroG.position.copy(pos); heroG.rotation.set(0, S.hYaw + S.lean * .8, S.lean * .55); hero.mood = { chase: S.mode === 'run' && S.t > 3.5 ? THREE.MathUtils.clamp((8 - S.gap) / 4, 0, 1) : 0, tired: THREE.MathUtils.smoothstep(S.dist, 900, 2200), boost: S.pw.boost > 0, dead: S.dead, deadT: S.deadT }; hero.update(dt, st, S.mode === 'menu' || st === 'idle' ? 0 : S.speed, T); raftM.rotation.set(Math.sin(T * 2.3) * .03, 0, Math.sin(T * 1.7) * .04 - S.lean * .3); raftM.visible = S.md === 'raft' && S.dead !== 'fall' && S.mode !== 'menu'; U.uPlayer.value.copy(pos);
  bubble.material.uniforms.a.value = damp(bubble.material.uniforms.a.value, S.pw.shield > 0 ? (S.pw.shield < 2.5 ? .5 + .5 * Math.sin(T * 14) : 1) : 0, 10, dt); bubble.visible = bubble.material.uniforms.a.value > .02;
  if (S.inv > 0 && S.mode === 'run' && S.pw.boost <= 0) hero.root.visible = Math.sin(T * 32) > -.45; else hero.root.visible = true;
  if (S.pw.boost > 0) for (let i = 0; i < 2; i++) fx.emit(pos.x + (Math.random() - .5) * .7, pos.y + Math.random() * 1.6, pos.z + (Math.random() - .5) * .7, -fwd.x * 3, .4, -fwd.z * 3, .4, .16, .3, 1.5, .6);
  if (S.pw.magnet > 0 && Math.random() < .5) { const a = Math.random() * 6.28; fx.emit(pos.x + Math.cos(a) * 1.4, pos.y + 1 + Math.sin(a) * 1.2, pos.z, -Math.cos(a) * 2 + fwd.x * S.speed, -Math.sin(a) * 2, fwd.z * S.speed, .45, .16, 2, .3, .4); }
  // vệt chạy cho quái bám theo
  const tr = S.trail; if (!tr.length || tr[0].p.distanceToSquared(pos) > .06) { tr.unshift({ p: pos.clone().setY(pos.y - Math.max(0, S.y)), y: S.hYaw }); if (tr.length > 160) tr.pop(); }
  let acc = 0, bi = tr[tr.length - 1]; for (let i = 1; i < tr.length; i++) { acc += tr[i].p.distanceTo(tr[i - 1].p); if (acc >= S.gap) { bi = tr[i]; break; } }
  const bp = beast.root.position; if (S.mode === 'menu') { beast.root.visible = false; } else { beast.root.visible = S.gap < 13; if (acc < S.gap) { tmp.copy(bi.p).addScaledVector(seg.f, -(S.gap - acc)); } else tmp.copy(bi.p); S.side = damp(S.side ?? 1, S.dead === 'eat' ? 0 : S.x > .8 ? -1 : S.x < -.8 ? 1 : (S.side ?? 1) >= 0 ? 1 : -1, 2.5, dt); tmp.x += Math.cos(bi.y) * S.side * 1.75; tmp.z -= Math.sin(bi.y) * S.side * 1.75; if (S.t < .1) bp.copy(tmp); bp.x = damp(bp.x, tmp.x, 22, dt); bp.z = damp(bp.z, tmp.z, 22, dt); beast.root.rotation.y += angd(beast.root.rotation.y, bi.y) * (1 - Math.exp(-dt * 10)); const gy = acc < S.gap ? S.seg.y0 + S.seg.prof(Math.max(S.s - S.gap, S.seg.parent ? 0 : -14)) : bi.p.y; if (S.mode === 'intro') { const t = S.introT, md = S.lv.endless ? 'run' : S.md; if (md === 'raft') { bp.y = gy - 3.4 * (1 - ss(t, .74, 1.2)); beast.root.visible = t > .7; } else if (md === 'alley') { bp.y = gy; beast.root.visible = t > .82; } else { bp.y = gy - 3.4 * (1 - ss(t, .78, 1.33)); beast.root.visible = t > .75; } beast.update(dt, md === 'alley' && t > .82 ? 9 : 0, T, ss(t, .82, 1.02) * (1 - ss(t, 1.73, 2.0))); } else { bp.y = damp(bp.y, gy, 12, dt); beast.update(dt, S.mode === 'run' ? S.speed : S.gap > 2.2 ? 8 : 0, T, S.chase > 0 || S.dead ? .5 + .5 * Math.sin(T * 6) : 0); } if (Math.random() < .25 && S.gap < 9 && S.mode === 'run') fx.dust(bp, 1, 3, S.md === 'raft' ? [.88, .95, 1] : undefined); }
  { const b = beast2.root; if (B2.on && (S.mode === 'run' || S.mode === 'dying')) { B2.seg.world(B2.s, B2.x, 0, b.position); b.rotation.y = B2.seg.th + Math.PI; b.visible = true; beast2.update(dt, 12, T, .5 + .5 * Math.sin(T * 7)); if (Math.random() < .5) fx.dust(b.position, 1, 3); } else if (B2.wait && S.mode === 'run') { B2.wait.world(42, 0, 0, b.position); b.rotation.y = B2.wait.th + Math.PI; b.visible = true; beast2.update(dt, 0, T, .5 + .5 * Math.sin(T * 3)); } else if (S.mode !== 'dying' && S.mode !== 'over') b.visible = false; }
  animateDetails(hero, beast, T, S.mode === 'run' ? S.speed : 0);
  // camera
  S.shake = Math.max(0, S.shake - dt * 1.6); const sh = S.shake * S.shake * .35;
  if (S.mode === 'intro') { const t = S.introT, p = kp3(t, 1), l = kp3(t, 2); if (S.md === 'alley' && !S.lv.endless) { p[0] *= .5; l[0] *= .5; } cam.position.set(pos.x + p[0], pos.y + p[1], pos.z + p[2]); look.set(pos.x + l[0], pos.y + l[1], pos.z + l[2]); look.x += (Math.random() - .5) * sh * 4; look.y += (Math.random() - .5) * sh * 4; cam.lookAt(look); cam.fov = 46 + 14 * ss(t, 1.87, INTRO_END); heroG.rotation.y = S.hYaw + 2.55 * ss(t, .88, 1.19) * (1 - ss(t, 1.84, 2.14)); }
  else if (S.mode === 'menu') { const wide = innerWidth > innerHeight * 1.15; let hr, fv;
    if (ui.cur === 'select') { S.spinT = (S.spinT || 0) + dt; const R = wide ? 4.7 : 5.8; camP.set(pos.x, 1.3, pos.z - R); look.set(pos.x + (wide ? .38 : 0), wide ? .78 : .62, pos.z); hr = (S.spinU || 0) + Math.sin(S.spinT * .55) * .38; fv = 42; }
    else { const a = -.55 + Math.sin(S.menuT * .12) * .5, c = hero.face ? ss(Math.sin(S.menuT * .42 - .9), -.1, .75) : 0, R = (wide ? 4.6 : 6.6) * (1 - c * (wide ? .32 : .3)); camP.set(pos.x + Math.sin(a) * -R, 1.35 + c * .20 + Math.sin(S.menuT * .2) * .15, pos.z - Math.cos(a) * R); look.set(pos.x, 1.2 + c * .30, pos.z); if (!wide) look.y = 1.0 + c * .26; hr = a * .8 - .15; fv = 48; }
    const k = S.snap ? 1 : 1 - Math.exp(-dt * 3.4); cam.position.lerp(camP, k); S.lk = S.snap || !S.lk ? look.clone() : S.lk.lerp(look, k); S.hr = S.snap || S.hr === undefined ? hr : damp(S.hr, hr, 5, dt); S.snap = 0; cam.lookAt(S.lk); cam.fov = damp(cam.fov, fv, 3.4, dt); heroG.rotation.y = S.hr; }
  else {
    // PT: điện thoại dựng dọc → lùi và nâng máy để thấy đủ 3 làn và hai bên
    const close = THREE.MathUtils.clamp((7.5 - S.gap) / 4.5, 0, 1), AL = S.md === 'alley' ? 1 : 0, PT = THREE.MathUtils.clamp((.85 - cam.aspect) / .35, 0, 1), dist = 5.4 + close * 3.4 + (S.pw.boost > 0 ? .9 : 0) + AL * .5 + PT * 1.9, hgt = 3.05 + close * 2.0 + AL * 2.4 + PT * 1.4; const lx = S.x * .62; seg.world(S.s, lx, S.gl, tmp); S.cy = S.cy == null || S.t < .05 ? tmp.y : damp(S.cy, tmp.y, 6, dt); tmp.y = S.cy; if (S.dead === 'fall') tmp.y += Math.max(S.y * .4, -2.4);
    camP.copy(tmp).addScaledVector(fwd, -dist); camP.y += hgt + Math.max(0, S.y) * .28; const ov = Math.max(seg.over(S.s), seg.over(S.s - dist)); S.under = damp(S.under || 0, ov && S.gl < ov - .5 ? 1 : 0, 8, dt); if (S.under > .01) camP.y = THREE.MathUtils.lerp(camP.y, Math.min(camP.y, tmp.y + ov - .75), S.under); camHit(tmp, camP); const k = S.camInit === S.seg ? 1 : 1; cam.position.x = damp(cam.position.x, camP.x, 26 * k, dt); cam.position.z = damp(cam.position.z, camP.z, 26 * k, dt); cam.position.y = damp(cam.position.y, camP.y, 9, dt) - (S.kick || 0) * .35; S.kick = Math.max(0, (S.kick || 0) - dt * 1.6);
    if (S.mode === 'win') { const q = ss(S.winT, .3, 2.2), a = Math.PI * q, r = 6.5 - 2.5 * q; camP.set(pos.x - fwd.x * Math.cos(a) * r + fwd.z * Math.sin(a) * r * .6, pos.y + 2.8 - .9 * q, pos.z - fwd.z * Math.cos(a) * r - fwd.x * Math.sin(a) * r * .6); S.wcam ??= cam.position.clone(); S.wcam.lerp(camP, 1 - Math.exp(-dt * 4)); cam.position.copy(S.wcam); } else S.wcam = null;
    look.copy(cam.position).addScaledVector(fwd, 10); look.y = cam.position.y - 2.25 - close * 1.5 - AL * 1.9 * (1 - S.under) - (S.dead ? 2.2 * Math.min(1, S.deadT) : 0); if (S.dead) { look.lerp(pos, .5); } if (S.mode === 'win') { look.set(pos.x, pos.y + 1.3, pos.z); } look.x += (Math.random() - .5) * sh * 6; look.y += (Math.random() - .5) * sh * 6; if (S.dead === 'eat') { const q = THREE.MathUtils.smoothstep(S.deadT, 0, .9), a = 2.45 * q, r = 5.6 - 1.2 * q; cam.position.set(pos.x - Math.sin(S.yaw + a) * -r, pos.y + 3.2 - 1.9 * q, pos.z + Math.cos(S.yaw + a) * r); look.set(bp.x, 1.5, bp.z).lerp(pos, .4); look.y = pos.y + 1.25; look.x += (Math.random() - .5) * sh * 3; } cam.lookAt(look); cam.rotateZ(S.lean * -.10); const f = 60 + (S.speed - 11) * .85 + (S.pw.boost > 0 ? 9 : 0); cam.fov = damp(cam.fov, cam.aspect < 1 ? f + 12 : f, 5, dt);
  }
  cam.updateProjectionMatrix();
  // thời gian trong ngày
  const kp = S.pal0 + (S.lv.endless ? S.dist / PAL_LEN : 0), nm = env.set(kp); if (nm !== palName) { if (palName && S.mode === 'run') ui.toast(nm); palName = nm; }
  mistMat.color.copy(env.cur.hor).lerp(env.cur.sunFog, .3); mistMat.opacity = .24; M.lamp.emissiveIntensity = .55 + 1.5 * env.cur.night; lampMat.opacity = .10 + .42 * env.cur.night; env.follow(S.mode === 'menu' ? tmp.set(0, 0, 14) : pos, fwd); env.water.position.y = S.mode === 'menu' ? WATER_Y : S.seg.y0 + S.seg.trend(S.s) + WATER_Y;
  // lá rơi / đom đóm
  if (S.md === 'snow' && S.mode !== 'menu') for (let i = 0; i < 3; i++) { const a = (Math.random() - .5) * 26, d = 2 + Math.random() * 30; fx.emit(cam.position.x + fwd.x * d - fwd.z * a, cam.position.y + 2 + Math.random() * 6, cam.position.z + fwd.z * d + fwd.x * a, (Math.random() - .5) * .8, -1.4 - Math.random(), (Math.random() - .5) * .8, 5, .07 + Math.random() * .06, 1, 1, 1.05, 0, 0, .95); }
  else if (S.md === 'alley' && S.mode !== 'menu') { if (Math.random() < dt * 10 * env.cur.night) { const a = (Math.random() - .5) * 8, d = 6 + Math.random() * 20; fx.emit(cam.position.x + fwd.x * d - fwd.z * a, cam.position.y - 1 + Math.random() * 3, cam.position.z + fwd.z * d + fwd.x * a, 0, .5, 0, 3, .14, 1.6, .7, .2); } }
  else if (Math.random() < dt * 26) { const a = (Math.random() - .5) * 18, d = 6 + Math.random() * 26, x = cam.position.x + fwd.x * d - fwd.z * a, z = cam.position.z + fwd.z * d + fwd.x * a; if (Math.random() < env.cur.night) fx.emit(x, pos.y + Math.random() * 3.5, z, Math.random() - .5, (Math.random() - .3) * .6, Math.random() - .5, 3, .16, 1.1, 1.9, .4); else fx.emit(x, pos.y + 3 + Math.random() * 5, z, Math.random() - .5, -.7, Math.random() - .5, 4, .12, ...(Math.random() < .7 ? [.95, .22, .16] : [1, .55, .6]), 0, 0, .9); }
  for (const s of world.segs) for (const it of s.items) if (it.obj && !it.got) { const i = it.obj.getObjectByName('i'); i.rotation.y = T * 2.6; it.obj.position.y = it.y + (it.py || 0) + Math.sin(T * 3 + it.s) * .12; }
  if (FLOW.map) FLOW.map.offset.y -= dt * (S.md === 'raft' && S.mode !== 'menu' ? .9 + S.speed * .05 : .5); VCS.emissiveIntensity = env.cur.night * .9;
  fx.update(dt); post.fl.w = Math.max(0, post.fl.w - dt * 2.2);
}

// ---- hiển thị ----
// điện thoại (màn cảm ứng): bỏ khử răng cưa 4x trên ảnh HDR (rất nặng với GPU di động), thay bằng độ phân giải cao hơn; tắt bớt hiệu ứng hậu kỳ ở mức thấp/vừa
const MOB = matchMedia('(pointer: coarse)').matches && Math.min(screen.width, screen.height) < 900;
const Q = MOB ? { low: { pr: 1, sh: 1024, ms: 0, fx: 0 }, med: { pr: 1.5, sh: 1024, ms: 0, fx: 1 }, high: { pr: 2, sh: 2048, ms: 0, fx: 2 } }
  : { low: { pr: .75, sh: 1024, ms: 0, fx: 0 }, med: { pr: 1, sh: 2048, ms: 4, fx: 2 }, high: { pr: 1.5, sh: 2048, ms: 4, fx: 2 } };
let dyn = 1, dynLock = false, prevA = 0, lowered = false;
// camera va nhà: tia từ đầu nhân vật tới chỗ đặt máy, chạm tường nhà (khúc này, khúc trước, khúc rẽ) thì kéo máy vào trước tường
const _ray = new THREE.Raycaster(), _hd = new THREE.Vector3(), _cd = new THREE.Vector3(), _occ = [];
function camHit(target, cp) { const sg = S.seg; if (!sg || S.md !== 'alley') return; _occ.length = 0; for (const q of [sg, sg.parent, sg.exits?.L, sg.exits?.R]) if (q?.occ) _occ.push(...q.occ); if (!_occ.length) return;
  _hd.copy(target); _hd.y += 1.6; _cd.subVectors(cp, _hd); const d = _cd.length(); if (d < .5) return; _cd.divideScalar(d); _ray.set(_hd, _cd); _ray.far = d + .3;
  const h = _ray.intersectObjects(_occ, false)[0]; if (h) cp.copy(_hd).addScaledVector(_cd, Math.max(1.2, h.distance - .45)); }
function resize() { const q = Q[save.q] || Q.high, w = innerWidth, h = innerHeight, pr = Math.max(1, Math.min(devicePixelRatio || 1, q.pr) * dyn); post.setFx(q.fx); renderer.setPixelRatio(pr); renderer.setSize(w, h, false); for (const t of [post.c.renderTarget1, post.c.renderTarget2]) if (t.samples !== q.ms) { t.samples = q.ms; t.dispose(); } post.size(w, h, pr); cam.aspect = w / h; cam.updateProjectionMatrix(); fx.mat.uniforms.h.value = h * pr * .9; const m = env.sun.shadow; if (m.mapSize.x !== q.sh) { m.mapSize.set(q.sh, q.sh); m.map?.dispose(); m.map = null; } }
addEventListener('resize', resize);
const mini = new MiniMap(document.createElement('canvas'));
const draw = () => post.render(S.mode === 'intro' ? ss(S.introT, 1.2, 1.6) * .55 : S.mode === 'run' || S.dead ? THREE.MathUtils.clamp((7 - S.gap) / 4.5, 0, 1) * (S.t > 3 || S.dead ? 1 : .3) : 0, S.mode === 'run' ? (S.pw.boost > 0 ? 1.6 : THREE.MathUtils.clamp((S.speed - 13) / 14, 0, .7)) : 0, S.mode === 'run' ? (S.pw.boost > 0 ? 1 : THREE.MathUtils.clamp((S.speed - 19) / 10, 0, .45)) : 0);
const ui = new UI({ save, quests, mini, setLevel, LEVELS, persist, S, score, DUR, HEROES, audio, start, intro, skipIntro, spin, toMenu, revive, pause, setHero, resize: () => { dyn = 1; dynLock = false; resize(); } });
let last = performance.now(), ft = 0, fn = 0;
function loop(now) {
  requestAnimationFrame(loop); const raw = (now - last) / 1000; last = now; const dt = Math.min(raw, .05);
  if (S.mode !== 'pause') { let r = dt * (S.slow > 0 ? S.slowK : 1); S.slow = (S.slow || 0) - dt; while (r > 1e-5) { const d = Math.min(r, 1 / 50); step(d); r -= d; } } draw(); ui.hud(); if (ui.cur === 'hud') mini.draw({ S, pos, beast, B2, LANE });
  // tự giảm độ phân giải khi máy yếu
  // giảm độ phân giải khi máy yếu, nhưng không dưới 75%; nếu hạ mà không nhanh hơn (máy khoá 30 hình/giây) thì trả lại độ nét và thôi hạ; máy rảnh thì nâng dần lên
  if (raw < .2 && S.mode === 'run') { ft += raw; if (++fn === 90) { const a = ft / fn;
      if (lowered && a > prevA * .93) { dyn = Math.min(1, dyn + .1); dynLock = true; resize(); }
      else if (!dynLock && a > 1 / 42 && dyn > .75) { dyn = Math.max(.75, dyn - .1); resize(); lowered = true; prevA = a; ft = fn = 0; return; }
      else if (a < 1 / 56 && dyn < 1) { dyn = Math.min(1, dyn + .05); resize(); }
      lowered = false; ft = fn = 0; } }
}
window.G_ = { T0: performance.now(),  S, step, draw, input, start, toMenu, world, env, cam, renderer, scene, die, finish, save, ui, audio, fx, beast, get hero() { return hero; } };
mark('objs'); resize(); toMenu(); mark('world');
requestAnimationFrame(async () => { await window.__ld?.(80, 'Đang thắp đèn lồng…');
  const w = warmup(scene); for (const k in protos) { protos[k].position.y = -30; w.add(protos[k]); } step(.016);
  renderer.setRenderTarget(post.c.renderTarget1); const job = renderer.compileAsync(scene, cam); renderer.setRenderTarget(null); await Promise.race([job, new Promise(r => setTimeout(r, 15000))]); mark('shader'); draw(); for (const k in protos) { w.remove(protos[k]); protos[k].position.y = 0; } scene.remove(w); step(.016); draw(); mark('draw'); ui.cur = ''; requestAnimationFrame((t) => { last = t; loop(t); }); const enter = () => { audio.unlock(); audio.play('gong', 1, .6); ui.show('menu'); if (!save.named) setTimeout(() => ui.cur === 'menu' && ui.rename(save.hero, 'menu'), 900); }; if (window.__ldDone) window.__ldDone(enter); else { document.getElementById('load').classList.add('gone'); enter(); } });
