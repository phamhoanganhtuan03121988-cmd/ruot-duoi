import './style.css';
import bin from '../assets/models.bin';
import { loadModels } from './sculpt.js'; import { loadActors } from './actor.js';
loadModels(bin).then(() => loadActors().catch((e) => console.error(e))).then(() => import('./main.js')).catch((e) => { console.error(e); document.getElementById('load').textContent = 'Trình duyệt này quá cũ, anh cập nhật Chrome hoặc Edge nhé.'; });
