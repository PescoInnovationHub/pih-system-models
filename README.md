# pih-system-models

Il modello con cui il sito del **Pesco Innovation Hub** simula la popolazione di **Pescopagano** (PZ, Basilicata),
i dati ISTAT da cui parte e i conti dello studio che lo mette alla prova. Chiunque può rifare i conti e ottenere
gli stessi numeri del sito.

[English below](#english)

## Che cosa serve

- **Node 20** per il modello del sito;
- **Python 3.11** o più recente per lo studio, con due librerie (`requirements.txt`: numpy e scipy, versioni fisse);
- `make`, e circa 5 minuti. Dopo l'installazione non serve la rete.

## Rifai i conti in tre comandi

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
make test      # pochi secondi: le cifre del sito, i dati ISTAT, i file copiati
make studio    # circa 4 minuti: riesegue lo studio e ricontrolla le sue tabelle
```

Se un numero non è quello pubblicato, il test lo dice e si ferma. Per esempio: il modello parte da **1.591
abitanti** al 1° gennaio 2026 (dato ISTAT). Se non cambia nulla, nel 2052 ne conta **771**, con una fascia da 550 a
1.000; con venti persone l'anno che aprono un'impresa in paese, **1.768**. Lo controlla `tests/published_figures.js`.

## Che cosa c'è dentro

| Cartella | Che cosa contiene |
|---|---|
| `borgo/` | `sim_model.js`, il modello del sito copiato senza modifiche, e l'analisi di sensibilità |
| `studio/` | filtro di Kalman, prova sul passato, simulazione di ogni abitante; i risultati in `studio/risultati/` |
| `dati/istat/` | le righe di Pescopagano dei file ISTAT, con fonte, data e impronta |
| `tests/` | i test che agganciano ogni cifra pubblicata al codice che la produce |
| `tools/` | `importa_dal_sito.sh` copia di nuovo i file dal sito; `estrai_istat.py` rifà i ritagli ISTAT |
| `SOURCE` | il commit del sito da cui vengono i file copiati, con l'impronta di ognuno |

## Da dove vengono i numeri

| Numero | Che cos'è | Fonte |
|---|---|---|
| 1.591 abitanti al 1° gennaio 2026 | dato reale | ISTAT, bilancio demografico 2025 e popolazione per età al 1/1/2026 |
| Piramide per età e sesso al 1/1/2026 | dato reale | ISTAT, tabella POSAS 2026 |
| Nati, morti, iscritti e cancellati 2002-2025 | dato reale | ISTAT, ricostruzione 2001-2018 e bilanci 2019-2025 |
| Chi cambia residenza, per età | calcolato da noi sui dati ISTAT | `studio/kalman/migration_by_age.py` |
| 8 partenze nette l'anno (da 1 a 15) | stima | filtro di Kalman sulla serie ISTAT; oggi il filtro dà 9,6 ± 4,9 (vedi `studio/README.md`) |
| Fecondità e mortalità per età | letteratura | tavole generali, livello tarato da noi |
| 120 imprese attive | stima | centro di un intervallo da 95 a 160 |
| 0,55 persone in più ogni anno per ogni posto di lavoro | scelto da noi | mai misurato: è il dubbio più grande (sotto) |
| Case disponibili, tetto di 2.200 abitanti | scelto da noi | è il numero che pesa di più negli scenari con fondatori |
| Sagome degli edifici | dato reale | OpenStreetMap, ODbL |

Licenze dei dati: `DATA-LICENSES.md`. Elenco dei file ISTAT, date e impronte: `dati/istat/FONTI.md`.

## Che cosa non sappiamo

- **Quante persone resta in paese per ogni posto di lavoro.** È il dubbio più grande. Le cifre pubblicate contano
  0,55 persone in più ogni anno per ogni posto, per sempre: cento posti portano 55 persone l'anno finché ci sono
  case. I dati ISTAT di Conza della Campania, che ha una zona industriale, dicono al massimo circa una persona per
  posto, in tutto; la letteratura dice da mezza a una e mezza. Il modello sa già contare un posto una volta sola,
  ma l'interruttore è spento. Acceso, con una persona per posto, lo Scenario PIH nel 2056 passa da 1.968 a 991
  abitanti (da 804 a 1.351 se le persone per posto vanno da mezza a una e mezza). `tests/jobs_k.js` aggancia
  questi numeri.
- **Quante coppie ci sono, e di che età.** La stima di 167 coppie fertili viene dal filtro, non da un dato. Nel
  modello una coppia non esce mai dall'età fertile perché lei compie 50 anni: per questo prevede più nati di quelli
  veri (197 contro 161 dal 2010 al 2025).
- **Chi arriva.** Nel modello gli arrivi sono un saldo; non sappiamo chi torna e perché.
- **Il lungo periodo.** A 25 anni nessuno può verificare. La ripresa con nuove imprese non si può provare sul
  passato: a Pescopagano non è mai arrivata un'ondata di imprese. Gli scenari con fondatori dicono che cosa succede
  se, non che cosa succederà.
- **Studio e sito non usano ancora le stesse impostazioni.** Il sito conta 8 partenze l'anno e una curva per età
  teorica; il filtro dello studio stima 9,6 partenze e usa la curva misurata. Senza interventi, nel 2052, il sito
  dà 771 abitanti, il filtro 715. Le due cifre sono agganciate ai test; la tabella è in `studio/README.md`.

## Il secondo filone: la webapp

`webapp/` descrive la piattaforma stessa come sistema (visitatori, attenzione, iscritti, contenuti, passo di una
settimana). Per ora contiene la mappa di che cosa è osservabile; nessuna cifra pubblicata dipende da qui.

## Aggiornare

Quando il modello del sito cambia: `tools/importa_dal_sito.sh <repository del sito> <commit>`, poi `make test` e
`make studio`. Lo script copia file, non la storia, e si ferma se un file contiene dati che non possono essere
pubblici. Chi contribuisce: `CONTRIBUTING.md`.

## Licenza

Il codice è open source con licenza [MIT](LICENSE). I dati di ISTAT (CC BY 4.0) e di OpenStreetMap (ODbL) hanno la
loro licenza: [DATA-LICENSES.md](DATA-LICENSES.md).

---

<a id="english"></a>
# pih-system-models (English)

The model the **Pesco Innovation Hub** website uses to simulate the population of **Pescopagano** (Basilicata,
Italy), the ISTAT data it starts from, and the study that tests it. Anyone can redo the sums and get the site's
numbers.

## What you need

Node 20; Python 3.11 or newer with `requirements.txt` (pinned numpy and scipy); `make`; about 5 minutes. No network
after the install.

## Redo the sums in three commands

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
make test      # seconds: the site's figures, the ISTAT data, the copied files
make studio    # about 4 minutes: reruns the study and checks its tables
```

A test fails, and names the figure, if any number differs from the published one. Example: the model starts from
**1,591 residents** on 1 January 2026 (ISTAT). If nothing changes, it counts **771** in 2052 (range 550-1,000);
with twenty people a year starting a business in the village, **1,768**.

## Where the numbers come from

Residents, age pyramid, births, deaths and moves are ISTAT data (CC BY 4.0); `dati/istat/FONTI.md` lists each
table, its date and checksum, and `tests/test_dati_istat.py` checks that the models use exactly those values. The
age profile of who moves is computed by us from the same data. The 8 net departures a year are an estimate; the
0.55 people per job per year and the 2,200-resident housing cap are our choices. The model files are copied
unchanged from the site; `SOURCE` holds the site commit and a checksum for each file.

## What we do not know

- **How many people stay for each job.** The biggest doubt. Published figures add 0.55 people every year for every
  job, forever. ISTAT data for a nearby town with an industrial zone suggest at most about one person per job in
  total; the literature says half to one and a half. The model can already count a job once, but the switch is off.
  With it on (one person per job), Scenario PIH in 2056 goes from 1,968 to 991 residents (804-1,351).
- **How many couples there are, and how old.** 167 fertile couples is a filter estimate, not data. In the model a
  couple never leaves fertile age when the woman turns 50, so it predicts more births than happened (197 against
  161, 2010-2025).
- **Who arrives**, and **the long run**: nobody can check 25 years ahead, and a recovery driven by new businesses
  has never happened in Pescopagano, so it cannot be tested on the past.
- **The study and the site do not use the same settings yet**: 8 against 9.6 departures a year, theoretical against
  measured age curve; with no intervention, 771 against 715 residents in 2052. Both are pinned by tests.

## Licence

Code: [MIT](LICENSE). Data: ISTAT (CC BY 4.0) and OpenStreetMap (ODbL), see [DATA-LICENSES.md](DATA-LICENSES.md).
