// Sestaví veřejný web pro GitHub Pages (legent.cz) do složky (výchozí _site):
//   /           = NOVÁ identita (web se šipkou z koncept/) – hlavní web, vždy
//   /puvodni/   = původní web ve staré identitě (kořen repozitáře vč. /legent/, en/, vi/, insights/),
//                 odkazovaný jen minimalistickým odkazem „Původní web“ v patičce nového webu
// Závazné pravidlo (CLAUDE.md, majitel 15. 12. 2026): hlavní stránka domény musí být nová identita.
// Skript to na konci ověří a jinak skončí chybou – stará identita se na hlavní adresu nesmí vrátit.
// Použití: node tools/pages.mjs [výstup]   (INDEX=true → povolit indexaci; jinak robots Disallow)
import { cpSync, mkdirSync, readdirSync, readFileSync, rmSync, statSync, writeFileSync, existsSync } from 'node:fs';
import { join, dirname, resolve, relative, sep } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const OUT = resolve(ROOT, process.argv[2] || '_site');
const NEW = join(ROOT, 'koncept');
const OLD_DIR = 'puvodni';

// co z kořene repozitáře nepatří do původního webu (interní dokumenty, nástroje, značka, agenti, nový web)
const SKIP = new Set(['node_modules', 'tools', 'tests', 'test-results', 'docs', 'legent-agents', 'brand', 'partials',
  'koncept', '_site', 'package.json', 'package-lock.json', 'site.config.json', 'CNAME', '_headers']);
const skip = (name) => SKIP.has(name) || name.startsWith('.') || name.endsWith('.md') || resolve(ROOT, name) === OUT;

rmSync(OUT, { recursive: true, force: true });
mkdirSync(OUT, { recursive: true });

// 1) nový web do kořene; odkazy ven z koncept/ (../) míří na původní web
for (const name of readdirSync(NEW)) {
  if (name.endsWith('.md')) continue;
  cpSync(join(NEW, name), join(OUT, name), { recursive: true });
}
const walk = (d, o = []) => { for (const n of readdirSync(d)) { const p = join(d, n); statSync(p).isDirectory() ? walk(p, o) : o.push(p); } return o; };
for (const f of readdirSync(OUT).filter((n) => n.endsWith('.html')).map((n) => join(OUT, n))) {
  const html = readFileSync(f, 'utf8')
    .replace(/(href|src)="\.\.\//g, `$1="${OLD_DIR}/`)
    .replace(/https:\/\/legacyenterprises\.cz\/koncept\/index\.html/g, 'https://legent.cz/')
    .replace(/https:\/\/legacyenterprises\.cz\/koncept\//g, 'https://legent.cz/');
  writeFileSync(f, html);
}

// 2) původní web beze změny do /puvodni/ (odkazy v něm jsou relativní, takže fungují i tam)
mkdirSync(join(OUT, OLD_DIR));
for (const name of readdirSync(ROOT)) {
  if (skip(name)) continue;
  cpSync(join(ROOT, name), join(OUT, OLD_DIR, name), { recursive: true });
}
// stránky 404 původního webu mají absolutní cesty a GitHub Pages vrací jen kořenovou 404 (nová identita)
for (const p of ['404.html', 'legent/404.html']) rmSync(join(OUT, OLD_DIR, p), { force: true });
cpSync(join(ROOT, '.nojekyll'), join(OUT, '.nojekyll'));
if (existsSync(join(ROOT, '.well-known'))) cpSync(join(ROOT, '.well-known'), join(OUT, '.well-known'), { recursive: true });
cpSync(join(ROOT, 'CNAME'), join(OUT, 'CNAME'));

// 3) stránka 404 v nové identitě (absolutní cesty – GitHub Pages ji vrací pro jakoukoli adresu)
writeFileSync(join(OUT, '404.html'), `<!doctype html>
<html lang="cs">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Stránka nenalezena – Legacy Enterprises</title>
<meta name="robots" content="noindex">
<meta name="theme-color" content="#F6F5F1">
<link rel="icon" href="/img/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/koncept.css">
</head>
<body>
<header class="top">
  <a class="top__logo" href="/" aria-label="Legacy Enterprises – úvodní stránka">
    <img class="top__full" src="/img/legent-grafit.svg" alt="Legent – Legacy Enterprises" width="144" height="24">
    <img class="top__mark" src="/img/favicon.svg" alt="Legent – Legacy Enterprises" width="32" height="32">
  </a>
</header>
<main>
  <section class="hero">
    <div class="hero__copy">
      <p class="eyebrow">Chyba 404</p>
      <h1>Tahle stránka tu není.</h1>
      <p class="lead">Možná se přesunula při přechodu na nový web. Původní web najdete pod odkazem níže.</p>
      <div class="actions actions--center">
        <a class="btn" href="/">Na úvod</a>
        <a class="link" href="/${OLD_DIR}/">Původní web</a>
      </div>
    </div>
  </section>
</main>
</body>
</html>
`);

// 4) indexace (zatím vypnutá – otázka 3 v OPEN-QUESTIONS.md na Google Drive)
if (process.env.INDEX !== 'true') {
  const deny = 'User-agent: *\nDisallow: /\n';
  for (const p of ['robots.txt', `${OLD_DIR}/robots.txt`, `${OLD_DIR}/legent/robots.txt`]) writeFileSync(join(OUT, p), deny);
}

// 5) pojistka: hlavní stránka = nová identita
const home = readFileSync(join(OUT, 'index.html'), 'utf8');
const problems = [];
if (!/koncept\.css/.test(home) || !/koncept\.js/.test(home) || !/legent-grafit\.svg/.test(home)) problems.push('index.html není web v nové identitě (koncept.css/koncept.js/logo)');
if (/assets\/css\/site\.css/.test(home)) problems.push('index.html načítá styly staré identity (assets/css/site.css)');
if (!/href="puvodni\/index\.html"/.test(home)) problems.push('v patičce chybí odkaz „Původní web“ (puvodni/index.html)');
if (!existsSync(join(OUT, OLD_DIR, 'index.html'))) problems.push('chybí puvodni/index.html');
for (const f of walk(OUT)) {
  const rel = relative(OUT, f).split(sep).join('/');
  if (/(^|\/)(OPEN-QUESTIONS|ROADMAP|PREDANI|CLAUDE)\.md$/.test(rel) || /\.md$/.test(rel)) problems.push(`interní soubor ve veřejném webu: ${rel}`);
}
if (problems.length) { console.error('✗ pages: ' + problems.join('\n  ')); process.exit(1); }
console.log(`✓ pages: ${relative(ROOT, OUT) || OUT} – hlavní web = nová identita, původní web v /${OLD_DIR}/ (${walk(OUT).length} souborů)`);
