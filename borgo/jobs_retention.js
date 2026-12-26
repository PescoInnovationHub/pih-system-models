/* Quante persone trattiene un posto di lavoro (issue #5).
   Nel modello il saldo migratorio riceve ogni anno 0,55 persone per ogni posto
   esistente: e' un flusso su uno stock, quindi 100 posti che restano aperti
   portano 55 persone l'anno, per sempre, finche' ci sono case. Qui si confronta
   quella lettura con due misure esterne:
   1. un tetto dai dati ISTAT di Conza della Campania (zona industriale) contro Pescopagano;
   2. la forma "a stock": la popolazione segue il livello dei posti, k persone per posto,
      come il modello fa gia' per il cantiere della diga (1,2 * variazione dei posti).
   sim_model.js non cambia: qui se ne legge il testo e lo si riesegue in una sandbox. */
var fs = require('fs');
var path = require('path');
var vm = require('vm');

var SRC = fs.readFileSync(path.join(__dirname, 'sim_model.js'), 'utf8');
var YEAR_IDX = 30;   // 2056
var ELAST = 0.55;
var JOBS_TERM = 'var netMig = -migBase * scale + 0.55 * (jobs + remoteJobs) * headroom';

/* Somme 1/1/2002 - 31/12/2025, ISTAT: Ricostruzione del bilancio demografico 2002-2018
   e Bilancio demografico 2019-2025 (demo.istat.it). */
var ISTAT = {
    pescopagano: { pop2002: 2139, netMig: -169 },
    conza: { pop2002: 1453, netMig: 128 },
    teora: { pop2002: 1562, netMig: 222 }
};
var YEARS_OBS = 24;
/* Posti nella zona industriale di Conza, solo le tre aziende con un numero pubblico
   (aziende.it): Condor 111 (2025), Awelco 55 (2024), Caputo Bus 50-99 (preso il minimo).
   E' un minimo: le altre aziende della zona non sono contate. */
var CONZA_JOBS_MIN = 111 + 55 + 50;

/* Intervallo "a stock" da letteratura, persone residenti per posto nel lungo periodo:
   quota dei posti presa da chi arriva o resta (Bartik 1991: circa 3/4 nelle citta' USA;
   in Europa molto meno, Decressin e Fatas 1995) per le persone di una famiglia
   (circa 2,2 in Italia, meno per chi arriva da solo o fa il pendolare).
   0,3 * 1,8 = 0,5 ; 0,6 * 2,3 = 1,4. */
var K_STOCK = { lo: 0.5, mid: 1.0, hi: 1.4 };

function round(x, d) { var f = Math.pow(10, d); return Math.round(x * f) / f; }

// quanto Conza (o Teora) ha guadagnato in piu' rispetto al ritmo migratorio di Pescopagano
function istatBound(town, jobs) {
    town = town || 'conza';
    jobs = jobs == null ? CONZA_JOBS_MIN : jobs;
    var pp = ISTAT.pescopagano, t = ISTAT[town];
    var expected = pp.netMig / pp.pop2002 * t.pop2002;
    var excess = t.netMig - expected;
    return {
        town: town, expected: round(expected, 1), excess: round(excess, 1),
        perYear: round(excess / YEARS_OBS, 2),
        flowMax: round(excess / YEARS_OBS / jobs, 3),    // tetto per il coefficiente come lo usa il modello
        stockMax: round(excess / jobs, 2),               // tetto per persone per posto, a stock
        modelWouldGive: Math.round(ELAST * jobs * YEARS_OBS)
    };
}

function load(src) {
    var sandbox = { window: {}, Math: Math };
    vm.runInNewContext(src, sandbox);
    return sandbox.window.PescoSim;
}

function replaceOnce(src, from, to) {
    var at = src.indexOf(from);
    if (at < 0 || src.indexOf(from, at + 1) >= 0) throw new Error('termine dei posti non trovato una sola volta');
    return src.slice(0, at) + to + src.slice(at + from.length);
}

// la forma del modello, flusso ogni anno per ogni posto esistente, con un altro coefficiente
function flowModel(k) {
    return load(replaceOnce(SRC, JOBS_TERM, 'var netMig = -migBase * scale + ' + k + ' * (jobs + remoteJobs) * headroom'));
}

// la popolazione segue il livello dei posti: entra la variazione, come per la diga
function stockModel(k) {
    return load(replaceOnce(SRC, JOBS_TERM,
        'var __pj; var __dj = (jobs + remoteJobs) - (__pj || 0); __pj = jobs + remoteJobs;\n' +
        '            var netMig = -migBase * scale + ' + k + ' * __dj * headroom'));
}

var SCENARIOS = [
    { name: 'Senza fondatori', opts: {} },
    { name: '5 idee l\'anno', opts: { attractIdea: 5, svc: 6, supp: 3 } },
    { name: 'Scenario PIH', opts: { events: true, svc: 8, supp: 8, cap: 6 } }
];

function compare(scenario) {
    function at(M) { return M.project(scenario.opts, false).pop[YEAR_IDX]; }
    var flow = load(SRC).project(scenario.opts, false);
    return {
        scenario: scenario.name,
        published: flow.pop[YEAR_IDX],
        jobs2056: flow.jobs[YEAR_IDX],
        noJobsEffect: at(flowModel(0)),
        noHousingCap: load(SRC).project(Object.assign({ housing: 1e9 }, scenario.opts), false).pop[YEAR_IDX],
        istatCap: at(flowModel(istatBound().flowMax)),
        stockLo: at(stockModel(K_STOCK.lo)),
        stockMid: at(stockModel(K_STOCK.mid)),
        stockHi: at(stockModel(K_STOCK.hi))
    };
}

module.exports = {
    ISTAT: ISTAT, CONZA_JOBS_MIN: CONZA_JOBS_MIN, K_STOCK: K_STOCK, SCENARIOS: SCENARIOS,
    istatBound: istatBound, flowModel: flowModel, stockModel: stockModel, compare: compare
};

if (require.main === module) {
    var b = istatBound('conza');
    console.log('Conza: saldo in piu\' rispetto al ritmo di Pescopagano ' + b.excess + ' persone in 24 anni (' +
        b.perYear + '/anno); con almeno ' + CONZA_JOBS_MIN + ' posti: tetto ' + b.flowMax + ' persone/anno per posto, ' +
        b.stockMax + ' persone per posto a stock; il modello ne darebbe ' + b.modelWouldGive);
    // Teora fa meglio di Conza senza una zona industriale: gli arrivi non dipendono solo dai posti
    console.log('Teora: saldo in piu\' ' + istatBound('teora', 1).excess + ' persone, senza zona industriale');
    console.log('\n| scenario | pubblicato 2056 | posti 2056 | senza effetto posti | senza tetto case | tetto ISTAT | stock 0,5 | stock 1,0 | stock 1,4 |');
    console.log('|---|---|---|---|---|---|---|---|---|');
    SCENARIOS.forEach(function (s) {
        var c = compare(s);
        console.log('| ' + [c.scenario, c.published, c.jobs2056, c.noJobsEffect, c.noHousingCap, c.istatCap,
            c.stockLo, c.stockMid, c.stockHi].join(' | ') + ' |');
    });
}
