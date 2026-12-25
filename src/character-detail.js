// Chi tiết gắn vào xương, dùng chung vật liệu nhẹ cho các nhân vật.
import * as THREE from 'three';

const brass = new THREE.MeshStandardMaterial({ color: 0xc9953e, metalness: .78, roughness: .35 });
const dark = new THREE.MeshStandardMaterial({ color: 0x49301e, roughness: .85 });
const ember = new THREE.MeshStandardMaterial({ color: 0xff7b23, emissive: 0xff3805, emissiveIntensity: 1.8, roughness: .4 });
const studGeo = new THREE.SphereGeometry(.012, 8, 6);
const rattan = new THREE.MeshStandardMaterial({ color: 0x9e773e, roughness: .9 });
const leaf = new THREE.MeshStandardMaterial({ color: 0x567c31, roughness: .85, side: THREE.DoubleSide });
const greenCloth = new THREE.MeshStandardMaterial({ color: 0x596538, roughness: .95 });
const redCloth = new THREE.MeshStandardMaterial({ color: 0x8e3027, roughness: .86, side: THREE.DoubleSide });
const stone = new THREE.MeshStandardMaterial({ color: 0x888279, roughness: .91 });
const cream = new THREE.MeshStandardMaterial({ color: 0xd8c6a2, roughness: .95 });

function addTube(parent, points, radius, material) {
  const curve = new THREE.CatmullRomCurve3(points.map(p => new THREE.Vector3(...p)));
  const mesh = new THREE.Mesh(new THREE.TubeGeometry(curve, 20, radius, 6, false), material); parent.add(mesh); return mesh;
}
function wrapLegs(hero, material) {
  for (const leg of [hero.lL, hero.lR]) for (let i = 0; i < 4; i++) {
    const ring = new THREE.Mesh(new THREE.TorusGeometry(.046 - i * .002, .005, 6, 16), material);
    ring.rotation.set(Math.PI / 2 + .15, 0, .12); ring.position.y = -.19 - i * .045; leg.f.add(ring);
  }
}
function backpackDetails(hero, accent) {
  // Cuộn chiếu, đường chỉ, khoá và hai dây túi nhìn từ sau lưng.
  const pack = new THREE.Group(); pack.position.set(0, .07, .245); hero.chest.add(pack);
  const roll = new THREE.Mesh(new THREE.CylinderGeometry(.04, .04, .30, 20), accent); roll.rotation.z = Math.PI / 2; roll.position.set(0, .17, -.075); pack.add(roll);
  for (const x of [-.105, .105]) {
    const strap = new THREE.Mesh(new THREE.TorusGeometry(.042, .004, 6, 18), dark); strap.rotation.y = Math.PI / 2; strap.position.set(x, .17, -.075); pack.add(strap);
    const buckle = new THREE.Mesh(new THREE.TorusGeometry(.013, .003, 5, 4), brass); buckle.position.set(x * .52, -.02, .012); pack.add(buckle);
  }
  for (const x of [-.091, .091]) for (let i = 0; i < 8; i++) { const stitch = new THREE.Mesh(new THREE.BoxGeometry(.003, .008, .002), cream); stitch.position.set(x, -.065 + i * .017, .005); pack.add(stitch); }
}
function warriorDetails(hero) {
  // Phiến giáp lưng và đinh tán sáng, đọc rõ cả khi camera ở xa.
  const back = new THREE.Group(); back.position.set(0, .12, .113); hero.chest.add(back);
  for (let row = 0; row < 4; row++) for (let col = -2; col <= 2; col++) {
    const plate = new THREE.Mesh(new THREE.BoxGeometry(.045, .039, .008), brass);
    plate.position.set(col * .046 + (row % 2) * .01, .075 - row * .036, 0); plate.rotation.z = col * -.06; back.add(plate);
    const rivet = new THREE.Mesh(studGeo, cream); rivet.scale.setScalar(.32); rivet.position.set(plate.position.x, plate.position.y + .012, .006); back.add(rivet);
  }
}

function makeGuide(hero) {
  // Gùi tre đan và bó lá tạo silhouette khác Lan ngay từ góc máy phía sau.
  const basket = new THREE.Group(); basket.position.set(0, .025, .245); hero.chest.add(basket);
  const body = new THREE.Mesh(new THREE.CylinderGeometry(.115, .085, .23, 12, 1, false), rattan); basket.add(body);
  for (let y = -.095; y <= .1; y += .026) { const rim = new THREE.Mesh(new THREE.TorusGeometry(.10 + y * .12, .004, 5, 16), dark); rim.rotation.x = Math.PI / 2; rim.position.y = y; basket.add(rim); }
  for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6; const stave = new THREE.Mesh(new THREE.CylinderGeometry(.003, .003, .22, 5), dark); stave.position.set(Math.sin(a) * .097, 0, Math.cos(a) * .097); stave.rotation.z = -Math.sin(a) * .12; stave.rotation.x = Math.cos(a) * .12; basket.add(stave); }
  for (let i = 0; i < 7; i++) { const a = i * 2.4, blade = new THREE.Mesh(new THREE.SphereGeometry(.045, 8, 6), leaf); blade.scale.set(.38, 1.5, .25); blade.position.set(Math.cos(a) * .055, .15 + (i % 3) * .02, Math.sin(a) * .055); blade.rotation.z = Math.cos(a) * .6; blade.rotation.x = Math.sin(a) * .6; basket.add(blade); }
  const scarf = new THREE.Mesh(new THREE.SphereGeometry(.095, 18, 12), greenCloth); scarf.scale.set(1, .58, 1.06); scarf.position.set(0, .22, .016); hero.head.add(scarf);
}

export function decorateHero(hero, data) {
  // Huy hiệu phía sau cổ áo: dễ nhận diện khi camera bám theo nhân vật.
  const badge = new THREE.Group(); badge.position.set(0, .18, .112); hero.chest.add(badge);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(.045, .006, 6, 20), brass); badge.add(ring);
  const center = new THREE.Mesh(new THREE.OctahedronGeometry(.022), brass); center.scale.z = .3; badge.add(center);
  for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4, stud = new THREE.Mesh(studGeo, brass); stud.position.set(Math.sin(a) * .038, Math.cos(a) * .038, .002); stud.scale.setScalar(.45); badge.add(stud); }
  // Viền và đinh ở túi hành trang / vỏ kiếm.
  const strip = new THREE.Mesh(new THREE.BoxGeometry(data.big ? .022 : .17, .018, .014), dark);
  strip.position.set(0, data.big ? .03 : -.02, data.big ? .16 : .24); hero.chest.add(strip);
  for (const x of [-.06, .06]) { const stud = new THREE.Mesh(studGeo, brass); stud.position.set(x, -.02, .25); if (!data.big) hero.chest.add(stud); }
  if (data.id === 'guide') makeGuide(hero);
  if (data.id === 'tun') { backpackDetails(hero, rattan); wrapLegs(hero, cream); }
  if (data.id === 'lan') { backpackDetails(hero, dark); wrapLegs(hero, dark); }
  if (data.id === 'guide') wrapLegs(hero, dark);
  if (data.id === 'hung') warriorDetails(hero);
}

export function decorateBeast(beast) {
  // Đá than đỏ trên bờm theo chuyển động đầu, tạo điểm sáng khi thú áp sát.
  beast.root.updateMatrixWorld(true);
  const sparks = [];
  for (const side of [-1, 1]) for (let i = 0; i < 3; i++) {
    const mesh = new THREE.Mesh(new THREE.OctahedronGeometry(.035 + i * .008), ember);
    mesh.position.copy(beast.head.worldToLocal(new THREE.Vector3(side * (.24 + i * .045), 2.13 - i * .08, -1.39 + i * .12)));
    mesh.scale.set(.65, 1.4, .65); beast.head.add(mesh); sparks.push(mesh);
  }
  beast.userDataSparks = sparks;
  // Khăn phủ đỏ, đính vào thân nghê để chuyển động theo lưng.
  const cloth = new THREE.Group(); cloth.position.set(0, .43, .25); beast.body.add(cloth);
  const panel = new THREE.Mesh(new THREE.BoxGeometry(.49, .025, .56), redCloth); cloth.add(panel);
  for (const side of [-1, 1]) { const edge = new THREE.Mesh(new THREE.BoxGeometry(.012, .02, .56), brass); edge.position.set(side * .24, .015, 0); cloth.add(edge); const flap = new THREE.Mesh(new THREE.BoxGeometry(.025, .22, .5), redCloth); flap.position.set(side * .24, -.11, 0); flap.rotation.z = side * -.12; cloth.add(flap); }
  const jewel = new THREE.Mesh(new THREE.OctahedronGeometry(.075), brass); jewel.scale.set(1, .22, 1); jewel.position.y = .025; cloth.add(jewel);
  // Đường viền thêu và tua vải trên tấm phủ.
  for (const side of [-1, 1]) {
    for (const z of [-.16, .0, .16]) {
      const tassel = new THREE.Group(); tassel.position.set(side * .26, -.20, z); cloth.add(tassel);
      const bead = new THREE.Mesh(new THREE.SphereGeometry(.022, 8, 6), brass); tassel.add(bead);
      const threads = new THREE.Mesh(new THREE.ConeGeometry(.027, .12, 8), redCloth); threads.position.y = -.075; threads.rotation.z = Math.PI; tassel.add(threads);
      (beast.userDataTassels ??= []).push(tassel);
    }
    // Hoạ tiết xoáy chạm nổi ở vai gợi bờm nghê trong concept.
    const curls = new THREE.Group(); curls.position.copy(beast.front.worldToLocal(new THREE.Vector3(side * .425, 1.55, -.55))); curls.rotation.y = side * Math.PI / 2; beast.front.add(curls);
    const pts = []; for (let i = 0; i <= 26; i++) { const q = i / 26, a = q * Math.PI * 3.5, r = .15 * (1 - q * .8); pts.push([Math.cos(a) * r, Math.sin(a) * r, .015]); }
    addTube(curls, pts, .018, stone);
  }
}

export function animateDetails(hero, beast, t, running) {
  // Cử động nhỏ, cộng vào tư thế hiện tại sau khi animation chính đã chạy.
  hero.chest.rotation.z += Math.sin(hero.ph * 2) * .012 * hero.blend.run;
  beast.body.rotation.z = Math.sin(beast.ph) * .035 * Math.min(1, running / 8);
  beast.front.rotation.z = -beast.body.rotation.z * .65;
  beast.rear.rotation.z = beast.body.rotation.z * .5;
  if (beast.userDataSparks) beast.userDataSparks.forEach((spark, i) => { spark.scale.y = 1.25 + .22 * Math.sin(t * 5 + i); });
  if (beast.userDataTassels) beast.userDataTassels.forEach((tassel, i) => { tassel.rotation.x = Math.sin(beast.ph * 1.2 - i * .45) * .22 * Math.min(1, running / 8); });
}
