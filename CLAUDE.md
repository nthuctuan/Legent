# Paměť projektu (pro Claude Code a další přispěvatele)

Repozitář (GitHub `nthuctuan/Legent`, dříve `nthuctuan/BP`) obsahuje dva statické weby a sadu AI agentů.
**Navázání v novém sessionu: nejdřív majiteli připomeňte `PRISTI-SESSION-NAPRED.md` na Google Drive** (schválené úkoly: CTA/konverze leadů, texty, studie pro klienty, proslov, převod starého webu, ToDo a priority), pak `PREDANI.md`.

**Interní dokumenty jsou od 14. 12. 2026 na Google Drive** ve složce [Claude session](https://drive.google.com/drive/folders/1hOwTt2wVVrL1HNG_L740DkmvZpEU2rzO)
(id `1hOwTt2wVVrL1HNG_L740DkmvZpEU2rzO`): `PREDANI.md` (předání), `OPEN-QUESTIONS.md` (otázky a **PRIORITA –
nesrovnalosti k odstranění**), `ROADMAP.md` (plán a deník prací). Číst a aktualizovat přes konektor Google Drive
(`search_files` s `parentId`, `read_file_content`, `update_file`); konektor smí měnit jen soubory, které sám vytvořil.
Na GitHub (veřejný repozitář) patří jen weby, kód, značka a technické dokumenty – žádné interní ani obchodní údaje.
**Priorita (majitel 14. 12.):** odstranit zbylé nesrovnalosti – seznam nahoře v `OPEN-QUESTIONS.md` na Drive.
**Případová studie (15. 12.):** `koncept/pripadova-studie.html` = výzkum Legacy Enterprises podle PPS (formát předmětu 1–7,
prezentační režim klávesou P / `?prezentace`). Cílovka: nejdřív výuka a akademičtí i profesní partneři, ale **i potenciální klienti
a zájemci o podnikání**. **ToDo:** předělat spíš pro klienty (hlavní rámec = výzkum Legacy, akademický kontext střídmě v metodice
a patičce); proslov (`PROSLOV-PPS.md` na Drive) má příště i přesvědčovat a prodávat. Nesrovnalosti PPS × weby/dokumenty
a chyby v PPS: `TODO-PPS-2026-12-15.md` na Drive (stránka drží znění PPS, ostatní weby se zatím neměnily).
Bývalý spoluzakladatel (dřívější CTO) v projektu není a nesmí se nikde uvádět (jméno je v `OPEN-QUESTIONS.md` na Drive); IČO Legacy Enterprises je **30341884**.

- `/` – **Legacy Enterprises** (pre-exit příprava a prodej MSP; CZ, `en/`, `vi/`)
- `/legent/` – **Legent AI** (AI agenti a automatizace pro MSP; CZ, `legent/en/`)
- `/legent-agents/` – sada agentů Legent AI (Node.js, Claude API), koncept v `legent-agents/docs/KONCEPT.md`

## Rozhodnutí majitele (závazná)

- **Dřívější produktové projekty Venture Studia jsou zrušené (6. 12. 2026)** a nesmí se nikde zmiňovat ani přidávat zpět
  (weby, dokumenty, PDF, texty). Divize **Venture Studio** zůstává, ale bez konkrétních produktů
  (teze studia + partnerství); zda ji ponechat, je otevřená otázka č. 11 v `OPEN-QUESTIONS.md` (Google Drive).
- **Branding (12. 12. 2026):** návrhy celé identity A Klenák, B Štafeta, C Letokruhy majitel zamítl. Od teď
  navrhovat **jen jednoduchá loga** (`brand/logo-navrhy/`, generátor `tools/brand/logos.py`); celou identitu
  (paleta, šablony, tiskoviny) dělat až po schválení konkrétního loga. Web zatím zůstává v původní modré se zlatou.
  **Hlavní koncept (13. 12. 2026, vybral majitel): LEGENT ze šipek a proužků** – skica `brand/logo-navrhy/koncept-skica.png`.
  Písmena L, G, T jsou šipky: 1. rozjezd / zahájení podnikání (→), 2. rozvoj / restart (↻), 3. exit / nástupnictví (↑);
  E, E, N jsou tři proužky; G-E-N uprostřed = základní symbolika výměny generací. Kolo 13 (90–98) = první provedení
  (`_legent()`), majiteli se nelíbilo písmo → kolo 14 (99–105) v elegantnějších/modernějších proporcích (`_legent2()`:
  vlasová linka, kontrast, geometrický, široký, úzký, kurzíva, tučné GEN) bez výběru → majitel poslal inspiraci
  (tučná geometrická písmena se šipkou vestavěnou do tvaru: L ↗, G se šipkou místo zobáčku, N ze zaoblených tahů / „sponka“)
  → kolo 15 (106–112, `_legent3()`) → majitel ručně nakreslil 10 verzí LEGENT v1–v10 (`brand/logo-navrhy/vlastni/`)
  v požadovaném stylu. Jejich změřený zlatý střed (medián, poměr k výšce H): tah 0,205 H; šířky L 1,02 · E 0,91 · G 1,08 ·
  N 0,99 · T 0,92 H; mezera 0,27 H; hrot L pod účaří 0,2 H; hlava T 0,53 H; kolmé písmo, rovné proužky E, N ze tří proužků
  se šikmými spárami, G s hrotem ↗ v rohu. **Finální návrhy 113–117** (`_legent4(rA, rS)`, `GOLD`): 113 Zlatý střed (vše ostré),
  114 Měkké šipky, 115 Měkká písmena, 116 Lehký, 117 Silný – ostatní kombinují oblé (r) a ostré hrany šipek L-G-T
  vs. písmen E-E-N pro menší kontrast. **Nové návrhy 118 Vlna a 119 Klidná vlna** (`soft=` v `_legent4`, `_rpoly`):
  113 se stejnými šipkami, písmena E, E, N s mírně oblými rohy (≈ polovina zaoblení ze 115); E má oblejší levý horní
  a pravý dolní roh (vlna, tok doprava), N z lichoběžníků se zaoblenými hroty; majiteli se líbilo E ze 118, N ani v jednom (krajní lichoběžníky
  vystupovaly ven). **Finální podoba 120** (`FINAL_SOFT`, `s_final`): šipky ze 113, E ze 118, N = šikmý tah z rohu do rohu
  oříznutý svislými hranami (krajní lichoběžníky lícují se svislými tahy), levý horní a pravý dolní roh šikmého tahu oblé
  jako vlna v E – **majitel 120 schválil (13. 12. 2026) jako finální logo**; k návrhům a čestným uznáním se už nevracet
  (archiv `brand/legacy-enterprises/archiv/`). **Identita** podle 120 je v `brand/legacy-enterprises/` (generátor
  `tools/brand/identity.py`, manuál `tiskoviny/manual-znacky.pdf`): symbol = G, varianty Grafit, Noc, Bílé, Půlnoční modrá,
  Černé (**Kobalt vypuštěn** 14. 12.); paleta Černá/Papír/Bílá/Kouř/**Stříbro #BEC2C8** (proužky Noc = původní šeď o 50 % blíž bílé)/
  **Půlnoc #2E3C4E** (proužky Půlnoční modré = břidlice o 50 % blíž černé), bez křiklavého akcentu; písmo Manrope + Inter;
  šipky = **Rozjezd · Rozvoj · Nástupnictví** (nástupnictví = předání i prodej; ne „předání“); pracovní slogan
  **„Připraveni na budoucnost?“** (ještě se doladí); web identitu převezme až na pokyn majitele. **ToDo:** barevné schéma se ještě doladí (majitel 14. 12.).
  **Nový úvodní web** (14. 12., koncept k prezentaci cílovce) je v `koncept/` (dokumentace `koncept/README.md`, kontrolní skripty `tools/koncept/`) – jednostránkový, nepoužívá partials, je `noindex`,
  starý web zůstává, dokud majitel nerozhodne. První verzi majitel hodnotil 3/10 → **přestavba podle jeho skici**:
  úvod na střed se zvýrazněnými klíčovými slovy, v liště „Případová studie“ (zatím jen stránka `koncept/pripadova-studie.html`
  „Připravujeme“ – obsah dodá majitel později) + CTA **„Připraveni na změnu“** (odpověď na slogan); „Domluvit rozhovor“ je
  dál na stránce; přidané Otázky a odpovědi. **Šipka je pořád jedna, nikdy nezmizí, pohyb je navázaný na scroll a jede jako had/ryba** (hlava jede po jedné dráze se zaoblenými zatáčkami, tělo ji následuje stejnou cestou – vždy ve směru hlavy, žádné skoky do strany ani zlomy). Kolo 4 (14. 12.): šipka o 50 % užší; souměrný sloupec textu (`--text-in` od levého i pravého okraje obsahu, kolo 6); vodorovná rychlost všude stejná (`SETTINGS.hSpeed`). Průběh: dlouhý svislý proužek → prvním scrollem vyroste hrot ↓ → kapitola 01 Rozjezd se připne a šipka projede naší časovou osou (dvě stejně dlouhé osy těsně nad sebou, mezi nimi názvy 5 milníků s podtexty – založení, systémy, procesy, první zákazníci, první výsledky; osa „bez naší pomoci“ jde poloviční rychlostí; „až 50 % času“ je formulace majitele) → vpravo dolů → tři ztlumené proudy projedou celou šířkou přes blok Venture Studio (CTA, stránka `koncept/venture-studio.html` je **důležité ToDo**, otázka 19), šedé odrážky Lidé/Procesy/Čísla začernají (E) a za nimi se proudy spojí → dolů do připnuté scény 02: stočí se do G, proužky odrážek se složí do E, text 02 zmizí, dokreslí se N → GEN + text 03 „Obměna generací“ → ↑ (T z loga) v 04 Nástupnictví (kolo 5: E a N zajedou do G, šipka opíše ležatou osmičku ∞ a z levého kraje smyčky jede dolů; na hraně tmavé a světlé plochy se naráz otočí na ↑) → v 04 stojí ve stejné výšce okna → jen během Otázek se otočí kolem svého konce s kruhem (Otázky mají vlevo sloupec ≈ 25 % pro hodiny, otázky ≈ 75 %; kolo 7) → v Kontaktu hodiny, ručička tiká v reálném čase vždy od nuly. Šipka má vpravo stejný odstup od okraje jako vlevo, dráhy jsou blízko okraje (`--lane-x` 24 px, obsah `--wrap` 1320 px; mobil ToDo otestovat); stopa na naší ose; Venture Studio v rámečku nad šipkou. Mobil: osy svisle, tvary menší, hodiny až u Kontaktu. Dráhy se staví z kotev `[data-a]` v HTML ve „virtuální“ stránce bez délek připnutí, řízení `koncept/koncept.js` (SETTINGS), barvy jen v `--c-*` v `koncept/koncept.css`. Tělo G je souvisle oblé až do rohu hrotu (jako ve v5),
  rovná jsou jen dvě kolmá, stejně dlouhá ramena hrotu ↗ (svislé až na účaří) – žádný zlom ani rovná násada.
  Barvy: majiteli se líbí Grafit a Noc; palety stavět na černé (ne tmavě modré): Grafit, Noc, Půlnoční modrá
  (černé šipky + břidlicově modré proužky), Kobalt (černé proužky + kobaltové šipky). **Čestná uznání** (honorable mentions,
  uvádět názvem, ne číslem): Čistý, Posun, Přechod, Přepínač, Korektura, Odraz, Rastr – `SHORTLIST` v `logos.py`,
  soubory pod názvem v `brand/logo-navrhy/cestna-uznani/`. Historie kol:
  Kola 2 (02–08) a 3 (09–16, styly písma) nevybrána;
  kolo 4 (17–24, obrazové symboly) hodnoceno 7/10 – graficky dobré, ale příliš obecné vůči podstatě firmy.
  Kolo 5 (25–32, symboly podstaty): líbily se **myšlenky 26 Odkaz** (legacy = odkaz = článek řetězu) a
  **28 Včas** (přesýpací hodiny, příprava 18–36 měsíců předem), ne jejich provedení. Kolo 6 (33–42) bez výběru; majitel pak chtěl zkusit kratší název **„Legent“** (LEGacy ENTerprises) v novém/jedinečném stylu → kolo 7 (43–50, slovní značky „Legent“), z něj vybrány 43, 46, 48, 49, 50; kolo 8 (51–58, jejich rozvinutí) bez výběru; kolo 9 (59–65, hra Legent × legend), z něj 13. 12. dodatečně vybrány 60 a 64; kolo 10 (66–73, pro cílovou skupinu: hodnota, předání, důvěra, varianty s popisem „příprava a prodej firem“) bez výběru; kolo 11 (74–81, nové styly: šablona, pixel, retro, art deco, neon, rastr, glitch, švýcarský), z něj vybrána 79 Rastr; kolo 12 (82–89, šipky a křížky) bez výběru; pak majitel vybral vlastní koncept (viz výše). Cílovka = majitelé zavedených firem, logo je musí zaujmout. Pozor: „Legent“ je zároveň název divize Legent AI – použití pro mateřskou firmu by značky sloučilo (rozhodnutí majitele). Logo má vystihovat podstatu Legacy.
- Vietnamská stránka `vi/index.html` zůstává – je o službách Legacy Enterprises pro vietnamské podnikatele
  v ČR (nástupnictví, prodej firmy).

- **Domény (14. 12. 2026):** majitel má jen **legacyenterprises.cz** a **legent.cz** – žádné legent.ai
  (všechny odkazy přepsány na legent.cz). Zda legent.cz patří webu Legent AI, nebo mateřské značce, je otevřené (otázky 3 a 16), do rozhodnutí zůstává u Legent AI.
  **legent.cz = GitHub Pages** z repozitáře Legent (`.github/workflows/pages.yml` → `tools/pages.mjs`, `CNAME`; publikuje jen veřejné soubory, zatím `INDEX: 'false'` = bez indexace).
  **⚠ ZÁVAZNÉ (majitel 15. 12. 2026, nesrovnalost se nesmí opakovat): hlavní web = NOVÁ identita.** Na hlavní adrese domény
  musí být vždy web v nové identitě (šipka, logo LEGENT 120, Manrope + Inter) – dnes `koncept/`, který `tools/pages.mjs` nasadí
  do kořene. Původní web (stará modrá se zlatou, staré služby, vč. `/legent/`) zůstává jen jako archiv v `/puvodni/`, odkazovaný
  minimalistickým odkazem „Původní web“ v patičce nového webu. Nové stránky, služby a texty dělat **v nové identitě**; starý web
  nerozšiřovat a neodkazovat z něj jako z hlavního. Pojistky: `tools/pages.mjs` (nasazení selže, když kořen není nová identita)
  a `tests/pages.mjs` v `npm test`. (Chyba 14.–15. 12.: Pages publikovaly kořen repozitáře = starou identitu.)
  Zdroj Pages = **GitHub Actions** (přepnuto 15. 12.); nikdy nevracet na „Deploy from a branch“ (publikoval by starý kořen).
  Žádná e-mailová schránka zatím neexistuje; weby uvádějí contact@legacyenterprises.cz (otázka 2).

## Konvence

- Čisté HTML/CSS/JS bez frameworku, fonty self-hosted, žádné cookies, žádné externí skripty.
- Hlavička a patička se needitují ve stránkách: `tools/partials/<web>/*.html` → `npm run build`.
- Firemní údaje v `site.config.json`; chybějící údaje jsou označené `[doplnit]` (viz `OPEN-QUESTIONS.md` na Google Drive).
- Pravidla kontroly faktur (`legent-agents/src/validators`, `src/rules`) se buildem kopírují do
  `legent/assets/js/agents/` – needitovat kopie.
- Před commitem: `npm test` (web) a `cd legent-agents && npm test` (agenti).
- Texty v češtině, ověřitelná čísla se zdrojem, žádné nepodložené sliby.
- Plán a log prací: `ROADMAP.md` na Google Drive; výsledky testů: `docs/QA-REPORT.md`.
