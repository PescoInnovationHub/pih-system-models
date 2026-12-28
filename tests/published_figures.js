/* Le cifre pubblicate sul sito, agganciate al modello.
   Se il modello cambia, questo file dice quale numero e' rimasto indietro.

   Le cifre sono quelle della versione del sito scritta in SOURCE (pagina /simulazione/,
   racconto della home e i loro test). Il modello e' borgo/sim_model.js, copiato dal sito
   senza modifiche. Si esegue con: node tests/published_figures.js */
global.window = {};
require('../borgo/sim_model.js');
var M = global.window.PescoSim;

var failed = 0;
function check(ok, msg) {
    if (!ok) failed++;
    console.log((ok ? 'ok   ' : 'FAIL ') + msg);
}
function same(a, b) { return JSON.stringify(a) === JSON.stringify(b); }

// ── 1. Partenza: 1 gennaio 2026 ──────────────────────────────────────────
var zero = M.project({});
check(M.constants.START_YEAR === 2026, 'anno di partenza 2026 (' + M.constants.START_YEAR + ')');
check(zero.pop[0] === 1591, 'abitanti al 1/1/2026: 1591, dato ISTAT (' + zero.pop[0] + ')');
check(M.REAL_POP[M.REAL_POP.length - 1] === 1591, 'ultimo valore della serie storica: 1591');
check(zero.biz[0] === 120, 'imprese di partenza: 120, centro dell\'intervallo 95-160 (' + zero.biz[0] + ')');
check(zero.p65[0] === 33, 'quota over 65 di partenza: 33% (' + zero.p65[0] + ')');
check(M.MIG_BASE === 8, 'partenze nette di base: 8 l\'anno (' + M.MIG_BASE + ')');
check(same(M.UNCERTAINTY.mig, [1, 15]) && same(M.UNCERTAINTY.fertMul, [0.85, 1.15]),
    'banda: partenze da 1 a 15, fecondita\' x0,85 e x1,15');

// ── 2. La tabella degli scenari al 2056, con la banda ────────────────────
var PUBLISHED_2056 = {
    // nome:            [centro, basso, alto, opzioni]
    'Zero founder':     [643, 431, 922, {}],
    '1 idea/anno':      [771, 500, 1023, { attractIdea: 1, svc: 3 }],
    '1 Pre-Seed/anno':  [810, 535, 1052, { attractIdea: 1, svc: 4, supp: 2 }],
    '1 Seed/anno':      [851, 574, 1082, { attractIdea: 1, svc: 5, supp: 3, cap: 2 }],
    '5 idee/anno':      [1310, 1138, 1488, { attractIdea: 5, svc: 6, supp: 3 }],
    'Scenario PIH':     [1968, 1894, 2042, { events: true, svc: 8, supp: 8, cap: 6 }]
};
Object.keys(PUBLISHED_2056).forEach(function (name) {
    var p = PUBLISHED_2056[name], o = p[3];
    var got = M.project(o, false).pop[30], e = M.envelope(o);
    check(got === p[0] && e.lo[30] === p[1] && e.hi[30] === p[2],
        name.padEnd(16) + ' 2056 atteso ' + p[0] + ' (' + p[1] + '-' + p[2] + ')  ottenuto ' +
        got + ' (' + e.lo[30] + '-' + e.hi[30] + ')');
});
check(zero.marks.halve === 2052, 'senza fondatori il paese si dimezza nel 2052 (' + zero.marks.halve + ')');

// ── 3. Il racconto della home: n fondatori l'anno, niente eventi, niente diga ──
function params(n) {
    var p = M.paramsFromStages({ idea: n, preseed: 0, seed: 0, seriesa: 0 }, { mig: M.MIG_BASE, years: 30 });
    p.supp = Math.round(p.supp); p.cap = Math.round(p.cap); p.svc = Math.round(p.svc);
    p.events = false; p.dam = false;
    return p;
}
function corners(p, t) {
    var lo = Infinity, hi = -Infinity;
    M.UNCERTAINTY.mig.forEach(function (m) {
        M.UNCERTAINTY.fertMul.forEach(function (f) {
            var q = M.project(Object.assign({}, p, { mig: m, fertMul: f }), false).pop[t];
            lo = Math.min(lo, q); hi = Math.max(hi, q);
        });
    });
    return [lo, hi];
}
var PROJECTION = {   // 2026-2052, abitanti al 1° gennaio
    0: [1591, 1561, 1530, 1499, 1467, 1436, 1404, 1372, 1341, 1309, 1277, 1245, 1213, 1182, 1150, 1118,
        1087, 1056, 1025, 994, 964, 934, 904, 870, 837, 804, 771],
    20: [1591, 1564, 1540, 1520, 1504, 1492, 1485, 1481, 1481, 1485, 1491, 1501, 1513, 1527, 1543, 1560,
         1579, 1598, 1617, 1637, 1657, 1676, 1696, 1715, 1733, 1751, 1768]
};
// fondatori l'anno: { anno: [centro, basso, alto] }. Come nel test del sito, qui le leve non si
// arrotondano: per 0 e 20 fondatori non cambia nulla, per 5 il 2052 viene 1161 (1162 arrotondando).
function rawParams(n) {
    return Object.assign(M.paramsFromStages({ idea: n, preseed: 0, seed: 0, seriesa: 0 }, { years: 30 }),
                         { events: false, dam: false });
}
var TABLE = { 0: { 2036: [1277, 1197, 1357], 2052: [771, 550, 1000] },
              5: { 2036: [1337, 1259, 1415], 2052: [1161, 986, 1340] },
              20: { 2036: [1491, 1422, 1562], 2052: [1768, 1663, 1875] } };
[0, 20].forEach(function (n) {
    var got = M.project(params(n), false).pop.slice(0, 27);
    check(same(got, PROJECTION[n]), n + ' fondatori l\'anno: la curva 2026-2052 della home' +
        (same(got, PROJECTION[n]) ? '' : ' (ottenuto ' + got.join(',') + ')'));
});
Object.keys(TABLE).forEach(function (n) {
    Object.keys(TABLE[n]).forEach(function (y) {
        var t = y - 2026, p = rawParams(+n), c = M.project(p, false).pop[t], r = corners(p, t);
        var got = [c, r[0], r[1]];
        check(same(got, TABLE[n][y]), n + ' fondatori l\'anno, ' + y + ': atteso ' + TABLE[n][y].join(' / ') +
            '  ottenuto ' + got.join(' / '));
    });
});
// le frasi della home arrotondano: alle decine nel 2036, alle centinaia nel 2052
function about(v, step) { return Math.round(v / step) * step; }
check(about(PROJECTION[0][10], 10) === 1280, '«Se non cambia nulla, nel 2036 saremo circa 1.280.»');
check(about(PROJECTION[0][26], 100) === 800, '«Nel 2052 saremo circa 800: la metà di oggi.»');
check(about(PROJECTION[20][26], 100) === 1800, '«Con venti persone l\'anno che fanno impresa qui, nel 2052 saremmo circa 1.800»');

// ── 4. Il riquadro «Validazione» della pagina ────────────────────────────
var kf = M.kalmanTrend(M.REAL_POP, 4, 25);
check(kf.slp.toFixed(1) === '-27.3', 'ritmo del declino stimato dal filtro di Kalman: -27,3 l\'anno (' + kf.slp.toFixed(1) + ')');
check(Math.round(kf.lvl) === 1588, 'livello stimato al 2025: 1.588 abitanti (' + Math.round(kf.lvl) + ')');
// «circa 32 residenti in meno l'anno (ISTAT: 1.910 al 31 dicembre 2015, 1.591 al 31 dicembre 2025)»
var y2015 = M.REAL_POP[2015 - 2001], y2025 = M.REAL_POP[2025 - 2001];
check(y2015 === 1910 && y2025 === 1591 && Math.round((y2015 - y2025) / 10) === 32,
    'serie del sito: 1910 a fine 2015, 1591 a fine 2025, 32 in meno l\'anno');

process.exit(failed ? 1 : 0);
