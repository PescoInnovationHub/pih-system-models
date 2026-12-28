/* Un posto di lavoro conta una volta sola: la «forma a livello», gia' dentro borgo/sim_model.js.

   Nella versione importata l'interruttore e' SPENTO: le cifre pubblicate usano ancora il vecchio
   termine (0,55 persone in piu' ogni anno per ogni posto). Qui si agganciano i numeri che il modello
   da' con l'interruttore acceso, k persone per posto: centro k = 1, intervallo 0,5-1,4.
   Non sono cifre pubblicate sul sito. Si esegue con: node tests/jobs_k.js */
global.window = {};
require('../borgo/sim_model.js');
var M = global.window.PescoSim;

var failed = 0;
function check(ok, msg) {
    if (!ok) failed++;
    console.log((ok ? 'ok   ' : 'FAIL ') + msg);
}

check(M.jobsLevelOn === false, 'interruttore spento: le cifre pubblicate usano 0,55 posti l\'anno');
check(JSON.stringify(M.JOBS_K) === '{"lo":0.5,"mid":1,"hi":1.4}', 'k: centro 1, intervallo 0,5-1,4');

var SCENARIOS = {
    'Senza fondatori': {},
    '5 idee l\'anno': { attractIdea: 5, svc: 6, supp: 3 },
    'Scenario PIH': { events: true, svc: 8, supp: 8, cap: 6 }
};
// anno: [k = 1, k = 0,5, k = 1,4]
var LEVEL = {
    'Senza fondatori': { 2036: [1277, 1277, 1277], 2046: [964, 964, 964], 2056: [644, 644, 644] },
    '5 idee l\'anno': { 2036: [1348, 1315, 1375], 2046: [1091, 1034, 1137], 2056: [822, 753, 876] },
    'Scenario PIH': { 2036: [1476, 1380, 1553], 2046: [1422, 1158, 1598], 2056: [991, 804, 1351] }
};
var PUBLISHED = { 'Senza fondatori': 643, '5 idee l\'anno': 1310, 'Scenario PIH': 1968 };

Object.keys(LEVEL).forEach(function (name) {
    var o = SCENARIOS[name];
    function run(k) { return M.project(Object.assign({}, o, { jobsK: k }), false).pop; }
    var mid = run(1), lo = run(0.5), hi = run(1.4);
    Object.keys(LEVEL[name]).forEach(function (y) {
        var i = y - 2026, got = [mid[i], lo[i], hi[i]];
        check(JSON.stringify(got) === JSON.stringify(LEVEL[name][y]),
            name + ' ' + y + ': atteso ' + LEVEL[name][y].join(' / ') + '  ottenuto ' + got.join(' / '));
    });
    check(M.project(o, false).pop[30] === PUBLISHED[name],
        name + ': a interruttore spento resta la cifra pubblicata ' + PUBLISHED[name]);
});

// Con k = 1,4 lo Scenario PIH torna sopra i 1.591 di oggi: 1.602 nel 2044. Con k = 1 nessuno scenario ci torna.
var pihHi = M.project(Object.assign({}, SCENARIOS['Scenario PIH'], { jobsK: 1.4 }), false).pop;
var peak = Math.max.apply(null, pihHi.slice(1));
check(peak === 1602 && pihHi.indexOf(peak) + 2026 === 2044, 'Scenario PIH, k = 1,4: massimo 1602 nel 2044 (' + peak + ')');
Object.keys(SCENARIOS).forEach(function (name) {
    var p = M.project(Object.assign({}, SCENARIOS[name], { jobsK: 1 }), false).pop;
    check(Math.max.apply(null, p.slice(1)) < 1591, name + ', k = 1: mai sopra 1.591 fino al 2086');
});

process.exit(failed ? 1 : 0);
