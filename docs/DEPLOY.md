# Nasazení webů Legacy Enterprises a Legent AI

Oba weby jsou čistě statické (HTML, CSS, JS, fonty, obrázky). Nepotřebují server, databázi
ani build při nasazení — stačí nahrát soubory. Níže jsou tři doporučené varianty.

---

## 0. Před spuštěním (checklist)

- [ ] `site.config.json` → doplnit **IČO, adresu sídla, spisovou značku** → `npm run build`
- [ ] Ověřit, že funguje **contact@legacyenterprises.cz** (nebo změnit e-mail v `site.config.json`
      a v `assets/js/config.js` + `legent/assets/js/config.js`)
- [ ] Nastavit **backend formulářů** (kap. 4) — jinak formuláře otevírají předvyplněný e-mail
- [ ] Doplnit fotky zakladatelů (volitelné, `o-nas.html`)
- [ ] `npm test` → musí skončit „✓ Všechny kontroly prošly“

---

## 1. Varianta A — GitHub Pages (nasazeno pro legent.cz)

Sestavení `tools/pages.mjs`: **kořen = nový web v nové identitě** (`koncept/`), `/puvodni/` = původní web ve staré identitě (vč. Legent AI v `/puvodni/legent/`). Skript selže, když by na hlavní adrese nebyla nová identita.

1. **Jednorázově na GitHubu:** repozitář `Legent` → **Settings → Pages → Build and deployment →
   Source: GitHub Actions**.
2. Tamtéž **Custom domain → `legent.cz`** → Save. (U nasazení přes Actions se doména bere jen
   z tohoto nastavení; soubor `CNAME` v kořeni je pro jistotu a pro jiné hostingy.)
3. Workflow `.github/workflows/pages.yml` se spustí při každém pushi do `main` nebo
   `claude/legacy-enterprises-website-nqfhe6`, ručně v záložce **Actions → Deploy GitHub Pages → Run workflow**.
   Publikuje jen veřejné soubory – bez `docs/`, `brand/`, `tools/`, `tests/`, `legent-agents/`, `*.md`,
   `site.config.json`.
4. **DNS u registrátora legent.cz:**
   - `A` záznamy pro `legent.cz` (apex): `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153`
   - volitelně `AAAA`: `2606:50c0:8000::153`, `2606:50c0:8001::153`, `2606:50c0:8002::153`, `2606:50c0:8003::153`
   - `CNAME` pro `www` → `nthuctuan.github.io`
   - po ověření domény (může trvat až 24 h) zapnout **Enforce HTTPS**.
   - doporučeno: Settings (účtu) → Pages → **Verified domains** → přidat `legent.cz` (TXT záznam),
     aby doménu nemohl převzít cizí repozitář.
5. **Indexace:** workflow má `INDEX: 'false'` – na legent.cz se publikuje `robots.txt` s `Disallow: /`,
   dokud majitel nerozhodne, který web na doméně poběží (otázka 3). Pak přepnout na `'true'`.

> GitHub Pages nepodporuje vlastní HTTP hlavičky – `_headers` platí jen pro Netlify / Cloudflare Pages.

### Soukromý repozitář a GitHub Pages

- Na tarifu **GitHub Free** funguje Pages **jen u veřejného repozitáře**. Po přepnutí na soukromý se web vypne.
- **GitHub Pro** (placený osobní tarif) dovoluje Pages i ze **soukromého** repozitáře. Samotný web na
  legent.cz je i pak veřejný (to je žádoucí), ale kód, dokumenty a historie vidí jen majitel a pozvaní.
- Postup: 1) koupit GitHub Pro (Settings → Billing and plans), 2) repozitář `Legent` → Settings → General →
  Danger Zone → **Change visibility → Make private**, 3) zkontrolovat Settings → Pages (zdroj GitHub Actions,
  doména legent.cz) a záložku Actions, že nasazení proběhlo.
- Zdarma alternativa: soukromý repozitář + **Cloudflare Pages** nebo **Netlify** (umí soukromé repozitáře
  i na bezplatném tarifu a navíc hlavičky z `_headers`) – viz varianta B.
- Claude Code k soukromému repozitáři přistupuje dál přes GitHub aplikaci Claude (musí mít repozitář povolený).

## 2. Varianta B — Netlify nebo Cloudflare Pages (doporučeno pro ostrý provoz)

Výhody: bezpečnostní hlavičky ze souboru `_headers`, Netlify Forms bez dalšího účtu, rychlé CDN.

**Legacy Enterprises**
- New site → Import from Git → repozitář `Legent`, větev `claude/legacy-enterprises-website-nqfhe6` (nebo `main`, až vznikne)
- Build command: *(prázdné)* · Publish directory: `/`
- Doména: `legacyenterprises.cz`

**Legent AI jako samostatný web** (vlastní doména `legent.cz`)
- Druhý site ze stejného repozitáře · Base/Publish directory: `legent`
- Doména: `legent.cz`
- Pak v `site.config.json` nastavte:
  ```json
  "legacy": { "legentUrl": "https://legent.cz/" },
  "legent": { "legacyUrl": "https://legacyenterprises.cz/" }
  ```
  a spusťte `npm run build` (odkazy mezi weby se přepnou na absolutní URL).
- V `legent/404.html` změňte `root="/legent/"` na `root="/"` a odkazy `/legent/…` na `/…`, pak `npm run build`.

## 3. Varianta C — Vercel

Stejně jako Netlify: *Framework preset: Other*, *Output directory* `.` (resp. `legent`).
Hlavičky z `_headers` Vercel nečte — při potřebě je přepište do `vercel.json`.

---

## 4. Formuláře (kontakt, waiting list, registrace kupce, výsledky testů)

Nastavení v `assets/js/config.js` (Legacy) a `legent/assets/js/config.js` (Legent):

| Služba | Cena | Nastavení |
|--------|------|-----------|
| **Netlify Forms** | zdarma do 100 odeslání/měs. | `provider: 'netlify'` (jen při hostování na Netlify; formuláře mají atribut `name`) |
| **Formspree** | zdarma do 50/měs. | založit formulář → `provider: 'json', endpoint: 'https://formspree.io/f/XXXX'` |
| **Web3Forms** | zdarma do 250/měs. | `provider: 'json', endpoint: 'https://api.web3forms.com/submit', extra: { access_key: '…' }` |
| Vlastní API / Make / n8n webhook | — | `provider: 'json', endpoint: 'https://…'` (POST JSON) |

Bez nastavení (`provider: 'mailto'`) formulář otevře e-mailový program s předvyplněnou zprávou.

**GDPR:** zvolenou službu doplňte do `ochrana-osobnich-udaju.html` (kap. 4 — příjemci) a uzavřete s ní
smlouvu o zpracování (u Formspree/Web3Forms je součástí podmínek).
Každý formulář má ochranu proti spamu (skryté pole „honeypot“) a povinný souhlas.

## 5. Měření návštěvnosti (volitelné, bez cookies)

V `config.js` nastavte např.:
```js
analytics: { provider: 'plausible', domain: 'legacyenterprises.cz' }
```
Plausible ani Umami nepoužívají cookies → **není potřeba cookie lišta**. Formuláře a dokončení
testů se automaticky posílají jako události (cíle). Po zapnutí aktualizujte `cookies.html`.

## 6. Vyhledávače a AI asistenti

1. **Google Search Console** → přidat doménu (ověření DNS TXT záznamem) → *Sitemaps* →
   `https://legacyenterprises.cz/sitemap.xml` (a `https://legent.cz/sitemap.xml`).
2. **Bing Webmaster Tools** → import z Search Console (Bing napájí i Copilot a ChatGPT search).
3. `robots.txt` povoluje vyhledávače i AI crawlery (GPTBot, ClaudeBot, PerplexityBot, Google-Extended).
4. `llms.txt` (kořen i `/legent/`) — stručný popis firmy pro AI asistenty.
5. **Google Business Profile** pro Legacy Enterprises (Praha) — zvyšuje důvěryhodnost a lokální dohledatelnost.
6. Sitemap se generuje automaticky (`npm run build` → `tools/seo.mjs`).

## 7. Úpravy obsahu po spuštění

- Text stránek: přímo v `*.html` (lze i v GitHubu přes ikonu tužky).
- Hlavička/patička: `tools/partials/legacy|legent/*.html` → `npm run build`.
- PDF přílohy: šablony `tools/pdf/*.html` → `node tools/pdf.mjs`.
- OG obrázky, ikony, loga: `node tools/images.mjs`.
- Nový článek do Insights: zkopírovat existující článek v `insights/`, upravit, přidat kartu do
  `insights/index.html` a odkaz do `llms.txt`, pak `npm run build` (aktualizuje sitemapu).
- Po každé změně: `npm test`.
