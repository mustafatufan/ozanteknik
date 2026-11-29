# [Ozan Teknik Sıhhi Tesisat](https://ozanteknik.com)

The pages are generated. Edit the sources in `_src/`, then rebuild:

    python3 _src/build.py

- `_src/template.html` — markup and styles shared by every language
- `_src/i18n/<lang>.json` — the text for each language (`tr` is the main one, served at `/`)
- `flags/<country>.png` — flags for the language menu, from [Flagpedia](https://flagpedia.net)
  (`https://flagcdn.com/w80/<country>.png`); the country is the one in the language's `og_locale`

The build writes `index.html`, `<lang>/index.html` and `sitemap.xml`. Commit those together with the sources.
