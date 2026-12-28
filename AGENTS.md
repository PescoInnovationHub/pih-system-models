# Istruzioni per gli agenti

Questo file è il primo che devi leggere. Dice **cosa fa questo repository** e
**come si lavora dentro**, perché il lavoro qui è ricerca e sviluppo: procede per
domande, non per compiti.

## Cosa fa questo repository

Contiene i modelli dei sistemi del Pesco Innovation Hub e il codice che li rende
riproducibili. Non contiene il sito: il sito sta in `PescoInnovationHub/alpha_hub`.
Qui stanno il modello, la calibrazione, le sonde di stima e i test che legano le
cifre pubblicate al codice che le produce.

Da ogni studio nascono tre cose, sempre:

1. **un modello** in forma di stato, con variabili, ingressi, rumore e orizzonte dichiarati;
2. **il codice** che chiunque può rieseguire per ottenere le stesse cifre;
3. **una collezione di articoli** sul sito, categoria Learning, che lo spiegano a più livelli.

## Come si gestisce il lavoro

Il lavoro si governa **dalle milestone e dalle issue di GitHub**, non da liste
locali. Prima di iniziare qualsiasi cosa:

```bash
gh issue list --milestone "<milestone>" --state open
gh issue view <numero>
```

Regole, in ordine di importanza:

1. **Prima l'issue.** Se non c'è, creala. Una domanda di ricerca è una issue, con
   dentro cosa vuoi sapere e come farai a dire se la risposta regge.
2. **Un branch per issue**, dal ramo `develop`, con nome `feature/<breve-nome>`.
3. **Il commit cita l'issue**: `Closes #N` o `Relates to #N`, e spiega il *perché*,
   non il *cosa*: il cosa si legge nel diff.
4. **Merge in `develop` con `--no-ff`**, mai in fast forward, e il branch non si
   cancella: la storia di uno studio è parte dello studio.
5. **`main` porta solo versioni taggate**: un tag per ogni stato del modello che
   ha prodotto articoli pubblicati, così ogni articolo può puntare a un commit preciso.
6. **Chiudi l'issue** con un commento che dice cosa hai trovato, anche quando la
   risposta è «non regge». Un risultato negativo chiude la domanda come uno positivo.

## Come avanza la ricerca

Non si aggiungono parametri per far tornare i conti. Se un numero non torna, si
guarda prima se la grandezza è **osservabile** con i dati che abbiamo: molte
conclusioni sbagliate nascono da uno stato che nessuno stava misurando, non da un
modello sbagliato.

Prima di concludere qualcosa, chiediti nell'ordine:

- questa grandezza la sto **misurando** o la sto **inferendo**?
- se la sto inferendo, da cosa, e quel dato quanto è rumoroso?
- il risultato dipende da un parametro che ho scelto io? Di quanto cambia se lo muovo?
- come farebbe qualcuno a **falsificare** questa conclusione?

L'analisi di sensibilità non è un passaggio finale: è il modo in cui si capisce
quale parametro merita di essere misurato meglio.

## Cosa non si fa

- non si promette il futuro nei testi, si descrive quello che c'è;
- non si spaccia una stima per un dato, mai, nemmeno quando è comoda;
- non si pubblica una cifra senza il test che la aggancia al modello;
- non si mescolano i due filoni: il borgo e la webapp sono sistemi diversi.

## Struttura

```
borgo/     il modello demografico ed economico di Pescopagano (sim_model.js copiato dal sito)
studio/    filtro di Kalman, prova sul passato, simulazione per abitanti (copiati dal sito) e risultati
dati/      i ritagli dei file ISTAT, con fonte, data e impronta
webapp/    le sonde di stima sulla dinamica della piattaforma
tests/     i test che agganciano le cifre pubblicate al modello
tools/     importa_dal_sito.sh (copia i file dal sito a un commit), estrai_istat.py, rifai_studio.py
SOURCE     il commit del sito da cui vengono i file copiati

I file elencati in SOURCE non si modificano qui: si correggono nel sito e si rilancia
tools/importa_dal_sito.sh. Poi make test e make studio.
```
