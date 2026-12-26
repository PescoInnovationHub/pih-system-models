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
['noJobsEffect', 'istatCap', 'variationLo', 'variationMid', 'variationHi'].forEach(function (k) {
    check(c['Senza fondatori'][k] === 582, 'senza fondatori, ' + k + ' = 582 (' + c['Senza fondatori'][k] + ')');
});
var none = c['Senza fondatori'].level;
check(none.lo['2056'] === 582 && none.mid['2056'] === 582 && none.hi['2056'] === 582,
    'senza fondatori, forma a livello = 582 per ogni k');

// quasi tutta la ripresa dello Scenario PIH passa dal coefficiente
var pih = c['Scenario PIH'];
var share = (pih.published - pih.noJobsEffect) / (pih.published - 582);
check(share > 0.95, 'Scenario PIH: il coefficiente porta il ' + Math.round(100 * share) + '% della ripresa');
// senza tetto di case la lettura attuale esplode: e' il tetto che la ferma
check(pih.noHousingCap === 6196, 'Scenario PIH senza tetto di case: 6.196 abitanti (' + pih.noHousingCap + ')');
check(pih.istatCap === 799, 'Scenario PIH col tetto ISTAT sul coefficiente annuo: 799 (' + pih.istatCap + ')');

// forma a variazione: solo limite basso, perche' con posti fermi non tiene il livello
check(pih.variationLo === 652 && pih.variationMid === 682 && pih.variationHi === 700,
    'Scenario PIH a variazione 0,5 / 1,0 / 1,4 (limite basso): ' + [pih.variationLo, pih.variationMid, pih.variationHi].join(' / '));

// forma a livello, k = 0,5 / 1,0 / 1,4: i numeri della revisione
var L = pih.level, F = c['5 idee l\'anno'].level;
function tri(x, y) { return [x.lo[y], x.mid[y], x.hi[y]].join(' / '); }
check(tri(L, '2036') === '1367 / 1463 / 1540', 'Scenario PIH 2036 a livello: ' + tri(L, '2036'));
check(tri(L, '2046') === '1112 / 1387 / 1563', 'Scenario PIH 2046 a livello: ' + tri(L, '2046'));
check(tri(L, '2056') === '716 / 871 / 1173', 'Scenario PIH 2056 a livello: ' + tri(L, '2056'));
check(tri(F, '2056') === '678 / 750 / 805', '5 idee l\'anno 2056 a livello: ' + tri(F, '2056'));
check(tri(F, '2036') === '1302 / 1335 / 1362' && tri(F, '2046') === '999 / 1057 / 1103',
    '5 idee l\'anno 2036 e 2046 a livello: ' + tri(F, '2036') + ' ; ' + tri(F, '2046'));

// il livello tiene: sempre sopra la forma a variazione e sopra il tetto ISTAT al centro
check(L.lo['2056'] > pih.variationLo && L.mid['2056'] > pih.variationMid && L.hi['2056'] > pih.variationHi,
    'a livello sopra la variazione per ogni k');
check(L.mid['2056'] > pih.istatCap, 'centro a livello (' + L.mid['2056'] + ') sopra il tetto ISTAT annuo (799)');

// nessuno scenario torna ai 1.591 abitanti di oggi, nemmeno con k = 1,4, in nessun anno
R.SCENARIOS.forEach(function (s) {
    var base = R.flowModel(0).project(s.opts, false).pop;
    var hi = R.levelModel(R.K_STOCK.hi, base).project(s.opts, false).pop.slice(1, 31);
    var max = Math.max.apply(null, hi);
    check(max < R.TODAY, s.name + ': massimo 2027-2056 con k = 1,4 = ' + max + ', sotto ' + R.TODAY);
});

process.exit(failed ? 1 : 0);
