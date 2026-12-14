"""Kola 2+: jednoduché návrhy loga Legacy Enterprises (jen logo, bez identity).

  python3 tools/brand/logos.py   → brand/logo-navrhy/*.svg + index.html

Texty jsou převedené na křivky (HarfBuzz + fontTools, viz build.py). Písma Google Fonts (OFL)
se stahují do tools/brand/.cache a statické řezy do tools/brand/.cache/static.
"""
import html, math, os, re, urllib.request
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools.pens.boundsPen import ControlBoundsPen
from fontTools.pens.transformPen import TransformPen

import build  # text → křivky
from build import _num

ROOT = build.ROOT
CACHE = os.path.join(ROOT, 'tools', 'brand', '.cache')
STATIC = os.path.join(CACHE, 'static')
OUT = os.path.join(ROOT, 'brand', 'logo-navrhy')

SRC = {
    'Manrope': 'ofl/manrope/Manrope%5Bwght%5D.ttf',
    'CormorantGaramond': 'ofl/cormorantgaramond/CormorantGaramond%5Bwght%5D.ttf',
    'CormorantGaramond-Italic': 'ofl/cormorantgaramond/CormorantGaramond-Italic%5Bwght%5D.ttf',
    'BodoniModa': 'ofl/bodonimoda/BodoniModa%5Bopsz,wght%5D.ttf',
    'Outfit': 'ofl/outfit/Outfit%5Bwght%5D.ttf',
    'Archivo': 'ofl/archivo/Archivo%5Bwdth,wght%5D.ttf',
    'InstrumentSerif-Regular': 'ofl/instrumentserif/InstrumentSerif-Regular.ttf',
    'InstrumentSerif-Italic': 'ofl/instrumentserif/InstrumentSerif-Italic.ttf',
    'Bitter': 'ofl/bitter/Bitter%5Bwght%5D.ttf',
    'GreatVibes-Regular': 'ofl/greatvibes/GreatVibes-Regular.ttf',
    'Nunito': 'ofl/nunito/Nunito%5Bwght%5D.ttf',
    'SpaceGrotesk': 'ofl/spacegrotesk/SpaceGrotesk%5Bwght%5D.ttf',
    'Syne': 'ofl/syne/Syne%5Bwght%5D.ttf',
    'Unbounded': 'ofl/unbounded/Unbounded%5Bwght%5D.ttf',
    'BigShouldersStencil': 'ofl/bigshouldersstencil/BigShouldersStencil%5Bopsz,wght%5D.ttf',
    'PoiretOne-Regular': 'ofl/poiretone/PoiretOne-Regular.ttf',
    'Monoton-Regular': 'ofl/monoton/Monoton-Regular.ttf',
    'ArchivoBlack-Regular': 'ofl/archivoblack/ArchivoBlack-Regular.ttf',
    'Shrikhand-Regular': 'ofl/shrikhand/Shrikhand-Regular.ttf',
}
INSTANCES = {
    'Manrope-Regular': ('Manrope', {'wght': 400}), 'Manrope-Medium': ('Manrope', {'wght': 500}),
    'Manrope-SemiBold': ('Manrope', {'wght': 600}), 'Manrope-Bold': ('Manrope', {'wght': 700}),
    'Cormorant-Medium': ('CormorantGaramond', {'wght': 500}), 'Cormorant-SemiBold': ('CormorantGaramond', {'wght': 600}),
    'Cormorant-Bold': ('CormorantGaramond', {'wght': 700}),
    'CormorantItalic-SemiBold': ('CormorantGaramond-Italic', {'wght': 600}),
    'Bodoni-SemiBold': ('BodoniModa', {'wght': 600, 'opsz': 28}),
    'Outfit-Medium': ('Outfit', {'wght': 500}), 'Outfit-SemiBold': ('Outfit', {'wght': 600}),
    'Archivo-ExpBold': ('Archivo', {'wdth': 125, 'wght': 700}), 'Archivo-ExpRegular': ('Archivo', {'wdth': 125, 'wght': 400}),
    'Archivo-CondBold': ('Archivo', {'wdth': 62, 'wght': 700}), 'Archivo-CondLight': ('Archivo', {'wdth': 62, 'wght': 350}),
    'Instrument-Regular': ('InstrumentSerif-Regular', {}), 'Instrument-Italic': ('InstrumentSerif-Italic', {}),
    'Bitter-Bold': ('Bitter', {'wght': 700}), 'Bitter-Medium': ('Bitter', {'wght': 500}),
    'GreatVibes': ('GreatVibes-Regular', {}),
    'Nunito-ExtraBold': ('Nunito', {'wght': 800}), 'Nunito-Regular': ('Nunito', {'wght': 400}),
    'SpaceGrotesk-Bold': ('SpaceGrotesk', {'wght': 700}), 'SpaceGrotesk-Regular': ('SpaceGrotesk', {'wght': 400}),
    'Syne-ExtraBold': ('Syne', {'wght': 800}), 'Unbounded-Bold': ('Unbounded', {'wght': 700}),
    'Unbounded-Medium': ('Unbounded', {'wght': 500}),
    'BigShouldersStencil-ExtraBold': ('BigShouldersStencil', {'wght': 800}),
    'PoiretOne-Regular': ('PoiretOne-Regular', {}), 'Monoton-Regular': ('Monoton-Regular', {}),
    'ArchivoBlack-Regular': ('ArchivoBlack-Regular', {}), 'Shrikhand-Regular': ('Shrikhand-Regular', {}),
}


def fonts():
    os.makedirs(STATIC, exist_ok=True)
    for name, (fam, axes) in INSTANCES.items():
        out = os.path.join(STATIC, name + '.ttf')
        if os.path.exists(out):
            continue
        src = os.path.join(CACHE, fam + '-VF.ttf')
        if not os.path.exists(src):
            urllib.request.urlretrieve('https://raw.githubusercontent.com/google/fonts/main/' + SRC[fam], src)
        vf = TTFont(src)
        if 'fvar' in vf:
            full = {a.axisTag: a.defaultValue for a in vf['fvar'].axes} | axes
            instancer.instantiateVariableFont(vf, full, inplace=True)
        vf.save(out)


# ---------------------------------------------------------------- plátno
class Canvas:
    def __init__(self):
        self.items, self.box = [], [1e9, 1e9, -1e9, -1e9]

    def _grow(self, x0, y0, x1, y1):
        b = self.box
        self.box = [min(b[0], x0), min(b[1], y0), max(b[2], x1), max(b[3], y1)]

    def text(self, font, txt, cap, x, base, fill, track=0.0):
        d, w = build.text_path(font, txt, cap, x, base, track)
        tt, _, _, caph = build._load(font)
        s = cap / caph
        gs = tt.getGlyphSet()
        pen = ControlBoundsPen(gs)
        cx = 0
        for i, (g, adv, xo, yo) in enumerate(build._glyphs(font, txt)):
            gs[g].draw(TransformPen(pen, (s, 0, 0, -s, x + cx + xo * s, base - yo * s)))
            cx += adv * s + track
        if pen.bounds:
            self._grow(*pen.bounds)
        self.items.append(f'<path fill="{fill}" d="{d}"/>')
        return w

    def rect(self, x, y, w, h, fill):
        self._grow(x, y, x + w, y + h)
        self.items.append(f'<rect x="{_num(x)}" y="{_num(y)}" width="{_num(w)}" height="{_num(h)}" fill="{fill}"/>')

    def raw(self, svg, box):
        self._grow(*box)
        self.items.append(svg)

    def svg(self, pad=0, label='Legacy Enterprises'):
        x0, y0, x1, y1 = self.box
        x0, y0, w, h = x0 - pad, y0 - pad, x1 - x0 + 2 * pad, y1 - y0 + 2 * pad
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{_num(x0)} {_num(y0)} {_num(w)} {_num(h)}" '
                f'width="{_num(w)}" height="{_num(h)}" role="img" aria-label="{label}"><title>{label}</title>'
                + ''.join(self.items) + '</svg>\n')


def m(font, txt, cap, track=0.0):
    return build.measure(font, txt, cap, track)


# ---------------------------------------------------------------- návrhy
# Každý návrh: (slug, název, myšlenka, barva, akcent, kreslicí funkce(c, ink, acc) → None, má symbol?)

def n1(c, ink, acc):  # čistý wordmark
    cap = 30
    w = c.text('Manrope-Bold', 'Legacy', cap, 0, cap, ink, -0.5)
    c.text('Manrope-Regular', 'Enterprises', cap, w + cap * 0.28, cap, ink, -0.3)


def n2(c, ink, acc):  # kapitálky s linkou
    cap = 34
    w = m('Cormorant-SemiBold', 'LEGACY', cap, cap * 0.22)
    c.text('Cormorant-SemiBold', 'LEGACY', cap, 0, cap, ink, cap * 0.22)
    c.rect(0, cap + 10, w, 1.4, acc)
    cap2 = 8.5
    w2 = m('Manrope-Medium', 'ENTERPRISES', cap2, cap2 * 0.42)
    c.text('Manrope-Medium', 'ENTERPRISES', cap2, (w - w2) / 2, cap + 10 + 1.4 + 9 + cap2, ink, cap2 * 0.42)


def mono_le(c, ink, x=0, y=0, k=1.0):
    for (rx, ry, rw, rh) in ((0, 0, 12, 64), (0, 52, 56, 12), (26, 0, 12, 64), (26, 0, 30, 12), (26, 26, 24, 11)):
        c.rect(x + rx * k, y + ry * k, rw * k, rh * k, ink)


def n3(c, ink, acc):  # monogram LE
    mono_le(c, ink)
    cap = 19
    c.text('Manrope-Bold', 'Legacy', cap, 76, 32 - 5, ink, -0.2)
    c.text('Manrope-Regular', 'Enterprises', cap, 76, 32 + 5 + cap, ink, -0.1)


def n4(c, ink, acc):  # Legacy.
    cap = 46
    w = c.text('Bodoni-SemiBold', 'Legacy', cap, 0, cap, ink, -0.6)
    r = cap * 0.115
    c.raw(f'<circle cx="{_num(w + r * 1.6)}" cy="{_num(cap - r)}" r="{_num(r)}" fill="{acc}"/>', (w + r * 0.6, cap - 2 * r, w + r * 2.6, cap))
    cap2 = 8.5
    w2 = m('Manrope-SemiBold', 'ENTERPRISES', cap2, cap2 * 0.4)
    c.text('Manrope-SemiBold', 'ENTERPRISES', cap2, (w - w2) / 2, cap + 26 + cap2, ink, cap2 * 0.4)


_mask_n = [0]


def n5(c, ink, acc):  # blok
    cap = 30
    tr = cap * 0.1
    padx, pady = cap * 0.42, cap * 0.36
    w = m('Outfit-SemiBold', 'LEGACY', cap, tr)
    W, H = w + 2 * padx, cap + 2 * pady
    _mask_n[0] += 1
    mid = f'blok{_mask_n[0]}'
    d, _ = build.text_path('Outfit-SemiBold', 'LEGACY', cap, padx, pady + cap, tr)
    c.raw(f'<mask id="{mid}"><rect width="{_num(W)}" height="{_num(H)}" fill="#fff"/><path d="{d}" fill="#000"/></mask>'
          f'<rect width="{_num(W)}" height="{_num(H)}" fill="{ink}" mask="url(#{mid})"/>', (0, 0, W, H))
    cap2 = 8
    w2 = m('Outfit-Medium', 'ENTERPRISES', cap2, cap2 * 0.5)
    c.text('Outfit-Medium', 'ENTERPRISES', cap2, (W - w2) / 2, H + 11 + cap2, ink, cap2 * 0.5)


def halves(c, ink, cx=32, cy=32, r=28, sw=4.5):
    import math
    a = math.radians(45)
    x0, y0 = cx + r * math.cos(a), cy - r * math.sin(a)
    x1, y1 = cx - r * math.cos(a), cy + r * math.sin(a)
    c.raw(f'<circle cx="{cx}" cy="{cy}" r="{_num(r - sw / 2)}" fill="none" stroke="{ink}" stroke-width="{sw}"/>'
          f'<path d="M{_num(x0)} {_num(y0)}A{r} {r} 0 0 0 {_num(x1)} {_num(y1)}Z" fill="{ink}"/>', (cx - r, cy - r, cx + r, cy + r))


def n6(c, ink, acc):  # dvě poloviny
    halves(c, ink)
    cap = 19
    c.text('Manrope-Bold', 'Legacy', cap, 82, 32 - 5, ink, -0.2)
    c.text('Manrope-Regular', 'Enterprises', cap, 82, 32 + 5 + cap, ink, -0.1)


def n7(c, ink, acc):  # kurzíva
    cap = 46
    w = c.text('CormorantItalic-SemiBold', 'Legacy', cap, 0, cap, ink, 0)
    cap2 = 12
    w2 = m('Cormorant-Medium', 'ENTERPRISES', cap2, cap2 * 0.24)
    c.text('Cormorant-Medium', 'ENTERPRISES', cap2, w - w2, cap + cap * 0.5 + cap2, ink, cap2 * 0.24)


def seal(c, ink, cx=34, cy=34, r=33):
    c.raw(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{ink}" stroke-width="2.4"/>'
          f'<circle cx="{cx}" cy="{cy}" r="{r - 5}" fill="none" stroke="{ink}" stroke-width="0.9"/>', (cx - r - 1.2, cy - r - 1.2, cx + r + 1.2, cy + r + 1.2))
    cap = 30
    w = m('Cormorant-Bold', 'L', cap)
    c.text('Cormorant-Bold', 'L', cap, cx - w / 2 + 1, cy + cap / 2, ink)


def n8(c, ink, acc):  # pečeť
    seal(c, ink)
    cap = 15
    c.text('Cormorant-Bold', 'LEGACY', cap, 88, 34 - 4, ink, cap * 0.16)
    w = m('Cormorant-Bold', 'LEGACY', cap, cap * 0.16)
    cap2 = 7.6
    c.text('Cormorant-SemiBold', 'ENTERPRISES', cap2, 88, 34 + 6 + cap2, ink, build.justify('Cormorant-SemiBold', 'ENTERPRISES', cap2, w))


# ---------------------------------------------------------------- kolo 3
def n9(c, ink, acc):  # malá písmena
    c.text('Outfit-Medium', 'legacy enterprises', 30, 0, 30, ink, -0.3)


def n10(c, ink, acc):  # široké verzálky
    cap = 24
    w = m('Archivo-ExpBold', 'LEGACY', cap, cap * 0.05)
    c.text('Archivo-ExpBold', 'LEGACY', cap, 0, cap, ink, cap * 0.05)
    cap2 = 8
    w2 = m('Archivo-ExpRegular', 'ENTERPRISES', cap2, cap2 * 0.6)
    c.text('Archivo-ExpRegular', 'ENTERPRISES', cap2, (w - w2) / 2, cap + 12 + cap2, ink, cap2 * 0.6)


def n11(c, ink, acc):  # úzké
    cap = 40
    w = c.text('Archivo-CondBold', 'LEGACY', cap, 0, cap, ink, 0.4)
    c.text('Archivo-CondLight', 'ENTERPRISES', cap, w + cap * 0.22, cap, ink, 0.4)


def n12(c, ink, acc):  # moderní patkové
    cap = 34
    w = c.text('Instrument-Regular', 'Legacy', cap, 0, cap, ink, -0.2)
    c.text('Instrument-Italic', 'Enterprises', cap, w + cap * 0.24, cap, ink, -0.2)


def n13(c, ink, acc):  # slab
    cap = 38
    w = c.text('Bitter-Bold', 'Legacy', cap, 0, cap, ink, -0.4)
    cap2 = 9
    c.rect(0, cap + 20, 14, 2.6, acc)
    c.text('Bitter-Medium', 'ENTERPRISES', cap2, 22, cap + 20 + 1.3 + cap2 / 2, ink, cap2 * 0.32)


def n14(c, ink, acc):  # podpis
    cap = 40
    w = c.text('GreatVibes', 'Legacy', cap, 0, cap, ink, 0)
    cap2 = 7.6
    w2 = m('Manrope-SemiBold', 'ENTERPRISES', cap2, cap2 * 0.55)
    c.text('Manrope-SemiBold', 'ENTERPRISES', cap2, (w - w2) / 2, cap + 30 + cap2, ink, cap2 * 0.55)


def n15(c, ink, acc):  # zaoblené
    cap = 30
    c.text('Nunito-ExtraBold', 'Legacy', cap, 0, cap, ink, -0.3)
    c.text('Nunito-Regular', 'Enterprises', cap, 0, cap * 2 + 14, ink, -0.2)


def path_l(c, ink, acc, x=0, y=0):
    sw = 9
    d = f'M{x + 10} {y + 6}V{y + 42}Q{x + 10} {y + 56} {x + 24} {y + 56}H{x + 46}'
    c.raw(f'<path d="{d}" fill="none" stroke="{ink}" stroke-width="{sw}" stroke-linecap="round"/>'
          f'<circle cx="{x + 61}" cy="{y + 56}" r="5.5" fill="{acc}"/>', (x + 10 - sw / 2, y + 6 - sw / 2, x + 66.5, y + 56 + sw / 2))


def n16(c, ink, acc):  # cesta
    path_l(c, ink, acc)
    cap = 20
    w = c.text('SpaceGrotesk-Bold', 'Legacy', cap, 86, 31 - 4, ink, -0.2)
    c.text('SpaceGrotesk-Regular', 'Enterprises', cap, 86, 31 + 6 + cap, ink, -0.1)


# ---------------------------------------------------------------- kolo 4: obrazové symboly
# Symbol se kreslí do čtverce 100×100. cols = paleta (0 = hlavní tmavá), mono = jednobarevná verze.
def _mask(c, body, cut, box=(0, 0, 100, 100)):
    _mask_n[0] += 1
    mid = f'm{_mask_n[0]}'
    x0, y0 = min(box[0], 0) - 20, min(box[1], 0) - 20
    w, h = max(box[2], 100) - x0 + 20, max(box[3], 100) - y0 + 20
    c.raw(f'<mask id="{mid}" maskUnits="userSpaceOnUse" x="{x0}" y="{y0}" width="{w}" height="{h}">'
          f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="#fff"/>{cut}</mask><g mask="url(#{mid})">{body}</g>', box)


def s_tree(c, k, mono):
    roots = ''.join(f'<path d="{d}" fill="none" stroke="{k[1]}" stroke-width="6" stroke-linecap="round"/>' for d in (
        'M50 74V95', 'M50 76Q46 88 30 92', 'M50 76Q54 88 70 92', 'M50 75Q38 80 22 80', 'M50 75Q62 80 78 80'))
    body = (f'<circle cx="50" cy="32" r="29" fill="{k[0]}"/><rect x="44.5" y="48" width="11" height="22" fill="{k[0]}"/>'
            f'<rect x="12" y="68" width="76" height="5" rx="2.5" fill="{k[0]}"/>' + roots)
    cut = ('<path d="M50 62V36M50 46L38 32M50 40L62 26" fill="none" stroke="#000" stroke-width="4.5" stroke-linecap="round"/>')
    _mask(c, body, cut)


def s_key(c, k, mono):
    body = (f'<g transform="rotate(-40 50 50)"><circle cx="26" cy="50" r="17" fill="none" stroke="{k[0]}" stroke-width="11"/>'
            f'<rect x="40" y="44.5" width="54" height="11" rx="2" fill="{k[0]}"/>'
            f'<rect x="72" y="52" width="8" height="15" fill="{k[0]}"/><rect x="84" y="52" width="9" height="19" fill="{k[0]}"/>'
            f'<circle cx="26" cy="50" r="6" fill="{k[1]}"/></g>')
    c.raw(body, (2, 6, 98, 94))


def s_torch(c, k, mono):
    outer = 'M50 2C58 16 71 26 71 39C71 47 62 52 50 52C38 52 29 47 29 39C29 30 35 24 40 17C41 25 45 30 48 31C47 21 48 11 50 2Z'
    inner = 'M50 22C55 30 61 35 61 41C61 46 56 49 50 49C44 49 39 46 39 41C39 36 45 30 50 22Z'
    handle = f'<rect x="36" y="55" width="28" height="7" rx="2" fill="{k[0]}"/><path d="M41 64H59L54 97H46Z" fill="{k[0]}"/>'
    if mono:
        _mask(c, f'<path d="{outer}" fill="{k[0]}"/>', f'<path d="{inner}" fill="#000"/>')
        c.raw(handle, (36, 55, 64, 97))
    else:
        c.raw(f'<path d="{outer}" fill="{k[1]}"/><path d="{inner}" fill="{k[2]}"/>' + handle, (29, 2, 71, 97))


def s_peak(c, k, mono):
    back = f'<path d="M50 90L72 52L96 90Z" fill="{k[2] if not mono else k[0]}"/>'
    front = f'<path d="M4 90L42 24L80 90Z" fill="{k[0]}"/>'
    snow = '<path d="M42 24L53 43L47 39L42 46L37 39L31 43Z" fill="#000"/>'
    sep = '<path d="M80 90L42 24" fill="none" stroke="#000" stroke-width="3"/>' if mono else ''
    _mask(c, back + front, snow + sep)
    c.raw(f'<path d="M42 25V5" stroke="{k[0]}" stroke-width="3"/><path d="M43 5L58 10L43 15Z" fill="{k[1]}"/>', (4, 5, 96, 90))


def s_compass(c, k, mono):
    north = 'M50 10L58 42L50 50L42 42Z'
    rest = 'M58 42L90 50L58 58L50 90L42 58L10 50L42 42L50 50Z'
    body = (f'<circle cx="50" cy="50" r="45" fill="none" stroke="{k[0]}" stroke-width="5"/>'
            f'<path d="{rest}" fill="{k[0]}"/><path d="{north}" fill="{k[1]}"/>')
    cut = '<circle cx="50" cy="50" r="3.5" fill="#000"/>' + ('<path d="M42 42L58 42" stroke="#000" stroke-width="2.5"/>' if mono else '')
    _mask(c, body, cut, (2.5, 2.5, 97.5, 97.5))


def s_bridge(c, k, mono):
    def y_at(x):
        t = (x - 12) / 76
        return (1 - t) ** 2 * 64 + 2 * t * (1 - t) * 0 + t * t * 64
    hangers = ''.join(f'<path d="M{x} {y_at(x):.1f}V62" stroke="{k[0]}" stroke-width="3"/>' for x in (28, 39, 50, 61, 72))
    waves = ''.join(f'<path d="M{x0} {y}q6 -5 12 0t12 0t12 0t12 0" fill="none" stroke="{k[1]}" stroke-width="4" stroke-linecap="round"/>'
                    for x0, y in ((14, 80), (26, 92)))
    c.raw(f'<path d="M12 64Q50 0 88 64" fill="none" stroke="{k[0]}" stroke-width="8" stroke-linecap="round"/>'
          f'<rect x="2" y="60" width="96" height="8" rx="2" fill="{k[0]}"/>' + hangers + waves, (2, 28, 98, 95))


def s_cubes(c, k, mono):
    s, f = 15.5, 0.866
    def P(x, y, z):
        return (50 + (x - y) * s * f - 8, 30 + (x + y) * s * 0.5 - z * s + 40)
    tones = (k[2], k[1], k[0]) if not mono else (k[0], k[0], k[0])
    ops = ('1', '1', '1') if not mono else ('0.35', '0.7', '1')
    out = []
    for (x, y, z) in ((0, 0, 0), (0, 0, 1), (0, 0, 2), (1, 0, 0), (2, 0, 0)):
        faces = (((x, y, z + 1), (x + 1, y, z + 1), (x + 1, y + 1, z + 1), (x, y + 1, z + 1)),
                 ((x, y + 1, z + 1), (x + 1, y + 1, z + 1), (x + 1, y + 1, z), (x, y + 1, z)),
                 ((x + 1, y, z + 1), (x + 1, y + 1, z + 1), (x + 1, y + 1, z), (x + 1, y, z)))
        for face, tone, op in zip(faces, tones, ops):
            pts = ' '.join(f'{P(*v)[0]:.2f},{P(*v)[1]:.2f}' for v in face)
            out.append(f'<polygon points="{pts}" fill="{tone}" fill-opacity="{op}" stroke="{tone}" stroke-opacity="{op}" stroke-width="0.4" stroke-linejoin="round"/>')
    xs = [P(*v)[0] for v in ((0, 1, 0), (3, 0, 0), (0, 0, 3), (3, 1, 1))]
    ys = [P(*v)[1] for v in ((0, 0, 3), (3, 1, 0), (1, 1, 0))]
    c.raw(''.join(out), (min(xs), min(ys), max(xs), max(ys)))


def s_landscape(c, k, mono):
    _mask_n[0] += 1
    cid = f'cl{_mask_n[0]}'
    hill1 = 'M-2 70Q28 46 58 64T102 56V102H-2Z'
    hill2 = 'M-2 84Q36 64 102 80V102H-2Z'
    if mono:
        body = f'<rect width="100" height="100" rx="22" fill="{k[0]}"/>'
        cut = (f'<circle cx="64" cy="36" r="13" fill="#000"/><path d="M-2 70Q28 46 58 64T102 56" fill="none" stroke="#000" stroke-width="3.5"/>'
               f'<path d="M-2 84Q36 64 102 80" fill="none" stroke="#000" stroke-width="3.5"/>')
        _mask(c, body, cut)
    else:
        c.raw(f'<clipPath id="{cid}"><rect width="100" height="100" rx="22"/></clipPath><g clip-path="url(#{cid})">'
              f'<rect width="100" height="100" fill="{k[0]}"/><circle cx="64" cy="36" r="13" fill="{k[1]}"/>'
              f'<path d="{hill1}" fill="{k[2]}"/><path d="{hill2}" fill="{k[3]}"/></g>', (0, 0, 100, 100))


def wm01(c, x, color, cap=21, cy=50):
    c.text('Manrope-Bold', 'Legacy', cap, x, cy - 6, color, -0.3)
    c.text('Manrope-Regular', 'Enterprises', cap, x, cy + 6 + cap, color, -0.2)


def with_wm(sym):
    def fn(c, k, mono, text_color):
        sym(c, k, mono)
        x0, y0, x1, y1 = c.box
        wm01(c, x1 + 20, text_color, cy=(y0 + y1) / 2 - 4)
    return fn


# ---------------------------------------------------------------- kolo 5: podstata Legacy Enterprises
SEP = ['#FFFFFF']   # barva podkladu pro oddělovací mezery (nastavuje main podle varianty)


def s_keyl(c, k, mono):
    body = (f'<circle cx="38" cy="22" r="15" fill="none" stroke="{k[0]}" stroke-width="10"/>'
            f'<rect x="32" y="36" width="12" height="56" fill="{k[0]}"/><rect x="32" y="80" width="50" height="12" fill="{k[0]}"/>'
            f'<rect x="56" y="91" width="9" height="11" fill="{k[0]}"/><rect x="70" y="91" width="12" height="7" fill="{k[0]}"/>'
            f'<circle cx="38" cy="22" r="5" fill="{k[1]}"/>')
    c.raw(body, (18, 2, 82, 102))


def _stadium(a, b, half):
    if half == 'top':
        return f'M{a} 50A16 16 0 0 1 {a + 16} 34H{b - 16}A16 16 0 0 1 {b} 50'
    return f'M{b} 50A16 16 0 0 1 {b - 16} 66H{a + 16}A16 16 0 0 1 {a} 50'


def s_link(c, k, mono):
    sw = 9
    def piece(a, b, half, col, over):
        d = _stadium(a, b, half)
        sep = f'<path d="{d}" fill="none" stroke="{SEP[0]}" stroke-width="{sw + 6}"/>' if over else ''
        return sep + f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{sw}"/>'
    l1, l2 = (6, 62), (38, 94)
    body = (piece(*l1, 'top', k[0], False) + piece(*l2, 'top', k[1], True)
            + piece(*l2, 'bottom', k[1], False) + piece(*l1, 'bottom', k[0], True))
    c.raw(f'<g transform="rotate(-32 50 50)">{body}</g>', (4, 14, 96, 86))


def s_growth(c, k, mono):
    bars = ''.join(f'<rect x="{x}" y="{88 - h}" width="15" height="{h}" fill="{k[0]}"/>' for x, h in ((6, 22), (26, 36), (46, 52)))
    arrow = f'<path d="M66 88V30H60L74 10L88 30H82V88Z" fill="{k[1]}"/>'
    c.raw(bars + arrow + f'<rect x="2" y="92" width="90" height="4" fill="{k[0]}"/>', (2, 10, 92, 96))


def s_hourglass(c, k, mono):
    glass = 'M27 14C27 38 46 43 46 50C46 57 27 62 27 86H73C73 62 54 57 54 50C54 43 73 38 73 14Z'
    c.raw(f'<rect x="16" y="6" width="68" height="8" rx="2" fill="{k[0]}"/><rect x="16" y="86" width="68" height="8" rx="2" fill="{k[0]}"/>'
          f'<path d="{glass}" fill="none" stroke="{k[0]}" stroke-width="5" stroke-linejoin="round"/>'
          f'<path d="M35 25H65C63 35 54 41 50 45C46 41 37 35 35 25Z" fill="{k[1]}"/>'
          f'<path d="M50 46V76" stroke="{k[1]}" stroke-width="2.4"/>'
          f'<path d="M33 85C38 75 45 71 50 71C55 71 62 75 67 85Z" fill="{k[1]}"/>', (16, 6, 84, 94))


def s_exit(c, k, mono):
    c.raw(f'<path d="M54 26H10V90H74V46" fill="none" stroke="{k[0]}" stroke-width="10" stroke-linejoin="miter"/>'
          f'<path d="M40 60L80 20" stroke="{k[1]}" stroke-width="10"/><path d="M62 8H92V38Z" fill="{k[1]}"/>', (5, 8, 92, 95))


def s_nib(c, k, mono):
    nib = 'M50 92L29 52C29 36 38 22 50 6C62 22 71 36 71 52Z'
    cut = '<path d="M50 94V58" stroke="#000" stroke-width="3.5"/><circle cx="50" cy="55" r="5.5" fill="#000"/>'
    _mask(c, f'<path d="{nib}" fill="{k[0]}"/>', cut, (29, 6, 71, 92))
    c.raw(f'<path d="M52 95C64 84 76 100 96 86" fill="none" stroke="{k[1]}" stroke-width="5" stroke-linecap="round"/>', (29, 6, 98.5, 97))


def s_echo(c, k, mono):
    L = 'M8 22H32V70H72V94H8Z'
    c.raw(f'<path d="{L}" transform="translate(18 -16)" fill="none" stroke="{k[1]}" stroke-width="5" stroke-linejoin="miter"/>'
          f'<path d="{L}" fill="{k[0]}" stroke="{SEP[0]}" stroke-width="5" paint-order="stroke"/>', (5.5, 3.5, 92.5, 96.5))


def s_lens(c, k, mono):
    bars = ''.join(f'<rect x="{x}" y="{58 - h}" width="8" height="{h}" fill="{k[1]}"/>' for x, h in ((26, 12), (38, 21), (50, 31)))
    c.raw(f'<path d="M62 62L88 88" stroke="{k[0]}" stroke-width="13" stroke-linecap="round"/>'
          f'<circle cx="42" cy="42" r="29" fill="none" stroke="{k[0]}" stroke-width="8"/>' + bars, (9, 9, 94.5, 94.5))


# ---------------------------------------------------------------- kolo 6: Odkaz a Včas jinak, moderně
def _id(prefix):
    _mask_n[0] += 1
    return f'{prefix}{_mask_n[0]}'


def _grad(c1, c2, x1=0, y1=0, x2=100, y2=100):
    gid = _id('g')
    return gid, (f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">'
                 f'<stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient>')


def _full_stadium(a, b):
    return f'M{a + 16} 34H{b - 16}A16 16 0 0 1 {b - 16} 66H{a + 16}A16 16 0 0 1 {a + 16} 34Z'


def s_link_overlap(c, k, mono):
    d1, d2 = _full_stadium(6, 62), _full_stadium(38, 94)
    mid = _id('m')
    third = k[0] if mono else k[2]
    body = (f'<mask id="{mid}" maskUnits="userSpaceOnUse" x="-20" y="-20" width="140" height="140">'
            f'<path d="{d2}" fill="none" stroke="#fff" stroke-width="13"/></mask>'
            f'<path d="{d1}" fill="none" stroke="{k[0]}" stroke-width="13"/>'
            f'<path d="{d2}" fill="none" stroke="{k[1]}" stroke-width="13"/>'
            f'<path d="{d1}" fill="none" stroke="{third}" stroke-width="13" mask="url(#{mid})"/>')
    c.raw(f'<g transform="rotate(-32 50 50)">{body}</g>', (3, 12, 97, 88))


def s_link_badge(c, k, mono):
    l1, l2 = (12, 60), (40, 88)
    cut = (f'<path d="{_stadium(*l1, "top")}" fill="none" stroke="#000" stroke-width="7"/>'
           f'<path d="{_stadium(*l2, "top")}" fill="none" stroke="#fff" stroke-width="16"/>'
           f'<path d="{_stadium(*l2, "top")}" fill="none" stroke="#000" stroke-width="7"/>'
           f'<path d="{_stadium(*l2, "bottom")}" fill="none" stroke="#000" stroke-width="7"/>'
           f'<path d="{_stadium(*l1, "bottom")}" fill="none" stroke="#fff" stroke-width="16"/>'
           f'<path d="{_stadium(*l1, "bottom")}" fill="none" stroke="#000" stroke-width="7"/>')
    _mask(c, f'<circle cx="50" cy="50" r="47" fill="{k[0]}"/><circle cx="50" cy="50" r="47" fill="none" stroke="{k[1]}" stroke-width="0"/>',
          f'<g transform="rotate(-32 50 50)">{cut}</g>', (3, 3, 97, 97))
    if not mono:
        c.raw(f'<circle cx="50" cy="50" r="47" fill="none" stroke="{k[1]}" stroke-width="3"/>', (1.5, 1.5, 98.5, 98.5))


def s_infinity(c, k, mono):
    A = 'M50 50C36 30 8 28 8 50C8 72 36 70 50 50'
    B = 'M50 50C64 30 92 28 92 50C92 72 64 70 50 50'
    if mono:
        col, defs = k[0], ''
    else:
        gid, defs = _grad(k[0], k[1], 8, 50, 92, 50)
        col = f'url(#{gid})'
    c.raw(f'<defs>{defs}</defs><path d="{A}" fill="none" stroke="{col}" stroke-width="13" stroke-linecap="round"/>'
          f'<path d="{B}" fill="none" stroke="{col}" stroke-width="13" stroke-linecap="round"/>'
          f'<path d="M43 59.5L57 40.5" stroke="{SEP[0]}" stroke-width="21"/><path d="M41.5 61.5L58.5 38.5" stroke="{col}" stroke-width="13"/>',
          (1.5, 27, 98.5, 73))


def s_l_link(c, k, mono):
    S = SEP[0]
    R = lambda x, y, w, h, col: f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{col}"/>'
    c.raw(R(14, 10, 20, 66, k[0]) + R(14, 56, 66, 20, k[0])            # L1 (roh vlevo dole)
          + R(62, 53, 4, 26, S) + R(86, 53, 4, 26, S)                   # mezera: L2 nad L1 vpravo dole
          + R(66, 24, 20, 66, k[1]) + R(20, 24, 66, 20, k[1])           # L2 (roh vpravo nahoře)
          + R(10, 21, 4, 26, S) + R(34, 21, 4, 26, S)                   # mezera: L1 nad L2 vlevo nahoře
          + R(14, 21, 20, 26, k[0]), (14, 10, 86, 90))


def s_hg_triangles(c, k, mono):
    c.raw(f'<path d="M22 10H78L50 50Z" fill="none" stroke="{k[0]}" stroke-width="6" stroke-linejoin="round"/>'
          f'<path d="M50 50L78 90H22Z" fill="{k[0]}" stroke="{k[0]}" stroke-width="6" stroke-linejoin="round"/>'
          f'<path d="M41 37H59L50 50Z" fill="{k[1]}"/>', (19, 7, 81, 93))


def s_hg_badge(c, k, mono):
    _mask(c, f'<rect x="4" y="4" width="92" height="92" rx="26" fill="{k[0]}"/>',
          '<path d="M30 22H70L50 50Z" fill="#000"/><path d="M50 50L70 78H30Z" fill="#000"/>', (4, 4, 96, 96))
    c.raw(f'<path d="M37.5 78L50 60.5L62.5 78Z" fill="{k[1]}"/><path d="M38 22H62L50 34Z" fill="{k[1]}"/>', (4, 4, 96, 96))


def s_hg_bowls(c, k, mono):
    if mono:
        col, defs = k[0], ''
    else:
        gid, defs = _grad(k[1], k[2], 50, 54, 50, 92)
        col = f'url(#{gid})'
    c.raw(f'<defs>{defs}</defs><path d="M14 10A36 36 0 0 0 86 10Z" fill="none" stroke="{k[0]}" stroke-width="5" stroke-linejoin="round"/>'
          f'<path d="M14 90A36 36 0 0 1 86 90Z" fill="{col}"/><circle cx="50" cy="50" r="3.6" fill="{k[0]}"/>', (11.5, 7.5, 88.5, 90))


def s_hg_links(c, k, mono):
    mid = _id('m')
    third = k[0] if mono else k[3]
    ring1 = '<circle cx="50" cy="32" r="17" fill="none" stroke="{}" stroke-width="8"{}/>'
    ring2 = '<circle cx="50" cy="68" r="17" fill="none" stroke="{}" stroke-width="8"/>'
    c.raw(f'<rect x="24" y="1" width="52" height="6" rx="2" fill="{k[0]}"/><rect x="24" y="93" width="52" height="6" rx="2" fill="{k[0]}"/>'
          f'<path d="M37.6 76A13 13 0 0 0 62.4 76Z" fill="{k[2] if not mono else k[0]}"/>'
          f'<mask id="{mid}" maskUnits="userSpaceOnUse" x="0" y="0" width="100" height="100">{ring2.format("#fff")}</mask>'
          + ring1.format(k[0], '') + ring2.format(k[1]) + ring1.format(third, f' mask="url(#{mid})"'), (24, 1, 76, 99))


def s_ribbon(c, k, mono):
    if mono:
        c.raw(f'<path d="M18 8H40V68H88V90H18Z" fill="{k[0]}"/><path d="M18 90L40 68V90Z" fill="{SEP[0]}" fill-opacity=".45"/>', (18, 8, 88, 90))
        return
    gid, defs = _grad(k[0], k[1], 29, 8, 29, 90)
    c.raw(f'<defs>{defs}</defs><rect x="18" y="8" width="22" height="82" fill="url(#{gid})"/>'
          f'<rect x="40" y="68" width="48" height="22" fill="{k[1]}"/><path d="M18 90L40 68V90Z" fill="{k[2]}"/>', (18, 8, 88, 90))


def s_venn(c, k, mono):
    cid = _id('c')
    if mono:
        c.raw(f'<circle cx="36" cy="50" r="30" fill="none" stroke="{k[0]}" stroke-width="5"/>'
              f'<circle cx="64" cy="50" r="30" fill="none" stroke="{k[0]}" stroke-width="5"/>'
              f'<clipPath id="{cid}"><circle cx="36" cy="50" r="30"/></clipPath><circle cx="64" cy="50" r="30" fill="{k[0]}" clip-path="url(#{cid})"/>',
              (3.5, 17.5, 96.5, 82.5))
        return
    c.raw(f'<circle cx="36" cy="50" r="30" fill="{k[0]}"/><circle cx="64" cy="50" r="30" fill="{k[1]}"/>'
          f'<clipPath id="{cid}"><circle cx="36" cy="50" r="30"/></clipPath><circle cx="64" cy="50" r="30" fill="{k[2]}" clip-path="url(#{cid})"/>',
          (6, 20, 94, 80))


# ---------------------------------------------------------------- kolo 7: název „Legent“, nové styly
# Ručně konstruovaná malá písmena: účaří y=60, x-výška 40 (y 20–60), tah 10.
def _ring(cx, col, extra=''):
    return f'<circle cx="{cx}" cy="40" r="15" fill="none" stroke="{col}" stroke-width="10"{extra}/>'


def _e(cx, col):
    mid = _id('m')
    return (f'<mask id="{mid}" maskUnits="userSpaceOnUse" x="{cx - 30}" y="0" width="60" height="80">'
            f'<rect x="{cx - 30}" y="0" width="60" height="80" fill="#fff"/><path d="M{cx + 4} 46L{cx + 26} 46L{cx + 26} 62L{cx + 4} 62Z" fill="#000"/></mask>'
            f'<g mask="url(#{mid})">{_ring(cx, col)}<rect x="{cx - 20}" y="35.5" width="40" height="9" fill="{col}"/></g>')


def _g(cx, col):
    return (_ring(cx, col) + f'<path d="M{cx + 15} 22V66A15 15 0 0 1 {cx - 13} 74" fill="none" stroke="{col}" stroke-width="10"/>')


def _n(x, col):
    return f'<path d="M{x + 5} 20V60M{x + 5} 38A15 15 0 0 1 {x + 35} 38V60" fill="none" stroke="{col}" stroke-width="10"/>'


def _t(x, col):
    return f'<rect x="{x}" y="6" width="10" height="54" fill="{col}"/><rect x="{x - 6}" y="20" width="24" height="9" fill="{col}"/>'


def s_constructed(c, k, mono, tc):
    a = k[1] if not mono else k[0]
    c.raw(f'<rect x="0" y="0" width="10" height="60" fill="{k[0]}"/>' + _e(36, k[0]) + _g(84, k[0]) + _e(132, k[0])
          + _n(160, k[0]) + _t(206, k[0]) + f'<rect x="230" y="50" width="10" height="10" fill="{a}"/>', (0, 0, 240, 80))


def s_chain_word(c, k, mono, tc):
    S = SEP[0]
    a = k[1] if not mono else k[0]
    halo = f' stroke="{S}"'
    c.raw(f'<rect x="0" y="0" width="10" height="60" fill="{k[0]}"/>'
          + _e(34, k[0]) + _e(98, k[0])
          + f'<circle cx="66" cy="40" r="15" fill="none" stroke="{S}" stroke-width="15"/>'
          + _g(66, a)
          + _n(126, k[0]) + _t(172, k[0]), (0, 0, 190, 80))


def s_bauhaus(c, k, mono, tc):
    col = (lambda i: k[0]) if mono else (lambda i: k[i % len(k)])
    R = lambda x, y, w, h, cl: f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{cl}"/>'
    parts = []
    parts.append(R(0, 0, 18, 60, col(0)) + R(18, 42, 22, 18, col(1)))                                   # L
    parts.append(R(50, 0, 18, 60, col(2)) + R(68, 0, 22, 16, col(2)) + R(68, 22, 16, 16, col(1)) + R(68, 44, 22, 16, col(2)))  # E
    parts.append(f'<path d="M150 18A30 30 0 1 0 152 42" fill="none" stroke="{col(3)}" stroke-width="18"/>'
                 + R(128, 30, 24, 14, col(1)))                                                          # G
    parts.append(R(162, 0, 18, 60, col(2)) + R(180, 0, 22, 16, col(2)) + R(180, 22, 16, 16, col(1)) + R(180, 44, 22, 16, col(2)))  # E
    parts.append(R(212, 0, 18, 60, col(0)) + f'<path d="M230 0H246L266 60H250Z" fill="{col(3)}"/>' + R(258, 0, 18, 60, col(0)))  # N
    parts.append(R(284, 0, 44, 16, col(1)) + R(297, 16, 18, 44, col(0)))                                 # T
    c.raw(''.join(parts), (0, 0, 328, 60))


def s_shift(c, k, mono, tc):
    cap = 40
    d, w = build.text_path('Unbounded-Bold', 'LEGENT', cap, 0, cap, 0.6)
    a = k[1] if not mono else k[0]
    top, bot = _id('c'), _id('c')
    c.raw(f'<clipPath id="{top}"><rect x="-5" y="-5" width="{w + 20}" height="{cap / 2 + 3}"/></clipPath>'
          f'<clipPath id="{bot}"><rect x="-5" y="{cap / 2 + 1.5}" width="{w + 20}" height="{cap}"/></clipPath>'
          f'<path d="{d}" fill="{k[0]}" clip-path="url(#{top})"/>'
          f'<g transform="translate(7 0)"><path d="{d}" fill="{a}" clip-path="url(#{bot})"/></g>', (0, 0, w + 7, cap))


def s_block(c, k, mono, tc):
    cap = 30
    font = 'Archivo-ExpBold'
    pad, gap = 14, 12
    cell = max(m(font, ch, cap) for ch in 'LEGNT') + 5
    W = pad * 2 + cell * 3
    H = pad * 2 + cap * 2 + gap
    cut = ''
    for row, word in enumerate(('LEG', 'ENT')):
        for i, ch in enumerate(word):
            w = m(font, ch, cap)
            d, _ = build.text_path(font, ch, cap, pad + i * cell + (cell - w) / 2, pad + cap + row * (cap + gap))
            cut += f'<path d="{d}" fill="#000"/>'
    a = k[1] if not mono else k[0]
    _mask(c, f'<rect width="{W}" height="{H}" fill="{k[0]}"/>', cut + f'<rect x="{pad}" y="{pad + cap + gap / 2 - 1.2}" width="{cell * 3}" height="2.4" fill="#000"/>', (0, 0, W, H))
    if not mono:
        c.raw(f'<rect x="{W - 12}" y="{H - 12}" width="12" height="12" fill="{a}"/>', (0, 0, W, H))


def s_outline(c, k, mono, tc):
    cap = 44
    d, w = build.text_path('Unbounded-Bold', 'Legent', cap, 0, cap, 0.5)
    a = k[1] if not mono else k[0]
    c.raw(f'<path d="{d}" transform="translate(5 5)" fill="{a}"/>'
          f'<path d="{d}" fill="{SEP[0]}" stroke="{k[0]}" stroke-width="2.6" stroke-linejoin="round"/>', (-1.3, -1.3, w + 6.3, cap + 16))


def s_gradient(c, k, mono, tc):
    cap = 40
    d, w = build.text_path('Unbounded-Bold', 'legent', cap, 0, cap, -0.6)
    if mono:
        fill, defs = k[0], ''
    else:
        gid, defs = _grad(k[0], k[1], 0, 0, w, 0)
        fill = f'url(#{gid})'
    a = k[2] if not mono else k[0]
    c.raw(f'<defs>{defs}</defs><path d="{d}" fill="{fill}"/><circle cx="{w + 8}" cy="{cap - 5}" r="5" fill="{a}"/>', (0, -14, w + 13, cap + 14))


def s_switch(c, k, mono, tc):
    cap = 26
    d, w = build.text_path('Unbounded-Medium', 'legent', cap, 26, 50 / 2 + cap / 2 + 1, -0.2)
    H = 50
    W = 26 + w + 18 + 38 + 6
    _mask(c, f'<rect width="{W}" height="{H}" rx="25" fill="{k[0]}"/>', f'<path d="{d}" fill="#000"/>', (0, 0, W, H))
    c.raw(f'<circle cx="{W - 25}" cy="25" r="18" fill="{k[1] if not mono else SEP[0]}"/>', (0, 0, W, H))


# ---------------------------------------------------------------- kolo 8: „Legent“ dál – rozvinutí 43, 46, 48, 49, 50
def _mono_word(col, sw=4.5):
    """Monolinková malá písmena legent (účaří 60, x-výška 20–60), zakulacené konce."""
    def e(cx):
        return f'M{cx - 15} 40H{cx + 15}A15 15 0 1 0 {cx + 10.6} 50.6'
    d = ('M2 0V60' + e(28) + f'M76 40m-15 0a15 15 0 1 0 30 0a15 15 0 1 0 -30 0M91 25V66A15 15 0 0 1 63 74'
         + e(124) + 'M154 20V60M154 38A15 15 0 0 1 184 38V60M200 6V52A8 8 0 0 0 208 60M192 22H212')
    return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>'


def s_monoline(c, k, mono, tc):
    a = k[1] if not mono else k[0]
    c.raw(_mono_word(k[0]) + f'<circle cx="226" cy="57" r="4.5" fill="{a}"/>', (-0.3, -2.3, 230.5, 80.3))


def s_constructed_grad(c, k, mono, tc):
    if mono:
        f, defs = k[0], ''
    else:
        gid, defs = _grad(k[0], k[1], 0, 0, 240, 0)
        f = f'url(#{gid})'
    a = k[2] if not mono else k[0]
    c.raw(f'<defs>{defs}</defs><rect x="0" y="0" width="10" height="60" fill="{f}"/>' + _e(36, f) + _g(84, f) + _e(132, f)
          + _n(160, f) + _t(206, f) + f'<rect x="230" y="50" width="10" height="10" fill="{a}"/>', (0, 0, 240, 80))


def s_steps(c, k, mono, tc):
    cap = 42
    d, w = build.text_path('Unbounded-Bold', 'LEGENT', cap, 0, cap, 0.6)
    h, gap, step = (cap - 4) / 3, 2, 4.5
    out = ''
    for i in range(3):
        cid = _id('c')
        y = i * (h + gap)
        col = k[0] if mono else k[i]
        out += (f'<clipPath id="{cid}"><rect x="-5" y="{y - (5 if i == 0 else 0)}" width="{w + 30}" height="{h + (5 if i in (0, 2) else 0)}"/></clipPath>'
                f'<g transform="translate({i * step} 0)"><path d="{d}" fill="{col}" clip-path="url(#{cid})"/></g>')
    c.raw(out, (0, 0, w + 2 * step, cap))


def s_long_shadow(c, k, mono, tc):
    cap = 44
    d, w = build.text_path('Unbounded-Bold', 'Legent', cap, 0, cap, 0.5)
    a = k[1] if not mono else k[0]
    sh = ''.join(f'<path d="{d}" transform="translate({i * 0.8} {i * 0.8})" fill="{a}"/>' for i in range(10, 0, -1))
    main = (f'<path d="{d}" fill="{SEP[0]}" stroke="{k[0]}" stroke-width="2.6" stroke-linejoin="round"/>' if mono
            else f'<path d="{d}" fill="{k[0]}"/>')
    c.raw(sh + main, (-1.3, -1.3, w + 9.3, cap + 20))


def s_progress(c, k, mono, tc):
    cap = 38
    d, w = build.text_path('Unbounded-Medium', 'legent', cap, 0, cap, -0.3)
    a = k[1] if not mono else k[0]
    y = cap + 22
    fill = w * 0.8
    track = k[2] if not mono else k[0]
    op = '' if not mono else ' opacity=".25"'
    c.raw(f'<path d="{d}" fill="{k[0]}"/>'
          f'<rect x="0" y="{y - 3}" width="{w}" height="6" rx="3" fill="{track}"{op}/>'
          f'<rect x="0" y="{y - 3}" width="{fill}" height="6" rx="3" fill="{a}"/>'
          f'<circle cx="{fill}" cy="{y}" r="7" fill="{a}"/>', (0, -14, w, y + 7))


def s_cursor(c, k, mono, tc):
    cap = 44
    d, w = build.text_path('SpaceGrotesk-Bold', 'legent', cap, 0, cap, -0.4)
    a = k[1] if not mono else k[0]
    c.raw(f'<path d="{d}" fill="{k[0]}"/><rect x="{w + 6}" y="{cap - 32}" width="18" height="32" fill="{a}"/>', (0, -14, w + 24, cap + 12))


def s_handover(c, k, mono, tc):
    cap = 42
    d, w = build.text_path('Unbounded-Bold', 'LEGENT', cap, 0, cap, 0.6)
    a = k[1] if not mono else k[0]
    x1, x2 = w * 0.56, w * 0.44
    L, R = _id('c'), _id('c')
    c.raw(f'<clipPath id="{L}"><path d="M-5 -5H{x1 + 6}L{x2 + 6} {cap + 5}H-5Z"/></clipPath>'
          f'<clipPath id="{R}"><path d="M{x1 + 9} -5H{w + 5}V{cap + 5}H{x2 + 9}Z"/></clipPath>'
          f'<path d="{d}" fill="{k[0]}" clip-path="url(#{L})"/><path d="{d}" fill="{a}" clip-path="url(#{R})"/>', (0, 0, w, cap))


def s_app(c, k, mono, tc):
    if mono:
        f, defs = k[0], ''
    else:
        gid, defs = _grad(k[0], k[1], 0, 0, 64, 64)
        f = f'url(#{gid})'
    a = k[2] if not mono else SEP[0]
    ld, lw = build.text_path('Unbounded-Bold', 'L', 30, 0, 0)
    cap = 30
    wd, ww = build.text_path('Unbounded-Medium', 'legent', cap, 82, 32 + cap / 2, -0.3)
    c.raw(f'<defs>{defs}</defs><rect width="64" height="64" rx="16" fill="{f}"/>'
          f'<path d="{ld}" transform="translate({32 - lw / 2 - 3} 47)" fill="{SEP[0]}"/>'
          f'<circle cx="{32 + lw / 2 + 4}" cy="43" r="4" fill="{a}"/>'
          f'<path d="{wd}" fill="{tc if mono else k[3]}"/>', (0, 0, 82 + ww, 64))


# ---------------------------------------------------------------- kolo 9: hra Legent × legend
def s_t_and_d(c, k, mono, tc):
    a = k[1] if not mono else k[0]
    ring = f'<circle cx="228" cy="40" r="15" fill="none" stroke="{a}" stroke-width="10"/>'
    c.raw(f'<rect x="0" y="0" width="10" height="60" fill="{k[0]}"/>' + _e(36, k[0]) + _g(84, k[0]) + _e(132, k[0])
          + _n(160, k[0]) + ring + f'<rect x="238" y="0" width="10" height="60" fill="{k[0]}"/>'
          f'<rect x="228" y="20" width="34" height="9" fill="{k[0]}"/>', (0, 0, 262, 80))


def s_correction(c, k, mono, tc):
    cap, f = 36, 'Unbounded-Medium'
    d1, w1 = build.text_path(f, 'legen', cap, 0, cap)
    wd = m(f, 'd', cap)
    d2, _ = build.text_path(f, 'd', cap, w1 + 1, cap)
    a = k[1] if not mono else k[0]
    grey = k[2] if not mono else k[0]
    d3, wt = build.text_path('Unbounded-Bold', 't', 24, w1 + 1 + wd / 2 - m('Unbounded-Bold', 't', 24) / 2, -8)
    c.raw(f'<path d="{d1}" fill="{k[0]}"/><path d="{d2}" fill="{grey}"/>'
          f'<path d="M{w1 - 2} {cap * 0.62}L{w1 + wd + 4} {cap * 0.38}" stroke="{a}" stroke-width="3.5" stroke-linecap="round"/>'
          f'<path d="{d3}" fill="{a}"/>', (0, -28, w1 + wd + 4, cap + 10))


def _star(cx, cy, r, col):
    pts = []
    for i in range(10):
        ang = math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append(f'{cx + rr * math.cos(ang):.2f},{cy - rr * math.sin(ang):.2f}')
    return f'<polygon points="{" ".join(pts)}" fill="{col}"/>'


def s_star(c, k, mono, tc):
    cap = 40
    d, w = build.text_path('Unbounded-Bold', 'legent', cap, 0, cap, -0.6)
    a = k[1] if not mono else k[0]
    c.raw(f'<path d="{d}" fill="{k[0]}"/>' + _star(w + 13, 8, 10, a), (0, -14, w + 23, cap + 14))


def s_d_behind_t(c, k, mono, tc):
    cap, f = 42, 'Unbounded-Bold'
    d1, w1 = build.text_path(f, 'LEGEN', cap, 0, cap, 0.6)
    x = w1 + 5
    wD, wT = m(f, 'D', cap), m(f, 'T', cap)
    dD, _ = build.text_path(f, 'D', cap, x, cap)
    dT, _ = build.text_path(f, 'T', cap, x, cap)
    dD, _ = build.text_path(f, 'D', cap, x + 12, cap)
    a = k[1] if not mono else k[0]
    S = SEP[0]
    c.raw(f'<path d="{dD}" fill="{a}"/><path d="{dT}" fill="{k[0]}" stroke="{S}" stroke-width="3" paint-order="stroke"/>'
          f'<path d="{d1}" fill="{k[0]}"/>', (0, 0, x + 12 + wD, cap))


def s_laurel(c, k, mono, tc):
    a = k[1] if not mono else k[0]
    cx, cy, r = 32, 32, 27
    out = ''
    for side in (-1, 1):
        for i in range(6):
            deg = 252 - i * 24 if side < 0 else 288 + i * 24
            t = math.radians(deg)
            px, py = cx + r * math.cos(t), cy - r * math.sin(t)
            rot = -(deg + 90) + side * 25
            out += f'<ellipse cx="{px:.2f}" cy="{py:.2f}" rx="6.5" ry="2.8" transform="rotate({rot:.1f} {px:.2f} {py:.2f})" fill="{a}"/>'
    ld, lw = build.text_path('Unbounded-Bold', 'L', 26, 0, 0)
    wd, ww = build.text_path('Unbounded-Medium', 'legent', 30, 78, 32 + 15, -0.3)
    c.raw(out + f'<path d="{ld}" transform="translate({cx - lw / 2} {cy + 13})" fill="{k[0]}"/><path d="{wd}" fill="{k[0]}"/>',
          (0, 0, 78 + ww, 64))


def s_reflection(c, k, mono, tc):
    cap, f, gap = 36, 'Unbounded-Bold', 6
    d1, w1 = build.text_path(f, 'LEGENT', cap, 0, cap, 0.6)
    d2, w2 = build.text_path(f, 'LEGEND', cap, 0, cap, 0.6)
    a = k[1] if not mono else k[0]
    mid, gid = _id('m'), _id('g')
    y0, y1 = cap + gap, 2 * cap + gap
    c.raw(f'<defs><linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="0" y1="{y0}" x2="0" y2="{y1}">'
          f'<stop offset="0" stop-color="#fff" stop-opacity=".75"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
          f'<mask id="{mid}" maskUnits="userSpaceOnUse" x="-5" y="{y0 - 2}" width="{max(w1, w2) + 10}" height="{cap + 4}">'
          f'<rect x="-5" y="{y0 - 2}" width="{max(w1, w2) + 10}" height="{cap + 4}" fill="url(#{gid})"/></mask></defs>'
          f'<path d="{d1}" fill="{k[0]}"/>'
          f'<g mask="url(#{mid})"><path d="{d2}" transform="translate(0 {2 * cap + gap}) scale(1 -1)" fill="{a}"/></g>',
          (0, 0, max(w1, w2), y1))


def s_tagline(c, k, mono, tc):
    a = k[1] if not mono else k[0]
    d, w = build.text_path('Manrope-Bold', 'Z FIRMY LEGENDA', 11, 0, 104, 3.2)
    sc = 240 / w
    c.raw(f'<rect x="0" y="0" width="10" height="60" fill="{k[0]}"/>' + _e(36, k[0]) + _g(84, k[0]) + _e(132, k[0])
          + _n(160, k[0]) + _t(206, k[0]) + f'<rect x="230" y="50" width="10" height="10" fill="{a}"/>'
          f'<path d="{d}" fill="{a}" transform="scale({sc:.4f} 1)"/>', (0, 0, 240, 104))


# ---------------------------------------------------------------- kolo 10: pro cílovou skupinu (majitelé zavedených firem)
DESC = 'PŘÍPRAVA A PRODEJ FIREM'


def _desc(x, baseline, width, cap, col, text=DESC, font='Manrope-SemiBold'):
    d, _ = build.text_path(font, text, cap, x, baseline, build.justify(font, text, cap, width))
    return f'<path d="{d}" fill="{col}"/>'


def _word43(col, t=True):
    return (f'<rect x="0" y="0" width="10" height="60" fill="{col}"/>' + _e(36, col) + _g(84, col) + _e(132, col)
            + _n(160, col) + (_t(206, col) if t else ''))


def s_growth_t(c, k, mono, tc):
    a = k[1] if not mono else k[0]
    c.raw(_word43(k[0], t=False) + f'<rect x="206" y="12" width="10" height="48" fill="{k[0]}"/>'
          f'<rect x="200" y="26" width="24" height="8" fill="{k[0]}"/>'
          f'<path d="M197 15L211 -2L225 15Z" fill="{a}"/>', (0, -2, 225, 80))


def s_two_l(c, k, mono, tc):
    a = k[1] if not mono else k[0]
    g = k[2] if not mono else k[0]
    R = lambda x, y, w, h, cl: f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{cl}"/>'
    mark = R(0, 0, 16, 60, k[0]) + R(16, 44, 24, 16, k[0]) + R(44, 0, 16, 60, a) + R(20, 0, 24, 16, a)
    wd, ww = build.text_path('Unbounded-Medium', 'legent', 30, 80, 36, -0.3)
    c.raw(mark + f'<path d="{wd}" fill="{k[0]}"/>' + _desc(81, 58, ww - 1, 7.5, g), (0, 0, 80 + ww, 60))


def s_seal(c, k, mono, tc):
    a = k[1] if not mono else k[0]
    font, cap, rb = 'Manrope-Bold', 7, 34.5
    rt = rb + cap / 2
    text = 'LEGENT · ' + DESC + ' · '
    ws = [m(font, ch, cap) for ch in text]
    extra = (2 * math.pi * rt - sum(ws)) / len(ws)
    out, pos = '', -(sum(ws[:6]) + 5 * extra) / 2
    for ch, w in zip(text, ws):
        if ch != ' ':
            ang = math.degrees((pos + w / 2) / rt)
            d, _ = build.text_path(font, ch, cap, -w / 2, -rb)
            out += f'<path d="{d}" transform="translate(50 50) rotate({ang:.2f})" fill="{k[0]}"/>'
        pos += w + extra
    ld, lw = build.text_path('Unbounded-Bold', 'L', 28, 0, 0)
    c.raw(f'<circle cx="50" cy="50" r="48" fill="none" stroke="{k[0]}" stroke-width="3"/>'
          f'<circle cx="50" cy="50" r="28" fill="none" stroke="{k[0]}" stroke-width="1.5"/>' + out
          + f'<path d="{ld}" transform="translate({50 - lw / 2 - 3} 64)" fill="{k[0]}"/>'
          f'<circle cx="{50 + lw / 2 + 4}" cy="60.5" r="3.5" fill="{a}"/>', (0, 0, 100, 100))


def s_keyhole(c, k, mono, tc):
    a = k[1] if not mono else k[0]
    c.raw(_word43(k[0]) + f'<circle cx="236" cy="43" r="7" fill="{a}"/><path d="M232 46L229 60H243L240 46Z" fill="{a}"/>', (0, 0, 243, 80))


def s_gold(c, k, mono, tc):
    a = k[1] if not mono else k[0]
    cap = 34
    d, w = build.text_path('Unbounded-Bold', 'LEGENT', cap, 0, cap, 4)
    dw = w * 0.62
    x0 = (w - dw) / 2
    c.raw(f'<path d="{d}" fill="{k[0]}"/>'
          f'<rect x="0" y="{cap + 15.5}" width="{x0 - 8}" height="1.6" fill="{a}"/>'
          f'<rect x="{x0 + dw + 8}" y="{cap + 15.5}" width="{w - x0 - dw - 8}" height="1.6" fill="{a}"/>'
          + _desc(x0, cap + 20, dw, 7.5, a), (0, 0, w, cap + 20))


def s_43_desc(c, k, mono, tc):
    a = k[1] if not mono else k[0]
    g = k[2] if not mono else k[0]
    c.raw(_word43(k[0]) + f'<rect x="230" y="50" width="10" height="10" fill="{a}"/>' + _desc(1, 102, 239, 13, g), (0, 0, 240, 102))


def s_46_desc(c, k, mono, tc):
    cap = 40
    d, w = build.text_path('Unbounded-Bold', 'LEGENT', cap, 0, cap, 0.6)
    a = k[1] if not mono else k[0]
    g = k[2] if not mono else k[0]
    top, bot = _id('c'), _id('c')
    c.raw(f'<clipPath id="{top}"><rect x="-5" y="-5" width="{w + 20}" height="{cap / 2 + 3}"/></clipPath>'
          f'<clipPath id="{bot}"><rect x="-5" y="{cap / 2 + 1.5}" width="{w + 20}" height="{cap}"/></clipPath>'
          f'<path d="{d}" fill="{k[0]}" clip-path="url(#{top})"/>'
          f'<g transform="translate(7 0)"><path d="{d}" fill="{a}" clip-path="url(#{bot})"/></g>'
          + _desc(7, cap + 19, w, 8.6, g), (0, 0, w + 7, cap + 19))


def s_49_desc(c, k, mono, tc):
    cap = 40
    d, w = build.text_path('Unbounded-Bold', 'legent', cap, 0, cap, -0.6)
    if mono:
        fill, defs = k[0], ''
    else:
        gid, defs = _grad(k[0], k[1], 0, 0, w, 0)
        fill = f'url(#{gid})'
    a = k[2] if not mono else k[0]
    g = k[3] if not mono else k[0]
    c.raw(f'<defs>{defs}</defs><path d="{d}" fill="{fill}"/><circle cx="{w + 8}" cy="{cap - 5}" r="5" fill="{a}"/>'
          + _desc(1, cap + 30, w + 12, 9, g), (0, -14, w + 13, cap + 30))


# ---------------------------------------------------------------- kolo 11: nové styly
def s_stencil(c, k, mono, tc):
    cap = 48
    d, w = build.text_path('BigShouldersStencil-ExtraBold', 'LEGENT', cap, 0, cap, 2)
    a = k[1] if not mono else k[0]
    c.raw(f'<path d="{d}" fill="{k[0]}"/><rect x="{w + 6}" y="{cap - 9}" width="9" height="9" fill="{a}"/>', (0, 0, w + 15, cap))


PIX = {
    'l': ['X', 'X', 'X', 'X', 'X', 'X', 'X'],
    'e': ['', '', '.XX.', 'X..X', 'XXXX', 'X...', '.XXX'],
    'g': ['', '', '.XXX', 'X..X', 'X..X', '.XXX', '...X', 'XXX.'],
    'n': ['', '', 'XXX.', 'X..X', 'X..X', 'X..X', 'X..X'],
    't': ['.X.', '.X.', 'XXX', '.X.', '.X.', '.X.', '..XX'],
}


def s_pixel(c, k, mono, tc):
    a = k[1] if not mono else k[0]
    px, x, out = 8, 0, ''
    for ch in 'legent':
        rows = PIX[ch]
        wcol = max(len(r) for r in rows)
        for ry, row in enumerate(rows):
            for cx, v in enumerate(row):
                if v == 'X':
                    out += f'<rect x="{(x + cx) * px}" y="{ry * px}" width="{px - 1}" height="{px - 1}" fill="{k[0]}"/>'
        x += wcol + 1
    out += f'<rect x="{x * px}" y="{6 * px}" width="{px - 1}" height="{px - 1}" fill="{a}"/>'
    c.raw(out, (0, 0, (x + 1) * px - 1, 8 * px - 1))


def s_retro(c, k, mono, tc):
    cap = 40
    d, w = build.text_path('Shrikhand-Regular', 'legent', cap, 0, cap, 0)
    S = SEP[0]
    cols = (k[1], k[2], k[3]) if not mono else (k[0],) * 3
    stripes = ''.join(f'<rect x="-70" y="{14 + i * 7.5}" width="{w + 70}" height="5" fill="{col}"/>' for i, col in enumerate(cols))
    c.raw(stripes + f'<path d="{d}" fill="{k[0]}" stroke="{S}" stroke-width="5" paint-order="stroke" stroke-linejoin="round"/>',
          (-70, -12, w + 4, cap + 12))


def s_deco(c, k, mono, tc):
    cap = 36
    d, w = build.text_path('PoiretOne-Regular', 'LEGENT', cap, 0, cap, 9)
    a = k[1] if not mono else k[0]
    cx = w / 2
    rays = ''.join(
        f'<path d="M{cx} -6L{cx + 26 * math.cos(math.radians(t)):.2f} {-6 - 26 * math.sin(math.radians(t)):.2f}" stroke="{a}" stroke-width="1.6"/>'
        for t in range(20, 161, 20))
    c.raw(rays + f'<circle cx="{cx}" cy="-6" r="7" fill="{a}"/>'
          f'<rect x="0" y="-3" width="{w}" height="1.4" fill="{a}"/><rect x="0" y="{cap + 7}" width="{w}" height="1.4" fill="{a}"/>'
          f'<rect x="0" y="{cap + 11}" width="{w}" height="0.8" fill="{a}"/>'
          f'<path d="{d}" fill="{k[0]}"/>', (0, -34, w, cap + 12))


def s_neon(c, k, mono, tc):
    cap = 40
    d, w = build.text_path('Monoton-Regular', 'LEGENT', cap, 22, 22 + cap, 1)
    W, H = w + 44, cap + 44
    if mono:
        c.raw(f'<rect width="{W}" height="{H}" rx="14" fill="{k[0]}"/><path d="{d}" fill="{SEP[0]}"/>', (0, 0, W, H))
        return
    fid = _id('f')
    c.raw(f'<defs><filter id="{fid}" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="3"/></filter></defs>'
          f'<rect width="{W}" height="{H}" rx="14" fill="{k[0]}"/>'
          f'<path d="{d}" fill="{k[1]}" filter="url(#{fid})"/><path d="{d}" fill="{k[2]}"/>', (0, 0, W, H))


def s_halftone(c, k, mono, tc):
    cap = 46
    d, w = build.text_path('ArchivoBlack-Regular', 'LEGENT', cap, 0, cap, 1)
    cid = _id('c')
    dots, step = '', 3.6
    y = step / 2
    while y < cap:
        x = step / 2 + (step / 2 if int(y / step) % 2 else 0)
        while x < w:
            r = 0.55 + 1.55 * (x / w)
            dots += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.2f}"/>'
            x += step
        y += step
    a = k[1] if not mono else k[0]
    c.raw(f'<clipPath id="{cid}"><path d="{d}"/></clipPath><g clip-path="url(#{cid})" fill="{k[0]}">{dots}</g>'
          f'<rect x="{w + 5}" y="{cap - 8}" width="8" height="8" fill="{a}"/>', (0, 0, w + 13, cap))


def s_glitch(c, k, mono, tc):
    cap = 42
    d, w = build.text_path('Unbounded-Bold', 'LEGENT', cap, 0, cap, 0.6)
    if mono:
        c.raw(f'<path d="{d}" fill="{k[0]}"/>', (0, 0, w, cap))
        return
    c.raw(f'<path d="{d}" transform="translate(-3.5 0)" fill="{k[1]}"/><path d="{d}" transform="translate(3.5 0)" fill="{k[2]}"/>'
          f'<path d="{d}" fill="{k[0]}"/>', (-3.5, 0, w + 3.5, cap))


def s_swiss(c, k, mono, tc):
    cap = 34
    f = 'Manrope-Bold'
    a = k[1] if not mono else k[0]
    lines = ('le', 'ge', 'nt')
    lh = cap * 1.42
    out, wmax = '', 0
    for i, t in enumerate(lines):
        d, w = build.text_path(f, t, cap, 0, cap + i * lh, -1)
        out += f'<path d="{d}" fill="{k[0]}"/>'
        wmax = max(wmax, w)
    for i in range(1, 3):
        out += f'<rect x="0" y="{cap + (i - 1) * lh + 12.5}" width="{wmax + 30}" height="1.2" fill="{k[0]}"/>'
    out += f'<rect x="{wmax + 14}" y="0" width="16" height="16" fill="{a}"/>'
    c.raw(out, (0, -10, wmax + 30, cap + 2 * lh + 4))


# ---------------------------------------------------------------- kolo 12: šipky a křížky
def s_arrow_through(c, k, mono, tc):
    cap = 44
    d, w = build.text_path('ArchivoBlack-Regular', 'LEGENT', cap, 0, cap, 1)
    a = k[1] if not mono else k[0]
    y = cap + 12
    c.raw(f'<path d="{d}" fill="{k[0]}"/>'
          f'<rect x="0" y="{y - 3.5}" width="{w + 8}" height="7" fill="{a}"/>'
          f'<path d="M{w + 6} {y - 12}L{w + 26} {y}L{w + 6} {y + 12}Z" fill="{a}"/>', (0, 0, w + 26, y + 12))


def s_signpost(c, k, mono, tc):
    cap = 26
    d, w = build.text_path('Unbounded-Bold', 'LEGENT', cap, 20, 25 + cap / 2, 1)
    H = 50
    W = w + 40
    a = k[1] if not mono else k[0]
    S = SEP[0]
    c.raw(f'<path d="M0 0H{W}V{H}H0Z" fill="{k[0]}"/><path d="M{W + 4} 0L{W + 30} {H / 2}L{W + 4} {H}Z" fill="{a}"/>'
          f'<path d="{d}" fill="{S}"/>', (0, 0, W + 30, H))


def s_plus(c, k, mono, tc):
    cap = 42
    d, w = build.text_path('Unbounded-Bold', 'LEGEN', cap, 0, cap, 0.6)
    a = k[1] if not mono else k[0]
    sw, L = cap * 0.24, cap * 0.92
    x0 = w + 6
    cx, cy = x0 + L / 2, cap / 2
    c.raw(f'<path d="{d}" fill="{k[0]}"/><rect x="{x0}" y="{cy - sw / 2}" width="{L}" height="{sw}" fill="{a}"/>'
          f'<rect x="{cx - sw / 2}" y="{cy - L / 2}" width="{sw}" height="{L}" fill="{a}"/>', (0, 0, x0 + L, cap))


def _pattern_word(c, k, mono, shape, step):
    cap = 46
    d, w = build.text_path('ArchivoBlack-Regular', 'LEGENT', cap, 0, cap, 1)
    cid = _id('c')
    out = ''
    y = step / 2
    while y < cap + step / 2:
        x = step / 2
        while x < w + step / 2:
            out += shape(x, y, x / w)
            x += step
        y += step
    a = k[1] if not mono else k[0]
    return d, w, cap, cid, out, a


def s_cross_raster(c, k, mono, tc):
    def sh(x, y, t):
        r = 0.7 + 1.5 * t
        return f'M{x - r:.1f} {y:.1f}H{x + r:.1f}M{x:.1f} {y - r:.1f}V{y + r:.1f}'
    d, w, cap, cid, out, a = _pattern_word(c, k, mono, sh, 4.2)
    c.raw(f'<clipPath id="{cid}"><path d="{d}"/></clipPath><path d="{out}" clip-path="url(#{cid})" stroke="{k[0]}" stroke-width="1.5" fill="none"/>'
          f'<path d="M{w + 6} {cap - 11}H{w + 17}M{w + 11.5} {cap - 16.5}V{cap - 5.5}" stroke="{a}" stroke-width="3.5"/>', (0, 0, w + 17, cap))


def s_arrow_raster(c, k, mono, tc):
    def sh(x, y, t):
        r = 0.9 + 1.4 * t
        return (f'M{x - r:.1f} {y + r:.1f}L{x + r:.1f} {y - r:.1f}'
                f'M{x - r * 0.1:.1f} {y - r:.1f}H{x + r:.1f}V{y + r * 0.1:.1f}')
    d, w, cap, cid, out, a = _pattern_word(c, k, mono, sh, 5)
    c.raw(f'<clipPath id="{cid}"><path d="{d}"/></clipPath><path d="{out}" clip-path="url(#{cid})" stroke="{k[0]}" stroke-width="1.3" fill="none"/>'
          f'<path d="M{w + 5} {cap}L{w + 19} {cap - 14}M{w + 9} {cap - 14}H{w + 19}V{cap - 4}" stroke="{a}" stroke-width="3.5" fill="none"/>', (0, 0, w + 20, cap))


def s_l_arrow(c, k, mono, tc):
    a = k[1] if not mono else k[0]
    wd, ww = build.text_path('Unbounded-Medium', 'legent', 30, 78, 32 + 15, -0.3)
    c.raw(f'<rect x="0" y="0" width="14" height="60" fill="{k[0]}"/><rect x="0" y="46" width="34" height="14" fill="{k[0]}"/>'
          f'<path d="M24 36L48 12" stroke="{a}" stroke-width="10"/><path d="M34 4H58V28Z" fill="{a}"/>'
          f'<path d="{wd}" fill="{k[0]}"/>', (0, 0, 78 + ww, 64))


def s_exchange(c, k, mono, tc):
    a = k[1] if not mono else k[0]
    wd, ww = build.text_path('Unbounded-Medium', 'legent', 30, 78, 30 + 15, -0.3)
    c.raw(f'<rect x="0" y="9" width="42" height="10" fill="{k[0]}"/><path d="M40 0L60 14L40 28Z" fill="{k[0]}"/>'
          f'<rect x="18" y="41" width="42" height="10" fill="{a}"/><path d="M20 32L0 46L20 60Z" fill="{a}"/>'
          f'<path d="{wd}" fill="{k[0]}"/>', (0, 0, 78 + ww, 60))


def s_sign_here(c, k, mono, tc):
    a = k[1] if not mono else k[0]
    cap = 34
    wd, ww = build.text_path('Unbounded-Medium', 'legent', cap, 40, 48, -0.3)
    c.raw(f'<path d="M2 26L22 46M22 26L2 46" stroke="{a}" stroke-width="6" stroke-linecap="round"/>'
          f'<path d="{wd}" fill="{k[0]}"/><rect x="0" y="60" width="{40 + ww + 6}" height="2.5" fill="{k[0]}"/>', (0, 0, 46 + ww, 62.5))


# ---------------------------------------------------------------- kolo 13: hlavní koncept majitele
# LEGENT: L, G a T jsou šipky (1 rozjezd → podnikání, 2 rozvoj / restart ↻, 3 exit / nástupnictví ↑),
# E, E a N jsou tři proužky; G-E-N uprostřed = výměna generací.
def _legent(col, s=10, rnd=False, chev=False, gap=12):
    """col: barvy dílů L, E1, G, E2, N, T + hroty Lh, Gh, Th. Vrací (svg, šířka, spodní okraj)."""
    cap = ' stroke-linecap="round" stroke-linejoin="round"' if rnd else ' stroke-linejoin="miter"'
    hh, hl = (6 + s * 0.75, 7 + s * 0.9) if chev else (4 + s * 0.75, 8 + s * 1.0)
    out, x = [], 0.0

    def line(d, c):
        out.append(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{s}"{cap}/>')

    def head(tip, dx, dy, c):          # hrot: špička tip, směr (dx, dy) jednotkový
        bx, by = tip[0] - dx * hl, tip[1] - dy * hl
        px, py = -dy * hh, dx * hh
        if chev:
            line(f'M{bx + px:.2f} {by + py:.2f}L{tip[0]:.2f} {tip[1]:.2f}L{bx - px:.2f} {by - py:.2f}', c)
        else:
            out.append(f'<path d="M{bx + px:.2f} {by + py:.2f}L{tip[0]:.2f} {tip[1]:.2f}L{bx - px:.2f} {by - py:.2f}Z" fill="{c}"/>')
        return bx, by

    i = s / 2 if rnd else 0               # odsazení konců u zakulacených tahů
    # L → (rozjezd)
    W = 46
    yb = 60 - s / 2
    tip = (W - (s * 0.35 if chev else 0), yb)
    bx, _ = head(tip, 1, 0, col.get('Lh', col['L']))
    line(f'M{s / 2} {i}V{yb}H{(tip[0] if chev else bx + 0.5):.2f}', col['L'])
    x += W + gap
    # E, E – tři proužky
    def stripes(x0, c):
        for y in (s / 2, 30, 60 - s / 2):
            line(f'M{x0 + i} {y}H{x0 + 34 - i}', c)
    stripes(x, col['E1'])
    x += 34 + gap
    # G ↻ (restart): oblouk proti směru hodin, hrot míří vzhůru doprava
    R = 30 - s / 2
    cx, cy = x + 30, 30
    a0, a1 = math.radians(58), math.radians(-14)
    p0 = (cx + R * math.cos(a0), cy - R * math.sin(a0))
    tipg = (cx + R * math.cos(a1), cy - R * math.sin(a1))
    dx, dy = -math.sin(a1), -math.cos(a1)
    ga = col.get('Gh', col['G'])
    if chev:
        head((tipg[0] + dx * 1.5, tipg[1] + dy * 1.5), dx, dy, ga)
        end = tipg
    else:
        # hrot pokračuje za koncem oblouku po tečně
        tipg2 = (tipg[0] + dx * hl, tipg[1] + dy * hl)
        head(tipg2, dx, dy, ga)
        end = tipg
    if not chev:                       # oblouk zajede pod hrot, ať mezi nimi není spára
        a2 = a1 + math.radians(5)
        end = (cx + R * math.cos(a2), cy - R * math.sin(a2))
    line(f'M{p0[0]:.2f} {p0[1]:.2f}A{R} {R} 0 1 0 {end[0]:.2f} {end[1]:.2f}', col['G'])
    x += 60 + gap
    stripes(x, col['E2'])
    x += 34 + gap
    # N – tři proužky (dvě svislé + šikmá)
    g2, dw = s * 0.45, s * 1.3
    Wn = 2 * s + 2 * g2 + dw + 24
    line(f'M{x + s / 2} {i}V{60 - i}', col['N'])
    line(f'M{x + Wn - s / 2} {i}V{60 - i}', col['N'])
    if rnd:
        line(f'M{x + s + g2 + s / 2} {s / 2}L{x + Wn - s - g2 - s / 2} {60 - s / 2}', col['N'])
    else:
        out.append(f'<path d="M{x + s + g2} 0H{x + s + g2 + dw}L{x + Wn - s - g2} 60H{x + Wn - s - g2 - dw}Z" fill="{col["N"]}"/>')
    x += Wn + gap
    # T ↑ (exit / nástupnictví)
    Wt = 38
    tx = x + Wt / 2
    tipt = (tx, s * 0.35 if chev else 0)
    _, by = head(tipt, 0, -1, col.get('Th', col['T']))
    line(f'M{tx} {(tipt[1] if chev else by - 0.5):.2f}V{60 - i}', col['T'])
    x += Wt
    bottom = max(60.0, yb + hh + (s / 2 if chev else 0))
    return ''.join(out), x, bottom


def _cols(base, **kw):
    d = {p: base for p in ('L', 'E1', 'G', 'E2', 'N', 'T')}
    d.update(kw)
    return d


def s_c_base(c, k, mono, tc):
    svg, w, b = _legent(_cols(k[0]))
    c.raw(svg, (0, -1, w, b))


def s_c_line(c, k, mono, tc):
    a = k[1] if not mono else k[0]
    svg, w, b = _legent(_cols(k[0], Lh=a, Gh=a, Th=a), s=6.5, rnd=True, chev=True)
    c.raw(svg, (-3.3, -3.3, w + 3.3, b + 3.3))


def s_c_phases(c, k, mono, tc):
    g = (lambda i: k[0]) if mono else (lambda i: k[i])
    svg, w, b = _legent(_cols(k[0], L=g(1), G=g(2), T=g(3)))
    c.raw(svg, (0, -1, w, b))


def s_c_gen(c, k, mono, tc):
    a = k[1] if not mono else k[0]
    svg, w, b = _legent(_cols(k[0], G=a, E2=a, N=a))
    c.raw(svg, (0, -1, w, b))


def _masked(c, k, mono, fill_svg, s=10, extra_cols=None):
    svg, w, b = _legent(_cols('#fff'), s=s)
    mid = _id('m')
    c.raw(f'<defs><mask id="{mid}" maskUnits="userSpaceOnUse" x="-10" y="-10" width="{w + 20}" height="{b + 20}">{svg}</mask></defs>'
          f'<g mask="url(#{mid})">{fill_svg(w, b)}</g>', (0, -1, w, b))
    return w, b


def s_c_gradient(c, k, mono, tc):
    if mono:
        svg, w, b = _legent(_cols(k[0]))
        c.raw(svg, (0, -1, w, b))
        return
    def fill(w, b):
        gid, defs = _grad(k[0], k[1], 0, 0, w, 0)
        return f'<defs>{defs}</defs><rect x="-10" y="-10" width="{w + 20}" height="{b + 20}" fill="url(#{gid})"/>'
    _masked(c, k, mono, fill)


def s_c_raster(c, k, mono, tc):
    a = k[1] if not mono else k[0]
    # proužky (E, E, N) z teček, šipky (L, G, T) plné
    svg, w, b = _legent(_cols('#fff', L='#000', G='#000', T='#000'))
    arrows, _, _ = _legent(_cols('none', L=a, G=a, T=a))
    arrows = arrows.replace('stroke="none"', 'stroke="none" opacity="0"').replace('fill="none" stroke="none"', 'fill="none" stroke="none"')
    mid = _id('m')
    dots, step, y = '', 3.4, 1.7
    while y < 61:
        xx = 1.7
        while xx < w:
            r = 0.95 + 0.85 * (xx / w)
            dots += f'<circle cx="{xx:.1f}" cy="{y:.1f}" r="{r:.2f}"/>'
            xx += step
        y += step
    c.raw(f'<defs><mask id="{mid}" maskUnits="userSpaceOnUse" x="-10" y="-10" width="{w + 20}" height="{b + 20}">{svg}</mask></defs>'
          f'<g mask="url(#{mid})" fill="{k[0]}">{dots}</g>' + arrows, (0, -1, w, b))


def s_c_reflection(c, k, mono, tc):
    a = k[1] if not mono else k[0]
    svg, w, b = _legent(_cols(k[0]))
    ref, _, _ = _legent(_cols(a))
    gap = 6
    mid, gid = _id('m'), _id('g')
    y0, y1 = 60 + gap, 120 + gap
    c.raw(f'<defs><linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="0" y1="{y0}" x2="0" y2="{y1}">'
          f'<stop offset="0" stop-color="#fff" stop-opacity=".7"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
          f'<mask id="{mid}" maskUnits="userSpaceOnUse" x="-10" y="{y0 - 12}" width="{w + 20}" height="{72}">'
          f'<rect x="-10" y="{y0 - 12}" width="{w + 20}" height="72" fill="url(#{gid})"/></mask></defs>'
          + svg + f'<g mask="url(#{mid})"><g transform="translate(0 {120 + gap}) scale(1 -1)">{ref}</g></g>', (0, -1, w, y1))


def s_c_badge(c, k, mono, tc):
    a = k[1] if not mono else SEP[0]
    S = SEP[0]
    svg, w, b = _legent(_cols(S, Lh=a, Gh=a, Th=a), s=9)
    px, py = 30, 24
    W, H = w + 2 * px, b + 2 * py
    c.raw(f'<rect width="{W}" height="{H}" rx="{H / 2}" fill="{k[0]}"/><g transform="translate({px} {py})">{svg}</g>', (0, 0, W, H))


def s_c_bold(c, k, mono, tc):
    a = k[1] if not mono else k[0]
    svg, w, b = _legent(_cols(k[0], Lh=a, Gh=a, Th=a), s=14, gap=10)
    c.raw(svg, (0, -1, w, b))


# ---------------------------------------------------------------- kolo 14: koncept LEGENT v elegantnějším / modernějším písmu
def _legent2(col, H=60, sv=8, sh=8, wL=44, wE=36, wG=62, wN=54, wT=38, gap=14, hl=14, hh=10,
             head='solid', hw=3, mid=1.0, nv=None, nd=None, ng=None, t0=58, t1=-14):
    """Plné tvary s nastavitelnou tloušťkou svislých (sv) a vodorovných (sh) tahů → kontrast, šířky písmen."""
    nv = sv if nv is None else nv
    nd = sv * 1.25 if nd is None else nd
    ng = max(sv * 0.5, 2.5) if ng is None else ng
    out, x = [], 0.0
    R = lambda x0, y0, w, h, c: out.append(f'<rect x="{x0:.2f}" y="{y0:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{c}"/>')

    def headf(tip, dx, dy, c):
        bx, by = tip[0] - dx * hl, tip[1] - dy * hl
        px, py = -dy * hh, dx * hh
        if head == 'chev':
            out.append(f'<path d="M{bx + px:.2f} {by + py:.2f}L{tip[0]:.2f} {tip[1]:.2f}L{bx - px:.2f} {by - py:.2f}" fill="none" '
                       f'stroke="{c}" stroke-width="{hw}" stroke-linejoin="miter" stroke-miterlimit="10"/>')
        else:
            out.append(f'<path d="M{bx + px:.2f} {by + py:.2f}L{tip[0]:.2f} {tip[1]:.2f}L{bx - px:.2f} {by - py:.2f}Z" fill="{c}"/>')

    chev = head == 'chev'
    # L →
    yc = H - sh / 2
    R(0, 0, sv, H, col['L'])
    end = wL - (hw * 0.9 if chev else hl - 0.4)
    R(0, H - sh, end, sh, col['L'])
    headf((wL, yc), 1, 0, col.get('Lh', col['L']))
    x = wL + gap
    # E, E

    def stripes(x0, c):
        R(x0, 0, wE, sh, c)
        R(x0, H / 2 - sh / 2, wE * mid, sh, c)
        R(x0, H - sh, wE, sh, c)
    stripes(x, col['E1'])
    x += wE + gap
    # G ↻ – výseč elipsy s kontrastem
    rx, ry = wG / 2, H / 2
    irx, iry = rx - sv, ry - sh
    cx, cy = x + rx, H / 2
    a0, a1 = math.radians(t0), math.radians(t1)
    a1e = a1 + (math.radians(5) if not chev else 0)
    po = lambda t: (cx + rx * math.cos(t), cy - ry * math.sin(t))
    pi_ = lambda t: (cx + irx * math.cos(t), cy - iry * math.sin(t))
    o0, o1, i1, i0 = po(a0), po(a1e), pi_(a1e), pi_(a0)
    out.append(f'<path d="M{o0[0]:.2f} {o0[1]:.2f}A{rx} {ry} 0 1 0 {o1[0]:.2f} {o1[1]:.2f}L{i1[0]:.2f} {i1[1]:.2f}'
               f'A{irx} {iry} 0 1 1 {i0[0]:.2f} {i0[1]:.2f}Z" fill="{col["G"]}"/>')
    mrx, mry = rx - sv / 2, ry - sh / 2
    bp = (cx + mrx * math.cos(a1), cy - mry * math.sin(a1))
    dx, dy = -mrx * math.sin(a1), -mry * math.cos(a1)
    n = math.hypot(dx, dy)
    dx, dy = dx / n, dy / n
    if chev:
        headf((bp[0] + dx * hw * 0.4, bp[1] + dy * hw * 0.4), dx, dy, col.get('Gh', col['G']))
    else:
        headf((bp[0] + dx * hl, bp[1] + dy * hl), dx, dy, col.get('Gh', col['G']))
    x += wG + gap
    stripes(x, col['E2'])
    x += wE + gap
    # N – tři proužky
    R(x, 0, nv, H, col['N'])
    R(x + wN - nv, 0, nv, H, col['N'])
    out.append(f'<path d="M{x + nv + ng:.2f} 0H{x + nv + ng + nd:.2f}L{x + wN - nv - ng:.2f} {H}H{x + wN - nv - ng - nd:.2f}Z" fill="{col["N"]}"/>')
    x += wN + gap
    # T ↑
    tx = x + wT / 2
    headf((tx, 0), 0, -1, col.get('Th', col['T']))
    top = hw * 0.9 if chev else hl - 0.4
    R(tx - sv / 2, top, sv, H - top, col['T'])
    x += wT
    bottom = max(H, yc + hh + (hw if chev else 0))
    return ''.join(out), x, bottom


def s_e_hair(c, k, mono, tc):
    a = k[1] if not mono else k[0]
    svg, w, b = _legent2(_cols(k[0], Lh=a, Gh=a, Th=a), sv=3, sh=3, wL=46, wE=40, wG=60, wN=54, wT=36, gap=19,
                         hl=11, hh=8, head='chev', hw=3)
    c.raw(svg, (0, -2, w, b))


def s_e_didone(c, k, mono, tc):
    a = k[1] if not mono else k[0]
    svg, w, b = _legent2(_cols(k[0], Lh=a, Gh=a, Th=a), sv=11, sh=2.6, nv=2.6, nd=13, ng=4, wL=46, wE=34, mid=0.82,
                         wG=58, wN=58, wT=36, gap=13, hl=17, hh=7.5)
    c.raw(svg, (0, 0, w, b))


GEO = dict(sv=6.5, sh=6.5, wL=40, wE=32, mid=0.8, wG=62, wN=54, wT=38, gap=14, hl=13, hh=9)


def s_e_geo(c, k, mono, tc):
    a = k[1] if not mono else k[0]
    svg, w, b = _legent2(_cols(k[0], Lh=a, Gh=a, Th=a), **GEO)
    c.raw(svg, (0, 0, w, b))


def s_e_wide(c, k, mono, tc):
    a = k[1] if not mono else k[0]
    svg, w, b = _legent2(_cols(k[0], Lh=a, Gh=a, Th=a), sv=10, sh=10, wL=58, wE=54, wG=78, wN=72, wT=48, gap=10, hl=16, hh=13)
    c.raw(svg, (0, 0, w, b))


def s_e_narrow(c, k, mono, tc):
    a = k[1] if not mono else k[0]
    svg, w, b = _legent2(_cols(k[0], Lh=a, Gh=a, Th=a), sv=5, sh=5, wL=27, wE=22, mid=0.8, wG=36, wN=36, wT=26, gap=9,
                         hl=10, hh=7, ng=2.5, nd=6)
    c.raw(svg, (0, 0, w, b))


def s_e_italic(c, k, mono, tc):
    a = k[1] if not mono else k[0]
    svg, w, b = _legent2(_cols(k[0], Lh=a, Gh=a, Th=a), **GEO)
    sk = math.tan(math.radians(12)) * 60
    c.raw(f'<g transform="translate({sk:.2f} 0) skewX(-12)">{svg}</g>', (0, 0, w + sk, b))


def s_e_weight(c, k, mono, tc):
    a = k[1] if not mono else k[0]
    dims = dict(wL=44, wE=36, mid=0.85, wG=62, wN=68, wT=38, gap=15)
    thin, w, b = _legent2(_cols('none', L=k[0], E1=k[0], T=k[0], Lh=a, Th=a), sv=3, sh=3, hl=11, hh=8, head='chev', hw=3, **dims)
    thick, _, _ = _legent2(_cols('none', G=k[0], E2=k[0], N=k[0], Gh=a), sv=11, sh=11, hl=15, hh=11, **dims)
    c.raw(thin.replace(' fill="none"/>', ' fill="none" stroke="none"/>') + thick, (0, -2, w, b))


# ---------------------------------------------------------------- kolo 15: tučná geometrická písmena se vestavěnými šipkami (dle inspirace)
def _legent3(col, s=13, rnd=False, Ls='corner', Gs='corner', Ns='stripes', gap=11):
    """Tahy tloušťky s; L ↗ / →, G ↗ (roh) / ↻, N proužky / sponka, T ↑ silným hrotem. Vrací (svg, šířka, horní, spodní okraj)."""
    capj = ' stroke-linecap="round" stroke-linejoin="round"' if rnd else ' stroke-linecap="butt" stroke-linejoin="miter" stroke-miterlimit="10"'
    out, x = [], 0.0
    top, bot = 0.0, 60.0
    i = s / 2 if rnd else 0

    def ln(d, c):
        out.append(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{s}"{capj}/>')

    def chevron(vx, vy, dx, dy, arm, c):   # silný hrot: vrchol (vx, vy), směr (dx, dy)
        pts = []
        for sg in (1, -1):
            ax = -dx * math.cos(math.pi / 4) - sg * dy * math.sin(math.pi / 4)
            ay = -dy * math.cos(math.pi / 4) + sg * dx * math.sin(math.pi / 4)
            pts.append((vx + ax * arm, vy + ay * arm))
        ln(f'M{pts[0][0]:.2f} {pts[0][1]:.2f}L{vx:.2f} {vy:.2f}L{pts[1][0]:.2f} {pts[1][1]:.2f}', c)
        return pts

    tipoff = s / 2 if rnd else s * 0.707
    # ---- L
    if Ls == 'corner':
        W = 60
        fl = W * 0.5
        ln(f'M{s / 2} {i}V{60 - s / 2}', col['L'])
        ln(f'M{i} {60 - s / 2}H{fl}', col['L'])
        dx = (W - 0.7 * s) - (fl - 0.3 * s)
        yc = 60 - 1.2 * s - dx
        a = s * 2.2
        hc = col.get('Lh', col['L'])
        ln(f'M{fl - 0.3 * s:.2f} {60 - s / 2:.2f}L{W - 0.7 * s:.2f} {yc + 0.7 * s:.2f}', col['L'])
        ln(f'M{W - a:.2f} {yc + s / 2:.2f}H{W - i:.2f}M{W - s / 2:.2f} {yc + i:.2f}V{60 - i:.2f}', hc)
    else:
        W = 50
        arm = s * 1.05
        vx = W - tipoff
        ln(f'M{s / 2} {i}V{60 - s / 2}H{vx - s * 0.3:.2f}', col['L'])
        chevron(vx, 60 - s / 2, 1, 0, arm, col.get('Lh', col['L']))
        bot = max(bot, 60 - s / 2 + arm * 0.707 + s / 2)
    x += W + gap
    # ---- E

    def stripes(x0, c, w=36):
        for y in (s / 2, 30, 60 - s / 2):
            ln(f'M{x0 + i} {y}H{x0 + (w * (0.86 if y == 30 else 1)) - i}', c)
        return w
    x += stripes(x, col['E1']) + gap
    # ---- G
    Ro = 30
    Rm = Ro - s / 2
    cx, cy = x + Ro, 30
    P = lambda t: (cx + Rm * math.cos(math.radians(t)), cy - Rm * math.sin(math.radians(t)))
    hc = col.get('Gh', col['G'])
    if Gs == 'corner':
        p0, p1 = P(48), P(-98)
        ln(f'M{p0[0]:.2f} {p0[1]:.2f}A{Rm} {Rm} 0 1 0 {p1[0]:.2f} {p1[1]:.2f}', col['G'])
        ic = (cx + Ro - 0.7 * s, cy + 0.7 * s)
        ln(f'M{p1[0] - 1:.2f} {p1[1] + 1:.2f}L{ic[0]:.2f} {ic[1]:.2f}', col['G'])
        a = Ro * 0.6
        ln(f'M{cx - s * 0.05:.2f} {cy + s / 2:.2f}H{cx + Ro - i:.2f}M{cx + Ro - s / 2:.2f} {cy + i:.2f}V{cy + a:.2f}', hc)
        Wg = 2 * Ro
    else:
        t1 = -8
        p0, p1 = P(56), P(t1)
        ln(f'M{p0[0]:.2f} {p0[1]:.2f}A{Rm} {Rm} 0 1 0 {p1[0]:.2f} {p1[1]:.2f}', col['G'])
        t = math.radians(t1)
        dx, dy = -math.sin(t), -math.cos(t)
        chevron(p1[0] + dx * s * 0.25, p1[1] + dy * s * 0.25, dx, dy, s * 1.3, hc)
        Wg = 2 * Ro + 4
    x += Wg + gap
    x += stripes(x, col['E2']) + gap
    # ---- N
    if Ns == 'clip':
        d = s * 1.8
        r = d / 2
        x1, x2, x3 = x + s / 2, x + s / 2 + d, x + s / 2 + 2 * d
        ln(f'M{x1:.2f} {60 - s / 2:.2f}V{s / 2 + r:.2f}A{r:.2f} {r:.2f} 0 0 1 {x2:.2f} {s / 2 + r:.2f}'
           f'V{60 - s / 2 - r:.2f}A{r:.2f} {r:.2f} 0 0 0 {x3:.2f} {60 - s / 2 - r:.2f}V{s / 2:.2f}', col['N'])
        Wn = s + 2 * d
    else:
        g2, dw = s * 0.4, s * 1.3
        Wn = 2 * s + 2 * g2 + dw + 22
        ln(f'M{x + s / 2} {i}V{60 - i}M{x + Wn - s / 2} {i}V{60 - i}', col['N'])
        if rnd:
            ln(f'M{x + s + g2 + s / 2:.2f} {s / 2}L{x + Wn - s - g2 - s / 2:.2f} {60 - s / 2}', col['N'])
        else:
            out.append(f'<path d="M{x + s + g2:.2f} 0H{x + s + g2 + dw:.2f}L{x + Wn - s - g2:.2f} 60H{x + Wn - s - g2 - dw:.2f}Z" fill="{col["N"]}"/>')
    x += Wn + gap
    # ---- T ↑
    arm = s * 1.25
    Wt = 2 * (arm * 0.707 + s * 0.36)
    tx = x + Wt / 2
    ln(f'M{tx:.2f} {tipoff + s * 0.4:.2f}V{60 - i}', col['T'])
    chevron(tx, tipoff, 0, -1, arm, col.get('Th', col['T']))
    x += Wt
    return ''.join(out), x, top, bot


def s_f_corner(c, k, mono, tc):
    svg, w, t, b = _legent3(_cols(k[0]))
    c.raw(svg, (0, t, w, b))


def s_f_corner_acc(c, k, mono, tc):
    a = k[1] if not mono else k[0]
    svg, w, t, b = _legent3(_cols(k[0], L=a, G=a, T=a))
    c.raw(svg, (0, t, w, b))


def s_f_round(c, k, mono, tc):
    a = k[1] if not mono else k[0]
    svg, w, t, b = _legent3(_cols(k[0], Lh=a, Gh=a, Th=a), s=12, rnd=True, Ls='chev', Gs='chev', Ns='clip', gap=12)
    c.raw(svg, (0, t, w, b))


def s_f_round_corner(c, k, mono, tc):
    a = k[1] if not mono else k[0]
    svg, w, t, b = _legent3(_cols(k[0], L=a, G=a, T=a), s=12, rnd=True, Ns='clip', gap=12)
    c.raw(svg, (0, t, w, b))


def s_f_twotone(c, k, mono, tc):
    a = k[1] if not mono else k[0]
    svg, w, t, b = _legent3(_cols(k[0], Lh=a, Gh=a, Th=a))
    c.raw(svg, (0, t, w, b))


def s_f_shadow(c, k, mono, tc):
    S = SEP[0]
    if mono:
        svg, w, t, b = _legent3(_cols(S))
        pad = 22
        c.raw(f'<rect width="{w + 2 * pad}" height="{b - t + 2 * pad}" rx="16" fill="{k[0]}"/><g transform="translate({pad} {pad - t})">{svg}</g>',
              (0, 0, w + 2 * pad, b - t + 2 * pad))
        return
    svg, w, t, b = _legent3(_cols(k[2]))
    top_, _, _, _ = _legent3(_cols('#FFFFFF' if S == '#FFFFFF' else S))
    pad = 22
    W, H = w + 2 * pad, b - t + 2 * pad
    cid = _id('c')
    sh = ''.join(f'<g transform="translate({pad + j * 0.9:.1f} {pad - t + j * 0.9:.1f})">{svg}</g>' for j in range(26, 0, -1))
    c.raw(f'<clipPath id="{cid}"><rect width="{W}" height="{H}" rx="16"/></clipPath>'
          f'<rect width="{W}" height="{H}" rx="16" fill="{k[1]}"/><g clip-path="url(#{cid})">{sh}</g>'
          f'<g transform="translate({pad} {pad - t})">{top_}</g>', (0, 0, W, H))


def s_f_icon(c, k, mono, tc):
    a = k[1] if not mono else k[0]
    S = SEP[0]
    # ikona: samotné L ↗ v dlaždici (stejný tvar jako v názvu)
    s_ = 13
    W = 60
    fl = W * 0.5
    dx = (W - 0.7 * s_) - (fl - 0.3 * s_)
    yc = 60 - 1.2 * s_ - dx
    A = s_ * 2.2
    L = (f'<path d="M{s_ / 2} 0V{60 - s_ / 2}M0 {60 - s_ / 2}H{fl}M{fl - 0.3 * s_:.2f} {60 - s_ / 2:.2f}L{W - 0.7 * s_:.2f} {yc + 0.7 * s_:.2f}'
         f'M{W - A:.2f} {yc + s_ / 2:.2f}H{W}M{W - s_ / 2:.2f} {yc:.2f}V60" fill="none" stroke="{S}" stroke-width="{s_}" stroke-miterlimit="10"/>')
    tile = f'<rect width="88" height="88" rx="20" fill="{a}"/><g transform="translate(14 14)">{L}</g>'
    svg, w, t, b = _legent3(_cols(k[0]), s=11)
    sc = 0.62
    c.raw(tile + f'<g transform="translate(108 {44 - 30 * sc:.2f}) scale({sc})">{svg}</g>', (0, 0, 108 + w * sc, 88))


# ---------------------------------------------------------------- kolo 16: finální návrhy – zlatý střed návrhů majitele v1–v10
# Změřeno na v1–v10 (medián, v poměru k výšce písmen H): tah 0,205 H; šířky L 1,02 · E 0,91 · G 1,08 · N 0,99 · T 0,92;
# mezera 0,27 H; hrot L přesahuje pod účaří 0,2 H; hlava šipky T 0,53 H. Většina: kolmé písmo, otevřené silné hroty,
# E ze tří rovných proužků, N ze tří proužků s šikmými spárami, G s hrotem ↗ v rohu.
GOLD = dict(WL=1.02, WE=0.91, WG=1.08, WN=0.99, WT=0.92, gap=0.27)


def _arrow_poly(tip, rot, hs, s, th):
    """Silný hrot (šipka) jako mnohoúhelník: špička tip, otočení rot (0 = vzhůru, 90 = doprava), polovina rozpětí hs,
    tloušťka s, úhel ramen th. Konce ramen jsou seříznuté rovnoběžně se směrem šipky."""
    t = math.radians(th)
    a, v = hs * math.tan(t), s / math.cos(t)
    pts = [(0, 0), (hs, a), (hs, a + v), (0, v), (-hs, a + v), (-hs, a)]
    r = math.radians(rot)
    out = []
    for x, y in pts:
        out.append((tip[0] + x * math.cos(r) - y * math.sin(r), tip[1] + x * math.sin(r) + y * math.cos(r)))
    return out, v


def _poly(pts, c):
    return f'<path d="M{"L".join(f"{x:.2f} {y:.2f}" for x, y in pts)}Z" fill="{c}"/>'


def _rpoly(pts, radii, c):
    """Mnohoúhelník se zaoblenými rohy: radii = poloměr pro každý vrchol (0 = ostrý roh)."""
    n = len(pts)
    segs = []
    for i in range(n):
        A, V, B = pts[i - 1], pts[i], pts[(i + 1) % n]
        la, lb = math.dist(A, V), math.dist(B, V)
        u1 = ((A[0] - V[0]) / la, (A[1] - V[1]) / la)
        u2 = ((B[0] - V[0]) / lb, (B[1] - V[1]) / lb)
        th = math.acos(max(-1.0, min(1.0, u1[0] * u2[0] + u1[1] * u2[1])))
        r = radii[i]
        t = r / math.tan(th / 2) if r > 0 else 0
        tmax = 0.5 * min(la, lb)
        if t > tmax:
            t, r = tmax, tmax * math.tan(th / 2)
        p1 = (V[0] + u1[0] * t, V[1] + u1[1] * t)
        p2 = (V[0] + u2[0] * t, V[1] + u2[1] * t)
        cross = (V[0] - A[0]) * (B[1] - V[1]) - (V[1] - A[1]) * (B[0] - V[0])
        segs.append((p1, p2, r, 1 if cross > 0 else 0))
    d = f'M{segs[-1][1][0]:.2f} {segs[-1][1][1]:.2f}'
    for p1, p2, r, sw in segs:
        d += f'L{p1[0]:.2f} {p1[1]:.2f}'
        if r > 0:
            d += f'A{r:.2f} {r:.2f} 0 0 {sw} {p2[0]:.2f} {p2[1]:.2f}'
    return f'<path d="{d}Z" fill="{c}"/>'


def _legent4(col, s=0.205, H=60.0, rA=False, rS=False, mid=0.95, soft=None):
    """Finální konstrukce LEGENT podle zlatého středu v1–v10. s = tah v poměru k H.
    rA = šipky L, G, T s oblými konci, rS = proužky E, E, N s oblými konci (jinak ostré hrany).
    soft = mírně zaoblené rohy písmen E, E, N (poměry k tahu s): {'E': (lh, ph, pd, ld), 'N': (tupý, ostrý)};
    u E jsou levý horní a pravý dolní roh oblejší („vlna“, tok textu doprava)."""
    s *= H
    W = {k: v * H for k, v in GOLD.items()}
    gap = W['gap']
    th = 32.5                      # úhel ramen hrotu → hlava T ≈ 0,53 H
    out, x = [], 0.0
    marks = []                     # (index v out, x) na začátku každého písmene – pro ikonu z jednoho písmene
    capj = ' stroke-linecap="round" stroke-linejoin="round"'

    def ln(d, c):
        out.append(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{s:.2f}"{capj}/>')

    def rect(x0, y0, w, h, c):
        out.append(f'<rect x="{x0:.2f}" y="{y0:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{c}"/>')

    marks.append((len(out), x))
    # ---- L → (rozjezd)
    hsL = 0.2 * H + s / 2                       # přesah pod účaří 0,2 H
    tipL = (W['WL'], H - s / 2)
    if rA:
        vx = W['WL'] - s / 2
        ln(f'M{s / 2:.2f} {s / 2:.2f}V{H - s / 2:.2f}H{vx:.2f}', col['L'])
        la = (hsL - s / 2) * 1.414
        ln(f'M{vx - la * 0.707:.2f} {H - s / 2 - la * 0.707:.2f}L{vx:.2f} {H - s / 2:.2f}L{vx - la * 0.707:.2f} {H - s / 2 + la * 0.707:.2f}', col.get('Lh', col['L']))
    else:
        pts, v = _arrow_poly(tipL, 90, hsL, s, th)
        rect(0, 0, s, H, col['L'])
        rect(0, H - s, W['WL'] - v + 0.6, s, col['L'])
        out.append(_poly(pts, col.get('Lh', col['L'])))
    x = W['WL'] + gap

    marks.append((len(out), x))
    # ---- E (tři proužky)
    def stripes(x0, c):
        ys = (0, H / 2 - s / 2, H - s)
        for k, y in enumerate(ys):
            w = W['WE'] * (mid if k == 1 else 1)
            if rS:
                ln(f'M{x0 + s / 2:.2f} {y + s / 2:.2f}H{x0 + w - s / 2:.2f}', c)
            elif soft:
                out.append(_rpoly([(x0, y), (x0 + w, y), (x0 + w, y + s), (x0, y + s)], [k_ * s for k_ in soft['E']], c))
            else:
                rect(x0, y, w, s, c)
    stripes(x, col['E1'])
    x += W['WE'] + gap

    marks.append((len(out), x))
    # ---- G ↻ s hrotem ↗ v rohu (rozvoj / restart)
    # Tělo G je jeden souvislý kruhový oblouk až do rohu hrotu (jako ve v5); rovná jsou jen
    # dvě stejně dlouhá kolmá ramena hrotu – vodorovné míří do středu G, svislé končí na účaří.
    ov = 0.012 * H                               # optický přesah kulatého tvaru
    Ro = H / 2 + ov
    Rm = Ro - s / 2
    cx, cy = x + Ro, H / 2
    xr = x + W['WG']                             # vnější roh hrotu
    yb = cy - s * 0.08                           # horní hrana vodorovného ramene
    a = H - yb                                   # délka obou ramen
    P = lambda t: (cx + Rm * math.cos(math.radians(t)), cy - Rm * math.sin(math.radians(t)))
    gc = col['G']
    hc = col.get('Gh', gc)
    te = math.degrees(math.asin((cy - yb - s / 2) / Rm))   # konec oblouku leží na ose vodorovného ramene
    if rA:
        p0, p1 = P(40), P(te)
        ln(f'M{p0[0]:.2f} {p0[1]:.2f}A{Rm:.2f} {Rm:.2f} 0 1 0 {p1[0]:.2f} {p1[1]:.2f}', gc)
        ln(f'M{xr - a + s / 2:.2f} {yb + s / 2:.2f}H{xr - s / 2:.2f}V{yb + a - s / 2:.2f}', hc)
    else:
        p0, p1 = P(40), P(te)
        out.append(f'<path d="M{p0[0]:.2f} {p0[1]:.2f}A{Rm:.2f} {Rm:.2f} 0 1 0 {p1[0]:.2f} {p1[1]:.2f}" '
                   f'fill="none" stroke="{gc}" stroke-width="{s:.2f}"/>')
        rect(xr - a, yb, a, s, hc)
        rect(xr - s, yb, s, a, hc)
    x += W['WG'] + gap
    marks.append((len(out), x))
    stripes(x, col['E2'])
    x += W['WE'] + gap

    marks.append((len(out), x))
    # ---- N (tři proužky se šikmými spárami)
    WN, g = W['WN'], 0.06 * H
    if rS:
        m = (H - s) / (WN - s)
        dv = (s + g) * math.sqrt(1 + m * m)
        ln(f'M{x + s / 2:.2f} {s / 2:.2f}L{x + WN - s / 2:.2f} {H - s / 2:.2f}', col['N'])
        ln(f'M{x + s / 2:.2f} {s / 2 + dv:.2f}V{H - s / 2:.2f}', col['N'])
        ln(f'M{x + WN - s / 2:.2f} {s / 2:.2f}V{H - s / 2 - dv:.2f}', col['N'])
    else:
        dw = s * 1.25
        for _ in range(6):                       # šířka šikmého proužku tak, aby kolmá tloušťka = s
            m = H / (WN - dw)
            dw = s * math.sqrt(1 + m * m) / m
        c = g * math.sqrt(1 + m * m)
        pieces = [[(x, 0), (x + dw, 0), (x + WN, H), (x + WN - dw, H)],
                  [(x, c), (x + s, m * s + c), (x + s, H), (x, H)],
                  [(x + WN - s, 0), (x + WN, 0), (x + WN, H - c), (x + WN - s, m * (WN - s - dw) - c)]]
        if soft and soft.get('clip'):
            # šikmý tah z rohu do rohu oříznutý svislými hranami N → krajní lichoběžníky lícují se svislými tahy
            m = H / WN
            kk = math.sqrt(1 + m * m)
            hv, gv = s / 2 * kk, g * kk
            sm, ob, ac, bg_ = (v * s for v in soft['Nc'])
            out.append(_rpoly([(x, 0), (x + hv / m, 0), (x + WN, H - hv), (x + WN, H), (x + WN - hv / m, H), (x, hv)],
                              [bg_, ob, ob, bg_, ob, ob], col['N']))
            out.append(_rpoly([(x, hv + gv), (x + s, m * s + hv + gv), (x + s, H), (x, H)], [ac, ob, sm, sm], col['N']))
            out.append(_rpoly([(x + WN - s, 0), (x + WN, 0), (x + WN, H - hv - gv), (x + WN - s, m * (WN - s) - hv - gv)],
                              [sm, sm, ac, ob], col['N']))
            pieces = []
        for pc in pieces:
            if soft:
                rad = []
                for i in range(4):          # ostré úhly (< 90°) = horní/dolní hrany lichoběžníků
                    A, V, B = pc[i - 1], pc[i], pc[(i + 1) % 4]
                    dot = (A[0] - V[0]) * (B[0] - V[0]) + (A[1] - V[1]) * (B[1] - V[1])
                    rad.append(s * (soft['N'][1] if dot > 1e-6 else soft['N'][0]))
                out.append(_rpoly(pc, rad, col['N']))
            else:
                out.append(_poly(pc, col['N']))
    x += WN + gap

    marks.append((len(out), x))
    # ---- T ↑ (exit / nástupnictví)
    WT = W['WT']
    tx = x + WT / 2
    if rA:
        ln(f'M{tx:.2f} {s / 2:.2f}V{H - s / 2:.2f}', col['T'])
        la = (WT / 2 - s / 2) * 1.414
        ln(f'M{tx - la * 0.707:.2f} {s / 2 + la * 0.707:.2f}L{tx:.2f} {s / 2:.2f}L{tx + la * 0.707:.2f} {s / 2 + la * 0.707:.2f}', col.get('Th', col['T']))
    else:
        pts, v = _arrow_poly((tx, -ov), 0, WT / 2, s, th)
        rect(tx - s / 2, v - ov - 0.6, s, H - v + ov + 0.6, col['T'])
        out.append(_poly(pts, col.get('Th', col['T'])))
    x += WT
    marks.append((len(out), x))
    _legent4.parts, _legent4.marks = out, marks
    return ''.join(out), x, -ov, H - s / 2 + hsL


def _fin(rA=False, rS=False, sw=0.205):
    def f(c, k, mono, tc):
        svg, w, t, b = _legent4(_cols(k[0]), s=sw, rA=rA, rS=rS)
        c.raw(svg, (0, t - 0.5, w, b + 0.5))
    return f


s_g_main = _fin()
s_g_soft_arrows = _fin(rA=True)
s_g_soft_letters = _fin(rS=True)
s_g_light = _fin(rA=True, sw=0.12)
s_g_bold = _fin(rS=True, sw=0.25)


def _soft(E, N):
    def f(c, k, mono, tc):
        svg, w, t, b = _legent4(_cols(k[0]), soft={'E': E, 'N': N})
        c.raw(svg, (0, t - 0.5, w, b + 0.5))
    return f


s_h_wave = _soft(E=(0.42, 0.12, 0.42, 0.12), N=(0.16, 0.34))      # výraznější vlna
s_h_calm = _soft(E=(0.30, 0.18, 0.30, 0.18), N=(0.18, 0.26))      # klidnější, rovnoměrnější
# finální podoba: E ze 118 Vlna; N = šikmý tah z rohu do rohu oříznutý svislými hranami,
# Nc = (malé rohy, tupé rohy 135°, ostré hroty 45°, levý horní a pravý dolní roh šikmého tahu jako vlna v E)
FINAL_SOFT = {'E': (0.42, 0.12, 0.42, 0.12), 'N': (0.16, 0.34), 'clip': True, 'Nc': (0.12, 0.20, 0.34, 0.42)}


def s_final(c, k, mono, tc):
    svg, w, t, b = _legent4(_cols(k[0]), soft=FINAL_SOFT)
    c.raw(svg, (0, t - 0.5, w, b + 0.5))


def s_g_colored(c, k, mono, tc):
    a = k[1] if not mono else k[0]
    svg, w, t, b = _legent4(_cols(k[0], L=a, G=a, T=a, Lh=a, Gh=a, Th=a), soft=FINAL_SOFT)
    c.raw(svg, (0, t - 0.5, w, b + 0.5))


LOGOS = [
    ('01-cisty', 'Čistý', 'Jen název v moderním bezpatkovém písmu. Nic navíc – funguje všude, nestárne.', '#151515', '#151515', n1, None),
    ('02-kapitalky', 'Kapitálky', 'Klasické verzálky s jemnou linkou. Klidné, důvěryhodné, jako advokátní kancelář.', '#1D2B45', '#9C7F4F', n2, None),
    ('03-monogram', 'Monogram LE', 'L a E sdílejí jednu patu – dvě písmena, jeden základ. Monogram funguje i samostatně jako ikona.', '#123F3A', '#123F3A', n3, lambda c, i: mono_le(c, i)),
    ('04-tecka', 'Tečka', '„Legacy.“ – s tečkou na konci jako tečka za dobře uzavřeným obchodem. Jediný barevný bod.', '#141414', '#C2461C', n4, None),
    ('05-blok', 'Blok', 'Název vyražený do pevného bloku jako značka na cihle nebo razítko. Jednoduché, silné, čitelné i z dálky.', '#1A1A1A', '#1A1A1A', n5, None),
    ('06-poloviny', 'Dvě poloviny', 'Kruh ze dvou polovin: ta, kterou majitel vybudoval, a ta, kterou převezme nástupce.', '#12355B', '#12355B', n6, lambda c, i: halves(c, i)),
    ('07-kurziva', 'Kurzíva', 'Elegantní patková kurzíva, osobní jako podpis majitele.', '#2B1D16', '#2B1D16', n7, None),
    ('08-pecet', 'Pečeť', 'Kulatá pečeť s iniciálou: tradice, závazek, podpis pod smlouvou.', '#1E3328', '#1E3328', n8, lambda c, i: seal(c, i)),
    # kolo 3 (12. 12.) – jiné styly, stále jen logo
    ('09-mala-pismena', 'Malá písmena', 'Celý název malými písmeny v geometrickém písmu. Přátelské, nenucené, moderní.', '#1F3A33', '#1F3A33', n9, None),
    ('10-siroke', 'Široké verzálky', 'Rozšířené tučné verzálky. Stabilní a sebevědomé, jako značka stavební nebo průmyslové firmy.', '#111111', '#111111', n10, None),
    ('11-uzke', 'Úzké', 'Úzké vysoké písmo na jednom řádku, tučné a tenké. Úsporné, výrazné na webu i na fasádě.', '#0E2A47', '#0E2A47', n11, None),
    ('12-redakcni', 'Redakční patkové', 'Současné patkové písmo s kurzívou, jak ho používají kvalitní časopisy. Kultivované, ne staromódní.', '#1A1A1A', '#1A1A1A', n12, None),
    ('13-slab', 'Pevné patky', 'Písmo s hranatými patkami – poctivé, řemeslné, „inženýrské“. S krátkou barevnou linkou.', '#2E2A26', '#B5562B', n13, None),
    ('14-podpis', 'Podpis', 'Název napsaný jako vlastnoruční podpis. Osobní – za firmou stojí konkrétní lidé.', '#1B2A41', '#1B2A41', n14, None),
    ('15-zaoblene', 'Zaoblené', 'Měkké zaoblené písmo na dva řádky. Lidské a přístupné, bez korporátního chladu.', '#1F4F52', '#1F4F52', n15, None),
    ('16-cesta', 'Cesta', 'Písmeno L nakreslené jednou linkou, která zahne a dojde k cíli (bod). Cesta k prodeji firmy.', '#141414', '#C2461C', n16, lambda c, i: path_l(c, i, i)),
]
# kolo 4 (12. 12.) – obrazové, graficky výrazné symboly; název písmem z 01
LOGOS4 = [
    ('17-strom', 'Strom s kořeny', 'Koruna nad zemí, kořeny pod ní: co majitel vybudoval, i to, na čem firma stojí a co přetrvá.', ('#1E4D3A', '#B07A3B'), s_tree),
    ('18-klic', 'Klíč', 'Předání klíčů – nejsrozumitelnější obraz prodeje firmy nebo předání nástupci.', ('#1B2F4B', '#E0A030'), s_key),
    ('19-pochoden', 'Pochodeň', '„Předat pochodeň“: firma pokračuje dál, jen ji nese někdo další.', ('#1C2230', '#E4572E', '#F4B840'), s_torch),
    ('20-vrchol', 'Vrchol', 'Hora s vlajkou na vrcholu: prodej firmy jako vrchol celé podnikatelské cesty.', ('#16324F', '#E4572E', '#8FA9BF'), s_peak),
    ('21-kompas', 'Kompas', 'Směr a orientace v nejdůležitějším rozhodnutí majitele. Sever zvýrazněný barvou.', ('#13293D', '#D9822B'), s_compass),
    ('22-most', 'Most', 'Most mezi majitelem a kupcem nebo nástupcem. Spojuje dva břehy, ani jeden nemusí ustoupit.', ('#0F3B57', '#3FA7C9'), s_bridge),
    ('23-kostky', 'Kostky', 'Písmeno L poskládané z kostek ve 3D – firma postavená kus po kusu, pevná a přehledná.', ('#13293D', '#2F6690', '#9CC3E4'), s_cubes),
    ('24-krajina', 'Krajina', 'Slunce nad krajinou v barevné dlaždici: nový začátek pro majitele i pro firmu.', ('#13324B', '#F2B33D', '#3D7A63', '#6FAE84'), s_landscape),
    # kolo 5 (12. 12.) – každý symbol vystihuje konkrétní část toho, co Legacy Enterprises dělá
    ('25-klic-l', 'Klíč ve tvaru L', 'Předání firmy + jméno značky v jednom: klíč, jehož dřík a zuby tvoří písmeno L. Firma připravená tak, aby se dala předat jako klíče.', ('#14304F', '#E0A030'), s_keyl),
    ('26-odkaz', 'Odkaz', 'Legacy česky znamená odkaz – a odkaz je i článek řetězu. Dva propojené články: majitel a kupec nebo nástupce, jeden řetěz, nic se nepřetrhne.', ('#1B2F4B', '#C9953C'), s_link),
    ('27-rust', 'Růst k prodeji', 'Tři sloupce přípravy a čtvrtý jako šipka vzhůru: během 18–36 měsíců firma získá na hodnotě a pak se prodá za cenu, kterou si zaslouží.', ('#16324F', '#2E9E6A'), s_growth),
    ('28-cas', 'Včas', 'Přesýpací hodiny: příprava na prodej se dělá 18–36 měsíců dopředu. Hodnota se přesypává do firmy, dokud je na to čas.', ('#1C2B3A', '#D9822B'), s_hourglass),
    ('29-exit', 'Exit', 'Čtverec je firma, šipka je majitel, který z ní odchází připravenou cestou. Firma zůstává stát – to je celý smysl přípravy.', ('#111827', '#E4572E'), s_exit),
    ('30-podpis', 'Podpis', 'Hrot pera a tah podpisu: okamžik, kdy se podepisuje smlouva o prodeji – a zároveň „odkaz“, který majitel píše celý život.', ('#1D2A3A', '#B8893B'), s_nib),
    ('31-pokracovani', 'Pokračování', 'Plné L a jeho obrys o krok dál: stejná firma, stejný základ, v dalších rukou. Odkaz, který pokračuje i bez zakladatele.', ('#12355B', '#E0A030'), s_echo),
    ('32-skutecna-hodnota', 'Skutečná hodnota', 'Lupa nad rostoucími sloupci: „Vaše firma stojí víc, než si myslíte. Ukážeme vám, o kolik.“ – první věc, kterou Legacy pro majitele dělá.', ('#13293D', '#2E9E6A'), s_lens),
    # kolo 6 (12. 12.) – myšlenky 26 Odkaz a 28 Včas v jiném, moderním provedení + nové moderní směry
    ('33-odkaz-prekryv', 'Odkaz · překryv', 'Myšlenka 26 moderně: dva články se nepřekrývají „pod a nad“, ale prolínají – v místě spojení vzniká třetí barva. Spojení dvou generací vytváří něco nového.', ('#3730A3', '#14B8A6', '#0F172A'), s_link_overlap),
    ('34-odkaz-odznak', 'Odkaz · odznak', 'Myšlenka 26 jako kulatý odznak: propojené články vyřezané do plné plochy. Funguje skvěle jako ikona a razítko.', ('#0F2E4C', '#E0A030'), s_link_badge),
    ('35-odkaz-nekonecno', 'Odkaz · nekonečno', 'Myšlenka 26 jako jedna nepřerušená stuha s barevným přechodem: odkaz, který nekončí, jen přechází z jedné barvy do druhé – od majitele k nástupci.', ('#4338CA', '#06B6D4'), s_infinity),
    ('36-odkaz-dve-l', 'Odkaz · dvě L', 'Myšlenka 26 z písmen: dvě L do sebe zaklesnutá jako články řetězu. Dvě generace, jedno jméno, nerozpojitelné.', ('#111827', '#F97316'), s_l_link),
    ('37-vcas-trojuhelniky', 'Včas · geometrie', 'Myšlenka 28 zjednodušená na dva trojúhelníky: horní prázdný s posledním zrnkem, dolní plný. Čas přípravy se proměnil v hodnotu.', ('#1E293B', '#F59E0B'), s_hg_triangles),
    ('38-vcas-dlazdice', 'Včas · dlaždice', 'Myšlenka 28 jako moderní dlaždice aplikace: přesýpací hodiny vyřezané do plochy, zbývající a nasypaný čas barevně.', ('#7C2D12', '#FDBA74'), s_hg_badge),
    ('39-vcas-misky', 'Včas · dvě misky', 'Myšlenka 28 abstraktně: dvě misky a padající zrnko. Horní (čas) se vyprazdňuje, dolní (hodnota firmy) se plní.', ('#1E1B4B', '#7C3AED', '#22D3EE'), s_hg_bowls),
    ('40-odkaz-v-case', 'Odkaz v čase', 'Spojení obou myšlenek: přesýpací hodiny, jejichž baňky jsou dva propojené články řetězu. Předání, které se připravuje včas.', ('#0F2E4C', '#0EA5A4', '#E0A030', '#0A1B2C'), s_hg_links),
    ('41-stuha', 'Stuha', 'Nový moderní směr: písmeno L jako přeložená stuha – jeden pruh, který na rohu změní směr. Firma pokračuje, jen jiným směrem.', ('#1D4ED8', '#60A5FA', '#1E3A8A'), s_ribbon),
    ('42-prunik', 'Průnik', 'Nový moderní směr: dva kruhy – majitel a nástupce nebo kupec. Jejich průnik je to, co se předává: firma, hodnota, odkaz.', ('#0F766E', '#F59E0B', '#134E4A'), s_venn),
]
def round_of(num):
    n = int(num)
    return 2 if n <= 8 else 3 if n <= 16 else 4 if n <= 24 else 5 if n <= 32 else 6 if n <= 42 else 7 if n <= 50 else 8 if n <= 58 else 9 if n <= 65 else 10 if n <= 73 else 11 if n <= 81 else 12 if n <= 89 else 13 if n <= 98 else 14 if n <= 105 else 15 if n <= 112 else 16 if n <= 117 else 17 if n <= 119 else 18


LOGOS7 = [
    ('43-konstrukce', 'Konstrukce', 'Písmena „legent“ ručně postavená z kruhů a pruhů – nikde jinde k mání, žádné běžné písmo. Čistý jako 01, ale vlastní.', ('#111111', '#E4572E'), s_constructed),
    ('44-retez', 'Řetěz v názvu', 'Myšlenka Odkaz přímo v písmenech: e–g–e jsou tři kruhy, které na sebe navazují jako články řetězu; prostřední je barevný.', ('#14213D', '#E0A030'), s_chain_word),
    ('45-bloky', 'Bloky', 'Písmena poskládaná z barevných geometrických bloků (inspirace Bauhausem). Firma postavená z poctivých dílů.', ('#16324F', '#E4572E', '#16324F', '#F2B33D'), s_bauhaus),
    ('46-posun', 'Posun', 'Spodní polovina názvu je posunutá dál a v jiné barvě: firma se pohne o krok dál, k novému majiteli.', ('#111827', '#2563EB'), s_shift),
    ('47-ctverec', 'Čtverec LEG / ENT', 'Název rozdělený do čtverce: LEG–ENT nahoře a dole jako značka na krabici nebo razítko. Funguje i jako ikona.', ('#0F2E4C', '#F2B33D'), s_block),
    ('48-obrys', 'Obrys a stín', 'Obrysová písmena s plným barevným stínem – výrazné, hravé a sebevědomé, dobře vypadá velké.', ('#111111', '#F97316'), s_outline),
    ('49-prechod', 'Přechod', 'Malá písmena s barevným přechodem a tečkou: moderní a digitální, blízko světu Legent AI.', ('#4338CA', '#06B6D4', '#F97316'), s_gradient),
    ('50-prepinac', 'Přepínač', 'Název v přepínači, který je zapnutý: firma „přepnutá“ do stavu připravená k prodeji.', ('#0F172A', '#22C55E'), s_switch),
]
LOGOS8 = [
    ('51-linka', 'Linka', 'Konstrukce z 43 jednou tenkou linkou se zakulacenými konci: lehčí, elegantnější, dobře vypadá velká i na skle nebo kovu.', ('#111111', '#E4572E'), s_monoline),
    ('52-konstrukce-prechod', 'Konstrukce v přechodu', 'Spojení 43 a 49: vlastní konstruovaná písmena s barevným přechodem. Pevný základ, moderní provedení.', ('#4338CA', '#06B6D4', '#F97316'), s_constructed_grad),
    ('53-schody', 'Schody', 'Rozvinutí 46: název ve třech pruzích, každý o krok dál. Příprava firmy krok za krokem až k předání.', ('#0F172A', '#2563EB', '#38BDF8'), s_steps),
    ('54-dlouhy-stin', 'Dlouhý stín', 'Rozvinutí 48: plná písmena s dlouhým stínem do hloubky – firma, za kterou je vidět kus odvedené práce.', ('#111111', '#FDBA74'), s_long_shadow),
    ('55-pripraveno', 'Připraveno', 'Rozvinutí 50: pod názvem ukazatel postupu. Firma se krok za krokem dostává do stavu „připravená k prodeji“.', ('#0F172A', '#22C55E', '#E2E8F0'), s_progress),
    ('56-kurzor', 'Kurzor', 'Název s blikajícím kurzorem jako v terminálu: příběh firmy pokračuje, další řádek napíše nástupce. Blízko světu Legent AI.', ('#111827', '#22C55E'), s_cursor),
    ('57-predani', 'Předání', 'Rozvinutí 46: název rozdělený šikmým řezem na dvě barvy – část, kterou vybudoval majitel, a část, kterou převezme nástupce.', ('#14213D', '#F97316'), s_handover),
    ('58-aplikace', 'Ikona aplikace', 'Rozvinutí 49: barevná dlaždice s písmenem L jako ikona aplikace a vedle název. Hotová ikona pro web, telefon i sociální sítě.', ('#4338CA', '#06B6D4', '#F97316', '#111111'), s_app),
]
LOGOS9 = [
    ('59-t-i-d', 'Legent i legend', 'Poslední písmeno je zároveň t i d: tmavé t a barevné bříško, které z něj dělá d. Jedno slovo, dvě čtení – Legent, který dělá z firem legendy.', ('#111111', '#E4572E'), s_t_and_d),
    ('60-korektura', 'Korektura', 'Jako korektorská oprava: „legend“ s přeškrtnutým d a nad ním dopsané t. Hravé, zapamatovatelné, vysvětlí původ názvu.', ('#111827', '#E4572E', '#9CA3AF'), s_correction),
    ('61-hvezda', 'Hvězda', 'Legenda = hvězda. Místo tečky za názvem hvězda: firma, která svítí i po odchodu zakladatele.', ('#111827', '#F59E0B'), s_star),
    ('62-d-za-t', 'D za T', 'Verzálky LEGENT, za posledním T vykukuje barevné D. Na první pohled Legent, na druhý legend.', ('#0F172A', '#F97316'), s_d_behind_t),
    ('63-vavrin', 'Vavřín', 'Vavřínový věnec – symbol legend a vítězů – kolem písmene L. Prodej firmy jako vítězství celé podnikatelské dráhy.', ('#14213D', '#C9953C'), s_laurel),
    ('64-odraz', 'Odraz', 'Nahoře LEGENT, v odrazu pod ním LEGEND: to, co z firmy zůstane, až ji zakladatel předá.', ('#0F172A', '#2563EB'), s_reflection),
    ('65-heslo', 'S heslem', 'Konstruovaná písmena z 43 s heslem „Z firmy legenda“: hříčka legent/legend řečená naplno.', ('#111111', '#E4572E'), s_tagline),
]
LOGOS10 = [
    ('66-rust', 'Hodnota roste', 'Písmena z 43, poslední t končí šipkou vzhůru. Přesně to majitel chce slyšet: s námi firma získá na hodnotě a prodá se za víc.', ('#111111', '#16A34A'), s_growth_t),
    ('67-dve-l', 'Dvě L', 'Dvě písmena L do sebe zapadají a tvoří jeden pevný čtverec: majitel a kupec nebo nástupce, jeden celek. S popisem služby, takže je hned jasné, co firma dělá.', ('#14213D', '#E0A030', '#6B7280'), s_two_l),
    ('68-pecet', 'Pečeť', 'Kulaté razítko „LEGENT · PŘÍPRAVA A PRODEJ FIREM“. Majitelé zavedených firem ho znají ze smluv a dokladů: působí pevně a důvěryhodně, ne jako startup.', ('#1E3A2F', '#C9953C'), s_seal),
    ('69-klicova-dirka', 'Klíčová dírka', 'Písmena z 43, tečka na konci je klíčová dírka. Klíč od firmy, který se jednou předá – srozumitelné na první pohled.', ('#111111', '#C9953C'), s_keyhole),
    ('70-zlaty-standard', 'Zlatý standard', 'Široké verzálky v tmavě modré se zlatým popisem: vzhled privátní banky nebo rodinné kanceláře. Pro majitele, kteří prodávají celoživotní dílo.', ('#13213A', '#B8893B'), s_gold),
    ('71-konstrukce-popis', 'Konstrukce s popisem', 'Vybraná 43 s popisem služby pod názvem – cílová skupina hned ví, s čím přicházíme.', ('#111111', '#E4572E', '#6B7280'), s_43_desc),
    ('72-posun-popis', 'Posun s popisem', 'Vybraná 46 s popisem služby. Pohyb vpřed a jasné sdělení.', ('#111827', '#2563EB', '#6B7280'), s_46_desc),
    ('73-prechod-popis', 'Přechod s popisem', 'Vybraná 49 s popisem služby. Moderní, ale srozumitelná i pro tradiční firmy.', ('#4338CA', '#06B6D4', '#F97316', '#6B7280'), s_49_desc),
]
LOGOS11 = [
    ('74-sablona', 'Šablona', 'Úzké šablonové písmo, jakým se značí bedny, stroje a haly. Poctivé, průmyslové, blízké výrobním firmám, které tvoří velkou část našich klientů.', ('#1F2A1F', '#F97316'), s_stencil),
    ('75-pixel', 'Pixel', 'Název poskládaný z pixelů jako na starém displeji. Každý dílek má své místo – firma postavená z jednotlivých kroků.', ('#111827', '#22C55E'), s_pixel),
    ('76-retro', 'Retro pruhy', 'Tučné zaoblené písmo se třemi pruhy ve stylu 70. let. Teplé a nezapomenutelné – připomíná dobu, kdy mnoho dnešních majitelů začínalo.', ('#3B1F0E', '#E4572E', '#F2B33D', '#8C5A2B'), s_retro),
    ('77-art-deco', 'Art deco', 'Tenké prostrkané verzálky, linky a vycházející slunce ve stylu art deco: elegance první republiky, kdy vznikaly velké české rodinné firmy.', ('#13213A', '#B8893B'), s_deco),
    ('78-neon', 'Neon', 'Název jako svítící neonový nápis na tmavé ceduli. Vidět i ze tmy – firma, které si všimnou.', ('#0F0A1E', '#EC4899', '#FCE7F3'), s_neon),
    ('79-rastr', 'Rastr', 'Písmena z teček, které zleva doprava rostou: z drobných začátků velká firma. Tiskový rastr jako z novin.', ('#111111', '#E4572E'), s_halftone),
    ('80-glitch', 'Glitch', 'Digitální posun barev jako na obrazovce. Moderní, technologické, sedí ke spojení s Legent AI.', ('#111111', '#06B6D4', '#EC4899'), s_glitch),
    ('81-svycarsky', 'Švýcarský styl', 'Název do tří řádků le / ge / nt s linkami a červeným čtvercem. Čistá mřížka švýcarského designu, působí jako kvalitní architektonické studio.', ('#111111', '#DC2626'), s_swiss),
]
LOGOS12 = [
    ('82-sipka-vpred', 'Šipka vpřed', 'Pod celým názvem vede šipka, která míří dál: firma jde dopředu i po předání. Tučné písmo jako u vybrané 79.', ('#111111', '#E4572E'), s_arrow_through),
    ('83-smerovka', 'Směrovka', 'Název na směrovce, jejíž hrot ukazuje cestu. Legent ukazuje majiteli směr v nejdůležitějším rozhodnutí.', ('#14213D', '#F2B33D'), s_signpost),
    ('84-plus', 'Plus místo T', 'LEGEN+ – poslední písmeno je plus: přidaná hodnota, kterou firma s přípravou získá.', ('#111827', '#E4572E'), s_plus),
    ('85-rastr-krizky', 'Rastr z křížků', 'Rozvinutí 79: písmena z drobných křížků (plusů), které zleva doprava rostou. Hodnota se přičítá kus po kusu.', ('#111111', '#E4572E'), s_cross_raster),
    ('86-rastr-sipky', 'Rastr ze šipek', 'Rozvinutí 79: písmena z malých šipek vzhůru doprava, které rostou: celá firma míří nahoru.', ('#111111', '#16A34A'), s_arrow_raster),
    ('87-l-sipka', 'L se šipkou', 'Písmeno L, z jehož rohu vyráží šipka vzhůru: pevný základ a růst. Funguje i samostatně jako ikona.', ('#14213D', '#E4572E'), s_l_arrow),
    ('88-vymena', 'Výměna', 'Dvě protisměrné šipky: majitel předává firmu, kupec nebo nástupce ji přebírá. Obraz férové výměny.', ('#14213D', '#0EA5A4'), s_exchange),
    ('89-podpis', 'Podepište zde', 'Křížek a linka jako na smlouvě – „podepište zde“. Na lince stojí legent: podpis, ke kterému celá příprava vede.', ('#111111', '#E4572E'), s_sign_here),
]
LOGOS13 = [
    ('90-koncept-zaklad', 'Základ', 'Čistá podoba konceptu v jedné barvě: L, G a T jsou šipky (rozjezd → , restart ↻ , exit ↑), E, E a N jsou proužky; uprostřed GEN – výměna generací.', ('#14213D',), s_c_base),
    ('91-koncept-linka', 'Linka', 'Nejblíž původní skice: zakulacené tahy a otevřené hroty šipek v barvě. Lehké, lidské, jako rukou nakreslené.', ('#14213D', '#E4572E'), s_c_line),
    ('92-koncept-tri-faze', 'Tři fáze', 'Každá šipka má svou barvu podle fáze: zelený rozjezd, modrý rozvoj a restart, zlatý exit a nástupnictví. Proužky zůstávají tmavé.', ('#111827', '#16A34A', '#2563EB', '#D97706'), s_c_phases),
    ('93-koncept-gen', 'GEN', 'Zvýrazněné GEN uprostřed: výměna generací jako srdce značky. L a T – začátek a konec cesty – zůstávají tmavé.', ('#14213D', '#E0A030'), s_c_gen),
    ('94-koncept-prechod', 'Přechod', 'Koncept s barevným přechodem zleva doprava jako u čestného uznání Přechod: barva se mění, jak firma prochází fázemi až k nové generaci.', ('#4338CA', '#06B6D4'), s_c_gradient),
    ('95-koncept-rastr', 'Rastr', 'Spojení s čestným uznáním Rastr: proužky z teček, které rostou, šipky plné v barvě. Firma roste, fáze jsou jasně vidět.', ('#111111', '#E4572E'), s_c_raster),
    ('96-koncept-odraz', 'Odraz', 'Spojení s čestným uznáním Odraz: pod značkou její zrcadlový odraz – co po zakladateli zůstane v další generaci.', ('#0F172A', '#2563EB'), s_c_reflection),
    ('97-koncept-odznak', 'Odznak', 'Koncept na tmavém zaobleném podkladu jako u čestného uznání Přepínač; šipky svítí zeleně. Hotová cedule, ikona i nálepka.', ('#0F172A', '#22C55E'), s_c_badge),
    ('98-koncept-tucne', 'Tučné', 'Silné tahy a těsné mezery: výrazné, pevné, dobře čitelné z dálky na budově, autě nebo veletržním stánku. Hroty šipek v barvě.', ('#111111', '#E4572E'), s_c_bold),
]
LOGOS14 = [
    ('99-koncept-vlasova-linka', 'Vlasová linka', 'Koncept tenkými vlasovými linkami s velkými mezerami a zlatými hroty šipek. Elegantní jako značka šperků nebo privátní banky.', ('#1A1A1A', '#B8893B'), s_e_hair),
    ('100-koncept-kontrast', 'Kontrast', 'Tlusté svislé a vlasově tenké vodorovné tahy jako u klasických módních písem (Didot, Bodoni). G má stínování jako písmo, šikmý tah N je silný. Nejelegantnější varianta.', ('#14213D', '#B8893B'), s_e_didone),
    ('101-koncept-geometricky', 'Geometrický', 'Moderní geometrické proporce jako u písem Futura nebo Avenir: G je dokonalý kruh, střední proužek E je kratší jako u skutečného písma. Střední tloušťka.', ('#111827', '#E4572E'), s_e_geo),
    ('102-koncept-siroky', 'Široký', 'Rozšířená písmena se silným tahem – současný technologický styl. Sebevědomé a výrazné na webu i na budově.', ('#0F172A', '#2563EB'), s_e_wide),
    ('103-koncept-uzky', 'Úzký', 'Vysoká úzká písmena s jemným tahem – moderní a elegantní, úsporná na šířku (hlavička webu, vizitka, razítko).', ('#1A1A1A', '#B8893B'), s_e_narrow),
    ('104-koncept-kurziva', 'Kurzíva', 'Geometrická varianta skloněná dopředu: celý název je v pohybu, firma jde vpřed.', ('#14213D', '#E4572E'), s_e_italic),
    ('105-koncept-vaha-gen', 'Tučné GEN', 'L, první E a T vlasovou linkou, G-E-N silně: výměna generací vystoupí sama, bez další barvy. Elegantní i moderní zároveň.', ('#14213D', '#E0A030'), s_e_weight),
]
LOGOS15 = [
    ('106-koncept-rohy', 'Šipky v rozích', 'Podle inspirace: tučná geometrická písmena se šipkou vestavěnou přímo do tvaru. L vybíhá šipkou ↗ (rozjezd), G má místo zobáčku šipku ↗ (rozvoj a restart), T je šipka vzhůru (exit). E, E a N jsou čisté proužky.', ('#1A1A1A',), s_f_corner),
    ('107-koncept-rohy-barva', 'Šipky v barvě', 'Stejné tvary, ale tři šipky (L, G, T) jsou v barvě – tři fáze podnikání vystoupí, proužky E-E-N zůstávají tmavé.', ('#1A1A1A', '#F0473F'), s_f_corner_acc),
    ('108-koncept-zaoblene', 'Zaoblené', 'Silné zaoblené tahy jako u inspirace s písmenem N: N je jeden souvislý tah ze tří proužků (jako sponka), šipky mají plné zaoblené hroty v barvě. Přátelské a moderní.', ('#14213D', '#F0473F'), s_f_round),
    ('109-koncept-zaoblene-rohy', 'Zaoblené s rohy', 'Kombinace: zaoblené tahy a N jako sponka, ale L a G se šipkami v rozích ↗. Šipky v barvě.', ('#1A1A1A', '#2563EB'), s_f_round_corner),
    ('110-koncept-dvoubarevne', 'Dvoubarevné', 'Jako fialovo-oranžové L z inspirace: těla písmen v jedné barvě, hroty všech tří šipek v druhé. Šipka je vidět, i když je logo malé.', ('#4F46E5', '#F97360'), s_f_twotone),
    ('111-koncept-dlazdice-stin', 'Dlaždice se stínem', 'Bílé LEGENT na oranžové dlaždici s dlouhým stínem jako u inspirace s G. Výrazné na sociálních sítích, jako ikona i na ceduli.', ('#1A1A1A', '#E8552F', '#B83E1F'), s_f_shadow),
    ('112-koncept-ikona', 'Ikona L ↗ a název', 'Samostatná ikona – písmeno L se šipkou ↗ v dlaždici (první šipka konceptu, rozjezd) – a vedle ní celý název. Ikona poslouží jako favicon, profilová fotka i razítko.', ('#1A1A1A', '#F0473F'), s_f_icon),
]
LOGOS16 = [
    ('113-final-zlaty-stred', 'Zlatý střed', 'Průměr všech deseti vašich verzí: tah 0,205 výšky písma, šířky a mezery podle mediánu v1–v10, kolmé písmo, rovné proužky E, N se šikmými spárami, L a T se silnými otevřenými hroty. Tělo G je souvisle oblé až do hrotu ↗, jehož dvě ramena jsou kolmá a stejně dlouhá.', ('#111111',), s_g_main),
    ('114-final-mekke-sipky', 'Měkké šipky', 'Šipky L, G, T s oblými konci, písmena E, E, N s ostrými hranami. Šipky (cesta firmy) působí lidsky, písmena pevně a přesně.', ('#111111',), s_g_soft_arrows),
    ('115-final-mekka-pismena', 'Měkká písmena', 'Opačná kombinace: šipky L, G, T ostré a rozhodné, písmena E, E, N s oblými konci jako pilulky.', ('#111111',), s_g_soft_letters),
    ('116-final-lehky', 'Lehký', 'Tenký tah (0,12 výšky) jako ve verzi v9, šipky oblé, písmena ostrá. Vzdušný a elegantní, pro prémiové materiály.', ('#111111',), s_g_light),
    ('117-final-silny', 'Silný', 'Silný tah (0,25 výšky), šipky ostré, písmena oblá. Nejvýraznější na dálku, na budově nebo v malé velikosti.', ('#111111',), s_g_bold),
]
LOGOS17 = [
    ('118-mirne-oble-vlna', 'Vlna', 'Šipky přesně jako ve Zlatém středu, písmena E, E, N s mírně oblými rohy (zhruba o polovinu méně než ve 115). U E je levý horní a pravý dolní roh oblejší, takže proužky působí jako vlna a vedou oko doprava; N z lichoběžníků se zaoblenými horními a dolními hroty.', ('#111111',), s_h_wave),
    ('119-mirne-oble-klid', 'Klidná vlna', 'Stejná stavba s jemnějším rozdílem mezi rohy: vlna v E je jen naznačená, zaoblení E a N je rovnoměrnější. Střídmější a klidnější varianta.', ('#111111',), s_h_calm),
]
LOGOS18 = [
    ('120-finalni-podoba', 'Finální podoba', 'Šipky L, G, T ze Zlatého středu, E ze 118 Vlna (oblejší levý horní a pravý dolní roh). N nově: šikmý tah vede z rohu do rohu a je oříznutý svislými hranami písmene, takže krajní lichoběžníky lícují se svislými tahy; levý horní a pravý dolní roh šikmého tahu jsou oblé jako vlna v E.', ('#111111',), s_final),
]
ROUND_TITLES = {17: 'Kolo 17 – mírně oblá písmena (líbilo se E ze 118 Vlna, N ne)',
                2: 'Kolo 2 – první jednoduchá loga (01 Čistý v čestných uznáních)', 3: 'Kolo 3 – nevybrané návrhy (styly písma)',
                4: 'Kolo 4 – obrazové symboly (hodnocení 7/10: příliš obecné)',
                5: 'Kolo 5 – podstata Legacy (líbily se myšlenky 26 Odkaz a 28 Včas, ne jejich provedení)',
                6: 'Kolo 6 – Odkaz a Včas moderně',
                15: 'Kolo 15 – koncept se šipkami vestavěnými do tučných písmen (inspirace)',
                14: 'Kolo 14 – koncept v elegantnějším a modernějším písmu (bez výběru)',
                13: 'Kolo 13 – koncept LEGENT, první provedení (písmo se nelíbilo)',
                12: 'Kolo 12 – šipky a křížky (bez výběru)',
                11: 'Kolo 11 – nové styly (79 Rastr v čestných uznáních)',
                10: 'Kolo 10 – pro cílovou skupinu (bez výběru)',
                9: 'Kolo 9 – Legent × legend (60 Korektura a 64 Odraz v čestných uznáních)',
                8: 'Kolo 8 – „Legent“ dál (bez výběru)',
                7: 'Kolo 7 – „Legent“ v novém stylu (46 Posun, 49 Přechod a 50 Přepínač v čestných uznáních)'}
SHORTLIST = ['01', '46', '49', '50', '60', '64', '79']   # čestná uznání (zobrazují se pod názvem, bez čísla)
CURRENT = 16                 # finální návrhy 113–117
NEWEST = 18                  # finální podoba (120)


def render(fn, ink, acc, pad=0):
    c = Canvas()
    fn(c, ink, acc)
    return c.svg(pad)


def render4(fn, pal, mono, text_color, pad=0):
    c = Canvas()
    fn(c, pal, mono, text_color)
    return c.svg(pad)


def card(num, name, idea, ink, color, white, black, icon):
    return f'''<article class="card" id="n{num}">
  <div class="stage">{inline(color)}</div>
  <div class="row"><span class="dark" style="background:{ink}">{inline(white)}</span>{icon}<span class="mini">{inline(black)}</span></div>
  <h2><span>{num}</span> {html.escape(name)}</h2>
  <p>{html.escape(idea)}</p>
</article>'''


def inline(s):
    s = re.sub(r'<title>.*?</title>', '', s)
    return re.sub(r' width="[\d.]+" height="[\d.]+"', '', s, count=1)


def main():
    fonts()
    os.makedirs(OUT, exist_ok=True)
    cards = []
    for slug, name, idea, ink, acc, fn, sym in LOGOS:
        color = render(fn, ink, acc)
        white = render(fn, '#FFFFFF', '#FFFFFF' if acc == ink else acc)
        black = render(fn, '#000000', '#000000')
        for suffix, s in (('', color), ('-bila', white), ('-cerna', black)):
            open(os.path.join(OUT, f'{slug}{suffix}.svg'), 'w').write(s)
        icon = ''
        if sym:
            c = Canvas()
            sym(c, '#FFFFFF')
            ic = c.svg(pad=14, label='ikona')
            open(os.path.join(OUT, f'{slug}-ikona.svg'), 'w').write(ic)
            icon = f'<span class="ico" style="background:{ink}">{inline(ic)}</span>'
        num = slug.split('-')[0]
        cards.append((num, card(num, name, idea, ink, color, white, black, icon)))
    for slug, name, idea, pal, sym in LOGOS4:
        fn = with_wm(sym)
        SEP[0] = '#FFFFFF'
        color = render4(fn, pal, False, '#151515')
        black = render4(fn, ('#000000',) * len(pal), True, '#000000')
        SEP[0] = pal[0]
        white = render4(fn, ('#FFFFFF',) + pal[1:], False, '#FFFFFF')
        c = Canvas()
        sym(c, ('#FFFFFF',) + pal[1:], False)
        ic = c.svg(pad=12, label='ikona')
        SEP[0] = '#FFFFFF'
        csym = Canvas()
        sym(csym, pal, False)
        symbol = csym.svg(label='symbol')
        for suffix, sv in (('', color), ('-bila', white), ('-cerna', black), ('-ikona', ic), ('-symbol', symbol)):
            open(os.path.join(OUT, f'{slug}{suffix}.svg'), 'w').write(sv)
        icon = f'<span class="ico" style="background:{pal[0]}">{inline(ic)}</span>'
        num = slug.split('-')[0]
        cards.append((num, card(num, name, idea, pal[0], color, white, black, icon)))
    for slug, name, idea, pal, sym in LOGOS7 + LOGOS8 + LOGOS9 + LOGOS10 + LOGOS11 + LOGOS12 + LOGOS13 + LOGOS14 + LOGOS15 + LOGOS16 + LOGOS17 + LOGOS18:
        SEP[0] = '#FFFFFF'
        color = render4(sym, pal, False, '#151515')
        black = render4(sym, ('#000000',) * len(pal), True, '#000000')
        SEP[0] = pal[0]
        white = render4(sym, tuple('#FFFFFF' if x == pal[0] else x for x in pal), False, '#FFFFFF')
        SEP[0] = '#FFFFFF'
        for suffix, sv in (('', color), ('-bila', white), ('-cerna', black)):
            open(os.path.join(OUT, f'{slug}{suffix}.svg'), 'w').write(sv)
        num = slug.split('-')[0]
        cards.append((num, card(num, name, idea, pal[0], color, white, black, '')))
    cards.sort(key=lambda t: int(t[0]))
    # (název, popis, pozadí, proužky E-E-N, šipky L-G-T) – tónové palety, kontrast vůči pozadí ≥ 3 : 1
    sw_list = [
        ('Grafit', 'Černá na teplém papíru. Nejčistší a nejnadčasovější, funguje všude.', '#F6F5F1', '#0D0D0D', '#0D0D0D'),
        ('Noc', 'Bílé šipky a šedé proužky na téměř černé. Moderní, technologický dojem.', '#0D0E10', '#7D8692', '#FFFFFF'),
        ('Půlnoční modrá', 'Černé šipky a břidlicově modré proužky. Profesionální a klidná, s vysokým kontrastem.', '#FFFFFF', '#4F6A8F', '#0D0D0D'),
        ('Kobalt', 'Černé proužky a kobaltové šipky. Současný, svěží, stále střídmý.', '#FFFFFF', '#0D0D0D', '#2348E6'),
    ]
    swatches = ''
    for nm, ds, bg, st, ar in sw_list:
        SEP[0] = bg
        sv = render4(s_g_colored, (st, ar), False, st)
        chips = ''.join(f'<span class="chip"><i style="background:{h}"></i>{h}</span>' for h in dict.fromkeys((bg, st, ar)))
        swatches += (f'<figure class="swf"><div class="sw" style="background:{bg}">{inline(sv)}</div>'
                     f'<figcaption><b>{nm}</b> {html.escape(ds)}<span class="chips">{chips}</span></figcaption></figure>')
    SEP[0] = '#FFFFFF'
    past = ''.join(
        f'<details class="past"><summary>{ROUND_TITLES[r]} ({sum(1 for n, _ in cards if round_of(n) == r and n not in SHORTLIST)})</summary>'
        f'<div class="grid small">{"".join(cd for n, cd in cards if round_of(n) == r and n not in SHORTLIST)}</div></details>'
        for r in sorted(ROUND_TITLES, reverse=True))
    page = f'''<!doctype html>
<html lang="cs">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="claude:viewport-fit-sides" content="cover">
<title>Návrhy loga Legent</title>
<meta name="description" content="Logo Legent: hlavní koncept ze šipek a proužků, jeho provedení a čestná uznání z předchozích kol.">
<meta name="claude:search" content="Legent Legacy Enterprises logo návrhy LEGENT finální návrhy zlatý střed v1–v10 šipky proužky GEN generace">
<style>
:root{{color-scheme:light dark;--bg:light-dark(#F6F6F4,#151514);--fg:light-dark(#1A1A19,#ECEBE8);--mut:light-dark(#62615C,#A6A49E);
  --card:light-dark(#FFFFFF,#1F1E1C);--line:light-dark(#E3E1DC,#2F2E2B)}}
:root[data-theme="light"]{{color-scheme:light}}:root[data-theme="dark"]{{color-scheme:dark}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--fg);font:400 16px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif}}
.wrap{{max-width:1160px;margin:0 auto;padding:56px max(5vw,16px,env(safe-area-inset-right,0px)) 72px max(5vw,16px,env(safe-area-inset-left,0px))}}
h1{{font-size:clamp(1.9rem,4.4vw,2.8rem);line-height:1.1;letter-spacing:-.02em;margin:0}}
.sub{{color:var(--mut);margin:14px 0 36px;max-width:60ch}}
.grid{{display:grid;grid-template-columns:repeat(2,1fr);gap:16px}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:14px;overflow:hidden;padding-bottom:20px}}
.stage{{background:#fff;height:220px;display:grid;place-items:center;padding:36px 40px;border-bottom:1px solid var(--line)}}
.stage svg{{max-width:100%;max-height:100%;width:auto;height:auto;max-height:110px}}
.row{{display:flex;gap:10px;padding:14px 20px 4px;align-items:stretch}}
.row>span{{border-radius:8px;display:grid;place-items:center;height:64px}}
.dark{{flex:1;padding:12px 18px}}.dark svg{{max-height:34px;max-width:100%;width:auto;height:auto}}
.ico{{width:64px;flex:none}}.ico svg{{width:48px;height:48px}}
.mini{{flex:none;width:120px;background:#fff;border:1px solid var(--line);padding:8px}}.mini svg{{max-height:16px;max-width:100%;width:auto;height:auto}}
h2{{font-size:1.15rem;margin:14px 20px 4px}}h2 span{{color:var(--mut);font-weight:500;margin-right:4px}}
.card p{{margin:0 20px;color:var(--mut);font-size:.95rem}}
.sec{{font-size:1.35rem;letter-spacing:-.01em;margin:40px 0 14px}}.sec small{{color:var(--mut);font-weight:500;font-size:.9rem;margin-left:4px}}
.sec-note{{color:var(--mut);margin:-6px 0 16px;max-width:70ch}}.past{{margin-top:24px}}.past summary{{cursor:pointer;font-weight:600;font-size:1.05rem;color:var(--mut);padding:8px 0}}
.small .stage{{height:160px;padding:26px}}.small .stage svg{{max-height:80px}}
.gold{{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px 18px;margin:0 0 18px}}
.gold table{{border-collapse:collapse;width:100%;font-size:.92rem}}.gold caption{{text-align:left;font-weight:600;margin-bottom:8px}}
.gold th{{text-align:left;font-weight:500;color:var(--mut);padding:5px 10px 5px 0;vertical-align:top}}.gold td{{padding:5px 14px 5px 0;vertical-align:top}}
.orig{{margin-top:10px}}.orig summary{{cursor:pointer;font-weight:600}}
.origs{{display:grid;grid-template-columns:repeat(2,1fr);gap:10px;margin-top:10px}}.origs figure{{margin:0;background:#fff;border:1px solid var(--line);border-radius:8px;padding:8px}}
.origs img{{width:100%;height:auto;display:block}}.origs figcaption{{color:#62615C;font-size:.8rem;margin-top:4px}}
.swatches{{display:grid;grid-template-columns:repeat(2,1fr);gap:22px 16px}}.swf{{margin:0}}.sw{{border-radius:12px;border:1px solid var(--line);display:grid;place-items:center;height:130px;padding:24px 32px}}.swf figcaption{{font-size:.9rem;color:var(--mut);margin-top:8px;line-height:1.45}}.swf b{{color:var(--fg)}}.chips{{display:flex;flex-wrap:wrap;gap:6px 12px;margin-top:4px}}.chip{{display:inline-flex;align-items:center;gap:5px;font:12px ui-monospace,monospace}}.chip i{{width:12px;height:12px;border-radius:3px;border:1px solid rgba(127,127,127,.4)}}
.sw svg{{max-width:100%;max-height:100%;width:auto;height:auto}}
@media (max-width:760px){{.gold table,.gold tbody,.gold tr,.gold th,.gold td{{display:block}}.gold th{{padding-bottom:0}}.swatches{{grid-template-columns:1fr}}}}
.sketch{{margin:0 0 18px;background:#fff;border:1px solid var(--line);border-radius:14px;padding:14px;max-width:560px}}.sketch img{{width:100%;height:auto;display:block}}
.sketch figcaption{{color:#62615C;font-size:.85rem;margin-top:6px}}
.note{{color:var(--mut);font-size:.9rem;margin-top:32px;max-width:70ch}}
@media (max-width:760px){{.grid{{grid-template-columns:1fr}}.stage{{height:180px;padding:28px}}.mini{{width:96px}}}}
</style>
</head>
<body><main class="wrap">
<h1>Logo Legent</h1>
<p class="sub">Jen logo, bez celé identity. Ke každému návrhu je ukázka na tmavém podkladu, u symbolů ikona, a malá velikost. Stačí napsat čísla, která se líbí (třeba i „jako 92, ale barvy z 94“).</p>

<h2 class="sec">Finální podoba</h2>
<p class="sec-note">Šipky L, G, T ze <b>113 Zlatý střed</b>, písmeno E ze <b>118 Vlna</b> a nové N: šikmý tah vede z rohu do rohu a jeho konce jsou svisle oříznuté v linii svislých tahů, takže krajní lichoběžníky lícují s tělem písmene (podle vaší skici). Vedle je pro srovnání 118 Vlna.</p>
<div class="grid">
{''.join(c for n, c in cards if round_of(n) == NEWEST)}
{''.join(c.replace(' id="n118"', '') for n, c in cards if n == '118')}
</div>
<h2 class="sec">Finální návrhy – zlatý střed vašich verzí v1–v10 <small>{sum(1 for n, _ in cards if round_of(n) == CURRENT)}</small></h2>
<p class="sec-note">Koncept: <b>L, G a T jsou šipky</b> – 1. rozjezd a zahájení podnikání (→), 2. rozvoj a restart (↻ s hrotem ↗), 3. exit a nástupnictví (↑); <b>E, E a N jsou proužky</b> po třech tazích a písmena 3–5 tvoří <b>GEN</b> – výměnu generací. Všech deset vašich verzí jsem změřil a z mediánů sestavil jednu čistou konstrukci; pět finálních návrhů se liší jen tloušťkou, zakončením a sklonem.</p>
<div class="gold">
<table><caption>Změřeno na v1–v10 (medián, poměr k výšce písma H)</caption>
<tr><th>Tah</th><td>0,205 H</td><th>Mezera mezi písmeny</th><td>0,27 H</td></tr>
<tr><th>Šířka L · E · G</th><td>1,02 · 0,91 · 1,08 H</td><th>Šířka N · T</th><td>0,99 · 0,92 H</td></tr>
<tr><th>Přesah hrotu L pod účaří</th><td>0,20 H</td><th>Výška hlavy šipky T</th><td>0,53 H</td></tr>
<tr><th>Převažující tvary</th><td colspan="3">kolmé písmo (7 z 10) · rovné proužky E · N ze tří proužků se šikmými spárami (6 z 10) · G s hrotem v rohu · silné otevřené hroty</td></tr>
</table>
<details class="orig"><summary>Vaše verze v1–v10 a původní skica</summary>
<div class="origs">{''.join(f'<figure><img src="vlastni/legent-v{i}.png" alt="Návrh majitele LEGENT v{i}" loading="lazy"><figcaption>v{i}</figcaption></figure>' for i in range(1, 11))}
<figure><img src="koncept-skica.png" alt="Původní skica konceptu LEGENT" loading="lazy"><figcaption>skica</figcaption></figure></div></details>
</div>
<div class="grid">
{''.join(c for n, c in cards if round_of(n) == CURRENT)}
</div>
<h2 class="sec">Barvy <small>ukázka na finální podobě</small></h2>
<p class="sec-note">Střídmé palety postavené na černé: šipky L‑G‑T nesou hlavní barvu (cesta firmy), proužky E‑E‑N doplňkovou (generace). Zatím jen ukázka – o paletě se rozhodne po výběru tvaru.</p>
<div class="swatches">{swatches}</div>
<h2 class="sec">Čestná uznání <small>{len(SHORTLIST)}</small></h2>
<p class="sec-note">Návrhy z předchozích kol, které se líbily. Zůstávají jako inspirace a záloha; uvedené pod svým názvem.</p>
<div class="grid">
{''.join(re.sub(r'<h2><span>\d+</span> ', '<h2>', c) for n, c in cards if n in SHORTLIST)}
</div>
{past}
<p class="note">Barvy jsou zatím jen orientační; o paletě se rozhodne až po výběru loga. Před zavedením je potřeba rešerše ochranné známky (ÚPV, EUIPO). Všechna použitá písma jsou z Google Fonts, zdarma pod licencí SIL OFL.</p>
</main></body></html>
'''
    open(os.path.join(OUT, 'index.html'), 'w').write(page)
    import shutil
    shutil.rmtree(os.path.join(OUT, 'uzsi-vyber'), ignore_errors=True)
    hon = os.path.join(OUT, 'cestna-uznani')        # čestná uznání pod názvem návrhu, bez čísla
    shutil.rmtree(hon, ignore_errors=True)
    os.makedirs(hon)
    for f in os.listdir(OUT):
        if f[:2] in SHORTLIST and f.endswith('.svg'):
            shutil.copy(os.path.join(OUT, f), os.path.join(hon, f[3:]))
    print('✓', len(LOGOS) + len(LOGOS4) + len(LOGOS7) + len(LOGOS8) + len(LOGOS9) + len(LOGOS10) + len(LOGOS11) + len(LOGOS12) + len(LOGOS13) + len(LOGOS14) + len(LOGOS15) + len(LOGOS16) + len(LOGOS17) + len(LOGOS18), 'návrhů →', OUT)


if __name__ == '__main__':
    main()
