# Audit privacy e cookie di Pacific Apartments

Bozza tecnica e informativa per il titolare Luca Lipari. La revisione riguarda il ramo di anteprima e il codice distribuito dal server statico locale. Le informative tradotte sono generate da `python3 scripts/build_languages.py` e riportano lo stato di bozza.

## Inventario

| Tecnologia o servizio | Risultato dell’ispezione e comportamento previsto |
| --- | --- |
| Cookie propri, analytics, pubblicità | Il codice esaminato non scrive `document.cookie` e non contiene SDK di analytics o pubblicità. Con il server statico locale non si osservano cookie propri. Il controllo locale con risposte Hostex simulate non determina se il fornitore o Netlify impostino cookie in produzione. |
| Lingua | `localStorage`, chiave `pacific-preferred-language`, scritta al clic su una lingua. La rilevazione della lingua del browser non scrive questa chiave e non reindirizza. |
| Preferenze per servizi esterni | `localStorage`, chiave `pacific-cookie-preferences`, scritta alla scelta esplicita sulla mappa, anche in caso di rifiuto. Registra un booleano per la mappa, la versione del meccanismo e una scadenza a sei mesi. Per le preferenze esistenti ancora valide si conserva la sola scelta sulla mappa con la scadenza originale. Non contiene un identificatore del visitatore. Alla scadenza il record viene scartato, la mappa viene bloccata e il banner riappare. La chiave della lingua non ha scadenza applicativa e rimane fino alla cancellazione da parte dell’utente. |
| Netlify e Netlify Forms | Netlify è l’hosting previsto e tratta le richieste HTTP. Il modulo mantiene il nome `richiesta-informazioni`, i campi esistenti, il POST allo stesso sito e l’honeypot. L’invio è iniziato dal visitatore. L’iscrizione facoltativa aggiunge `newsletter-consenso=privacy-v1` solo se selezionata. Il sito non invia newsletter o notifiche in proprio. Le notifiche Gmail restano configurate lato Netlify. Questo ramo non modifica le impostazioni del pannello e il collaudo simulato non verifica la consegna. |
| Hostex | Modulo JavaScript di `hostex.io` e componente incorporato con annuncio `124742`. Si caricano all’apertura della pagina indipendentemente dal banner, come richiesto, per mantenere l’accesso a disponibilità, prezzi, prenotazioni e pagamenti. Il proxy blocca l’accesso effettivo, quindi cookie, destinazioni secondarie e trattamento del flusso di prenotazione non sono stati rilevati dal vivo. Nessun cookie Hostex non verificato è classificato come necessario. |
| Google Maps | Mappa incorporata con iframe `maps.google.com`, caricata solo con consenso Google Maps. La revoca rimuove l’iframe. I collegamenti esterni alle mappe restano utilizzabili senza opt-in per l’iframe. |
| WhatsApp e portali di prenotazione | WhatsApp, Airbnb, Booking.com e Vrbo sono link esterni. Le pagine non includono i loro SDK, pixel o iframe. Il trattamento conseguente al clic dipende dal servizio di destinazione. |
| Stripe e PayPal | Nel codice non risultano script, iframe, chiamate o link diretti a Stripe o PayPal. Il titolare ha confermato che Stripe e PayPal sono configurati tramite Hostex. Le entità contrattuali, i ruoli e i trattamenti nel flusso di pagamento restano da verificare nei contratti e nelle impostazioni del fornitore. |

Il banner gestisce soltanto l’attivazione della mappa incorporata di Google. Accetta, rifiuta e personalizza hanno la stessa evidenza grafica. Chiudere il banner comporta il rifiuto. La revoca rimuove l’iframe e blocca ulteriori caricamenti della mappa. Hostex continua a funzionare indipendentemente dal banner. La cancellazione di eventuali dati già scritti da altri domini resta nelle impostazioni del browser.

## Conferme necessarie prima della pubblicazione

- Documentare la valutazione di bilanciamento per la sicurezza del sito e verificare gli obblighi amministrativi e fiscali applicabili. Confermare modalità di raccolta, prova e revoca del consenso newsletter. Attivare l’invio di newsletter solo dopo aver definito il relativo trattamento.
- Confermare i criteri di conservazione dei log tecnici e attuare i criteri già approvati nei sistemi di gestione: 12 mesi per richieste senza prenotazione, fino a 10 anni per dati contrattuali delle prenotazioni ove giustificato, termini di legge per la documentazione fiscale e revoca con verifica periodica per la newsletter. Il sito rende automatica la sola scadenza delle preferenze cookie. Confermare i destinatari delle notifiche del modulo e le persone autorizzate ad accedervi.
- Verificare identità e ruoli dei fornitori, sottoprocessori, accordi applicabili, sedi di trattamento, trasferimenti extra SEE e garanzie. Verificare documentazione e accordi di Hostex, Stripe e PayPal per i rispettivi trattamenti nel flusso di pagamento.
- Verificare i recapiti del titolare per l’esercizio dei diritti, eventuali contatti aggiuntivi applicabili e l’eventuale trattamento fuori dal sito, ad esempio in fase di prenotazione, soggiorno e adempimenti.
- Verificare su un ambiente accessibile quali richieste e memorie Hostex attiva già al caricamento, prima e dopo il rifiuto della mappa. Determinare per ogni tecnologia se si applica un’esenzione o se serve consenso. Il caricamento indipendente dal banner non dimostra l’esenzione. Se emergono tecnologie soggette a consenso, occorre una configurazione Hostex che le disabiliti o un diverso intervento prima di approvare la pubblicazione.
- Inventariare in un browser reale collegato alla produzione intestazioni `Set-Cookie`, cookie, memoria, sottodomini e richieste dopo ciascun consenso. Confermare che non siano abilitate integrazioni aggiuntive lato hosting. Aggiungere alle informative i cookie effettivi, i fornitori, le finalità, le durate e i riferimenti pertinenti.
- Verificare consegna del modulo e notifiche Netlify, termini dei fornitori e resa del widget dal vivo. I test locali sostituiscono le risposte reali e non avviano prenotazioni, pagamenti, invii email o newsletter.

## Verifica dei fornitori

Il proxy dell’anteprima ha restituito un 403 durante il tentativo di consultare le fonti ufficiali di Netlify, Hostex, Stripe, PayPal e Google. Dal codice è possibile verificare l’impiego del servizio, ma i ruoli (titolare, responsabile o altro, per ciascuna finalità) dipendono anche dai contratti, dalle entità e dalla configurazione effettiva.

| Fornitore | Evidenza disponibile | Da verificare |
| --- | --- | --- |
| Netlify | Hosting e ricezione delle richieste via Netlify Forms | Accordo applicabile a hosting e moduli, ruoli per dati dei visitatori e dell’account, log, subfornitori e trasferimenti |
| Hostex | Widget e calendario, pagamenti Stripe e PayPal confermati dal titolare | Condizioni dell’account, ruoli per prenotazioni e dati degli ospiti, destinatari e trasferimenti |
| Stripe e PayPal | Configurati tramite Hostex, secondo il titolare | Termini delle entità applicabili, ruoli distinti per esecuzione dei pagamenti, obblighi propri e servizi eventuali |
| Google | Maps incorporato facoltativo e link esterni | Condizioni applicabili alla mappa e dati trattati dal fornitore |
| WhatsApp e portali di prenotazione | Collegamenti esterni attivati dal visitatore | Informative dei portali e trattamento delle comunicazioni e prenotazioni da parte del titolare |

## Riferimenti

- [Regolamento (UE) 2016/679](https://eur-lex.europa.eu/eli/reg/2016/679/oj), in particolare artt. 5–7, 12–22, 28 e 44–49.
- [Codice privacy italiano, art. 122](https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2003-06-30;196).
- [Garante, Linee guida cookie e altri strumenti di tracciamento, 10 giugno 2021](https://www.garanteprivacy.it/home/docweb/-/docweb-display/docweb/9677876).

## Collaudo dell’anteprima finale

- Il commit SEO di `main` è incluso nel ramo di anteprima. I file sitemap, robots, chiave IndexNow e metadati SEO delle sei pagine coincidono con `main`.
- Hostex continua a caricare lo snippet di produzione indipendentemente dal consenso espresso nel banner, che controlla solo la mappa. Il collaudo con risposte simulate dimostra l'avvio del widget e il comportamento del sito, mentre l'inventario dei cookie Hostex e l'esito delle prenotazioni e dei pagamenti reali restano da verificare.
- Il pannello usa le tre immagini JPEG fornite dal titolare via GitHub. Le copie WebP locali preservano colori e proporzioni, con ritaglio del margine esterno. Gli URL degli annunci sono quelli già configurati e WhatsApp mantiene il pulsante verde. Il proxy impedisce una verifica indipendente delle linee guida dei marchi.
- L’invio Netlify Forms e l’eventuale iscrizione separata alla newsletter sono collaudati con risposte simulate. La consegna delle notifiche Gmail richiede una verifica su Netlify.
