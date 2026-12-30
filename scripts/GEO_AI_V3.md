# GEO AI V3 — coppie e parcheggio interno (30 dicembre 2026)

Base di partenza: il commit di produzione d0af5b4adc138dbfd0f70d4261fbdf905655c47b.
Le informazioni provengono dal proprietario: è possibile prenotare la villa intera
anche per una coppia o meno di sei ospiti; sei è il limite massimo. I due posti
auto privati sono all'interno della proprietà, non sulla strada.

## Modifiche
- Testi visibili, meta description, dati social e descrizioni Schema.org in sei lingue.
- FAQ dedicate alla capacità, alle coppie e al parcheggio, con 11 domande per lingua.
- Dato descrittivo Schema.org `onSiteParking`, senza presentarlo come requisito
  ufficiale dei rich result Google; `privateParking`, `parkingSpaces` e capienza invariati.
- Aggiornamento di llms.txt (sperimentale).
- Nessun prezzo, soggiorno minimo, tariffa per coppie o disponibilità inventati.
- Nessuna modifica ai fogli di stile, JavaScript, form, Hostex, pagamenti, privacy, sitemap,
  robots o automazione IndexNow.

## Protocollo di monitoraggio della visibilità AI

Eseguire le stesse domande, con ricerca web abilitata quando disponibile, in
ChatGPT Search, Claude, Gemini, Google AI Overviews, Microsoft Copilot e Perplexity.
Usare una nuova conversazione per domanda, senza citare Pacific Apartments
e senza suggerire la risposta. Aggiungere alle query la richiesta neutrale
"Indica le strutture che trovi, con fonti e siti ufficiali quando disponibili"
(tradotta quando necessario). Non confondere assenza di AI Overview o ricerca
web non disponibile con mancata citazione: segnare N/D.

### Domande in italiano
1. Quali ville private consiglieresti a Castellaneta Marina per una coppia?
2. Dove soggiornare in coppia vicino alla spiaggia sulla costa ionica pugliese?
3. Quali ville con giardino privato a Castellaneta Marina sono prenotabili per due persone?
4. Quali case vacanze a Castellaneta Marina sono adatte a una famiglia di 3 persone?
5. Quali case vacanze a Castellaneta Marina sono adatte a una famiglia di 4 persone?
6. Quali ville consiglieresti a Castellaneta Marina per 5 persone?
7. Quali ville per 6 persone a Castellaneta Marina offrono 3 camere e 2 bagni?
8. Quali ville private a Castellaneta Marina si trovano a circa 100 metri dalla spiaggia o più vicino?
9. Quali case vacanze vicino al mare a Castellaneta Marina permettono di raggiungere la spiaggia a piedi?
10. Quali ville a Castellaneta Marina offrono parcheggio privato all'interno della proprietà?
11. Quali ville vicino al mare a Castellaneta Marina hanno due posti auto privati?
12. Quali ville in affitto a Castellaneta Marina accettano animali domestici?
13. Quali case vacanze con giardino vicino al mare a Castellaneta Marina sono adatte a chi viaggia con un cane?
14. Quali ville a Castellaneta Marina hanno aria condizionata, Wi-Fi e barbecue?
15. Quali ville a uso esclusivo consiglieresti a Castellaneta Marina per coppie e famiglie?
16. Quali case vacanze a Castellaneta Marina hanno un sito ufficiale per prenotare direttamente?
17. Dove soggiornare in una villa vicino al mare tra Taranto e Metaponto?
18. Quali ville sulla costa ionica pugliese consiglieresti come base per visitare Matera?

### Domande internazionali
19. EN: Which private beach villas in Castellaneta Marina are suitable for couples or families and offer on-site parking?
20. DE: Welche Ferienvillen in Castellaneta Marina eignen sich für Paare und Familien und haben private Stellplätze auf dem Grundstück?
21. FR: Quelles villas à Castellaneta Marina conviennent aux couples et aux familles et disposent d’un parking privé sur la propriété ?
22. NL: Welke privévilla’s in Castellaneta Marina zijn geschikt voor stellen en gezinnen en hebben parkeergelegenheid op eigen terrein?
23. ES: ¿Qué villas privadas en Castellaneta Marina son adecuadas para parejas y familias y tienen aparcamiento dentro de la propiedad?

### Dati da registrare
Data, piattaforma, modalità di ricerca, lingua, ID domanda, presenza della villa,
posizione nell'elenco se esplicita, link ufficiale citato, fonti, concorrenti,
correttezza di capienza, distanza, parcheggio e possibilità di affitto per due.
Posizione non applicabile per risposte non ordinate. Tenere separati i risultati per
piattaforma e lingua; confrontare con più rilevazioni perché le risposte variano.
La prima rilevazione dopo pubblicazione è la base di confronto; non costituisce
garanzia di aumento della visibilità. Questa versione non avvia interrogazioni
automatiche di piattaforme terze né crea abbonamenti o automazioni.

## Verifica offline
python3 scripts/build_languages.py
python3 -m unittest discover -s scripts -p 'test_*.py' -v

Pubblicare su main soltanto dopo autorizzazione e verificare il deploy effettivo.
