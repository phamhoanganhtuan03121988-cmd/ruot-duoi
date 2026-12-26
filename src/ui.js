import { LEVELS, stars, totalStars, unlocked } from './levels.js';
const $ = (s) => document.querySelector(s), $$ = (s) => document.querySelectorAll(s), fmt = (n) => Math.floor(n).toLocaleString('vi-VN');
const PW = { magnet: ['Nam châm', 'Hút xu từ mọi làn', '🧲', '#ff4a5a'], shield: ['Khiên thần', 'Đỡ một lần va chạm', '🛡️', '#48b8ff'], x2: ['Nhân đôi', 'Gấp đôi xu và điểm', '⭐', '#ffc030'], boost: ['Phi nước đại', 'Lướt xuyên chướng ngại', '⚡', '#46f08a'] };
const COST = [250, 600, 1400, 3000, 6000];
const COIN = '<i class="coin"></i>', GEM = '<i class="gem"></i>';
const svg = (d, extra = '') => `<svg viewBox="0 0 24 24" aria-hidden="true"${extra}>${d}</svg>`;
const ICON = {
  play: svg('<path d="M7 4.2v15.6L19.5 12z"/>'),
  up: svg('<path d="M12 2.5l8.5 8.5h-5.2v5H8.7v-5H3.5zM8.7 18h6.6v3.5H8.7z"/>'),
  hero: svg('<circle cx="12" cy="7.5" r="4.5"/><path d="M3.5 22c0-5 3.8-8.3 8.5-8.3s8.5 3.3 8.5 8.3z"/>'),
  quest: svg('<path d="M5 2.5h11l3.5 3.5v15.5H5zM8 9h8v2H8zm0 4h8v2H8zm0 4h5v2H8z" fill-rule="evenodd"/>'),
  gear: svg('<path d="M10.3 2h3.4l.5 2.6 1.9.8 2.2-1.5 2.4 2.4-1.5 2.2.8 1.9 2.6.5v3.4l-2.6.5-.8 1.9 1.5 2.2-2.4 2.4-2.2-1.5-1.9.8-.5 2.6h-3.4l-.5-2.6-1.9-.8-2.2 1.5-2.4-2.4 1.5-2.2-.8-1.9L2 13.7v-3.4l2.6-.5.8-1.9-1.5-2.2 2.4-2.4 2.2 1.5 1.9-.8zM12 8.5a3.5 3.5 0 100 7 3.5 3.5 0 000-7z" fill-rule="evenodd"/>'),
  back: svg('<path d="M15 4l-8 8 8 8" fill="none" stroke="currentColor" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>'),
  lock: svg('<path d="M7 10V8a5 5 0 0110 0v2h1.5v11h-13V10zm2.6 0h4.8V8a2.4 2.4 0 00-4.8 0z"/>'),
  trophy: svg('<path d="M6 3h12v2h3v3a4 4 0 01-4 4h-.4A5.5 5.5 0 0113 15.3V18h3v3H8v-3h3v-2.7A5.5 5.5 0 017.4 12H7a4 4 0 01-4-4V5h3zm0 4H5v1a2 2 0 001 1.7zm12 0v2.7A2 2 0 0019 8V7z"/>'),
  pause: svg('<rect x="6" y="4.5" width="4.2" height="15" rx="1.3"/><rect x="13.8" y="4.5" width="4.2" height="15" rx="1.3"/>'),
  home: svg('<path d="M12 3l9.5 8.5h-2.8V21h-5v-6h-3.4v6h-5v-9.5H2.5z"/>'),
  redo: svg('<path d="M12 4a8 8 0 107.4 11h-3.3A5 5 0 1112 7v3l5-4.5L12 1z"/>'),
};
const qs = (d) => svg(d, ' class="qsv"');
const QIC = { coin: COIN, gem: GEM,
  run: qs('<circle cx="14" cy="4" r="2.4"/><path d="M10.5 7.5l4 1.2 2.2 3.3 3-.6.4 2-4.3.9-1.4-2-1.2 3.2 2.8 2.6V22h-2.2v-3l-3-2.6-1.6 3.6-4.6.3-.2-2.1 3.3-.3 2.4-6-1.6.6-1.3 2.6-1.9-.9 1.7-3.4z"/>'),
  flag: qs('<path d="M5 2h2v20H5zM8 3h11l-2.5 4L19 11H8z"/>'),
  jump: qs('<path d="M12 3l7 7h-4.5v5h-5v-5H5zM5 19h14v2.5H5z"/>'),
  slide: qs('<path d="M12 15l-7-7h4.5V3h5v5H19zM5 18.5h14V21H5z"/>'),
  turn: qs('<path d="M4 21v-8a6 6 0 016-6h6V3l6 5.5-6 5.5v-4h-6a3 3 0 00-3 3v8z"/>'),
  power: qs('<path d="M7 2h10v20l-5-3-5 3zM10 6v2h4V6zm-1 4v2h6v-2z" fill-rule="evenodd"/>') };
const STAR = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2l2.9 6.6 7.1.7-5.4 4.8 1.6 7L12 17.4 5.8 21.1l1.6-7L2 9.3l7.1-.7z"/></svg>';
const NODE = [[7, 74], [24, 36], [41, 70], [58, 30], [75, 66], [93, 28]];
const LOGO = '<div class="logo" data-t="CATCH"><span>CATCH</span></div>';
const WHY = { hit: ['ỐI! TÔNG TƯỜNG!', 'Tông trúng tường đá'], fall: ['TÕM!', 'Rơi xuống vực nước'], fire: ['CHÁY KHÉT!', 'Dính phải lửa'], eat: ['BỊ TÓM RỒI!', 'Quái đá tóm gọn'] };
export class UI {
  constructor(g) {
    this.g = g; this.cur = ''; this.sel = 0; this.selMode = 'run';
    const purse = `<span class="pill">${COIN}<b class="wc"></b></span><span class="pill">${GEM}<b class="wg"></b></span>`;
    $('#ui').innerHTML = `
<section id="menu" class="scr">
 <div class="topbar"><div class="chip">${ICON.trophy}<span><small>Kỷ lục</small><b class="bst">0</b></span></div><i class="sp"></i>${purse}<button class="rb" data-a="opts" aria-label="Cài đặt">${ICON.gear}</button></div>
 <header class="brand"><h1 class="vh">CATCH: Bí mật cố đô</h1>${LOGO}<p class="sub"><i></i>Bí mật cố đô<i></i></p></header>
 <div class="mbot">
  <button class="play" data-a="map"><span>${ICON.play}CHẠY</span><small class="pnext"></small></button>
  <nav class="tabs"><button class="tab" data-a="shop">${ICON.up}<span>Nâng cấp</span></button><button class="tab" data-a="heroes">${ICON.hero}<span>Nhân vật</span></button><button class="tab" data-a="quests">${ICON.quest}<span>Nhiệm vụ</span><i class="badge"></i></button></nav>
 </div>
 <p class="keys"><kbd>←</kbd><kbd>→</kbd> đổi làn, rẽ <kbd>↑</kbd> nhảy <kbd>↓</kbd> trượt</p></section>
<section id="select" class="scr">
 <div class="topbar"><button class="rb bk" data-a="back" aria-label="Quay lại">${ICON.back}</button><h2 class="ttl">Chọn nhân vật</h2><i class="sp"></i><span class="pill">${COIN}<b class="wc"></b></span></div>
 <div class="sinfo"><p class="sidx"></p><h3 class="sname"></h3><button class="rn" data-a="rn">✎ Đổi tên</button><p class="sdesc"></p><p class="sstat"></p></div>
 <button class="snav prev" data-a="prev" aria-label="Nhân vật trước">${ICON.back}</button><button class="snav next" data-a="next" aria-label="Nhân vật sau">${ICON.back}</button>
 <div class="sbot"><div class="cards"></div><button class="play sgo" data-a="go"></button><p class="shint">Kéo để xoay nhân vật<span class="kb"> · <kbd>←</kbd><kbd>→</kbd> đổi · <kbd>Enter</kbd> chọn</span></p></div></section>
<section id="map" class="scr">
 <div class="topbar"><button class="rb bk" data-a="back" aria-label="Quay lại">${ICON.back}</button><h2 class="ttl">Hành trình</h2><i class="sp"></i><span class="pill">${STAR}<b class="tst"></b></span><button class="btn2 sm" data-a="endless">Chạy vô tận</button></div>
 <div class="mapw"><svg class="mpath" viewBox="0 0 100 100" preserveAspectRatio="none"><path d="M${NODE.map(p => p.join(' ')).join(' L')}"/></svg><div class="nodes"></div></div>
 <aside class="lvcard"><p class="lvn"></p><h3 class="lvname"></h3><p class="lvtag"></p><p class="lvintro"></p><ul class="goals"></ul><button class="play lvgo" data-a="lvgo"></button></aside></section>
<section id="win" class="scr dim"><div class="card"><h2 class="big">Qua vòng!</h2><p class="wsub"></p><div class="wstars"><i>${STAR}</i><i>${STAR}</i><i>${STAR}</i></div><ul class="goals wgoals"></ul><div class="tiles"><div><b class="wsc"></b><small>Điểm</small></div><div><b class="wco"></b><small>Xu</small></div><div><b class="wdi"></b><small>Quãng đường</small></div></div><p class="wbonus"></p><button class="play wnext" data-a="wnext"></button><div class="brow"><button class="btn2" data-a="start">${ICON.redo}Chơi lại</button><button class="btn2" data-a="map">${ICON.home}Bản đồ</button></div></div></section>
<section id="quests" class="scr dim"><div class="card wide"><div class="ch"><h2>Nhiệm vụ hôm nay</h2><button class="rb sm" data-a="back" aria-label="Đóng">✕</button></div><div class="qlist"></div><p class="qnote">Nhiệm vụ mới xuất hiện mỗi ngày.</p></div></section>
<section id="intro" class="scr"><div class="lb t"></div><div class="lb b"></div><p class="cap"></p><button class="skip" data-a="skip">Bỏ qua<span class="kb"> <kbd>Enter</kbd></span></button></section>
<section id="hud" class="scr">
 <div class="hl"><div class="score">0</div><span class="mult">×2</span><div class="meter"><div class="mrow"><b class="dist">0 m</b><small class="next"></small></div><div class="mbar"><i></i></div></div></div>
 <div class="tr"><span class="pill cc">${COIN}<b>0</b></span><span class="pill gg">${GEM}<b>0</b></span><button class="rb" data-a="pause" aria-label="Tạm dừng">${ICON.pause}</button></div>
 <div class="pws"></div><div class="arrow"></div><div id="qpop"></div><p class="lvl"></p></section>
<section id="pause" class="scr dim"><div class="card"><h2 class="big">Tạm dừng</h2><div class="qmini"></div><button class="play" data-a="resume"><span>${ICON.play}Chạy tiếp</span></button><div class="brow"><button class="btn2" data-a="start">${ICON.redo}Chơi lại</button><button class="btn2" data-a="menu">${ICON.home}Menu</button></div></div></section>
<section id="over" class="scr dim">
 <div class="card rev"><p class="why"></p><h2 class="big">Hồi sinh?</h2><div class="ring"><svg viewBox="0 0 100 100"><circle cx="50" cy="50" r="44"/><circle class="rp" cx="50" cy="50" r="44"/></svg><button class="gemb" data-a="revive"></button></div><p class="have"></p><button class="lnk" data-a="nrev">Bỏ qua</button></div>
 <div class="card res"><div class="ban"><b class="bt"></b><small class="bs"></small></div><p class="lbl">Điểm</p><h2 class="os">0</h2><p class="rec">Kỷ lục mới!</p><div class="tiles"><div><b class="od"></b><small>Quãng đường</small></div><div><b class="oc"></b><small>Xu</small></div><div><b class="og"></b><small>Ngọc</small></div></div><div class="qmini"></div><button class="play" data-a="start"><span>${ICON.redo}Chạy lại</span></button><button class="btn2 omenu" data-a="menu">${ICON.home}Về màn hình chính</button></div></section>
<section id="shop" class="scr dim"><div class="card wide"><div class="ch"><h2>Nâng cấp bùa</h2><span class="pill">${COIN}<b class="wc"></b></span><button class="rb sm" data-a="back" aria-label="Đóng">✕</button></div><div class="list"></div></div></section>
<section id="opts" class="scr dim"><div class="card"><div class="ch"><h2>Cài đặt</h2><button class="rb sm" data-a="back" aria-label="Đóng">✕</button></div><button class="tog" data-a="music">Nhạc nền<b></b></button><button class="tog" data-a="sfx">Hiệu ứng âm thanh<b></b></button><button class="tog" data-a="q">Đồ họa<b></b></button><p class="cre">Âm thanh: TiengDong.com · Phông: Phudu, Be Vietnam Pro</p></div></section>
<section id="rename" class="scr dim"><div class="card"><div class="ch"><h2>Đặt tên</h2><button class="rb sm" data-a="rnx" aria-label="Đóng">✕</button></div><p class="rnhint"></p><input class="rnin" maxlength="14" autocomplete="off" spellcheck="false" aria-label="Tên nhân vật"><div class="brow"><button class="btn2" data-a="rnx">Hủy</button><button class="claim rnok" data-a="rnok">Lưu tên</button></div></div></section>
<div id="toast"></div><div id="cd"></div><div id="fade"></div>`;
    $('#ui').addEventListener('click', (e) => { const b = e.target.closest('[data-a]'); if (!b || b.disabled) return; g.audio.unlock(); g.audio.play('click'); this.act(b.dataset.a, b.dataset.v); b.blur(); });
    $('#ui').addEventListener('pointerover', (e) => { const b = e.target.closest('button'); if (!b || b === this.hov || e.pointerType === 'touch' || b.disabled) return; this.hov = b; g.audio.play('click', 1.7, .3, .04); });
    $('#ui').addEventListener('pointerout', (e) => { if (!e.relatedTarget || !this.hov?.contains(e.relatedTarget)) this.hov = null; });
    this.pw = {}; for (const k in PW) { const d = document.createElement('div'); d.className = 'pw'; d.style.setProperty('--c', PW[k][3]); d.innerHTML = `<span>${PW[k][2]}</span>`; $('.pws').append(d); this.pw[k] = d; }
    $('.cards').innerHTML = g.HEROES.map((h, i) => `<button class="hc" data-a="pick" data-v="${i}" aria-label="${h.name}"><i style="--c:${h.shirt}"></i><u></u><b></b></button>`).join('');
    if (g.mini) $('#hud').append(g.mini.cv); this.lvSel = 0;
    this.e = { s: $('.score'), d: $('.dist'), c: $('.cc b'), g: $('.gg b'), a: $('.arrow'), n: $('.next'), bar: $('.mbar i'), m: $('.mult') };
  }
  hero() { return this.g.HEROES[this.sel]; }
  // tên người chơi tự đặt cho từng nhân vật, không đặt thì dùng tên gốc
  name(id) { const s = this.g.save, h = this.g.HEROES.find(x => x.id === id) || this.g.HEROES[0]; return (s.names && s.names[h.id]) || h.name; }
  rename(id, back) { this.rnId = id; this.rnBack = back || this.cur || 'menu'; const first = !this.g.save.named; $('.rnhint').textContent = first ? 'Anh muốn gọi nhân vật của mình là gì? Có thể đổi lại bất cứ lúc nào ở màn chọn nhân vật.' : 'Tối đa 14 ký tự.'; const i = $('.rnin'); i.value = this.g.save.names?.[id] || ''; i.placeholder = this.g.HEROES.find(x => x.id === id).name; this.show('rename'); setTimeout(() => i.focus(), 60); }
  pick(i) { const n = this.g.HEROES.length; this.sel = (i + n) % n; this.g.setHero(this.hero().id); this.g.spin(); const e = $('.sinfo'); e.classList.remove('sw'); void e.offsetWidth; e.classList.add('sw'); }
  openMap() { const s = this.g.save, i = LEVELS.findIndex(l => l.id === s.lvLast); let j = LEVELS.findIndex(l => unlocked(s, l) && !stars(s, l.id)); if (j < 0) j = Math.max(0, i); this.lvSel = j; this.show('map'); }
  openSel(mode, from) { const s = this.g.save; this.selMode = mode; this.selFrom = from || 'menu'; this.sel = Math.max(0, this.g.HEROES.findIndex(h => h.id === s.hero)); this.g.spin(); this.show('select'); }
  act(a, v) {
    const g = this.g, s = g.save;
    ({ start: () => { clearInterval(this.rt); g.audio.hold(false); g.start(); }, shop: () => this.show('shop'), opts: () => this.show('opts'), quests: () => this.show('quests'),
      back: () => { g.setHero(s.hero); this.show(this.cur === 'select' && this.selFrom === 'map' ? 'map' : 'menu'); },
      map: () => { clearInterval(this.rt); if (g.S.mode !== 'menu') g.toMenu(); this.openMap(); }, lvpick: () => { this.lvSel = +v; this.fill(); }, endless: () => { g.setLevel('endless'); this.openSel('run', 'map'); },
      lvgo: () => { const l = LEVELS[this.lvSel]; if (!unlocked(s, l)) { this.toast('Hoàn thành vòng trước để mở'); return; } g.setLevel(l.id); this.openSel('run', 'map'); },
      wnext: () => { const n = this.wo?.next; if (n) { g.setLevel(n.id); g.intro(); } else this.act('map'); }, pause: () => g.pause(true), resume: () => g.pause(false), menu: () => { clearInterval(this.rt); g.audio.hold(false); const lv = !g.S.lv.endless; g.toMenu(); if (lv) this.openMap(); },
      revive: () => { clearInterval(this.rt); g.revive(); }, nrev: () => this.results(),
      select: () => this.openSel('run'), heroes: () => this.openSel('pick'),
      rn: () => this.rename(this.hero().id, 'select'),
      rnok: () => { const v = $('.rnin').value.replace(/\s+/g, ' ').trim().slice(0, 14); s.names ??= {}; if (v) s.names[this.rnId] = v; else delete s.names[this.rnId]; s.named = true; this.show(this.rnBack); if (v) this.toast('Chào ' + v + '!'); },
      rnx: () => { s.named = true; this.show(this.rnBack); },
      prev: () => this.pick(this.sel - 1), next: () => this.pick(this.sel + 1), pick: () => this.pick(+v), skip: () => g.skipIntro(),
      claim: () => { const p = g.quests.claim(+v); if (p) { g.audio.play('gem'); this.toast('+' + fmt(p) + ' xu'); } },
      go: () => { const h = this.hero(); if (!s.owned.includes(h.id)) { if (s.coins < h.price) { this.toast('Còn thiếu ' + fmt(h.price - s.coins) + ' xu'); return; } s.coins -= h.price; s.owned.push(h.id); g.audio.play('gem'); this.toast('Đã mở khóa ' + h.name + '!'); s.hero = h.id; return; } s.hero = h.id; g.setHero(h.id); if (this.selMode === 'run') g.intro(); else this.show('menu'); },
      music: () => { s.music = !s.music; g.audio.volumes(); }, sfx: () => { s.sfx = !s.sfx; g.audio.volumes(); }, q: () => { s.q = { low: 'med', med: 'high', high: 'low' }[s.q]; g.resize(); },
      up: () => { const c = COST[s.up[v]]; if (c && s.coins >= c) { s.coins -= c; s.up[v]++; g.audio.play('power'); } } })[a]?.();
    g.persist(); this.fill();
  }
  // phím ngoài lượt chạy; trả về true nếu đã xử lý
  key(e) {
    const k = e.code, c = this.cur, ok = k === 'Enter' || k === 'Space', esc = k === 'Escape' || k === 'Backspace', snd = () => this.g.audio.play('click');
    if (c === 'menu') { const bs = [...$$('#menu .tabs button')], i = bs.indexOf(document.activeElement);
      if (k === 'ArrowLeft' || k === 'ArrowRight') { const d = k === 'ArrowRight' ? 1 : -1, n = bs.length; bs[i < 0 ? (d > 0 ? 0 : n - 1) : (i + d + n) % n].focus(); this.g.audio.play('click', 1.7, .35); return true; }
      if (ok && i < 0) { snd(); this.act('map'); return true; } }
    else if (c === 'select') {
      if (k === 'ArrowLeft' || k === 'KeyA') { this.g.audio.play('click', 1.3, .6); this.act('prev'); return true; }
      if (k === 'ArrowRight' || k === 'KeyD') { this.g.audio.play('click', 1.3, .6); this.act('next'); return true; }
      if (ok) { snd(); this.act('go'); return true; } if (esc) { snd(); this.act('back'); return true; } }
    else if (c === 'over') { if (ok && !(e.target instanceof HTMLButtonElement)) { snd(); this.act(this.phase === 'rev' ? 'nrev' : 'start'); return true; } if (esc && this.phase !== 'rev') { snd(); this.act('menu'); return true; } }
    else if (c === 'map') { if (k === 'ArrowLeft' || k === 'ArrowRight') { this.lvSel = Math.max(0, Math.min(LEVELS.length - 1, this.lvSel + (k === 'ArrowRight' ? 1 : -1))); this.g.audio.play('click', 1.3, .6); this.fill(); return true; } if (ok) { snd(); this.act('lvgo'); return true; } if (esc) { snd(); this.act('back'); return true; } }
    else if (c === 'win') { if (ok && !(e.target instanceof HTMLButtonElement)) { snd(); this.act('wnext'); return true; } if (esc) { snd(); this.act('map'); return true; } }
    else if (c === 'rename') { if (k === 'Enter') { this.act('rnok'); return true; } if (k === 'Escape') { this.act('rnx'); return true; } }
    else if ((c === 'shop' || c === 'opts' || c === 'quests') && esc) { snd(); this.act('back'); return true; }
    return false;
  }
  qrows(mini) { const Q = this.g.quests; return Q.list.map((q, i) => { const f = Q.info(q), p = q.prog / q.goal; return `<div class="q ${f.done ? 'done' : ''} ${q.claimed ? 'got' : ''}"><span class="qi">${QIC[f.ic]}</span><div class="qb"><b>${f.txt}</b><div class="qbar"><i style="width:${p * 100}%"></i></div><small>${fmt(q.prog)} / ${fmt(q.goal)}</small></div>${mini ? (f.done ? '<em>✔</em>' : '') : q.claimed ? '<em>Đã nhận</em>' : f.done ? `<button class="claim" data-a="claim" data-v="${i}">Nhận ${COIN}${f.pay}</button>` : `<span class="pay">${COIN}${f.pay}</span>`}</div>`; }).join(''); }
  fill() {
    const { save: s, HEROES, quests: Q } = this.g; $$('.wc').forEach(e => { e.textContent = fmt(s.coins); }); $$('.wg').forEach(e => { e.textContent = fmt(s.gems); });
    $('.bst').textContent = fmt(s.best); const r = Q.ready, bd = $('.badge'); bd.textContent = r; bd.style.display = r ? '' : 'none';
    if (this.cur === 'quests') $('.qlist').innerHTML = this.qrows(false); if (this.cur === 'pause' || this.cur === 'over') $$('.qmini').forEach(e => { e.innerHTML = this.qrows(true); });
    $('#shop .list').innerHTML = Object.keys(PW).map(k => { const l = s.up[k], c = COST[l]; return `<div class="it" style="--c:${PW[k][3]}"><span class="em">${PW[k][2]}</span><div><b>${PW[k][0]}</b><small>${PW[k][1]}, ${this.g.DUR(k).toFixed(1).replace('.', ',').replace(',0', '')} giây</small><div class="lv">${COST.map((_, i) => `<i class="${i < l ? 'on' : ''}"></i>`).join('')}</div></div>${c ? `<button class="claim" data-a="up" data-v="${k}" ${s.coins < c ? 'disabled' : ''}>${COIN}${fmt(c)}</button>` : '<em>Tối đa</em>'}</div>`; }).join('');
    { const nl = LEVELS.find(l => unlocked(s, l) && !stars(s, l.id)); $('.pnext').textContent = nl ? 'Vòng ' + nl.n + ' · ' + nl.name : 'Hành trình'; }
    if (this.cur === 'map') this.fillMap();
    const h = this.hero(), own = s.owned.includes(h.id);
    $('.ttl').textContent = this.selMode === 'run' ? 'Chọn nhân vật' : 'Nhân vật';
    $('.sidx').textContent = String(this.sel + 1).padStart(2, '0') + ' / ' + String(HEROES.length).padStart(2, '0'); $('.sname').textContent = this.name(h.id); $('.sdesc').textContent = h.desc;
    $('.sstat').innerHTML = s.hero === h.id ? '<em>Đang dùng</em>' : own ? '<em>Đã có</em>' : `${ICON.lock}<span>Mở khóa bằng ${COIN}<b>${fmt(h.price)}</b> xu</span>`;
    const go = $('.sgo'); go.classList.toggle('buy', !own); go.disabled = !own && s.coins < h.price; go.innerHTML = own ? `<span>${this.selMode === 'run' ? ICON.play + 'Chạy' : 'Dùng nhân vật này'}</span>` : `<span>${ICON.lock}Mở khóa ${COIN}${fmt(h.price)}</span>`;
    $$('.hc').forEach((c, i) => { const id = HEROES[i].id, o = s.owned.includes(id); const nm = this.name(id); c.querySelector('u').textContent = nm; c.querySelector('i').textContent = nm[0]; c.classList.toggle('on', i === this.sel); c.classList.toggle('lock', !o); c.querySelector('b').innerHTML = s.hero === id ? 'Đang dùng' : o ? 'Đã có' : COIN + fmt(HEROES[i].price); });
    const t = $$('.tog b'); t[0].textContent = s.music ? 'Bật' : 'Tắt'; t[1].textContent = s.sfx ? 'Bật' : 'Tắt'; t[2].textContent = { low: 'Nhẹ', med: 'Vừa', high: 'Đẹp' }[s.q];
  }
  fillMap() {
    const s = this.g.save, ts = totalStars(s), nm = this.name(s.hero); $('.tst').textContent = ts + ' / ' + LEVELS.length * 3;
    const lv = LEVELS;
    $('.nodes').innerHTML = lv.map((l, i) => { const m = stars(s, l.id), op = unlocked(s, l), cur = op && !m, k = LEVELS.indexOf(l); return `<button class="node ${m ? 'done' : ''} ${op ? '' : 'lock'} ${cur ? 'cur' : ''} ${k === this.lvSel ? 'sel' : ''}" style="left:${NODE[i][0]}%;top:${NODE[i][1]}%" data-a="lvpick" data-v="${k}" aria-label="Vòng ${l.n}: ${l.name}"><b>${op ? l.n : ICON.lock}</b><em>${l.name}</em><span>${[0, 1, 2].map(q => `<i class="${m >> q & 1 ? 'on' : ''}">${STAR}</i>`).join('')}</span></button>`; }).join('');
    const l = LEVELS[this.lvSel], m = stars(s, l.id), op = unlocked(s, l);
    $('.lvn').textContent = 'Vòng ' + l.n + ' / ' + LEVELS.length; $('.lvname').textContent = l.name; $('.lvtag').textContent = l.tag; $('.lvintro').textContent = '“' + l.intro.replace('{n}', nm) + '”';
    $('.lvcard .goals').innerHTML = [`Về đích ${fmt(l.len)} m`, `Nhặt ${l.coins} xu`, 'Không vấp lần nào'].map((t, q) => `<li class="${m >> q & 1 ? 'ok' : ''}">${STAR}<span>${t}</span></li>`).join('');
    const b = $('.lvgo'); b.disabled = !op; b.innerHTML = op ? `<span>${ICON.play}${m ? 'Chơi lại' : 'Chạy'}</span>` : '<span>Chưa mở</span><small>Về đích vòng trước để mở</small>';
  }
  win(o) {
    this.wo = o; this.show('win'); $('.wsub').textContent = 'Vòng ' + o.lv.n + ' · ' + o.lv.name;
    $$('.wstars i').forEach((e, k) => { e.className = ''; if (o.mask >> k & 1) setTimeout(() => { if (this.cur === 'win') { e.className = 'on'; this.g.audio.play('coin', 1 + k * .15, 1.4); } }, 500 + k * 380); });
    $('.wgoals').innerHTML = [`Về đích ${fmt(o.lv.len)} m`, `Nhặt ${o.lv.coins} xu (được ${o.coins})`, 'Không vấp lần nào'].map((t, k) => `<li class="${o.mask >> k & 1 ? 'ok' : 'no'}">${STAR}<span>${t}</span></li>`).join('');
    $('.wsc').textContent = fmt(o.sc); $('.wco').textContent = fmt(o.coins); $('.wdi').textContent = fmt(o.dist) + ' m'; $('.wbonus').innerHTML = o.bonus ? `Thưởng lần đầu về đích: ${COIN} +${o.bonus}` : '';
    $('.wnext').innerHTML = o.next ? `<span>${ICON.play}Vòng tiếp</span><small>${o.next.name}</small>` : `<span>${ICON.home}Bản đồ</span>`;
  }
  show(id) {
    const was = this.cur; this.cur = id; $$('.scr').forEach(e => e.classList.toggle('on', e.id === id)); this.fill();
    const el = document.getElementById(id); if (el && was !== id) { el.classList.remove('in'); void el.offsetWidth; el.classList.add('in'); }
  }
  cap(t, c = '') { const e = $('.cap'); e.className = 'cap'; void e.offsetWidth; e.textContent = t; if (t) e.className = 'cap on ' + c; }
  flash() { const e = $('#fade'); e.className = ''; void e.offsetWidth; e.className = 'on'; }
  // kết thúc lượt: còn đủ ngọc thì mời hồi sinh 5 giây, rồi mới hiện bảng điểm
  over(o) {
    this.o = o; this.show('over'); const s = this.g.save, [bt, bs] = WHY[o.kind] || WHY.hit; $('.why').textContent = bs; $('.bt').textContent = bt; $('.bs').textContent = bs;
    clearInterval(this.rt); if (s.gems >= o.cost) { this.phase = 'rev'; $('#over').className = 'scr dim on in p-rev'; $('.gemb').innerHTML = `${GEM}<b>${o.cost}</b>`; $('.have').innerHTML = `Đang có ${GEM} ${s.gems}`; const rp = $('.rp'); rp.style.transition = 'none'; rp.style.strokeDashoffset = 0; void rp.offsetWidth; rp.style.transition = 'stroke-dashoffset 5s linear'; rp.style.strokeDashoffset = 276.5; this.rt = setTimeout(() => this.results(), 5000); }
    else this.results();
  }
  results() {
    clearTimeout(this.rt); if (this.cur !== 'over') return; this.phase = 'res'; const o = this.o; $('#over').className = 'scr dim on in p-res'; this.fill();
    { const lv = this.g.S.lv, b = $('.omenu'); b.dataset.a = lv.endless ? 'menu' : 'map'; b.innerHTML = lv.endless ? ICON.home + 'Về màn hình chính' : ICON.home + 'Bản đồ'; if (!lv.endless) $('.bs').textContent = 'Vòng ' + lv.n + ' · ' + lv.name; }
    $('.rec').style.display = o.rec ? '' : 'none'; $('.od').textContent = fmt(o.dist) + ' m'; $('.oc').textContent = fmt(o.coins); $('.og').textContent = o.gems;
    const e = $('.os'), t0 = performance.now(), D = Math.min(1400, 400 + o.sc / 20); cancelAnimationFrame(this.ca); const tick = (t) => { const q = Math.min(1, (t - t0) / D); e.textContent = fmt(o.sc * (1 - Math.pow(1 - q, 3))); if (q < 1) this.ca = requestAnimationFrame(tick); else if (o.rec) this.g.audio.play('gem', 1.1, .7); }; this.ca = requestAnimationFrame(tick); e.textContent = '0';
  }
  quest(q) { const f = this.g.quests.info(q), e = $('#qpop'); e.innerHTML = `<span>✔</span><div><small>Hoàn thành nhiệm vụ</small><b>${f.txt}</b></div>`; e.className = ''; void e.offsetWidth; e.className = 'on'; this.g.audio.play('power', 1.2, .6); }
  toast(t, c = '') { const e = $('#toast'); e.className = ''; void e.offsetWidth; e.textContent = t; e.className = 'on ' + c; }
  countdown(f) { let n = 3; const e = $('#cd'); clearInterval(this.ci); const k = () => { if (this.cur !== 'hud') { clearInterval(this.ci); e.textContent = ''; return; } if (n === 0) { clearInterval(this.ci); e.textContent = ''; return f(); } e.textContent = n--; e.className = ''; void e.offsetWidth; e.className = 'on'; }; k(); this.ci = setInterval(k, 550); }
  bump() { const e = $('.cc'); e.classList.remove('b'); void e.offsetWidth; e.classList.add('b'); }
  hud() { if (this.cur !== 'hud') return; const { S, score, DUR } = this.g, e = this.e, set = (n, v) => { if (n._v !== v) { n._v = v; n.textContent = v; } }; set(e.s, fmt(score())); set(e.d, fmt(S.dist) + ' m'); set(e.c, fmt(S.coins)); set(e.g, S.gems);
    const lv = S.lv, nx = (Math.floor(S.dist / 500) + 1) * 500; set(e.n, lv.endless ? 'Mốc ' + fmt(nx) + ' m' : 'Đích ' + fmt(lv.len) + ' m'); const p = (lv.endless ? (S.dist % 500) / 500 : Math.min(1, S.dist / lv.len)).toFixed(3); if (e.bar._p !== p) { e.bar._p = p; e.bar.style.transform = `scaleX(${p})`; } e.m.classList.toggle('on', S.pw.x2 > 0);
    set($('.lvl'), lv.endless ? '' : 'Vòng ' + lv.n + ' · ' + lv.name);
    for (const k in this.pw) { const v = S.pw[k], d = this.pw[k]; d.classList.toggle('on', v > 0); if (v > 0) d.style.setProperty('--p', v / DUR(k)); }
    const left = S.seg.L - S.s, on = left < S.speed * 1.35 && left > -2 && S.pw.boost <= 0 && S.mode === 'run', x = S.seg.exit; const t = !on ? '' : S.buf ? 'ok' : x; if (e.a._t !== t) { e.a._t = t; e.a.className = 'arrow ' + (t ? 'on ' + t : ''); e.a.innerHTML = !t || t === 'ok' ? '' : (x !== 'R' ? '<span class="l"></span>' : '') + (x !== 'L' ? '<span class="r"></span>' : ''); } }
}
