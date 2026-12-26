// Âm thanh: tiếng động tải từ https://TiengDong.com; nhạc (menu, music, chase), tiếng xu, ngọc, bùa, nút bấm do game tự soạn, có dùng mẫu trống và tiếng xu của TiengDong.com
import coin from '../assets/sfx/coin.mp3'; import jump from '../assets/sfx/jump.mp3'; import turn from '../assets/sfx/turn.mp3'; import slide from '../assets/sfx/slide.mp3';
import step1 from '../assets/sfx/step1.mp3'; import step2 from '../assets/sfx/step2.mp3'; import power from '../assets/sfx/power.mp3'; import gem from '../assets/sfx/gem.mp3'; import brk from '../assets/sfx/break.mp3';
import boost from '../assets/sfx/boost.mp3'; import roar1 from '../assets/sfx/roar1.mp3'; import roar2 from '../assets/sfx/roar2.mp3'; import scream from '../assets/sfx/scream.mp3'; import hit from '../assets/sfx/hit.mp3';
import smash from '../assets/sfx/smash.mp3'; import splash from '../assets/sfx/splash.mp3'; import gong from '../assets/sfx/gong.mp3'; import click from '../assets/sfx/click.mp3';
import forest from '../assets/sfx/forest.mp3'; import music from '../assets/sfx/music.mp3'; import chase from '../assets/sfx/chase.mp3'; import menu from '../assets/sfx/menu.mp3';
const SRC = { coin, jump, turn, slide, step1, step2, power, gem, break: brk, boost, roar1, roar2, scream, hit, smash, splash, gong, click, forest, music, chase, menu };
const VOL = { coin: .36, jump: .55, turn: .5, slide: .45, step1: .3, step2: .3, power: .65, gem: .8, break: .7, boost: .7, roar1: .75, roar2: .75, scream: .5, hit: .7, smash: .6, splash: .8, gong: .6, click: .22 };
const LOOP = { forest: .3, music: .48, chase: 0, menu: .55 };
const LEN = { music: 50.526327, menu: 58.181814, chase: 12.631587 }; // độ dài vòng lặp đúng phách; đoạn dư cuối file trùng với đoạn đầu
export class Audio {
  constructor(set) { this.set = set; this.buf = {}; this.loops = {}; this.last = {}; }
  async unlock() {
    if (this.ctx) { if (this.ctx.state === 'suspended' && !this.held) this.ctx.resume(); return; }
    const c = this.ctx = new (window.AudioContext || window.webkitAudioContext)(); this.fx = c.createGain(); this.mu = c.createGain(); const cp = c.createDynamicsCompressor(); cp.threshold.value = -12; this.fx.connect(cp); this.mu.connect(cp); cp.connect(c.destination); this.volumes();
    await Promise.all(Object.entries(SRC).map(async ([k, u8]) => { try { this.buf[k] = await c.decodeAudioData(u8.slice().buffer); } catch (e) { console.warn('audio', k, e); } }));
    for (const k in LOOP) { const g = c.createGain(); g.gain.value = 0; g.connect(this.mu); this.loops[k] = g; } this.from('forest', 'menu', 'music', 'chase');
    this.mode(this.m || 'menu');
  }
  from(...ks) { const c = this.ctx, t = c.currentTime + .03; for (const k of ks) { const b = this.buf[k]; if (!b || !this.loops[k]) continue; const o = (this.node ??= {})[k]; if (o) o.stop(); const s = this.node[k] = c.createBufferSource(); s.buffer = b; s.loop = true; s.loopStart = LEN[k] ? .1 : .03; s.loopEnd = LEN[k] ? .1 + LEN[k] : b.duration - .06; s.connect(this.loops[k]); s.start(t); } }
  volumes() { if (!this.ctx) return; this.fx.gain.value = this.set.sfx ? 1 : 0; this.mu.gain.value = this.set.music ? 1 : 0; }
  hold(b) { this.held = b; if (this.ctx) b ? this.ctx.suspend() : this.ctx.resume(); }
  fade(k, v, t = .6) { const g = this.loops[k]; if (g) g.gain.setTargetAtTime(v, this.ctx.currentTime, t / 3); }
  mode(m) { if (m === 'run' && this.pm !== 'run' && this.ctx) this.from('music', 'chase'); if (this.ctx) this.pm = m; this.m = m; const T = { menu: { menu: .55, forest: .35, music: 0, chase: 0 }, run: { menu: 0, forest: .25, music: .48, chase: 0 }, over: { menu: .4, forest: .35, music: 0, chase: 0 }, intro: { menu: 0, forest: .3, music: 0, chase: .32 } }[m]; for (const k in T) this.fade(k, T[k], 1.2); }
  danger(d) { if (this.m === 'run' && Math.abs(d - (this.dg ?? -1)) > .04) { this.dg = d; this.fade('chase', d * .42, .5); this.fade('music', .48 - d * .12, .5); } }
  play(k, rate = 1, vol = 1, gap = 0, pan = 0) { const c = this.ctx, b = this.buf[k]; if (!c || !b || c.state !== 'running') return; const t = c.currentTime; if (gap && t - (this.last[k] || -9) < gap) return; this.last[k] = t; const s = c.createBufferSource(), g = c.createGain(); s.buffer = b; s.playbackRate.value = rate; g.gain.value = VOL[k] * vol; let o = s.connect(g); if (pan && c.createStereoPanner) { const p = c.createStereoPanner(); p.pan.value = pan; o = o.connect(p); } o.connect(this.fx); s.start(); }
}
