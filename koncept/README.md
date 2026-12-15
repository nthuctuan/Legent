# Koncept nového úvodního webu (`koncept/`)

Jednostránkový web Legacy Enterprises podle schváleného loga 120 (LEGENT ze šipek a proužků).
**Na legent.cz je tento web hlavní** (nasazení `tools/pages.mjs`: `koncept/` → kořen, původní web → `/puvodni/`,
odkaz „Původní web“ v patičce; odkazy `../` se při nasazení přepíší na `puvodni/`). Kontrola: `node tests/pages.mjs`.

Je to **koncept k prezentaci cílové skupině**: `noindex`, nepoužívá partials, starý web v kořeni
zůstává beze změny, dokud majitel nerozhodne (otázka 18 v `OPEN-QUESTIONS.md` na Google Drive, složka Claude session).

Stav k 14. 12. 2026: **kolo 7** (historie kol: `ROADMAP.md` na Google Drive #F29–#F35, závazná pravidla: `CLAUDE.md`).

## Soubory

| Soubor | Co v něm je |
|--------|-------------|
| `index.html` | obsah všech kapitol; prázdné **kotvy `[data-a]`** určují, kudy jede šipka |
| `koncept.css` | vzhled; barvy jen v `--c-*`, rozměry v tokenech na začátku `:root` |
| `koncept.js` | šipka („had“) – dráhy, připnutí, scéna GEN, hodiny; ladění v objektu `SETTINGS` |
| `pripadova-studie.html`, `studie.css`, `studie.js` | případová studie (výzkum Legacy podle PPS): kapitoly 1–7, grafy HTML/SVG, **prezentační režim** (P nebo `?prezentace`, ← →, F, Esc); každá `section.slide` = snímek. ToDo: verze spíš pro klienty (viz `CLAUDE.md`) |
| `venture-studio.html` | „Připravujeme“ – **důležité ToDo** (otázka 19) |
| `fonts/`, `img/` | self-hosted Manrope + Inter, logo a favicon z identity |

## Jak web funguje (krátce)

- **Jedna šipka**, nikdy nezmizí. Pohyb je navázaný na scroll a jede jako had: hlava po jedné dráze
  se zaoblenými zatáčkami, tělo ji následuje stejnou cestou.
- Cesta: dlouhý svislý proužek (úvod) → hrot ↓ → **01 Rozjezd** (kapitola se připne, šipka projede
  naší časovou osou a nechá stopu; osa „bez naší pomoci“ jede poloviční rychlostí) → vpravo dolů →
  **tři vrstvy** (tři ztlumené proudy za rámečkem Venture Studia, odrážky začernají = E) →
  **02/03 připnutá scéna** (G, E z odrážek, N → GEN, text 03; E a N zajedou do G, šipka opíše ∞) →
  na hraně tmavé/světlé plochy se naráz otočí na **↑ (T)** → v 04 stojí ve stejné výšce okna →
  v **Otázkách** se otočí kolem konce a nakreslí kruh (sloupec ≈ 25 % vlevo, otázky ≈ 75 %) →
  v **Kontaktu** hodiny, ručička tiká v reálném čase vždy od nuly.
- Připnuté úseky se počítají ve „virtuální“ stránce bez délek připnutí (`vOf`, `sOf`, `rectV` v JS),
  takže šipka jede přesně s obsahem.
- Rozložení: dráhy jsou `--lane-x` od okraje obsahu, **vlevo i vpravo stejně**; sloupec textu má
  `--text-in` z obou stran (odvozeno z šířky G, aby G nevjelo do textu).

## Co kde dolaďovat

| Chci změnit | Kde |
|-------------|-----|
| rychlost šipky, poloměr zatáček, hroty | `SETTINGS.hSpeed`, `turn`, `arm/angle`, `gArm`, `tArm` |
| časování scény GEN (G, E, N, texty, ∞) | `SETTINGS.scene` (podíly 0–1 délky připnutí) |
| délka připnutí scény | `--pin` v `koncept.css` (počítač 120vh, mobil 110vh) |
| hodiny | `SETTINGS.clockTurns`, `tick`, `faqLead`; velikost `--clock` |
| vzdálenost dráhy od okraje, šířka obsahu | `--lane-x` (24 px, mobil 10 px), `--wrap` (1320 px) |
| barvy | jen `--c-*` na začátku `koncept.css` (paleta se ještě doladí – otázka 17) |
| texty | přímo `index.html` (česky, čísla se zdrojem, žádné nepodložené sliby) |

Po změně textu, který mění výšky bloků, se dráhy přepočítají samy (měří se z kotev při načtení
a změně velikosti okna).

## Kontrola po úpravě

```bash
npm test                                            # celý web (build, HTML, SEO, Playwright)
node tools/koncept/sheet.mjs /tmp/k 1440 900 24     # 24 snímků celé stránky + chyby JS + přetečení
python3 tools/koncept/montage.py /tmp/k 6 0.25      # → /tmp/k-sheet.png (přehled)
node tools/koncept/sheet.mjs /tmp/m 390 844 30      # mobil
node tools/koncept/zoom.mjs /tmp/g 1440 900 '#rozvoj:0:1.2:12'   # detail scény GEN
node tools/koncept/overflow.mjs                     # mobil: nic nesmí přesahovat vpravo ([] = OK)
node tools/koncept/tick.mjs                         # hodiny tikají a po návratu začínají od nuly
```

Kontrolovat vždy 1440, 1280, 1024 a 390 px (počítač, notebook, tablet, telefon).
Výsledky kola 7: bez chyb JS, bez vodorovného přetečení na 1440 / 1024 / 390 px.

## Náhled pro majitele (claude.ai Artifact)

```bash
python3 tools/koncept/preview.py /tmp/nahled   # kopie s odkazy ../ nahrazenými textem
```

Pak zveřejnit `/tmp/nahled/index.html` přes Artifact (s `koncept.css`, `koncept.js`, podstránkami,
`fonts/` a `img/` jako soubory). Stávající náhled: https://claude.ai/artifact/RtRhoVeQPtdVckncB1NnmM
(aktualizovat tentýž odkaz, ne zakládat nový).

## Otevřené body

- **Venture Studio** – stránka `venture-studio.html` (otázka 19).
- **Případová studie** – podklady od majitele (otázka 18).
- „S námi můžete ušetřit **až 50 %** svého času“ je formulace majitele – před zveřejněním podložit,
  jinak zmírnit; časové osy jsou názorné (otázka 19).
- Statistiky v kapitole 03 (40 tis. firem – AMSP ČR, 58 % – Helas & Talers 2026) před spuštěním
  ověřit u zdroje.
- **Otestovat na skutečných telefonech a tabletech** (otázka 18).
- **Barevné schéma** se ještě doladí (otázka 17).
- Rozhodnout, zda koncept nahradí kořenovou `index.html` a co s podstránkami starého webu.
