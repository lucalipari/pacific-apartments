"""Generate social, structured-data and sitemap metadata for the localized site."""

import json
import re
from html import escape, unescape
from xml.etree import ElementTree as ET

OG_LOCALES = {
    "it": "it_IT", "en": "en_GB", "de": "de_DE",
    "fr": "fr_FR", "nl": "nl_NL", "es": "es_ES",
}
SITEMAP_NS = "http://www.sitemaps.org/schemas/sitemap/0.9"
XHTML_NS = "http://www.w3.org/1999/xhtml"


def social_and_schema(html, language, canonical, site):
    title = unescape(re.search(r"<title>(.*?)</title>", html).group(1))
    description = unescape(re.search(r'<meta name="description" content="([^"]*)"', html).group(1))
    image_alt = unescape(re.search(r'<img class="hero-photo current"[^>]+alt="([^"]*)"', html).group(1))
    image = site + "/villa-home-1.jpg"
    properties = {
        "type": "website",
        "site_name": "Pacific Apartments Castellaneta Marina",
        "title": title,
        "description": description,
        "url": canonical,
        "locale": OG_LOCALES[language],
        "image": image,
        "image:type": "image/jpeg",
        "image:width": "1448",
        "image:height": "1086",
        "image:alt": image_alt,
    }
    meta = [
        f'<meta property="og:{label}" content="{escape(value)}">' for label, value in properties.items()
    ]
    meta.extend(
        f'<meta property="og:locale:alternate" content="{locale}">'
        for key, locale in OG_LOCALES.items() if key != language
    )
    meta.append('<meta name="twitter:card" content="summary_large_image">')
    listing = {
        "@context": "https://schema.org",
        "@type": "VacationRental",
        "@id": site + "/#pacific-apartments",
        "name": "Pacific Apartments Castellaneta Marina",
        "alternateName": [
            "Pacific Apartments",
            "Villa immersa in pineta a 4 minuti dalla spiaggia",
            "Villa immersa in pineta a 3 minuti dalla spiaggia",
        ],
        "description": description,
        "url": canonical,
        "identifier": "IT073003C200098156",
        "image": [
            image,
            site + "/home2.jpeg",
            *(site + "/images/gallery/" + photo for photo in (
                "gallery-veranda.webp", "gallery-villa-pineta.webp", "gallery-giardino.webp",
                "villa-interno-1600.webp", "villa-portico-1600.webp", "villa-soggiorno-1600.webp",
            )),
        ],
        "address": {
            "@type": "PostalAddress",
            "streetAddress": "Via Richard Gordon, 5",
            "addressLocality": "Castellaneta Marina",
            "addressRegion": "Puglia",
            "addressCountry": "IT",
        },
        "geo": {"@type": "GeoCoordinates", "latitude": 40.463891, "longitude": 16.935323},
        "telephone": "+393471009004",
        "email": "luca.lipari@gmail.com",
        "sameAs": [
            "https://www.airbnb.it/rooms/657112256883689577",
            "https://www.booking.com/Share-Ek3tgB",
            "https://www.vrbo.com/it-it/affitto-vacanze/p11465913",
        ],
        "containsPlace": {
            "@type": "Accommodation",
            "additionalType": "EntirePlace",
            "occupancy": {"@type": "QuantitativeValue", "maxValue": 6},
            "floorSize": {"@type": "QuantitativeValue", "value": 100, "unitCode": "MTK"},
            "numberOfBedrooms": 3,
            "numberOfBathroomsTotal": 2,
            "petsAllowed": True,
            "amenityFeature": [
                {"@type": "LocationFeatureSpecification", "name": name, "value": value}
                for name, value in (
                    ("ac", True), ("wifi", True), ("internetType", "Free"),
                    ("kitchen", True), ("outdoorGrill", True), ("patio", True),
                    ("tv", True), ("washerDryer", True), ("beachAccess", True),
                    ("privateParking", True), ("parkingSpaces", 2),
                    ("garden", True), ("veranda", True), ("dishwasher", True),
                    ("outdoorShower", True), ("linenIncluded", True),
                    ("licenseNum", "CIN: IT073003C200098156"),
                    ("licenseNum", "CIR: 073003C200098156"),
                )
            ] + [
                {"@type": "LocationFeatureSpecification", "name": "approximateDistanceToBeach",
                 "value": 100, "unitCode": "MTR"}
            ],
        },
    }
    structured_data = json.dumps(listing, ensure_ascii=False).replace("<", "\\u003c")
    meta.append('<script type="application/ld+json">' + structured_data + "</script>")
    return "\n  ".join(meta)


def write_sitemap(destination, alternates):
    ET.register_namespace("", SITEMAP_NS)
    ET.register_namespace("xhtml", XHTML_NS)
    sitemap = ET.Element(f"{{{SITEMAP_NS}}}urlset")
    for language, canonical in alternates.items():
        if language == "x-default":
            continue
        entry = ET.SubElement(sitemap, f"{{{SITEMAP_NS}}}url")
        ET.SubElement(entry, f"{{{SITEMAP_NS}}}loc").text = canonical
        for code, href in alternates.items():
            ET.SubElement(entry, f"{{{XHTML_NS}}}link", rel="alternate", hreflang=code, href=href)
    ET.indent(sitemap)
    ET.ElementTree(sitemap).write(destination, encoding="utf-8", xml_declaration=True)
