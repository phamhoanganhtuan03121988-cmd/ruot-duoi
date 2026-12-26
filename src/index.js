import './style.css';
import bin from '../assets/models.bin';
import { loadModels } from './sculpt.js'; import { loadActors } from './actor.js';
// màn hình tải: thanh tiến độ theo từng chặng thật, xong thì chờ người chơi bấm vào (để mở được âm thanh)
const L = document.getElementById('load'), TIPS = ['Đang nhảy mà vuốt xuống thì rơi nhanh xuống đất.', 'Nam châm hút xu ở cả ba làn.', 'Vấp hai lần liền nhau là bị quái đá tóm.', 'Ngọc dùng để hồi sinh khi lỡ ngã.', 'Mũi tên vàng hiện ra là sắp tới khúc cua.', 'Khiên thần đỡ được một lần va chạm.'];
L.querySelector('.ldtip').textContent = 'Mẹo: ' + TIPS[Math.floor(Math.random() * TIPS.length)];
const paint = () => new Promise(r => requestAnimationFrame(() => setTimeout(r, 0)));
window.__ld = (p, m) => { L.querySelector('.ldbar i').style.width = p + '%'; if (m) L.querySelector('.ldmsg').textContent = m; return paint(); };
window.__ldDone = (enter) => { window.__ld(100, 'Cổng thành đã mở'); L.classList.add('ready'); let done = false; const go = (e) => { if (done || (e.type === 'keydown' && (e.repeat || e.altKey || e.ctrlKey || e.metaKey))) return; done = true; e.preventDefault?.(); e.stopImmediatePropagation?.(); removeEventListener('keydown', go, true); L.removeEventListener('pointerup', go); L.classList.add('gone'); enter(); }; addEventListener('keydown', go, true); L.addEventListener('pointerup', go); };
(async () => {
  await window.__ld(6, 'Đang nặn tượng đá…'); await loadModels(bin);
  await window.__ld(38, 'Đang gọi các nhân vật…'); await loadActors().catch((e) => console.error(e));
  await window.__ld(58, 'Đang dựng cố đô…'); await import('./main.js');
})().catch((e) => { console.error(e); L.querySelector('.ldmsg').textContent = 'Trình duyệt này quá cũ, anh cập nhật Chrome hoặc Edge nhé.'; });
