import { Hero, HEROES } from './cast.js'; import { Beast } from './nghe.js';
export function bakeAll(only) { for (const h of HEROES) if (!only || only.includes(h.id)) new Hero(h); if (!only || only.includes('beast')) new Beast(); }
