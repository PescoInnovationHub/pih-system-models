# pih-system-models

Modelli dei sistemi del **Pesco Innovation Hub**, scritti come sistemi dinamici a
tempo discreto stocastici in forma di stato.

Due filoni, che non vanno mescolati.

## 1. Il borgo

Popolazione, imprese, servizi, incontri e natalità di **Pescopagano** (PZ, Basilicata).

```
x(k+1) = f(x(k), u(k)) + w(k)
```

- **stato**: popolazione per fascia d'età, uomini e donne fertili, coppie, imprese attive, propensità all'incontro, servizi aperti
- **ingressi**: founder attratti, qualità del supporto, capitale, servizi e luoghi d'incontro
- **rumore**: nascite e incontri come processi di Poisson
- **passo**: un anno, orizzonte 60

Metodo delle componenti di coorte (lo standard ISTAT, Eurostat e Nazioni Unite),
funzione di accoppiamento a media armonica per le unioni, catena di Markov per gli
stadi delle startup, Monte Carlo per la banda di incertezza, filtro di Kalman per
stimare il ritmo reale del declino dalla serie storica.

## 2. La webapp

La piattaforma stessa come sistema: visitatori, attenzione, iscritti, membri
attivi, contenuti pubblicati.

- **stato**: visitatori distinti, attenzione (scroll e tempo), membri attivi, contenuti, iscritti
- **ingressi**: pubblicazioni, campagne, notifiche, modifiche di UX, eventi
- **rumore**: variabilità del traffico e stagionalità
- **passo**: una settimana

Gli ingressi sono governati da una squadra di agenti AI: parte dello studio è
misurare la qualità di quel servizio, non solo il suo effetto.

## Cosa è dato e cosa è stima

Ogni modello dichiara, per ciascuna grandezza, se è **dato reale**, **stima** o
**convenzione narrativa**. Esempi dal primo filone:

| Grandezza | Natura | Fonte |
|---|---|---|
| Piramide d'età al 1/1/2026 | dato reale | ISTAT, proiettata di un anno |
| Serie storica 2001-2025 | dato reale | ISTAT |
| Sagome degli edifici | dato reale | OpenStreetMap, ODbL |
| Altezze degli edifici | stima | derivate dalla superficie: OSM non le riporta |
| Ordine di spegnimento delle case | convenzione | la periferia prima del centro |
| Elasticità posti di lavoro → saldo migratorio | stima | scelta da noi, mai misurata: sposta lo Scenario PIH dell'8% (issue #4) |
| Case disponibili (tetto di 2.200 abitanti) | stima | scelta da noi: è il numero che regge di più gli scenari con fondatori (issue #4) |

## Riproducibilità

I numeri pubblicati negli articoli sono agganciati a test che falliscono, dicendo
quale cifra è rimasta indietro, se qualcuno ricalibra senza aggiornare i testi.

## Licenza

Il codice è open source con licenza [MIT](LICENSE): si può usare, modificare e ridistribuire, anche a scopo
commerciale, citando gli autori. I dati di OpenStreetMap e ISTAT hanno la loro licenza: vedi
[DATA-LICENSES.md](DATA-LICENSES.md).

## Lo studio in corso

«Capire Pescopagano» (dicembre 2026 - aprile 2027) chiede chi parte, chi resta e che cosa può invertire la rotta. Gli
studi in lavorazione stanno nel repository del sito dell'Hub; qui arrivano quando sono verificati, con i dati ISTAT del
2025 (1.591 abitanti). La versione 0.1.0 parte ancora dalla stima di 1.597.
