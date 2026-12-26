# Storia delle versioni

Il formato segue [Keep a Changelog](https://keepachangelog.com/it/1.1.0/).
Le versioni hanno il significato descritto in `CONTRIBUTING.md`: quello che conta
è se le **cifre pubblicate** cambiano.

## Non rilasciato

### Aggiunto
- `borgo/sensitivity.js`: analisi di sensibilità a un parametro alla volta (±20%) sulla popolazione 2056, con la fonte di
  ogni parametro (misurato, letteratura, scelto da noi); `tests/sensitivity.js` aggancia la classifica al modello (#4)
- `borgo/jobs_retention.js`: il coefficiente posti → migrazione (0,55 l'anno per posto) confrontato con un tetto dai
  dati ISTAT (Conza contro Pescopagano: al massimo 0,047) e con la forma a stock (0,5-1,4 persone per posto, letteratura);
  `tests/jobs_retention.js` aggancia i numeri al modello (#5)
- `borgo/jobs_retention.js`: forma a livello (popolazione senza posti + k × posti, ogni anno), con 2036, 2046 e 2056
  per i tre scenari; la forma a variazione resta solo come limite basso (#5)
- nessuna cifra pubblicata cambia: `sim_model.js` resta identico a quello in produzione

### Cambiato
- il repository vive nell'organizzazione `PescoInnovationHub`; i vecchi collegamenti continuano a funzionare
- `LICENSE` contiene solo il testo MIT, così GitHub e gli altri strumenti la riconoscono; le licenze dei dati sono in
  `DATA-LICENSES.md`
- le regole di rilascio parlano di `main`, il nome vero del ramo

## 0.1.0 — 28 luglio 2026

Primo stato pubblicato del modello del borgo.

### Aggiunto
- modello demografico ed economico di Pescopagano, copiato senza modifiche da come gira in produzione
- pianta del paese da OpenStreetMap: 743 edifici, 140 strade, entro 1.100 m dal centro
- test che aggancia le sei cifre pubblicate negli articoli al codice che le produce
- mappa di cosa è osservabile e cosa non lo è, per il filone webapp

### Cifre pubblicate a questa versione

| Scenario | Popolazione 2056 |
|---|---|
| Zero founder | 582 |
| 1 idea/anno | 708 |
| 1 Pre-Seed/anno | 744 |
| 1 Seed/anno | 786 |
| 5 idee/anno | 1.270 |
| Scenario PIH | 1.952 |

Condizione iniziale: 1.597 abitanti al 1° gennaio 2026, stima ISTAT.
