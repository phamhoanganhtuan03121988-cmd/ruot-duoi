// node build.mjs            -> đóng gói (tự nặn lại mô hình nếu hero/beast/sculpt đổi)
import { build } from 'esbuild'; import fs from 'node:fs'; import zlib from 'node:zlib'; import crypto from 'node:crypto'; import { pathToFileURL } from 'node:url'; import path from 'node:path'; import { spawn } from 'node:child_process';
const BIN = 'assets/models.bin', IDS = ['tun', 'lan', 'guide', 'hung', 'beast'], CD = 'node_modules/.bake', md5 = (...f) => { const h = crypto.createHash('md5'); for (const x of f) h.update(fs.readFileSync(x)); return h.digest('hex').slice(0, 12); };
const arg = process.argv[2] === '--bake' && process.argv[3];
if (arg) { // tiến trình con: nặn một mô hình
  const { MeshoptSimplifier: S, MeshoptEncoder: E } = await import('meshoptimizer'); await S.ready; await E.ready; S.useExperimentalFeatures = true;
  const nop = new Proxy(() => nop, { get: (t, k) => (k === Symbol.toPrimitive ? () => 0 : nop), set: () => true, apply: () => nop }); globalThis.document = { createElement: () => ({ getContext: () => nop, width: 1, height: 1 }), createElementNS: () => ({}) };
  const B = globalThis.__bake = { out: {}, simplify(r, tris) { const n = r.P.length / 3, at = new Float32Array(n * 6); for (let i = 0; i < n; i++) for (let c = 0; c < 3; c++) { at[i * 6 + c] = r.N[i * 3 + c]; at[i * 6 + 3 + c] = Math.sqrt(r.C[i * 3 + c]); } if (r.I.length <= tris * 3) return r; const [I] = S.simplifyWithAttributes(r.I, r.P, 3, at, 6, [.35, .35, .35, .8, .8, .8], null, tris * 3, 1, ['LockBorder']); return { ...r, I }; } };
  const { bakeAll } = await import(pathToFileURL(path.resolve(CD, 'bake.mjs')).href); bakeAll([arg]);
  const head = [], parts = []; let tot = 0; const per = {};
  for (const k in B.out) {
    let { P, N, C, SI, SW, ax, J } = B.out[k]; const [rm, n] = E.reorderMesh(J = J.slice(), true, false), lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; for (let i = 0; i < P.length; i++) { lo[i % 3] = Math.min(lo[i % 3], P[i]); hi[i % 3] = Math.max(hi[i % 3], P[i]); } const sz = hi.map((h, i) => h - lo[i] || 1);
    const v = new Uint8Array(n * 24), u16 = new Uint16Array(v.buffer), i8 = new Int8Array(v.buffer);
    for (let s = 0; s < ax.length; s++) { const i = rm[s]; if (i === 0xffffffff) continue; const b = i * 24; for (let c = 0; c < 3; c++) { u16[i * 12 + c] = Math.round((P[s * 3 + c] - lo[c]) / sz[c] * 65535); i8[b + 8 + c] = Math.round(Math.max(-1, Math.min(1, N[s * 3 + c])) * 127); v[b + 12 + c] = Math.round(Math.sqrt(Math.max(0, Math.min(1, C[s * 3 + c]))) * 255); } v[b + 15] = ax[s]; for (let c = 0; c < 4; c++) { v[b + 16 + c] = SI[s * 4 + c]; v[b + 20 + c] = Math.round(SW[s * 4 + c] * 255); } }
    const ev = E.encodeVertexBuffer(v, n, 24), ei = E.encodeIndexBuffer(new Uint8Array(J.buffer), J.length, 4); head.push({ k, n, t: J.length / 3, v: ev.length, i: ei.length, lo, sz }); parts.push(ev, ei); const g = k.split(':')[0]; per[g] = (per[g] || 0) + J.length / 3;
  }
  const l = Buffer.from(JSON.stringify(head)); fs.writeFileSync(process.argv[4], JSON.stringify({ head, data: Buffer.concat(parts).toString('base64') })); process.exit(0);
}
fs.mkdirSync(CD, { recursive: true }); const kh = md5('src/cast.js', 'src/visage.js', 'src/sculpt.js'), kb = md5('src/nghe.js', 'src/sculpt.js'), file = (id) => `${CD}/${id}-${id === 'beast' ? kb : kh}.json`, todo = IDS.filter(id => !fs.existsSync(file(id)));
if (todo.length || !fs.existsSync(BIN)) {
  const t0 = Date.now(); await build({ entryPoints: ['src/bake.js'], bundle: true, format: 'esm', platform: 'node', outfile: CD + '/bake.mjs', logLevel: 'error', external: ['meshoptimizer'] });
  await Promise.all(todo.map(id => new Promise((ok, no) => { for (const f of fs.readdirSync(CD)) if (f.startsWith(id + '-')) fs.rmSync(`${CD}/${f}`); spawn(process.execPath, ['build.mjs', '--bake', id, file(id)], { stdio: 'inherit' }).on('exit', c => c ? no(new Error('Nặn lỗi: ' + id)) : ok()); })));
  const all = IDS.map(id => JSON.parse(fs.readFileSync(file(id)))), h = Buffer.from(JSON.stringify(all.flatMap(a => a.head))), l = Buffer.alloc(4); l.writeUInt32LE(h.length); fs.writeFileSync(BIN, zlib.deflateRawSync(Buffer.concat([l, h, ...all.map(a => Buffer.from(a.data, 'base64'))]), { level: 9 }));
  console.log('nặn', todo.join(' '), ((Date.now() - t0) / 1000).toFixed(1) + 's', all.map(a => a.head.reduce((s, x) => s + x.t, 0)).join('/') + ' tam giác', (fs.statSync(BIN).size / 1e6).toFixed(2) + ' MB');
}
for (const id of ['ti', 'lan', 'an', 'hung']) { const s = `assets/${id}/${id}.bin`, p = `assets/${id}/pack.bin`; if (!fs.existsSync(p) || fs.statSync(p).mtimeMs < fs.statSync(s).mtimeMs) console.log((await import('./tools/pack-actor.mjs')).packActor(id)); }
const r = await build({ entryPoints: ['src/index.js'], bundle: true, minify: true, format: 'iife', target: 'es2022', write: false, outdir: 'out', loader: { '.mp3': 'binary', '.bin': 'binary', '.jpg': 'dataurl', '.woff2': 'dataurl', '.woff': 'empty' }, legalComments: 'none' });
const js = r.outputFiles.find(f => f.path.endsWith('.js')).text.replace(/<\/script/gi, '<\\/script'), css = r.outputFiles.find(f => f.path.endsWith('.css')).text;
const html = `<!doctype html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>CATCH: Bí mật cố đô</title><style>${css}</style></head><body><canvas id="c"></canvas><div id="ui"></div><div id="load"><div class="ld"><div class="logo" data-t="CATCH"><span>CATCH</span></div><p class="sub"><i></i>Bí mật cố đô<i></i></p><div class="ldbar"><i></i></div><p class="ldmsg">Đang mở cổng thành…</p><button class="ldgo">Nhấn để vào cố đô</button></div><p class="ldtip"></p></div><script>setTimeout(()=>{${js}\n},60)</script></body></html>`;
fs.writeFileSync('RuotDuoi.html', html); console.log('RuotDuoi.html', (html.length / 1e6).toFixed(2) + ' MB');
