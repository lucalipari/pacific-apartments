# GEO AI V1 — nuova realizzazione, 17 dicembre 2026

Ricostruzione dalla versione main c8ee4d898fa1eca0b556e7cfbdbb00e3ab89a68d, non recupero byte-per-byte dell'anteprima precedente del 15 dicembre.

## Modifiche
- Sei pagine HTML statiche: descrizioni e meta description, dati della villa, undici FAQ native accessibili anche senza JavaScript.
- Schema.org VacationRental/Accommodation: superficie, camere, bagni, capienza, animali, servizi e portali verificati rispetto a quelli già presenti nel sito. I nomi delle amenityFeature riconosciuti da Google sono in inglese; le ulteriori caratteristiche sono descrittive Schema.org, non necessariamente supportate da Google.
- llms.txt: riepilogo sperimentale, con link alle sei pagine ufficiali. Non è un requisito di Google Search e non garantisce indicizzazione o citazioni.
- CSS aggiuntivo limitato al nuovo blocco FAQ. Non si aggiungono immagini, script esterni, cookie, servizi a pagamento o dipendenze.
- Il file scripts/translations.tsv e scripts/seo_metadata.py restano le fonti per rigenerare le sei pagine.
- Non sono stati aggiunti prezzi, recensioni, posti letto per tipologia, superficie del giardino o orari non confermati. La distanza dalla spiaggia è indicata come approssimativa.

## Istruzioni
Dalla radice del repository:
    python3 scripts/build_languages.py
    python3 -m unittest discover -s scripts -p 'test_geo.py'
    python3 -m unittest discover -s scripts -p 'test_indexnow.py'

Il secondo e terzo comando sono collaudi offline. Non inviare IndexNow, non avviare deploy e non unire a main durante la revisione.

Dopo eventuale pubblicazione autorizzata: verificare le sei URL nei tool SEO, la disponibilità del widget Hostex, i moduli, i contatti e la leggibilità su mobile. Controllare i dati strutturati con il validatore Schema.org; l'eventuale visualizzazione avanzata di Google Vacation Rentals richiede ulteriori requisiti e accesso a Hotel Center. Misurare separatamente traffico organico, richieste e citazioni dei motori generativi; nessuna garanzia di posizionamento.

## Riferimenti
- https://developers.google.com/search/docs/appearance/structured-data/vacation-rental
- https://developers.google.com/search/docs/fundamentals/ai-optimization-guide
- https://schema.org/Accommodation
- https://developers.openai.com/api/docs/bots

robots.txt e sitemap.xml restano invariati. In robots.txt la ricerca AI è permessa ai bot già selezionati e i crawler di addestramento già bloccati restano bloccati. Le regole privacy, il comportamento di Hostex, i pagamenti, Netlify Forms e l'automazione IndexNow non vengono modificati.
