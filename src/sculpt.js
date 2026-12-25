// "Nặn tượng": trộn các khối mềm (SDF) thành bề mặt liền lạc, tự gắn xương và đánh bóng khe
import * as THREE from 'three';
const _v = new THREE.Vector3();
const smin = (a, b, k) => { if (k <= 0) return a < b ? a : b; const h = k - Math.abs(a - b); return (a < b ? a : b) - (h > 0 ? h * h / (4 * k) : 0); };
const ID = new THREE.Matrix4();
const base = (b) => (b.userData.loc ? b.matrixWorld : ID);

// khối viên nhộng thon: a -> b, bán kính ra -> rb
export function cap(bone, a, b, ra, rb = ra, k = .03, sub = 0) {
  const A = new THREE.Vector3(...a).applyMatrix4(base(bone)), B = new THREE.Vector3(...b).applyMatrix4(base(bone)), dx = B.x - A.x, dy = B.y - A.y, dz = B.z - A.z, L = 1 / Math.max(1e-9, dx * dx + dy * dy + dz * dz), r = Math.max(ra, rb);
  return { bone, k, sub, lo: [Math.min(A.x, B.x) - r, Math.min(A.y, B.y) - r, Math.min(A.z, B.z) - r], hi: [Math.max(A.x, B.x) + r, Math.max(A.y, B.y) + r, Math.max(A.z, B.z) + r],
    d(x, y, z) { x -= A.x; y -= A.y; z -= A.z; let h = (x * dx + y * dy + z * dz) * L; h = h < 0 ? 0 : h > 1 ? 1 : h; x -= dx * h; y -= dy * h; z -= dz * h; return Math.sqrt(x * x + y * y + z * z) - ra - (rb - ra) * h; } };
}
function local(bone, c, e) { const m = new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(...(e || [0, 0, 0]))); m.setPosition(...c); m.premultiply(base(bone)); return { i: m.clone().invert().elements, c: new THREE.Vector3().setFromMatrixPosition(m) }; }
const box3 = (c, r) => ({ lo: [c.x - r, c.y - r, c.z - r], hi: [c.x + r, c.y + r, c.z + r] });
export function ell(bone, c, r, k = .03, e = null, sub = 0) {
  const { i, c: C } = local(bone, c, e), [a, b, g] = r, mr = Math.min(a, b, g);
  return { bone, k, sub, ...box3(C, Math.max(a, b, g)), d(x, y, z) { const X = (i[0] * x + i[4] * y + i[8] * z + i[12]) / a, Y = (i[1] * x + i[5] * y + i[9] * z + i[13]) / b, Z = (i[2] * x + i[6] * y + i[10] * z + i[14]) / g; const k0 = Math.sqrt(X * X + Y * Y + Z * Z); if (k0 < 1e-4) return -mr; const p = X / a, q = Y / b, s = Z / g; return k0 * (k0 - 1) / Math.sqrt(p * p + q * q + s * s); } };
}
export function box(bone, c, h, rd = .01, k = .02, e = null, sub = 0) {
  const { i, c: C } = local(bone, c, e), a = h[0] - rd, b = h[1] - rd, g = h[2] - rd;
  return { bone, k, sub, ...box3(C, Math.hypot(...h)), d(x, y, z) { const X = Math.abs(i[0] * x + i[4] * y + i[8] * z + i[12]) - a, Y = Math.abs(i[1] * x + i[5] * y + i[9] * z + i[13]) - b, Z = Math.abs(i[2] * x + i[6] * y + i[10] * z + i[14]) - g; const u = X > 0 ? X : 0, v = Y > 0 ? Y : 0, w = Z > 0 ? Z : 0; return Math.sqrt(u * u + v * v + w * w) + Math.min(Math.max(X, Y, Z), 0) - rd; } };
}

// khối tự viết hàm khoảng cách (toạ độ cục bộ quanh c)
export function shape(bone, c, r, fn, k = .002, e = null, sub = 0) { const { i, c: C } = local(bone, c, e); return { bone, k, sub, ...box3(C, r), d: (x, y, z) => fn(i[0] * x + i[4] * y + i[8] * z + i[12], i[1] * x + i[5] * y + i[9] * z + i[13], i[2] * x + i[6] * y + i[10] * z + i[14]) }; }
const hsh = (x, y, z) => { let h = Math.imul(x, 374761393) ^ Math.imul(y, 668265263) ^ Math.imul(z, 1274126177); h = Math.imul(h ^ (h >>> 13), 1103515245); return ((h ^ (h >>> 16)) >>> 0) / 4294967295; };
export function n3(x, y, z) { const a = Math.floor(x), b = Math.floor(y), c = Math.floor(z); x -= a; y -= b; z -= c; x = x * x * (3 - 2 * x); y = y * y * (3 - 2 * y); z = z * z * (3 - 2 * z); const l = (p, q, t) => p + (q - p) * t, f = (k) => l(l(hsh(a, b, k), hsh(a + 1, b, k), x), l(hsh(a, b + 1, k), hsh(a + 1, b + 1, k), x), y); return l(f(c), f(c + 1), z) * 2 - 1; }
// chuỗi viên nhộng theo đường cong
export function chain(bone, pts, r0, r1, k = .003, sub = 0) { const o = [], n = pts.length - 1; for (let i = 0; i < n; i++) { const f = (q) => r0 + (r1 - r0) * Math.pow(q, 1.3); o.push(cap(bone, pts[i], pts[i + 1], f(i / n), f((i + 1) / n), k, sub)); } return o; }

// trường khoảng cách của một lớp
export function field(prims, { mod, pad = .02, clip } = {}) {
  const raw = (x, y, z, ls = prims) => { let d = 1e3; for (let i = 0, n = ls.length; i < n; i++) { const p = ls[i]; if (!p.sub) d = smin(d, p.d(x, y, z), p.k); else d = -smin(-d, p.d(x, y, z), p.k); } return d; };
  const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; for (const p of prims) if (!p.sub) for (let i = 0; i < 3; i++) { lo[i] = Math.min(lo[i], p.lo[i] - pad); hi[i] = Math.max(hi[i], p.hi[i] + pad); }
  if (clip) for (let i = 0; i < 3; i++) { lo[i] = Math.max(lo[i], clip[0][i]); hi[i] = Math.min(hi[i], clip[1][i]); }
  return { prims, lo, hi, d: mod ? (x, y, z, ls) => mod(raw(x, y, z, ls), x, y, z) : raw, near(x, y, z, r) { // chỉ giữ các khối có thể ảnh hưởng quanh điểm này
    let m = 1e9; const e = prims.map(p => { const v = p.d(x, y, z); if (!p.sub && v < m) m = v; return v; }), lim = Math.max(m, 0) + r * 2.6; return prims.filter((p, i) => e[i] < lim + p.k); } };
}

// Lúc đóng gói: nặn thật rồi lưu lại. Lúc chơi: lấy mô hình đã nặn sẵn.
let prefix = '', count = 0, baked = null; export const setKey = (k) => { prefix = k; count = 0; };
export function surface(f, cell, o) {
  const key = prefix + ':' + count++; if (baked) { const b = baked[key]; if (!b) throw new Error('Thiếu mô hình ' + key); return toGeo(b, o.uvk ?? 6, o.uvr ?? 1, o.front, o.uvp); }
  let raw = surf(f, cell, o); if (globalThis.__bake) raw = globalThis.__bake.simplify(raw, o.tris || 4000); const s = split(raw); if (globalThis.__bake) globalThis.__bake.out[key] = s; return toGeo(s, o.uvk ?? 6, o.uvr ?? 1, o.front, o.uvp);
}
export async function loadModels(bin) {
  if (!bin || !bin.length) return; const { MeshoptDecoder: D } = await import('meshoptimizer'); await D.ready; const buf = new Uint8Array(await new Response(new Blob([bin]).stream().pipeThrough(new DecompressionStream('deflate-raw'))).arrayBuffer());
  const hl = new DataView(buf.buffer).getUint32(0, true), head = JSON.parse(new TextDecoder().decode(buf.subarray(4, 4 + hl))); baked = {}; let o = 4 + hl;
  for (const h of head) {
    const v = new Uint8Array(h.n * 24), ix = new Uint8Array(h.t * 12); D.decodeVertexBuffer(v, h.n, 24, buf.subarray(o, o += h.v)); D.decodeIndexBuffer(ix, h.t * 3, 4, buf.subarray(o, o += h.i));
    const n = h.n, u16 = new Uint16Array(v.buffer), i8 = new Int8Array(v.buffer), P = new Float32Array(n * 3), N = new Float32Array(n * 3), C = new Float32Array(n * 3), SI = new Uint16Array(n * 4), SW = new Float32Array(n * 4), ax = new Uint8Array(n);
    for (let i = 0; i < n; i++) { const b = i * 24; for (let c = 0; c < 3; c++) { P[i * 3 + c] = h.lo[c] + u16[i * 12 + c] / 65535 * h.sz[c]; N[i * 3 + c] = i8[b + 8 + c] / 127; const q = v[b + 12 + c] / 255; C[i * 3 + c] = q * q; } ax[i] = v[b + 15]; let s = 0; for (let c = 0; c < 4; c++) { SI[i * 4 + c] = v[b + 16 + c]; s += v[b + 20 + c]; } for (let c = 0; c < 4; c++) SW[i * 4 + c] = v[b + 20 + c] / s; }
    baked[h.k] = { P, N, C, SI, SW, ax, J: new Uint32Array(ix.buffer) };
  }
}
function surf(f, cell, { bones, color, uvk = 6, uvr = 1, ao = [], aoH = [.03, .08], aoK = .75, soft = .02 }) {
  const { lo, hi, d } = f, nx = Math.ceil((hi[0] - lo[0]) / cell) + 1, ny = Math.ceil((hi[1] - lo[1]) / cell) + 1, nz = Math.ceil((hi[2] - lo[2]) / cell) + 1, G = new Float32Array(nx * ny * nz), B = 4, sx = nx, sy = nx * ny;
  // bỏ qua nhanh các vùng xa bề mặt
  const bx = Math.ceil(nx / B), by = Math.ceil(ny / B), LS = new Array(bx * by * Math.ceil(nz / B)), at = (i, j, k) => LS[(k >> 2) * bx * by + (j >> 2) * bx + (i >> 2)] || f.prims;
  for (let k = 0; k < nz; k += B) for (let j = 0; j < ny; j += B) for (let i = 0; i < nx; i += B) {
    const c = d(lo[0] + (i + 1.5) * cell, lo[1] + (j + 1.5) * cell, lo[2] + (k + 1.5) * cell), far = Math.abs(c) > cell * 7, ls = far ? null : (LS[(k >> 2) * bx * by + (j >> 2) * bx + (i >> 2)] = f.near(lo[0] + (i + 1.5) * cell, lo[1] + (j + 1.5) * cell, lo[2] + (k + 1.5) * cell, cell * 3.2));
    for (let c2 = k; c2 < Math.min(nz, k + B); c2++) for (let b = j; b < Math.min(ny, j + B); b++) for (let a = i; a < Math.min(nx, i + B); a++) G[c2 * sy + b * sx + a] = far ? c : d(lo[0] + a * cell, lo[1] + b * cell, lo[2] + c2 * cell, ls);
  }
  const id = new Int32Array(nx * ny * nz).fill(-1), P = [], VL = [], E = [[0, 1], [2, 3], [4, 5], [6, 7], [0, 2], [1, 3], [4, 6], [5, 7], [0, 4], [1, 5], [2, 6], [3, 7]], q = new Float32Array(8);
  for (let k = 0; k < nz - 1; k++) for (let j = 0; j < ny - 1; j++) for (let i = 0; i < nx - 1; i++) {
    const o = k * sy + j * sx + i; let m = 0; for (let c = 0; c < 8; c++) { q[c] = G[o + (c & 1) + (c & 2 ? sx : 0) + (c & 4 ? sy : 0)]; if (q[c] < 0) m |= 1 << c; } if (m === 0 || m === 255) continue;
    let x = 0, y = 0, z = 0, n = 0; for (const [a, b] of E) { if ((q[a] < 0) === (q[b] < 0)) continue; const t = q[a] / (q[a] - q[b]); x += (a & 1) + ((b & 1) - (a & 1)) * t; y += (a >> 1 & 1) + ((b >> 1 & 1) - (a >> 1 & 1)) * t; z += (a >> 2) + ((b >> 2) - (a >> 2)) * t; n++; }
    id[o] = P.length / 3; VL.push(at(i, j, k)); P.push(lo[0] + (i + x / n) * cell, lo[1] + (j + y / n) * cell, lo[2] + (k + z / n) * cell);
  }
  const I = [], quad = (a, b, c, e, fl) => { if (a < 0 || b < 0 || c < 0 || e < 0) return; fl ? I.push(a, c, b, b, c, e) : I.push(a, b, c, b, e, c); };
  for (let k = 1; k < nz - 1; k++) for (let j = 1; j < ny - 1; j++) for (let i = 1; i < nx - 1; i++) { const o = k * sy + j * sx + i, s = G[o] < 0; if (s !== G[o + 1] < 0) quad(id[o - sx - sy], id[o - sy], id[o - sx], id[o], !s); if (s !== G[o + sx] < 0) quad(id[o - 1 - sy], id[o - 1], id[o - sy], id[o], !s); if (s !== G[o + sy] < 0) quad(id[o - 1 - sx], id[o - sx], id[o - 1], id[o], !s); }
  const nv = P.length / 3, N = new Float32Array(nv * 3), C = new Float32Array(nv * 3), SI = new Uint16Array(nv * 4), SW = new Float32Array(nv * 4), h = cell * .6, c = new THREE.Color(), bi = new Map(bones.map((b, i) => [b, i])), W = new Float32Array(bones.length);
  for (let v = 0; v < nv; v++) {
    let x = P[v * 3], y = P[v * 3 + 1], z = P[v * 3 + 2], gx, gy, gz; const ls = VL[v];
    for (let r = 0; r < 2; r++) { gx = d(x + h, y, z, ls) - d(x - h, y, z, ls); gy = d(x, y + h, z, ls) - d(x, y - h, z, ls); gz = d(x, y, z + h, ls) - d(x, y, z - h, ls); const l = 1 / Math.max(1e-9, Math.hypot(gx, gy, gz)); gx *= l; gy *= l; gz *= l; if (r === 0) { const e = Math.max(-cell * .5, Math.min(cell * .5, d(x, y, z, ls))) * .8; x -= gx * e; y -= gy * e; z -= gz * e; } }
    P[v * 3] = x; P[v * 3 + 1] = y; P[v * 3 + 2] = z; N[v * 3] = gx; N[v * 3 + 1] = gy; N[v * 3 + 2] = gz;
    let occ = 1; for (const H of aoH) { const px = x + gx * H, py = y + gy * H, pz = z + gz * H; let m = H; for (const g of ao) { if (px < g.lo[0] - H || px > g.hi[0] + H || py < g.lo[1] - H || py > g.hi[1] + H || pz < g.lo[2] - H || pz > g.hi[2] + H) continue; m = Math.min(m, g === f ? g.d(px, py, pz, H < cell * 4 ? ls : undefined) : g.d(px, py, pz)); } occ *= 1 - aoK * Math.max(0, Math.min(1, (H - m) / H)) * .7; }
    color(c, x, y, z, gx, gy, gz); C[v * 3] = c.r * occ; C[v * 3 + 1] = c.g * occ; C[v * 3 + 2] = c.b * occ;
    W.fill(0); let mn = 1e9; for (const p of ls) if (!p.sub) mn = Math.min(mn, p.d(x, y, z)); for (const p of ls) if (!p.sub) { const w = Math.pow(soft / (p.d(x, y, z) - mn + soft), 4), b = bi.get(p.bone); if (w > W[b]) W[b] = w; }
    let s = 0; for (let t = 0; t < 4; t++) { let b = 0; for (let e = 1; e < W.length; e++) if (W[e] > W[b]) b = e; SI[v * 4 + t] = b; SW[v * 4 + t] = W[b]; s += W[b]; W[b] = 0; } for (let t = 0; t < 4; t++) SW[v * 4 + t] /= s;
  }
  return { P: new Float32Array(P), N, C, SI, SW, I: new Uint32Array(I) };
}
function split({ P, N, C, SI, SW, I }) { // tách đỉnh theo trục chiếu UV nhưng vẫn dùng chung chỉ mục
  const nv = P.length / 3, mp = new Int32Array(nv * 3).fill(-1), src = [], ax = [], J = new Uint32Array(I.length);
  for (let t = 0; t < I.length; t += 3) { let X = 0, Y = 0, Z = 0; for (let e = t; e < t + 3; e++) { X += N[I[e] * 3]; Y += N[I[e] * 3 + 1]; Z += N[I[e] * 3 + 2]; } X = Math.abs(X); Y = Math.abs(Y); Z = Math.abs(Z); const w = Y > X * 1.2 && Y > Z * 1.2 ? 1 : X > Z ? 0 : 2;
    for (let e = t; e < t + 3; e++) { const q = I[e] * 3 + w; if (mp[q] < 0) { mp[q] = src.length; src.push(I[e]); ax.push(w); } J[e] = mp[q]; } }
  const m = src.length, pick = (A, s, T) => { const o = new T(m * s); for (let i = 0; i < m; i++) for (let c = 0; c < s; c++) o[i * s + c] = A[src[i] * s + c]; return o; };
  return { P: pick(P, 3, Float32Array), N: pick(N, 3, Float32Array), C: pick(C, 3, Float32Array), SI: pick(SI, 4, Uint16Array), SW: pick(SW, 4, Float32Array), ax: new Uint8Array(ax), J };
}
function toGeo(s, uvk, uvr, front, uvp) {
  const m = s.ax.length, uv = new Float32Array(m * 2), g = new THREE.BufferGeometry(), A = (n, a, k) => g.setAttribute(n, new THREE.BufferAttribute(a, k)); for (let i = 0; i < m; i++) { const w = s.ax[i]; uv[i * 2] = s.P[i * 3 + (w === 0 ? 2 : 0)] * uvk; uv[i * 2 + 1] = s.P[i * 3 + (w === 1 ? 2 : 1)] * uvk * uvr; }
  if (front) for (let i = 0; i < m; i++) { const x = s.P[i * 3], z = s.P[i * 3 + 2]; uv[i * 2] = z > -.005 ? (x < 0 ? .005 : .995) : Math.min(.995, Math.max(.005, .5 + x / .17)); uv[i * 2 + 1] = Math.min(.995, Math.max(.005, (s.P[i * 3 + 1] - 1.54) / .26)); }
  if (uvp) for (let i = 0; i < m; i++) { const q = uvp(s.P[i * 3], s.P[i * 3 + 1], s.P[i * 3 + 2]); uv[i * 2] = q[0]; uv[i * 2 + 1] = q[1]; }
  A('position', s.P, 3); A('normal', s.N, 3); A('color', s.C, 3); A('skinIndex', s.SI, 4); A('skinWeight', s.SW, 4); A('uv', uv, 2); g.setIndex(new THREE.BufferAttribute(s.J, 1)); return g;
}
export function skinned(root, geo, mat, skel) { const m = new THREE.SkinnedMesh(geo, mat); m.castShadow = true; m.receiveShadow = true; m.frustumCulled = false; root.add(m); m.bind(skel, ID); return m; }
export const bone = (parent, p, rz = 0, loc = 0) => { const b = new THREE.Bone(); b.position.set(...p); b.rotation.z = rz; b.userData.loc = loc; parent.add(b); return b; };
export const ss = (a, b, x) => { x = Math.max(0, Math.min(1, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
