# Dati ISTAT di Pescopagano

Codice ISTAT del comune: **076058** (il 076059 è Picerno). Ogni file qui è un ritaglio: le sole righe di
Pescopagano di un file ufficiale ISTAT, senza altre modifiche. `tools/estrai_istat.py` rifà i ritagli dai file
originali; `SHA256SUMS` ha l'impronta degli originali e dei ritagli; `tests/test_dati_istat.py` controlla che i
numeri usati dai modelli siano questi.

**Licenza:** Creative Commons Attribuzione 4.0 (CC BY 4.0), come dicono le [note legali ISTAT](https://www.istat.it/note-legali/)
(lette il 28/12/2026). Chi riusa questi dati deve citare «Fonte: ISTAT».

| Ritaglio | Tabella ISTAT | File originale | Data del file nell'archivio ISTAT | Scaricato |
|---|---|---|---|---|
| `posas_2019_076058.csv` ... `posas_2026_076058.csv` | Popolazione residente per età, sesso e stato civile al 1° gennaio (POSAS), anni 2019-2026 | `https://demo.istat.it/data/posas/POSAS_<anno>_it_076_Potenza.zip` | 2019-2021: 17/08/2022; 2022: 20/12/2022; 2023: 18/12/2023; 2024: 10/12/2024; 2025: 19/01/2026; 2026: 14/12/2026 | 28/12/2026 |
| `p2_2019_076058.csv` ... `p2_2025_076058.csv` | Bilancio demografico e popolazione residente al 31 dicembre (P2), anni 2019-2025 | `https://demo.istat.it/data/p2/P2_<anno>_it_076_Potenza.zip` | 2019-2023: 19/02/2026; 2024: 06/03/2026; 2025: 21/12/2026 | 26/12/2026 (2025: 28/12/2026) |
| `rbd_2001_2018_076058.csv` | Ricostruzione del bilancio demografico 2001-2018 (RBD) | `https://demo.istat.it/data/ricostruzione/RBD-Dataset.csv.zip` | 23/01/2023 | 26/12/2026 |
| `ricostruzione_eta_2002_2019_076058.csv` | Ricostruzione della popolazione intercensuaria, popolazione al 1° gennaio per età, 2002-2019 | `https://demo.istat.it/data/ricostruzione/PopolazioneEta-SingolaArea-Comuni.zip` | 08/04/2021 | 26/12/2026 |

Le due ricostruzioni sono file grandi (21 e 88 MB): qui c'è solo il ritaglio, l'impronta dell'originale è in
`SHA256SUMS`.

## Dove finiscono questi numeri

| Numero | Dove si usa | Da quale ritaglio |
|---|---|---|
| 1.591 abitanti al 1° gennaio 2026 | `borgo/sim_model.js` (partenza), `studio/kalman/data.py` | `posas_2026`, e `p2_2025` (popolazione al 31 dicembre 2025) |
| Piramide per età e sesso al 1° gennaio 2026, 18 fasce | `MAL0`, `FEM0` in `borgo/sim_model.js`; `PYR[2026]` in `data.py` | `posas_2026` |
| Piramidi 2019-2026 | `PYR` in `data.py` | `posas_<anno>` |
| Piramidi 2002-2018 | `PYR` in `data.py` | `ricostruzione_eta` |
| Nati, morti, iscritti, cancellati 2002-2018 | `BIRTHS`, `DEATHS`, `MOVES` in `data.py` | `rbd` |
| Nati, morti, iscritti, cancellati, aggiustamento statistico 2019-2025 | `BIRTHS`, `DEATHS`, `MOVES`, `ADJUSTMENT` in `data.py` | `p2_<anno>` |
| Curva delle partenze per età misurata (`MIGW_MEASURED`) | `borgo/sim_model.js` (spenta), `studio/kalman/model.py` | calcolata da `studio/kalman/migration_by_age.py` sulle piramidi e sui bilanci qui sopra |
| Serie storica al 31 dicembre 2001-2025 (`REAL_POP`) | `borgo/sim_model.js` | dal 2018 coincide con `rbd` e `p2`; dal 2001 al 2017 è diversa in 16 anni su 17, vedi sotto |

## Che cosa non coincide

- **La serie storica del sito, 2001-2017.** `REAL_POP` in `borgo/sim_model.js` usa ancora le cifre pubblicate
  prima della ricostruzione intercensuaria ISTAT. Dove è diversa, lo scarto va da 1 a 11 persone (per esempio 1.910 a
  fine 2015, dove l'ISTAT oggi dice 1.905). Il test elenca ogni anno diverso. Le proiezioni non la usano: partono
  dalla piramide del 2026, che coincide. La pagina della simulazione la usa per il ritmo del declino stimato
  (-27,3 abitanti l'anno) e per la frase «circa 32 residenti in meno l'anno»: con le cifre ISTAT di oggi
  (1.905 a fine 2015) sarebbero 31.
- `data.py` ha anche stranieri residenti (`FOREIGN`) e famiglie (`HOUSEHOLDS_31DEC`): nessun modello li usa e qui
  non sono ricontrollati.
