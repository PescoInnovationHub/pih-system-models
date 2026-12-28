# Lo studio: filtro di Kalman, prova sul passato, due modelli a confronto

Gli script in `kalman/` vengono dal repository del sito, copiati senza modifiche (commit e impronte in `../SOURCE`).
Si rieseguono tutti con `make studio` (circa 4 minuti); quello che stampano finisce in `risultati/`, e
`tests/test_studio.py` controlla ogni numero di questa pagina. Il caso ha un seme fisso: 1 per il filtro,
6935 per la simulazione per abitanti. Nessun abitante simulato è una persona vera: si parte solo dai conteggi
ISTAT per età e sesso (`../dati/istat/`).

| Script | Che cosa fa | Risultato |
|---|---|---|
| `kalman/data.py` | dati ISTAT 2002-2026 di Pescopagano: piramidi, nati, morti, iscritti, cancellati | controllati da `tests/test_dati_istat.py` |
| `kalman/model.py` | il modello del sito senza imprese nuove, in Python | `tests/test_modello_studio.py`: stessi abitanti del sito, scarto massimo 1 |
| `kalman/ekf.py` | filtro di Kalman esteso: ogni anno confronta il modello con nati, morti, spostamenti e piramide ISTAT | `risultati/ekf_backtest.txt` |
| `kalman/final.py` | stime di oggi e futuro senza interventi | `risultati/final.txt` |
| `kalman/corner_backtest.py` | prova sul passato della fascia semplificata del sito | `risultati/corner_backtest.txt` |
| `kalman/agents.py` | simulazione di ogni abitante, per controllare il modello che conta per età | `risultati/agents.txt` |
| `kalman/migration_by_age.py` | chi cambia residenza, età per età, e il grafico `chi-parte-e-chi-torna.png` | `risultati/migration_by_age.txt` |

## Che cosa stima oggi il filtro

| | stima | incertezza |
|---|---|---|
| Partenze nette l'anno | 9,6 | ± 4,9 |
| Fecondità rispetto al modello | 0,93 | ± 0,15 |
| Mortalità rispetto al modello | 0,98 | ± 0,07 |
| Coppie fertili nel 2026 | 167 | ± 13 |

Abitanti al 1° gennaio, senza interventi. Mediana e, tra parentesi, l'intervallo in cui cadono 8 casi su 10.

| anno | contare per età (filtro) | simulare ogni abitante |
|---|---|---|
| 2031 | 1.432 (1.378-1.483) | 1.430 (1.381-1.484) |
| 2036 | 1.263 (1.154-1.370) | 1.270 (1.149-1.365) |
| 2046 | 916 (716-1.203) | 912 (598-1.173) |
| 2052 | 715 (531-1.153) | 714 (256-1.137) |

(`final.py` e `agents.py` estraggono a caso in modo diverso: per il filtro `final.py` dà 1.431, 1.263, 915 e 715.)

## La prova sul passato

Si parte da ogni anno tra il 2008 e il 2021 con i soli dati noti allora e si guarda la previsione a 5 e a 10 anni:
23 casi, che si sovrappongono e quindi valgono meno di 23 prove indipendenti.

- **Filtro:** il numero vero sta nella fascia dell'80% in 20 casi su 23. Errore medio 1,7% a 5 anni e 4,6% a 10,
  quasi sempre per eccesso: a 10 anni il filtro è stato ottimista.
- **Fascia semplificata del sito** (partenze ± 7 attorno alla stima del filtro, fecondità × 0,85 e × 1,15):
  19 casi su 23. Con ± 5 sarebbero 15.

Partenze dal 2010 e dal 2015, abitanti e nati veri contro le due previsioni:

| partenza | anno | abitanti veri | contare per età | simulare ogni abitante |
|---|---|---|---|---|
| 2010 | 2015 | 1.950 | 1.954 (1.902-2.006) | 1.944 (1.877-1.990) |
| 2010 | 2020 | 1.777 | 1.854 (1.732-1.963) | 1.828 (1.690-1.924) |
| 2010 | 2026 | 1.591 | 1.725 (1.491-1.932) | 1.678 (1.442-1.852) |
| 2015 | 2020 | 1.777 | 1.817 (1.768-1.868) | 1.817 (1.768-1.864) |
| 2015 | 2026 | 1.591 | 1.624 (1.505-1.758) | 1.622 (1.503-1.731) |

| nati | contare per età | simulare ogni abitante | nati veri |
|---|---|---|---|
| 2010-2025 | 197 | 151 | 161 |
| 2015-2025 | 119 | 96 | 91 |

Il modello che conta per età prevede il 22% (2010-2025) e il 31% (2015-2025) di nati in più di quelli veri. La causa sono le coppie: lì una coppia esce
dall'età fertile solo con una probabilità fissa dell'8% l'anno, mai perché lei compie 50 anni. Nel 2036 conta 120
coppie fertili, la simulazione per abitanti 68.

## Chi cambia residenza

Coorti di cinque anni, somma di 20 anni, persone (meno = più uscite che entrate):

| età alla fine | 2002-2022 | 2006-2026 |
|---|---|---|
| 30-34 | -89 | -71 |
| 50-64 | +19 | +32 |
| tutte le età | -155 | -172 |

Si cambia residenza soprattutto a 30-34 anni; tra 50 e 64 anni qualcuno torna. L'anagrafe registra il cambio di
residenza, non il giorno della partenza. Tabella completa in `risultati/migration_by_age.txt`.

## Dove studio e sito non danno lo stesso numero

Sono gli stessi conti con impostazioni diverse. Non abbiamo scelto quale tenere: i test agganciano tutte e due,
e diranno quando una delle due cambia.

| | sito (cifre pubblicate) | studio |
|---|---|---|
| Partenze nette di base | 8 l'anno | 9,6 ± 4,9 (filtro sui dati ISTAT di oggi) |
| Chi parte, per età | curva teorica, picco a 20-24 anni | curva misurata, picco a 30-34 (il filtro); teorica (la simulazione per abitanti) |
| Abitanti nel 2036, senza interventi | 1.277 (1.197-1.357) | 1.263 (1.154-1.370) |
| Abitanti nel 2052, senza interventi | 771 (550-1.000) | 715 (531-1.153) |
| Serie storica 2001-2017 | cifre pubblicate prima della ricostruzione ISTAT | ricostruzione ISTAT (`../dati/istat/FONTI.md`) |

La correzione delle coppie, che toglierebbe una coppia dall'età fertile quando lei compie 50 anni, non è ancora
né nel sito né nel filtro. Quando arriva, si rilancia `tools/importa_dal_sito.sh` e poi `make tutto`.

---

# The study (English)

The scripts in `kalman/` are copied unchanged from the site repository (commit and checksums in `../SOURCE`).
`make studio` reruns them (about 4 minutes) and writes their output to `risultati/`; `tests/test_studio.py` checks
every number above. Random draws use fixed seeds (1 for the filter, 6935 for the person-by-person simulation).

- **Filter today:** 9.6 ± 4.9 net departures a year. No intervention: 1,263 residents in 2036 (80% range
  1,154-1,370), 715 in 2052 (531-1,153).
- **Test on the past:** the filter's 80% range held the real population in 20 of 23 cases; the site's simplified
  band in 19 of 23. Births 2010-2025: 197 predicted by the counts model, 151 by the person-by-person simulation,
  161 real. The gap comes from couples, which never leave fertile age in the counts model.
- **Who moves:** mostly at 30-34; some return at 50-64.
- **Study and site differ** (table above): the site uses 8 departures a year and the theoretical age curve, the
  filter 9.6 and the measured curve. We did not pick one; both are pinned by tests.
