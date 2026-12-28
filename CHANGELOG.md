# Storia delle versioni

Il formato segue [Keep a Changelog](https://keepachangelog.com/it/1.1.0/).
Le versioni hanno il significato descritto in `CONTRIBUTING.md`: quello che conta
è se le **cifre pubblicate** cambiano.

## Non rilasciato

### Cambiato: le cifre pubblicate
`borgo/sim_model.js` è ora la versione del sito scritta in `SOURCE`: parte dai dati ISTAT del 1° gennaio 2026
(1.591 abitanti e la piramide per età vera, non più la stima di 1.597), con 8 partenze nette l'anno e una fascia
più larga (partenze da 1 a 15). Il termine posti → migrazione resta 0,55 persone l'anno per posto.

| Scenario | Popolazione 2056 | Fascia | Prima (0.1.0) |
|---|---|---|---|
| Zero founder | 643 | 431-922 | 582 |
| 1 idea/anno | 771 | 500-1.023 | 708 |
| 1 Pre-Seed/anno | 810 | 535-1.052 | 744 |
| 1 Seed/anno | 851 | 574-1.082 | 786 |
| 5 idee/anno | 1.310 | 1.138-1.488 | 1.270 |
| Scenario PIH | 1.968 | 1.894-2.042 | 1.952 |

Senza fondatori il paese si dimezza nel 2052 (prima nel 2050).

### Aggiunto
- `SOURCE` e `tools/importa_dal_sito.sh`: i file del modello e dello studio si copiano dal sito a un commit preciso,
  con l'impronta di ognuno; `tests/test_source.py` fallisce se un file copiato viene cambiato a mano
- `studio/`: filtro di Kalman, prova sul passato e simulazione per abitanti, con i risultati in `studio/risultati/`;
  `make studio` li rifà, `tests/test_studio.py` ne controlla i numeri
- `dati/istat/`: le righe di Pescopagano dei file ISTAT, con tabella, data, licenza CC BY 4.0 e impronta;
  `tests/test_dati_istat.py` controlla che i modelli usino questi numeri
- `tests/test_modello_studio.py`: il modello in Python dello studio dà gli stessi abitanti del sito
- `tests/jobs_k.js`: quello che il modello dà contando un posto di lavoro una volta sola (interruttore spento)
- `tests/published_figures.js` aggancia anche le fasce, i numeri del racconto in home e il riquadro di validazione
- `requirements.txt` con versioni fisse e `Makefile` (`make test`, `make studio`)
- `README.md` riscritto per chi non programma, in italiano e in inglese
- `borgo/sensitivity.js`: analisi di sensibilità a un parametro alla volta (±20%) sulla popolazione 2056, con la fonte di
  ogni parametro (misurato, letteratura, scelto da noi); `tests/sensitivity.js` aggancia la classifica al modello (#4)

### Cambiato
- `borgo/sensitivity.js` segue il nuovo modello: in testa, senza fondatori, ora c'è la mortalità (20%), poi le
  partenze di base (18%)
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
