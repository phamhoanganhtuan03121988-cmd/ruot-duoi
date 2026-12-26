// Vòng chơi: mỗi vòng một bối cảnh, vòng sau nhanh hơn và có thêm loại chướng ngại mới
// pal: 0 nắng mai, 1 hoàng hôn, 2 đêm hoa đăng, 3 sương sớm
// mod: d0 = cộng thêm vào quãng đường khi tính tốc độ và độ dày (vòng sau chạy như đã đi xa hơn), dens mật độ,
//      fire lửa, tee tỉ lệ ngã ba, idle khoảng cách quái 1, mover cột đá trượt (mspd tốc độ trượt), topple cột đổ, drop đá rơi,
//      ambT quái 2 phục ở ngã ba, ambS quái 2 lao ngược trên đường thẳng, b2 tốc độ thêm của quái 2
// th: bối cảnh (xem TH)

// kinds: loại đoạn đường; veg: tỉ lệ tre / phượng / dừa / cây xanh sát đường; far: cây / phượng / tre ở xa;
// lotus: số khóm sen mỗi chỗ; temples: tỉ lệ chùa tháp phía xa; karst: núi đá sát đường; rocks: đá dưới nước;
// lights: độ dày dây đèn lồng; tint: nhuộm vật liệu (gạch lát, đá lối giữa, tường đá, vỏ cây)
export const TH = {
  codo: { mode: 'run', kinds: ['causeway', 'causeway', 'temple', 'bridge'], veg: [.36, .22, .18, .10], far: [.45, .25, .30], lotus: 3, temples: .6, rocks: .5, lights: 1, wall: .6 },
  suoi: { mode: 'raft', first: 'stream', kinds: ['stream'], veg: [.55, .1, 0, .3], far: [.45, .05, .5], lotus: 0, temples: .15, rocks: .2, lights: 0, tint: { bark: 0xb8c4a0 } },
  hem: { mode: 'alley', first: 'alley', kinds: ['alley'], roofs: .7, veg: [0, 0, 0, 0], far: [1, 0, 0], lotus: 0, temples: 0, rocks: 0, lights: 0, tint: { clay: 0x8a8884, slab: 0x9a9894 } },
  tuyet: { mode: 'snow', first: 'snow', kinds: ['snow'], veg: [0, 0, 0, 0], far: [1, 0, 0], lotus: 0, temples: .3, rocks: 0, lights: .6, lerp: { clay: [0xf2f6fb, .78], slab: [0xe8eef5, .6], stone: [0xeef3f8, .55], bond: [0xeef3f8, .6], plaster: [0xf4f7fb, .4], roof: [0xf6f9fc, .75], wood: [0xe6edf4, .3], lacq: [0xf0f4f8, .25] } },
  hoang: { mode: 'run', kinds: ['temple', 'temple', 'causeway'], veg: [.15, .45, .15, .2], far: [.3, .6, .1], lotus: 2, temples: 1, rocks: .3, lights: 1.8, wall: .75, tint: { clay: 0xffcfb0, stone: 0xffe0c8 } },
  dem: { mode: 'alley', first: 'alley', kinds: ['alley'], roofs: .75, night: 1, veg: [0, 0, 0, 0], far: [1, 0, 0], lotus: 0, temples: 0, rocks: 0, lights: 0, tint: { clay: 0x7a7874, slab: 0x8a8884 } },
};

// mỗi vòng một kiểu đường: chạy trên đường đá, trượt bè xuống suối, luồn hẻm và leo mái tôn, chạy trên đèo tuyết trơn
export const LEVELS = [
  { id: 'v1', n: 1, th: 'codo', name: 'Cổng thành Cố đô', len: 800, coins: 80, pal: 0, kind: 'Chạy · leo tường thành',
    tag: 'Leo tường thành, búa đá sập theo nhịp', intro: '{n}, tượng đá giữ cổng sống dậy rồi! Leo lên tường thành mà chạy!', mod: { d0: 300, dens: 1, fire: .4, tee: .22, idle: 13, mover: 1.4, crush: 1.4, combo2: .9 } },
  { id: 'v2', n: 2, th: 'suoi', name: 'Suối ngàn', len: 950, coins: 95, pal: 3, kind: 'Trượt bè xuống suối',
    tag: 'Thuồng luồng đuổi theo, thác đổ, xoáy nước', intro: 'Thuồng luồng thức giấc rồi! {n} nhảy lên bè, coi chừng xoáy nước với thác!', mod: { d0: 900, dens: 1.05, tee: .2, idle: 12, topple: 1.6, drop: .8, mover: .6, combo2: .9 } },
  { id: 'v3', n: 3, th: 'hem', name: 'Hẻm phố', len: 1050, coins: 110, pal: 0, kind: 'Luồn hẻm · leo mái tôn',
    tag: 'Xe máy chạy ngược, cửa cuốn sập, mái tôn', intro: 'Quái phá cửa tiệm lao ra! {n} leo lên mái tôn mà chạy!', mod: { d0: 1500, dens: 1.08, fire: .8, tee: .3, idle: 12, moto: 2.6, drop: 1, crush: 1.3, mover: .8, combo2: 1 } },
  { id: 'v4', n: 4, th: 'tuyet', name: 'Đèo tuyết', len: 1150, coins: 120, pal: 4, kind: 'Chạy trên tuyết trơn',
    tag: 'Đường trơn, băng nứt, cầu tuyết lăn xuống', intro: 'Đường trơn lắm, {n} đổi làn phải canh sớm. Đứng trên băng là không rẽ được!', mod: { d0: 2100, dens: 1.1, tee: .3, idle: 11, roll: 2.2, collapse: 1.6, topple: 1, ice: 1.6, crush: .6, combo2: 1, ambS: .3 } },
  { id: 'v5', n: 5, th: 'hoang', name: 'Hoàng thành rực lửa', len: 1300, coins: 135, pal: 1, kind: 'Chạy · tường thành · lửa',
    tag: 'Nền sập, búa đá, quái phục ở ngã ba', intro: 'Hoàng thành cháy rực, nền đá đang sập. {n} xem bản đồ mà chọn đường!', mod: { d0: 2900, dens: 1.12, fire: 2, tee: .45, idle: 10.5, mover: 1.2, topple: 1.2, crush: 1.5, collapse: 1.5, combo2: 1.3, ambT: 1, ambS: .25, b2: 1.5 } },
  { id: 'v6', n: 6, th: 'dem', name: 'Phố cổ đêm hội', len: 1500, coins: 160, pal: 2, kind: 'Hẻm đêm · mái tôn',
    tag: 'Ban đêm, hai con quái, đủ mọi bẫy', intro: 'Đêm hội cuối cùng. Hai con quái cùng đuổi, {n} chạy hết sức!', mod: { d0: 3700, dens: 1.15, fire: 1, tee: .45, idle: 9, moto: 2.8, drop: 1.2, crush: 1.6, collapse: 1, mover: 1, combo2: 1.5, ambT: 1, ambS: .45, b2: 2.5 } },
];
export const ENDLESS = { id: 'endless', name: 'Chạy vô tận', endless: true, th: 'codo', mod: { dens: 1, fire: 1, tee: .24, idle: 15, mover: .6, topple: .4, drop: .4, crush: .5, collapse: .5, combo2: .6 } };
export const levelById = (id) => LEVELS.find(l => l.id === id) || ENDLESS;
// vòng mở được khi vòng trước đã về đích
export const stars = (save, id) => (save.lv && save.lv[id]) || 0;
export const totalStars = (save) => LEVELS.reduce((a, l) => { const m = stars(save, l.id); return a + (m & 1) + (m >> 1 & 1) + (m >> 2 & 1); }, 0);
export const unlocked = (save, l) => { const i = LEVELS.indexOf(l); return i <= 0 || stars(save, LEVELS[i - 1].id) > 0; };
export const nextLevel = (l) => { const i = LEVELS.indexOf(l); return i >= 0 ? LEVELS[i + 1] : null; };
