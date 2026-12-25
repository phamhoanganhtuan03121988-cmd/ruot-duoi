const $ = (s) => document.querySelector(s), fmt = (n) => n.toLocaleString('vi-VN');
const PW = { magnet: ['Nam châm', 'Hút xu từ mọi làn', '🧲', '#ff4a5a'], shield: ['Khiên thần', 'Đỡ một lần va chạm', '🛡️', '#48b8ff'], x2: ['Nhân đôi', 'Gấp đôi xu và điểm', '⭐', '#ffc030'], boost: ['Phi nước đại', 'Lướt xuyên chướng ngại', '⚡', '#46f08a'] };
const COST = [250, 600, 1400, 3000, 6000];
const COIN = '<i class="coin"></i>', GEM = '<i class="gem"></i>';
export class UI {
  constructor(g) {
    this.g = g; const { save } = g; this.cur = '';
    $('#ui').innerHTML = `
<section id="menu" class="scr"><div class="purse">${COIN}<b class="wc"></b>${GEM}<b class="wg"></b></div>
 <header><p class="sub">Bí mật ngôi đền cổ</p><h1>Rượt<br>Đuổi</h1><p class="best"></p></header>
 <nav><button class="btn main" data-a="start">Chạy ngay</button><div class="row"><button class="btn" data-a="shop">Nâng cấp</button><button class="btn" data-a="heroes">Nhân vật</button><button class="btn" data-a="opts">Cài đặt</button></div></nav>
 <p class="keys"><kbd>←</kbd><kbd>→</kbd> đổi làn, rẽ ở khúc cua <kbd>↑</kbd> nhảy <kbd>↓</kbd> trượt<span class="touch">Vuốt trái, phải để đổi làn và rẽ. Vuốt lên nhảy, vuốt xuống trượt.</span></p></section>
<section id="hud" class="scr"><div class="tl"><div class="score">0</div><div class="dist">0 m</div></div><div class="tr"><span class="cc">${COIN}<b>0</b></span><span class="gg">${GEM}<b>0</b></span><button class="ic" data-a="pause" aria-label="Tạm dừng"><i></i><i></i></button></div><div class="pws"></div><div class="arrow"></div></section>
<section id="pause" class="scr dim"><div class="card"><h2>Tạm dừng</h2><button class="btn main" data-a="resume">Chạy tiếp</button><button class="btn" data-a="start">Chơi lại từ đầu</button><button class="btn" data-a="menu">Về màn hình chính</button></div></section>
<section id="over" class="scr dim"><div class="card"><p class="why"></p><h2 class="os"></h2><p class="rec">Kỷ lục mới!</p><dl><div><dt>Quãng đường</dt><dd class="od"></dd></div><div><dt>Xu nhặt được</dt><dd class="oc"></dd></div><div><dt>Ngọc</dt><dd class="og"></dd></div><div><dt>Kỷ lục</dt><dd class="ob"></dd></div></dl><button class="btn gemb" data-a="revive"></button><button class="btn main" data-a="start">Chạy lại</button><button class="btn" data-a="menu">Về màn hình chính</button></div></section>
<section id="shop" class="scr dim"><div class="card wide"><div class="top"><h2>Nâng cấp</h2><span class="purse in">${COIN}<b class="wc"></b></span></div><div class="list"></div><button class="btn" data-a="back">Quay lại</button></div></section>
<section id="heroes" class="scr side"><div class="card wide"><div class="top"><h2>Nhân vật</h2><span class="purse in">${COIN}<b class="wc"></b></span></div><div class="list"></div><button class="btn" data-a="back">Quay lại</button></div></section>
<section id="opts" class="scr dim"><div class="card"><h2>Cài đặt</h2><button class="tog" data-a="music">Nhạc nền<b></b></button><button class="tog" data-a="sfx">Hiệu ứng âm thanh<b></b></button><button class="tog" data-a="q">Đồ họa<b></b></button><p class="cre">Âm thanh: TiengDong.com</p><button class="btn" data-a="back">Quay lại</button></div></section>
<div id="toast"></div><div id="cd"></div>`;
    $('#ui').addEventListener('click', (e) => { const b = e.target.closest('[data-a]'); if (!b) return; g.audio.unlock(); g.audio.play('click'); this.act(b.dataset.a, b.dataset.v); b.blur(); });
    this.pw = {}; for (const k in PW) { const d = document.createElement('div'); d.className = 'pw'; d.style.setProperty('--c', PW[k][3]); d.innerHTML = `<span>${PW[k][2]}</span>`; $('.pws').append(d); this.pw[k] = d; }
    this.e = { s: $('.score'), d: $('.dist'), c: $('.cc b'), g: $('.gg b'), a: $('.arrow') };
  }
  act(a, v) {
    const g = this.g, s = g.save;
    ({ start: () => { g.audio.hold(false); g.start(); }, shop: () => this.show('shop'), heroes: () => this.show('heroes'), opts: () => this.show('opts'), back: () => { g.setHero(s.hero); this.show('menu'); }, pause: () => g.pause(true), resume: () => g.pause(false), menu: () => { g.audio.hold(false); g.toMenu(); }, revive: g.revive,
      music: () => { s.music = !s.music; g.audio.volumes(); }, sfx: () => { s.sfx = !s.sfx; g.audio.volumes(); }, q: () => { s.q = { low: 'med', med: 'high', high: 'low' }[s.q]; g.resize(); },
      up: () => { const c = COST[s.up[v]]; if (c && s.coins >= c) { s.coins -= c; s.up[v]++; g.audio.play('power'); } },
      hero: () => { const h = g.HEROES.find(x => x.id === v); if (!s.owned.includes(v)) { if (s.coins < h.price) { g.setHero(v); this.toast('Còn thiếu ' + fmt(h.price - s.coins) + ' xu'); return; } s.coins -= h.price; s.owned.push(v); g.audio.play('gem'); } s.hero = v; g.setHero(v); } })[a]?.();
    g.persist(); this.fill();
  }
  fill() {
    const { save: s, HEROES } = this.g; document.querySelectorAll('.wc').forEach(e => { e.textContent = fmt(s.coins); }); document.querySelectorAll('.wg').forEach(e => { e.textContent = fmt(s.gems); });
    $('.best').textContent = s.best ? `Kỷ lục ${fmt(s.best)} điểm, xa nhất ${fmt(s.bestDist)} m` : 'Quái đá đã tỉnh giấc. Chạy được bao xa?';
    $('#shop .list').innerHTML = Object.keys(PW).map(k => { const l = s.up[k], c = COST[l]; return `<div class="it" style="--c:${PW[k][3]}"><span class="em">${PW[k][2]}</span><div><b>${PW[k][0]}</b><small>${PW[k][1]}, ${this.g.DUR(k).toFixed(1).replace('.', ',').replace(',0', '')} giây</small><div class="lv">${COST.map((_, i) => `<i class="${i < l ? 'on' : ''}"></i>`).join('')}</div></div>${c ? `<button class="btn sm" data-a="up" data-v="${k}" ${s.coins < c ? 'disabled' : ''}>${COIN}${fmt(c)}</button>` : '<em>Tối đa</em>'}</div>`; }).join('');
    $('#heroes .list').innerHTML = HEROES.map(h => { const o = s.owned.includes(h.id), on = s.hero === h.id; return `<div class="it"><div><b>${h.name}</b><small>${h.desc}</small></div>${on ? '<em>Đang dùng</em>' : `<button class="btn sm" data-a="hero" data-v="${h.id}">${o ? 'Chọn' : COIN + fmt(h.price)}</button>`}</div>`; }).join('');
    const t = document.querySelectorAll('.tog b'); t[0].textContent = s.music ? 'Bật' : 'Tắt'; t[1].textContent = s.sfx ? 'Bật' : 'Tắt'; t[2].textContent = { low: 'Nhẹ', med: 'Vừa', high: 'Đẹp' }[s.q];
  }
  show(id) { this.cur = id; document.querySelectorAll('.scr').forEach(e => e.classList.toggle('on', e.id === id)); this.fill(); }
  over(o) { this.show('over'); $('.why').textContent = { hit: 'Tông trúng tường đá!', fall: 'Rơi xuống vực nước!', fire: 'Cháy khét lẹt!', eat: 'Bị quái đá tóm gọn!' }[o.kind]; $('.os').textContent = fmt(o.sc); $('.rec').style.display = o.rec ? '' : 'none'; $('.od').textContent = fmt(o.dist) + ' m'; $('.oc').textContent = fmt(o.coins); $('.og').textContent = o.gems; $('.ob').textContent = fmt(this.g.save.best); const b = $('.gemb'); b.innerHTML = `Hồi sinh ${GEM}${o.cost}<small>đang có ${this.g.save.gems}</small>`; b.disabled = this.g.save.gems < o.cost; }
  toast(t, c = '') { const e = $('#toast'); e.className = ''; void e.offsetWidth; e.textContent = t; e.className = 'on ' + c; }
  countdown(f) { let n = 3; const e = $('#cd'); clearInterval(this.ci); const k = () => { if (this.cur !== 'hud') { clearInterval(this.ci); e.textContent = ''; return; } if (n === 0) { clearInterval(this.ci); e.textContent = ''; return f(); } e.textContent = n--; e.className = ''; void e.offsetWidth; e.className = 'on'; }; k(); this.ci = setInterval(k, 550); }
  bump() { const e = $('.cc'); e.classList.remove('b'); void e.offsetWidth; e.classList.add('b'); }
  hud() { if (this.cur !== 'hud') return; const { S, score, DUR } = this.g, e = this.e, set = (n, v) => { if (n._v !== v) { n._v = v; n.textContent = v; } }; set(e.s, fmt(score())); set(e.d, fmt(Math.floor(S.dist)) + ' m'); set(e.c, fmt(S.coins)); set(e.g, S.gems);
    for (const k in this.pw) { const v = S.pw[k], d = this.pw[k]; d.classList.toggle('on', v > 0); if (v > 0) d.style.setProperty('--p', v / DUR(k)); }
    const left = S.seg.L - S.s, on = left < S.speed * 1.35 && left > -2 && S.pw.boost <= 0 && S.mode === 'run', x = S.seg.exit; const t = !on ? '' : S.buf ? 'ok' : x; if (e.a._t !== t) { e.a._t = t; e.a.className = 'arrow ' + (t ? 'on ' + t : ''); e.a.innerHTML = !t || t === 'ok' ? '' : (x !== 'R' ? '<span class="l"></span>' : '') + (x !== 'L' ? '<span class="r"></span>' : ''); } }
}
