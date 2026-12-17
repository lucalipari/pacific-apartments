"""Generate the six static pages from the Italian homepage and the translation table."""

import csv
import json
import re
from html import escape, unescape
from pathlib import Path

from seo_metadata import social_and_schema, write_sitemap

ROOT = Path(__file__).resolve().parents[1]
LANGUAGES = {
    "it": ("Italiano", "🇮🇹"),
    "en": ("English", "🇬🇧"),
    "de": ("Deutsch", "🇩🇪"),
    "fr": ("Français", "🇫🇷"),
    "nl": ("Nederlands", "🇳🇱"),
    "es": ("Español", "🇪🇸"),
}
SITE = "https://pacific-apartments.it"
MESSAGES = {
    "pauseSlideshow": "Metti in pausa lo slideshow",
    "playSlideshow": "Riproduci lo slideshow",
    "browserLanguage": "Lingua del browser",
    "preferredLanguage": "Lingua preferita",
    "bookingLoading": "Caricamento delle prenotazioni…",
    "bookingUnavailable": "Hostex non è disponibile al momento. Puoi consultare Airbnb o usare il modulo di richiesta.",
    "dateOrder": "La data di partenza deve essere successiva alla data di arrivo.",
    "fullNameRequired": "Inserisci nome e cognome.",
    "messageRequired": "Inserisci un messaggio.",
    "fieldRequired": "Compila questo campo.",
    "invalidEmail": "Inserisci un indirizzo email valido.",
    "pastDate": "Seleziona una data a partire da oggi.",
    "invalidDate": "Inserisci una data valida.",
    "sending": "Invio in corso…",
    "sent": "Grazie per averci contattato! Abbiamo ricevuto la tua richiesta e ti risponderemo al più presto.",
    "sendError": "Non è stato possibile inviare la richiesta. Riprova tra poco.",
    "photoPosition": "{current} di {total}",
}
UNCHANGED = {
    "Netlify", "Hostex", "Google", "Stripe", "PayPal",
    "Pacific", "Apartments", "Pacific Apartments", "Castellaneta Marina",
    "Pacific Apartments Castellaneta Marina", "Airbnb", "Booking.com", "Vrbo",
    "WhatsApp", "Matera", "Metaponto", "Taranto", "Via Richard Gordon, 5 · Castellaneta Marina",
    "luca.lipari@gmail.com", "WhatsApp +39 347 100 9004",
    "CIR", "CIN", "073003C200098156", "IT073003C200098156",
    "+39 347 1009004", "·", "CIR 073003C200098156 · CIN IT073003C200098156", "×",
    "pacific-preferred-language", "pacific-cookie-preferences",
}
TRANSLATABLE_ATTRIBUTES = re.compile(r'\b(alt|aria-label|title|content)="([^"]*)"')
ASSET_ATTRIBUTES = re.compile(r'\b(src|srcset|href)="([^"]*)"')
TOKEN = re.compile(r"<[^>]+>|[^<]+")


def read_translations():
    with (ROOT / "scripts/translations.tsv").open(encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file, delimiter="\t")
        assert reader.fieldnames == list(LANGUAGES)
        translations = {}
        for row in reader:
            source = row["it"]
            if source in translations or None in row or not all(row.values()):
                raise ValueError(f"Invalid translation row: {source}")
            translations[source] = row
        return translations


def language_path(language):
    return "" if language == "it" else f"{language}/"


def localized_urls():
    urls = {code: f"{SITE}/{language_path(code)}" for code in LANGUAGES}
    return {**urls, "x-default": urls["it"]}


def seo_tags(language, html):
    urls = localized_urls()
    tags = [f'<link rel="canonical" href="{urls[language]}">']
    for code, url in urls.items():
        tags.append(f'<link rel="alternate" hreflang="{code}" href="{url}">')
    tags.append(social_and_schema(html, language, urls[language], SITE))
    return "\n  ".join(tags)


def selector(language, translations):
    name, flag = LANGUAGES[language]
    label = escape(translations["Lingua"][language])
    summary = (
        f'<summary aria-label="{label}: {name}"><span class="language-flag" aria-hidden="true">'
        f'{flag}</span>{language.upper()}</summary>'
    )
    options = []
    for code, (endonym, emoji) in LANGUAGES.items():
        relative = ("../" if language != "it" else "./") + language_path(code)
        current = ' aria-current="page"' if code == language else ""
        options.append(
            f'<li><a href="{relative}" lang="{code}" hreflang="{code}"{current}>'
            f'<span class="language-flag" aria-hidden="true">{emoji}</span>'
            f'<span>{endonym}</span><small aria-hidden="true">{code.upper()}</small></a></li>'
        )
    return (
        '      <details class="language">\n'
        f'        {summary}\n'
        '        <div class="language-options">\n'
        f'          <ul role="list" aria-label="{label}">\n'
        '            ' + '\n            '.join(options) + '\n'
        '          </ul>\n'
        '          <p class="language-preference" hidden></p>\n'
        '        </div>\n'
        '      </details>'
    )


def asset_path(match):
    attribute, value = match.groups()
    if attribute == "srcset":
        value = ", ".join("../" + candidate.strip() for candidate in value.split(","))
    elif re.match(r"^(?![/#])[^:]*\.(?:webp|jpe?g|png|woff2|css|js)$", value):
        value = "../" + value
    return f'{attribute}="{value}"'


def localize_html(template, language, translations):
    def translated_value(raw, *, content=False):
        source = unescape(raw.strip())
        if not source or source in UNCHANGED or source.isdecimal():
            return raw
        if content and source not in translations:
            return raw  # Non-copy meta content, such as the viewport directive.
        if source not in translations:
            raise ValueError(f"Missing translation for: {source!r}")
        start = raw[:len(raw) - len(raw.lstrip())]
        end = raw[len(raw.rstrip()):]
        return start + escape(translations[source][language]) + end

    def translate_token(match):
        token = match.group()
        if token.startswith("<"):
            token = TRANSLATABLE_ATTRIBUTES.sub(
                lambda attr: f'{attr[1]}="{translated_value(attr[2], content=attr[1] == "content")}"',
                token,
            )
            return ASSET_ATTRIBUTES.sub(asset_path, token) if language != "it" else token
        return translated_value(token)

    return TOKEN.sub(translate_token, template).replace('<html lang="it">', f'<html lang="{language}">')


def main():
    homepage = ROOT / "index.html"
    template = homepage.read_text(encoding="utf-8")
    template = re.sub(r"  <!-- localized head -->.*?  <!-- /localized head -->\n", "", template, flags=re.S)
    template = re.sub(r'      <details class="language">.*?</details>', "      <!-- language selector -->", template, flags=re.S)
    template = re.sub(r"  <!-- consent interface -->.*?  <!-- /consent interface -->\n", "", template, flags=re.S)
    consent = (ROOT / "scripts/consent.html").read_text(encoding="utf-8")
    template = template.replace(
        "</body>", "  <!-- consent interface -->\n" + consent + "  <!-- /consent interface -->\n</body>", 1,
    )
    policy_template = (ROOT / "scripts/policy-page.html").read_text(encoding="utf-8")
    translations = read_translations()
    for language in LANGUAGES:
        html = localize_html(template, language, translations)
        messages = {key: translations[value][language] for key, value in MESSAGES.items()}
        localized_head = (
            '  <!-- localized head -->\n  ' + seo_tags(language, html) +
            '\n  <script type="application/json" id="site-messages">\n    ' +
            json.dumps(messages, ensure_ascii=False).replace("<", "\\u003c") +
            '\n  </script>\n  <!-- /localized head -->\n'
        )
        html = html.replace("</head>", localized_head + "</head>", 1)
        html = html.replace("      <!-- language selector -->", selector(language, translations), 1)
        destination = ROOT / language_path(language) / "index.html"
        destination.parent.mkdir(exist_ok=True)
        destination.write_text(html, encoding="utf-8")
        for name, title in (("privacy", "Privacy Policy"), ("cookies", "Cookie Policy")):
            content = (ROOT / f"scripts/{name}.html").read_text(encoding="utf-8")
            policy = (
                policy_template.replace("<!-- policy title -->", title)
                .replace("    <!-- policy content -->", content.rstrip())
                .replace("  <!-- consent interface -->", consent.rstrip())
            )
            destination.with_name(f"{name}.html").write_text(
                localize_html(policy, language, translations), encoding="utf-8",
            )


if __name__ == "__main__":
    main()
    write_sitemap(ROOT / "sitemap.xml", localized_urls())
