# Come si contribuisce

## Rami

| Ramo | A cosa serve |
|---|---|
| `master` | solo stati taggati del modello, quelli citati dagli articoli pubblicati |
| `develop` | integrazione: tutto il lavoro confluisce qui |
| `feature/<nome>` | una issue, un branch, da `develop` |
| `hotfix/<nome>` | correzione urgente di una cifra pubblicata sbagliata, da `master` |

## Il giro completo

```bash
git checkout -b feature/<nome> develop
# lavora, commit che citano l'issue
git checkout develop
git merge --no-ff feature/<nome> -m "Merge feature/<nome>: <descrizione> (#N)"
git push origin develop
gh issue close N --comment "<cosa hai trovato>"
```

I branch **non si cancellano** dopo il merge.

## Rilasci

Ogni stato del modello che ha prodotto articoli pubblicati riceve un tag su
`master`, con note che dicono quali cifre sono cambiate rispetto al tag
precedente e quali articoli vanno riletti di conseguenza.

## Messaggi di commit

Prima riga breve, poi il perché. Esempio:

```
Elasticità posti → migrazione: da valore fisso a intervallo

Il risultato al 2056 dipendeva quasi solo da questo coefficiente, scelto
da noi e mai misurato. Trattarlo come intervallo invece che come numero
sposta la conclusione da «saremo 1.952» a «fra 1.902 e 1.984», che è
quello che i dati permettono davvero di dire.

Relates to #12
```
