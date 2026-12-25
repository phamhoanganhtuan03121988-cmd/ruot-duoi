// Bot chơi thử để kiểm tra đường chạy luôn vượt qua được (chỉ nạp khi test)
window.botStep = () => {
  const { S, input, world } = G_, sg = S.seg, v = S.speed; if (S.mode !== 'run') return;
  if (sg.L - S.s < 7 && !S.buf) input(sg.exit === 'T' ? (Math.random() < .5 ? 'L' : 'R') : sg.exit);
  const X = (l) => (l - 1) * 2.1, hits = (l, a, b) => sg.obs.filter(o => o.b > a && o.a < b && X(l) + .3 > o.x0 && X(l) - .3 < o.x1);
  const near = hits(S.lane, S.s, S.s + v * .75).sort((a, b) => a.a - b.a)[0]; if (!near || sg.L - S.s < 9) return;
  const d = near.a - S.s, side = near.t === 'block' || near.t === 'fire' || (near.t === 'pit' && !near.full);
  if (side) { const free = [0, 1, 2].filter(l => !hits(l, S.s - .5, near.b + 1).some(o => o.t === 'block' || o.t === 'fire' || (o.t === 'pit' && !o.full))).sort((a, b) => Math.abs(a - S.lane) - Math.abs(b - S.lane))[0]; if (free !== undefined && free !== S.lane) return input(free < S.lane ? 'L' : 'R'); }
  if (near.t === 'log' && d < v * .2 && S.y <= 0) input('U'); else if (near.t === 'pit' && d < v * .1 && S.y <= 0) input('U'); else if (near.t === 'beam' && d < v * .22 && S.slide <= .1) input('D');
};
window.sim = (sec, dt = 1 / 60) => { const n = sec / dt; for (let i = 0; i < n; i++) { botStep(); G_.step(dt); } };
window.freeze = () => { window.requestAnimationFrame = () => 0; };
window.until = (f, max = 200) => { for (let i = 0; i < max * 60 && !f(); i++) { if (G_.S.mode !== 'run') G_.start(); botStep(); G_.step(1 / 60); } };
window.shot = () => { G_.draw(); G_.ui.hud(); document.getElementById('toast').style.display = 'none'; return [G_.S.mode, G_.S.dead, G_.S.dist | 0, G_.S.seg.kind].join(); };
