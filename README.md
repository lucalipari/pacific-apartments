# pacific-apartments
Sito ufficiale Pacific Apartments Castellaneta Marina

## Modulo «Richiedi informazioni»

Il modulo statico `richiesta-informazioni` usa Netlify Forms. Nell'anteprima locale è possibile verificare la compilazione. La ricezione delle richieste richiede la rilevazione dei moduli attiva sul sito Netlify e un deploy autorizzato che includa questo HTML. Dopo il deploy, controllare che il modulo compaia nel pannello Forms e verificare la ricezione con dati di prova. Configurare una notifica email per il modulo verso `luca.lipari@gmail.com` nel pannello Netlify.

Prima della pubblicazione, completare l'informativa privacy e collegarla al modulo. Il testo in pagina descrive la finalità della richiesta e la trasmissione tramite Netlify Forms. Restano da confermare titolare e recapiti privacy, base giuridica, periodo di conservazione, destinatari ed eventuali trasferimenti dei dati, diritti e modalità per esercitarli.

## Versione multilingue

L'italiano si trova in `index.html`. Le altre lingue sono pagine statiche in
`en/`, `de/`, `fr/`, `nl/` ed `es/`. Per aggiornare i testi, modifica la
pagina italiana e `scripts/translations.tsv`, poi esegui
`python3 scripts/build_languages.py` e salva le pagine generate. Lo script usa
solo la libreria standard di Python. Il deploy statico non richiede un passaggio
di build. Il selettore suggerisce la lingua del browser o la preferenza salvata
e lascia al visitatore la scelta di cambiare pagina.

Le sei pagine inviano lo stesso modulo Netlify Forms, con gli stessi nomi di
modulo e campi. La configurazione delle notifiche resta nel pannello Netlify.
Il widget Hostex mantiene lo snippet originale. Le impostazioni di lingua
dell'interfaccia incorporata dipendono da Hostex.

## SEO e indicizzazione

Lo script `python3 scripts/build_languages.py` rigenera le sei pagine e la sitemap. Ogni pagina ha un URL canonico assoluto, alternati reciproci con `x-default` in italiano, metadati social e dati strutturati `VacationRental`. Lo schema descrive dati della struttura già pubblicati. Non implica l'idoneità ai risultati avanzati di Google.

`robots.txt` consente la scansione ai motori di ricerca e agli agenti di ricerca AI indicati. Chiede a GPTBot, ClaudeBot, CCBot, Google-Extended e Applebot-Extended di non usare i contenuti. Google-Extended e Applebot-Extended sono controlli separati dalla normale indicizzazione e possono riguardare anche funzionalità AI dei rispettivi fornitori. Le direttive dipendono dal rispetto da parte dei crawler e non sono un controllo d'accesso.

La chiave pubblica IndexNow è contenuta nel file `2dcb2825966cb4a42d71ee8b75ef2e0b.txt` alla radice. Dopo un deploy approvato, verificarne la risposta HTTP in produzione e inviare soltanto gli URL pubblicati o aggiornati all'endpoint ufficiale, usando una richiesta POST con `host`, `key`, `keyLocation` e `urlList`. IndexNow segnala modifiche ai motori aderenti e non garantisce l'indicizzazione. La sitemap di produzione è `https://pacific-apartments.it/sitemap.xml`.

- [Protocollo IndexNow](https://www.indexnow.org/documentation)
- [OpenAI, agenti di scansione](https://platform.openai.com/docs/bots)
- [Google, crawler e agenti](https://developers.google.com/search/docs/crawling-indexing/overview-google-crawlers)
