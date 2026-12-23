// Toute la logique du braquage, sans image ni son : jouée par main.js, testée en accéléré par tools/bot.mjs.
import * as M from './map.js';
import { CREW, JOBS, SPEC, KIND, MODES, EXITS, DIFF, ARMES, DLG, VARGA } from './data.js';
const { COFFRES, path, groundY, sees, setGate, zoneAt } = M;
const S_ = -5, clamp = (v, a, b) => Math.max(a, Math.min(b, v)), dist = (a, b) => Math.hypot(a.x - b.x, a.z - b.z) + Math.abs(a.y - b.y) * 2;
const QUAI = { x: 12.2, y: S_, z: -12.6 }, IN = { hall: { x: 0, y: 0, z: 38, n: 'l’entrée' }, nordA: { x: -8, y: 0, z: -27, n: 'la porte des archives' }, nordB: { x: 19, y: 0, z: -27, n: 'la porte des vestiaires' }, etageA: { x: -21.5, y: 4.6, z: -18.5, n: 'les fenêtres ouest' }, etageB: { x: 22.5, y: 4.6, z: -17, n: 'le toit, côté directeur' }, quai: { x: 12, y: S_, z: -41, n: 'le quai' } };
export const BARR = { hall: [0, 0, 18.7, 0], nordA: [-8, 0, -19.2, 0], nordB: [19, 0, -19.2, 0], etageA: [-22.6, 4.6, -18.6, 0], etageB: [22.5, 4.6, -18.4, 0], quai: [12, S_, -20.8, 0] };
const SPOTS = []; for (let k = 0; k < 2; k++) for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) SPOTS.push([(k ? 3.2 : -7.4) + i * 1.35, 8.1 + j * 1.25]);
export const POINTS = { badge: [18, 4.6, -12.9], poste: [20.6, 0, 13.5], elec: [-21.9, 0, -16], volet: [7.2, S_, -20.9], eau: [-18.7, 0, -16.4], rails: [6, S_, -2], occulte: [3.6, 0, 18.6], tunnelMur: [8, S_, 9], porteC: [-2.7, S_, 5], tel: [0, 0, 11.6], videos: [20.6, 0, 16] };

export function createSim(opt = {}, saved) {
  const k = opt.court ? 2 : 1, D = DIFF[opt.diff || 'normal']; let ev = [], rnd = Math.random;
  if (opt.seed) { let s = opt.seed | 0; rnd = () => { s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  const emit = (t, d) => ev.push([t, d]); const R = (a, b) => a + rnd() * (b - a);
  for (const g of ['coffre', 'tunnel', 'quai']) setGate(g, saved ? saved.gates[g] : true);
  const S = saved || {
    v: 1, opt, t: 0, act: 1, tA: 0, gates: { coffre: true, tunnel: true, quai: true }, masque: false, alarme: false, siege: false, tSiege: 0, fin: null, tFin: 0,
    conf: 30, peur: 50, press: 0, susp: 0, badge: false, ecm: 2, pieces: 10, bidons: 12, eau: false, rails: false, occulte: false, courant: 1, lignes: false, phones: false, videos: false, poste: false,
    drills: [], cof: COFFRES.map(() => ({ s: 0, p: 0, reste: 0, v: 1 })), ouverts: 0, porte: 0, sacs: [], quai: [], perdus: 0, prio: 'proche', mode: 'normal',
    barr: {}, faille: null, tunnel: 0, eauT: 0, delais: 0, prom: [], promOk: 0, promKo: 0, helico: false, negT: 0, negB: 0, sonne: 0, nAppels: 0, morts: { otages: 0, police: 0, equipe: 0 }, blesses: 0,
    vague: 0, vT: 0, vOn: 0, pol: [], pid: 1, sniper: 0, reb: 120, exit: null, ch: [], chT: 0, rappel: false, dlg: null, q: [], fait: {}, comp: 0, stat: { tirs: 0, liberes: 0, sacsMoi: 0, reanim: 0 }, bras: 1,
    pl: { x: -3.5, y: 0, z: 16, yaw: 0, hp: 100, arm: 100, down: 0, sac: null, vies: 2, regen: 0 }, crew: [], ot: [],
  };
  if (!saved) {
    const st = { marteau: [-5, 12.2], enclume: [-7.3, 11], velours: [4.8, 14.5], ferraille: [7.5, 11.4], tenor: [3, 4], pixel: [12, 13], machiniste: [-3, 12.6], balcon: [12, 17] };
    for (const c of CREW) S.crew.push({ id: c.id, n: c.n, mod: c.mod, arme: c.arme, job: c.job, x: st[c.id][0], y: 0, z: st[c.id][1], yaw: R(0, 6), hp: 100, moral: c.moral, fat: 0, st: 'ok', nd: 0, an: 'idle', w: 0, cart: null, tir: 0 });
    // 26 civils, 6 vigiles (les 3 otages clés : directeur, médecin, fille du ministre)
    const civ = [[-9, 7], [-3, 14.5], [2.6, 13], [6, 16], [9, 13], [-11, 15], [-6, 3], [0, 3], [5.5, 3], [11, 8], [-18, 8.8], [-17, 13], [-19, 16.6], [-7.4, 9], [7.7, 9.2], [2, 6], [-8.5, -7, 0], [-4.5, -7, 0], [4.5, -7, 0], [8.5, -7, 0], [-10, -15, 0], [6, -16, 0], [-20, -10, 4.6], [-10, -15, 4.6], [0, -10, 4.6], [18, -15.9, 4.6]];
    const vig = [[-1.8, 17.6], [2.5, 1.9], [11.8, 6], [20.3, 11.8], [-3, -2.6], [12, 3]];
    civ.forEach(([x, z, y = 0], i) => S.ot.push({ id: i, t: 'c', mod: i % 13, key: i === 25 ? 'directeur' : i === 9 ? 'medecin' : i === 3 ? 'fille' : null, x, y, z, hx: x, hz: z, hy: y, yaw: R(0, 6), st: 'libre', w: R(2, 14), hp: 60, an: 'idle' }));
    vig.forEach(([x, z], i) => S.ot.push({ id: 26 + i, t: 'v', mod: 13 + i % 2, vieux: i === 1, x, y: 0, z, hx: x, hz: z, hy: 0, yaw: R(0, 6), st: 'libre', w: R(2, 9), hp: 100, an: 'idle', cd: 0 }));
    for (let i = 0; i < 3; i++) S.drills.push({ id: i, st: 'stock', x: -2 + i * 1.1, y: S_, z: 1.2, r: 0, c: -1, h: 0, chk: 0, by: null, mode: 'normal' });
  }
  const say = (who, txt, t = 5) => emit('dit', { who, txt, t }); const info = (txt, cl) => emit('info', { txt, cl });
  const g = (key, v) => { const o = S[key]; S[key] = clamp(o + v, 0, 100); if (Math.abs(v) >= 2) emit('jauge', { k: key, v }); };
  const press = v => g('press', v > 0 ? v * D.press : v);
  const crew = id => S.crew.find(c => c.id === id), okc = () => S.crew.filter(c => c.st === 'ok'), inJob = j => S.crew.filter(c => c.st === 'ok' && c.job === j), eff = c => (SPEC[c.id].includes(c.job) ? 1 : .6) * (c.fat > 60 ? .75 : 1) * (c.moral < 30 ? .7 : 1);
  const moral = (v, id) => { for (const c of S.crew) if (c.st === 'ok' && (!id || c.id === id)) c.moral = clamp(c.moral + v, 0, 100); };
  const dispo = () => S.ot.filter(o => ['sol', 'marche', 'malade'].includes(o.st)).length;
  const ask = (id, x = {}) => { if (S.dlg) { S.q.push([id, x]); return; } const d = DLG[id]; S.dlg = { id, who: x.who || d.who, txt: x.txt || d.txt, o: x.o || d.o, left: d.t, max: d.t, def: d.def, x }; emit('dlg', S.dlg); };
  const once = (n, f) => { if (S.fait[n]) return false; S.fait[n] = Math.max(1, S.t); f && f(); return true; };

  // ───── déplacements
  function walk(a, to, sp, dt, stop = .35) {
    const key = to.x.toFixed(1) + '|' + to.z.toFixed(1) + '|' + (to.y > 2 ? 2 : to.y < -2 ? 0 : 1);
    if (a.dk !== key) { a.dk = key; const p = path(a, to); a.pa = p; a.pi = 1; if (!p) { a.bad = 1; return true; } a.bad = 0; }
    if (!a.pa) return true; let left = sp * dt;
    while (left > 0) {
      if (a.pi >= a.pa.length) { a.pa = null; a.dk2 = key; a.dk = null; return true; }
      const n = a.pa[a.pi], dx = n[0] - a.x, dz = n[1] - a.z, d = Math.hypot(dx, dz); if (d < .02) { a.pi++; continue; }
      if (a.pi === a.pa.length - 1 && d < stop) { a.pa = null; a.dk = null; return true; }
      const m = Math.min(d, left); a.x += dx / d * m; a.z += dz / d * m; left -= m; a.yaw = Math.atan2(dx, dz); if (m >= d - 1e-6) a.pi++;
    }
    const gy = groundY(a.x, a.z, a.y, .8); if (gy > -90) a.y += clamp(gy - a.y, -8 * dt, 8 * dt); a.mv = sp; return false;
  }
  const face = (a, b) => { a.yaw = Math.atan2(b.x - a.x, b.z - a.z); };
  const goto = (a, to, sp, dt, stop = .5) => { if (Math.hypot(a.x - to.x, a.z - to.z) < stop && Math.abs(a.y - to.y) < 1.4) return true; const r = walk(a, to, sp, dt, stop * .8); a.an = sp > 2.6 ? 'run' : 'walk'; return r; };

  // ───── coffres et perceuses
  const addDrill = () => { S.drills.push({ id: S.drills.length, st: 'stock', x: 1.3, y: S_, z: 1.2, r: 0, c: -1, h: 0, chk: 0, by: null, mode: 'normal' }); };
  const busy = i => S.drills.some(d => d.c === i);
  function nextCoffre(from) { let b = -1, bs = 1e9; COFFRES.forEach((c, i) => { if (S.cof[i].s || busy(i)) return; let s = Math.hypot(c.fx - from.x, c.fz - from.z); if (S.prio === 'or') s += c.k === 'o' ? -500 : 0; else if (c.k === 'o') s += 60; if (S.prio === 'std' && c.k !== 's') s += 200; if (s < bs) { bs = s; b = i; } }); return b; }
  function placeDrill(d, i) { d.by = null; if (i === -2) { d.c = -2; d.x = -3.05; d.z = 5; d.r = -Math.PI / 2; } else if (i === -3) { d.c = -3; d.x = 8; d.z = 9.3; d.r = 0; } else { const c = COFFRES[i]; d.c = i; const s = Math.sin(c.r), q = Math.cos(c.r); d.x = c.x + s * 1.02; d.z = c.z + q * 1.02; d.r = c.r + Math.PI; S.cof[i].s = 1; } d.y = S_; d.st = 'run'; d.h = Math.min(d.h, 40); d.chk = 30; emit('pose', d); }
  const need = d => d.c === -2 ? (S.badge ? 180 : 240) : d.c === -3 ? 180 : KIND[COFFRES[d.c].k].t, prog = d => d.c === -2 ? S.porte : d.c === -3 ? S.tunnel : S.cof[d.c]?.p || 0;
  function openCoffre(i) { const c = S.cof[i], q = KIND[COFFRES[i].k]; c.s = 2; c.reste = q.sacs; S.ouverts++; emit('coffre', i); }
  function drills(dt) {
    const loge = inJob('logistique').length > 0; let run = 0;
    for (const d of S.drills) {
      const m = MODES[d.mode];
      if (d.st === 'run') {
        run++; if (S.courant < 1 && run > 2 && d.c !== -2) { d.st = 'coupure'; continue; }
        const p = prog(d) + dt * k * m.v / need(d); d.h += m.h * dt * k * (S.eau ? .7 : 1); if (m.p && S.siege) S.press = clamp(S.press + m.p * dt * k / 60 * D.press, 0, 100);
        if (d.c === -2) S.porte = p; else if (d.c === -3) S.tunnel = p; else S.cof[d.c].p = p;
        if (p >= 1) { d.st = 'fini'; if (d.c === -2) { S.porte = 1; S.gates.coffre = false; setGate('coffre', false); emit('porte'); say('Marteau', 'La porte est ouverte. Mesdames, messieurs… cent quatre millions.', 6); } else if (d.c === -3) { S.tunnel = 1; S.gates.tunnel = false; setGate('tunnel', false); emit('tunnel'); say('Enclume', 'Le mur est tombé. Le tunnel est à nous.'); } else openCoffre(d.c); d.c = -1; continue; }
        if (d.h >= 100) { d.st = 'casse'; d.h = 100; emit('panne', d); say(S.crew[0].st === 'ok' ? 'Marteau' : 'Pixel', 'Foret cassé ! Il faut une pièce.'); continue; }
        if (d.h >= 90 && d.mode !== 'force') { d.st = 'chaud'; continue; }
        d.chk -= dt * k; if (d.chk <= 0) { d.chk = 30; const pr = (d.h < 60 ? .05 : .2) * (loge ? .7 : 1) * (inJob('percer').length ? 1 : 2); if (rnd() < pr) { d.st = 'panne'; emit('panne', d); } }
      } else { d.h = Math.max(0, d.h - 2 * dt * k); if (d.st === 'chaud' && d.h < 45) d.st = 'run'; if (d.st === 'coupure' && (S.courant >= 1 || run < 2)) d.st = 'run'; }
    }
  }
  const repDur = d => (S.pieces > 0 ? 20 : 45) / k; const repair = d => { if (S.pieces > 0) S.pieces--; d.st = 'run'; d.h = Math.min(d.h, 50); d.chk = 30; d.by = null; emit('repare', d); };
  const cool = d => { S.bidons--; d.h = Math.max(0, d.h - 50); if (d.st === 'chaud') d.st = 'run'; emit('eau', d); };
  function work(c, dur, dt, an = 'work') { c.an = an; c.w += dt * eff(c) * k; if (c.w >= dur * k) { c.w = 0; return true; } return false; }

  function jobPercer(c, dt) {
    if (S.act < 3) return goto(c, { x: c.id === 'marteau' ? -1 : 1, y: S_, z: 3 }, S.masque ? 3.4 : 1.4, dt) ? void (c.an = 'idle') : 0;
    let d = S.drills.find(d => d.by === c.id);
    if (!d) {
      const free = S.drills.filter(d => !d.by); const w = free.map(d => { let u = 0; if (d.st === 'panne' || d.st === 'casse') u = 300; else if (d.st === 'fini' || d.st === 'stock') u = S.porte < 1 ? (S.drills.some(q => q.c === -2) ? 0 : 200) : nextCoffre(d) >= 0 ? 250 : 0; else if ((d.st === 'chaud' || (d.st === 'run' && d.h > 72 && (1 - prog(d)) * need(d) * MODES[d.mode].h > 100 - d.h)) && S.bidons > 0) u = 150; return [d, u ? u - dist(c, d) : 0]; }).filter(e => e[1]).sort((a, b) => b[1] - a[1])[0];
      if (w) { d = w[0]; d.by = c.id; c.w = 0; }
    }
    if (!d) { const near = S.drills.filter(d => d.st === 'run').sort((a, b) => dist(a, c) - dist(b, c))[c.id === 'enclume' ? 1 : 0]; if (near && dist(near, c) > 3.4) goto(c, { x: near.x + 1.2 * Math.sin(near.r + 2.3), y: S_, z: near.z + 1.2 * Math.cos(near.r + 2.3) }, 1.8, dt, 1.4); else { c.an = 'idle'; if (near) face(c, near); } return; }
    if (d.st === 'stock' || d.st === 'fini') {
      if (S.porte < 1 && S.drills.some(q => q !== d && q.c === -2)) { d.by = null; return; }
      if (!d.port) { if (goto(c, d, 3.2, dt, 1.4) && work(c, 3 / k, dt)) { d.port = c.id; } return; }
      let i = S.porte < 1 ? -2 : (d.but ?? -1); if (i >= 0 && (S.cof[i].s || busy(i))) i = -1; if (i === -1) { i = nextCoffre(d); d.but = i; } if (i === -1) { d.by = d.port = null; return; }
      const to = i === -2 ? { x: -2.4, y: S_, z: 5 } : { x: COFFRES[i].fx, y: S_, z: COFFRES[i].fz }; const a = goto(c, to, 1.9, dt, .7); d.x = c.x + Math.sin(c.yaw) * .7; d.z = c.z + Math.cos(c.yaw) * .7; d.y = c.y; d.r = c.yaw; c.port = 1;
      if (a && work(c, 6 / k, dt)) { d.port = null; d.but = null; placeDrill(d, i); }
    } else if (d.st === 'panne' || d.st === 'casse') { if (goto(c, d, 3.4, dt, 1.4)) { face(c, d); if (work(c, d.st === 'casse' ? repDur(d) * 1.5 : repDur(d), dt)) repair(d); } }
    else if (S.bidons > 0 && d.h > 50) { if (goto(c, d, 3.2, dt, 1.4)) { face(c, d); if (work(c, 3 / k, dt)) { cool(d); d.by = null; } } } else d.by = null;
  }
  const value = (i) => KIND[COFFRES[i].k].v * S.cof[i].v;
  function jobLog(c, dt) {
    if (S.act < 3) return goto(c, { x: 5, y: S_, z: -6 }, S.masque ? 3.2 : 1.4, dt) ? void (c.an = 'idle') : 0;
    c.cart ||= { s: [], m: 'va', but: null }; const K = c.cart, sp = (S.rails ? 1.5 : 1), full = K.s.length >= 6;
    if (K.m === 'livre' || full) { K.m = 'livre'; if (goto(c, QUAI, 1.35 * sp, dt, 1)) { c.an = 'work'; c.w += dt * k * eff(c); if (c.w > 1.5) { c.w = 0; const v = K.s.pop(); if (v) { S.quai.push(v); emit('sac', v); } if (!K.s.length) { K.m = 'va'; K.but = null; } } } else c.an = 'push'; return; }
    if (K.but != null) { const b = K.but; if (b.c != null ? !S.cof[b.c].reste : !S.sacs.some(s => s.id === b.s)) K.but = null; }
    if (K.but == null) {
      let bs = 1e9, b = null; const res = new Set(S.crew.filter(q => q !== c && q.cart?.but?.c != null).map(q => q.cart.but.c));
      S.sacs.forEach(s => { const d = dist(s, c); if (s.y < -3 && d < bs) { bs = d; b = { s: s.id, x: s.x, z: s.z }; } });
      S.cof.forEach((q, i) => { if (q.s === 2 && q.reste > 0 && !res.has(i)) { const o = COFFRES[i], d = dist({ x: o.fx, y: S_, z: o.fz }, c) - q.reste * 2; if (d < bs) { bs = d; b = { c: i, x: o.fx, z: o.fz }; } } });
      K.but = b; if (!b) { if (K.s.length) K.m = 'livre'; else { goto(c, { x: -5.5, y: S_, z: S.porte >= 1 ? 1 : 3 }, 1.9 * sp, dt); if (S.porte < 1) c.an = 'idle'; } return; }
    }
    const b = K.but; if (goto(c, { x: b.x, y: S_, z: b.z }, 1.9 * sp, dt, .9)) { c.an = 'work'; c.w += dt * k * eff(c); if (c.w > 3) { c.w = 0; if (b.c != null) { if (S.cof[b.c].reste > 0) { S.cof[b.c].reste--; K.s.push(value(b.c)); emit('vide', b.c); } } else { const j = S.sacs.findIndex(s => s.id === b.s); if (j >= 0) K.s.push(S.sacs.splice(j, 1)[0].v); K.but = null; } } } else c.an = 'push';
  }
  function jobOtages(c, dt) {
    if (!S.masque) return patrol(c, dt, [[-4, 5], [4, 5], [10, 11], [-10, 11]]);
    let t = c.but != null ? S.ot[c.but] : null; const bad = o => (o.t === 'v' && !o.att && !['parti', 'mort'].includes(o.st)) || ['panique', 'fuite', 'arme'].includes(o.st);
    if (t && !bad(t)) t = null;
    if (!t) { let bs = 1e9; for (const o of S.ot) if (bad(o) && !S.crew.some(q => q !== c && q.but === o.id)) { const d = dist(o, c) - (o.t === 'v' ? 8 : 0); if (d < bs) { bs = d; t = o; } } c.but = t ? t.id : null; c.w = 0; }
    if (t) { if (goto(c, t, 3.9, dt, t.t === 'v' ? 1.5 : 4)) { face(c, t); if (t.t === 'v') { c.an = 'aim'; t.st = 'sol'; if (work(c, 4 / k, dt, 'aim')) attache(t); } else { c.an = 'aim'; order(t); } } return; }
    if (c.id === 'velours') { S.conf = clamp(S.conf + .7 * dt * k / 60, 0, 100); } if (c.id === 'ferraille') S.peur = clamp(S.peur + dt * k / 60, 0, 100);
    patrol(c, dt, c.id === 'velours' ? [[-9.2, 7.4], [-1.8, 7], [-2, 13.5], [-9, 13.4]] : [[2, 13.6], [8.8, 13.4], [8.8, 7.2], [2, 6.9]]); if (!c.mv) c.an = 'aim';
  }
  function patrol(c, dt, pts) { c.pt ??= 0; const p = pts[c.pt % pts.length]; if ((c.wt || 0) > 0) { c.wt -= dt; c.an = 'idle'; return; } if (goto(c, { x: p[0], y: 0, z: p[1] }, 1.3, dt)) { c.pt++; c.wt = R(3, 8); } }
  function jobGuet(c, dt) { const p = S.siege ? [[-8, 4.6, -2.4], [8, 4.6, -2.4], [0, 4.6, -2.4]] : [[-12.3, 0, 17.5], [12.3, 0, 17.5]]; c.pt ??= 0; if (!S.masque) return patrol(c, dt, [[12, 17], [-12, 17]]); const q = p[c.pt % p.length]; if (goto(c, { x: q[0], y: q[1], z: q[2] }, 2.8, dt)) { c.an = 'aim'; c.yaw = 0; c.wt = (c.wt || 0) + dt; if (c.wt > 25) { c.wt = 0; c.pt++; } } }
  function jobBarr(c, dt) { const t = Object.keys(BARR).find(b => !(S.barr[b] > 0) && !S.crew.some(q => q !== c && q.bb === b)); c.bb = t; if (!t || !S.masque) { goto(c, { x: 10, y: 0, z: 2 }, 2, dt) && (c.an = 'idle'); return; } const b = BARR[t]; if (goto(c, { x: b[0], y: b[1], z: b[2] + (b[2] > 0 ? -.9 : .9) }, 3.2, dt)) if (work(c, 20 / k, dt)) { S.barr[t] = 100; emit('barr', t); info('Accès barricadé : ' + IN[t].n, 'ok'); } }
  function jobTunnel(c, dt) {
    if (S.tunnel >= 1 || S.act < 3) { c.job = 'percer'; return; } let d = S.drills.find(d => d.c === -3); if (d) { if (['panne', 'casse'].includes(d.st)) { if (goto(c, d, 3.4, dt, 1.4) && work(c, repDur(d), dt)) repair(d); } else if (goto(c, { x: 9, y: S_, z: 7.6 }, 2, dt)) c.an = 'idle'; return; }
    d = S.drills.find(d => d.tun === c.id) || S.drills.filter(d => ['stock', 'fini'].includes(d.st) && !d.by).sort((a, b) => dist(a, c) - dist(b, c))[0]; if (!d) { goto(c, { x: 7, y: S_, z: 6 }, 2, dt) && (c.an = 'idle'); return; }
    d.tun = d.by = c.id; if (!d.port) { if (goto(c, d, 3.2, dt, 1.4)) d.port = c.id; return; } const a = goto(c, { x: 8, y: S_, z: 8.2 }, 1.9, dt, .7); d.x = c.x + Math.sin(c.yaw) * .7; d.z = c.z + Math.cos(c.yaw) * .7; d.y = c.y; d.r = c.yaw; if (a && work(c, 6 / k, dt)) { d.port = d.tun = null; placeDrill(d, -3); }
  }
  const JOB = { percer: jobPercer, logistique: jobLog, otages: jobOtages, guet: jobGuet, barricader: jobBarr, tunnel: jobTunnel,
    negocier(c, dt) { if (!S.masque) return patrol(c, dt, [[3, 4], [-3, 4]]); if (goto(c, { x: 10.8, y: 0, z: 1.4 }, 2.4, dt)) c.an = S.siege ? 'phone' : 'idle'; },
    hack(c, dt) { if (!S.masque && !S.poste) return patrol(c, dt, [[12, 13], [12, 9]]); if (S.encre != null && S.cof[S.encre.i]?.s === 3) { const o = COFFRES[S.encre.i]; if (goto(c, { x: o.fx, y: S_, z: o.fz }, 3.6, dt)) if (work(c, 40 / k, dt)) { const i = S.encre.i; S.encre = null; openCoffre(i); say('Pixel', 'Encre neutralisée. Les billets sont propres. Enfin, presque.'); } return; } if (goto(c, { x: 20.6, y: 0, z: 11 }, 2.8, dt)) { c.an = 'table'; c.yaw = Math.PI / 2; if (!S.lignes && S.masque && work(c, 25 / k, dt, 'table')) { S.lignes = true; say('Pixel', 'Lignes coupées, caméras à nous. Personne ne sait rien, pour l’instant.'); } } },
    repos(c, dt) { if (goto(c, { x: 1, y: S_, z: 7.4 }, 1.6, dt, 1.4)) c.an = 'crouch'; } };
  function attache(o) { o.att = true; o.st = 'marche'; emit('attache', o); }
  function order(o) { if (['sol', 'marche', 'parti', 'mort', 'malade'].includes(o.st)) return; if (o.t === 'v' && !o.att) { o.st = 'sol'; o.w = 12; return; } o.st = 'marche'; }

  // ───── otages et vigiles
  function hostage(o, dt) {
    o.mv = 0; if (o.st === 'parti' || o.st === 'mort') return;
    if (o.st === 'libre') {
      o.w -= dt; if (o.w <= 0 && !o.go) { const r = o.t === 'v' ? 9 : 4; o.go = { x: o.hx + R(-r, r), y: o.y, z: o.hz + R(-r, r) }; if (zoneAt(o.go.x, o.y, o.go.z).n !== zoneAt(o.hx, o.hy, o.hz).n) o.go = null; o.w = R(4, 16); }
      if (o.go) { if (goto(o, o.go, 1.15, dt)) { o.go = null; o.an = 'idle'; } } else o.an = 'idle'; return;
    }
    if (o.st === 'panique') { o.w -= dt; o.an = 'panic'; if (o.w <= 0) { if (o.t === 'v') { o.st = 'arme'; o.cd = 2; } else o.st = rnd() < (o.y > 2 ? .5 : .25) ? 'fuite' : 'sol2'; } return; }
    if (o.st === 'sol2') { o.an = 'kneel'; return; }
    if (o.st === 'fuite') { o.an = 'run'; if (S.barr.hall > 0 && o.z > 16 && Math.abs(o.x) < 4) { o.st = 'sol2'; return; } if (goto(o, { x: 0, y: 0, z: 30 }, 3.6, dt, 1)) { o.st = 'parti'; press(S.siege ? 2 : 4); info('Un otage s’est enfui !', 'bad'); if (!S.siege && !S.lignes) alarm(); } return; }
    if (o.st === 'marche') { const s = SPOTS[o.id % 32]; if (goto(o, { x: s[0], y: 0, z: s[1] }, 2.1, dt, .3)) { o.st = 'sol'; o.yaw = R(-.4, .4); } return; }
    if (o.st === 'malade') { o.an = 'lie'; return; }
    if (o.st === 'arme') {
      o.an = 'aim'; const t = targets().filter(t => dist(t, o) < 22 && sees(eye(o), eye(t))).sort((a, b) => dist(a, o) - dist(b, o))[0]; if (!t) { o.w -= dt; if (!S.fait['al' + o.id] && o.w < -14) { S.fait['al' + o.id] = 1; alarm(); press(5); info('Un vigile a donné l’alerte', 'bad'); } return; }
      face(o, t); o.cd -= dt; if (o.cd <= 0) { o.cd = R(1.1, 2.2); emit('tir', { a: o, b: t, q: 'xd' }); if (rnd() < .3 * D.aim) hurt(t, 9 * D.dmg, o); } return;
    }
    if (o.st === 'sol') { o.an = 'kneel'; if (o.t === 'v' && !o.att) { o.w -= dt; if (o.w < 0) { o.st = 'arme'; o.w = 0; o.cd = 1.5; } } }
  }
  const eye = a => ({ x: a.x, y: a.y + (a.an === 'crouch' || a.crouch ? 1.0 : 1.5), z: a.z });
  const targets = () => { const r = S.crew.filter(c => c.st === 'ok'); if (!S.pl.down) r.push(S.pl); return r; };
  function hurt(t, d, by) {
    if (t === S.pl) { const p = S.pl; if (p.down) return; p.regen = 6; const a = Math.min(p.arm, d * .75); p.arm -= a; p.hp -= d - a; emit('aie', { d, by }); if (p.hp <= 0) { p.hp = 0; p.down = 30; if (p.sac) dropBag(p, 0); emit('ko'); say('Radio', 'Le Metteur en scène est à terre ! Que quelqu’un aille le chercher !'); } return; }
    if (S.pol.includes(t)) return hitPolice(t, d, false, by); if (t.st !== 'ok') return; t.hp -= d * .5; t.hit = .4; if (t.hp <= 0) { t.st = 'down'; t.nd++; t.bleed = 60; t.an = 'lie'; for (const q of S.drills) if (q.by === t.id) { q.by = q.port = q.tun = null; if (!['run', 'chaud', 'panne', 'casse', 'coupure'].includes(q.st)) q.st = 'fini'; } if (t.cart) { t.cart.s.forEach((v, i) => S.sacs.push({ id: S.pid++, v, x: t.x + R(-.8, .8), y: t.y, z: t.z + R(-.8, .8) })); t.cart = null; } emit('down', t); say(t.n, 'Je suis touché ! Je tiens, mais pas longtemps !'); moral(-5); }
  }
  function hitPolice(q, d, head, by) {
    if (q.st === 'hors') return; q.hp -= d * (q.t === 'lourd' && !head ? .55 : 1); q.hit = .3; q.see = 3; if (q.hp > 0) return; q.st = 'hors'; q.w = 6; q.an = 'lie';
    if (head && by === S.pl) { S.morts.police++; press(25); g('peur', 15); moral(-10); moral(-8, 'velours'); S.negB = S.t + 240 / k; info('Un policier est mort. La négociation est coupée.', 'bad'); } else { S.blesses++; press(.5); }
  }
  function killHostage(o, byPl) { if (o.st === 'mort') return; o.st = 'mort'; o.an = 'lie'; S.morts.otages++; g('conf', -40); g('peur', 40); press(30); moral(-20); info('Un otage est mort. La fin parfaite n’est plus possible.', 'bad'); if (byPl) say('Velours', 'Qu’est-ce que tu as fait ? On avait dit : personne !', 6); }
  function alarm() { if (S.alarme) return; S.alarme = true; if (!S.siege) S.tSiege = Math.min(S.tSiege || 1e9, S.t + 360 / k); emit('alarme'); }

  // ───── police
  function wave() {
    S.vague++; S.vOn = 90 / k; const calme = S.press < 40, n = calme ? 4 + Math.min(3, S.vague) : [6, 10, 14][Math.min(2, S.vague - 1)]; const ac = S.vague === 1 ? ['hall'] : S.vague === 2 ? ['hall', 'nordA', 'nordB'] : ['hall', 'nordA', 'nordB', 'etageA', 'etageB', 'quai'];
    if (S.faille) { ac.unshift(S.faille); S.barr[S.faille] = 0; S.faille = null; }
    for (let i = 0; i < n; i++) { const a = ac[i % ac.length], e = IN[a]; S.pol.push({ id: S.pid++, t: S.vague >= 2 && i % 4 === 1 ? 'lourd' : 'agent', ac: a, x: e.x + R(-2, 2), y: e.y, z: e.z + R(-1.5, 1.5), yaw: 0, hp: S.vague >= 2 && i % 4 === 1 ? 130 : 90, st: 'attend', w: (i / ac.length | 0) * 3.5 + R(0, 1.5), cd: R(1, 2), but: i % 2 ? 'otages' : 'coffre', see: 0, an: 'idle' }); }
    emit('assaut', S.vague); say('Commissaire Varga', calme && S.vague > 1 ? 'Reconnaissance. Petite équipe. On regarde, on teste.' : S.vague === 1 ? 'Première équipe, vous entrez. Doucement.' : S.vague === 2 ? 'Boucliers devant. On reprend le hall.' : 'Toutes les équipes. Toit, étage, quai. Maintenant.');
  }
  function police(q, dt) {
    q.mv = 0; if (q.hit > 0) q.hit -= dt; if (q.st === 'hors') { q.w -= dt; return; } q.see = Math.max(0, q.see - dt);
    if (q.st === 'attend') { q.w -= dt; if (q.w <= 0) q.st = 'va'; return; }
    if (S.barr[q.ac] > 0 && !q.passe) { const b = BARR[q.ac], e = IN[q.ac], o = { x: b[0] + (q.id % 5 - 2) * .6, y: e.y, z: b[2] + Math.sign(e.z - b[2] || 1) * 1.6 }; if (q.ac.startsWith('etage') || goto(q, o, 3.1, dt, 1.2)) { q.an = 'work'; S.barr[q.ac] -= dt * k * 2.2 / Math.max(1, S.pol.filter(p => p.ac === q.ac && p.st === 'va').length) * 1; if (S.barr[q.ac] <= 0) { S.barr[q.ac] = 0; emit('barrKo', q.ac); info('Barricade détruite : ' + IN[q.ac].n, 'bad'); } } return; }
    q.passe = 1;
    if (q.ac === 'quai' && S.gates.quai) { if (goto(q, { x: 12, y: S_, z: -24 }, 3, dt, 1.4)) { q.w = (q.w || 0) + dt; q.an = 'work'; if (q.w > 25 / k) { S.gates.quai = false; setGate('quai', false); emit('quai'); } } return; }
    if (!S.vOn && !S.final) { q.see = 0; if (goto(q, IN[q.ac], 3.4, dt, 2)) q.st = 'parti'; return; }
    q.tt = (q.tt || 0) - dt; if (q.tt <= 0) { q.tt = .35; let b = null, bs = 27; for (const t of targets()) { const d = dist(t, q); if (d < bs && sees(eye(q), eye(t))) { bs = d; b = t; } } q.tg = b === S.pl ? 'pl' : b ? b.id : null; if (b) q.see = 1.6; }
    const t = q.tg === 'pl' ? S.pl : q.tg ? crew(q.tg) : null;
    if (t && (t === S.pl ? !t.down : t.st === 'ok')) {
      const d = dist(t, q); face(q, t); q.cd -= dt; q.adv = (q.adv || 0) + dt;
      if (q.cd <= 0) { q.cd = q.nb > 0 ? .13 : R(1.3, 2.4); q.nb = q.nb > 0 ? q.nb - 1 : 3; emit('tir', { a: q, b: t, q: 'm4a1' }); let pr = clamp(.42 - d * .012, .06, .4) * D.aim; if (t === S.pl) pr *= (S.pl.mv > 3 ? .6 : 1) * (S.pl.crouch ? .75 : 1); if (rnd() < pr) hurt(t, 8 * D.dmg, q); }
      if (d > 8 && q.adv % 5 > 2.6 && goto(q, t, 2.2, dt, 6)) { } else if (q.adv % 5 <= 2.6 || d <= 8) q.an = 'aim'; else q.an = 'aimwalk'; if (q.mv) { q.an = 'aimwalk'; face(q, t); } return;
    }
    const but = q.but === 'otages' ? { x: q.id % 2 ? -5.4 : 5.2, y: 0, z: 7.2 } : S.porte >= 1 ? { x: -8 - q.id % 5, y: S_, z: 1 } : { x: 3, y: S_, z: 5 };
    if (goto(q, but, 2.9, dt, 1.6)) { q.an = 'aim'; q.lib = (q.lib || 0) + dt * k; if (q.lib > 10 && S.t > (S.libT || 0)) { q.lib = 0; S.libT = S.t + 14 / k; if (q.but === 'otages') { const l = S.ot.filter(o => ['sol', 'sol2'].includes(o.st)).slice(0, 2); if (l.length) { l.forEach(o => { o.st = 'libere'; }); S.stat.liberes += l.length; l.forEach(o => o.st = 'fuite'); info('La police libère des otages !', 'bad'); } } else { const d = S.drills.find(d => d.st === 'run' && dist(d, q) < 14); if (d) { d.st = 'panne'; emit('panne', d); info('La police a coupé une perceuse', 'bad'); } } } } else q.an = 'run';
  }
  function crewFight(c, dt) {
    c.tir -= dt; if (c.tir > 0) return c.eng > 0; c.tir = .3; let b = null, bs = c.job === 'guet' ? 38 : 22; for (const q of S.pol) if (q.st === 'va') { const d = dist(q, c); if (d < bs && sees(eye(c), eye(q))) { bs = d; b = q; } }
    if (!b) for (const o of S.ot) if (o.st === 'arme' && dist(o, c) < 14 && sees(eye(c), eye(o))) { o.st = 'sol'; o.w = 15; emit('cri', c); }
    if (!b) { c.eng = 0; return false; } c.eng = 1; face(c, b); c.tir = R(.28, .5); emit('tir', { a: c, b, q: c.arme }); if (rnd() < (c.job === 'guet' ? .5 : .3) * eff(c)) hitPolice(b, 17, false, c); return bs < 15 || c.job === 'guet';
  }

  // ───── la Troupe
  function crewStep(c, dt) {
    c.mv = 0; c.port = 0; if (c.hit > 0) c.hit -= dt; if (c.st === 'down') { c.an = 'lie'; c.bleed -= dt * (S.dlg ? .3 : 1); if (c.bleed <= 0) { if (c.nd >= 3) { c.st = 'mort'; S.morts.equipe++; moral(-25); info(c.n + ' est mort.', 'bad'); } else { c.st = 'capture'; info(c.n + ' a été capturé.', 'bad'); moral(-12); } emit('perdu', c); } else if (S.pol.some(q => q.st === 'va' && dist(q, c) < 2.4) && !targets().some(t => dist(t, c) < 7)) { c.st = 'capture'; info(c.n + ' a été capturé.', 'bad'); emit('perdu', c); } return; }
    if (c.st !== 'ok') return; c.hp = Math.min(100, c.hp + dt * 1.2); const w = c.job === 'percer' ? 3 : 2; if (S.masque) { if (c.job === 'repos') { c.fat = Math.max(0, c.fat - 10 * dt * k / 60); c.moral = clamp(c.moral + 1.5 * dt * k / 60, 0, 100); } else c.fat = Math.min(100, c.fat + w * .75 * dt * k / 60); }
    if (c.sw > 0) { c.sw -= dt; c.an = 'idle'; return; }
    if (S.pol.length || S.masque) { if (crewFight(c, dt)) { c.an = 'aim'; return; } }
    const dn = S.pl.down ? S.pl : S.crew.find(q => q.st === 'down'); if (dn && c.id !== 'tenor') { const me = okc().filter(q => q.id !== 'tenor' && !q.res || q === c).sort((a, b) => dist(a, dn) - dist(b, dn))[0]; if (me === c) { if (goto(c, dn, 4.4, dt, 1.3)) { if (work(c, 5, dt)) revive(dn); } return; } }
    if (S.aide?.id === c.id) { const o = S.ot[S.aide.o]; if (o && goto(c, o, 3.8, dt, 1.2)) { c.an = 'work'; S.aide.t -= dt * k; if (S.aide.t <= 0) { const f = S.aide.f; S.aide = null; f === 'soin' ? (o.st = 'marche', g('conf', 15), say('Velours', 'Il respire. Il me tient la main. C’est bon.')) : attache(o); } } return; }
    if (S.rappel && S.exit) { const e = EXITS[S.exit], i = S.crew.indexOf(c); goto(c, { x: e.x + (i % 3 - 1) * 1.1, y: e.y, z: e.z + (e.z > 0 ? -1.4 : 1.2) - (i / 3 | 0) * (e.z > 0 ? 1 : -.8) }, 3.9, dt) && (c.an = 'aim'); return; }
    if (c.moral < 30 && once('desob' + c.id, () => { say(c.n, 'J’en peux plus. Fais-le toi-même.'); c.job = 'repos'; })) return;
    JOB[c.job](c, dt);
  }
  function revive(t) { if (t === S.pl) { t.down = 0; t.hp = 60; t.arm = 30; S.stat.reanim++; emit('debout'); } else { t.st = 'ok'; t.hp = 60; t.an = 'idle'; t.w = 0; S.stat.reanim++; } }
  function dropBag(p, thr) { const b = p.sac; p.sac = null; const s = { id: S.pid++, v: b.v, x: p.x, y: p.y, z: p.z }; if (thr) { const dx = Math.sin(thr.yaw), dz = Math.cos(thr.yaw), dd = b.v >= 1.9 ? 1.2 : thr.d; const w = M.rayWalls({ x: p.x, y: p.y + 1.1, z: p.z }, { x: dx, y: 0, z: dz }, dd + .3, false); const d = Math.max(.4, Math.min(dd, w - .35)); s.x += dx * d; s.z += dz * d; s.y = groundY(s.x, s.z, p.y + .5); s.fx = p.x; s.fz = p.z; s.fy = p.y; } landBag(s); emit('jet', s); }
  function landBag(s) { if (Math.abs(s.y - S_) < 1 && s.x > 7.5 && s.x < 17 && s.z > -20.5 && s.z < -11) { S.quai.push(s.v); S.stat.sacsMoi++; emit('sac', s.v); } else S.sacs.push(s); }

  // ───── progression des actes
  function goAct(n) { if (S.act >= n) return; S.act = n; S.tA = S.t; emit('acte', n); }
  function mask(forced) {
    if (S.masque) return; S.masque = true; if (S.act < 2) goAct(2); S.tc = S.t; S.tSiege = S.t + 660 / k; S.tEnd = S.t + 1860 / k; emit('masque', forced);
    for (const o of S.ot) { o.st = 'panique'; o.w = R(2.5, 9) + (o.t === 'v' ? 14 : 0); o.go = null; } for (const c of S.crew) if (c.st === 'ok') { c.dk = null; c.but = null; }
    if (forced || !S.poste) { press(forced ? 25 : 8); if (S.fait.brouil) { S.brouT = S.t + 90 / k; } else alarm(); }
    say('Le Ténor', forced ? 'Le rideau se lève plus tôt que prévu. À terre, tout le monde !' : 'Mesdames, messieurs, ceci est un braquage. Asseyez-vous, tout se passera bien.', 6);
  }
  function siege() { if (S.siege) return; S.siege = true; S.vT = S.t + 100 / k; S.sonne = S.t + 25 / k; S.negT = 0; press(12); emit('siege'); goAct(4); say('Le Balcon', 'Gyrophares. Beaucoup. Ils bouclent tout le quartier.', 6); }
  function goExfil() { goAct(5); S.tFinal = S.t + 540 / k; say('Le Ténor', 'Dernier acte. On remballe. Dis-nous par où on sort.', 6); }

  const FX = {
    rondeBluff() { if (rnd() < .6) say('Un vigile', 'Mmh. Ascenseur en panne, encore… Allez-y, mais faites vite.'); else { S.susp = Math.min(95, S.susp + 45); say('Un vigile', 'Je vais appeler le chef pour vérifier.'); g('press', 3); } },
    rondeIsoler() { const o = S.ot[27]; o.st = 'sol'; o.att = true; o.pris = 1; S.susp = Math.max(0, S.susp - 10); say('Ferraille', 'Il dort dans le placard. Il ronfle, même.'); }, rondeFrapper() { const o = S.ot[27]; o.st = 'sol'; o.att = true; g('peur', 15); moral(-8, 'velours'); S.susp = Math.min(95, S.susp + 25); },
    portEcm() { S.ecm = Math.max(0, S.ecm - 1); emit('ecm'); }, portPieces() { S.pieces = Math.max(0, S.pieces - 4); },
    malSoin() { const o = S.ot[S.mal]; S.aide = { id: crew('velours').st === 'ok' ? 'velours' : okc()[0]?.id, o: o.id, t: 60, f: 'soin' }; }, malLibre() { const o = S.ot[S.mal]; o.st = 'parti'; press(-10); moral(3); g('conf', 5); }, malRien() { const o = S.ot[S.mal]; moral(-6, 'velours'); if (rnd() < .4) { killHostage(o); } else { o.st = 'marche'; g('conf', -8); } },
    dirFouille() { g('conf', -10); S.phones = true; }, dirPublic() { press(-5); if (!S.siege) S.tSiege -= 60 / k; say('Le Ténor', 'Bonsoir à tous. Personne ne sera blessé. L’argent est assuré, vos vies non.', 6); },
    curGroupe() { press(5); S.courant = 1; emit('courant', 1); }, curBatt() { S.courant = .5; S.curT = S.t + 180 / k; emit('courant', .5); },
    encPixel() { }, encOuvre() { const i = S.encre.i; S.cof[i].v = .5; S.encre = null; openCoffre(i); emit('encre', i); },
    orOui() { moral(8, 'enclume'); S.prio = 'or'; }, orNon() { moral(-12, 'enclume'); if (rnd() < .5) S.desobOr = S.t + 90 / k; },
    ultOui() { free(5); press(-18); moral(-3); }, ultNego() { if (rnd() < .5 - S.promKo * .25 + (inJob('negocier').length ? .1 : -.2)) { free(3); press(-14); say('Commissaire Varga', 'Trois. Et vous me rappelez.'); } else { press(12); say('Commissaire Varga', 'J’ai dit cinq.'); } }, ultNon() { press(15); },
    medDem() { g('peur', 5); say('Ferraille', 'Joli stéthoscope. Assieds-toi avec les autres, docteur.'); }, medRien() { if (rnd() < .75) { const a = ['nordA', 'nordB', 'hall']; S.faille = a[rnd() * 3 | 0]; } else g('conf', 5); },
    eauPompe() { S.eauT = S.t + 120 / k; }, eauLaisse() { const n = Math.floor((S.quai.length + S.ch.length) * .3); for (let i = 0; i < n; i++) (S.quai.length ? S.quai : S.ch).pop(); S.perdus += n; },
    coinSauve() { S.coin.t = 90; }, coinPart() { const c = crew(S.coin.id); if (c) c.st = 'capture'; S.coin = null; S.abandon = true; moral(-40); },
    finRend() { end('echec', 'La Troupe s’est rendue.'); }, finRefus() { if (S.morts.otages + S.morts.police >= 2) end('carnage', 'Assaut général après une reddition refusée.'); else end('echec', 'Le hall est repris en quarante secondes. Personne n’a tiré le premier.'); },
    barPaye() { const n = Math.ceil(S.ch.length * .2); S.ch.sort((a, b) => a - b); S.ch.splice(0, n); S.pot = true; finish(); }, barForce() { if (rnd() < .5) finish(); else { S.ch.splice(0, Math.ceil(S.ch.length * .3)); const c = okc()[rnd() * okc().length | 0]; if (c) { c.st = 'capture'; S.abandon = true; } finish(); } },
    promTenir() { free(3); S.promOk++; press(-6); moral(6, 'tenor'); say('Commissaire Varga', 'Vous avez une parole. C’est rare, dans votre métier.'); }, promRompre() { S.promKo++; press(12); moral(-15, 'tenor'); say('Le Ténor', 'C’est ma voix qu’ils entendent. Pas la tienne.'); },
    telOtages() { const ok = rnd() < .8 - S.promKo * .25; free(2); g('conf', 8); g('peur', -5); press(-8); if (ok) delay(); else say('Commissaire Varga', 'Merci pour eux. Mais l’heure ne change pas.'); }, telPreuve() { if (rnd() < .6 - S.promKo * .25 + (S.conf > 50 ? .15 : 0)) { press(-4); delay(inJob('negocier').length && inJob('otages').length ? 30 : 0); } else { press(3); say('Commissaire Varga', 'Une voix qui tremble, ça ne prouve rien.'); } },
    telPromesse() { if (rnd() < .9 - S.promKo * .25) { delay(); S.prom.push(S.t + 270 / k); info('Promesse faite : 3 otages dans 4 min 30', 'warn'); } else say('Commissaire Varga', 'Vos promesses, je les ai déjà entendues.'); }, telMentir() { press(-5); if (rnd() < (inJob('guet').length ? .25 : .35)) S.mens = S.t + 45 / k; }, telHelico() { S.helico = true; press(6); say('Commissaire Varga', 'Un hélicoptère. Rien que ça. Vingt-cinq sacs, pas un de plus, et vous dégagez.'); }, telRien() { press(2); },
  };
  function delay(x = 0) { if (S.delais >= 3) { say('Commissaire Varga', 'Plus de délai. Mais je note l’effort.'); return; } S.delais++; const v = (120 + x) / k; S.tEnd += v; if (S.tFinal) S.tFinal += v; S.vT += 60 / k; info('+2 minutes gagnées (' + S.delais + ' / 3)', 'ok'); }
  function free(n) { const l = S.ot.filter(o => ['sol', 'marche', 'sol2'].includes(o.st) && !o.key).concat(S.ot.filter(o => o.key && o.st === 'sol')).slice(0, n); l.forEach(o => o.st = 'parti'); S.stat.liberes += l.length; emit('libere', l.length); }
  function choose(i) { const d = S.dlg; if (!d) return; S.dlg = null; const o = d.o[i]; emit('dlg', null); if (o) FX[o[2]](d.x); if (S.q.length && !S.dlg) { const [id, x] = S.q.shift(); ask(id, x); } }
  function phone() {
    if (!S.siege || S.dlg || S.final) return false; if (S.t < S.negB) { info('Varga ne répond plus pour l’instant', 'bad'); return false; } if (!inJob('negocier').length && dist(S.pl, { x: 0, y: 0, z: 11.6 }) > 5) { info('Personne ne négocie : va au téléphone de la fontaine, dans le hall', 'warn'); return false; } if (S.t < S.negT) { info('Laisse passer un peu de temps avant de rappeler', 'warn'); return false; }
    S.negT = S.t + 150 / k; S.sonne = S.t + R(200, 260) / k; S.sonneOn = 0; const o = []; if (dispo() >= 4) o.push(['Libérer 2 otages', 'Pression −8, souvent 2 min', 'telOtages']); if (S.delais < 3 && dispo() > 0) o.push(['Donner une preuve de vie', '60 %, peut gagner 2 min', 'telPreuve']); if (S.delais < 3 && dispo() >= 3) o.push(['Promettre 3 otages', '2 min tout de suite, promesse à tenir', 'telPromesse']); if (S.promOk >= 2 && S.press < 60 && !S.helico) o.unshift(['Exiger un hélicoptère', 'Ouvre une sortie, 25 sacs', 'telHelico']); o.push(['Mentir', 'Pression −5, ou +20 si découvert', 'telMentir']);
    ask('tel', { txt: VARGA[Math.min(S.nAppels++, VARGA.length - 1)], o: o.slice(0, 4) }); return true;
  }
  function end(f, why) { if (S.fin) return; S.fin = { f, why, m: ['echec', 'carnage'].includes(f) ? 0 : S.ch.reduce((a, b) => a + b, 0), libres: ['echec', 'carnage'].includes(f) ? 0 : 1 + okc().length, t: S.t }; emit('fin', S.fin); }
  function finish() { const m = S.ch.reduce((a, b) => a + b, 0), cap = S.crew.filter(c => c.st === 'capture').length, dead = S.morts.otages + S.morts.police + S.morts.equipe; if (m < 5) return end('echec', 'Moins de 5 millions dehors : la Troupe est retrouvée en trois jours.'); if (m >= 85 && !dead && cap <= 1) return end('jackpot', 'Le plan a tenu.'); if (m >= 85) return end('sali', dead ? 'Tout l’argent, mais du sang.' : 'Tout l’argent, mais trop d’absents.'); if (S.pot) return end('potdevin', 'Un barrage acheté au prix fort.'); if (S.abandon || cap) return end('desnotres', 'La Troupe a laissé quelqu’un derrière elle.'); end('compromis', 'Une partie du butin est restée dans la banque.'); }
  const exitOk = e => e === 'tunnel' ? (S.tunnel >= 1 ? '' : 'Mur pas encore percé') : e === 'fourgons' ? (okc().length >= 2 ? '' : 'Il faut 2 équipiers valides') : e === 'otages' ? (S.conf >= 60 && dispo() >= 8 ? '' : 'Confiance 60 et 8 otages') : S.helico ? '' : 'Pas d’hélicoptère négocié';
  function setExit(e) { if (exitOk(e)) return false; if (S.exit && S.exit !== e) { S.quai.push(...S.ch); S.ch = []; } if (S.act < 5) goExfil(); S.exit = e; S.chT = 0; if (e === 'fourgons') { S.quai.sort((a, b) => b - a); S.ch = S.quai.splice(0, 50); } emit('sortie', e); if (e === 'tunnel' && !S.fait.eau) S.fait.eau = -1; return true; }

  // ───── une image
  function step(dt) {
    if (S.fin) { S.tFin += dt; return; } if (S.dlg) { S.dlg.left -= dt; if (S.dlg.left <= 0) { choose(S.dlg.def); return; } dt *= .1; }
    S.t += dt; const m = dt * k / 60, p = S.pl;
    if (p.down) { p.down -= dt; if (p.down <= 0) return end(S.press >= 100 && S.morts.otages + S.morts.police >= 2 ? 'carnage' : 'echec', 'Le Metteur en scène a été pris. Sans lui, la Troupe se rend.'); } else { p.regen -= dt; if (p.regen <= 0) { p.arm = Math.min(100, p.arm + 14 * dt); if (p.hp < 50) p.hp = Math.min(50, p.hp + 3 * dt); } }
    if (S.act === 1) stealth(dt);
    if (S.brouT && S.t > S.brouT) { S.brouT = 0; if (!S.lignes) alarm(); }
    if (S.masque && !S.siege && S.t > S.tSiege) siege();
    if (S.act === 2) { const loose = S.ot.filter(o => ['panique', 'fuite', 'arme', 'sol2'].includes(o.st) || (o.t === 'v' && !o.att && !['parti', 'mort'].includes(o.st))).length; if ((loose === 0 && S.lignes) || S.t - S.tA > 300 / k) { goAct(3); say('Marteau', 'La lance thermique est en place. On attaque la porte blindée.'); } }
    if (S.masque) {
      const a = S.t - S.tc; if (a > 70 / k) once('malaise', () => { const o = S.ot[27]; if (!['parti', 'mort'].includes(o.st)) { S.mal = 27; o.st = 'malade'; ask('malaise'); } }); if (a > 170 / k && !S.phones) once('direct', () => ask('direct'));
      S.peur += (50 - S.peur) * m * .06; if (S.siege) S.press = clamp(S.press + m * D.press * (inJob('negocier').length ? 1.5 : 3.2), 0, 100); S.reb -= dt * k; if (S.reb <= 0) { S.reb = 120; rebellion(); }
      if (S.conf < 15 && rnd() < m * .4) { const d = S.drills.find(d => d.st === 'run'); if (d) { d.st = 'panne'; info('Sabotage : un otage a débranché une perceuse', 'bad'); emit('panne', d); } }
    }
    drills(dt);
    if (S.act >= 3) {
      if (S.ouverts >= 8) once('encre', () => { const d = S.drills.find(d => d.c >= 0 && S.cof[d.c].p < .8); if (d) { S.encre = { i: d.c, w: 1 }; } else delete S.fait.encre; });
      if (S.encre?.w && S.cof[S.encre.i].p > .82) { const i = S.encre.i; S.encre.w = 0; const d = S.drills.find(d => d.c === i); if (d) { d.st = 'fini'; d.c = -1; } S.cof[i].s = 3; ask('encre'); } if (S.ouverts >= 14 && S.prio !== 'or' && !S.cof.some((c, i) => COFFRES[i].k === 'o' && c.s)) once('or', () => ask('or')); if (S.desobOr && S.t > S.desobOr) { S.desobOr = 0; S.prio = 'or'; say('Enclume', 'Désolé. Moi je vais à l’or.'); }
    }
    if (S.siege) {
      const a = S.t - (S.fait.sg ||= S.t); if (a > 330 / k) once('courant', () => ask('courant')); if (a > 520 / k) once('ultim', () => ask('ultimatum')); if (a > 760 / k) once('medecin', () => ask('medecin')); if (S.curT && S.t > S.curT) { S.curT = 0; S.courant = 1; emit('courant', 1); }
      if (S.vOn > 0) { S.vOn -= dt; if (S.vOn <= 0 && !S.final) { S.vOn = 0; S.vT = S.t + 150 / k; emit('repit'); press(-5); info('Ils se replient. Répit de ' + Math.round(150 / k) + ' s', 'ok'); } } else if (S.t > S.vT) { wave(); } else if (inJob('guet').length && inJob('hack').length && S.vT - S.t < 45 / k && S.wa !== S.vague) { S.wa = S.vague; say('Le Balcon', 'Ils se mettent en place. Assaut dans ' + Math.round(45 / k) + ' secondes.'); emit('alerte'); }
      if (!S.sonneOn && S.t > S.sonne && S.t > S.negB) { S.sonneOn = S.t + 45; emit('sonne'); } if (S.sonneOn && S.t > S.sonneOn) { S.sonneOn = 0; S.sonne = S.t + 180 / k; press(3); info('Tu n’as pas répondu à Varga : Pression +3', 'bad'); }
      if (S.prom.length && S.t > S.prom[0] && !S.dlg) { S.prom.shift(); ask('tel', { txt: 'L’heure de votre promesse, c’est maintenant. Trois otages.', o: [['Tenir la promesse', '3 otages libérés, Varga vous croit', 'promTenir'], ['Rompre la promesse', 'Pression +12, Le Ténor furieux', 'promRompre']] }); } if (S.mens && S.t > S.mens) { S.mens = 0; press(20); info('Le mensonge est découvert : Pression +20', 'bad'); }
      snipers(dt); if (S.t > S.tEnd) goExfil();
      if (S.press >= 100) once('final', () => { S.final = true; S.q = []; S.dlg = null; ask('fin'); });
    }
    if (S.act === 5) {
      if (S.t > S.tFinal - 60 / k) once('derniere', () => { info('Dernière minute avant l’assaut final !', 'bad'); emit('alerte'); }); if (S.t > S.tFinal) return end(S.morts.otages + S.morts.police >= 2 ? 'carnage' : 'echec', 'Trop tard : toutes les sorties sont bloquées.');
      if (S.exit) { const e = EXITS[S.exit]; if (S.fait.eau === -1 && S.ch.length > 6) { S.fait.eau = 1; ask('eau'); } if (e.rate && S.t > (S.eauT || 0)) { S.chT += dt * k * Math.max(1, okc().length) / 6; while (S.chT > e.rate && S.quai.length && S.ch.length < e.cap) { S.chT -= e.rate; let b = 0; S.quai.forEach((v, i) => { if (v > S.quai[b]) b = i; }); S.ch.push(S.quai.splice(b, 1)[0]); emit('charge'); } S.chT = Math.min(S.chT, e.rate); } else if (S.exit === 'fourgons') while (S.quai.length && S.ch.length < 50) S.ch.push(S.quai.pop()); }
      if (S.t - S.tA > 100 / k) once('coince', () => { const c = okc().find(c => c.id === 'pixel') || okc()[0]; if (c && okc().length > 2) { S.coin = { id: c.id, t: 0 }; ask('coince'); } }); if (S.coin?.t > 0) { S.coin.t -= dt * k; if (S.coin.t <= 0) { S.coin = null; say('Pixel', 'Merci. Je vous revaudrai ça. Allez, on sort !'); moral(6); } }
    }
    for (const c of S.crew) if (!(S.coin?.id === c.id)) crewStep(c, dt); else { c.an = 'work'; c.mv = 0; }
    for (const o of S.ot) hostage(o, dt); for (const q of S.pol) police(q, dt); if (S.pol.length) S.pol = S.pol.filter(q => q.st !== 'parti' && !(q.st === 'hors' && q.w <= 0));
    for (const o of S.ot) if (!S.phones && S.t > (S.fait.direct || 1e9) + 60) S.phones = true;
  }
  function rebellion() { const n = S.ot.filter(o => o.t === 'v' && !o.att && ['sol', 'marche'].includes(o.st)).length; let r = .3 - S.conf / 400 + .1 * n + (S.peur < 25 || S.peur > 85 ? .2 : 0); if (!inJob('otages').length) r += .25; const l = S.ot.filter(o => o.st === 'sol' && !o.att); if (l.length && rnd() < Math.max(0, r)) { const q = 1 + (rnd() * 3 | 0); for (let i = 0; i < q; i++) { const o = l.splice(rnd() * l.length | 0, 1)[0]; if (o) o.st = 'fuite'; } emit('reb'); info('Des otages tentent de fuir ! Crie-leur de se coucher (F)', 'bad'); } }
  function snipers(dt) { if (S.press < 70 || S.occulte) { S.sniper = 0; return; } const p = S.pl, e = { x: p.x > 0 ? -9 : 9, y: 7.5, z: 47 }; if (!p.down && p.z > -1 && p.y > -1 && p.y < 3 && sees(e, eye(p))) { S.sniper += dt; if (S.sniper > 2.4) { S.sniper = -2; emit('tir', { a: e, b: p, q: 'sniper' }); if ((p.mv || 0) < 3.4 || rnd() < .35) hurt(p, 48 * D.dmg, e); } } else S.sniper = Math.max(0, S.sniper - dt); }
  function stealth(dt) {
    const p = S.pl, z = zoneAt(p.x, p.y, p.z), ok = ['Hall', 'Salon privé', 'Escalier d’honneur', 'Parvis'].includes(z.n) && !p.arme; let see = 0;
    for (const o of S.ot) if (o.st === 'libre') { const d = dist(o, p); if (d > (o.t === 'v' ? 13 : 7)) continue; const a = Math.atan2(p.x - o.x, p.z - o.z), da = Math.abs(((a - o.yaw + Math.PI * 3) % (Math.PI * 2)) - Math.PI); if (da < 1 && sees(eye(o), eye(p))) see += (o.t === 'v' ? 1 : .45) * (1.4 - d / 13) * (p.crouch ? .6 : 1); }
    S.vu = ok ? 0 : see; if (!ok && see > 0) S.susp += see * dt * 17 * D.aim; else S.susp = Math.max(0, S.susp - dt * 5); if (p.arme && see) S.susp += dt * 60; if (S.susp >= 100) { S.susp = 100; info('Repéré ! L’entrée est ratée.', 'bad'); mask(true); return; }
    if (S.t > 75 / k) once('ronde', () => ask('ronde')); if (S.t > 160 / k) once('portique', () => ask('portique')); if (S.t > 300 / k) { info('Trop long : un vigile a donné l’alerte.', 'bad'); mask(true); }
    S.crew.forEach(c => { if (c.moral < 0) c.moral = 0; });
  }

  // ───── ce que le joueur peut faire, là où il est
  function actions() {
    const p = S.pl, r = []; if (p.down || S.fin) return r; const at = (id, q, txt, dur, reach = 2.3) => { const d = Math.hypot(q[0] - p.x, q[2] - p.z); if (Math.abs(q[1] - p.y) < 1.8 && d < reach) r.push({ id, txt, dur: dur / (dur > 5 ? k : 1), x: q[0], y: q[1] + 1, z: q[2], d }); }; const P = POINTS;
    if (!S.badge && S.porte < 1) at('badge', P.badge, 'Voler le badge du directeur', 5); if (!S.poste) at('poste', P.poste, 'Prendre le poste de sécurité', 6); if (S.act === 1 && !S.fait.brouil && S.ecm > 0) at('brouil', P.elec, 'Poser le brouilleur sur l’alarme', 5); if (S.drills.length < 4) at('volet', P.volet, 'Faire entrer la 4e perceuse par le quai', 7);
    if (S.masque && !S.eau) at('eau', P.eau, 'Brancher l’eau du circuit incendie (chaleur −30 %)', 10); if (S.masque && !S.rails) at('rails', P.rails, 'Poser les rails du chariot (+50 % de vitesse)', 12, 2.6); if (S.masque && !S.occulte) at('occulte', P.occulte, 'Occulter la façade (plus de snipers)', 12, 3); if (S.masque && !S.lignes) at('lignes', P.poste, 'Couper les lignes', 6); if (S.siege) at('tel', P.tel, 'Appeler la commissaire', .4);
    for (const b in BARR) if (S.masque && !(S.barr[b] > 0)) at('barr:' + b, BARR[b], 'Barricader ' + IN[b].n, 20, 2.6);
    if (S.act >= 3 && S.porte < 1 && !S.drills.some(d => d.c === -2) && S.drills.some(d => d.st === 'stock' && !d.by)) at('pose:-2', P.porteC, 'Installer la lance thermique sur la porte', 6); if (S.act >= 3 && S.tunnel < 1 && !S.drills.some(d => d.c === -3) && S.drills.some(d => ['stock', 'fini'].includes(d.st) && !d.by)) at('pose:-3', P.tunnelMur, 'Percer le mur du tunnel', 8);
    for (const d of S.drills) { const q = [d.x, d.y, d.z]; if (d.st === 'panne' || d.st === 'casse') at('rep:' + d.id, q, (d.st === 'casse' ? 'Changer le foret' : 'Réparer la perceuse') + (S.pieces ? ' (1 pièce)' : ' (sans pièce)'), repDur(d) * (d.st === 'casse' ? 1.5 : 1) * .8, 2.4); else if (['run', 'chaud'].includes(d.st)) { if (d.h > 45 && S.bidons) at('cool:' + d.id, q, 'Refroidir (' + S.bidons + ' bidons)', 2.5, 2.4); at('mode:' + d.id, q, 'Régime : ' + MODES[d.mode].n + ' → ' + MODES[d.mode === 'doux' ? 'normal' : d.mode === 'normal' ? 'force' : 'doux'].n, .3, 2.2); } }
    if (S.porte >= 1 && p.y < -3) COFFRES.forEach((c, i) => { const q = S.cof[i]; if (Math.abs(c.fx - p.x) > 2.4 || Math.abs(c.fz - p.z) > 2.4) return; if (q.s === 2 && q.reste && !p.sac) at('sac:' + i, [c.fx, S_, c.fz], 'Prendre un sac (' + (value(i) >= 1.9 ? 'or, ' : '') + value(i).toLocaleString('fr') + ' M€)', 1.6, 1.9); else if (!q.s && !busy(i) && S.drills.some(d => ['stock', 'fini'].includes(d.st) && !d.by)) at('pose:' + i, [c.fx, S_, c.fz], 'Installer une perceuse : ' + KIND[c.k].n.toLowerCase(), 6, 1.5); });
    if (!p.sac) for (const s of S.sacs) at('ram:' + s.id, [s.x, s.y, s.z], 'Ramasser le sac', .6, 1.9);
    if (S.masque) for (const o of S.ot) { if (['parti', 'mort'].includes(o.st)) continue; if (o.t === 'v' && !o.att) at('att:' + o.id, [o.x, o.y, o.z], 'Désarmer et attacher le vigile', 2.5, 2.1); else if (o.st === 'sol' && !(S.soinT > S.t)) at('soin', [o.x, o.y, o.z], 'Donner de l’eau aux otages (Confiance +10)', 5, 1.7); }
    for (const c of S.crew) if (c.st === 'down') at('rea:' + c.id, [c.x, c.y, c.z], 'Relever ' + c.n, 4, 2.2);
    if (S.act === 5 && S.exit) { const e = EXITS[S.exit]; at('partir', [e.x, e.y, e.z], 'PARTIR avec ' + S.ch.length + ' sacs', 3, 4); } if (S.act === 5 && !S.videos) at('videos', P.videos, 'Effacer les vidéos (Pression −10)', 8);
    return r.sort((a, b) => a.d - b.d);
  }
  function act(id) {
    const [a, b] = id.split(':'), p = S.pl; emit('fait', a);
    if (a === 'badge') { S.badge = true; info('Badge du directeur : porte blindée −60 s', 'ok'); } if (a === 'poste') { S.poste = true; S.susp = Math.max(0, S.susp - 40); info('Poste de sécurité pris : les caméras ne vous voient plus', 'ok'); const o = S.ot[29]; if (!o.att) { o.att = true; o.st = S.masque ? 'marche' : 'sol'; } } if (a === 'brouil') { S.ecm--; S.fait.brouil = 1; emit('ecm'); info('Brouilleur posé : l’alarme attendra', 'ok'); } if (a === 'volet') { addDrill(); info('4e perceuse à l’intérieur', 'ok'); }
    if (a === 'eau') { S.eau = true; info('Circuit incendie branché : chaleur −30 %', 'ok'); } if (a === 'rails') { S.rails = true; info('Rails posés : chariot plus rapide', 'ok'); } if (a === 'occulte') { S.occulte = true; emit('occulte'); info('Façade occultée : les snipers ne voient plus rien', 'ok'); } if (a === 'lignes') { S.lignes = true; info('Lignes coupées', 'ok'); } if (a === 'tel') phone(); if (a === 'barr') { S.barr[b] = 100; emit('barr', b); }
    if (a === 'pose') { const d = S.drills.filter(d => ['stock', 'fini'].includes(d.st) && !d.by).sort((x, y) => dist(x, p) - dist(y, p))[0]; if (d) placeDrill(d, +b); } if (a === 'rep') repair(S.drills[b]); if (a === 'cool' && S.bidons) cool(S.drills[b]); if (a === 'mode') { const d = S.drills[b]; d.mode = d.mode === 'doux' ? 'normal' : d.mode === 'normal' ? 'force' : 'doux'; }
    if (a === 'sac' && S.cof[b].reste > 0) { S.cof[b].reste--; p.sac = { v: value(+b) }; emit('vide', +b); } if (a === 'ram') { const i = S.sacs.findIndex(s => s.id === +b); if (i >= 0) p.sac = { v: S.sacs.splice(i, 1)[0].v }; }
    if (a === 'att') attache(S.ot[b]); if (a === 'soin') { S.soinT = S.t + 110 / k; g('conf', 10); g('peur', -10); moral(3); } if (a === 'rea') { const c = crew(b); if (c.st === 'down') revive(c); } if (a === 'videos') { S.videos = true; press(-10); }
    if (a === 'partir') { const e = EXITS[S.exit]; for (const c of S.crew) if (c.st === 'down' || (c.st === 'ok' && dist(c, e) > 34 && !S.rappel)) { c.st = 'capture'; S.abandon = true; } if (S.coin) { crew(S.coin.id).st = 'capture'; S.abandon = true; } if (S.exit === 'fourgons' && S.press > 55) ask('tel', { who: 'Le Machiniste', txt: 'Barrage au bout de la rue. Le capitaine veut parler… argent.', o: [['Payer', '20 % du butin', 'barPaye'], ['Forcer le passage', '50 % : tout, ou un équipier et des sacs perdus', 'barForce']] }); else if (S.exit === 'helico' && S.press > 60) { S.ch.splice(0, 8); finish(); } else finish(); }
  }
  const setJob = (id, j) => { const c = crew(id); if (!c || c.st !== 'ok' || c.job === j) return; for (const d of S.drills) if (d.by === id) { if (d.port) d.st = 'fini'; d.by = d.port = d.tun = null; } if (c.cart?.s.length) c.cart.s.forEach((v, i) => S.sacs.push({ id: S.pid++, v, x: c.x + i * .3 - .8, y: c.y, z: c.z + .6 })); c.cart = null; c.job = j; c.sw = 4; c.w = 0; c.pt = 0; c.but = null; c.dk = null; emit('ordre', { c: c.n, j }); };
  function shout() { const p = S.pl; let n = 0; if (!S.masque || p.down) return 0; for (const o of S.ot) if (['panique', 'fuite', 'sol2', 'arme'].includes(o.st) && dist(o, p) < 13 && sees(eye(p), eye(o))) { if (o.t === 'v') { o.st = 'sol'; o.w = 14; } else o.st = 'marche'; n++; } if (n) S.peur = clamp(S.peur + 1, 0, 100); return n; }
  // tir du joueur : o origine, d direction, renvoie ce qui est touché
  function shoot(o, d, dmg, far = 70) {
    const max = M.rayWalls(o, d, far, true); let best = max, hit = null; const test = (a, t, h) => { for (const [cy, r, hd] of h) { const x = a.x - o.x, y = a.y + cy - o.y, z = a.z - o.z, b = x * d.x + y * d.y + z * d.z; if (b < 0 || b > best) continue; const q = x * x + y * y + z * z - b * b; if (q < r * r) { best = b; hit = { a, t, hd }; } } };
    const H = [[1.62, .15, 1], [1.25, .27, 0], [.85, .25, 0], [.4, .2, 0]], L = [[1.05, .16, 1], [.65, .3, 0], [.25, .3, 0]]; for (const q of S.pol) if (q.st === 'va' || q.st === 'attend') test(q, 'p', H); for (const q of S.ot) if (!['parti', 'mort'].includes(q.st)) test(q, 'o', ['sol', 'sol2', 'malade'].includes(q.st) ? L : H);
    if (hit) { if (hit.t === 'p') { if (hit.a.st === 'attend') hit.a.st = 'va'; hitPolice(hit.a, hit.hd ? dmg * 3 : dmg, hit.hd, S.pl); } else { const q = hit.a; if (q.st === 'arme' && !hit.hd) { q.hp -= dmg; if (q.hp < 40) { q.st = 'sol'; q.w = 60; g('peur', 5); g('conf', -6); } } else { q.hp -= dmg * (hit.hd ? 3 : 1); if (q.hp <= 0) killHostage(q, true); } } } return { t: best, hit };
  }
  let calme = 0; function noise() { S.stat.tirs++; if (S.act === 1) { mask(true); return; } if (S.t - calme > 8 && S.t > 1 && !S.pol.length) { calme = S.t; g('peur', 8); g('conf', -3); press(2); } for (const o of S.ot) if (o.st === 'fuite' && dist(o, S.pl) < 18) o.st = 'marche'; }
  function goals() {
    const r = [], a = (t, ok, sec) => r.push({ t, ok: !!ok, sec }), tenus = S.ot.filter(o => o.st === 'sol').length, vg = S.ot.filter(o => o.t === 'v' && (o.att || ['parti', 'mort'].includes(o.st))).length;
    if (S.act === 1) { a('Prendre le poste de sécurité (est du hall)', S.poste); a('Mettre les masques (H) quand tout est prêt', 0); a('Badge du directeur, à l’étage', S.badge, 1); a('Brouilleur dans le local technique', S.fait.brouil, 1); a('4e perceuse par le quai, au sous-sol', S.drills.length > 3, 1); }
    if (S.act === 2) { a('Regrouper les otages : ' + tenus + ' / ' + S.ot.filter(o => !['parti', 'mort'].includes(o.st)).length + ' (F pour crier)', 0); a('Attacher les vigiles : ' + vg + ' / 6', vg >= 6); a('Couper les lignes (poste de sécurité)', S.lignes); a('Occulter la façade', S.occulte, 1); }
    if (S.act === 3 || S.act === 4) { if (S.porte < 1) a('Porte blindée : ' + Math.floor(S.porte * 100) + ' %', 0); else { a('Coffres ouverts : ' + S.ouverts + ' / 60', S.ouverts >= 60); a('Sacs au quai : ' + S.quai.length + ' (' + sum(S.quai) + ' M€)', 0); } if (S.act === 4) a(S.vOn ? 'REPOUSSER L’ASSAUT' : 'Tenir : négocie avec Varga (T)', 0); a('Eau du circuit incendie (local technique)', S.eau, 1); a('Rails du chariot (couloir du quai)', S.rails, 1); a('Ouvrir le tunnel (ordre dans le plan)', S.tunnel >= 1, 1); if (S.act === 4) a('Barricades : ' + Object.values(S.barr).filter(v => v > 0).length + ' / 6', 0, 1); }
    if (S.act === 5) { a(S.exit ? 'Chargement : ' + S.ch.length + ' / ' + EXITS[S.exit].cap + ' sacs (' + sum(S.ch) + ' M€)' : 'Choisir la sortie dans le plan (Tab)', S.exit && (!S.quai.length || S.ch.length >= EXITS[S.exit].cap)); if (S.exit) { a('Rappeler la Troupe (Tab)', S.rappel); a('Rejoindre : ' + EXITS[S.exit].n, 0); } a('Effacer les vidéos (poste de sécurité)', S.videos, 1); }
    return r;
  }
  const sum = a => Math.round(a.reduce((x, y) => x + y, 0) * 10) / 10;
  return { S, k, step, choose, actions, act, setJob, setExit, exitOk, mask, phone, shout, shoot, noise, goals, dropBag, goExfil, sum, dispo, eye, crew, need, prog, inJob, rappel() { S.rappel = true; emit('rappel'); }, allMode(m) { S.mode = m; S.drills.forEach(d => d.mode = m); }, events() { const e = ev; ev = []; return e; }, save() { return JSON.stringify(S, (kk, v) => kk === 'pa' ? undefined : kk === 'dk' ? undefined : v); } };
}
