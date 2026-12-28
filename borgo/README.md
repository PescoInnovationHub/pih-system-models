# Il borgo

`sim_model.js` è il modello del sito, copiato senza modifiche con `tools/importa_dal_sito.sh`: è lo stesso codice
che produce le cifre della pagina della simulazione. Il commit del sito da cui viene e la sua impronta sono in
`../SOURCE`; `tests/test_source.py` fallisce se qualcuno lo cambia a mano.

`pescopagano_osm.json` è la pianta del paese usata dalla vista 3D: 743 edifici e
140 strade entro 1.100 m dal centro, da OpenStreetMap (ODbL), proiettati in metri
e semplificati con Douglas-Peucker. Le altezze non ci sono: OSM non riporta
`building:levels` per nessuno degli 871 edifici del paese, quindi nel rendering
sono stimate dalla superficie.

## Rieseguire

```bash
node -e "
global.window = {};
require('./borgo/sim_model.js');
const M = window.PescoSim;
for (const [name, o] of [['Zero founder', {}], ['Scenario PIH', {events:true, supp:8, cap:6, svc:8}]])
  console.log(name, M.project(o, false).pop[30]);
"
```

Attese: 643 e 1968 abitanti al 2056. Se cambiano, le pagine vanno rilette. Tutte le cifre pubblicate:
`node tests/published_figures.js`.

## Due interruttori, spenti

Il modello contiene già due cambi che il sito non usa ancora per le cifre pubblicate:

- `migCurve: 'measured'`: la curva delle partenze per età misurata sui dati ISTAT 2002-2026 (picco a 30-34 anni,
  rientri a 50-64), al posto di quella teorica (picco a 20-24);
- `jobsK`: un posto di lavoro tiene `k` persone in più in paese, una volta sola, invece di 0,55 persone in più
  ogni anno per sempre. `tests/jobs_k.js` aggancia quello che il modello dà con `k` = 0,5, 1 e 1,4.

## Quale numero regge il risultato

```bash
node borgo/sensitivity.js   # tornado a ±20%, tre scenari pubblicati
node tests/sensitivity.js   # la classifica agganciata al modello
```

Al 2056, muovendo un parametro alla volta del 20%:

- **senza fondatori** contano la mortalità (20%), le partenze di base (18%) e la fecondità (16%);
- **con fondatori** (5 idee l'anno, Scenario PIH) conta prima di tutto il tetto di case disponibili,
  2.200 abitanti, scelto da noi: sposta lo Scenario PIH di 696 abitanti (35%). Seguono chiusure,
  posti e passaggi fra stadi delle startup e il termine posti → migrazione, tutti scelti da noi.

La banda pubblicata (`UNCERTAINTY`) muove solo partenze di base (da 1 a 15 l'anno) e fecondità: negli scenari
con fondatori non contiene i parametri che pesano di più.
