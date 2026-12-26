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
check(t['Senza fondatori'].base === 582, 'base senza fondatori = 582 (' + t['Senza fondatori'].base + ')');
check(t['5 idee l\'anno'].base === 1270, 'base 5 idee l\'anno = 1270 (' + t['5 idee l\'anno'].base + ')');
check(t['Scenario PIH'].base === 1952, 'base Scenario PIH = 1952 (' + t['Scenario PIH'].base + ')');

// ogni parametro tocca davvero il modello in almeno uno scenario, tranne gli addetti per impresa
// (la domanda limita le imprese prima della manodopera, quindi il valore non entra mai in gioco)
S.PARAMS.forEach(function (p) {
    var moved = S.SCENARIOS.some(function (s) {
        return t[s.name].rows.filter(function (r) { return r.key === p.key; })[0].swing > 0;
    });
    check(moved === (p.key !== 'emp'), p.label + (moved ? ' sposta il risultato' : ' non sposta il risultato'));
});

function top(name) { return t[name].rows[0]; }
check(top('Senza fondatori').key === 'mig', 'senza fondatori: in testa l\'emigrazione di base');
check(top('Scenario PIH').key === 'housing', 'Scenario PIH: in testa il tetto di case disponibili');
check(top('5 idee l\'anno').key === 'housing', '5 idee l\'anno: in testa il tetto di case disponibili');

// la frase dell'issue: l'emigrazione di base fra 8 e 14 sposta il 2056 senza fondatori del 31%
var mig = S.PARAMS[0], zero = S.SCENARIOS[0];
var pct = Math.round(100 * (S.popAt(mig, 0.8, zero) - S.popAt(mig, 1.4, zero)) / 582);
check(pct === 31, 'emigrazione 8-14 sposta il risultato del ' + pct + '%');

process.exit(failed ? 1 : 0);
