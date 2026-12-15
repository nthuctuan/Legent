# Legent – weby, značka a AI agenti Legacy Enterprises

> **Navazujete na práci?** Začněte v `PREDANI.md` ve složce [Claude session na Google Drive](https://drive.google.com/drive/folders/1hOwTt2wVVrL1HNG_L740DkmvZpEU2rzO) – kde co je, náhledy
> a další kroky. Interní dokumenty (předání, otázky pro majitele, plán prací) jsou jen tam, ne na GitHubu.

## Kde co najdu

| Hledám… | Kde to je |
|---------|-----------|
| **Nový úvodní web (koncept se šipkou)** | [`koncept/`](koncept/) · popis [`koncept/README.md`](koncept/README.md) |
| Současný web Legacy Enterprises (CZ) | soubory `*.html` přímo v kořeni (úvod = [`index.html`](index.html)), články v [`insights/`](insights/) |
| … anglická a vietnamská verze | [`en/`](en/), [`vi/`](vi/) |
| Web Legent AI (AI agenti pro firmy) | [`legent/`](legent/) |
| AI agenti (program v Node.js) | [`legent-agents/`](legent-agents/) · popis [`legent-agents/README.md`](legent-agents/README.md) |
| **Logo a identita značky** (logo 120, barvy, písmo, šablony, manuál PDF) | [`brand/legacy-enterprises/`](brand/legacy-enterprises/) · popis [`README`](brand/legacy-enterprises/README.md) |
| Historie návrhů loga | [`brand/logo-navrhy/`](brand/logo-navrhy/), archiv [`brand/legacy-enterprises/archiv/`](brand/legacy-enterprises/archiv/) |
| PDF ke stažení (checklist, one-pager, přehled Legent AI) | [`assets/downloads/`](assets/downloads/), [`legent/assets/downloads/`](legent/assets/downloads/) |
| **Otevřené otázky pro majitele a prioritní ToDo** | `OPEN-QUESTIONS.md` na [Google Drive](https://drive.google.com/drive/folders/1hOwTt2wVVrL1HNG_L740DkmvZpEU2rzO) (interní) |
| Plán a deník prací (co se kdy udělalo) | `ROADMAP.md` na [Google Drive](https://drive.google.com/drive/folders/1hOwTt2wVVrL1HNG_L740DkmvZpEU2rzO) (interní) |
| Nasazení webu, domény, GitHub Pages | [`docs/DEPLOY.md`](docs/DEPLOY.md) |
| Výsledky testů, SEO plán | [`docs/QA-REPORT.md`](docs/QA-REPORT.md), [`docs/SEO.md`](docs/SEO.md) |
| Závazná rozhodnutí a pravidla (paměť pro Claude) | [`CLAUDE.md`](CLAUDE.md) |
| Firemní údaje (IČO, e-mail, domény) | [`site.config.json`](site.config.json) |
| Nástroje (build, testy, generátory loga, PDF, obrázků) | [`tools/`](tools/), [`tests/`](tests/) |

Soubory `*.html` v kořeni repozitáře jsou **původní web** (stará identita). Na legent.cz se nasazuje přes
[`tools/pages.mjs`](tools/pages.mjs): **hlavní web = nová identita** z `koncept/` (kořen domény), původní web je
archiv v `/puvodni/` (odkaz „Původní web“ v patičce). Interní složky (`docs/`, `brand/`, `tools/`, `legent-agents/` …)
se na web **nepublikují**. Náhled nasazené podoby: `npm run pages` → `_site/`, kontrola `node tests/pages.mjs`.

## Domény

| Doména | Co na ní běží |
|--------|---------------|
| **legent.cz** | GitHub Pages z tohoto repozitáře: **kořen = nový web v nové identitě** (`koncept/`), `/puvodni/` = původní web ve staré identitě (vč. `/puvodni/legent/` = Legent AI). Zatím **bez indexace** ve vyhledávačích, dokud majitel nerozhodne, který web na doméně poběží (otázka 3). |
| **legacyenterprises.cz** | zatím nenasazeno (postup v [`docs/DEPLOY.md`](docs/DEPLOY.md)) |

## Úpravy obsahu

- **Text stránek** – přímo v `*.html` (komentáře v kódu označují sekce).
- **Hlavička a patička** se needitují ve stránkách, ale v `tools/partials/legacy|legent/*.html`;
  pak `npm run build` je propíše do všech stránek.
- **Firemní údaje** (IČO, e-mail, domény) – `site.config.json` → `npm run build`.
- **Formuláře a analytika** – `assets/js/config.js` (Legent: `legent/assets/js/config.js`).
- **Barvy a typografie** – proměnné na začátku `assets/css/site.css` / `legent/assets/css/legent.css`
  (koncept: `koncept/koncept.css`, proměnné `--c-*`).

Čisté HTML + CSS + JavaScript bez frameworku: stránky jdou otevřít přímo v prohlížeči,
hostovat kdekoli a upravovat i přímo na GitHubu.

## Příkazy

```bash
npm install          # jednorázově (fonty, validátor, axe-core)
npm run serve        # náhled na http://localhost:8080 (Legent AI: /legent/, koncept: /koncept/)
npm run build        # propsání sdílených partials do stránek
npm test             # build check + HTML validace + SEO kontrola + Playwright testy (odkazy, a11y, mobil, funkce)
npm run fonts        # přegenerování self-hosted fontů
node tools/images.mjs  # přegenerování ikon a OG obrázků
node tools/pdf.mjs     # přegenerování PDF z tools/pdf/*.html
```
