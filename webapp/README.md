# La webapp

Sonde di stima sulla dinamica della piattaforma. Lo stato si legge dai modelli
`analytics` del sito (`PageView`, `VisitorSession`, `MediaInteraction`,
`PageEngagement`); qui stanno gli script che lo stimano e lo mettono alla prova.

## Stato osservabile, e stato che non lo è

| Grandezza | Osservabile | Con cosa |
|---|---|---|
| Visitatori distinti | sì | `PageView`, per IP |
| Origine del traffico | sì | referrer, raggruppato |
| Attenzione (scroll, tempo) | sì, **da luglio 2026** | `PageEngagement` |
| Click sulle CTA | sì, **se il pulsante è strumentato** | `MediaInteraction` |
| Iscrizioni attribuite a una campagna | no | manca il legame fra visita e iscrizione |
| Qualità percepita del contenuto | no | proxy: profondità di lettura |

La riga sulle CTA non è teorica: il pulsante principale della pagina evento è
rimasto non strumentato per settimane, e i suoi zero click sono stati letti come
«la pagina non converte». Uno stato non osservabile non produce dati mancanti,
produce conclusioni sbagliate.

## Prossimo passo

Stima della dinamica settimanale con filtro di Kalman sulla serie delle visite,
separando l'inerzia dall'effetto degli ingressi. Lo stesso strumento già usato
sul borgo per stimare il ritmo del declino dalla serie ISTAT.
