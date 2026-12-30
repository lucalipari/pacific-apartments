"""Offline regression checks for the six static GEO pages and their metadata."""
import json
import re
import subprocess
import sys
import tempfile
import unittest
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from shutil import copytree
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
LANGS = ("it", "en", "de", "fr", "nl", "es")
SITE = "https://pacific-apartments.it"
URLS = {lang: SITE + ("/" if lang == "it" else f"/{lang}/") for lang in LANGS}
PORTALS = {
    "https://www.airbnb.it/h/pacific-apartments",
    "https://www.booking.com/Share-Ek3tgB",
    "https://www.vrbo.com/it-it/affitto-vacanze/p11465913",
}


class Page(HTMLParser):
    def __init__(self, source):
        super().__init__(convert_charrefs=True)
        self.tags = []
        self.feed(source)
        self.close()

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)


def page_path(lang):
    return ROOT / ("" if lang == "it" else lang) / "index.html"


class GeoTests(unittest.TestCase):
    def test_sitemap_and_language_metadata(self):
        ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        entries = ET.parse(ROOT / "sitemap.xml").findall("s:url", ns)
        self.assertEqual(len(entries), 6)
        self.assertEqual({e.find("s:loc", ns).text for e in entries}, set(URLS.values()))
        for lang in LANGS:
            with self.subTest(lang=lang):
                html = page_path(lang).read_text(encoding="utf-8")
                tags = Page(html).tags
                self.assertIn(("html", {"lang": lang}), tags)
                canonical = [a["href"] for t, a in tags if t == "link" and a.get("rel") == "canonical"]
                self.assertEqual(canonical, [URLS[lang]])
                alternate = {a["hreflang"]: a["href"] for t, a in tags if t == "link" and a.get("rel") == "alternate"}
                self.assertEqual(alternate, {**URLS, "x-default": URLS["it"]})
                description = [a["content"] for t, a in tags if t == "meta" and a.get("name") == "description"]
                self.assertEqual(len(description), 1)
                self.assertIn("100 m²", description[0])
                self.assertIn("100 m", description[0])

    def test_schema_consistency(self):
        for lang in LANGS:
            with self.subTest(lang=lang):
                html = page_path(lang).read_text(encoding="utf-8")
                scripts = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
                self.assertEqual(len(scripts), 1)
                data = json.loads(scripts[0])
                self.assertEqual(data["@id"], SITE + "/#pacific-apartments")
                self.assertEqual(data["@type"], "VacationRental")
                self.assertEqual(data["url"], URLS[lang])
                self.assertEqual(data["identifier"], "IT073003C200098156")
                self.assertEqual(data["geo"], {"@type": "GeoCoordinates", "latitude": 40.463891, "longitude": 16.935323})
                self.assertEqual(set(data["sameAs"]), PORTALS)
                place = data["containsPlace"]
                self.assertEqual(place["@type"], "Accommodation")
                self.assertEqual(place["additionalType"], "EntirePlace")
                self.assertEqual(place["occupancy"]["maxValue"], 6)
                self.assertEqual(place["floorSize"], {"@type": "QuantitativeValue", "value": 100, "unitCode": "MTK"})
                self.assertEqual(place["numberOfBedrooms"], 3)
                self.assertEqual(place["numberOfBathroomsTotal"], 2)
                self.assertIs(place["petsAllowed"], True)
                features = {a["name"]: a["value"] for a in place["amenityFeature"]}
                self.assertEqual(features["parkingSpaces"], 2)
                self.assertIs(features["onSiteParking"], True)
                self.assertEqual(features["approximateDistanceToBeach"], 100)
                self.assertEqual(features["internetType"], "Free")
                for name in ("ac", "wifi", "kitchen", "outdoorGrill", "patio", "tv", "washerDryer",
                             "privateParking", "garden", "veranda", "dishwasher", "outdoorShower", "linenIncluded"):
                    self.assertIs(features[name], True)
                self.assertNotIn("offers", data)
                self.assertNotIn("aggregateRating", data)

    def test_faq_and_critical_controls(self):
        for lang in LANGS:
            with self.subTest(lang=lang):
                html = page_path(lang).read_text(encoding="utf-8")
                faq = re.search(r'<section id="faq".*?</section>', html, re.S).group()
                pairs = re.findall(r'<details>\s*<summary>(.*?)</summary>\s*<p>(.*?)</p>\s*</details>', faq, re.S)
                self.assertEqual(len(pairs), 11)
                self.assertTrue(all(q.strip() and a.strip() for q, a in pairs))
                tags = Page(html).tags
                ids = Counter(a["id"] for _, a in tags if "id" in a)
                self.assertTrue(all(count == 1 for count in ids.values()), ids)
                for key in ("prenota", "request", "hostex-title", "hostex-status", "request-privacy",
                            "arrival", "departure", "guests", "name", "email", "message", "faq-title"):
                    self.assertIn(key, ids)
                widgets = [a for t, a in tags if t == "hostex-booking-widget"]
                self.assertEqual(len(widgets), 1)
                self.assertEqual(widgets[0]["listing-id"], "124742")
                forms = [a for t, a in tags if t == "form" and a.get("id") == "request"]
                self.assertEqual(len(forms), 1)
                self.assertEqual(forms[0]["method"], "POST")
                self.assertEqual(forms[0]["action"], "/")
                self.assertEqual(forms[0]["data-netlify"], "true")
                links = {a.get("href") for t, a in tags if t == "a"}
                self.assertTrue(PORTALS.issubset(links))
                self.assertIn("https://wa.me/393471009004", links)
                self.assertLess(html.index('id="prenota"'), html.index('id="faq"'))

    def test_couples_and_on_site_parking(self):
        expected = {
            "it": ("coppie", "anche per due persone?", "all’interno della proprietà"),
            "en": ("couples", "Can two people book Pacific Apartments?", "within the property"),
            "de": ("Paare", "auch zu zweit buchen?", "auf dem Grundstück"),
            "fr": ("couples", "pour deux personnes ?", "sur la propriété"),
            "nl": ("stellen", "Kunnen twee personen Pacific Apartments boeken?", "op eigen terrein"),
            "es": ("parejas", "para dos personas?", "dentro de la propiedad"),
        }
        for lang, (couples, question, on_site) in expected.items():
            with self.subTest(lang=lang):
                html = page_path(lang).read_text(encoding="utf-8")
                description = re.search(r'<meta name="description" content="([^"]*)"', html).group(1)
                self.assertIn(couples.casefold(), description.casefold())
                faq = re.search(r'<section id="faq".*?</section>', html, re.S).group()
                self.assertIn(question.casefold(), faq.casefold())
                self.assertIn(on_site.casefold(), faq.casefold())
                self.assertIn(on_site.casefold(), html.casefold())
        summary = (ROOT / "llms.txt").read_text(encoding="utf-8")
        self.assertIn("couples (including parties of two)", summary)
        self.assertIn("2 private parking spaces within the property", summary)

    def test_llms_and_robots(self):
        summary = (ROOT / "llms.txt").read_text(encoding="utf-8")
        for url in URLS.values():
            self.assertIn(f"]({url})", summary)
        robots = (ROOT / "robots.txt").read_text(encoding="utf-8")
        groups = [part.splitlines() for part in robots.strip().split("\n\n")]
        for bot in ("GPTBot", "ClaudeBot", "CCBot", "Google-Extended", "Applebot-Extended"):
            self.assertTrue(any(f"User-agent: {bot}" in g and "Disallow: /" in g for g in groups))
        for bot in ("OAI-SearchBot", "Claude-SearchBot", "PerplexityBot"):
            self.assertTrue(any(f"User-agent: {bot}" in g and "Allow: /" in g and "Disallow: /" not in g for g in groups))

    def test_rebuild_is_repeatable(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)
            copytree(ROOT / "scripts", dest / "scripts")
            for lang in LANGS:
                path = page_path(lang).relative_to(ROOT)
                (dest / path).parent.mkdir(parents=True, exist_ok=True)
                (dest / path).write_bytes((ROOT / path).read_bytes())
            subprocess.run([sys.executable, str(dest / "scripts/build_languages.py")], check=True, cwd=dest)
            for lang in LANGS:
                path = page_path(lang).relative_to(ROOT)
                for name in ("index.html", "privacy.html", "cookies.html"):
                    page = path.with_name(name)
                    self.assertEqual((dest / page).read_bytes(), (ROOT / page).read_bytes())
            self.assertEqual((dest / "sitemap.xml").read_bytes(), (ROOT / "sitemap.xml").read_bytes())


if __name__ == "__main__":
    unittest.main()
