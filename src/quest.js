// Nhiệm vụ hằng ngày: mỗi ngày 3 nhiệm vụ, cộng dồn trong ngày, xong thì bấm nhận xu
const T = {
  coin: { n: [150, 300, 600], txt: (n) => `Nhặt ${n} xu`, ic: 'coin' },
  dist: { n: [1000, 2500, 5000], txt: (n) => `Chạy tổng cộng ${n.toLocaleString('vi-VN')} m`, ic: 'run' },
  best: { n: [500, 900, 1500], txt: (n) => `Chạy ${n.toLocaleString('vi-VN')} m trong một lượt`, ic: 'flag' },
  jump: { n: [30, 60, 120], txt: (n) => `Nhảy ${n} lần`, ic: 'jump' },
  slide: { n: [20, 40, 80], txt: (n) => `Trượt ${n} lần`, ic: 'slide' },
  turn: { n: [15, 30, 60], txt: (n) => `Rẽ ${n} khúc cua`, ic: 'turn' },
  power: { n: [3, 6, 10], txt: (n) => `Nhặt ${n} lá bùa`, ic: 'power' },
  gem: { n: [1, 2, 4], txt: (n) => `Nhặt ${n} viên ngọc`, ic: 'gem' },
};
const PAY = [120, 250, 450];
const today = () => { const d = new Date(); return `${d.getFullYear()}-${d.getMonth() + 1}-${d.getDate()}`; };
export class Quests {
  constructor(save) { this.s = save; this.check(); }
  // sang ngày mới thì bốc 3 nhiệm vụ khác loại, độ khó dễ - vừa - khó
  check() {
    const q = this.s.quests; if (q && q.day === today()) return false;
    const keys = Object.keys(T); let seed = [...today()].reduce((a, c) => a * 31 + c.charCodeAt(0) | 0, 7); const rnd = () => ((seed = seed * 1103515245 + 12345 | 0) >>> 0) / 4294967296;
    const pick = []; while (pick.length < 3) { const k = keys[Math.floor(rnd() * keys.length)]; if (!pick.includes(k)) pick.push(k); }
    this.s.quests = { day: today(), list: pick.map((k, i) => ({ k, lv: i, goal: T[k].n[i], prog: 0, claimed: false })) }; return true;
  }
  get list() { return this.s.quests.list; }
  info(q) { return { txt: T[q.k].txt(q.goal), ic: T[q.k].ic, pay: PAY[q.lv], done: q.prog >= q.goal }; }
  // trả về nhiệm vụ vừa hoàn thành (để báo ngay trong lượt chạy)
  add(k, n = 1) { let hit = null; for (const q of this.list) { if (q.k !== k || q.prog >= q.goal) continue; q.prog = Math.min(q.goal, q.prog + n); if (q.prog >= q.goal) hit = q; } return hit; }
  peak(k, v) { let hit = null; for (const q of this.list) { if (q.k !== k || q.prog >= q.goal) continue; q.prog = Math.min(q.goal, Math.max(q.prog, Math.floor(v))); if (q.prog >= q.goal) hit = q; } return hit; }
  claim(i) { const q = this.list[i]; if (!q || q.claimed || q.prog < q.goal) return 0; q.claimed = true; const p = PAY[q.lv]; this.s.coins += p; return p; }
  get ready() { return this.list.filter(q => q.prog >= q.goal && !q.claimed).length; }
}
