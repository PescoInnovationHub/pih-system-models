# Il borgo

`sim_model.js` è il modello che gira in produzione sul sito, copiato qui senza
modifiche: è la stessa riga di codice che produce le cifre degli articoli.

`pescopagano_osm.json` è la pianta del paese usata dalla vista 3D: 743 edifici e
140 strade entro 1.100 m dal centro, da OpenStreetMap (ODbL), proiettati in metri
e semplificati con Douglas-Peucker. Le altezze non ci sono: OSM non riporta
`building:levels` per nessuno degli 871 edifici del paese, quindi nel rendering
sono stimate dalla superficie.

## Rieseguire

```bash
node -e "
global.window = {};
require('./sim_model.js');
const M = window.PescoSim;
for (const [name, o] of [['Zero founder', {}], ['Scenario PIH', {events:true, supp:8, cap:6, svc:8}]])
  console.log(name, M.project(o, false).pop[30]);
"
```

Attese: 582 e 1952 abitanti al 2056. Se cambiano, gli articoli vanno riletti.

## Quale numero regge il risultato

```bash
node borgo/sensitivity.js   # tornado a ±20%, tre scenari pubblicati
node tests/sensitivity.js   # la classifica agganciata al modello
```

Al 2056, muovendo un parametro alla volta del 20%:

- **senza fondatori** contano l'emigrazione di base (23%), la mortalità (22%) e la fecondità (16%);
- **con fondatori** (5 idee l'anno, Scenario PIH) conta prima di tutto il tetto di case disponibili,
  2.200 abitanti, scelto da noi: sposta lo Scenario PIH di 691 abitanti (35%). Seguono chiusure,
  posti e passaggi fra stadi delle startup e l'elasticità posti → migrazione, tutti scelti da noi.

La banda pubblicata (`UNCERTAINTY`) muove solo emigrazione e fecondità: negli scenari con fondatori
non contiene i parametri che pesano di più.

## Quante persone trattiene un posto di lavoro (issue #5)

```bash
node borgo/jobs_retention.js   # tetto dai dati ISTAT e scenari con un coefficiente che regge
node tests/jobs_retention.js   # i numeri agganciati al modello
```

Il coefficiente 0,55 entra nel saldo migratorio **ogni anno, per ogni posto esistente**: 100 posti
aperti portano 55 persone l'anno, finché ci sono case. Per questo il tetto di case pesa tanto: è
l'unica cosa che lo ferma (Scenario PIH senza tetto: 6.196 abitanti al 2056).

- **Dati ISTAT, Conza contro Pescopagano (2002-2025)**: Conza, con almeno 216 posti nella zona
  industriale, ha 243 persone di saldo in più. Con 0,55 l'anno ne avrebbe 2.851. Tetto: 0,047
  persone l'anno per posto, cioè circa 1,1 persone per posto se la popolazione segue il livello dei posti.
- **Letteratura** (Bartik 1991; Decressin e Fatás 1995; famiglie di circa 2,2 persone): 0,5-1,4
  persone per posto, nel livello, non ogni anno.
- **Non è misurabile** con questi dati: Teora fa meglio di Conza (345 persone in più) senza zona
  industriale, quindi gli arrivi non dipendono solo dai posti. I numeri sopra sono un tetto, non una stima.

Con 0,5-1,4 persone per posto lo Scenario PIH al 2056 scende da 1.952 a 652-700 (799 col tetto ISTAT
sul coefficiente annuo); senza fondatori resta 582. `sim_model.js` non cambia: decidere se cambiare
le cifre pubblicate spetta a chi approva.
