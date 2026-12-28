/* Il tornado dell'issue #4, agganciato al modello.
   Se qualcuno ricalibra, questo file dice se la classifica dei parametri e' cambiata. */
var S = require('../borgo/sensitivity.js');

var failed = 0;
function check(ok, msg) {
    if (!ok) failed++;
    console.log((ok ? 'ok   ' : 'FAIL ') + msg);
}

var t = {};
S.SCENARIOS.forEach(function (s) { t[s.name] = S.tornado(s); });

// la sandbox riproduce le cifre pubblicate: il tornado parte dallo stesso modello del sito
check(t['Senza fondatori'].base === 643, 'base senza fondatori = 643 (' + t['Senza fondatori'].base + ')');
check(t['5 idee l\'anno'].base === 1310, 'base 5 idee l\'anno = 1310 (' + t['5 idee l\'anno'].base + ')');
check(t['Scenario PIH'].base === 1968, 'base Scenario PIH = 1968 (' + t['Scenario PIH'].base + ')');

// ogni parametro tocca davvero il modello in almeno uno scenario, tranne gli addetti per impresa
// (la domanda limita le imprese prima della manodopera, quindi il valore non entra mai in gioco)
S.PARAMS.forEach(function (p) {
    var moved = S.SCENARIOS.some(function (s) {
        return t[s.name].rows.filter(function (r) { return r.key === p.key; })[0].swing > 0;
    });
    check(moved === (p.key !== 'emp'), p.label + (moved ? ' sposta il risultato' : ' non sposta il risultato'));
});

function top(name) { return t[name].rows[0]; }
// senza fondatori contano la mortalita' (19,9%) e le partenze di base (17,7%), quasi alla pari
check(top('Senza fondatori').key === 'qx', 'senza fondatori: in testa la mortalita\'');
check(t['Senza fondatori'].rows[1].key === 'mig', 'senza fondatori: seconde le partenze di base');
check(top('Scenario PIH').key === 'housing', 'Scenario PIH: in testa il tetto di case disponibili');
check(top('5 idee l\'anno').key === 'housing', '5 idee l\'anno: in testa il tetto di case disponibili');

// le partenze di base nella banda pubblicata (da 1 a 15 l'anno, centro 8) spostano il 2056
// senza fondatori da 898 a 448 abitanti, il 70% del valore centrale
var mig = S.PARAMS[0], zero = S.SCENARIOS[0];
var lo = S.popAt(mig, 1 / S.MIG_BASE, zero), hi = S.popAt(mig, 15 / S.MIG_BASE, zero);
var pct = Math.round(100 * (lo - hi) / 643);
check(lo === 898 && hi === 448 && pct === 70, 'partenze 1-15: da ' + lo + ' a ' + hi + ' abitanti, il ' + pct + '%');

process.exit(failed ? 1 : 0);
