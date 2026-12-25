// Chữ tên game to một hàng, dựng trong cảnh: vẽ đè lên phông nền nhưng nằm sau lưng nhân vật
import * as THREE from 'three';
const W = 2048, H = 900, NAME = 'CATCH';
function paint(cv) {
  const g = cv.getContext('2d'), F = (s) => `800 ${s}px Phudu, "Be Vietnam Pro", sans-serif`; g.clearRect(0, 0, W, H); g.textAlign = 'left'; g.textBaseline = 'alphabetic'; g.lineJoin = 'round';
  g.font = F(500); let m = g.measureText(NAME); const s = 500 * (W - 90) / (m.actualBoundingBoxLeft + m.actualBoundingBoxRight); g.font = F(s); m = g.measureText(NAME);
  const x = 45 + m.actualBoundingBoxLeft, up = m.actualBoundingBoxAscent, y = 40 + up, t = (dx, dy, c, lw) => { if (lw) { g.lineWidth = lw; g.strokeStyle = c; g.strokeText(NAME, x + dx, y + dy); } else { g.fillStyle = c; g.fillText(NAME, x + dx, y + dy); } };
  g.save(); g.shadowColor = 'rgba(20,4,0,.55)'; g.shadowBlur = 34; g.shadowOffsetY = 30; t(0, 26, '#4d0a05', 20); g.restore();
  for (let i = 34; i > 0; i -= 2) t(0, i, i > 17 ? '#5c0d06' : '#8c170d', 18); // thân chữ sơn son
  t(0, 0, '#7a1408', 18);
  const a = g.createLinearGradient(0, y - up, 0, y); a.addColorStop(0, '#ffd88c'); a.addColorStop(.46, '#ffae34'); a.addColorStop(.54, '#f88a14'); a.addColorStop(1, '#ffbe50'); t(0, 0, a);
  return { top: 40, bot: H - y, cap: up };
}
export class Title {
  constructor(scene) {
    const cv = document.createElement('canvas'); cv.width = W; cv.height = H; this.box = { top: 40, bot: 60, cap: 640 };
    const tx = this.tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 8;
    const mat = new THREE.MeshBasicMaterial({ map: tx, fog: false, alphaTest: .02, depthFunc: THREE.AlwaysDepth, blending: THREE.CustomBlending, blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneMinusSrcAlphaFactor });
    this.mesh = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), mat); this.mesh.renderOrder = 1; this.mesh.frustumCulled = false; this.mesh.visible = false; scene.add(this.mesh);
    document.fonts.load('800 100px Phudu', NAME).catch(() => {}).then(() => { this.box = paint(cv); tx.needsUpdate = true; this.ready = true; });
  }
  // nhân vật phải vẽ sau chữ; chỉ bật ở màn hình chính
  front(root, on) { if (this.on === on && this.root === root) return; this.on = on; this.root = root; root.parent.renderOrder = on ? 2 : 0; root.traverse(o => { if (o.isGroup) o.renderOrder = on ? 2 : 0; }); }
  place(cam, dist, wide) {
    const vw = innerWidth, vh = innerHeight, B = this.box, u = 2 * dist * Math.tan(cam.fov * Math.PI / 360) / vh; // mét trên mỗi điểm ảnh
    const full = Math.min(vw - (wide ? 40 : 20), 1900), nat = full * B.cap / W, max = (wide ? .37 : .19) * vh, tall = THREE.MathUtils.clamp(max / nat, .74, 1.5), w = Math.min(full, max * W / B.cap / tall), k = w / W, h = H * k * tall, top = wide ? Math.max(58, vh * .10) : Math.max(96, vh * .215);
    this.mesh.quaternion.copy(cam.quaternion); this.mesh.scale.set(w * u, h * u, 1); this.mesh.position.set(0, (vh / 2 - top - h / 2 + B.top * k * tall) * u, -dist).applyQuaternion(cam.quaternion).add(cam.position);
  }
}
