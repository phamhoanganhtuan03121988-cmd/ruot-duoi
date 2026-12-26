// Bản đồ nhỏ góc màn hình: đường phía trước xoay theo hướng chạy, quái 1 sau lưng, quái 2 đang phục hay lao tới, cổng đích
import * as THREE from 'three';
const SZ = 150, K = 1, CX = SZ / 2, CY = SZ * .66, _v = new THREE.Vector3();
export class MiniMap {
  constructor(cv) { this.cv = cv; cv.className = 'mini'; this.g = cv.getContext('2d'); this.dpr = 0; }
  draw({ S, pos, beast, B2, LANE }) {
    const cv = this.cv, g = this.g; if (!g) return; const dpr = Math.min(2, devicePixelRatio || 1); if (dpr !== this.dpr) { this.dpr = dpr; cv.width = cv.height = SZ * dpr; }
    const yaw = S.yaw, fx = -Math.sin(yaw), fz = -Math.cos(yaw), rx = Math.cos(yaw), rz = -Math.sin(yaw), t = performance.now() / 1000;
    const P = (p) => { const dx = p.x - pos.x, dz = p.z - pos.z; return [CX + (dx * rx + dz * rz) * K, CY - (dx * fx + dz * fz) * K]; };
    g.setTransform(dpr, 0, 0, dpr, 0, 0); g.clearRect(0, 0, SZ, SZ); g.save(); g.beginPath(); g.arc(CX, CX, CX - 1, 0, 7); g.clip();
    g.fillStyle = 'rgba(20,12,8,.72)'; g.fillRect(0, 0, SZ, SZ);
    // đường: đoạn đang chạy và các nhánh phía trước
    const segs = []; const walk = (s, d) => { if (!s || d > 3) return; segs.push(s); for (const k of ['L', 'R']) walk(s.exits[k], d + 1); }; walk(S.seg, 0);
    g.lineCap = 'round'; g.lineJoin = 'round';
    for (const pass of [0, 1]) for (const s of segs) {
      const a = P(s.world(s === S.seg ? Math.max(-6, S.s - 40) : 0, 0, 0, _v)), b = P(s.world(s.L, 0, 0, _v)); g.beginPath(); g.moveTo(...a); g.lineTo(...b);
      if (pass === 0) { g.strokeStyle = 'rgba(0,0,0,.45)'; g.lineWidth = Math.max(9, LANE * 3 * K) + 4; } else { g.strokeStyle = s.amb ? 'rgba(224,70,58,.75)' : s.past ? 'rgba(247,236,218,.22)' : 'rgba(247,236,218,.55)'; g.lineWidth = Math.max(9, LANE * 3 * K); }
      g.stroke();
    }
    // cổng đích
    for (const s of segs) if (s.goal != null) { const [x, y] = P(s.world(s.goal, 0, 0, _v)); g.fillStyle = '#f0c35a'; g.fillRect(x - 6, y - 2, 12, 4); g.fillRect(x - 6, y - 12, 2, 12); g.beginPath(); g.moveTo(x - 4, y - 12); g.lineTo(x + 6, y - 9); g.lineTo(x - 4, y - 6); g.fill(); }
    // quái 2: đang phục ở nhánh hoặc đang lao tới
    const warn = (x, y) => { const p = 1 + .25 * Math.sin(t * 9); g.fillStyle = 'rgba(224,70,58,.3)'; g.beginPath(); g.arc(x, y, 11 * p, 0, 7); g.fill(); g.fillStyle = '#e0463a'; g.beginPath(); g.arc(x, y, 6, 0, 7); g.fill(); g.fillStyle = '#fff'; g.font = '800 10px Phudu, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('!', x, y + .5); };
    if (B2.on) warn(...P(B2.seg.world(B2.s, B2.x, 0, _v))); else for (const s of segs) if (s.amb === 'T' && !s.ambGo) warn(...P(s.world(42, 0, 0, _v)));
    // quái 1 sau lưng
    if (beast.root.visible) { const [x, y] = P(beast.root.position); g.fillStyle = '#c4b29a'; g.beginPath(); g.arc(x, y, 5, 0, 7); g.fill(); g.strokeStyle = 'rgba(0,0,0,.6)'; g.lineWidth = 1.5; g.stroke(); }
    // người chơi
    g.fillStyle = '#f0c35a'; g.strokeStyle = '#1a0f0a'; g.lineWidth = 2; g.beginPath(); g.moveTo(CX, CY - 9); g.lineTo(CX + 6.5, CY + 6); g.lineTo(CX, CY + 2.5); g.lineTo(CX - 6.5, CY + 6); g.closePath(); g.stroke(); g.fill();
    g.restore(); g.strokeStyle = 'rgba(255,226,170,.25)'; g.lineWidth = 1.5; g.beginPath(); g.arc(CX, CX, CX - 1.5, 0, 7); g.stroke();
  }
}
