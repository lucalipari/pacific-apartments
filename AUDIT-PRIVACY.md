# Audit privacy e cookie di Pacific Apartments

Bozza tecnica e informativa per il titolare Luca Lipari. La revisione riguarda il ramo di anteprima e il codice distribuito dal server statico locale. Le informative tradotte sono generate da `python3 scripts/build_languages.py` e riportano lo stato di bozza.

## Inventario

| Tecnologia o servizio | Risultato dell’ispezione e comportamento previsto |
| --- | --- |
| Cookie propri, analytics, pubblicità | Il codice esaminato non scrive `document.cookie` e non contiene SDK di analytics o pubblicità. In un profilo Chromium nuovo, con server locale, non risultano cookie prima della scelta né dopo il rifiuto. Il controllo locale non copre intestazioni, configurazione o misurazione lato Netlify in produzione. |
| Lingua | `localStorage`, chiave `pacific-preferred-language`, scritta al clic su una lingua. La rilevazione della lingua del browser non scrive questa chiave e non reindirizza. |
| Preferenze per servizi esterni | `localStorage`, chiave `pacific-cookie-preferences`, scritta alla scelta esplicita, anche in caso di rifiuto. Registra due booleani e la versione del meccanismo. Non contiene un identificatore del visitatore. Nessuna scadenza applicativa è impostata per le due chiavi tecniche. Il browser o l’utente può rimuoverle. |
| Netlify e Netlify Forms | Netlify è l’hosting previsto e tratta le richieste HTTP. Il modulo mantiene il nome `richiesta-informazioni`, i campi esistenti, il POST allo stesso sito e l’honeypot. L’invio è iniziato dal visitatore. L’iscrizione facoltativa aggiunge `newsletter-consenso=privacy-v1` solo se selezionata. Il sito non invia newsletter o notifiche in proprio. Le notifiche del modulo si configurano nel pannello Netlify. |
| Hostex | Modulo JavaScript di `hostex.io` e componente incorporato con annuncio `124742`. Entrambi sono caricati solo con consenso Hostex. La revoca ricarica la pagina per terminare il contesto JavaScript del fornitore. Il proxy blocca l’accesso effettivo, quindi cookie, destinazioni secondarie e trattamento del flusso di prenotazione non sono stati rilevati dal vivo. |
| Google Maps | Mappa incorporata con iframe `maps.google.com`, caricata solo con consenso Google Maps. La revoca rimuove l’iframe. I collegamenti esterni alle mappe restano utilizzabili senza opt-in per l’iframe. |
| WhatsApp e portali di prenotazione | WhatsApp, Airbnb, Booking.com e Vrbo sono link esterni. Le pagine non includono i loro SDK, pixel o iframe. Il trattamento conseguente al clic dipende dal servizio di destinazione. |
| Stripe e PayPal | Nel codice non risultano script, iframe, chiamate o link diretti a Stripe o PayPal. Un loro eventuale utilizzo dentro Hostex o un portale va confermato nel pannello del fornitore. |

Il banner è presente perché la versione conserva due integrazioni facoltative il cui comportamento di tracciamento non è stato verificabile. Accetta, rifiuta e personalizza hanno la stessa evidenza grafica. Chiudere il banner comporta il rifiuto. La revoca blocca ulteriori caricamenti sul sito. La cancellazione di eventuali dati già scritti da altri domini resta nelle impostazioni del browser.

## Conferme necessarie prima della pubblicazione

- Confermare le basi giuridiche per hosting e sicurezza, richieste precontrattuali, prenotazioni ed eventuali obblighi fiscali. Confermare modalità di raccolta, prova e revoca del consenso newsletter. Attivare l’invio di newsletter solo dopo aver definito il relativo trattamento.
- Confermare tempi o criteri di conservazione per log, richieste, prenotazioni e consensi newsletter. Confermare i destinatari delle notifiche del modulo e le persone autorizzate ad accedervi.
- Verificare identità e ruoli dei fornitori, sottoprocessori, accordi applicabili, sedi di trattamento, trasferimenti extra SEE e garanzie. Verificare i servizi effettivi di pagamento in Hostex e nei portali.
- Verificare i recapiti del titolare per l’esercizio dei diritti, eventuali contatti aggiuntivi applicabili e l’eventuale trattamento fuori dal sito, ad esempio in fase di prenotazione, soggiorno e adempimenti.
- Inventariare in un browser reale collegato alla produzione intestazioni `Set-Cookie`, cookie, memoria, sottodomini e richieste dopo ciascun consenso. Confermare che non siano abilitate integrazioni aggiuntive lato hosting. Aggiungere alle informative i cookie effettivi, i fornitori, le finalità, le durate e i riferimenti pertinenti.
- Verificare consegna del modulo e notifiche Netlify, termini dei fornitori e resa del widget dal vivo. I test locali sostituiscono le risposte reali e non avviano prenotazioni, pagamenti, invii email o newsletter.

## Riferimenti

- [Regolamento (UE) 2016/679](https://eur-lex.europa.eu/eli/reg/2016/679/oj), in particolare artt. 5–7, 12–22, 28 e 44–49.
- [Codice privacy italiano, art. 122](https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2003-06-30;196).
- [Garante, Linee guida cookie e altri strumenti di tracciamento, 10 giugno 2021](https://www.garanteprivacy.it/home/docweb/-/docweb-display/docweb/9677876).
