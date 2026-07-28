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
| Elasticità posti di lavoro → saldo migratorio | stima | è il parametro che regge il risultato |

## Riproducibilità

I numeri pubblicati negli articoli sono agganciati a test che falliscono, dicendo
quale cifra è rimasta indietro, se qualcuno ricalibra senza aggiornare i testi.

## Licenza dei dati di terzi

Dati geografici © OpenStreetMap contributors, licenza ODbL. Dati demografici ISTAT.
