/* ==========================================================================
   Legacy Enterprises – koncept webu: jedna šipka, která pluje stránkou jako had
   --------------------------------------------------------------------------
   PRINCIP „HADA“
   Šipka je kus jedné dlouhé dráhy (lomená čára se zaoblenými zatáčkami).
   Hlava jede po dráze podle scrollu a tělo jde přesně za ní – stejnou cestou,
   jako had po zemi nebo ryba ve vodě. Šipka se proto vždy pohybuje ve směru,
   kam míří hlava, nikdy bokem ani se „nezlomí“.

   PŘIPNUTÉ ÚSEKY
   Kapitola 01 (průjezd osou) a scéna Rozvoj → GEN stojí, zatímco se scrolluje.
   Dráhy se proto počítají ve „virtuální“ stránce, kde připnuté úseky nemají délku:
   na obrazovce je bod v (y − v), kde v = scroll bez délek připnutí. Šipka tak jede
   přesně s obsahem i během připnutí.

   CESTA (kotvy [data-a] v index.html):
     hero    dlouhý svislý proužek; při prvním scrollu na konci vyroste hrot ↓
     axis    sjede vedle textu kapitoly 01, zahne a projede naši osu (kapitola stojí)
             a zanechá za sebou stopu; osa „bez naší pomoci“ postupuje poloviční rychlostí
     stripe  vpravo (stejně daleko od okraje jako vlevo) sjede dolů, zahne dovnitř a rozdělí se
             na tři ztlumené proudy, které projedou celou šířkou; odrážky začernají (E),
             za nimi se proudy spojí a jedou dolů
     gen     připnutá scéna: šipka se stočí do G, proužky odrážek z textu 02 se spojí do E,
             objeví se N → GEN a text 03; E a N zajedou do G a šipka vyjede z G po hlavě,
             opíše ležatou osmičku (∞) a z levého kraje smyčky míří dolů
     T       na hraně tmavé a světlé plochy se šipka naráz otočí na ↑ (T z loga) a v kapitole 04
             jede se scrollem (stojí ve stejné výšce okna)
     clock   jen během Otázek se ↑ otočí kolem svého konce a nakreslí kolem sebe kruh;
             v Kontaktu z ní jsou hodiny a ručička tiká od nuly
   Bez závislostí. Ladění: objekt SETTINGS (rychlosti, zatáčky, časování scény).
   ========================================================================== */
(() => {
  'use strict';
  document.documentElement.classList.add('js');

  /* ------------------------------------------------------------------------
     NASTAVENÍ – sem sahejte při dolaďování
     Délky jsou v násobcích výšky písmene H (H = tloušťka tahu / 0,205 jako v logu),
     scroll v násobcích výšky okna (vh).
     ------------------------------------------------------------------------ */
  const SETTINGS = {
    smoothing: 80,        // ms – vyhlazení scrollu; 0 = bez vyhlazení
    hSpeed: 3.5,          // vodorovná rychlost šipky: px dráhy na 1 px scrollu (všude stejná)

    turn: 0.55,           // poloměr běžné zatáčky (× H)
    arm: 0.36, angle: 57.5,      // hrot cestovní šipky: délka ramene (× H) a úhel od osy (°) – jako L v logu
    gArm: 0.30, gAngle: 45,      // hrot G (pravý úhel ↗)
    tArm: 0.50,                  // hrot ↑ v Nástupnictví (hlava T z loga)

    heroHeadIn: 70,       // px scrollu, za které na konci proužku vyroste hrot
    bodyL: 2.4,           // délka těla cestou k ose (× H)
    bodyAxis: 2.4,        // délka těla na konci osy (× H)
    bodyStrand: 2.2,      // délka tří proudů (× H)
    axisAt: 0.6,          // bez připnutí: kde na obrazovce je osa, když k ní šipka dojede (podíl výšky okna)
    axisHold: 0.05,       // krátké zastavení před osou (× vh scrollu)
    themPace: 0.5,        // osa bez naší pomoci: podíl naší rychlosti (0,5 = o 50 % pomaleji)

    split: 1.6,           // délka rozdělení na tři proudy (× rozestup odrážek D)
    rowsAt: 0.7,          // kde na obrazovce jsou odrážky, když se proud začne dělit (podíl výšky okna)

    // připnutá scéna Rozvoj → GEN (podíly délky připnutí 0–1; délka připnutí = --pin v CSS)
    scene: {
      curl: [0.0, 0.10],    // šipka se stočí do G
      e: [0.12, 0.27],      // proužky odrážek letí do E
      textA: [0.14, 0.24],  // text 02 zmizí
      dark: [0.18, 0.30],   // pozadí ztmavne
      n: [0.28, 0.38],      // objeví se N
      textB: [0.36, 0.46],  // text 03 se objeví
      retract: [0.56, 0.64],// E a N zajedou do G
      inf: [0.62, 1.0],     // šipka vyjede z G po hlavě a opíše ležatou osmičku (∞)
    },
    fixAt: [0.3, 0.55],   // ↑ v kapitole 04 a v Otázkách stojí v této výšce okna (rozmezí, podíl výšky)
    faqLead: 0.1,         // hodiny se začnou točit, když je začátek Otázek kousek (× vh) pod šipkou
    clockTurns: 2,        // kolikrát se šipka otočí cestou Otázkami
    tick: 1000,           // ms mezi tiknutími sekundové ručičky
  };

  /* ------------------------------------------------------------------------
     Pomocné funkce
     ------------------------------------------------------------------------ */
  const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const smooth = (t) => t * t * (3 - 2 * t);
  const span = (p, [a, b]) => clamp((p - a) / (b - a), 0, 1);
  const lerpP = (p, q, t) => [lerp(p[0], q[0], t), lerp(p[1], q[1], t)];
  const dist = (p, q) => Math.hypot(q[0] - p[0], q[1] - p[1]);
  const D2R = Math.PI / 180;

  /* Dráha = body + kumulované délky. */
  function poly(pts) {
    const cum = [0];
    for (let i = 1; i < pts.length; i++) cum.push(cum[i - 1] + dist(pts[i - 1], pts[i]));
    return { pts, cum, len: cum[cum.length - 1] };
  }
  function idx(P, s) {                                   // index úseku, ve kterém leží délka s
    let lo = 0, hi = P.cum.length - 1;
    while (hi - lo > 1) { const m = (lo + hi) >> 1; if (P.cum[m] <= s) lo = m; else hi = m; }
    return lo;
  }
  function at(P, s) {
    s = clamp(s, 0, P.len);
    const i = Math.min(idx(P, s), P.pts.length - 2);
    const l = P.cum[i + 1] - P.cum[i] || 1;
    return lerpP(P.pts[i], P.pts[i + 1], (s - P.cum[i]) / l);
  }
  function slice(P, a, b) {                              // část dráhy mezi délkami a, b
    a = clamp(a, 0, P.len); b = clamp(b, 0, P.len);
    if (b - a < 0.5) return null;
    const out = [at(P, a)];
    for (let i = idx(P, a) + 1; i < P.pts.length && P.cum[i] < b; i++) out.push(P.pts[i]);
    out.push(at(P, b));
    return out;
  }
  function arcAt(P, q) {                                 // délka dráhy v bodě nejblíž q
    let best = 0, bd = Infinity;
    for (let i = 0; i < P.pts.length - 1; i++) {
      const a = P.pts[i], b = P.pts[i + 1];
      const dx = b[0] - a[0], dy = b[1] - a[1], l2 = dx * dx + dy * dy || 1;
      const t = clamp(((q[0] - a[0]) * dx + (q[1] - a[1]) * dy) / l2, 0, 1);
      const d = dist(q, [a[0] + dx * t, a[1] + dy * t]);
      if (d < bd - 1e-6) { bd = d; best = P.cum[i] + t * Math.sqrt(l2); }
    }
    return best;
  }

  /* Lomená čára se zaoblenými rohy. Vrchol [x, y, r]: r = poloměr zatáčky
     (0 = bez zaoblení – pro body, které už jsou hustě navzorkované). */
  function fillet(verts, rDefault) {
    const out = [verts[0].slice(0, 2)];
    for (let i = 1; i < verts.length - 1; i++) {
      const p0 = out[out.length - 1], v = verts[i], p2 = verts[i + 1];
      let r = v[2] !== undefined ? v[2] : rDefault;
      const l1 = dist(p0, v), l2 = dist(v, p2);
      const d1 = [(v[0] - p0[0]) / (l1 || 1), (v[1] - p0[1]) / (l1 || 1)];
      const d2 = [(p2[0] - v[0]) / (l2 || 1), (p2[1] - v[1]) / (l2 || 1)];
      const cross = d1[0] * d2[1] - d1[1] * d2[0];
      const th = Math.acos(clamp(d1[0] * d2[0] + d1[1] * d2[1], -1, 1));     // úhel zatočení
      if (!r || th < 1e-3) { out.push([v[0], v[1]]); continue; }
      const tan = Math.tan(th / 2);
      r = Math.min(r, (l1 * 0.5) / tan, (l2 * 0.5) / tan);
      const t = r * tan;
      const a = [v[0] - d1[0] * t, v[1] - d1[1] * t];
      const sg = Math.sign(cross) || 1;
      const c = [a[0] - d1[1] * r * sg, a[1] + d1[0] * r * sg];               // střed oblouku
      const a0 = Math.atan2(a[1] - c[1], a[0] - c[0]);
      const n = Math.max(4, Math.ceil((th * r) / 4));
      for (let k = 0; k <= n; k++) {
        const ang = a0 + sg * th * (k / n);
        out.push([c[0] + r * Math.cos(ang), c[1] + r * Math.sin(ang)]);
      }
    }
    out.push(verts[verts.length - 1].slice(0, 2));
    return out;
  }

  /* Plynulý přechod svislé odchylky (rozdělení / spojení proudů): body od S ve směru dirX. */
  function ramp(S, dirX, length, dy0, dy1, n = 24) {
    const pts = [];
    for (let k = 1; k < n; k++) {
      const t = k / n;
      pts.push([S[0] + dirX * length * t, S[1] + lerp(dy0, dy1, smooth(t)), 0]);
    }
    return pts;
  }

  /* Klíčové snímky { s, … } (s = scroll v px) → hodnota vlastnosti v libovolném s (měkce mezi snímky). */
  function keyAt(keys, s, prop) {
    if (s <= keys[0].s) return keys[0][prop];
    const last = keys[keys.length - 1];
    if (s >= last.s) return last[prop];
    let i = 0;
    while (s > keys[i + 1].s) i++;
    const a = keys[i], b = keys[i + 1];
    return lerp(a[prop], b[prop], smooth((s - a.s) / (b.s - a.s)));
  }
  /* Poloha hlavy g(s): plynulá monotónní křivka přes snímky (PCHIP) – rychlost se mění
     plynule, had nikde necukne a v místech, kde stojí (stejné g), plynule zastaví. */
  function pchip(keys) {
    const n = keys.length, x = keys.map((k) => k.s), y = keys.map((k) => k.g);
    const h = [], d = [], m = new Array(n).fill(0);
    for (let i = 0; i < n - 1; i++) { h.push(x[i + 1] - x[i]); d.push((y[i + 1] - y[i]) / h[i]); }
    for (let i = 1; i < n - 1; i++) {
      if (d[i - 1] * d[i] <= 0) continue;
      const w1 = 2 * h[i] + h[i - 1], w2 = h[i] + 2 * h[i - 1];
      m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i]);
    }
    return (s) => {
      if (s <= x[0]) return y[0];
      if (s >= x[n - 1]) return y[n - 1];
      let i = 0;
      while (s > x[i + 1]) i++;
      const t = (s - x[i]) / h[i], t2 = t * t, t3 = t2 * t;
      return (2 * t3 - 3 * t2 + 1) * y[i] + (t3 - 2 * t2 + t) * h[i] * m[i] + (-2 * t3 + 3 * t2) * y[i + 1] + (t3 - t2) * h[i] * m[i + 1];
    };
  }

  /* ------------------------------------------------------------------------
     G z loga (jednotky: výška písmene = 100, střed kruhu G = 0,0)
     Tělo je souvislý oblouk, který se před hrotem plynule stočí do směru ↗.
     ------------------------------------------------------------------------ */
  const G_UNITS = (() => {
    const pts = [];
    for (let a = 40; a <= 322.001; a += 4) pts.push([41 * Math.cos(a * D2R), -41 * Math.sin(a * D2R)]);
    let [x, y] = pts[pts.length - 1], h = 52;
    for (let i = 0; i < 6; i++) { h -= 7 / 6; x += 2.2 * Math.cos(h * D2R); y -= 2.2 * Math.sin(h * D2R); pts.push([x, y]); }
    return poly(pts);
  })();
  const G_N = 72;
  // směry úseků G (úhly ve stupních, y dolů), rozbalené tak, aby hrot mířil ↗ (−45°)
  const G_HEAD = (() => {
    const pts = Array.from({ length: G_N }, (_, k) => at(G_UNITS, (k / (G_N - 1)) * G_UNITS.len));
    const hd = [];
    for (let i = 0; i < G_N - 1; i++) {
      let h = Math.atan2(pts[i + 1][1] - pts[i][1], pts[i + 1][0] - pts[i][0]) / D2R;
      if (i) while (h - hd[i - 1] > 180) h -= 360;
      if (i) while (h - hd[i - 1] < -180) h += 360;
      hd.push(h);
    }
    const shift = Math.round((hd[hd.length - 1] - -45) / 360) * 360;
    return { pts, hd: hd.map((h) => h - shift) };
  })();
  // E a N vedle G (z loga), středová osa tahů
  const E_UNITS = [[[83.8, -39.75], [174.8, -39.75]], [[83.8, 0], [170.3, 0]], [[83.8, 39.75], [174.8, 39.75]]];
  const N_UNITS = [[212, 50], [212, -39.75], [290.5, 39.75], [290.5, -50]];

  /* Tvar z úhlů úseků: od bodu start (nebo od hlavy, když fromHead) po krocích ds. */
  function integrate(headings, ds, anchor, fromHead) {
    const n = headings.length + 1, pts = new Array(n);
    if (!fromHead) {
      pts[0] = anchor.slice();
      for (let i = 0; i < n - 1; i++) pts[i + 1] = [pts[i][0] + ds * Math.cos(headings[i] * D2R), pts[i][1] + ds * Math.sin(headings[i] * D2R)];
    } else {
      pts[n - 1] = anchor.slice();
      for (let i = n - 2; i >= 0; i--) pts[i] = [pts[i + 1][0] - ds * Math.cos(headings[i] * D2R), pts[i + 1][1] - ds * Math.sin(headings[i] * D2R)];
    }
    return pts;
  }
  const bboxCenter = (pts) => {
    let x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity;
    for (const p of pts) { x0 = Math.min(x0, p[0]); x1 = Math.max(x1, p[0]); y0 = Math.min(y0, p[1]); y1 = Math.max(y1, p[1]); }
    return [(x0 + x1) / 2, (y0 + y1) / 2];
  };


  /* ------------------------------------------------------------------------
     Prvky stránky
     ------------------------------------------------------------------------ */
  const arrow = document.querySelector('.arrow');
  if (!arrow) return;
  const $ = (sel) => arrow.querySelector(sel);
  const elBody = $('.arrow__body'), elGhost = $('.arrow__ghost'), elE = $('.arrow__e'), elN = $('.arrow__n'), elRing = $('.arrow__ring'), elMarks = $('.arrow__marks');
  const header = document.querySelector('.top');
  const anchor = (name) => document.querySelector(`[data-a="${name}"]`);
  const anchors = (name) => [...document.querySelectorAll(`[data-a="${name}"]`)];
  const tl = document.querySelector('[data-tl]');
  const tlOurs = tl ? [...tl.querySelectorAll('.tl__axis--ours li')] : [];
  const tlThem = tl ? [...tl.querySelectorAll('.tl__axis--them li')] : [];
  const bars = anchors('stripe');
  const scene = document.querySelector('[data-scene]');
  const pinA = document.querySelector('.ch--start.pin');
  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
  const INK = [13, 13, 13], WHITE = [255, 255, 255];

  /* ------------------------------------------------------------------------
     Měření: z kotev se postaví dráhy a klíčové snímky (ve virtuální stránce)
     ------------------------------------------------------------------------ */
  let M = null, pinALen = -1;

  function measure() {
    const vw = window.innerWidth, vh = window.innerHeight, sy = window.scrollY;
    const W = arrow.getBoundingClientRect().width || 12;   // tloušťka tahu (CSS --w)
    const H = W / 0.205, k = H / 100, turn = SETTINGS.turn * H;
    const hero = anchor('hero'), axis = anchor('axis'), gen = anchor('gen'), clock = anchor('clock');
    if (!hero || !axis || bars.length !== 3 || !gen || !clock || !scene) { M = null; return; }

    // 1) délka připnutí kapitoly 01 = krátké zastavení + průjezd osou vodorovnou rychlostí
    const axR = axis.getBoundingClientRect();
    const vertical = axR.height > axR.width;                 // mobil: svislé osy
    if (pinA) {
      const frameA = pinA.querySelector('.pin__frame');
      const want = getComputedStyle(frameA).position === 'sticky' ? Math.round(SETTINGS.axisHold * vh + axR.width / SETTINGS.hSpeed) : 0;
      if (Math.abs(want - pinALen) > 1) { pinA.style.setProperty('--pin-a', want + 'px'); pinALen = want; }
    }

    // 2) připnuté úseky a převody skutečná stránka ↔ virtuální stránka
    const pins = [...document.querySelectorAll('[data-pin]')].map((sec) => {
      const frame = sec.querySelector('.pin__frame');
      const on = frame && getComputedStyle(frame).position === 'sticky';
      return { sec, frame, top: sec.getBoundingClientRect().top + sy, len: on ? Math.max(0, sec.offsetHeight - vh) : 0 };
    }).filter((p) => p.len > 0);
    const vOf = (s) => { let v = s; for (const p of pins) v -= clamp(s - p.top, 0, p.len); return v; };
    const sOf = (vt) => {                                    // první scroll, při kterém je virtuální scroll vt
      let s = vt, acc = 0;
      for (const p of pins) { if (vt > p.top - acc) s += p.len; acc += p.len; }
      return s;
    };
    const rectV = (el, ownHeight) => {                       // obdélník prvku ve virtuální stránce
      const r = el.getBoundingClientRect();
      const fr = el.closest('.pin__frame');
      const p = fr && pins.find((q) => q.frame === fr);
      let y0 = p ? p.top + (r.top - fr.getBoundingClientRect().top) : r.top + sy;
      const own = pins.find((q) => q.sec === el);
      let sub = 0;
      for (const q of pins) if (q !== p && q !== own && y0 >= q.top + vh - 1) sub += q.len;
      y0 -= sub;
      const h = own && !ownHeight ? vh : r.height;
      return { x0: r.left, x1: r.right, y0, y1: y0 + h, cx: (r.left + r.right) / 2, cy: y0 + h / 2, w: r.width, h };
    };
    const at01 = (vy, frac) => sOf(vy - frac * vh);         // scroll, kdy je bod vy ve výšce frac okna
    const sMax = Math.max(0, document.documentElement.scrollHeight - vh);
    const pinOf = (el) => pins.find((p) => p.sec === el);

    const h = rectV(hero), ax = rectV(axis), st = bars.map((b) => rectV(b)), cR = rectV(clock);
    const x0 = h.cx;                                         // svislý pruh šipky vlevo
    const xR = vw - x0;                                      // pruh vpravo – stejně daleko od pravého okraje
    const LT = H;                                            // délka ↑ v Nástupnictví (T z loga)

    /* --- scéna: G, E, N ve virtuální stránce. Levý kraj kruhu G leží v pruhu šipky (x0). --- */
    const scenePin = pinOf(scene) || { top: rectV(scene).y0, len: 0 };
    const gb = rectV(gen);
    const gc = [x0 + 41 * k, gb.cy - 5 * k];                 // střed kruhu G (GEN svisle na střed boxu)
    const toV = (u) => [gc[0] + u[0] * k, gc[1] + u[1] * k];
    const gPts = G_HEAD.pts.map(toV);
    const Lg = G_UNITS.len * k;
    const gCenter = bboxCenter(gPts);
    const eBars = E_UNITS.map((b) => b.map(toV));
    const nPoly = poly(N_UNITS.map(toV));
    scene.style.setProperty('--gen-right', (gc[0] + 300.75 * k).toFixed(1) + 'px');

    /* --- ležatá osmička (∞): z hlavy G rovně ↗ přes křížení X, pravá smyčka po směru hodin,
       zpět přes X ↖, levá smyčka (tam, kde bylo G) proti směru až na její levý kraj
       (= pruh šipky) a odtud rovně dolů. Jednotky loga, střed kruhu G = 0,0. --- */
    const c45 = Math.SQRT1_2;
    const hu = G_HEAD.pts[G_HEAD.pts.length - 1];
    const X = [hu[0] + hu[1], 0];                            // hlava míří ↗ – průsečík s vodorovnou osou G
    const R8 = (X[0] + 41) / (1 + Math.SQRT2);               // poloměr smyček: levý kraj levé smyčky = levý kraj G
    const Cr = [X[0] + R8 * Math.SQRT2, 0], Cl = [X[0] - R8 * Math.SQRT2, 0];
    const inf = [];
    const T2 = [X[0] + R8 * c45, -R8 * c45], T3 = [X[0] - R8 * c45, -R8 * c45];
    for (let i = 1; i <= 10; i++) inf.push(lerpP(hu, T2, i / 10));
    for (let a = -131; a <= 135.001; a += 4) inf.push([Cr[0] + R8 * Math.cos(a * D2R), R8 * Math.sin(a * D2R)]);
    const T2b = [X[0] + R8 * c45, R8 * c45];
    for (let i = 1; i <= 10; i++) inf.push(lerpP(T2b, T3, i / 10));
    for (let a = -49; a > -180; a -= 4) inf.push([Cl[0] + R8 * Math.cos(a * D2R), R8 * Math.sin(a * D2R)]);
    inf.push([Cl[0] - R8, 0]);
    const infPts = [...gPts, ...inf.map(toV)];
    const gExit = poly(infPts).len;                          // délka dráhy na levém kraji smyčky (hlava míří ↓)
    const exitV = infPts[infPts.length - 1];
    const pathInf = poly([...infPts, [exitV[0], exitV[1] + 1e5]]);
    const keyBars = anchors('key').map((el) => { const r = rectV(el); return { c: [r.cx, r.cy], len: r.w, w: r.h }; });

    /* --- dráha 1: úvod → osa → tři proudy → G --- */
    const D = st[1].cy - st[0].cy;                           // rozestup proudů
    const yMid = st[1].cy, bL = st[1].x0, bR = st[1].x1;   // odrážky (začernají, když jimi proudy projedou)
    const curlHead = [x0, gCenter[1] + Lg / 2];              // konec rovného těla před stočením do G
    // obě zatáčky (vlevo k ose i vpravo dolů) mají stejný poloměr a stejný odstup od okraje okna
    let pre, xA0, yA, xA1, yR = 0;
    if (!vertical) {
      // počítač: osa vodorovně; za ní šipka zahne vpravo dolů k odrážkám
      xA0 = ax.x0; xA1 = ax.x1; yA = ax.cy;
      pre = [[x0, h.y0], [x0, yA, turn], [xR, yA, turn], [xR, yMid, turn]];
    } else {
      // mobil: osa svisle v pruhu; nad kapitolou tří vrstev šipka přejede doprava a sjede dolů
      const lay = document.querySelector('.ch--layers');
      const lr = rectV(lay);
      yR = lr.y0 + parseFloat(getComputedStyle(lay).paddingTop) * 0.45;
      pre = [[x0, h.y0], [x0, yR, turn], [xR, yR, turn], [xR, yMid, turn]];
    }
    const S = [xR - turn - 2, yMid];                         // tady se proud začne dělit
    const splitLen = Math.min(SETTINGS.split * D, Math.max(8, S[0] - bR - 8));
    const rJ = Math.min(turn, (bL - x0) * 0.4);              // zatáčka spojené šipky dolů
    const joinLen = Math.max(8, bL - x0 - rJ - 4);           // úsek, kde se proudy za odrážkami slijí
    const J = [bL - joinLen, yMid];
    const strand = (dy) => {
      const split = dy ? ramp(S, -1, splitLen, 0, dy) : [];
      const join = dy ? ramp([bL, yMid], -1, joinLen, dy, 0) : [];
      return poly(fillet([...pre, S, ...split, [S[0] - splitLen, yMid + dy, 0], [bL, yMid + dy, 0], ...join, J, [x0, yMid, rJ], curlHead], turn));
    };
    const strands = [strand(-D), strand(0), strand(D)];
    const mid = strands[1];

    // délky na dráze v klíčových bodech
    const gHero = h.y1 - h.y0;
    const gA0 = vertical ? arcAt(mid, [x0, ax.y0]) : arcAt(mid, [xA0, yA]);
    const gA1 = vertical ? arcAt(mid, [x0, ax.y1]) : arcAt(mid, [xA1, yA]);
    const gS = arcAt(mid, S);
    const gB = arcAt(mid, [bL, yMid]);
    const gJ = arcAt(mid, J);
    const gDown = arcAt(mid, [x0, yMid + rJ + 0.6 * D]);
    // pro každý proud: kde se dělí (pS), kde je hlava na začátku/konci odrážky (pBR/pB) a kde se spojí (pJ)
    const marks = strands.map((P, i) => {
      const dy = (i - 1) * D;
      return { pS: gS, pBR: arcAt(P, [bR, yMid + dy]), pB: arcAt(P, [bL, yMid + dy]), pJ: arcAt(P, J) };
    });

    // klíčové snímky dráhy 1: s (scroll) → g (hlava), L (délka těla), h / hs (hrot středního / bočních proudů)
    const K = [];
    const push = (o) => { const prev = K[K.length - 1]; if (prev && o.s <= prev.s) o.s = prev.s + 1; K.push(o); };
    const LL = SETTINGS.bodyL * H, LA = SETTINGS.bodyAxis * H, Lst = SETTINGS.bodyStrand * H;
    push({ s: 0, g: gHero, L: gHero, h: 0, hs: 0 });
    push({ s: SETTINGS.heroHeadIn, g: gHero + SETTINGS.heroHeadIn, L: gHero, h: 1, hs: 1 });
    if (!vertical) {
      const pA = pinA && pinOf(pinA);
      const sA = pA ? pA.top : at01(yA, SETTINGS.axisAt);
      push({ s: sA, g: gA0, L: LL, h: 1, hs: 1 });
      push({ s: sA + SETTINGS.axisHold * vh, g: gA0, L: LL, h: 1, hs: 1 });
      push({ s: sA + SETTINGS.axisHold * vh + (gA1 - gA0) / SETTINGS.hSpeed, g: gA1, L: LA, h: 1, hs: 1 });
    } else {
      push({ s: at01(ax.y0, 0.5), g: gA0, L: Math.min(LL, gA0), h: 1, hs: 1 });
      push({ s: at01(ax.y1, 0.5), g: gA1, L: LA, h: 1, hs: 1 });
      const gR0 = arcAt(mid, [x0, yR - turn]), gR1 = arcAt(mid, [xR, yR + turn]);
      const sR = at01(yR, 0.55);
      push({ s: sR, g: gR0, L: LA, h: 1, hs: 1 });
      push({ s: sR + (gR1 - gR0) / SETTINGS.hSpeed, g: gR1, L: LA, h: 1, hs: 1 });
    }
    { const prev = K[K.length - 1];
      push({ s: Math.max(prev.s + (gS - prev.g) / SETTINGS.hSpeed, at01(yMid, SETTINGS.rowsAt)), g: gS, L: Lst, h: 1, hs: 1 }); }
    const sB = K[K.length - 1].s + (gB - gS) / SETTINGS.hSpeed;
    push({ s: sB, g: gB, L: Lst, h: 1, hs: 1 });
    push({ s: sB + (gDown - gB) / SETTINGS.hSpeed, g: gDown, L: Lst, h: 1, hs: 0 });
    push({ s: scenePin.top, g: mid.len, L: Lg, h: 1, hs: 0 });
    const g1 = pchip(K);

    /* --- po scéně: šipka jede z levého kraje smyčky dolů a ustálí se ve výšce okna Yfix;
       na hraně tmavé a světlé plochy se naráz otočí na ↑ (T) a dál stojí v téže výšce --- */
    const sEnd = scenePin.top + scenePin.len;
    const vScene = vOf(scenePin.top);                         // virtuální scroll během připnuté scény
    const exitY = exitV[1] - vScene;                          // výška hlavy v okně na konci scény
    const Yfix = clamp(exitY, SETTINGS.fixAt[0] * vh, SETTINGS.fixAt[1] * vh);
    const sceneBot = rectV(scene).y1;                         // hrana tmavé scény a světlé kapitoly 04
    const sFlip = Math.max(sEnd + 1, sOf(sceneBot - Yfix + LT / 2));

    /* --- hodiny: otáčení a kruh jen během Otázek, pak se přesunou do Kontaktu a tikají --- */
    const faq = document.getElementById('otazky');
    const faqCopy = faq && faq.querySelector('.copy');
    const fq = faqCopy ? rectV(faqCopy) : { y0: cR.y0 - vh, y1: cR.y0 - 0.5 * vh, x0: x0 + 2 * H };
    let sC1 = Math.min(Math.max(sOf(cR.cy - Yfix), sFlip + 0.6 * vh), sMax - 2);
    let sQ = Math.min(Math.max(sOf(fq.y1 - Yfix), sFlip + 0.4 * vh), sC1 - 0.15 * vh);
    const sC0 = Math.min(Math.max(sOf(fq.y0 - Yfix - SETTINGS.faqLead * vh), sFlip + 0.1 * vh), sQ - 0.25 * vh);
    const ringR = Math.min(cR.w, cR.h) / 2 - W * 0.6;
    // v Otázkách mají hodiny vlastní sloupec vlevo (≈ 25 % šířky, otázky vpravo): na začátku otáčení
    // se šipka přesune do jeho středu a kruh vyplní sloupec (nejvýš velikost hodin v Kontaktu)
    const faqRow = faqCopy && faqCopy.closest('.row');
    const colL = faqRow ? faqRow.getBoundingClientRect().left + parseFloat(getComputedStyle(faqRow).paddingRight) : 0;
    const colR = fq.x0 - Math.max(16, W);
    const xFaq = Math.max(x0, (colL + colR) / 2);
    const rLane = clamp(Math.min((colR - colL) / 2 - W, xFaq - W), 0.6 * LT, ringR);
    const Yend = cR.cy - vOf(sC1);                            // kde v okně jsou hodiny, když doběhne přesun

    // barvy sekcí (pro barvu šipky podle toho, kde je)
    const secs = [...document.querySelectorAll('.hero, .ch, .scene')].map((el) => {
      const r = rectV(el);
      const c = getComputedStyle(el).getPropertyValue('--arrow-color').trim();
      return { y0: r.y0, y1: r.y1, scene: el === scene, color: c.startsWith('#') ? [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16)) : (el.classList.contains('ch--dark') ? WHITE : INK) };
    });

    M = {
      vw, vh, W, H, x0, vertical, vOf, strands, marks, K, g1, gA0, gA1,
      scene: { top: scenePin.top, len: scenePin.len, gCenter, Lg, eBars, nPoly, keyBars },
      pathInf, gExit, exitV, exitY, Yfix, sEnd, sFlip, LT, sC0, sQ, sC1,
      clock: { c: [cR.cx, cR.cy], ringR, rLane, xFaq, handL: ringR * 0.78, Yend },
      secs,
    };
  }

  /* ------------------------------------------------------------------------
     Kreslení
     ------------------------------------------------------------------------ */
  const f = (p) => p[0].toFixed(1) + ' ' + (p[1]).toFixed(1);
  const line = (pts) => (pts && pts.length > 1 ? 'M' + pts.map(f).join('L') : '');
  /* Hrot: dvě ramena od hlavy, odkloněná o ±angle od směru „dozadu“. */
  function head(pts, arm, angle) {
    if (!pts || arm < 0.5 || pts.length < 2) return '';
    const tip = pts[pts.length - 1];
    let j = pts.length - 2;
    while (j > 0 && dist(pts[j], tip) < 6) j--;
    const b = pts[j], l = dist(b, tip) || 1;
    const dx = (b[0] - tip[0]) / l, dy = (b[1] - tip[1]) / l;
    const c = Math.cos(angle * D2R), s = Math.sin(angle * D2R);
    return 'M' + f([tip[0] + arm * (dx * c - dy * s), tip[1] + arm * (dx * s + dy * c)]) + 'L' + f(tip) +
      'L' + f([tip[0] + arm * (dx * c + dy * s), tip[1] + arm * (-dx * s + dy * c)]);
  }

  /* Barva podle místa na stránce (měkce na hranách sekcí). */
  function colorAt(y, dark) {
    const S = M.secs;
    let i = S.findIndex((s) => y < s.y1);
    if (i < 0) i = S.length - 1;
    const col = (s) => (s.scene ? INK.map((c, j) => lerp(c, WHITE[j], dark)) : s.color);
    let c = col(S[i]);
    if (i > 0 && y - S[i].y0 < 80) {
      const t = smooth(clamp(0.5 + (y - S[i].y0) / 160, 0, 1));
      c = col(S[i - 1]).map((v, j) => lerp(v, c[j], t));
    }
    return c;
  }

  /* ------------------------------------------------------------------------
     Stav šipky: ss = vyhlazený scroll (průběh), v = virtuální scroll (poloha na obrazovce)
     ------------------------------------------------------------------------ */
  let clockOn = false, clockVisible = false, tick0 = 0, counted = false;
  const lastFill = [-1, -1, -1];

  function render(ss, now) {
    const { W, H } = M;
    const v = M.vOf(window.scrollY);
    const scr = (pts) => (pts ? pts.map((p) => [p[0], p[1] - v]) : null);
    let body = '', ghost = '', eD = '', nD = '', ringD = '', marksD = '', eW = W, color = INK;
    const sc = M.scene, SP = SETTINGS.scene;
    const sceneP = sc.len ? clamp((ss - sc.top) / sc.len, 0, 1) : (ss > sc.top ? 1 : 0);
    const dark = smooth(span(sceneP, SP.dark));

    // časová osa a odrážky podle polohy hlavy na dráze 1 (i když už je šipka dál)
    const g = M.g1(ss);
    if (tl) {
      const pr = clamp((g - M.gA0) / (M.gA1 - M.gA0 || 1), 0, 1);
      const them = pr * SETTINGS.themPace;
      tl.style.setProperty('--p-ours', pr.toFixed(4));       // stopa za šipkou na naší ose
      tl.style.setProperty('--p-them', them.toFixed(4));
      tlOurs.forEach((li, j) => li.classList.toggle('on', pr >= j / 4 - 0.002));
      tlThem.forEach((li, j) => li.classList.toggle('on', them >= j / 4 - 0.002));
      tl.classList.toggle('is-done', pr >= 0.998);
    }
    // boční proudy jedou po delší dráze – jejich délka se přepočítá tak, aby hlavy byly pořád vedle sebe
    const pAt = (i) => {
      if (i === 1) return g;
      const m = M.marks[i], c = M.marks[1];
      if (g <= c.pS) return g;
      if (g <= c.pB) return lerp(m.pS, m.pB, (g - c.pS) / (c.pB - c.pS || 1));
      if (g <= c.pJ) return lerp(m.pB, m.pJ, (g - c.pB) / (c.pJ - c.pB || 1));
      return m.pJ + (g - c.pJ);
    };
    bars.forEach((b, i) => {
      const m = M.marks[i], fill = clamp((pAt(i) - m.pBR) / (m.pB - m.pBR || 1), 0, 1);
      if (Math.abs(fill - lastFill[i]) > 0.002) { b.style.setProperty('--fill', fill.toFixed(3)); lastFill[i] = fill; }
    });

    if (ss < sc.top) {
      /* --- 1. had po dráze 1 (při průjezdu tří vrstev ztlumeně „v pozadí“) --- */
      const L = keyAt(M.K, ss, 'L'), h = keyAt(M.K, ss, 'h'), hs = keyAt(M.K, ss, 'hs');
      M.strands.forEach((P, i) => {
        const p = pAt(i), m = M.marks[i], a = p - L;
        const armLen = (i === 1 ? h : hs) * SETTINGS.arm * H;
        const full1 = slice(P, a, Math.min(p, m.pS)), dim = slice(P, Math.max(a, m.pS), Math.min(p, m.pB)), full2 = slice(P, Math.max(a, m.pB), p);
        body += line(scr(full1)) + line(scr(full2));
        ghost += line(scr(dim));
        const whole = scr(slice(P, a, p));
        if (p > m.pS && p < m.pB) ghost += head(whole, armLen, SETTINGS.angle);
        else body += head(whole, armLen, SETTINGS.angle);
      });
      color = colorAt(at(M.strands[1], g)[1], 0);
    } else if (ss < sc.top + sc.len) {
      /* --- 2. připnutá scéna: stočení do G, E, N, pak E a N zajedou do G a šipka opíše ∞ --- */
      const tc = smooth(span(sceneP, SP.curl));
      const tr = smooth(span(sceneP, SP.retract));
      const tf = smooth(span(sceneP, SP.inf));
      if (tf <= 0) {
        // rovné tělo ↓ se stáčí do G (každý úsek postupně natočí svůj směr); začíná v pruhu šipky
        const n = G_HEAD.hd.length;
        const hds = G_HEAD.hd.map((th) => lerp(90, th, tc));
        let pts = integrate(hds, sc.Lg / n, [0, 0], false);
        const c = bboxCenter(pts), to = [lerp(M.x0, sc.gCenter[0], tc), sc.gCenter[1]];
        pts = scr(pts.map((p) => [p[0] - c[0] + to[0], p[1] - c[1] + to[1]]));
        body = line(pts) + head(pts, lerp(SETTINGS.arm, SETTINGS.gArm, tc) * H, lerp(SETTINGS.angle, SETTINGS.gAngle, tc));
      } else {
        // šipka vyjede z G po hlavě: ležatá osmička, tělo jde stejnou cestou za hlavou
        const gg = lerp(sc.Lg, M.gExit, tf);
        const pts = scr(slice(M.pathInf, gg - sc.Lg, gg));
        body = line(pts) + head(pts, lerp(SETTINGS.gArm, SETTINGS.arm, tf) * H, lerp(SETTINGS.gAngle, SETTINGS.angle, tf));
      }
      // E: proužky odrážek letí na místo E (každý trochu později), před osmičkou zajedou do G
      const te = span(sceneP, SP.e);
      if (te > 0 && sc.keyBars.length === 3) {
        eD = sc.eBars.map((bar, i) => {
          const kb = sc.keyBars[i];
          const t = smooth(clamp(te * 1.3 - i * 0.15, 0, 1));
          const cx = lerp(kb.c[0], (bar[0][0] + bar[1][0]) / 2, t), cy = lerp(kb.c[1], bar[0][1], t) - v;
          const len = lerp(kb.len, bar[1][0] - bar[0][0], t);
          const xa = cx - len / 2, xb = lerp(cx + len / 2, xa, tr);
          return xb - xa > 0.5 ? line([[xa, cy], [xb, cy]]) : '';
        }).join('');
        eW = lerp(sc.keyBars[0].w, W, smooth(te));
      }
      scene.classList.toggle('is-e', te > 0);
      // N: kreslí se tahem od spodu, před osmičkou se zase „stáhne“
      const tn = smooth(span(sceneP, SP.n));
      nD = line(scr(slice(sc.nPoly, 0, tn * (1 - tr) * sc.nPoly.len)));
      color = INK.map((c, j) => lerp(c, WHITE[j], dark));
    } else if (ss < M.sC0) {
      // na hraně tmavé scény a světlé kapitoly 04 se šipka naráz otočí a změní barvu
      color = WHITE.map((c, j) => lerp(c, INK[j], smooth(clamp((ss - M.sFlip) / 24 + 0.5, 0, 1))));
      if (ss < M.sFlip) {
        /* --- 3. z levého kraje smyčky rovně dolů; hlava se ustálí ve výšce Yfix --- */
        const q = smooth(clamp((ss - M.sEnd) / (0.5 * (M.sFlip - M.sEnd) || 1), 0, 1));
        const gg = M.gExit + (v + lerp(M.exitY, M.Yfix, q) - M.exitV[1]);
        const L = lerp(sc.Lg, M.LT, smooth(clamp((ss - M.sEnd) / (M.sFlip - M.sEnd || 1), 0, 1)));
        const pts = scr(slice(M.pathInf, gg - L, gg));
        body = line(pts) + head(pts, SETTINGS.arm * H, SETTINGS.angle);
      } else {
        /* --- 4. ↑ (T z loga) stojí v pruhu ve výšce Yfix, kapitola 04 jede pod ní --- */
        const p0 = [M.x0, M.Yfix], p1 = [M.x0, M.Yfix - M.LT];
        body = line([p0, p1]) + head([p0, p1], SETTINGS.tArm * H, SETTINGS.angle);
      }
    } else {
      /* --- 5. hodiny: během Otázek otáčení kolem konce šipky a kruh; pak přesun do Kontaktu a tikání --- */
      const C = M.clock;
      const u = clamp((ss - M.sC0) / (M.sQ - M.sC0 || 1), 0, 1), tu = smooth(u);
      const gr = clamp((ss - M.sQ) / (M.sC1 - M.sQ || 1), 0, 1), grow = smooth(gr);
      const xIn = lerp(M.x0, C.xFaq, smooth(clamp(u / 0.25, 0, 1)));   // ↑ se přesune do středu sloupce hodin
      const p0 = gr < 1 ? [lerp(xIn, C.c[0], grow), lerp(M.Yfix, C.Yend, grow)] : [C.c[0], C.c[1] - v];
      let ang = 360 * SETTINGS.clockTurns * tu;
      if (gr >= 1 && !reduceMotion.matches) {
        // tikání: od nuly nahoře, každou sekundu o 6° s krátkým dojezdem
        if (!clockOn) { clockOn = true; tick0 = now; }
        const el = Math.max(0, now - tick0), n = Math.floor(el / SETTINGS.tick);
        if (n > 0) ang += (n - 1 + smooth(clamp((el - n * SETTINGS.tick) / 180, 0, 1))) * 6;
      } else clockOn = false;
      const rr = lerp(C.rLane, C.ringR, grow);
      const L = lerp(Math.min(M.LT, C.rLane * 0.8), C.handL, grow);
      const dir = [Math.sin(ang * D2R), -Math.cos(ang * D2R)];
      const p1 = [p0[0] + dir[0] * L, p0[1] + dir[1] * L];
      body = line([p0, p1]) + head([p0, p1], lerp(SETTINGS.tArm, SETTINGS.arm, tu) * H, SETTINGS.angle);
      if (tu > 0.001) {
        const a1 = tu * 359.99;
        const pa = (a) => [p0[0] + rr * Math.sin(a * D2R), p0[1] - rr * Math.cos(a * D2R)];
        const arc = (b) => `A${rr.toFixed(1)} ${rr.toFixed(1)} 0 0 1 ${f(pa(b))}`;
        ringD = `M${f(pa(0))}` + (a1 > 180 ? arc(180) + arc(a1) : arc(a1));   // dva oblouky: plný kruh nemá stejný začátek a konec
        for (let m = 0; m < 12; m++) {
          if (m * 30 > a1) break;
          const l = m % 3 ? 0.07 : 0.14, ma = m * 30 * D2R;
          marksD += line([[p0[0] + rr * 0.86 * Math.sin(ma), p0[1] - rr * 0.86 * Math.cos(ma)],
            [p0[0] + rr * (0.86 - l) * Math.sin(ma), p0[1] - rr * (0.86 - l) * Math.cos(ma)]]);
        }
      }
      color = colorAt(p0[1] + v, 1);
      clockVisible = Math.abs(p0[1] - M.vh / 2) < M.vh;
    }
    if (ss < M.sC0) clockOn = false;

    // scéna: viditelnost textů a tmavé pozadí
    const a = 1 - smooth(span(sceneP, SP.textA)), b = smooth(span(sceneP, SP.textB));
    scene.style.setProperty('--a', a.toFixed(3));
    scene.style.setProperty('--b', b.toFixed(3));
    scene.style.setProperty('--dark', dark.toFixed(3));
    scene.classList.toggle('hide-a', a < 0.01);
    scene.classList.toggle('hide-b', b < 0.01);
    if (ss < sc.top) scene.classList.remove('is-e');
    if (b > 0.5 && !counted) { counted = true; document.querySelectorAll('#generace .count').forEach(countUp); }

    const sw = W.toFixed(2);
    elBody.setAttribute('d', body); elBody.setAttribute('stroke-width', sw);
    elGhost.setAttribute('d', ghost); elGhost.setAttribute('stroke-width', sw);
    elE.setAttribute('d', eD); elE.setAttribute('stroke-width', eW.toFixed(2));
    elN.setAttribute('d', nD); elN.setAttribute('stroke-width', sw);
    elRing.setAttribute('d', ringD); elRing.setAttribute('stroke-width', (W * 0.5).toFixed(2));
    elMarks.setAttribute('d', marksD); elMarks.setAttribute('stroke-width', (W * 0.5).toFixed(2));
    arrow.style.color = `rgb(${color.map((c) => Math.round(c)).join(',')})`;
  }

  /* ------------------------------------------------------------------------
     Smyčka: vyhlazený scroll → stav → vykreslení
     ------------------------------------------------------------------------ */
  let Ss = null, running = false, lastT = 0, wake = 0;
  function frame(now) {
    if (!M) { running = false; return; }
    const target = window.scrollY;
    const dt = lastT ? Math.min(64, now - lastT) : 16;
    lastT = now;
    const tau = reduceMotion.matches ? 0 : SETTINGS.smoothing;
    Ss = Ss === null || !tau ? target : lerp(Ss, target, 1 - Math.exp(-dt / tau));
    render(Ss, now);
    // sekundová ručička: animuje se jen krátce po tiknutí, mezi tiknutími smyčka spí
    const ph = clockOn ? (now - tick0) % SETTINGS.tick : 0;
    const tickAnim = clockOn && clockVisible && ph < 200;
    if (Math.abs(Ss - target) < 0.2 && !tickAnim) {
      running = false; lastT = 0;
      clearTimeout(wake);
      if (clockOn && clockVisible) wake = setTimeout(kick, SETTINGS.tick - ph + 5);
    } else requestAnimationFrame(frame);
  }
  function kick() { if (!running && M) { running = true; requestAnimationFrame(frame); } }
  let measuring = false;
  function remeasure() { if (measuring) return; measuring = true; measure(); measuring = false; if (M) render(Ss === null ? window.scrollY : Ss, performance.now()); kick(); }

  measure();
  window.addEventListener('scroll', () => {
    if (header) header.classList.toggle('is-scrolled', window.scrollY > 8);
    kick();
  }, { passive: true });
  window.addEventListener('resize', remeasure);
  if ('ResizeObserver' in window) new ResizeObserver(remeasure).observe(document.body);   // např. otevření otázky
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(remeasure);
  kick();

  /* ------------------------------------------------------------------------
     Objevování textu a počítadla čísel
     ------------------------------------------------------------------------ */
  function countUp(el) {
    const to = parseFloat(el.dataset.to);
    if (reduceMotion.matches || !to) return;
    const t0 = performance.now(), dur = 1200;
    const step = (now) => {
      const p = clamp((now - t0) / dur, 0, 1);
      el.textContent = Math.round(to * (1 - (1 - p) * (1 - p)));
      if (p < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  }
  const reveals = [...document.querySelectorAll('.reveal')];
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver((entries) => {
      for (const e of entries) {
        if (!e.isIntersecting) continue;
        e.target.classList.add('in');
        io.unobserve(e.target);
      }
    }, { rootMargin: '0px 0px -12% 0px' });
    reveals.forEach((el) => io.observe(el));
  } else {
    reveals.forEach((el) => el.classList.add('in'));
  }
})();
