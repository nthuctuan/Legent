/* Případová studie – objevování grafů při scrollu a prezentační režim.
   Prezentace: tlačítko „Režim prezentace“, klávesa P nebo adresa ?prezentace.
   Ovládání: → / PageDown / mezerník = další, ← / PageUp = předchozí, Home / End, Esc nebo P = konec.
   Každá <section class="slide"> je jeden snímek. Bez JS je stránka normálně čitelná. */
(() => {
  const root = document.documentElement;
  root.classList.add('js');

  const slides = [...document.querySelectorAll('.slide')];
  const top = document.querySelector('.top');

  // hlavička: linka pod ní po odscrollování
  const onScroll = () => top && top.classList.toggle('is-scrolled', window.scrollY > 8);
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  // grafy „dorostou“, když se kapitola objeví
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver((entries) => {
      entries.forEach((e) => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
    }, { threshold: 0.12 });
    slides.forEach((s) => io.observe(s));
  } else {
    slides.forEach((s) => s.classList.add('in'));
  }

  // ---------- prezentační režim ----------
  const bar = document.createElement('div');
  bar.className = 'pres-bar';
  bar.setAttribute('role', 'toolbar');
  bar.setAttribute('aria-label', 'Ovládání prezentace');
  bar.innerHTML = '<button type="button" data-go="-1" aria-label="Předchozí snímek">←</button>'
    + '<output aria-live="polite"></output>'
    + '<button type="button" data-go="1" aria-label="Další snímek">→</button>'
    + '<button type="button" data-exit aria-label="Ukončit prezentaci">Konec</button>';
  const host = document.querySelector('main') || document.body;   // uvnitř orientačního bodu (a11y)
  host.appendChild(bar);
  const counter = bar.querySelector('output');
  const hint = document.createElement('div');
  hint.className = 'pres-hint';
  hint.textContent = '← → snímky · Esc konec · F celá obrazovka';
  host.appendChild(hint);

  let cur = 0;
  let on = false;
  let hintTimer = 0;

  const show = (n) => {
    cur = Math.max(0, Math.min(slides.length - 1, n));
    slides.forEach((s, k) => s.classList.toggle('is-cur', k === cur));
    slides[cur].classList.add('in');
    slides[cur].scrollTop = 0;
    counter.textContent = `${cur + 1} / ${slides.length}`;
    fit();
  };

  // snímek, který se nevejde na výšku okna, se zmenší (nejvýš na 70 %); zbytek se dá doscrollovat
  const fit = () => {
    if (!on) return;
    const s = slides[cur];
    const inner = s.querySelector('.slide__in');
    if (!inner) return;
    inner.style.zoom = '';
    const cs = getComputedStyle(s);
    const room = s.clientHeight - parseFloat(cs.paddingTop) - parseFloat(cs.paddingBottom);
    const need = inner.offsetHeight;
    if (need > room) inner.style.zoom = String(Math.max(0.7, room / need));
  };
  window.addEventListener('resize', () => fit());

  // snímek, který je při vstupu nejvíc vidět
  const nearest = () => {
    let best = 0, bestVis = -1;
    slides.forEach((s, k) => {
      const r = s.getBoundingClientRect();
      const vis = Math.min(r.bottom, innerHeight) - Math.max(r.top, 0);
      if (vis > bestVis) { bestVis = vis; best = k; }
    });
    return best;
  };

  const fullscreen = () => {
    try {
      if (!document.fullscreenElement && root.requestFullscreen) root.requestFullscreen().catch(() => {});
      else if (document.fullscreenElement && document.exitFullscreen) document.exitFullscreen().catch(() => {});
    } catch (e) { /* prohlížeč celou obrazovku nepodporuje */ }
  };

  const enter = (n) => {
    on = true;
    document.body.classList.add('pres');
    show(typeof n === 'number' ? n : nearest());
    hint.classList.add('on');
    clearTimeout(hintTimer);
    hintTimer = setTimeout(() => hint.classList.remove('on'), 3200);
  };

  const exit = () => {
    on = false;
    document.body.classList.remove('pres');
    slides.forEach((s) => { s.classList.remove('is-cur'); const i = s.querySelector('.slide__in'); if (i) i.style.zoom = ''; });
    hint.classList.remove('on');
    if (document.fullscreenElement && document.exitFullscreen) document.exitFullscreen().catch(() => {});
    slides[cur].scrollIntoView({ block: 'start' });
  };

  document.querySelectorAll('[data-pres]').forEach((b) => b.addEventListener('click', (e) => { e.preventDefault(); enter(0); }));
  bar.addEventListener('click', (e) => {
    const b = e.target.closest('button');
    if (!b) return;
    if (b.hasAttribute('data-exit')) exit();
    else show(cur + Number(b.dataset.go));
  });

  document.addEventListener('keydown', (e) => {
    if (e.altKey || e.ctrlKey || e.metaKey) return;
    const t = e.target;
    if (t && (t.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName))) return;
    const k = e.key;
    if (!on) {
      if (k === 'p' || k === 'P') { e.preventDefault(); enter(); }
      return;
    }
    if (k === ' ' && t && /^(BUTTON|A|SUMMARY)$/.test(t.tagName)) return;   // mezerník na tlačítku = klik
    if (k === 'ArrowRight' || k === 'PageDown' || k === ' ') { e.preventDefault(); show(cur + 1); }
    else if (k === 'ArrowLeft' || k === 'PageUp' || k === 'Backspace') { e.preventDefault(); show(cur - 1); }
    else if (k === 'Home') { e.preventDefault(); show(0); }
    else if (k === 'End') { e.preventDefault(); show(slides.length - 1); }
    else if (k === 'f' || k === 'F') { e.preventDefault(); fullscreen(); }
    else if (k === 'Escape' || k === 'p' || k === 'P') { e.preventDefault(); exit(); }
  });

  // přejetí prstem na tabletu
  let x0 = null;
  document.addEventListener('touchstart', (e) => { if (on) x0 = e.touches[0].clientX; }, { passive: true });
  document.addEventListener('touchend', (e) => {
    if (!on || x0 === null) return;
    const dx = e.changedTouches[0].clientX - x0;
    if (Math.abs(dx) > 60) show(cur + (dx < 0 ? 1 : -1));
    x0 = null;
  }, { passive: true });

  if (/[?&]prezentace\b/.test(location.search)) enter(0);
})();
