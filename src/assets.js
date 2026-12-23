// En version « un seul fichier », window.__A contient les fichiers ; sinon ils sont lus à côté de la page.
const memo = {};
export function asset(p) { const a = globalThis.__A; if (!a) return 'assets/' + p; if (!a[p]) throw Error('fichier manquant ' + p); return memo[p] ||= a[p]; }
