# Identita Legacy Enterprises – LEGENT

Schválené logo: **návrh č. 120 „Finální podoba“** (majitel schválil 13. 12. 2026).
Vše v této složce generuje `tools/brand/identity.py` (PNG náhledy `node tools/brand/render.mjs identity`,
šablony DOCX/PPTX a favicon.ico `python3 tools/brand/identity.py --office`). Needitovat ručně – upravit generátor a spustit znovu.

## Myšlenka

| Znak | Tvar | Význam |
|---|---|---|
| L | šipka → | rozjezd – zahájení podnikání |
| G | šipka ↻ | rozvoj – restart, růst |
| T | šipka ↑ | nástupnictví – předání nástupci i prodej firmy |
| E, E, N | tři proužky | kontinuita; G-E-N uprostřed = výměna generací |

Pracovní slogan: **Připraveni na budoucnost?** (ještě se doladí). Význam šipek: **Rozjezd · Rozvoj · Nástupnictví**.

## Obsah

- **`tiskoviny/manual-znacky.pdf`** – manuál značky (9 stran A4: myšlenka, varianty loga, ochranná zóna a zákazy, symbol
  a piktogramy, barvy, písmo, použití); náhledy stran `nahledy/manual-01…09.png`.
- `logo/` – horizontální logo ve variantách Grafit (`horizontalni`, výchozí), Noc, Bílé, Půlnoční modrá, Černé;
  s popisem LEGACY ENTERPRISES (`s-popisem*`); symbol G (`symbol*`); favicon (SVG, PNG 16/32/64, ICO), apple-touch-icon,
  ikona aplikace 192/512 px. SVG jsou čisté křivky, PNG k rychlému použití.
- `piktogramy/` – rozjezd (L), rozvoj (G), nástupnictví (T), černé i bílé.
- `tokens.css`, `paleta.json` – barvy (HEX, RGB, orientační CMYK, podíl, role) a písma.
- `sablony/` – `dopis.docx`, `report.docx`, `prezentace.pptx`, `podpis-emailu.html`.
- `tiskoviny/` – `vizitka.pdf`, `hlavickovy-papir.pdf`.
- `nahledy/` – web, LinkedIn, vizitka, hlavičkový papír, šablony.
- `archiv/` – finální návrhy 113–120, čestná uznání (pod názvem), skica konceptu a ruční verze majitele v1–v10.
  Jen pro záznam, dál se s nimi nepracuje.

## Barvy

| Název | HEX | Podíl | Role |
|---|---|---|---|
| Černá | #0D0D0D | 50 % | logo, nadpisy, text, tlačítka, tmavé plochy |
| Papír | #F6F5F1 | 28 % | podklad |
| Bílá | #FFFFFF | 12 % | karty, logo a text na černé |
| Kouř | #5F6672 | 4 % | vedlejší text na světlém (5,3 : 1) |
| Stříbro | #BEC2C8 | 3 % | proužky ve variantě Noc, vedlejší text na černé (10,9 : 1) |
| Půlnoc | #2E3C4E | 3 % | proužky ve variantě Půlnoční modrá, druhá barva grafů a ploch |

Bez křiklavého akcentu: odkazy a tlačítka jsou černé (na tmavém bílé), odkazy podtržené. Stříbro vzniklo posunem
původní šedi o 50 % k bílé, Půlnoc posunem břidlicové modré o 50 % k černé (rozhodnutí majitele 14. 12. 2026),
aby rozdíl mezi šipkami a proužky byl jemnější.

## Písmo

Manrope (nadpisy 700–800, popisky 600) + Inter (text 400–600). Obě zdarma (SIL OFL), s českou diakritikou,
statické řezy v `brand/fonts/`. Pro šablony DOCX/PPTX nainstalujte „Manrope“ a „Inter“ do počítače.

## Pravidla loga

- Ochranná zóna = výška proužku E (≈ 0,2 výšky loga) kolem dokola.
- Minimální šířka: horizontální 16 mm / 80 px, s popisem 30 mm / 140 px.
- Nedeformovat, neotáčet, nepřebarvovat mimo varianty, bez stínů a obrysů. Na fotkách varianta Bílé.

## Před zavedením

1. Rozhodnout o shodě názvu Legent s divizí Legent AI.
2. Rešerše ochranné známky (ÚPV, EUIPO, TMview), ideálně s patentovým zástupcem.
3. Přenést identitu na web (zatím zůstává původní modrá se zlatou) – až na pokyn majitele.

CMYK hodnoty jsou orientační převod z RGB – před tiskem nechte ověřit tiskárnou. Kontakty na vizitce a v šablonách jsou ukázkové.
