// La Banque Centrale de Valmère, en données : x = est, z = sud, y = haut (mètres). Partagé par le jeu, les tests et Blender.
export const YS = { rdc: 0, etage: 4.6, sous: -5 };
export const boxes = [];      // collisions : { x0,y0,z0,x1,y1,z1, m: matière, t: type }
export const floors = [];     // sols plats
export const ceils = [];
export const ramps = [];      // escaliers : montent de y0 (en a) à y1 (en b) le long de x
export const props = [];      // meubles posés : { k, x, y, z, r }
export const lamps = [];      // éclairage du décor : { x,y,z, w,d, e: énergie, c: couleur }
export const doorsV = [];     // encadrements

const T = 0.3;
export const box = (x0, y0, z0, x1, y1, z1, m, t = 'mur') => { const b = { x0: Math.min(x0, x1), y0: Math.min(y0, y1), z0: Math.min(z0, z1), x1: Math.max(x0, x1), y1: Math.max(y0, y1), z1: Math.max(z0, z1), m, t }; boxes.push(b); return b; };
// mur le long de x (axe 'x', z = c) ou de z (axe 'z', x = c), avec ouvertures [centre, largeur, hauteur, type]
function wall(axis, c, a, b, y, h, m, open = [], th = T) {
  const put = (p, q, y0, y1, t, mm) => { if (q - p < 0.01) return; axis === 'x' ? box(p, y0, c - th / 2, q, y1, c + th / 2, mm || m, t) : box(c - th / 2, y0, p, c + th / 2, y1, q, mm || m, t); };
  let p = a;
  for (const [ce, w, oh = 2.5, t] of [...open].sort((u, v) => u[0] - v[0])) {
    const o0 = ce - w / 2, o1 = ce + w / 2;
    put(p, o0, y, y + h, 'mur');
    if (oh < h) put(o0, o1, y + oh, y + h, 'mur');
    if (t === 'fenetre') { put(o0, o1, y, y + 1, 'mur'); put(o0, o1, y + 1, y + oh, 'verre', 'verre'); }
    else if (t === 'vitre') put(o0, o1, y, y + oh, 'verre', 'verre');
    else doorsV.push({ axis, c, ce, w, h: oh, y, th });
    p = o1;
  }
  put(p, b, y, y + h, 'mur');
}
const floor = (x0, z0, x1, z1, y, m) => floors.push({ x0, z0, x1, z1, y, m });
const ceil = (x0, z0, x1, z1, y, m = 'plafond') => ceils.push({ x0, z0, x1, z1, y, m });
const lamp = (x, y, z, w, d, e, c = [1, .93, .82], q = 'dalle') => lamps.push({ x, y, z, w, d, e, c, q });
const prop = (k, x, y, z, r = 0, col) => { props.push({ k, x, y, z, r }); if (col) box(x - col[0] / 2, y, z - col[2] / 2, x + col[0] / 2, y + col[1], z + col[2] / 2, 'rien', 'meuble'); };

// ───────── Rez-de-chaussée
const G = 0, GH = 4.3;
floor(-14, -4, 14, 20, G, 'marbre');
floor(-24, -6, -14, 4, G, 'marbre'); floor(-24, 4, -14, 20, G, 'tapis');
floor(14, 8, 24, 20, G, 'technique'); floor(14, -6, 24, 4.5, G, 'marbre'); floor(22, 4.5, 24, 8, G, 'marbre'); floor(14, 7.1, 22, 8, G, 'marbre');
floor(-24, -20, -14, -6, G, 'beton'); floor(-14, -20, 14, -4, G, 'moquette'); floor(14, -20, 24, -6, G, 'moquette');
// façade
wall('x', 20, -24, 24, G, 9, 'pierre', [[-19, 4, 3, 'fenetre'], [-10.5, 4.6, 5.6, 'vitre'], [-5.2, 4, 5.6, 'vitre'], [0, 4, 3.4], [5.2, 4, 5.6, 'vitre'], [10.5, 4.6, 5.6, 'vitre'], [19, 3, 3, 'fenetre']], .5);
wall('x', -20, -24, 24, G, 9, 'pierre', [[-8, 1.8, 2.5], [19, 1.8, 2.5]], .5);
wall('z', -24, -20, 20, G, 9, 'pierre', [[12, 3, 3, 'fenetre']], .5);
wall('z', 24, -20, 20, G, 9, 'pierre', [], .5);
wall('z', -14, -20, 20, G, 4.6, 'platre', [[12, 2.2, 2.8], [2.3, 2.6, 2.9], [-9, 1.5]]);
wall('z', 14, -20, 20, G, 4.6, 'platre', [[12, 1.5], [2.3, 2.6, 2.9], [-9, 1.5]]);
wall('x', -4, -14, 14, G, GH, 'boiserie', [[-10, 1.6], [10, 1.6]]);
wall('x', -12, -14, 14, G, GH, 'platre', [[0, 1.6]]);
wall('x', -6, -24, -14, G, GH, 'platre'); wall('x', -6, 14, 24, G, GH, 'platre');
wall('x', 4, -24, -14, G, GH, 'platre'); wall('x', 8, 14, 24, G, GH, 'platre');
// guichets
box(-9, 0, -.45, 9, 1.12, .45, 'comptoir', 'meuble'); box(-9, 1.12, -.06, 9, 2.1, .02, 'verre', 'verre');
for (const x of [-9.5, 9.5]) for (const z of [4.5, 10, 15.5]) box(x - .55, 0, z - .55, x + .55, 9, z + .55, 'colonne', 'colonne');
box(-1.6, 0, 7.4, 1.6, .75, 10.6, 'comptoir', 'meuble');                   // fontaine/banque ronde centrale
for (const [x, z, r] of [[-6, 13.5, 0], [6, 13.5, 0], [-6, 6.5, 0], [6, 6.5, 0]]) { box(x - 1.3, 0, z - .35, x + 1.3, .48, z + .35, 'cuir', 'meuble'); }
// poste de sécurité
prop('bureau', 21.8, 0, 11, Math.PI / 2, [1, .78, 2.4]); prop('bureau', 21.8, 0, 16, Math.PI / 2, [1, .78, 2.4]);
prop('chaise', 20.4, 0, 11, Math.PI / 2); prop('chaise', 20.4, 0, 16, Math.PI / 2);
for (const z of [9.2, 18.6]) prop('baie', 23, 0, z, -Math.PI / 2, [1.1, 2, 1]);
// salon
for (const z of [7, 10, 14.5, 17.5]) prop('bureau', -20.5, 0, z, 0, [2.2, .78, 1]);
for (const z of [7.9, 10.9, 15.4, 18.4]) prop('chaise', -20.5, 0, z, 0);
// arrière-guichets et archives
for (const x of [-8.5, -4.5, 4.5, 8.5]) { prop('bureau', x, 0, -8, 0, [2.2, .78, 1]); prop('pc', x + .4, .78, -8.1, 0); prop('chaise', x, 0, -7, 0); }
for (const x of [-12.6, -10.6, 4, 6, 8, 10, 12]) prop('armoire', x, 0, -19.2, 0, [1.1, 2, .7]);
for (const x of [16, 17.4, 18.8, 20.2, 21.6]) prop('casiers', x, 0, -6.7, Math.PI, [1.1, 1.9, .6]);
// local technique
box(-23.6, 0, -18, -22.6, 2.1, -14, 'metal', 'meuble'); box(-20, 0, -18.6, -17.4, 1.3, -17, 'metal', 'meuble');

// ───────── Étage
const E = YS.etage, EH = 4;
floor(-24, -20, 24, -4, E, 'moquette'); floor(-14, -4, 14, -1, E, 'marbre'); floor(-24, -4, -14, .9, E, 'moquette'); floor(-24, .9, -22, 4, E, 'moquette');
floor(14, -4, 24, 20, E, 'moquette');
wall('x', -4, -14, 14, E, EH, 'boiserie', [[-9, 3, 2.7], [0, 3, 2.7], [8.2, 2, 2.7]]);
wall('z', 10, -20, -4, E, EH, 'boiserie', [[-8, 1.5]]);
wall('x', 4, -24, -14, E, EH, 'platre');
wall('z', -14, -4, 20, E, 4.4, 'platre', [[-2.5, 1.8]]); wall('z', 14, -4, 20, E, 4.4, 'platre', [[-2.5, 1.5], [6, 5, 2.7, 'fenetre'], [14, 5, 2.7, 'fenetre']]);
box(-14, E, -1.12, 14, E + 1.05, -1, 'laiton', 'verre');
box(-22, E, .8, -14, E + 1.05, .92, 'laiton', 'verre');
for (const x of [-20, -15, -10, -5]) for (const z of [-16.5, -11.5]) { prop('bureau', x, E, z, 0, [2.2, .78, 1]); prop('pc', x - .4, E + .78, z - .1, 0); prop('chaise', x, E, z + 1, 0); }
prop('bureau', 18, E, -14, Math.PI, [2.2, .78, 1]); prop('pc', 18.4, E + .78, -13.9, Math.PI); prop('chaise', 18, E, -15.1, Math.PI);
box(16, E, 3, 22, E + .76, 5.4, 'comptoir', 'meuble');
for (const x of [17, 19, 21]) { prop('chaise', x, E, 6.1, 0); prop('chaise', x, E, 2.3, Math.PI); }

// objets du décor (dessinés dans Blender, tools/art/decor.py) : ici, seulement leur place
export const deco = [];
const D = (k, x, y, z, r = 0, col) => { deco.push({ k, x, y, z, r }); if (col) box(x - col[0] / 2, y, z - col[2] / 2, x + col[0] / 2, y + col[1], z + col[2] / 2, 'deco', 'meuble'); };
for (const s of [-1, 1]) { D('plante', s * 12.9, 0, 18.9, 0, [.8, 1, .8]); D('plante', s * 3.1, 0, 18.9, 1, [.8, 1, .8]); D('plante', s * 12.9, 0, .4, 2, [.8, 1, .8]); }
for (const x of [-4.5, -1.5, 1.5, 4.5]) D('corde', x, 0, 2.7, 0, [.16, .95, 2.1]);
D('canape', -23, 0, 15, Math.PI / 2, [1, .8, 2.3]); D('plante', -23.3, 0, 19.2, 0, [.8, 1, .8]); D('plante', -23.3, 0, 4.8, 1, [.8, 1, .8]);
D('biblio', 13.4, E, -19.55, 0, [5.6, 2.6, .5]); D('biblio', 21.6, E, -19.55, 0, [3.6, 2.6, .5]);
D('fauteuil', 16.6, E, -11.4, Math.PI, [.95, .8, .95]); D('fauteuil', 19.4, E, -11.4, Math.PI, [.95, .8, .95]); D('canape', 23.2, E, -8, -Math.PI / 2, [1, .8, 2.3]); D('plante', 23.2, E, -5, 0, [.8, 1, .8]); D('plante', 10.8, E, -5, 1, [.8, 1, .8]); D('globe', 11.4, E, -14, 0, [.8, 1.1, .8]);
D('plante', 23.2, E, 19.2, 0, [.8, 1, .8]); D('plante', 14.8, E, 19.2, 1, [.8, 1, .8]); D('plante', -23.2, E, -4.8, 0, [.8, 1, .8]); D('plante', 9.2, E, -19.2, 1, [.8, 1, .8]);
D('biblio', -20, E, -19.6, 0, [5, 2.6, .5]);

// ───────── Sous-sol
const S = YS.sous, SH = 4.3;
floor(-4, 0, 14, 10, S, 'granit'); floor(14, 4.5, 14.5, 7.1, S, 'granit');
floor(-32, -12, -4, 14, S, 'coffre_sol'); floor(4, -4, 8, 0, S, 'beton'); floor(-2, -22, 26, -4, S, 'beton'); floor(6, 10, 10, 60, S, 'beton');
wall('z', -4, 0, 10, S, SH, 'blinde', [[5, 3.4, 3.3]], .9);
wall('z', -4, -12, 0, S, SH, 'beton'); wall('z', -4, 10, 14, S, SH, 'beton');
wall('x', 0, -4, 14, S, SH, 'granit_mur', [[6, 2.2, 2.7]]); wall('x', 10, -4, 14, S, SH, 'granit_mur', [[8, 2.2, 2.4]]);
wall('z', 14, 0, 10, S, SH, 'granit_mur', [[5.8, 2.6, 3.2]]);
wall('x', -12, -32, -4, S, SH, 'blinde'); wall('x', 14, -32, -4, S, SH, 'blinde'); wall('z', -32, -12, 14, S, SH, 'blinde');
wall('z', 4, -4, 0, S, SH, 'beton'); wall('z', 8, -4, 0, S, SH, 'beton');
wall('x', -4, -2, 26, S, SH, 'beton', [[6, 2.4, 2.7]]);
wall('x', -22, -2, 26, S, SH, 'beton', [[12, 8, 3.7]]); wall('z', -2, -22, -4, S, SH, 'beton'); wall('z', 26, -22, -4, S, SH, 'beton');
wall('z', 6, 10, 60, S, 2.9, 'brique'); wall('z', 10, 10, 60, S, 2.9, 'brique'); wall('x', 60, 6, 10, S, 2.9, 'brique');
for (const x of [2.5, 20]) for (const z of [-17, -9]) box(x - .35, S, z - .35, x + .35, S + SH, z + .35, 'beton', 'colonne');
// cage de l'or
wall('z', -27, -12, 14, S, SH, 'grille', [[1, 2.4, 2.6]], .08);
boxes.forEach(b => { if (b.m === 'grille') b.t = 'verre'; });
// établi des outils, caisses du quai
prop('caisse', 0, S, -20.6, .2, [1.2, .8, .9]); prop('caisse', 1.4, S, -20.4, 0, [1.2, .8, .9]); prop('caisse', 24.6, S, -6, .1, [1.2, .8, .9]); prop('caisse', 24.7, S, -7.4, 0, [1.2, .8, .9]);
box(11.2, S, 8.7, 13.6, S + .9, 9.7, 'metal', 'meuble');

for (const x of [-13.5, -20]) { D('table', x, S, 1, 0, [2.6, .92, 1.1]); }
D('palette', 22.6, S, -20.2, 0, [1.3, 1.2, 1.1]); D('palette', 24.3, S, -16, 1.57, [1.1, 1.2, 1.3]); D('futs', 24.8, S, -19.6, 0, [1.2, .9, 1.2]); D('futs', -1.1, S, -5.2, 0, [1.2, .9, 1.2]);
export const VANS = [{ x: 9.8, z: -16.5 }, { x: 14.6, z: -16.5 }];
for (const v of VANS) box(v.x - 1.05, S, v.z - 2.7, v.x + 1.05, S + 2.4, v.z + 2.7, 'rien', 'fourgon');

ramps.push({ x0: -22, x1: -15, z0: 1, z1: 3.6, y0: E, y1: G });   // y en x0, y en x1
ramps.push({ x0: 14.5, x1: 22, z0: 4.5, z1: 7.1, y0: S, y1: G });
box(-22, 0, .8, -15, 3.2, 1, 'platre', 'mur'); box(14.5, S, 4.3, 22, 0, 4.5, 'platre', 'mur'); box(14.5, S, 7.1, 22, 0, 7.3, 'platre', 'mur');
box(16, 0, 4.4, 22, 1.05, 4.5, 'laiton', 'verre'); box(14.15, 0, 4.4, 16, 1.05, 4.5, 'laiton', 'verre'); box(14.15, 0, 7.1, 22, 1.05, 7.2, 'laiton', 'verre');

// plafonds
ceil(-14, -4, 14, 20, 9, 'plafond_hall'); ceil(-24, -6, -14, 20, GH); ceil(14, -6, 24, 20, GH); ceil(-24, -20, 24, -4, GH); ceil(-14, -4, 14, -1, GH);
ceil(-24, -20, 24, -4, E + EH - .1); ceil(-24, -4, -14, 20, E + EH - .1); ceil(14, -4, 24, 20, E + EH - .1);
ceil(-4, 0, 14, 10, S + SH - .1, 'beton_plafond'); ceil(-32, -12, -4, 14, S + SH - .1, 'beton_plafond'); ceil(4, -4, 8, 0, S + SH - .1, 'beton_plafond'); ceil(-2, -22, 26, -4, S + SH - .1, 'beton_plafond'); ceil(6, 10, 10, 60, S + 2.9, 'beton_plafond');

// éclairage
for (const x of [-4, 4]) for (const z of [2, 6, 10, 14, 18]) lamp(x, 8.9, z, 2.7, 2.7, 230);
for (const x of [-6, 0, 6]) lamp(x, GH - .06, -2.4, 1.6, .35, 45);
for (const [x, z] of [[-19, 8], [-19, 15], [-18, -3], [19, 11], [19, 16.5], [18, -2], [-19, -10], [-19, -16], [19, -10], [19, -16], [-8, -8], [0, -8], [8, -8], [-8, -16], [0, -16], [8, -16]]) lamp(x, GH - .06, z, 1.2, 1.2, z > 8 && x > 0 ? 40 : 85, x > 0 && z > 8 ? [.7, .85, 1] : undefined);
for (const [x, z] of [[-19, -17], [-19, -10], [-10, -17], [-10, -10], [0, -17], [0, -10], [6, -14], [17, -15], [17, -8], [-19, -2], [19, 1], [19, 9], [19, 16]]) lamp(x, E + EH - .16, z, 1.2, 1.2, 80);
for (const [x, z] of [[-1, 5], [5, 5], [11, 5]]) lamp(x, S + SH - .16, z, 1.8, .4, 120, [.9, .95, 1]);
for (const x of [-30, -23, -17, -11]) for (const z of [-8, 1, 10]) lamp(x, S + SH - .16, z, 2.4, .35, x === -30 ? 125 : 150, x === -30 ? [1, .82, .5] : [.86, .93, 1]);
for (const [x, z] of [[1, -13], [7, -8], [12, -8], [12, -19], [18, -13], [23, -13]]) lamp(x, S + SH - .16, z, 1.6, .4, 135, [1, .76, .48]);
for (const z of [14, 24, 34, 44, 54]) lamp(8, S + 2.8, z, .7, .7, 125, [1, .72, .42]);
lamp(6, S + SH - .16, -2, .6, .6, 25);

// ───────── Coffres : 40 standards, 16 renforcés, 4 d'or
export const COFFRES = [];
for (const [cz, i0] of [[-3.5, 0], [5.5, 1]]) {
  for (let i = 0; i < 10; i++) for (const s of [-1, 1]) COFFRES.push({ k: 's', x: -24.4 + i * 1.5, z: cz + s * .55, r: s > 0 ? 0 : Math.PI, fx: -24.4 + i * 1.5, fz: cz + s * 1.75 });
  box(-25.15, S, cz - 1.05, -10.15, S + 2.3, cz + 1.05, 'rien', 'coffre');
}
for (let i = 0; i < 8; i++) { COFFRES.push({ k: 'r', x: -25 + i * 2.3, z: -11.3, r: 0, fx: -25 + i * 2.3, fz: -10 }); COFFRES.push({ k: 'r', x: -25 + i * 2.3, z: 13.3, r: Math.PI, fx: -25 + i * 2.3, fz: 12 }); }
box(-26, S, -11.85, -7.9, S + 2.3, -10.75, 'rien', 'coffre'); box(-26, S, 12.75, -7.9, S + 2.3, 13.85, 'rien', 'coffre');
for (let i = 0; i < 4; i++) { const z = -8 + i * 6; COFFRES.push({ k: 'o', x: -31.2, z, r: Math.PI / 2, fx: -29.8, fz: z }); box(-31.85, S, z - .9, -30.6, S + 2.4, z + .9, 'rien', 'coffre'); }
COFFRES.forEach((c, i) => { c.id = i; c.y = S; });

// ───────── Zones (nom affiché, lumière des personnages)
export const ZONES = [
  ['Salle des coffres', -32, -12, -4, 14, S, 'coffre'], ['Antichambre', -4, 0, 14.5, 10, S, 'anti'], ['Quai des fourgons', -2, -22, 26, -4, S, 'quai'], ['Couloir du quai', 4, -4, 8, 0, S, 'quai'], ['Tunnel technique', 6, 10, 10, 60, S, 'tunnel'],
  ['Hall', -14, -4, 14, 20, G, 'hall'], ['Salon privé', -24, 4, -14, 20, G, 'bureau'], ['Escalier d’honneur', -24, -6, -14, 4, G, 'bureau'], ['Poste de sécurité', 14, 8, 24, 20, G, 'secu'], ['Escalier des coffres', 14, -6, 24, 8, G, 'bureau'],
  ['Local technique', -24, -20, -14, -6, G, 'bureau'], ['Bureaux des guichets', -14, -12, 14, -4, G, 'bureau'], ['Archives', -14, -20, 14, -12, G, 'bureau'], ['Vestiaires', 14, -20, 24, -6, G, 'bureau'],
  ['Bureau du directeur', 10, -20, 24, -4, E, 'bureau'], ['Bureaux', -24, -20, 10, -4, E, 'bureau'], ['Galerie', -14, -4, 14, -1, E, 'hall'], ['Escalier d’honneur', -24, -4, -14, 4, E, 'bureau'], ['Salle du conseil', 14, -4, 24, 20, E, 'bureau'],
].map(([n, x0, z0, x1, z1, y, l]) => ({ n, x0, z0, x1, z1, y, l }));
export function zoneAt(x, y, z) { let r = null; for (const q of ZONES) if (x >= q.x0 && x <= q.x1 && z >= q.z0 && z <= q.z1 && y > q.y - 1.2 && y < q.y + 4) { r = q; break; } return r || { n: z > 20 ? 'Parvis' : 'Banque', l: z > 20 ? 'rue' : y < -1 ? 'anti' : 'bureau' }; }

// extérieur : parvis et rampe du quai
floors.push({ x0: -60, z0: 20, x1: 60, z1: 70, y: 0, m: 'asphalte' }, { x0: 4, z0: -44, x1: 20, z1: -22, y: S, m: 'asphalte' }, { x0: -30, z0: -36, x1: 3.9, z1: -20, y: 0, m: 'asphalte' }, { x0: 20.1, z0: -36, x1: 30, z1: -20, y: 0, m: 'asphalte' });
// ───────── Obstacles mobiles (portes), activés par le jeu
export const GATES = {
  coffre: { x0: -4.45, y0: S, z0: 3.3, x1: -3.55, y1: S + 3.3, z1: 6.7 },
  tunnel: { x0: 6.9, y0: S, z0: 9.85, x1: 9.1, y1: S + 2.4, z1: 10.15 },
  quai: { x0: 8, y0: S, z0: -22.15, x1: 16, y1: S + 3.7, z1: -21.85 },
};

// ───────── Physique
export function groundY(x, z, y, up = .7) {
  let g = -99;
  for (const f of floors) if (x >= f.x0 && x <= f.x1 && z >= f.z0 && z <= f.z1 && f.y <= y + up && f.y > g) g = f.y;
  for (const r of ramps) if (x >= r.x0 && x <= r.x1 && z >= r.z0 && z <= r.z1) { const h = r.y0 + (r.y1 - r.y0) * (x - r.x0) / (r.x1 - r.x0); if (h <= y + up && h > g) g = h; }
  return g;
}
export const gateState = { coffre: true, tunnel: true, quai: true };
let cache = null;
const all = () => { if (!cache) { cache = boxes.slice(); for (const k in GATES) if (gateState[k]) cache.push(GATES[k]); } return cache; };
export function setGate(k, closed) { if (gateState[k] === closed) return; gateState[k] = closed; cache = null; rebuildNav(); }
export function collide(p, r, h) {
  for (let it = 0; it < 2; it++) for (const b of all()) {
    if (p.y + h <= b.y0 + .02 || p.y + .35 >= b.y1) continue;
    const cx = Math.max(b.x0, Math.min(p.x, b.x1)), cz = Math.max(b.z0, Math.min(p.z, b.z1)); let dx = p.x - cx, dz = p.z - cz; const d2 = dx * dx + dz * dz;
    if (d2 >= r * r) continue;
    if (d2 > 1e-9) { const d = Math.sqrt(d2), k = (r - d) / d; p.x += dx * k; p.z += dz * k; }
    else { const o = [p.x - b.x0 + r, b.x1 - p.x + r, p.z - b.z0 + r, b.z1 - p.z + r], m = Math.min(...o), i = o.indexOf(m); i === 0 ? p.x -= m : i === 1 ? p.x += m : i === 2 ? p.z -= m : p.z += m; }
  }
}
// tir : distance du premier mur (le verre et les grilles laissent passer si glass)
export function rayWalls(o, d, max, glass = true, out) {
  let best = max;
  for (const b of all()) {
    if (glass && b.t === 'verre') continue;
    let t0 = 0, t1 = best, ax = -1, sg = 0, ok = true;
    for (let i = 0; i < 3; i++) {
      const k = 'xyz'[i], a0 = b[k + '0'], a1 = b[k + '1'], v = d[k];
      if (Math.abs(v) < 1e-9) { if (o[k] < a0 || o[k] > a1) { ok = false; break; } continue; }
      let u = (a0 - o[k]) / v, w = (a1 - o[k]) / v, s = -1; if (u > w) { [u, w] = [w, u]; s = 1; }
      if (u > t0) { t0 = u; ax = i; sg = s; } if (w < t1) t1 = w; if (t0 > t1) { ok = false; break; }
    }
    if (ok && ax >= 0 && t0 < best) { best = t0; if (out) { out.ax = ax; out.s = sg; } }
  }
  if (d.y < -1e-4) for (const f of floors) { const t = (f.y - o.y) / d.y; if (t > .01 && t < best) { const x = o.x + d.x * t, z = o.z + d.z * t; if (x >= f.x0 && x <= f.x1 && z >= f.z0 && z <= f.z1) { best = t; if (out) { out.ax = 1; out.s = 1; } } } }
  if (d.y > 1e-4) for (const f of ceils) { const t = (f.y - o.y) / d.y; if (t > .01 && t < best) { const x = o.x + d.x * t, z = o.z + d.z * t; if (x >= f.x0 && x <= f.x1 && z >= f.z0 && z <= f.z1) { best = t; if (out) { out.ax = 1; out.s = -1; } } } }
  return best;
}
export function sees(a, b) { const d = { x: b.x - a.x, y: b.y - a.y, z: b.z - a.z }, l = Math.hypot(d.x, d.y, d.z); if (l < .01) return true; d.x /= l; d.y /= l; d.z /= l; return rayWalls(a, d, l) >= l - .05; }

// ───────── Chemins : une grille de 0,5 m par étage, reliées par les escaliers
const C = .5; const LV = {};
function build(name, y, x0, z0, x1, z1) {
  const w = Math.round((x1 - x0) / C), h = Math.round((z1 - z0) / C), g = new Uint8Array(w * h);
  const bs = all().filter(b => b.y0 < y + 1.7 && b.y1 > y + .4), fl = floors.filter(f => f.y === y);
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
    const x = x0 + (i + .5) * C, z = z0 + (j + .5) * C;
    let ok = fl.some(f => x > f.x0 + .1 && x < f.x1 - .1 + (f.x1 % 1 ? 0 : .2) && z > f.z0 - .1 && z < f.z1 + .1), cost = 1;
    if (ok) for (const b of bs) { const dx = Math.max(b.x0 - x, 0, x - b.x1), dz = Math.max(b.z0 - z, 0, z - b.z1), d = Math.hypot(dx, dz); if (d < .33) { ok = false; break; } if (d < .75) cost = 3; }
    g[j * w + i] = ok ? cost : 0;
  }
  LV[name] = { name, y, x0, z0, w, h, g };
}
export function rebuildNav() { build('sous', S, -33, -45, 27, 61); build('rdc', G, -40, -36, 40, 70); build('etage', E, -25, -21, 25, 21); }
export const LINKS = [
  { a: ['rdc', -14.6, 2.3], b: ['etage', -22.7, 2.3], ramp: 0 },
  { a: ['rdc', 22.7, 5.8], b: ['sous', 13.6, 5.8], ramp: 1 },
];
export const levelOf = y => y < -2.4 ? 'sous' : y < 2.6 ? 'rdc' : 'etage';
const cell = (L, x, z) => { const i = Math.floor((x - L.x0) / C), j = Math.floor((z - L.z0) / C); return i < 0 || j < 0 || i >= L.w || j >= L.h ? -1 : j * L.w + i; };
function near(L, x, z) { let c = cell(L, x, z); if (c >= 0 && L.g[c]) return c; const ci = Math.floor((x - L.x0) / C), cj = Math.floor((z - L.z0) / C); for (let r = 1; r < 14; r++) { let b = -1, bd = 1e9; for (let j = -r; j <= r; j++) for (let i = -r; i <= r; i++) { if (Math.max(Math.abs(i), Math.abs(j)) !== r) continue; const a = ci + i, e = cj + j; if (a < 0 || e < 0 || a >= L.w || e >= L.h || !L.g[e * L.w + a]) continue; const d = i * i + j * j; if (d < bd) { bd = d; b = e * L.w + a; } } if (b >= 0) return b; } return -1; }
let G_ = new Float32Array(0), F_ = new Int32Array(0), S_ = new Uint32Array(0), stamp = 0;
function astar(L, sx, sz, tx, tz) {
  const s = near(L, sx, sz), t = near(L, tx, tz); if (s < 0 || t < 0) return null; const n = L.w * L.h, W = L.w;
  if (G_.length < n) { G_ = new Float32Array(n); F_ = new Int32Array(n); S_ = new Uint32Array(n); } stamp++;
  const ti = t % W, tj = (t / W) | 0, H = c => { const a = Math.abs(c % W - ti), b = Math.abs(((c / W) | 0) - tj); return a > b ? a + .41 * b : b + .41 * a; };
  const hp = [[H(s), s]]; G_[s] = 0; F_[s] = -1; S_[s] = stamp; let found = false;
  const push = e => { hp.push(e); let i = hp.length - 1; while (i) { const p = (i - 1) >> 1; if (hp[p][0] <= hp[i][0]) break; [hp[p], hp[i]] = [hp[i], hp[p]]; i = p; } };
  const pop = () => { const r = hp[0], l = hp.pop(); if (hp.length) { hp[0] = l; let i = 0; for (; ;) { let a = 2 * i + 1, m = i; if (a < hp.length && hp[a][0] < hp[m][0]) m = a; if (a + 1 < hp.length && hp[a + 1][0] < hp[m][0]) m = a + 1; if (m === i) break; [hp[m], hp[i]] = [hp[i], hp[m]]; i = m; } } return r; };
  while (hp.length) {
    const [f, c] = pop(); if (c === t) { found = true; break; } if (f > G_[c] + H(c) + 1e-3) continue; const ci = c % W, cj = (c / W) | 0;
    for (let k = 0; k < 8; k++) { const di = [1, -1, 0, 0, 1, 1, -1, -1][k], dj = [0, 0, 1, -1, 1, -1, 1, -1][k], a = ci + di, b = cj + dj; if (a < 0 || b < 0 || a >= W || b >= L.h) continue; const q = b * W + a; if (!L.g[q]) continue; if (k > 3 && (!L.g[cj * W + a] || !L.g[b * W + ci])) continue; const g = G_[c] + (k > 3 ? 1.41 : 1) * L.g[q]; if (S_[q] !== stamp || g < G_[q] - 1e-4) { S_[q] = stamp; G_[q] = g; F_[q] = c; push([g + H(q), q]); } }
  }
  if (!found) return null; const r = []; for (let c = t; c >= 0; c = F_[c]) r.push([L.x0 + (c % W + .5) * C, L.z0 + (((c / W) | 0) + .5) * C]); r.reverse(); r.cost = G_[t];
  // lissage : on saute les points visibles
  const out = [r[0]]; let i = 0; while (i < r.length - 1) { let j = Math.min(r.length - 1, i + 24); for (; j > i + 1; j--) { let ok = true; const [ax, az] = r[i], [bx, bz] = r[j], m = Math.ceil(Math.hypot(bx - ax, bz - az) / .25); for (let k = 1; k < m; k++) { const c = cell(L, ax + (bx - ax) * k / m, az + (bz - az) * k / m); if (c < 0 || L.g[c] !== 1) { ok = false; break; } } if (ok) break; } out.push(r[j]); i = j; }
  return out;
}
// chemin complet : [[x,z,escalier?]...]
export function path(a, b) {
  const la = levelOf(a.y), lb = levelOf(b.y), OR = ['sous', 'rdc', 'etage']; let ia = OR.indexOf(la), ib = OR.indexOf(lb), cx = a.x, cz = a.z; const out = [];
  while (ia !== ib) { const up = ib > ia, nx = up ? ia + 1 : ia - 1, l = LINKS.find(l => [l.a[0], l.b[0]].includes(OR[ia]) && [l.a[0], l.b[0]].includes(OR[nx])), p = l.a[0] === OR[ia] ? l.a : l.b, q = p === l.a ? l.b : l.a; const s = astar(LV[OR[ia]], cx, cz, p[1], p[2]); if (!s) return null; out.push(...s, [p[1], p[2]], [q[1], q[2], 1]); cx = q[1]; cz = q[2]; ia = nx; }
  const s = astar(LV[OR[ia]], cx, cz, b.x, b.z); if (!s) return null; out.push(...s); return out;
}
rebuildNav();
export { LV };
