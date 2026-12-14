"""Vizuální identita LEGENT (Legacy Enterprises) – schválené logo 120 (13. 12. 2026).

  python3 tools/brand/fonts.py                # statické řezy písem (Manrope, Inter) → brand/fonts
  python3 tools/brand/identity.py             # loga, ikona, piktogramy, tokeny, tiskoviny (HTML), archiv návrhů
  node tools/brand/render.mjs identity        # PNG loga a ikony, PDF tiskoviny, náhledy
  python3 tools/brand/identity.py --office    # šablony DOCX/PPTX, favicon.ico, náhledy šablon (potřebuje PNG)

Výstup: brand/legacy-enterprises/. Geometrie loga je v tools/brand/logos.py (_legent4 + FINAL_SOFT).
"""
import json, os, re, shutil, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build
import logos
from build import _num, cmyk, rgb, PERSON

ROOT = build.ROOT
OUT = os.path.join(ROOT, 'brand', 'legacy-enterprises')
NAVRHY = os.path.join(ROOT, 'brand', 'logo-navrhy')
FONTS = build.FONTS
PRINT = build.PRINT
H = 60.0                                     # výška písmen loga (x)

NAME = 'Legent – Legacy Enterprises'
TAGLINE = 'Připraveni na budoucnost?'          # pracovní slogan (majitel 14. 12. 2026, ještě se doladí)
STEPS = 'Rozjezd · Rozvoj · Nástupnictví'            # význam šipek L, G, T
COLORS = [
    {'id': 'cerna', 'name': 'Černá', 'hex': '#0D0D0D', 'role': 'Hlavní barva – logo, nadpisy, text, tlačítka, tmavé plochy', 'share': 50},
    {'id': 'papir', 'name': 'Papír', 'hex': '#F6F5F1', 'role': 'Podklad – web, tiskoviny, prezentace', 'share': 28},
    {'id': 'bila', 'name': 'Bílá', 'hex': '#FFFFFF', 'role': 'Karty, logo a text na černé', 'share': 12},
    {'id': 'kour', 'name': 'Kouř', 'hex': '#5F6672', 'role': 'Vedlejší text a popisky na světlém (5,3 : 1 na papíru)', 'share': 4},
    {'id': 'stribro', 'name': 'Stříbro', 'hex': '#BEC2C8', 'role': 'Proužky E-E-N ve variantě Noc, vedlejší text na černé (10,9 : 1), vlasové linky', 'share': 3},
    {'id': 'pulnoc', 'name': 'Půlnoc', 'hex': '#2E3C4E', 'role': 'Proužky E-E-N ve variantě Půlnoční modrá, druhá barva grafů a ploch (11,2 : 1 na bílé)', 'share': 3},
]
K = {c['id']: c['hex'] for c in COLORS}

# varianty loga: soubor → (popis, pozadí náhledu, barva proužků E-E-N, barva šipek L-G-T)
VARIANTS = {
    'horizontalni': ('Základní – Grafit', K['papir'], K['cerna'], K['cerna']),
    'horizontalni-bila': ('Bílé – na černé a na fotkách', K['cerna'], K['bila'], K['bila']),
    'horizontalni-noc': ('Noc – na černé', K['cerna'], K['stribro'], K['bila']),
    'horizontalni-pulnocni': ('Půlnoční modrá', K['bila'], K['pulnoc'], K['cerna']),
    'horizontalni-cerna': ('Jednobarevné černé – razítka, gravura, fax', K['bila'], '#000000', '#000000'),
}
PICTO = {'rozjezd': (0, 'L → rozjezd, zahájení podnikání'), 'rozvoj': (2, 'G ↻ rozvoj, restart'),
         'nastupnictvi': (5, 'T ↑ nástupnictví – předání nástupci i prodej firmy')}


# ---------------------------------------------------------------- geometrie
def _logo(stripes, arrows):
    col = logos._cols(stripes, L=arrows, G=arrows, T=arrows, Lh=arrows, Gh=arrows, Th=arrows)
    body, w, t, b = logos._legent4(col, H=H, soft=logos.FINAL_SOFT)
    return body, w, t, b


def svg(w, h, body, title=NAME):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {_num(w)} {_num(h)}" width="{_num(w)}" height="{_num(h)}" '
            f'role="img" aria-label="{title}"><title>{title}</title>{body}</svg>\n')


def logo_svg(stripes, arrows):
    body, w, t, b = _logo(stripes, arrows)
    return svg(w, b - t, f'<g transform="translate(0 {_num(-t)})">{body}</g>')


def letter(idx, color):
    """Jedno písmeno loga jako samostatný tvar: (tělo, x0, x1, y0, y1)."""
    _logo(color, color)
    parts, marks = logos._legent4.parts, logos._legent4.marks
    (i0, x0), (i1, x1) = marks[idx], marks[idx + 1]
    s = 0.205 * H
    ov = 0.012 * H
    if idx == 0:                         # L: šipka přesahuje 0,2 H pod účaří
        return ''.join(parts[i0:i1]), 0.0, logos.GOLD['WL'] * H, 0.0, 1.2 * H
    if idx == 2:
        return ''.join(parts[i0:i1]), x0, x0 + logos.GOLD['WG'] * H, -ov, H + ov
    if idx == 5:
        return ''.join(parts[i0:i1]), x0, x0 + logos.GOLD['WT'] * H, -ov, H
    gap = logos.GOLD['gap'] * H
    return ''.join(parts[i0:i1]), x0, x1 - gap, 0.0, H


def square(idx, color, size=100.0, pad=0.0, bg=None, radius=0.0):
    """Písmeno vycentrované ve čtverci size × size s okrajem pad (poměr ke straně)."""
    body, x0, x1, y0, y1 = letter(idx, color)
    w, h = x1 - x0, y1 - y0
    k = size * (1 - 2 * pad) / max(w, h)
    tx = size / 2 - (x0 + w / 2) * k
    ty = size / 2 - (y0 + h / 2) * k
    back = f'<rect width="{_num(size)}" height="{_num(size)}" rx="{_num(radius)}" fill="{bg}"/>' if bg else ''
    return back + f'<g transform="translate({_num(tx)} {_num(ty)}) scale({_num(k)})">{body}</g>'


def lockup_desc(stripes, arrows, text_color):
    """Logo s popisem LEGACY ENTERPRISES zarovnaným na šířku loga."""
    body, w, t, b = _logo(stripes, arrows)
    cap = 0.3 * H
    base = b + 0.24 * H + cap
    track = build.justify('Manrope-SemiBold', 'LEGACY ENTERPRISES', cap, w)
    d, _ = build.text_path('Manrope-SemiBold', 'LEGACY ENTERPRISES', cap, 0, base, track)
    return svg(w, base - t + 0.5, f'<g transform="translate(0 {_num(-t)})">{body}<path fill="{text_color}" d="{d}"/></g>')


# ---------------------------------------------------------------- tokeny
def tokens():
    lines = ['/* LEGENT – Legacy Enterprises: barvy a písmo (identita schválená 13. 12. 2026) */', ':root {']
    for c in COLORS:
        lines.append(f'  --le-{c["id"]}: {c["hex"]}; /* {c["name"]} – {c["role"]} */')
    lines += ['  --le-font-display: "Manrope", "Inter", Arial, sans-serif; /* nadpisy 700–800 */',
              '  --le-font-text: "Inter", Arial, sans-serif; /* text 400–600 */',
              '  --le-radius: 6px; /* mírně oblé rohy jako proužky E */', '}']
    return '\n'.join(lines) + '\n'


def palette():
    return [{**c, 'rgb': rgb(c['hex']), 'cmyk_orientacni': cmyk(c['hex'])} for c in COLORS]


# ---------------------------------------------------------------- tiskoviny (HTML → PDF/PNG v render.mjs)
FACES = ''.join(f'@font-face{{font-family:"{fam}";src:url("file://{FONTS}/{f}.ttf");font-weight:{w};}}'
                for fam, f, w in [('Manrope', 'Manrope-ExtraBold', 800), ('Manrope', 'Manrope-Bold', 700),
                                  ('Manrope', 'Manrope-SemiBold', 600), ('Manrope', 'Manrope-Medium', 500),
                                  ('Inter', 'Inter-Regular', 400), ('Inter', 'Inter-Medium', 500), ('Inter', 'Inter-SemiBold', 600)])


def page(css, body, w, h):
    return (f'<!doctype html><html lang="cs"><head><meta charset="utf-8"><style>{FACES}'
            f'@page{{size:{w} {h};margin:0}}*{{box-sizing:border-box;margin:0;padding:0}}'
            f'html,body{{width:{w};height:{h}}}body{{-webkit-print-color-adjust:exact;print-color-adjust:exact}}{css}</style></head>'
            f'<body>{body}</body></html>')


def inline(s):
    s = re.sub(r'<title>.*?</title>', '', s)
    s = re.sub(r' width="[\d.]+" height="[\d.]+"', ' width="100%" height="100%"', s, count=1)
    return s.replace('<svg ', '<svg preserveAspectRatio="xMinYMid meet" ')


def pieces(lg):
    p = PERSON
    out = {}
    blk, wht, mut, sed = K['cerna'], K['bila'], K['kour'], K['stribro']
    picto = {k: svg(100, 100, square(i, wht, pad=0.08), k) for k, (i, _) in PICTO.items()}

    # ---- vizitka 85×55 mm + 3 mm spadávka
    css = (f'.card{{position:relative;width:91mm;height:61mm;overflow:hidden;page-break-after:always}}'
           f'.front{{background:{K["papir"]};color:{blk}}}.back{{background:{blk};color:{wht}}}'
           f'.logo{{position:absolute;left:9mm;top:9.5mm;height:6.4mm;width:60mm}}'
           f'.who{{position:absolute;left:9mm;bottom:9.5mm}}.nm{{font:700 10.5pt "Manrope";letter-spacing:-.01em}}'
           f'.rl{{font:400 7pt "Inter";color:{mut};margin-top:.7mm}}'
           f'.ct{{position:absolute;right:9mm;bottom:9.5mm;text-align:right;font:400 6.4pt/1.6 "Inter"}}'
           f'.bl{{position:absolute;left:50%;top:22mm;transform:translateX(-50%);width:46mm;height:7.8mm}}'
           f'.bl svg{{display:block}}.tag{{position:absolute;left:0;right:0;top:36mm;text-align:center;font:500 7pt "Inter";color:{sed};letter-spacing:.02em}}')
    front = (f'<section class="card front"><div class="logo">{inline(lg["horizontalni"])}</div>'
             f'<div class="who"><p class="nm">{p["name"]}</p><p class="rl">{p["role"]}</p></div>'
             f'<p class="ct">{p["phone"]}<br>{p["email"]}<br>{p["web"]}</p></section>')
    back = (f'<section class="card back"><div class="bl">{inline(lg["horizontalni-noc"]).replace("xMinYMid", "xMidYMid")}</div>'
            f'<p class="tag">{TAGLINE}</p></section>')
    out['vizitka'] = page(css, front + back, '91mm', '61mm')

    # ---- hlavičkový papír A4 s ukázkovým dopisem
    css = (f'.pg{{position:relative;width:210mm;height:297mm;overflow:hidden;background:#fff;color:{blk};font:400 10pt/1.6 "Inter"}}'
           f'.lh{{position:absolute;left:20mm;top:17mm;height:8mm;width:80mm}}'
           f'.adr{{position:absolute;right:20mm;top:16.5mm;text-align:right;font:400 7.5pt/1.6 "Inter";color:{mut}}}'
           f'.body{{position:absolute;left:20mm;right:24mm;top:56mm}}'
           f'.body h1{{font:800 17pt/1.2 "Manrope";letter-spacing:-.015em;margin:12mm 0 6mm}}'
           f'.body p{{margin-bottom:3.4mm;max-width:150mm}}.meta{{font-size:9pt;color:{mut}}}'
           f'.sig{{margin-top:10mm}}.sig b{{font:700 11pt "Manrope"}}'
           f'.ft{{position:absolute;left:20mm;right:20mm;bottom:12mm;border-top:.3mm solid #D9D8D2;padding-top:3mm;'
           f'display:flex;justify-content:space-between;font:400 7pt/1.5 "Inter";color:{mut}}}')
    body = (f'<div class="pg"><div class="lh">{inline(lg["horizontalni"])}</div>'
            f'<p class="adr">Legacy Enterprises s.r.o.<br>Praha<br>{p["email"]}<br>{p["web"]}</p>'
            f'<div class="body"><p class="meta">Praha 14. 12. 2026</p><p class="meta">Vážený pan<br>Jan Novák<br>Teplo Servis s.r.o.</p>'
            f'<h1>Shrnutí úvodního rozhovoru</h1>'
            f'<p>Vážený pane Nováku,</p><p>děkujeme za čas, který jste nám věnoval. Jak jsme se domluvili, posíláme stručné shrnutí '
            f'a návrh dalšího postupu.</p><p>V prvních šesti týdnech zmapujeme, co dnes ovlivňuje hodnotu vaší firmy: závislost '
            f'na vaší osobě, kvalitu finančních výkazů, smlouvy se zákazníky a procesy. Výsledkem bude přehled priorit '
            f'a odhad, o kolik se hodnota firmy může během přípravy změnit.</p>'
            f'<p>Navrhujeme další schůzku v lednu, na které projdeme první zjištění.</p>'
            f'<div class="sig"><p>S pozdravem</p><p style="margin-top:8mm"><b>{p["name"]}</b><br>{p["role"]}</p></div></div>'
            f'<div class="ft"><span>Legacy Enterprises s.r.o. · IČO 30341884 · Praha</span><span>{p["email"]} · {p["web"]}</span></div></div>')
    out['hlavickovy-papir'] = page(css, body, '210mm', '297mm')

    # ---- příspěvek na LinkedIn 1200×627
    css = (f'.li{{position:relative;width:1200px;height:627px;overflow:hidden;background:{blk};color:{wht}}}'
           f'.li .tg{{position:absolute;left:72px;top:88px;font:600 15px "Manrope";letter-spacing:.16em;color:{sed}}}'
           f'.li h1{{position:absolute;left:72px;top:150px;width:620px;font:800 76px/1.02 "Manrope";letter-spacing:-.025em}}'
           f'.li .st{{position:absolute;left:72px;top:345px;font:500 21px "Inter";color:{sed}}}'
           f'.li .lg{{position:absolute;left:72px;bottom:64px;height:40px;width:420px}}'
           f'.li .g{{position:absolute;right:64px;top:110px;width:400px;height:400px}}')
    out['linkedin'] = page(css, f'<div class="li"><p class="tg">LEGACY ENTERPRISES</p><h1>{TAGLINE}</h1><p class="st">{STEPS}</p>'
                                f'<div class="g">{inline(picto["rozvoj"])}</div><div class="lg">{inline(lg["horizontalni-noc"])}</div></div>',
                           '1200px', '627px')

    # ---- web – úvodní obrazovka 1440×860
    rows = ''.join(f'<div class="st"><div class="pc">{inline(picto[k])}</div><div><b>{t}</b><span>{d}</span></div></div>'
                   for k, t, d in (('rozjezd', 'Rozjezd', 'Založení a první kroky firmy'),
                                   ('rozvoj', 'Rozvoj', 'Růst, restart, automatizace'),
                                   ('nastupnictvi', 'Nástupnictví', 'Předání nástupci nebo prodej firmy')))
    css = (f'.w{{position:relative;width:1440px;height:860px;overflow:hidden;background:{K["papir"]};color:{blk};font:400 18px/1.6 "Inter"}}'
           f'.nav{{position:absolute;left:80px;right:80px;top:36px;height:40px;display:flex;align-items:center;gap:36px;font:500 16px "Inter"}}'
           f'.nav .lg{{height:26px;width:160px;margin-right:auto}}'
           f'.nav .cta{{background:{blk};color:#fff;padding:11px 20px;border-radius:6px}}'
           f'.hero{{position:absolute;left:80px;top:226px;width:660px}}'
           f'.hero .ey{{font:600 13px "Manrope";letter-spacing:.16em;color:{mut};margin-bottom:26px}}'
           f'.hero h1{{font:800 80px/1.0 "Manrope";letter-spacing:-.03em}}'
           f'.hero p{{margin-top:30px;max-width:560px;font-size:20px;color:#2B2F36}}'
           f'.hero .b{{display:inline-block;margin-top:40px;background:{blk};color:#fff;font:600 18px "Inter";padding:17px 28px;border-radius:6px}}'
           f'.hero .b2{{margin-left:24px;font:600 18px "Inter";border-bottom:2px solid {blk}}}'
           f'.art{{position:absolute;right:0;top:124px;width:560px;bottom:0;background:{blk};color:#fff;padding:76px 72px;display:grid;gap:44px;align-content:start}}'
           f'.art .hd{{font:600 13px "Manrope";letter-spacing:.16em;color:{sed}}}'
           f'.st{{display:grid;grid-template-columns:84px 1fr;gap:28px;align-items:center}}.pc{{width:84px;height:84px}}'
           f'.st b{{display:block;font:700 28px "Manrope";letter-spacing:-.01em}}.st span{{font:400 17px "Inter";color:{sed}}}')
    web = (f'<div class="w"><div class="nav"><div class="lg">{inline(lg["horizontalni"])}</div><span>Pro majitele</span><span>Pro kupce</span>'
           f'<span>Legent AI</span><span>O nás</span><span class="cta">Domluvit rozhovor</span></div>'
           f'<div class="art"><p class="hd">TŘI FÁZE ŽIVOTA FIRMY</p>{rows}</div>'
           f'<div class="hero"><p class="ey">NÁSTUPNICTVÍ A PRODEJ FIREM</p><h1>{TAGLINE}</h1>'
           f'<p>Pomáháme majitelům zavedených firem připravit podnik na předání nástupci nebo na prodej – tak, aby fungoval '
           f'i bez nich a kupci viděli jeho skutečnou hodnotu.</p>'
           f'<span class="b">Zjistit připravenost firmy</span><span class="b2">Jak to funguje</span></div></div>')
    out['web'] = page(css, web, '1440px', '860px')

    # ---- podpis e-mailu (tabulky a inline styly kvůli e-mailovým klientům)
    out['_podpis'] = (
        '<!-- Podpis e-mailu – LEGENT (Legacy Enterprises).\n'
        '     Obrázek loga nahrajte na web (např. https://legacyenterprises.cz/brand/logo-podpis.png) a upravte src. -->\n'
        f'<table cellpadding="0" cellspacing="0" border="0" style="font-family:Inter,Arial,sans-serif;color:{blk};font-size:13px;line-height:1.5">'
        f'<tr><td style="padding-right:16px;border-right:2px solid {blk};vertical-align:middle">'
        f'<img src="logo-podpis.png" width="132" alt="Legent – Legacy Enterprises" style="display:block;border:0"></td>'
        f'<td style="padding-left:16px;vertical-align:top"><strong style="font-size:15px">{p["name"]}</strong><br>'
        f'<span style="color:{mut}">{p["role"]}, Legacy Enterprises</span><br>'
        f'<a href="mailto:{p["email"]}" style="color:{blk};text-decoration:underline">{p["email"]}</a><br>'
        f'{p["phone"]} · <a href="https://{p["web"]}" style="color:{blk};text-decoration:underline">{p["web"]}</a><br>'
        f'<span style="color:{mut}">{TAGLINE}</span></td></tr></table>\n')
    return out


# ---------------------------------------------------------------- manuál značky (A4 na šířku, PDF)
def manual(lg):
    blk, wht, mut, pap, stb, pul = K['cerna'], K['bila'], K['kour'], K['papir'], K['stribro'], K['pulnoc']
    nah = os.path.join(OUT, 'nahledy')
    img = lambda f: f'<img src="file://{os.path.join(nah, f)}">'
    pk = lambda k, c: inline(svg(100, 100, square(PICTO[k][0], c, pad=0.04), k))
    _, w, t, b = _logo(blk, blk)
    lh = b - t                                   # výška loga v jednotkách H
    zone = 0.205 * H                             # ochranná zóna = tah (proužek E)
    n = [0]

    def pg(title, body, dark=False, num=True):
        n[0] += 1
        head = (f'<header><span>{title}</span><span>Identita značky · Legacy Enterprises</span></header>' if title else '')
        foot = f'<footer>{n[0]:02d}</footer>' if num else ''
        return f'<section class="pg{" dk" if dark else ""}">{head}{body}{foot}</section>'

    css = (f'.pg{{position:relative;width:297mm;height:210mm;overflow:hidden;background:{pap};color:{blk};'
           f'font:400 10pt/1.55 "Inter";page-break-after:always;padding:22mm 20mm 18mm}}'
           f'.pg.dk{{background:{blk};color:{wht}}}'
           f'header{{position:absolute;left:20mm;right:20mm;top:10mm;display:flex;justify-content:space-between;'
           f'font:600 6.5pt "Manrope";letter-spacing:.16em;text-transform:uppercase;color:{mut}}}'
           f'.dk header,.dk footer{{color:{stb}}}'
           f'footer{{position:absolute;right:20mm;bottom:9mm;font:600 7pt "Manrope";color:{mut}}}'
           f'h1{{font:800 34pt/1.0 "Manrope";letter-spacing:-.025em}}h2{{font:800 22pt/1.08 "Manrope";letter-spacing:-.02em;margin-bottom:5mm}}'
           f'h3{{font:700 11pt/1.25 "Manrope";margin-bottom:1.5mm}}.lead{{font-size:11.5pt;max-width:150mm;color:#2B2F36}}'
           f'.dk .lead{{color:{stb}}}.mut{{color:{mut}}}.sm{{font-size:8pt;line-height:1.45}}'
           f'.lab{{font:600 6.5pt "Manrope";letter-spacing:.16em;text-transform:uppercase;color:{mut};margin-bottom:2mm}}'
           f'svg{{display:block}}img{{display:block;max-width:100%}}'
           f'.grid{{display:grid;gap:6mm}}.box{{border-radius:2mm;display:flex;align-items:center;justify-content:center}}'
           f'.cap{{margin-top:2.5mm;font-size:8pt;line-height:1.4}}.cap b{{font:700 8.5pt "Manrope"}}')
    pages = []

    # 1 obálka
    pages.append(pg('', f'<div style="position:absolute;left:20mm;top:24mm;width:150mm;height:16mm">{inline(lg["horizontalni-noc"])}</div>'
                        f'<div style="position:absolute;left:20mm;bottom:24mm"><p class="lab" style="color:{stb}">Manuál značky · prosinec 2026</p>'
                        f'<h1 style="font-size:54pt;max-width:160mm">{TAGLINE}</h1><p class="lead" style="margin-top:6mm">{STEPS}</p></div>'
                        f'<div style="position:absolute;right:20mm;bottom:24mm;width:58mm;height:58mm">{inline(lg["symbol-bily"])}</div>',
                    dark=True, num=False))

    # 2 myšlenka
    rows = ''.join(
        f'<div style="display:grid;grid-template-columns:22mm 1fr;gap:6mm;align-items:center;padding:4mm 0;border-top:.3mm solid #D9D7D0">'
        f'<div style="width:22mm;height:22mm">{pk(k, blk)}</div><div><h3>{t_}</h3><p class="sm mut">{d}</p></div></div>'
        for k, t_, d in (('rozjezd', 'Rozjezd', 'L – šipka vpřed. Zahájení podnikání, první kroky firmy.'),
                         ('rozvoj', 'Rozvoj', 'G – šipka v kruhu. Růst, restart, nové směry – firma se obnovuje.'),
                         ('nastupnictvi', 'Nástupnictví', 'T – šipka vzhůru. Předání firmy nástupci i její prodej – další generace.')))
    pages.append(pg('Myšlenka', f'<div class="grid" style="grid-template-columns:1fr 112mm;gap:16mm">'
                    f'<div><h2>Tři šipky,<br>tři proužky</h2><p class="lead">Logo LEGENT skládá jméno ze tří šipek a tří proužků. '
                    f'Šipky L, G a T vyprávějí život firmy – od rozjezdu přes rozvoj k nástupnictví. Proužky E, E a N jsou kontinuita; '
                    f'trojice <b>G-E-N</b> uprostřed nese myšlenku výměny generací.</p>'
                    f'<div style="width:150mm;height:{_num(150 * lh / w)}mm;margin-top:14mm">{inline(lg["horizontalni"])}</div></div>'
                    f'<div style="padding-top:2mm">{rows}<div style="border-top:.3mm solid #D9D7D0"></div></div></div>'))

    # 3 varianty loga
    var = [('horizontalni', 'Grafit', 'Základní. Na papíru a bílé.', pap, ''),
           ('horizontalni-noc', 'Noc', 'Na černé. Šipky bílé, proužky Stříbro.', blk, ''),
           ('horizontalni-pulnocni', 'Půlnoční modrá', 'Šipky černé, proužky Půlnoc.', wht, ''),
           ('horizontalni-bila', 'Bílé', 'Na fotkách a tmavých plochách.', pul, ''),
           ('horizontalni-cerna', 'Černé', 'Jednobarevný tisk, razítka, gravura.', wht, ''),
           ('s-popisem', 'S popisem', 'Kde je potřeba celý název firmy.', wht, '')]
    cells = ''.join(f'<div><div class="box" style="height:40mm;background:{bg};{"border:.3mm solid #E2E0D9" if bg in (wht, pap) else ""}">'
                    f'<div style="width:62mm;height:{"14mm" if k == "s-popisem" else "9mm"}">{inline(lg[k]).replace("xMinYMid", "xMidYMid")}</div></div>'
                    f'<p class="cap"><b>{nm}</b><br><span class="mut">{d}</span></p></div>' for k, nm, d, bg, _ in var)
    pages.append(pg('Logo', f'<h2>Varianty loga</h2><div class="grid" style="grid-template-columns:repeat(3,1fr);gap:7mm 6mm">{cells}</div>'))

    # 4 ochranná zóna, velikost, zákazy
    k = 120 / w                                   # mm na jednotku
    z = zone * k
    zone_svg = (f'<div style="position:relative;width:{_num(120 + 2 * z)}mm;height:{_num(lh * k + 2 * z)}mm;'
                f'outline:.3mm dashed {mut};background:repeating-linear-gradient(45deg,#DDD9CE 0 .6mm,transparent .6mm 2mm)">'
                f'<div style="position:absolute;left:{_num(z)}mm;top:{_num(z)}mm;width:120mm;height:{_num(lh * k)}mm;background:{pap}">'
                f'{inline(lg["horizontalni"])}</div>'
                f'<span style="position:absolute;left:0;top:-5mm;font:600 7pt Manrope;color:{mut}">x = výška proužku E</span></div>')
    dont = [('transform:scaleX(1.45)', 'Nedeformovat'), ('transform:rotate(-12deg)', 'Neotáčet'),
            ('filter:drop-shadow(1.2mm 1.2mm 0 #9AA0A8)', 'Bez stínů a efektů'), ('', 'Nepřebarvovat')]
    dcells = ''.join(f'<div><div class="box" style="height:24mm;background:{wht};border:.3mm solid #E2E0D9;overflow:hidden">'
                     f'<div style="width:40mm;height:6mm;{st}">'
                     f'{inline(logo_svg("#E0752D", "#3BA55C") if not st else lg["horizontalni"]).replace("xMinYMid", "xMidYMid")}</div></div>'
                     f'<p class="cap"><b>× {t_}</b></p></div>' for st, t_ in dont)
    pages.append(pg('Logo', f'<div class="grid" style="grid-template-columns:1fr 1fr;gap:16mm">'
                    f'<div><h2>Ochranná zóna</h2><p class="lead" style="margin-bottom:12mm">Kolem loga zůstává volné místo alespoň '
                    f'na výšku jednoho proužku E. Do zóny nezasahuje text, okraj ani jiná grafika.</p>{zone_svg}'
                    f'<h3 style="margin-top:14mm">Minimální velikost</h3><p class="sm mut">Logo 16 mm / 80 px na šířku · s popisem 30 mm / 140 px · '
                    f'symbol G 5 mm / 16 px.</p></div>'
                    f'<div><h2>Co s logem nedělat</h2><div class="grid" style="grid-template-columns:1fr 1fr;gap:6mm">{dcells}</div>'
                    f'<p class="sm mut" style="margin-top:8mm">Logo se používá jen ze zdrojových souborů (SVG, PNG) v jedné z variant. '
                    f'Na fotce nebo neklidném pozadí vždy varianta Bílé na tmavé ploše.</p></div></div>'))

    # 5 symbol a piktogramy
    pics = ''.join(f'<div><div class="box" style="height:44mm;background:{blk}"><div style="width:24mm;height:24mm">{pk(k_, wht)}</div></div>'
                   f'<p class="cap"><b>{t_}</b><br><span class="mut">{d}</span></p></div>'
                   for k_, t_, d in (('rozjezd', 'Rozjezd', 'písmeno L'), ('rozvoj', 'Rozvoj', 'písmeno G'), ('nastupnictvi', 'Nástupnictví', 'písmeno T')))
    pages.append(pg('Symbol a piktogramy',
                    f'<div class="grid" style="grid-template-columns:96mm 1fr;gap:16mm"><div><h2>Symbol G</h2>'
                    f'<p class="lead">Samostatná šipka rozvoje: favicon, ikona aplikace, profilová fotka, razítko.</p>'
                    f'<div style="display:flex;gap:6mm;align-items:end;margin-top:10mm">'
                    f'<div style="width:46mm;height:46mm">{inline(lg["ikona-aplikace"])}</div>'
                    f'<div style="width:18mm;height:18mm">{inline(lg["favicon"])}</div>'
                    f'<div style="width:8mm;height:8mm">{inline(lg["favicon"])}</div></div>'
                    f'<p class="cap mut">Ikona aplikace · favicon · nejmenší velikost</p></div>'
                    f'<div><h2>Piktogramy</h2><p class="lead" style="margin-bottom:8mm">Tři šipky z loga členují služby a fáze '
                    f'procesu. Vždy jednobarevně – černé na světlém, bílé na černém.</p>'
                    f'<div class="grid" style="grid-template-columns:repeat(3,1fr)">{pics}</div></div></div>'))

    # 6 barvy
    sw = ''.join(f'<div><div style="height:54mm;border-radius:2mm;background:{c["hex"]};{"border:.3mm solid #E2E0D9" if c["id"] in ("bila", "papir") else ""}"></div>'
                 f'<p class="cap"><b>{c["name"]}</b><br>{c["hex"]}<br><span class="mut">RGB {" ".join(map(str, rgb(c["hex"])))}<br>'
                 f'CMYK {" ".join(map(str, cmyk(c["hex"])))}</span></p><p class="sm mut" style="margin-top:2mm">{c["role"]}</p></div>'
                 for c in COLORS)
    bar = ''.join(f'<div style="flex:{c["share"]};background:{c["hex"]};{"box-shadow:inset 0 0 0 .3mm #E2E0D9" if c["id"] in ("bila", "papir") else ""}"></div>' for c in COLORS)
    pages.append(pg('Barvy', f'<h2>Paleta na černé</h2><p class="lead" style="margin-bottom:8mm">Značka stojí na černé a teplém papíru. '
                    f'Barva přichází jen tlumeně – Půlnoc a Stříbro, nikdy křiklavý akcent.</p>'
                    f'<div class="grid" style="grid-template-columns:repeat(6,1fr);gap:5mm">{sw}</div>'
                    f'<div style="display:flex;height:5mm;border-radius:1mm;overflow:hidden;margin-top:8mm">{bar}</div>'
                    f'<p class="sm mut" style="margin-top:2mm">Poměr ploch · CMYK je orientační převod – před tiskem ověřit s tiskárnou.</p>'))

    # 7 písmo
    pages.append(pg('Písmo', f'<div class="grid" style="grid-template-columns:1fr 1fr;gap:16mm">'
                    f'<div><p class="lab">Nadpisy · Manrope 700–800</p><p style="font:800 96pt/1 Manrope;letter-spacing:-.03em">Aa</p>'
                    f'<p style="font:700 13pt/1.5 Manrope;margin-top:4mm">AÁBCČDĎEÉĚFGHIÍJKLMNŇOÓPQRŘSŠTŤUÚŮVWXYÝZŽ<br>'
                    f'aábcčdďeéěfghiíjklmnňoópqrřsštťuúůvwxyýzž 0123456789</p>'
                    f'<p class="lab" style="margin-top:12mm">Text · Inter 400–600</p><p style="font:400 54pt/1 Inter">Aa</p>'
                    f'<p style="font:400 11pt/1.5 Inter;margin-top:4mm">Příliš žluťoučký kůň úpěl ďábelské ódy. 0123456789</p></div>'
                    f'<div style="background:{wht};border-radius:2mm;padding:10mm 11mm"><p class="lab">Hierarchie</p>'
                    f'<p style="font:800 30pt/1.02 Manrope;letter-spacing:-.025em">{TAGLINE}</p>'
                    f'<p style="font:700 15pt/1.2 Manrope;margin-top:6mm">Příprava na prodej 18–36 měsíců předem</p>'
                    f'<p style="font:400 10.5pt/1.6 Inter;margin-top:4mm;color:#2B2F36">Pomáháme majitelům zavedených firem připravit '
                    f'podnik na předání nástupci nebo na prodej – tak, aby fungoval i bez nich.</p>'
                    f'<p class="lab" style="margin-top:6mm">Popisek · Manrope 600, verzálky, prostrkání 0,16 em</p>'
                    f'<p class="sm mut" style="margin-top:8mm">Obě písma jsou zdarma (SIL Open Font License), mají českou diakritiku '
                    f'a na webu se načítají z vlastního serveru. V Office: „Manrope ExtraBold“ a „Inter“.</p></div></div>'))

    # 8–9 použití
    pages.append(pg('Použití', f'<h2>Web a sociální sítě</h2><div class="grid" style="grid-template-columns:1.43fr 1fr;gap:8mm;align-items:start">'
                    f'<div>{img("web.png")}<p class="cap mut">Web – úvodní obrazovka</p></div>'
                    f'<div>{img("linkedin.png")}<p class="cap mut">LinkedIn – příspěvek 1200 × 627</p></div></div>'))
    pages.append(pg('Použití', f'<h2>Tiskoviny</h2><div class="grid" style="grid-template-columns:1fr 1fr 74mm;gap:8mm;align-items:start">'
                    f'<div>{img("vizitka-predni.png")}<p class="cap mut">Vizitka – přední strana (85 × 55 mm)</p></div>'
                    f'<div>{img("vizitka-zadni.png")}<p class="cap mut">Vizitka – zadní strana</p></div>'
                    f'<div style="box-shadow:0 0 0 .3mm #E2E0D9">{img("hlavickovy-papir.png")}</div></div>'))
    return page(css, ''.join(pages), '297mm', '210mm')


# ---------------------------------------------------------------- archiv návrhů
ARCHIV_FINAL = ['113-final-zlaty-stred', '114-final-mekke-sipky', '115-final-mekka-pismena', '116-final-lehky',
                '117-final-silny', '118-mirne-oble-vlna', '119-mirne-oble-klid', '120-finalni-podoba']


def archive():
    base = os.path.join(OUT, 'archiv')
    shutil.rmtree(base, ignore_errors=True)
    fin, hm = os.path.join(base, 'finalni-navrhy'), os.path.join(base, 'cestna-uznani')
    os.makedirs(fin)
    shutil.copytree(os.path.join(NAVRHY, 'cestna-uznani'), hm)
    for slug in ARCHIV_FINAL:
        for suf in ('', '-bila', '-cerna'):
            shutil.copy(os.path.join(NAVRHY, f'{slug}{suf}.svg'), os.path.join(fin, f'{slug}{suf}.svg'))
    for f in ('koncept-skica.png',):
        shutil.copy(os.path.join(NAVRHY, f), os.path.join(base, f))
    shutil.copytree(os.path.join(NAVRHY, 'vlastni'), os.path.join(base, 'rucni-verze-v1-v10'))


# ---------------------------------------------------------------- main
def main():
    for sub in ('logo', 'piktogramy'):                 # bez starých souborů (zrušené varianty)
        shutil.rmtree(os.path.join(OUT, sub), ignore_errors=True)
    for sub in ('logo', 'piktogramy', 'sablony', 'tiskoviny', 'nahledy'):
        os.makedirs(os.path.join(OUT, sub), exist_ok=True)
    lg = {k: logo_svg(st, ar) for k, (_, _, st, ar) in VARIANTS.items()}
    lg['s-popisem'] = lockup_desc(K['cerna'], K['cerna'], K['cerna'])
    lg['s-popisem-bila'] = lockup_desc(K['bila'], K['bila'], K['bila'])
    lg['s-popisem-noc'] = lockup_desc(K['stribro'], K['bila'], K['bila'])
    lg['symbol'] = svg(100, 100, square(2, K['cerna'], pad=0.04), 'Legent – symbol')
    lg['symbol-bily'] = svg(100, 100, square(2, K['bila'], pad=0.04), 'Legent – symbol')
    lg['favicon'] = svg(64, 64, square(2, K['bila'], 64, pad=0.2, bg=K['cerna'], radius=12), 'Legent')
    lg['ikona-aplikace'] = svg(512, 512, square(2, K['bila'], 512, pad=0.22, bg=K['cerna']), 'Legent')
    for k, v in lg.items():
        with open(os.path.join(OUT, 'logo', k + '.svg'), 'w') as f:
            f.write(v)
    for k, (i, desc) in PICTO.items():
        for suf, c in (('', K['cerna']), ('-bily', K['bila'])):
            with open(os.path.join(OUT, 'piktogramy', f'{k}{suf}.svg'), 'w') as f:
                f.write(svg(100, 100, square(i, c, pad=0.04), f'Legent – {desc}'))
    with open(os.path.join(OUT, 'tokens.css'), 'w') as f:
        f.write(tokens())
    with open(os.path.join(OUT, 'paleta.json'), 'w') as f:
        json.dump(palette(), f, ensure_ascii=False, indent=2)
    os.makedirs(PRINT, exist_ok=True)
    pc = pieces(lg)
    pc['manual'] = manual(lg)                          # až po ostatních – vkládá jejich náhledy
    with open(os.path.join(OUT, 'sablony', 'podpis-emailu.html'), 'w') as f:
        f.write(pc.pop('_podpis'))
    manifest = []
    for k, html_ in pc.items():
        src = os.path.join(PRINT, f'identita-{k}.html')
        with open(src, 'w') as f:
            f.write(html_)
        manifest.append({'dir': 'legacy-enterprises', 'piece': k, 'src': src})
    with open(os.path.join(PRINT, 'identity-manifest.json'), 'w') as f:
        json.dump(manifest, f, indent=1)
    archive()
    print('✓ identita →', OUT)


# ---------------------------------------------------------------- šablony DOCX/PPTX (po render.mjs)
THEME = {'primary': '0D0D0D', 'accent': '2E3C4E', 'label': 'BEC2C8', 'sym_x': 21.6, 'ground': 'F6F5F1', 'text': '0D0D0D', 'muted': '5F6672',
         'display': 'Manrope ExtraBold', 'body': 'Inter', 'display_bold': False}


def office_main():
    import office
    from PIL import Image
    d = 'legacy-enterprises'
    sab = os.path.join(OUT, 'sablony')
    files = [os.path.join(sab, f) for f in ('dopis.docx', 'report.docx', 'prezentace.pptx')]
    info = {'tagline': TAGLINE, 'steps': STEPS}
    office.letter(d, THEME, files[0])
    office.report(d, THEME, files[1], info)
    office.presentation(d, THEME, files[2], info)
    # favicon.ico (16, 32, 48) z PNG 512
    Image.open(os.path.join(OUT, 'logo', 'favicon.png')).save(os.path.join(OUT, 'logo', 'favicon.ico'), sizes=[(16, 16), (32, 32), (48, 48)])
    # náhledy šablon přes LibreOffice – písma nainstalovat jen do uživatelského profilu
    fdir = os.path.expanduser('~/.fonts')
    os.makedirs(fdir, exist_ok=True)
    for f in os.listdir(FONTS):
        if f.startswith(('Manrope', 'Inter')):
            shutil.copy(os.path.join(FONTS, f), fdir)
    os.system('fc-cache -f >/dev/null 2>&1')
    prev = os.path.join(OUT, 'nahledy', 'sablony')
    shutil.rmtree(prev, ignore_errors=True)
    os.makedirs(prev)
    office.previews(files, prev)
    print('✓ šablony →', sab)


if __name__ == '__main__':
    office_main() if '--office' in sys.argv else main()
