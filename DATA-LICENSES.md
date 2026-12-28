# Licenze dei dati

Il codice di questo repository è open source con licenza [MIT](LICENSE). I dati non sono nostri e restano sotto la
licenza di chi li pubblica.

| Dato | File | Titolare | Licenza |
|---|---|---|---|
| Edifici e strade di Pescopagano | `borgo/pescopagano_osm.json` | © OpenStreetMap contributors | [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) |
| Popolazione, nati, morti, spostamenti, età di Pescopagano (076058) | `dati/istat/*.csv`; valori in `borgo/sim_model.js` e `studio/kalman/data.py` | ISTAT | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.it), secondo le [note legali ISTAT](https://www.istat.it/note-legali/) (lette il 28/12/2026) |

Chi riusa la mappa deve citare «© OpenStreetMap contributors» e, se pubblica una versione modificata del database,
usare la stessa licenza ODbL. Chi riusa i dati demografici deve citare «Fonte: ISTAT». I file in `dati/istat/` sono le sole righe di Pescopagano
dei file ISTAT originali, senza altre modifiche: elenco, date e impronte in `dati/istat/FONTI.md`.
