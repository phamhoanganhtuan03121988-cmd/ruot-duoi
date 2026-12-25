// Xuất các bề mặt đã nặn của Tí sang JSON để mở và chỉnh trong Blender.
import fs from 'node:fs';
import zlib from 'node:zlib';
import { MeshoptDecoder } from 'meshoptimizer';
await MeshoptDecoder.ready;
const data = zlib.inflateRawSync(fs.readFileSync('assets/models.bin'));
const length = data.readUInt32LE(0), entries = JSON.parse(data.subarray(4, 4 + length));
let offset = 4 + length;
const output = [];
for (const h of entries) {
  const vb = data.subarray(offset, offset += h.v), ib = data.subarray(offset, offset += h.i);
  if (!h.k.startsWith('tun:')) continue;
  const v = new Uint8Array(h.n * 24), ix = new Uint8Array(h.t * 12);
  MeshoptDecoder.decodeVertexBuffer(v, h.n, 24, vb);
  MeshoptDecoder.decodeIndexBuffer(ix, h.t * 3, 4, ib);
  const view = new DataView(v.buffer), positions = [], colors = [];
  for (let i = 0; i < h.n; i++) for (let c = 0; c < 3; c++) {
    positions.push(h.lo[c] + view.getUint16(i * 24 + c * 2, true) / 65535 * h.sz[c]);
    colors.push((v[i * 24 + 12 + c] / 255) ** 2);
  }
  output.push({ name: h.k, positions, colors, indices: Array.from(new Uint32Array(ix.buffer)) });
}
if (!output.length) throw new Error('Không tìm thấy mô hình Tí');
fs.writeFileSync('tools/tun-surfaces.json', JSON.stringify(output));
console.log(`Đã xuất ${output.length} bề mặt Tí`);
