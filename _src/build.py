#!/usr/bin/env python3
"""Build the site: one static page per language.

    python3 _src/build.py

Reads template.html and i18n/<lang>.json (next to this file) and writes, in the repository
root: index.html (Turkish, the main language), <lang>/index.html for every other language,
and sitemap.xml. The generated files are committed; edit the sources here, not the output.
"""
import datetime
import json
import re
from pathlib import Path

SRC = Path(__file__).resolve().parent
ROOT = SRC.parent
SITE = "https://ozanteknik.com"
MAIN = "tr"

# Menu order: Turkish (the main language), English, then by number of native speakers in
# Europe. The figures are millions, from Wikipedia's "Languages of Europe" (Nov 2026).
LANGS = ["tr", "en",
         "de", "fr", "it", "es", "pl",  # 97, 81, 65, 47, 38.5
         "ro", "nl", "el", "hu", "sv",  # 24, 22, 13.5, 13, 11.1
         "cs", "pt", "bg", "hr", "da",  # 10.6, 10, 7.8, 5.6, 5.5
         "fi", "sk", "lt", "sl", "lv",  # 5.4, 5.2, 3.0, 2.1, 1.75
         "et", "mt", "ga"]              # 1.17, 0.52, 0.24

FONTS_URL = "https://fonts.googleapis.com/css2?family=Montserrat:wght@900&family={}&display=swap"
FONTS = {
    "default": {
        "href": FONTS_URL.format("Bebas+Neue&family=Poppins:wght@400;600;700"),
        "body": "'Poppins', sans-serif",
        "display": "'Bebas Neue', sans-serif",
    },
    # Poppins has no "ħ"; Manrope does.
    "maltese": {
        "href": FONTS_URL.format("Bebas+Neue&family=Manrope:wght@400;600;700"),
        "body": "'Manrope', sans-serif",
        "display": "'Bebas Neue', sans-serif",
    },
    # Poppins and Bebas Neue have no Cyrillic or Greek glyphs; these look-alikes do.
    "cyrillic-greek": {
        "href": FONTS_URL.format("Sofia+Sans+Extra+Condensed:wght@700&family=Manrope:wght@400;600;700"),
        "body": "'Manrope', sans-serif",
        "display": "'Sofia Sans Extra Condensed', sans-serif",
    },
}
FONT_SET = {"mt": "maltese", "bg": "cyrillic-greek", "el": "cyrillic-greek"}

SERVICE_ICONS = ["fa-wrench", "fa-fire-alt", "fa-exclamation-circle", "fa-thermometer-half",
                 "fa-bath", "fa-utensils", "fa-tint"]
OPTIONAL_KEYS = {"og_description"}
# On every page but the main-language one: the country after the place and the address, and a line
# for visitors from abroad.
FOREIGN_KEYS = {"country", "tagline"}
LONG_BADGE = 16  # characters; longer trade labels get a tighter style on phones


def esc(text):
    text = re.sub(r"(?<=\d) – (?=\d)", "\u00a0–\u00a0", text)  # keep "8:00 – 19:00" on one line
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def path(lang):
    return "/" if lang == MAIN else f"/{lang}/"


def url(lang):
    return SITE + path(lang)


def country(t):
    """Country of the flag, taken from og_locale, so en_GB gives the UK flag."""
    return t["og_locale"].split("_")[1].lower()


def flag(t, lazy=False):
    return '<img class="flag" src="/flags/{}.png" width="21" height="14" alt=""{}>'.format(
        country(t), ' loading="lazy"' if lazy else "")


def load():
    texts = {lang: json.loads((SRC / "i18n" / f"{lang}.json").read_text(encoding="utf-8")) for lang in LANGS}
    required = set(texts[MAIN]) - OPTIONAL_KEYS
    for lang, t in texts.items():
        expected = required if lang == MAIN else required | FOREIGN_KEYS
        if set(t) - OPTIONAL_KEYS != expected:
            raise SystemExit(f"{lang}.json: keys differ from {MAIN}.json: {sorted((set(t) - OPTIONAL_KEYS) ^ expected)}")
        if len(t["services"]) != len(SERVICE_ICONS):
            raise SystemExit(f"{lang}.json: expected {len(SERVICE_ICONS)} services, found {len(t['services'])}")
        if not (ROOT / "flags" / f"{country(t)}.png").is_file():
            raise SystemExit(f"{lang}.json: flags/{country(t)}.png is missing (see README.md)")
    return texts


def json_ld(lang, t):
    data = {
        "@context": "https://schema.org",
        "@type": "LocalBusiness",
        "@id": f"{SITE}/#business",
        "name": "Ozan Teknik Sıhhi Tesisat",
        "url": url(lang),
        "telephone": "+905544491807",
        "image": f"{SITE}/ozanteknik.png",
        "address": {
            "@type": "PostalAddress",
            "streetAddress": "Eğitim Mahallesi, Ertuğrul Gazi Sokak, No: 12/B",
            "addressLocality": "Balçova",
            "addressRegion": "İzmir",
            "postalCode": "35333",
            "addressCountry": "TR",
        },
        "geo": {"@type": "GeoCoordinates", "latitude": 38.3945523, "longitude": 27.0598474},
        "openingHours": "Mo-Su 08:00-19:00",
        "contactPoint": {
            "@type": "ContactPoint",
            "telephone": "+905544491807",
            "contactType": "customer service",
            "availableLanguage": "Turkish",
        },
        "hasMap": "https://www.google.com/maps?q=Ozan+Teknik+S%C4%B1hhi+Tesisat",
        "areaServed": {"@type": "City", "name": "İzmir"},
        "hasOfferCatalog": {
            "@type": "OfferCatalog",
            "name": t["services_heading"],
            "itemListElement": [
                {"@type": "Offer", "itemOffered": {"@type": "Service", "name": name}} for name in t["services"]
            ],
        },
    }
    return json.dumps(data, ensure_ascii=False, indent=2).replace("</", "<\\/")


def render(template, lang, texts):
    t = texts[lang]
    fonts = FONTS[FONT_SET.get(lang, "default")]
    values = {key: esc(value) for key, value in t.items() if isinstance(value, str)}
    values.update({
        "generated_note": f"Generated by _src/build.py from _src/template.html and _src/i18n/{lang}.json. Edit those, not this file.",
        "lang": lang,
        "flag": flag(t),
        "url": url(lang),
        "og_description": esc(t.get("og_description", t["description"])),
        "country_suffix": "" if lang == MAIN else ", " + esc(t["country"]),
        "tagline_html": "" if lang == MAIN else '\n\t\t<p class="tagline">{}</p>'.format(esc(t["tagline"])),
        "badge_class": " sihhi-badge-long" if len(t["badge"]) > LONG_BADGE else "",
        "fonts_href": esc(fonts["href"]),
        "font_body": fonts["body"],
        "font_display": fonts["display"],
        "alternates": "\n".join(
            [f'\t<link rel="alternate" hreflang="{code}" href="{url(code)}">' for code in LANGS]
            + [f'\t<link rel="alternate" hreflang="x-default" href="{url(MAIN)}">']
        ),
        "lang_list": "\n".join(
            '\t\t\t<li><a href="{}" lang="{}" hreflang="{}"{}>{}{}</a></li>'.format(
                path(code), code, code, ' aria-current="page"' if code == lang else "",
                flag(texts[code], lazy=True), esc(texts[code]["name"])
            )
            for code in LANGS
        ),
        "services_html": "\n".join(
            f'\t\t\t\t<div class="service-item"><i class="fas {icon}"></i> {esc(name)}</div>'
            for icon, name in zip(SERVICE_ICONS, t["services"])
        ),
        "jsonld": json_ld(lang, t),
    })
    return re.sub(r"\{\{(\w+)\}\}", lambda m: values[m.group(1)], template)


def sitemap(today):
    urls = "".join(
        f"  <url>\n    <loc>{url(lang)}</loc>\n    <lastmod>{today}</lastmod>\n"
        f"    <changefreq>monthly</changefreq>\n    <priority>{'1.0' if lang == MAIN else '0.8'}</priority>\n  </url>\n"
        for lang in LANGS
    )
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + "</urlset>\n")


def main():
    texts = load()
    template = (SRC / "template.html").read_text(encoding="utf-8")
    for lang in LANGS:
        out = ROOT / path(lang).strip("/") / "index.html"
        out.parent.mkdir(exist_ok=True)
        out.write_text(render(template, lang, texts), encoding="utf-8")
    (ROOT / "sitemap.xml").write_text(sitemap(datetime.date.today().isoformat()), encoding="utf-8")
    print(f"Built {len(LANGS)} pages and sitemap.xml")


if __name__ == "__main__":
    main()
