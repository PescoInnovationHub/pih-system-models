/* Quante persone trattiene un posto di lavoro (issue #5).
   Nel modello il saldo migratorio riceve ogni anno 0,55 persone per ogni posto
   esistente: e' un flusso su uno stock, quindi 100 posti che restano aperti
   portano 55 persone l'anno, per sempre, finche' ci sono case. Qui si confronta
   quella lettura con due misure esterne:
   1. un tetto dai dati ISTAT di Conza della Campania (zona industriale) contro Pescopagano;
   2. la forma "a livello" (letteratura): ogni anno la popolazione con i posti supera quella
      senza posti di k persone per posto. Un posto che resta aperto si riempie di nuovo, da un
      giovane che non parte o da qualcuno che arriva, quindi il livello si tiene anche quando
      i posti non crescono.
   3. la forma "a variazione" (k * posti nuovi, come il cantiere della diga): resta solo come
      limite basso. Aggiunge persone solo quando i posti crescono; con posti fermi non aggiunge
      nessuno, e chi era arrivato invecchia e parte con l'emigrazione di base.
   sim_model.js non cambia: qui se ne legge il testo e lo si riesegue in una sandbox. */
var fs = require('fs');
var path = require('path');
var vm = require('vm');

var SRC = fs.readFileSync(path.join(__dirname, 'sim_model.js'), 'utf8');
var YEAR_IDX = 30;   // 2056
var YEARS_SHOWN = { 2036: 10, 2046: 20, 2056: 30 };
var TODAY = 1591;    // ISTAT, residenti al 1/1/2026 (il modello parte ancora dalla stima 1.597)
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

/* Intervallo "a livello" da letteratura, persone residenti per posto nel lungo periodo:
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
        stockMax: round(excess / jobs, 2),               // tetto per persone per posto, a livello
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

// limite basso: entra solo la variazione dei posti, come per la diga
function variationModel(k) {
    return load(replaceOnce(SRC, JOBS_TERM,
        'var __pj; var __dj = (jobs + remoteJobs) - (__pj || 0); __pj = jobs + remoteJobs;\n' +
        '            var netMig = -migBase * scale + ' + k + ' * __dj * headroom'));
}

/* La forma a livello: ogni anno il saldo migratorio porta la popolazione a
   (popolazione dello stesso scenario senza effetto dei posti) + k * posti, senza superare
   il tetto di case. Se i posti calano, chi e' in piu' parte: vale anche per il lavoro che sparisce.
   Il divario si chiude ogni anno sulla popolazione di inizio anno, quindi segue i posti con un anno di ritardo. */
function levelModel(k, base) {
    var src = replaceOnce(SRC, JOBS_TERM,
        'var netMig = -migBase * scale + (Math.min(__BASE[t] + ' + k + ' * (jobs + remoteJobs), capPop) - tot)');
    var sandbox = { window: {}, Math: Math, __BASE: base };
    vm.runInNewContext(src, sandbox);
    return sandbox.window.PescoSim;
}

var SCENARIOS = [
    { name: 'Senza fondatori', opts: {} },
    { name: '5 idee l\'anno', opts: { attractIdea: 5, svc: 6, supp: 3 } },
    { name: 'Scenario PIH', opts: { events: true, svc: 8, supp: 8, cap: 6 } }
];

function pick(series) {
    var o = {};
    Object.keys(YEARS_SHOWN).forEach(function (y) { o[y] = series[YEARS_SHOWN[y]]; });
    return o;
}

// popolazione 2036, 2046, 2056 con la forma a livello, k basso / centro / alto
function levelRun(scenario) {
    var base = flowModel(0).project(scenario.opts, false).pop;
    function run(k) { return levelModel(k, base).project(scenario.opts, false); }
    var lo = run(K_STOCK.lo), mid = run(K_STOCK.mid), hi = run(K_STOCK.hi);
    return { base: pick(base), lo: pick(lo.pop), mid: pick(mid.pop), hi: pick(hi.pop), jobs: pick(mid.jobs) };
}

function compare(scenario) {
    function at(M) { return M.project(scenario.opts, false).pop[YEAR_IDX]; }
    var flow = load(SRC).project(scenario.opts, false);
    var lv = levelRun(scenario);
    return {
        scenario: scenario.name,
        published: flow.pop[YEAR_IDX],
        jobs2056: flow.jobs[YEAR_IDX],
        noJobsEffect: at(flowModel(0)),
        noHousingCap: load(SRC).project(Object.assign({ housing: 1e9 }, scenario.opts), false).pop[YEAR_IDX],
        istatCap: at(flowModel(istatBound().flowMax)),
        variationLo: at(variationModel(K_STOCK.lo)),
        variationMid: at(variationModel(K_STOCK.mid)),
        variationHi: at(variationModel(K_STOCK.hi)),
        level: lv
    };
}

module.exports = {
    ISTAT: ISTAT, CONZA_JOBS_MIN: CONZA_JOBS_MIN, K_STOCK: K_STOCK, SCENARIOS: SCENARIOS, TODAY: TODAY,
    istatBound: istatBound, flowModel: flowModel, variationModel: variationModel, levelModel: levelModel,
    levelRun: levelRun, compare: compare
};

if (require.main === module) {
    var b = istatBound('conza');
    console.log('Conza: saldo in piu\' rispetto al ritmo di Pescopagano ' + b.excess + ' persone in 24 anni (' +
        b.perYear + '/anno); con almeno ' + CONZA_JOBS_MIN + ' posti: tetto ' + b.flowMax + ' persone/anno per posto, ' +
        b.stockMax + ' persone per posto a livello; il modello ne darebbe ' + b.modelWouldGive);
    // Teora fa meglio di Conza senza una zona industriale: gli arrivi non dipendono solo dai posti
    console.log('Teora: saldo in piu\' ' + istatBound('teora', 1).excess + ' persone, senza zona industriale');
    var rows = SCENARIOS.map(compare);
    console.log('\n| scenario | pubblicato 2056 | posti 2056 | senza effetto posti | senza tetto case | tetto ISTAT | variazione 0,5 / 1,0 / 1,4 |');
    console.log('|---|---|---|---|---|---|---|');
    rows.forEach(function (c) {
        console.log('| ' + [c.scenario, c.published, c.jobs2056, c.noJobsEffect, c.noHousingCap, c.istatCap,
            [c.variationLo, c.variationMid, c.variationHi].join(' / ')].join(' | ') + ' |');
    });
    console.log('\nForma a livello, centro k = 1 (intervallo k = 0,5-1,4); oggi ' + TODAY + ' abitanti');
    console.log('| scenario | 2036 | 2046 | 2056 | in piu\' di senza fondatori al 2056 |');
    console.log('|---|---|---|---|---|');
    var none = rows[0].level.mid['2056'];
    rows.forEach(function (c) {
        var L = c.level;
        console.log('| ' + [c.scenario].concat(Object.keys(YEARS_SHOWN).map(function (y) {
            return L.mid[y] + ' (' + L.lo[y] + '-' + L.hi[y] + ')';
        }), [(L.mid['2056'] - none) + ' (' + (L.lo['2056'] - none) + '-' + (L.hi['2056'] - none) + ')']).join(' | ') + ' |');
    });
}
