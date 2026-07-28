/* Le cifre pubblicate negli articoli, agganciate al modello.
   Se il modello cambia, questo file dice quale numero e' rimasto indietro. */
global.window = {};
require('../borgo/sim_model.js');
var M = global.window.PescoSim;

var PUBLISHED_2056 = {
    'Zero founder':     [582, {}],
    '1 idea/anno':      [708, { attractIdea: 1, svc: 3 }],
    '1 Pre-Seed/anno':  [744, { attractIdea: 1, svc: 4, supp: 2 }],
    '1 Seed/anno':      [786, { attractIdea: 1, svc: 5, supp: 3, cap: 2 }],
    '5 idee/anno':      [1270, { attractIdea: 5, svc: 6, supp: 3 }],
    'Scenario PIH':     [1952, { events: true, svc: 8, supp: 8, cap: 6 }]
};

var failed = 0;
Object.keys(PUBLISHED_2056).forEach(function (name) {
    var expected = PUBLISHED_2056[name][0];
    var got = M.project(PUBLISHED_2056[name][1], false).pop[30];
    var ok = got === expected;
    if (!ok) failed++;
    console.log((ok ? 'ok   ' : 'FAIL ') + name.padEnd(18) + ' atteso ' + String(expected).padEnd(5) + ' ottenuto ' + got);
});
process.exit(failed ? 1 : 0);
