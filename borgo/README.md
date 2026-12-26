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
