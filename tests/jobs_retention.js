/* L'issue #5, agganciata al modello: quanto della ripresa passa dal coefficiente 0,55
   e quanto ne resta con un valore che regge sui dati. */
var R = require('../borgo/jobs_retention.js');

var failed = 0;
function check(ok, msg) {
    if (!ok) failed++;
    console.log((ok ? 'ok   ' : 'FAIL ') + msg);
}

// il tetto dai dati ISTAT: Conza contro Pescopagano, almeno 216 posti nella zona industriale
var b = R.istatBound('conza');
check(b.excess === 242.8, 'Conza: 242,8 persone in piu\' in 24 anni (' + b.excess + ')');
check(b.flowMax === 0.047, 'tetto per il coefficiente annuo: 0,047 (' + b.flowMax + ')');
check(b.stockMax === 1.12, 'tetto a stock: 1,12 persone per posto (' + b.stockMax + ')');
check(b.modelWouldGive === 2851, 'con 0,55 l\'anno Conza avrebbe guadagnato 2.851 persone, non 243 (' + b.modelWouldGive + ')');
check(0.55 / b.flowMax > 10, 'il coefficiente del modello supera il tetto ISTAT di oltre 10 volte');

var c = {};
R.SCENARIOS.forEach(function (s) { c[s.name] = R.compare(s); });

// le cifre pubblicate restano quelle: sim_model.js non e' toccato
check(c['Senza fondatori'].published === 582, 'pubblicato senza fondatori = 582');
check(c['Scenario PIH'].published === 1952, 'pubblicato Scenario PIH = 1952');

// senza fondatori non ci sono posti nuovi, quindi il coefficiente non conta
['noJobsEffect', 'istatCap', 'stockLo', 'stockMid', 'stockHi'].forEach(function (k) {
    check(c['Senza fondatori'][k] === 582, 'senza fondatori, ' + k + ' = 582 (' + c['Senza fondatori'][k] + ')');
});

// quasi tutta la ripresa dello Scenario PIH passa dal coefficiente
var pih = c['Scenario PIH'];
var share = (pih.published - pih.noJobsEffect) / (pih.published - 582);
check(share > 0.95, 'Scenario PIH: il coefficiente porta il ' + Math.round(100 * share) + '% della ripresa');
// senza tetto di case la lettura attuale esplode: e' il tetto che la ferma
check(pih.noHousingCap === 6196, 'Scenario PIH senza tetto di case: 6.196 abitanti (' + pih.noHousingCap + ')');

// con un valore che regge sui dati lo Scenario PIH al 2056 sta fra 652 e 799
check(pih.stockLo === 652 && pih.stockMid === 682 && pih.stockHi === 700,
    'Scenario PIH a stock 0,5 / 1,0 / 1,4: ' + [pih.stockLo, pih.stockMid, pih.stockHi].join(' / '));
check(pih.istatCap === 799, 'Scenario PIH col tetto ISTAT sul coefficiente annuo: 799 (' + pih.istatCap + ')');
var five = c['5 idee l\'anno'];
check(five.stockMid === 687 && five.istatCap === 688, '5 idee l\'anno: 687 a stock, 688 col tetto ISTAT');

process.exit(failed ? 1 : 0);
