// Khuôn mặt kiểu hoạt hình (mắt to, nét mềm): mặt cong liền theo tiết diện, và lớp vẽ (mày, môi, mí) dùng chung đúng những đường cong đó
import * as THREE from 'three';
import { shape, ell, cap, chain, n3, ss } from './sculpt.js';
const S2 = [-1, 1], exp = Math.exp;
// nội suy trơn qua các mốc [y, giá trị] (y giảm dần)
const curve = (T) => { const n = T.length, m = T.map((_, i) => { const a = T[Math.max(0, i - 1)], b = T[Math.min(n - 1, i + 1)]; return (b[1] - a[1]) / (b[0] - a[0]); }); return (y) => { if (y >= T[0][0]) return T[0][1] + m[0] * Math.min(.02, y - T[0][0]); if (y <= T[n - 1][0]) return T[n - 1][1]; let i = 1; while (T[i][0] > y) i++; const [a, p] = T[i - 1], [b, q] = T[i], h = b - a, t = (y - a) / h, t2 = t * t, t3 = t2 * t; return (2 * t3 - 3 * t2 + 1) * p + (t3 - 2 * t2 + t) * h * m[i - 1] + (3 * t2 - 2 * t3) * q + (t3 - t2) * h * m[i]; }; };
const smax = (a, b, k) => { const h = Math.max(0, k - Math.abs(a - b)); return Math.max(a, b) + h * h / (4 * k); };

export function faceSpec(F, BG) {
  // Đôi mắt lớn và gò má mềm hơn để gần hình ảnh hoạt hình trong concept.
  const f = { F, BG, hy: 1.6820, er: .0215 - BG * .002, ex: .0350, ez: -.0600 - BG * .002, lw: .0232 + F * .0012 - BG * .0025, lu: .0098 + F * .0016 - BG * .0020, ll: .0078 + F * .0008 - BG * .0014, tilt: .08 + F * .05, my: 1.6235 - BG * .004, mw: .0268 - F * .0040, chin: 1.5835 + F * .002 - BG * .010 };
  f.up = (u) => f.lu * (1 - Math.pow(Math.min(1, Math.abs(u)), 2.3)); f.lo = (u) => -f.ll * (1 - u * u);
  const lu = (F ? .0070 : .0054), ll = (F ? .0088 : .0074) + BG * .0006;
  f.mouth = (x) => { const u = Math.min(1, Math.abs(x) / f.mw); return f.my + (.0062 - BG * .0030) * u * u * u - .0007 * exp(-u * u * 30); };
  f.lipU = (x) => { const u = Math.min(1, Math.abs(x) / f.mw); return f.mouth(x) + lu * Math.pow(1 - u, .85) * (1 + .35 * u) - .0011 * exp(-u * u * 45); };
  f.lipL = (x) => { const u = Math.min(1, Math.abs(x) / (f.mw * .96)); return f.mouth(x) - ll * Math.pow(1 - u * u, .8); };
  // lông mày: đường tâm và bề dày theo t (0 trong, 1 ngoài)
  f.brow = (t) => ({ x: .0125 + .0430 * t, y: f.hy + (F ? .0272 : .0248 - BG * .0045) - BG * .001 + (F ? .0062 : .0046) * Math.sin(Math.min(1, t * 1.02) * 2.15) - .0040 * t * t, h: (F ? .0030 : .0050 + BG * .0002) * Math.pow(Math.sin(Math.min(1, t * 1.25 + .28) * 1.571), .8) * (1 - .86 * t * t) });
  return f;
}

export function facePrims(f, head, chest) {
  const { F, BG, hy, er, ex, ez, lw } = f, g = (a, b) => exp(-a * a - b * b);
  const W = curve([[1.775, .0665], [1.745, .0715], [1.715, .0725], [1.690, .0712], [1.668, .0715], [1.645, .0692 - F * .0012], [1.622, .0635 - F * .0040 + BG * .002], [1.600, .0540 - F * .0060 + BG * .005], [1.582, .0440 - F * .0080 + BG * .006], [1.565, .0350 - F * .0080 + BG * .007]]);
  const Z = curve([[1.780, -.0670], [1.755, -.0815], [1.730, -.0882], [1.708, -.0912 - (1 - F) * .0012 - BG * .0008], [1.688, -.0872], [1.665, -.0880], [1.642, -.0925], [1.620, -.0945], [1.602, -.0905], [1.584, -.0915 - (1 - F) * .0010], [1.565, -.0890]]);
  const zc = .004, dMain = (x, y, z) => {
    if (Math.abs(x) > .13 || y > 1.88 || y < 1.47 || z > .16 || z < -.18) return Math.max(Math.abs(x) - .08, y - 1.79, 1.55 - y, z - .08, -.1 - z, .02);
    const ax = Math.abs(x), a = W(y), b = z < zc ? zc - Z(y) : .085, u = ax / a, v = Math.abs(z - zc) / b, n = 2.25, q = Math.pow(Math.pow(u, n) + Math.pow(v, n) + 1e-9, 1 / n);
    let d = (q - 1) / Math.max(1e-6, Math.hypot(Math.pow(u, n - 1) / a, Math.pow(v, n - 1) / b) / Math.pow(q, n - 1));
    if (z < -.02) { const w = ss(-.02, -.05, z);
      d += w * (.0092 * g((ax - .0290) / .0270, (y - hy - .001) / .0165) // hốc mắt
        + .0014 * g((ax - .052) / .012, (y - 1.622) / .014) * BG // hõm má
        - .0034 * g((ax - .046) / .018, (y - 1.648) / .014) // gò má
        - (.0018 - F * .0014 + BG * .0010) * g((ax - .030) / .022, (y - 1.7085) / .0065) // cung mày
        - .0012 * g(ax / .012, (y - 1.580) / .008) + .0011 * g(ax / .0030, (y - 1.6355) / .0045) // cằm, nhân trung
        + .0014 * g(ax / .014, (y - 1.6085) / .0040)); // rãnh dưới môi
      if (Math.abs(y - f.my) < .02 && ax < .032) { const m = f.mouth(x), U = f.lipU(x), Lw = f.lipL(x), e = ss(f.mw, f.mw * .72, ax); if (y > m) { const t = (y - m) / Math.max(.0012, U - m); d -= w * e * .0030 * (t < 1 ? Math.sqrt(Math.max(0, 1 - Math.pow(t * .92, 2))) : .39 * exp(-(t - 1) * 3)); } else { const t = (m - y) / Math.max(.0012, m - Lw); d -= w * e * .0040 * (t < 1 ? Math.sqrt(Math.max(0, 1 - Math.pow(2 * t * .52 - .5, 2) * 1.6)) * (1 - .55 * t * t * t) : .33 * exp(-(t - 1) * 3)); }
        d += w * .0042 * exp(-Math.pow((y - m) / .00085, 2)) * ss(f.mw * 1.04, f.mw * .8, ax); }
    }
    const jaw = (f.chin + .22 * Math.max(0, z + .085) + 1.9 * Math.max(0, z + .03) * Math.max(0, z + .03) * 2 + .0 - y) * .97; // đường xương hàm
    return smax(smax(d, jaw, .020), y - 1.775, .03) * .92; };
  const hp = [ell(head, [0, 1.722, .016], [.0765, .088, .098], .02), shape(head, [0, 1.67, -.01], .14, (x, y, z) => dMain(x, y + 1.67, z - .01), .022),
    cap(head, [0, 1.47, .018], [0, 1.6, .024], .051 - F * .012 + BG * .009, .046 - F * .009 + BG * .006, .016), cap(chest, [0, 1.42, .012], [0, 1.47, .014], .066, .056 - F * .008, .04)];
  for (const s of S2) hp.push(cap(head, [s * .049, 1.622, .030], [s * .015, 1.455, -.028], .0115 - F * .003, .0090, .022), cap(chest, [s * .025, 1.55, .048], [s * .10, 1.420, .026], .023 - F * .006, .018, .04));
  if (!F) hp.push(ell(head, [0, 1.530, -.030], [.0090, .012, .0085], .016));
  // mũi: sống, chóp, cánh liền một khối
  const nz = -.1075 - BG * .005 + F * .001, nw = .86 - F * .18 + BG * .14;
  hp.push(cap(head, [0, 1.696, -.0835], [0, 1.658, nz + .0085], .0044, .0066 * nw, .011), ell(head, [0, 1.6510, nz + .0005], [.0080 * nw, .0074, .0090], .010), ell(head, [0, 1.6445, nz + .011], [.0050, .0040, .0100], .006));
  for (const s of S2) hp.push(ell(head, [s * .0112 * nw, 1.6480, nz + .0145], [.0056 * nw, .0060, .0088], .0065, [0, s * .35, 0]));
  for (const s of S2) hp.push(ell(head, [s * .0060 * nw, 1.6412, nz + .0100], [.0030, .0026, .0050], .0018, [0, s * .3, 0], 1));
  // mí mắt: vỏ cầu khoét khe hạnh nhân
  for (const s of S2) { hp.push(ell(head, [s * ex, hy, ez], [er + .0022, er + .0020, er + .0021], .0065));
    hp.push(shape(head, [s * ex, hy, ez - er], .03, (x, y, z) => { const u = x * s / lw; return Math.max(y - f.up(u), f.lo(u) - y, Math.abs(z) - .0160, Math.abs(x) - lw) * .85; }, .0009, [0, 0, s * f.tilt], 1)); }
  // tai
  for (const s of S2) { const E = (u, v, o = 0) => [s * (.0760 + u * .30 + o), 1.669 + v, .0160 + u]; hp.push(ell(head, E(0, 0, -.002), [.0042, .0265, .0150], .006, [0, s * .32, 0]), ell(head, E(-.002, -.002, .0035), [.0045, .0150, .0082], .003, [0, s * .32, 0], 1), ell(head, E(-.004, -.0255), [.0042, .0070, .0062], .004)); const o = []; const P = [[-.010, .006], [-.009, .020], [.001, .0275], [.0125, .021], [.0155, .006], [.0110, -.012], [.001, -.024]], c = new THREE.CatmullRomCurve3(P.map(p => new THREE.Vector3(p[0], p[1], 0))); for (let i = 0; i <= 28; i++) { const p = c.getPoint(i / 28); o.push(E(p.x, p.y, .0010)); } hp.push(...chain(head, o, .0034, .0028, .0034)); }
  return hp;
}

// ảnh vẽ mặt: trục toạ độ bằng mét, nhìn thẳng
export const FX = .085, FY0 = 1.54, FY1 = 1.80;
export function paintFace(g, n, f, skin, hair, rnd) {
  const { F, BG, hy, ex, lw } = f, col = (c, a = 1) => `rgba(${c.map(v => v | 0).join()},${a})`, hex = (h) => [h >> 16 & 255, h >> 8 & 255, h & 255], S = hex(skin), H = hex(hair), mix = (a, b, t) => a.map((v, i) => v + (b[i] - v) * t);
  g.fillStyle = col(S); g.fillRect(0, 0, n, n); for (let i = 0; i < 2600; i++) { g.fillStyle = col(mix(S, rnd() < .5 ? [90, 35, 20] : [255, 225, 200], .5), .035); const r = 1 + rnd() * 5; g.beginPath(); g.arc(rnd() * n, rnd() * n, r, 0, 7); g.fill(); }
  g.save(); g.setTransform(n / (2 * FX), 0, 0, -n / (FY1 - FY0), n / 2, n * FY1 / (FY1 - FY0)); g.lineCap = 'round'; g.lineJoin = 'round';
  const blob = (x, y, rx, ry, c, a) => { g.save(); g.translate(x, y); g.scale(rx, ry); const q = g.createRadialGradient(0, 0, 0, 0, 0, 1); q.addColorStop(0, col(c, a)); q.addColorStop(.5, col(c, a * .5)); q.addColorStop(1, col(c, 0)); g.fillStyle = q; g.fillRect(-1, -1, 2, 2); g.restore(); };
  const RED = [190, 62, 48], DK = [58, 24, 16], LIP = F ? [196, 104, 90] : mix(S, [150, 62, 54], .62), LT = [255, 226, 200];
  blob(0, 1.650, .017, .013, RED, .26); for (const s of S2) { blob(s * .046, 1.652, .026, .020, RED, F ? .34 : .22); if (BG) blob(s * .052, 1.625, .020, .026, DK, F ? .08 : .14); blob(s * .070, 1.70, .016, .05, DK, .10); }
  blob(0, 1.735, .035, .022, LT, .12); blob(0, 1.670, .0045, .022, LT, .16); blob(0, 1.580, .012, .008, LT, .10);
  if (!F) { const a = BG ? .24 : .07; if (BG) blob(0, 1.590, .040, .024, H, a); if (BG) for (const s of S2) blob(s * .046, 1.605, .024, .026, H, a * .8); blob(0, 1.630, .024, .010, H, a * .8); }
  for (const s of S2) { // vùng mắt
    g.save(); g.translate(s * ex, hy); g.rotate(s * f.tilt); g.scale(s, 1); const P = (fn, o, k = 1.0) => { g.beginPath(); for (let i = 0; i <= 40; i++) { const u = (i / 20 - 1) * k; const x = u * lw, y = fn(u / k) + o; i ? g.lineTo(x, y) : g.moveTo(x, y); } };
    blob(.005, .0070, lw * 1.15, .0100, DK, F ? .26 : .18); if (F) blob(.004, .0065, lw * 1.2, .0095, [150, 58, 44], .30); blob(0, -.0068, lw * 1.05, .0050, DK, .14);
    P(f.up, .0034, .96); g.strokeStyle = col(DK, .55); g.lineWidth = .00055; g.stroke(); g.strokeStyle = col([22, 10, 8], .92); for (let i = 0; i < 40; i++) { const u0 = -.84 + i / 40 * 1.86, u1 = u0 + .05, k = ss(-.9, .1, u0); g.lineWidth = .0005 + (F ? .0020 : .0011) * k; g.beginPath(); g.moveTo(u0 * lw, f.up(u0) + .0005); g.lineTo(u1 * lw, f.up(u1) + .0005); g.stroke(); } P(f.lo, -.0002, 1.0); g.strokeStyle = col([70, 28, 20], .7); g.lineWidth = .0005; g.stroke(); g.restore(); }
  for (const s of S2) { // lông mày: nền mềm + sợi mảnh cùng chiều
    g.beginPath(); for (let i = 0; i <= 30; i++) { const b = f.brow(i / 30); i ? g.lineTo(s * b.x, b.y + b.h) : g.moveTo(s * b.x, b.y + b.h * .6); } for (let i = 30; i >= 0; i--) { const b = f.brow(i / 30); g.lineTo(s * b.x, b.y - b.h * (i ? 1 : .6)); } g.closePath(); g.fillStyle = col(H, F ? .62 : .66); g.fill();
    for (let i = 0; i < 230; i++) { const t = Math.pow(rnd(), .9), b = f.brow(t), k = rnd() * 2 - 1, y = b.y + b.h * k * .92, L = .0046 * (1 - t * .3), a = t < .12 ? 1.15 : .75 - t * 1.0 - k * .45; g.strokeStyle = col(H, .55 + rnd() * .4); g.lineWidth = .00030; g.beginPath(); g.moveTo(s * b.x, y); g.quadraticCurveTo(s * (b.x + L * .5), y + Math.sin(a) * L * .55, s * (b.x + L * Math.cos(a * .7)), y + Math.sin(a) * L * .62); g.stroke(); } }
  // môi
  const path = (A, B) => { g.beginPath(); for (let i = 0; i <= 60; i++) { const x = (i / 30 - 1) * f.mw; i ? g.lineTo(x, A(x)) : g.moveTo(x, A(x)); } for (let i = 60; i >= 0; i--) { const x = (i / 30 - 1) * f.mw; g.lineTo(x, B(x)); } g.closePath(); };
  for (const [o, a] of [[.0006, .25], [.0003, .35], [0, F ? .60 : .55]]) { path(x => f.lipU(x) + o, x => f.lipL(x) - o); g.fillStyle = col(LIP, a); g.fill(); }
  path(f.lipU, f.mouth); g.fillStyle = col(DK, .16); g.fill(); blob(0, f.my - .0048, .0105, .0026, LT, F ? .34 : .16); blob(0, f.my - .0125, .015, .0045, DK, .16);
  g.beginPath(); for (let i = 0; i <= 60; i++) { const x = (i / 30 - 1) * f.mw * 1.03; i ? g.lineTo(x, f.mouth(x)) : g.moveTo(x, f.mouth(x)); } g.strokeStyle = col([48, 14, 12], .85); g.lineWidth = .0009; g.stroke();
  g.restore();
}
