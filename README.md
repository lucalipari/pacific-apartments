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
