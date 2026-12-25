// Nhân vật: nặn liền khối, có xương, khăn và phụ kiện đung đưa
import * as THREE from 'three';
import { M, fabric, faceMat } from './materials.js';
import { faceSpec, facePrims } from './face.js';
import { V, mtx, T, merge, block, ball, cyl, lathe, limb } from './props.js';
import { cap, ell, box, shape, chain, n3, field, surface, setKey, skinned, bone, ss } from './sculpt.js';

export const HEROES = [
  { id: 'tun', name: 'Tí Nhanh', desc: 'Nón lá, khăn rằn đỏ', price: 0, fab: ['#7d5230', '#3c2412', 'linen'], fuv: 3.2, trim: 0x4a2c17, pants: 0x26262c, scarf: 0xc8242c, skin: 0xc08a66, bag: 0x7a4824, sash: 0x8c221c, wrap: 0xb09c74, hair: 0x120d0b, hat: 'non' },
  { id: 'lan', name: 'Lan Gió', desc: 'Áo lam thêu hoa, khăn vàng', price: 800, fab: ['#1c6470', '#c9a860', 'flower'], fuv: 3.6, trim: 0xb07a2c, pants: 0xcdbfa6, scarf: 0xe09a24, skin: 0xd6a486, bag: 0x5e3420, sash: 0xb8701c, wrap: 0x6a3a24, hair: 0x140e0d, hat: 'hair', fem: 1 },
  { id: 'hung', name: 'Hùng Hổ', desc: 'Giáp vàng tướng quân', price: 2500, fab: ['#7a1420', '#c8953c', 'cloud'], fuv: 3.6, trim: 0x9a6c24, pants: 0x2a1c18, scarf: 0x6a2cae, skin: 0xa6714e, bag: 0x5a3018, sash: 0x46165e, wrap: 0x4a2c1c, hair: 0x100c0b, hat: 'helm', big: 1 },
];
const LIP = new THREE.Color(0x9c4238), BLUSH = new THREE.Color(0xc05040), DARK = new THREE.Color(0x2a140c), GOLD = 0xc08c3a;
const S2 = [-1, 1];

class Ribbon { // dải vải mềm: bám điểm đầu, uốn theo gió
  constructor(w, col, mat, cols = 4, rows = 16) { this.w = w; this.c = cols; this.r = rows; this.g = new THREE.PlaneGeometry(1, 1, cols, rows); const m = mat.clone(); m.onBeforeCompile = mat.onBeforeCompile; m.customProgramCacheKey = mat.customProgramCacheKey; m.color.set(col); this.m = new THREE.Mesh(this.g, m); this.m.castShadow = true; this.m.frustumCulled = false; }
  set(f) { const a = this.g.attributes.position; for (let j = 0; j <= this.r; j++) { const q = j / this.r, [x, y, z, k = 1] = f(q); for (let i = 0; i <= this.c; i++) { const u = i / this.c - .5; a.setXYZ(j * (this.c + 1) + i, x + u * this.w * k, y + Math.cos(u * 9 + q * 3) * .012 * (1 + q), z + Math.sin(u * 7) * .012); } } a.needsUpdate = true; this.g.computeVertexNormals(); }
}

export class Hero {
  constructor(d) {
    const root = this.root = new THREE.Group(), F = d.fem ? 1 : 0, BG = d.big ? 1 : 0;
    // ---- xương ----
    const hips = this.hips = bone(root, [0, .92, 0]), spine = this.spine = bone(hips, [0, .08, 0]), chest = this.chest = bone(spine, [0, .2, 0]), head = this.head = bone(chest, [0, .32, .005]);
    const sh = .174 - F * .016 + BG * .020, arm = (s) => { const u = bone(chest, [s * sh, .2, 0], s * .8, 1), f = bone(u, [0, -.265, 0], 0, 1), h = bone(f, [0, -.235, 0], 0, 1); return { u, f, h, s }; }; this.aL = arm(-1); this.aR = arm(1);
    const leg = (s) => { const u = bone(hips, [s * .088, -.03, 0], s * .1, 1), f = bone(u, [0, -.42, 0], 0, 1), t = bone(f, [0, -.385, 0], -s * .1, 1); return { u, f, t, s }; }; this.lL = leg(-1); this.lR = leg(1);
    const bones = []; root.updateMatrixWorld(true); hips.traverse(o => o.isBone && bones.push(o)); const skel = new THREE.Skeleton(bones), A = [this.aL, this.aR], L = [this.lL, this.lR];
    const flat = (c) => { const k = new THREE.Color(c); return (o) => o.copy(k); };

    // ---- áo ----
    setKey(d.id);
    const w = 1 - F * .13 + BG * .08, sp = [ell(chest, [0, 1.325, .004], [.170 * w, .15, .104], .03), ell(chest, [0, 1.22, .002], [.150 * w, .14, .094], .04), ell(spine, [0, 1.07, 0], [.128 - F * .020 + BG * .012, .12, .088 - F * .006]), ell(hips, [0, .95, .008], [.146 + F * .004, .095, .112], .05), cap(hips, [0, .88, .004], [0, .60, .004], .108, .128, .05)];
    for (const s of S2) sp.push(ell(chest, [s * .064, 1.325 - F * .012, -.056 - F * .010], F ? [.056, .056, .054] : [.080, .054, .046], .035), cap(chest, [s * .035, 1.462, .022], [s * (sh - .010), 1.412, .008], .044, .047 + BG * .008, .05), ell(chest, [s * .078, 1.34, .058], [.074, .11, .048], .04), ell(chest, [s * .118 * w, 1.26, .02], [.040, .12, .062], .05), ell(hips, [s * .07, .885, .036], [.082, .08, .084], .05));
    for (const l of L) sp.push(cap(l.u, [l.s * .006, -.01, 0], [l.s * .02, F ? -.32 : -.24, .004], .098, F ? .116 : .110, .05), box(l.u, [0, F ? -.40 : -.32, 0], [.25, .15, .25], .01, .004, null, 1));
    for (const a of A) sp.push(ell(a.u, [a.s * .004, -.022, 0], [.050 + BG * .008 - F * .006, .074, .058 + BG * .006 - F * .010], .05), cap(a.u, [0, -.03, 0], [0, -.26, 0], .046 + BG * .007 - F * .006, .045 + BG * .003 - F * .004, .03), cap(a.f, [0, 0, 0], [0, -.055, -.002], .050 - F * .004, .057, .025), ell(a.f, [0, -.115, 0], [.09, .045, .09], .004, null, 1));
    sp.push(cap(chest, [0, 1.452, -.004], [0, 1.58, .004], .050 - F * .004, .058, .008, 1)); // khoét cổ áo
    const rg = (x, y, z) => { const n = n3(x, y, z); return 1 - 2.2 * Math.sqrt(n * n + .012); }; // gân nếp vải: đỉnh gọn, đáy thoải
    const fold = (q, x, y, z) => { if (Math.abs(q) > .05) return q; const ax = Math.abs(x), r = Math.hypot(x, z) + .02, cx = x / r, cz = z / r, slv = ss(.19, .25, ax) * ss(1.02, 1.1, y), waist = ss(1.24, 1.08, y) * ss(.98, 1.03, y) * (1 - slv), hem = ss(1.0, .9, y) * (ax < .3 ? 1 : 0), t = (ax - y) * .707;
      return q - .0085 * rg(cx * 4.2, y * 7, cz * 4.2 + 3) * waist - .0125 * rg(cx * 3.4 + 7, y * 3.2 + x, cz * 3.4) * hem - .0085 * rg(t * 24 + z * 9 + n3(x * 9, y * 9, z * 9), z * 9 + x * 4, y * 5) * slv - .0075 * rg(ax * 11 + y * 9, y * 8 - ax * 6, z * 9 + (x > 0 ? 5 : 0)) * (1 - slv) * ss(1.0, 1.1, y); };
    const fShirt = field(sp, { mod: fold });
    // ---- quần, xà cạp, da ----
    const pp = [ell(hips, [0, .90, .005], [.122, .08, .094])];
    // Quần vải thụng tạo silhouette phiêu lưu gần bản vẽ, thon lại ở bắp chân.
    for (const l of L) pp.push(cap(l.u, [0, -.02, 0], [0, -.4, -.004], .095, .080, .03), cap(l.f, [0, .01, -.006], [0, -.13, .008], .080, .071, .035), ell(l.f, [0, -.150, .010], [.072, .060, .080], .03), ell(l.f, [0, -.195, .008], [.056, .02, .058], .012));
    const fPants = field(pp, { mod: (q, x, y, z) => { if (Math.abs(q) > .05) return q; const kn = Math.exp(-((y - .47) ** 2) / .008), an = Math.exp(-((y - .30) ** 2) / .003), sx = x > 0 ? 9 : 0; return q - .0115 * rg(x * 7 + sx, y * 17 + z * 7 + n3(x * 8, y * 8, z * 8 + sx) * .8, z * 7) * (.25 + kn + an * 1.1) - .0060 * rg(x * 16 + sx, y * 4, z * 16) * ss(.5, .65, y); } });
    const wp = []; for (const l of L) wp.push(cap(l.f, [0, -.17, .008], [0, -.35, 0], .054, .036, .01), ell(l.f, [l.s * .004, -.21, .028], [.042, .085, .042], .03));
    const fWrap = field(wp, { mod: (q, x, y, z) => { const cx = Math.abs(x) - .135, a = Math.atan2(z, cx) / 6.283, t = (y * 30 + a + n3(x * 20, y * 20, z * 20) * .12) % 1; return Math.abs(q) > .03 ? q : q - .0048 * ((t < 0 ? t + 1 : t) - .5); } });
    const foot = (l) => { const t = l.t, r = [cap(t, [0, .06, .005], [0, -.01, .008], .031, .033, .02), ell(t, [0, -.045, .03], [.031, .033, .038], .03), cap(t, [0, -.02, -.01], [l.s * .004, -.054, -.1], .033, .023, .03), ell(t, [l.s * .004, -.055, -.09], [.043, .019, .045], .025), ell(t, [l.s * .030, .006, .006], [.012, .013, .013], .01), ell(t, [-l.s * .030, .012, .002], [.012, .013, .013], .01)];
      for (let i = 0; i < 5; i++) r.push(cap(t, [l.s * (-.031 + i * .0165), -.056, -.115], [l.s * (-.034 + i * .0175), -.066, -.152 + i * .008], .0118 - i * .0011, .0112 - i * .001, .005)); return r; };
    const fFeet = field([...foot(L[0]), ...foot(L[1])]);
    const hs = 1 - F * .14 + BG * .06, hand = (a) => { const s = a.s, h = a.h, v = (x, y, z) => [x * hs, y * hs, z * hs], r = [cap(a.f, [0, -.02, 0], [0, -.23, 0], .043 * hs, .0235 * hs, .02), ell(a.f, [s * .006, -.085, -.004], [.042 * hs, .080, .046 * hs], .03), ell(h, [0, .012, 0], [.020 * hs, .022, .027 * hs], .015), box(h, v(0, -.044, 0), v(.0145, .040, .036), .012, .02), ell(h, v(-s * .012, -.032, -.022), v(.016, .030, .017), .014)];
      for (let i = 0; i < 4; i++) { const z = -.028 + i * .0188, q = [.95, 1.04, 1, .82][i], rr = [.0092, .0096, .0092, .0080][i]; r.push(ell(h, v(s * .009, -.076, z), v(.0075, .009, .0085), .006), cap(h, v(0, -.074, z), v(-s * .012, -.110 * q, z * .96), rr * hs, rr * .95 * hs, .004), cap(h, v(-s * .012, -.110 * q, z * .96), v(-s * .036, -.120 * q, z * .92), rr * .95 * hs, rr * .88 * hs, .003), cap(h, v(-s * .036, -.120 * q, z * .92), v(-s * .049, -.100 * q, z * .90), rr * .88 * hs, rr * .74 * hs, .003)); }
      r.push(cap(h, v(-s * .006, -.018, -.034), v(-s * .024, -.052, -.05), .0135 * hs, .0112 * hs, .012), cap(h, v(-s * .024, -.052, -.05), v(-s * .042, -.082, -.040), .0112 * hs, .0084 * hs, .004)); return r; };
    const fHands = A.map(a => field(hand(a)));

    // ---- đầu ----
    const fs = faceSpec(F, BG), { hy, er, ex, ez, lw } = fs, hp = facePrims(fs, head, chest), fSk = field(hp.slice(0, 2));
    const fHead = field(hp), zAt = (f, x, y) => { let z = -.24; for (let i = 0; i < 60; i++) { const q = f.d(x, y, z); if (q < .0002) break; z += Math.max(q * .8, .0002); } return z; };

    // ---- tóc chải từng lọn theo hướng mọc ----
    let sd = 7; const rn = () => (sd = (sd * 16807) % 2147483647) / 2147483647, hc = V(0, 1.722, .016), hr = V(.0765, .088, .098), tp = [];
    const line = (a) => { a = Math.abs(a); const T0 = F ? [[0, 1.761], [.6, 1.754], [1.0, 1.731], [1.3, 1.694], [1.5, 1.680], [1.72, 1.694], [1.95, 1.684], [2.2, 1.645], [2.5, 1.628], [3.2, 1.624]] : [[0, 1.772], [.6, 1.764], [1.0, 1.742], [1.3, 1.700], [1.5, 1.690], [1.75, 1.706], [2.05, 1.690], [2.35, 1.640], [3.2, 1.628]]; for (let i = 1; i < T0.length; i++) if (a <= T0[i][0]) { const [p, u] = T0[i - 1], [q, v] = T0[i]; return u + (v - u) * (a - p) / (q - p); } return 1.63; };
    // khối tóc nền: ôm sát da đầu, mỏng dần về chân tóc, có rãnh chải mảnh
    const B0 = F ? V(0, 1.775, .110) : V(.012, 1.806, .050), ax0 = B0.clone().sub(hc).normalize(), e1 = V(1, 0, 0).addScaledVector(ax0, -ax0.x).normalize(), e2 = ax0.clone().cross(e1), TH = F ? .0095 : BG ? .0050 : .0085;
    tp.push(shape(head, [0, 1.72, .016], .15, (x, y, z) => { y += 1.72; z += .016; const h = y - line(Math.atan2(x, -(z - hc.z))) , off = TH * ss(-.001, .024, h) - .0045 * (1 - ss(-.004, .0015, h)), dx = x - hc.x, dy = y - hc.y, dz = z - hc.z, a = dx * e1.x + dy * e1.y + dz * e1.z, b = dx * e2.x + dy * e2.y + dz * e2.z, l = Math.hypot(a, b) + 1e-4, u = a / l, v = b / l, q = fSk.d(x, y, z); if (Math.abs(q) > .03) return q - off;
      return q - off - ss(.0, .02, h) * (.0013 * n3(u * 15, v * 15, l * 9) + .0007 * n3(u * 38 + 7, v * 38, l * 12)); }, .0025));
    const seat = (p, off) => { const q = p.clone().sub(hc).divide(hr), n = q.length(), m = 1 + off / .087; if (n < m) q.multiplyScalar(m / n); const o = q.clone().multiply(hr).add(hc), N1 = q.divide(hr).normalize(); for (let i = 0; i < 2; i++) { const e = fHead.d(o.x, o.y, o.z); if (e < off) o.addScaledVector(N1, off - e); } return o; };
    const strand = (p, flow, len, r0, r1, off, n = 5) => { const o = []; p = seat(p, off * .3); for (let i = 0; i <= n; i++) { o.push(p.toArray()); const g = flow(p, i / n).normalize().multiplyScalar(len / n); p = seat(p.clone().add(g), off * (.4 + .6 * i / n)); } tp.push(...chain(head, o, r0, r1, .0030)); };
    if (!F) {
      const wh = V(.012, 1.806, .050), N = 420; if (!BG) for (let i = 0; i < N; i++) { const y = 1 - 2 * (i + .5) / N, a = i * 2.39996, r = Math.sqrt(1 - y * y), u = V(Math.sin(a) * r, y, -Math.cos(a) * r), p = u.clone().multiply(hr).add(hc), an = Math.atan2(u.x, -u.z); if (p.y < line(an) + .006) continue;
        const top = ss(1.74, 1.80, p.y), front = ss(.3, -.6, u.z), j = V(rn() - .5, rn() - .5, rn() - .5).multiplyScalar(.28); strand(p, (q, t) => { const g = q.clone().sub(wh); g.normalize().add(V(.85 * front, -.55 - t * .5, -.12 * front)).add(j); return g; }, (.030 + .022 * top + .024 * front) * (.85 + rn() * .3), .0060, .0007, .006 + .007 * top); }
    } else { // hai lọn mái rẽ ngôi, ôm má, thon đều về ngọn
      const Q = [[.006, 1.793, -.050], [.034, 1.780, -.068], [.060, 1.746, -.058], [.0745, 1.702, -.040], [.0760, 1.655, -.036], [.0700, 1.612, -.042], [.0655, 1.585, -.048]];
      for (const s of S2) for (let i = 0; i < 9; i++) { const w = i / 8 - .5, c = new THREE.CatmullRomCurve3(Q.map(([x, y, z], k) => V(s * x, y - w * .010 * (k < 3 ? 1 : 0), z + w * .015 * Math.sin(Math.min(1, k / 3) * 1.57) * (1 - Math.max(0, k - 4) * .30)))), o = []; for (let k = 0; k <= 16; k++) { const p = c.getPoint(k / 16 * (1 - Math.abs(w) * .16)); o.push((k < 11 ? seat(p, .0085 + .002 * Math.cos(w * 3)) : p).toArray()); } tp.push(...chain(head, o, .0040, .0007, .0030)); }
    }
    const fHair = field(tp, { mod: (q, x, y, z) => q > .03 ? q : q - .0012 * n3(Math.atan2(x, z - .03) * 26, y * 14, F ? z * 30 : 3) });
    // râu: các dải song song, thon về ngọn
    const bp = [], on = (x, y, o = .0004) => [x, y, zAt(fHead, x, y) - o];
    if (BG) { for (const s of S2) for (let i = 0; i < 7; i++) { const w = i / 6, c = new THREE.CatmullRomCurve3([on(s * .0015, 1.6330 - w * .0060, .0008), on(s * .0120, 1.6312 - w * .0062, .0026), on(s * .0235, 1.6235 - w * .0050, .0026), on(s * .0315, 1.6090 - w * .0020, .0022), on(s * .0345, 1.5950, .0025)].map(p => V(...p))), o = []; for (let k = 0; k <= 14; k++) o.push(c.getPoint(k / 14 * (.80 + .20 * Math.sin(w * 3.14))).toArray()); bp.push(...chain(head, o, .0017, .0004, .0012)); }
      for (let i = 0; i < 13; i++) { const w = (i / 12 - .5) * 2, r0 = on(w * .0125, 1.5860 - (1 - w * w) * .003, .0006), c = new THREE.CatmullRomCurve3([V(...r0), V(w * .0125, 1.572, r0[2] - .0035 + w * w * .003), V(w * .0085, 1.553, -.0965 + w * w * .004), V(w * .002, 1.527 + w * w * .012, -.0900)]), o = []; for (let k = 0; k <= 12; k++) o.push(c.getPoint(k / 12).toArray()); bp.push(...chain(head, o, .0021, .0005, .0016)); } }
    const fBrow = BG && field(bp, { pad: .004 });

    // ---- xuất lưới ----
    const all = [fShirt, fPants, fWrap, fFeet, fHead, fHair, ...fHands], put = (f, cell, mat, color, o = {}) => skinned(root, surface(f, cell, { bones, color, ao: all, ...o }), mat, skel);
    const W1 = new THREE.Color(0xffffff), slab = (f, off, cut) => field(f.prims, { mod: (q, x, y, z) => Math.max(fold(q, x, y, z) - off, cut(x, y, z)) }), fab = fabric(...d.fab);
    put(fShirt, .0075, fab, (c) => c.copy(W1), { uvk: d.fuv, tris: 11000, aoH: [.02, .07] });
    const hem = F ? .674 : .752, cuff = (x, y) => { const ax = Math.abs(x); return Math.max(.235 - ax, 0) + Math.abs((ax - y) * .707 + (1.40 - sh) * .707 - (BG ? .292 : .294)) - .011; };
    put(slab(fShirt, .0032, (x, y, z) => { const fr = z > 0 ? .02 : 0, body = Math.max(Math.abs(x) - .24, 0); let c = Math.max(Math.abs(y - hem) - (F ? .017 : .010), body); c = Math.min(c, cuff(x, y));
      if (F) { const q = 1.462 - y, a = Math.abs(x + .058 - q * .37) * .93 - .012, b = Math.abs(x - .058 + q * .37) * .93 - .012; c = Math.min(c, Math.max(a, 1.02 - y, y - 1.48, fr), Math.max(b, 1.305 - y, y - 1.48, fr), Math.max(Math.abs(x) - .058 + q * .37, 1.305 - y, y - 1.48, fr)); }
      else if (!BG) { c = Math.min(c, Math.max(Math.abs(x) - .0125, y - 1.46, fr)); for (const s of S2) c = Math.min(c, Math.max(Math.abs(x - s * .088) - .032, Math.abs(y - .872) - .034, fr)); } return c; }), .0052, M.cloth,
      (c, x, y, z) => { c.set(d.trim); if (F && z < 0 && y > 1.31 && Math.abs(x) < .046 - (1.462 - y) * .37) c.set(0xe8dcc8); if (F && y < .73) c.multiplyScalar(Math.abs(Math.abs(y - hem) - .010) < .0022 ? .55 : 1); }, { uvk: 12, tris: 7000, ao: [fHead] });
    put(fPants, .0080, M.cloth, (c) => c.set(d.pants), { uvk: 9, tris: 8000, aoH: [.02, .07] }); put(fWrap, .0055, BG ? M.leather : M.cloth, (c) => c.set(d.wrap), { uvk: 12, tris: 5000 });
    const cSkin = new THREE.Color(d.skin), nailC = cSkin.clone().lerp(new THREE.Color(0xf0c0b0), .5), warm = (c, x, y, z, a) => { c.copy(cSkin).multiplyScalar(1 + .07 * n3(x * 60, y * 60, z * 60)); c.lerp(BLUSH, a); };
    put(fFeet, .0040, M.skin, (c, x, y, z) => warm(c, x, y, z, .06), { tris: 5000 }); for (const f of fHands) put(f, .0032, M.skin, (c, x, y, z) => warm(c, x, y, z, .06 * ss(.85, .7, y)), { aoH: [.008, .035], tris: 4500 });
    put(fHead, .0016, faceMat(fs, d.skin, d.hair), (c) => c.copy(W1), { aoH: [.006, .022], aoK: .5, front: 1, tris: 26000 });
    put(fHair, .0022, M.hair, (c, x, y, z) => c.set(d.hair).multiplyScalar(1 + .35 * n3(x * 70, y * 14, z * 70)), { uvk: 7, uvr: .5, aoH: [.006, .02], aoK: .6, ao: [fHair], tris: 20000 }); if (BG) put(fBrow, .00085, M.hair, (c) => c.set(d.hair), { ao: [], uvk: 10, tris: 7000 });
    for (const s of S2) { const g = new THREE.SphereGeometry(er, 28, 20), p = g.attributes.position, uv = g.attributes.uv; for (let i = 0; i < p.count; i++) uv.setXY(i, .5 + p.getX(i) / er * .475, .5 + p.getY(i) / er * .475); const m = new THREE.Mesh(g, M.eye); m.position.set(s * ex, hy, ez).sub(V(0, 1.52, .005)); head.add(m); }
    if (F) { const l = []; for (const s of S2) { const p = []; for (let i = 0; i <= 12; i++) { const u = (i / 12 * 2 - 1) * .99, x = u * lw, y = fs.up(u) + .0002, X = x * Math.cos(fs.tilt) - y * Math.sin(fs.tilt), Y = x * Math.sin(fs.tilt) + y * Math.cos(fs.tilt); p.push(V(s * (ex + X), hy + Y - 1.52, ez - .005 - Math.sqrt(Math.max(0, (er + .0021) ** 2 - X * X - Y * Y)))); } p.push(p[12].clone().add(V(s * .0030, .0018, .0030))); l.push(T(limb(p, .00035, .0009, 26, 6), 0x140a08)); } const m = new THREE.Mesh(merge(l), M.hair); head.add(m); }
    // đai lưng, quai túi: bám sát theo hình áo
    put(slab(fShirt, .0115, (x, y, z) => Math.max(Math.abs(y - 1.015 + z * .08) - .036 + .0035 * rg(x * 6, y * 70 + Math.sin(x * 9) * .7, z * 6), Math.abs(x) - .2)), .0060, M.cloth, (c) => c.set(d.sash), { uvk: 10, tris: 4000 });
    const strap = (x, y) => Math.abs(Math.abs(x) - .106 + (y - 1.3) * .06) - .0145;
    if (!BG) put(slab(fShirt, .0105, (x, y) => Math.max(strap(x, y), 1.13 - y, y - 1.52)), .0050, M.leather, (c, x, y) => c.set(d.bag).multiplyScalar(Math.abs(strap(x, y) + .0035) < .0014 ? 1.9 : .75), { uvk: 8, tris: 5000 });
    const sole = []; for (const l of L) sole.push(...foot(l)); const footCut = (q, x, y, z) => { const ax = Math.abs(x) - .13; return Math.min(Math.abs(z + .065 + Math.abs(ax) * .3) - .0085, Math.max(Math.abs(y - .085) - .008, 0), Math.max(Math.abs(z + .02) - .006, .05 - y)); };
    put(field(sole, { mod: (q, x, y, z) => Math.max(q - .0042, footCut(q, x, y, z), y - .1) }), .0040, M.leather, (c) => c.set(0x4a2a16), { ao: [], tris: 3000 });
    const rig = (b, l, mat) => { const m = new THREE.Mesh(merge(l), mat); m.castShadow = m.receiveShadow = true; b.add(m); return m; };
    for (const l of L) { const s = new THREE.Shape(); s.moveTo(-.032, .072); s.quadraticCurveTo(0, .088, .032, .072); s.quadraticCurveTo(.036, .0, .050, -.09); s.quadraticCurveTo(.048, -.165, 0, -.172); s.quadraticCurveTo(-.048, -.165, -.050, -.09); s.quadraticCurveTo(-.036, 0, -.032, .072); const g = new THREE.ExtrudeGeometry(s, { depth: .013, bevelSize: .004, bevelThickness: .004, bevelSegments: 2, curveSegments: 10 }); g.rotateX(Math.PI / 2); g.translate(0, -.067, 0); rig(l.t, [T(g, 0x3a2214)], M.leather); }
    // cúc áo: đặt đúng trên mặt vải
    const nut = (b, y0, x, y, r, c) => { const z = zAt(fShirt, x, y); rig(b, [T(ball(r, [1, 1, .55], 10), c, mtx([x, y - y0, z - .004]))], BG || F ? M.metal : M.bone); };
    if (!BG && !F) { for (const y of [1.40, 1.32, 1.24, 1.16]) nut(chest, 1.2, 0, y, .0075, 0x2e1c10); nut(hips, .92, 0, .93, .0075, 0x2e1c10); nut(hips, .92, 0, .85, .0075, 0x2e1c10); }
    // băng cổ tay
    for (const a of A) { const r = []; if (BG) { r.push(T(lathe([[.031, -.215], [.034, -.216], [.036, -.205], [.040, -.15], [.047, -.10], [.050, -.092], [.047, -.090]], 28), GOLD)); for (const y of [-.208, -.098]) r.push(T(new THREE.TorusGeometry(y < -.15 ? .036 : .0485, .0035, 8, 28), 0x7a5424, mtx([0, y, 0], [1.571, 0, 0]))); } else for (let i = 0; i < (F ? 3 : 6); i++) r.push(T(new THREE.TorusGeometry((F ? .0275 : .0290) + i * .0013, F ? .0032 : .0058, 8, 24), F ? 0xc8923a : i % 2 ? 0x8a2620 : 0xa8322a, mtx([0, -.214 + i * (F ? .013 : .0092), 0], [1.571 + Math.sin(i * 2.3) * .1, Math.cos(i * 1.7) * .08, 0]))); rig(a.f, r, BG || F ? M.metal : M.cloth); }

    this.extras(d, rig, put, fShirt, fold, F, BG, L, fWrap);
    // ---- khăn quấn cổ: ba vòng vải mềm có nếp ----
    const loops = []; for (let i = 0; i < 3; i++) { const n = 22, R = .070 + i * .007 + BG * .004 - F * .006, o = []; for (let k = 0; k <= n; k++) { const a = k / n * 6.2832; o.push([Math.sin(a) * R * 1.12, 1.478 - i * .019 - Math.cos(a) * (.010 + i * .007) + .003 * Math.sin(a * 3 + i * 2), .010 - Math.cos(a) * R]); } loops.push(...chain(chest, o, .0195 - i * .0015, .0195 - i * .0015, .010)); } loops.push(ell(chest, [.030, 1.476, .098], [.026, .020, .020], .012));
    const fSc = field(loops, { mod: (q, x, y, z) => { if (Math.abs(q) > .03) return q; const r = Math.hypot(x, z - .01) + .01; return q - .0045 * rg(x / r * 2.0, y * 48 + Math.sin(x * 22) * .7, (z - .01) / r * 2.0); } }); put(fSc, .0050, fabric('#17121a', '#' + new THREE.Color(d.scarf).getHexString(), 'check', .9), (c) => c.copy(W1), { uvk: 7, tris: 7000, ao: [fSc, fHead, fShirt], aoH: [.012, .04] });
    const sm = this.r1 = new Ribbon(.135, d.scarf, M.scarf), s2 = this.r2 = new Ribbon(.115, d.scarf, M.scarf); chest.add(sm.m, s2.m);
    this.b1 = new Ribbon(.062, d.sash, M.cloth, 2, 10); this.b2 = new Ribbon(.055, d.sash, M.cloth, 2, 10); for (const r of [this.b1, this.b2]) { r.g.setAttribute('color', new THREE.BufferAttribute(new Float32Array(r.g.attributes.position.count * 3).fill(1), 3)); hips.add(r.m); }
    for (const l of [...A, ...L]) l.u.rotation.z = 0;
    head.scale.setScalar(1.05); head.position.y -= .026 + F * .006; this.ph = 0; this.blend = { run: 0, jump: 0, slide: 0, fall: 0 };
  }

  extras(d, rig, put, fShirt, fold, F, BG, L, fWrap) {
    const { head, chest, hips } = this, H = (y) => y - 1.52, C = (y) => y - 1.2;
    // nút thắt đai
    rig(hips, [T(ball(.026, [1.1, 1, .8]), d.sash, mtx([.1, .09, -.092])), T(ball(.02, [1.4, .8, .8]), d.sash, mtx([.125, .105, -.078], [0, 0, .5])), T(ball(.02, [1.3, .8, .8]), d.sash, mtx([.078, .108, -.1], [0, 0, -.5]))], M.cloth);
    if (d.hat === 'non') { // nón lá
      const g = new THREE.Group(); g.position.set(0, H(1.742), .014); g.rotation.x = .10; head.add(g); const R = .375, h = .205, pr = []; for (let i = 0; i <= 14; i++) { const q = i / 14; pr.push(new THREE.Vector2(Math.max(.002, q * R), h * (1 - q) - Math.sin(q * 3.14) * .007)); }
      const cone = new THREE.LatheGeometry(pr, 64); const p = cone.attributes.position; for (let i = 0; i < p.count; i++) { const a = Math.atan2(p.getZ(i), p.getX(i)); p.setY(i, p.getY(i) + Math.sin(a * 16) * .0022 * Math.hypot(p.getX(i), p.getZ(i)) / R); } cone.computeVertexNormals(); const m = new THREE.Mesh(cone, M.hat); m.castShadow = m.receiveShadow = true; g.add(m);
      const r = []; for (let i = 1; i <= 15; i++) { const q = i / 15; r.push(T(new THREE.TorusGeometry(q * R + .001, i === 15 ? .0055 : .0017, 5, 56), i === 15 ? 0xa87434 : 0xc99a50, mtx([0, h * (1 - q) - Math.sin(q * 3.14) * .007 + .001, 0], [1.571, 0, 0]))); } r.push(T(ball(.012, [1, .7, 1]), 0xb8863c, mtx([0, h, 0]))); rig(g, r, M.bone);
      const st = []; for (const s of [-1, 1]) st.push(T(limb([V(s * .110, .128, .0), V(s * .090, .0, -.004), V(s * .078, -.085, -.012), V(s * .056, -.142, -.032), V(s * .030, -.177, -.058), V(-s * .001, -.186, -.064)], .0024, .0024, 44, 7), d.scarf)); rig(g, st, M.cloth);
    }
    if (d.hat === 'hair') { // tóc đuôi ngựa + trâm hoa
      this.pt = []; let p = head, pos = [0, H(1.783), .114]; const n = 5; for (let i = 0; i < n; i++) { const b = new THREE.Group(); b.position.set(...pos); p.add(b); this.pt.push(b); const r0 = [.022, .036, .040, .034, .023][i], r1 = [.036, .040, .034, .023, .006][i]; const l = [T(limb([V(0, .01, 0), V(0, -.055, .004), V(0, -.108, 0)], r0 * .8, r1 * .8, 6, 12), d.hair)]; for (let k = 0; k < 18; k++) { const a = k * 2.4 + i * .35, e = a + .35, q = .62 + .38 * ((k * 7) % 5) / 4; l.push(T(limb([V(Math.cos(a) * r0 * q, .004, Math.sin(a) * r0 * q), V(Math.cos(a + .17) * (r0 + r1) * .52 * q, -.05, Math.sin(a + .17) * (r0 + r1) * .52 * q), V(Math.cos(e) * r1 * q, -.104 - (i === 4 ? k % 4 * .012 : 0), Math.sin(e) * r1 * q)], .0088, i === 4 ? .0015 : .0088, 5, 5), k % 3 ? d.hair : 0x2a1c18)); } rig(b, l, M.hair); p = b; pos = [0, -.1, 0]; }
      const fl = [T(new THREE.TorusGeometry(.024, .008, 8, 20), d.scarf, mtx([0, H(1.780), .114], [1.3, 0, 0]))]; for (const [x, y, z, s] of [[.080, 1.752, .000, .85], [.085, 1.728, .014, .6]]) { for (let i = 0; i < 5; i++) { const a = i * 1.257; fl.push(T(ball(.014 * s, [1, 1.3, .45], 8), 0xd8707e, mtx([x + .006, H(y) + Math.cos(a) * .016 * s, z + Math.sin(a) * .016 * s], [a, 1.571, 0]))); } fl.push(T(ball(.008 * s, 1, 8), 0xffd050, mtx([x + .012, H(y), z]))); } rig(head, fl, M.cloth);
    }
    if (BG) { // mũ trụ + giáp vảy
      const g = new THREE.Group(); g.position.set(0, H(1.728), .014); g.scale.set(.86, .96, .98); head.add(g); const go = 0xa67a36, dk = 0x553616, l = [T(lathe([[.112, 0], [.116, .012], [.113, .024], [.112, .05], [.1, .085], [.078, .115], [.045, .138], [.026, .146], [.024, .16], [.034, .168], [.02, .184], [.012, .22], [0, .225]], 40), go), T(new THREE.TorusGeometry(.116, .009, 8, 40), go, mtx([0, .012, 0], [1.571, 0, 0]))];
      for (let i = 0; i < 8; i++) { const a = i * .785; l.push(T(limb([V(Math.cos(a) * .115, .02, Math.sin(a) * .115), V(Math.cos(a) * .104, .082, Math.sin(a) * .104), V(Math.cos(a) * .05, .138, Math.sin(a) * .05)], .006, .003, 8, 6), dk), T(ball(.008, 1, 8), 0xfff0c0, mtx([Math.cos(a + .39) * .118, .013, Math.sin(a + .39) * .118]))); }
      for (const s of S2) l.push(T(limb([V(s * .012, .05, -.115), V(s * .05, .075, -.125), V(s * .085, .13, -.115), V(s * .07, .175, -.1)], .013, .003, 12, 8), go)); l.push(T(ball(.018, [1, 1.2, .6]), 0x9c1822, mtx([0, .055, -.115])));
      for (let r = 0; r < 3; r++) for (let i = 0; i < 11; i++) { const a = -.95 + i * .19 + (r % 2) * .095 - 0; const R = .114 + r * .009; l.push(T(ball(.022, [1, 1.35, .35], 8), r % 2 ? go : 0x94662a, mtx([Math.sin(a * 1.75) * R, -.02 - r * .03, Math.cos(a * 1.75) * R], [-.25, a * 1.75, 0]))); } rig(g, l, M.metal);
      this.pl = []; let p = g, q = [0, .215, 0]; for (let i = 0; i < 4; i++) { const b = new THREE.Group(); b.position.set(...q); p.add(b); this.pl.push(b); const f = []; for (let k = 0; k < 6; k++) { const a = k * 1.05; f.push(T(limb([V(0, 0, 0), V(Math.cos(a) * .018, .03, Math.sin(a) * .018), V(Math.cos(a) * .014 * (1 - i * .2), .07, Math.sin(a) * .014)], .011 - i * .0015, .004, 6, 5), 0xa81a22)); } rig(b, f, M.hair); p = b; q = [0, .052, 0]; }
      const scale = (q0, x, y, z) => { const a = Math.atan2(z, x) * 11, row = y * 30, ro = Math.floor(row), u = a + (ro & 1) * .5, fx = u - Math.floor(u) - .5, fy = row - ro; const edge = fy + fx * fx * 2.4; return .010 * (1 - Math.min(1, Math.abs(edge % 1))) * (edge < 1 ? 1 : .3); };
      const arm = field(fShirt.prims, { mod: (q, x, y, z) => Math.max(fold(q, x, y, z) - .013 - (Math.abs(q) < .05 ? scale(q, x, y, z) : 0), 1.06 - y, y - 1.445, Math.abs(x) - .162 + Math.max(0, y - 1.38) * .4) });
      put(arm, .0048, M.metal, (c, x, y, z) => { c.set(go).multiplyScalar(.62 + .5 * (y * 30 - Math.floor(y * 30))); }, { uvk: 6, tris: 16000, aoH: [.01, .05] });
      put(field(fWrap.prims, { mod: (q, x, y, z) => { const cx = Math.abs(x) - .13; return Math.max(q - .0095 - .004 * ss(.012, .0, Math.abs(cx)), z + .012, y - .47, .17 - y); } }), .0050, M.metal, (c, x, y, z) => c.set(Math.abs(y - .455) < .012 || y < .185 ? dk : go), { uvk: 6, tris: 3500 });
      for (const a of [this.aL, this.aR]) { const l2 = []; for (let i = 0; i < 4; i++) l2.push(T(lathe([[0, .056], [.035, .05], [.065, .028], [.082, -.004], [.086, -.012], [.08, -.012], [.06, .02], [0, .046]], 24), i % 2 ? 0x94662a : go, mtx([a.s * (.008 + i * .003), .032 - i * .038, 0], [0, 0, a.s * .16], [1 - i * .03, 1, 1.02 - i * .03]))); l2.push(T(ball(.017, 1, 10), 0x9c1822, mtx([a.s * .076, .04, 0]))); rig(a.u, l2, M.metal); }
      for (const l2 of L) { const r = []; for (let i = 0; i < 4; i++) for (let k = 0; k < 4; k++) { const a = l2.s * (-.75 + k * .5); r.push(T(ball(.034, [1, 1.1, .28], 8), (i + k) % 2 ? go : 0x94662a, mtx([Math.sin(a) * (.112 + i * .004) * l2.s * l2.s, -.03 - i * .038, -Math.cos(a) * (.112 + i * .004)], [-.12, -a, 0]))); } rig(l2.u, r, M.metal); }
      rig(chest, [T(cyl(.05, .05, .016, 28), go, mtx([0, C(1.31), -.128], [1.45, 0, 0])), T(new THREE.TorusGeometry(.05, .007, 8, 28), dk, mtx([0, C(1.31), -.137], [-.12, 0, 0])), T(ball(.018, [1, 1, .6]), 0x9c1822, mtx([0, C(1.31), -.139]))], M.metal);
      // kiếm sau lưng
      const sw = new THREE.Group(); sw.position.set(0, C(1.27), .15); sw.rotation.z = .72; chest.add(sw); rig(sw, [T(block(.044, .52, .02, .008), 0x5a1a1a, mtx([0, -.06, 0])), T(block(.013, .17, .024, .005), 0x2a1810, mtx([0, .3, 0]))], M.leather); rig(sw, [T(block(.052, .03, .028, .006), go, mtx([0, .19, 0])), T(block(.052, .04, .028, .006), go, mtx([0, -.31, 0])), T(block(.1, .018, .03, .006), go, mtx([0, .215, 0])), T(ball(.02, 1, 10), go, mtx([0, .39, 0]))], M.metal);
    } else { // túi da, chiếu cuộn, bầu nước
      const b = chest, y0 = 1.27, sack = field([box(b, [0, y0 - .02, .165], [.112, .135, .058], .04, .03), ell(b, [0, y0 - .085, .19], [.105, .075, .055], .04), ...S2.map(s => box(b, [s * .118, y0 - .07, .16], [.03, .055, .038], .02, .012))], { mod: (q, x, y, z) => q - .0035 * Math.sin(x * 60 + y * 40) * Math.sin(y * 55 + z * 30) });
      const flap = field([box(b, [0, y0 + .065, .172], [.12, .062, .066], .035, .02), box(b, [0, y0 + .0, .222], [.108, .06, .014], .012, .03)]);
      const bc = new THREE.Color(d.bag); put(sack, .0055, M.leather, (c) => c.copy(bc), { tris: 5000, ao: [sack, flap, fShirt], uvk: 5 }); put(flap, .0050, M.leather, (c, x, y, z) => { c.copy(bc).multiplyScalar(.72); if (Math.abs(Math.abs(x) - .098) < .0035 && z > .2) c.multiplyScalar(2.0); }, { tris: 4000, ao: [sack, flap, fShirt], uvk: 5 });
      const st = [], me = []; for (const s of S2) { st.push(T(block(.02, .15, .008, .003), 0x3a2010, mtx([s * .055, C(y0 - .045), .240], [.07, 0, 0])), T(block(.022, .035, .012, .004), 0x3a2010, mtx([s * .118, C(y0 - .03), .2]))); me.push(T(new THREE.TorusGeometry(.014, .0035, 6, 14), 0xd8a850, mtx([s * .055, C(y0 - .055), .247], [.07, 0, 0], [1, 1.2, 1])), T(ball(.006, 1, 8), 0xd8a850, mtx([s * .118, C(y0 - .04), .208]))); }
      for (const x of [-.085, .085]) st.push(T(new THREE.TorusGeometry(.053, .0065, 6, 20), 0x3a2010, mtx([x, C(1.425), .168], [0, 1.571, 0]))); rig(b, st, M.leather); rig(b, me, M.metal);
      const ro = [T(cyl(.049, .049, .31, 24), F ? 0x7e303c : 0xa8925f, mtx([0, C(1.425), .168], [0, 0, 1.571]))]; for (const s of S2) for (let i = 0; i < 4; i++) ro.push(T(new THREE.TorusGeometry(.009 + i * .0115, .0052, 6, 20), i % 2 ? 0x8a6a3a : 0xe0cc98, mtx([s * .155, C(1.425), .168], [0, 1.571, 0]))); rig(b, ro, M.cloth);
      const gd = this.gourd = new THREE.Group(); gd.position.set(-.155, .03, .055); hips.add(gd); rig(gd, [T(lathe([[0, -.15], [.03, -.146], [.05, -.12], [.053, -.1], [.042, -.075], [.022, -.058], [.027, -.042], [.03, -.03], [.024, -.014], [.011, -.004], [.011, .006], [0, .008]], 22), 0xc8792c)], M.bone); rig(gd, [T(cyl(.008, .011, .022, 10), 0x5a3218, mtx([0, .014, 0])), T(new THREE.TorusGeometry(.0235, .005, 6, 18), d.scarf, mtx([0, -.057, 0], [1.571, 0, 0])), T(limb([V(0, -.05, .02), V(.012, 0, .03), V(.03, .05, .0)], .003, .003, 8, 5), d.scarf)], M.cloth);
    }
  }

  update(dt, st, speed, t) { // st: idle|run|jump|slide|fall|dead
    const B = this.blend, k = 1 - Math.exp(-dt * 13); for (const n of ['run', 'jump', 'slide', 'fall']) B[n] += ((st === n ? 1 : 0) - B[n]) * k;
    this.ph += dt * (7.2 + speed * .38); const p = this.ph, r = B.run, j = B.jump, s = B.slide, f = B.fall, id = Math.max(0, 1 - r - j - s - f), mix = (a, b, c, d, e) => a * r + b * j + c * s + d * f + e * id, sn = Math.sin(p), br = Math.sin(t * 2.2);
    const L = (o, ph, side) => { const q = Math.sin(ph), kn = Math.max(0, Math.sin(ph - 1.75));
      o.u.rotation.x = mix(q * .98 + .22, side < 0 ? 1.45 : -.35, side < 0 ? .62 : .5, Math.sin(t * 13 + side) * .7, side * .04 + .03); o.f.rotation.x = -mix(.22 + kn * 1.75, side < 0 ? 1.5 : 1.0, side < 0 ? .2 : 1.1, .7 + .4 * Math.sin(t * 15 + side), .07);
      o.t.rotation.x = mix(-.15 + q * .35 - kn * .5, -.5, .2, -.4, .04); o.u.rotation.z = mix(0, side * .08, side * .12, side * .3, side * .07); o.t.rotation.z = -o.u.rotation.z * id; o.u.rotation.y = -side * .16 * id; };
    L(this.lL, p, -1); L(this.lR, p + Math.PI, 1);
    const A = (o, ph, side) => { const q = Math.sin(ph); o.u.rotation.x = mix(q * 1.0 - .12, side < 0 ? -.7 : 1.9, side < 0 ? -.9 : .7, 2.7 + .4 * Math.sin(t * 17 + side), .04 + br * .03); o.f.rotation.x = mix(1.45 + q * .35, .9, .5, .4, .32); o.u.rotation.z = mix(side * .17, side * .75, side * .8, side * .5, side * .2); o.f.rotation.z = -side * .12 * (r + id); o.h.rotation.x = mix(-q * .25, .3, .3, 0, .05); };
    A(this.aL, p + Math.PI, -1); A(this.aR, p, 1);
    this.hips.position.y = mix(.9 + Math.abs(Math.cos(p)) * .085, .95, .24, .92, .903 + br * .004); this.hips.rotation.x = mix(-.14, -.1, .95, .2, 0); this.hips.rotation.y = sn * .18 * r; this.hips.rotation.z = Math.cos(p) * .05 * r;
    this.spine.rotation.set(mix(-.07, -.09, -.13, .05, 0), -sn * .15 * r, -Math.cos(p) * .04 * r); this.chest.rotation.set(mix(-.09, -.09, -.12, .05, br * .016), -sn * .23 * r, 0); this.head.rotation.set(mix(.22, .2, -.55, -.3, br * .01), sn * .18 * r + id * Math.sin(t * .7) * .14, id * Math.sin(t * .53) * .03);
    // vải, tóc, phụ kiện
    const wind = Math.min(1, .1 + (r + j + s + f)), sp = 9 + speed * .3, lift = f * .8 - j * .12;
    const tail = (ox, len, ph) => (q) => { const h = q * len; return [ox + Math.sin(q * 4 - t * sp * .7 + ph) * .11 * q * (.25 + .75 * wind), .255 - h * (1 - wind) * .95 - q * q * .12 * wind + Math.sin(q * 5.2 - t * sp + ph) * .10 * q * wind + q * lift, .10 + (1 - wind) * Math.min(1, q * 7) * .17 + h * wind * .95, .75 + q * .4]; };
    this.r1.set(tail(.03, .66 + .26 * wind, 0)); this.r2.set(tail(-.05, .5 + .24 * wind, 1.3));
    const bow = (ox, len, ph) => (q) => [ox + q * .02 + Math.sin(q * 3 - t * sp + ph) * .03 * q * wind, .08 - q * len * (1 - wind * .55) + Math.sin(q * 4 - t * sp + ph) * .02 * q * wind, -.105 - Math.sin(q * 2.2) * .028 * (1 - wind) + q * wind * len * .3, 1 + q * .3]; this.b1.set(bow(.108, .27, 0)); this.b2.set(bow(.085, .22, 1));
    const sway = Math.sin(p * 2); if (this.pt) this.pt.forEach((b, i) => { b.rotation.x = i ? -.13 * wind + Math.sin(p * 2 - i * .8) * .12 * wind : -1.05 * wind - .35 + sway * .12 * r; b.rotation.z = Math.sin(p - i * .6) * .14 * wind + Math.sin(t * 1.4 - i * .5) * .03 * id; });
    if (this.pl) this.pl.forEach((b, i) => { b.rotation.x = (i ? .28 : .2) + wind * .2 + Math.sin(p * 2 - i) * .1 * wind; }); if (this.gourd) { this.gourd.rotation.x = -.3 * wind + Math.sin(p * 2) * .3 * r - this.hips.rotation.x * s; this.gourd.rotation.z = Math.sin(p) * .15 * r - .12; }
  }
}
