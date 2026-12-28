/* Analisi di sensibilita' a un parametro alla volta (issue #4).
   sim_model.js resta identico a quello del sito: qui se ne legge il testo,
   si cambia un solo numero e lo si riesegue in una sandbox. Se un numero non si
   trova esattamente una volta, lo script si ferma invece di dare un tornado falso. */
var fs = require('fs');
var path = require('path');
var vm = require('vm');

var SRC = fs.readFileSync(path.join(__dirname, 'sim_model.js'), 'utf8');
var YEAR_IDX = 30;   // 2056
var STEP = 0.20;     // ogni parametro scende e sale del 20%

function replaceOnce(src, from, to) {
    var at = src.indexOf(from);
    if (at < 0 || src.indexOf(from, at + 1) >= 0) throw new Error('parametro non trovato una sola volta: ' + from);
    return src.slice(0, at) + to + src.slice(at + from.length);
}

// moltiplica un numero scritto nel sorgente: `before` e `after` lo delimitano
function scaleLiteral(before, value, after) {
    return function (src, f) { return replaceOnce(src, before + value + after, before + (value * f) + after); };
}

// moltiplica i valori di una tabella dopo la sua dichiarazione
function scaleTable(name, anchor) {
    return function (src, f) {
        return replaceOnce(src, anchor, 'for (var __k in ' + name + ') ' + name + '[__k] *= ' + f + ';\n    ' + anchor);
    };
}

var BEFORE_STEP = 'function stepStartups(';

function load(src) {
    var sandbox = { window: {}, Math: Math };
    vm.runInNewContext(src, sandbox);
    return sandbox.window.PescoSim;
}

// partenze nette di base del modello del sito (8 nella versione importata)
var MIG_BASE = load(SRC).MIG_BASE;

/* fonte: misurato = dato osservato a Pescopagano; stimato = ricavato dai dati ISTAT
   di Pescopagano con un modello; letteratura = valore tipico preso da studi o tavole
   generali; scelto = deciso o tarato da noi. */
var PARAMS = [
    { key: 'mig', label: 'Emigrazione di base (persone/anno)', value: String(MIG_BASE), source: 'stimato',
        note: 'stimato dalla serie ISTAT 2001-2025 con il filtro di Kalman (studio/kalman)', opt: function (f) { return { mig: MIG_BASE * f }; } },
    { key: 'fertMul', label: 'Fecondita\' (figli per donna)', value: '1', source: 'letteratura',
        note: 'curva per eta\' tipica italiana, livello tarato da noi', opt: function (f) { return { fertMul: f }; } },
    { key: 'elast', label: 'Elasticita\' posti -> migrazione', value: '0.55', source: 'scelto',
        note: 'mai misurato', patch: scaleLiteral(': ', 0.55, ' * (jobs') },
    { key: 'trans', label: 'Passaggi fra stadi delle startup', value: '0.15/0.20/0.10', source: 'scelto',
        note: 'nessuna fonte nel codice', patch: scaleTable('TRANS', BEFORE_STEP) },
    { key: 'jobs', label: 'Posti per stadio delle startup', value: '1/3/6/12', source: 'scelto',
        note: 'nessuna fonte nel codice', patch: scaleTable('STAGE_JOBS', BEFORE_STEP) },
    { key: 'fail', label: 'Chiusure delle startup per stadio', value: '0.25/0.20/0.15/0.10', source: 'scelto',
        note: 'nessuna fonte nel codice', patch: scaleTable('FAIL', BEFORE_STEP) },
    { key: 'qx', label: 'Mortalita\' per eta\'', value: 'tavola', source: 'letteratura',
        note: 'tavola generica, non della Basilicata', patch: scaleTable('QX', BEFORE_STEP) },
    { key: 'couples0', label: 'Quota di donne in coppia al via', value: '0.551', source: 'scelto',
        note: 'tarato', opt: function (f) { return { couples0: f }; } },
    { key: 'alpha', label: 'Ritmo di formazione delle coppie', value: '0.206', source: 'scelto',
        note: 'tarato', patch: scaleLiteral('ALPHA = ', 0.206, ',') },
    { key: 'delta', label: 'Ritmo di separazione delle coppie', value: '0.08', source: 'scelto',
        note: 'tarato', patch: scaleLiteral('DELTA = ', 0.08, ',') },
    { key: 'rho', label: 'Propensione all\'incontro di base', value: '0.42', source: 'scelto',
        note: 'tarato', patch: scaleLiteral('var rho = clamp(', 0.42, ' + 0.03') },
    { key: 'rhoJobs', label: 'Effetto dei posti sugli incontri', value: '0.004', source: 'scelto',
        note: 'nessuna fonte nel codice', patch: scaleLiteral('+ ', 0.004, ' * (jobs + remoteJobs + damNow') },
    { key: 'biz0', label: 'Imprese attive oggi', value: '120', source: 'misurato',
        note: 'Registro Imprese, solo come intervallo 95-160', opt: function (f) { return { biz0: 120 * f }; } },
    { key: 'emp', label: 'Addetti per impresa', value: '2.5', source: 'letteratura',
        note: 'media tipica delle micro-imprese, fonte non citata', patch: scaleLiteral('EMP_PER_BIZ = ', 2.5, ';') },
    { key: 'housing', label: 'Case disponibili (tetto di abitanti)', value: '2200', source: 'scelto',
        note: 'nessuna fonte nel codice', opt: function (f) { return { housing: 2200 * f }; } },
    { key: 'school', label: 'Soglia di chiusura della scuola (bambini)', value: '70', source: 'scelto',
        note: 'nessuna fonte nel codice', patch: scaleLiteral('SCH_THR = ', 70, ',') }
];

var SCENARIOS = [
    { name: 'Senza fondatori', opts: {} },
    { name: '5 idee l\'anno', opts: { attractIdea: 5, svc: 6, supp: 3 } },
    { name: 'Scenario PIH', opts: { events: true, svc: 8, supp: 8, cap: 6 } }
];

function merge(a, b) {
    var o = {}, k;
    for (k in a) o[k] = a[k];
    for (k in b) o[k] = b[k];
    return o;
}

function popAt(param, f, scenario) {
    var src = SRC, extra = {};
    if (f !== 1 && param && param.patch) src = param.patch(SRC, f);
    if (f !== 1 && param && param.opt) extra = param.opt(f);
    return load(src).project(merge(scenario.opts, extra), false).pop[YEAR_IDX];
}

function tornado(scenario, step) {
    step = step == null ? STEP : step;
    var base = popAt(null, 1, scenario);
    var rows = PARAMS.map(function (p) {
        var lo = popAt(p, 1 - step, scenario), hi = popAt(p, 1 + step, scenario);
        return { key: p.key, label: p.label, value: p.value, source: p.source, note: p.note,
            lo: lo, hi: hi, swing: Math.abs(hi - lo), swingPct: Math.round(1000 * Math.abs(hi - lo) / base) / 10 };
    });
    rows.sort(function (a, b) { return b.swing - a.swing || a.key.localeCompare(b.key); });
    return { scenario: scenario.name, base: base, step: step, rows: rows };
}

module.exports = { PARAMS: PARAMS, SCENARIOS: SCENARIOS, tornado: tornado, popAt: popAt, MIG_BASE: MIG_BASE };

if (require.main === module) {
    SCENARIOS.forEach(function (s) {
        var t = tornado(s);
        console.log('\n' + t.scenario + ' - 2056, base ' + t.base + ' abitanti, ogni parametro -' + (STEP * 100) + '% / +' + (STEP * 100) + '%');
        console.log('| # | parametro | valore | -20% | +20% | escursione | fonte |');
        console.log('|---|---|---|---|---|---|---|');
        t.rows.forEach(function (r, i) {
            console.log('| ' + (i + 1) + ' | ' + r.label + ' | ' + r.value + ' | ' + r.lo + ' | ' + r.hi + ' | ' +
                r.swing + ' (' + r.swingPct + '%) | ' + r.source + ' |');
        });
    });
}
