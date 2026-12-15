// Kontrola webu tak, jak ho uvidí návštěvník legent.cz (GitHub Pages):
// sestaví ho tools/pages.mjs do dočasné složky a ověří, že
//  1) hlavní stránka je NOVÁ identita (šipka, logo LEGENT) a odkazuje na původní web jen v patičce,
//  2) všechny interní odkazy a zdroje (href/src, url() v CSS) ve sestaveném webu existují,
//  3) v prohlížeči se kořen, případová studie, /puvodni/ a 404 načtou bez chyb.
import { execFileSync } from 'node:child_process';
import { createServer } from 'node:http';
import { readFileSync, readdirSync, statSync, existsSync, mkdtempSync, rmSync } from 'node:fs';
import { readFile, stat } from 'node:fs/promises';
import { join, dirname, extname, normalize, relative, sep, posix } from 'node:path';
import { tmpdir } from 'node:os';
import { fileURLToPath } from 'node:url';
import { chromium } from '../tools/pw.mjs';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const OUT = mkdtempSync(join(tmpdir(), 'pages-'));
execFileSync('node', [join(ROOT, 'tools/pages.mjs'), OUT], { stdio: 'inherit' });

const fails = [];
const walk = (d, o = []) => { for (const n of readdirSync(d)) { const p = join(d, n); statSync(p).isDirectory() ? walk(p, o) : o.push(p); } return o; };
const files = walk(OUT);

// 2) statická kontrola odkazů (pravidla GitHub Pages: /x → x.html, /dir/ → dir/index.html)
const exists = (p) => existsSync(p) && statSync(p).isFile();
const resolves = (abs) => exists(abs) || exists(abs + '.html') || exists(join(abs, 'index.html'));
for (const f of files.filter((p) => /\.(html|css)$/.test(p))) {
  const rel = relative(OUT, f).split(sep).join('/');
  const txt = readFileSync(f, 'utf8');
  const refs = /\.css$/.test(f)
    ? [...txt.matchAll(/url\(\s*['"]?([^'")]+)['"]?\s*\)/g)].map((m) => m[1])
    : [...txt.matchAll(/\s(?:href|src)="([^"]+)"/g)].map((m) => m[1]);
  for (let r of refs) {
    r = decodeURIComponent(r);
    if (/^(https?:|mailto:|tel:|data:|javascript:|#|\?)/.test(r)) continue;
    r = r.split('#')[0].split('?')[0];
    if (!r) continue;
    const target = r.startsWith('/') ? join(OUT, r) : join(OUT, posix.dirname(rel), r);
    // záložní .woff za .woff2 (prohlížeče ho nestahují) – v původním webu chybí, nevadí
    if (/\.woff$/.test(r) && txt.includes(posix.basename(r) + '2')) continue;
    if (!resolves(target)) fails.push(`${rel}: rozbitý odkaz → ${r}`);
  }
}

// 1) + 3) prohlížeč
const TYPES = { '.html': 'text/html; charset=utf-8', '.css': 'text/css', '.js': 'text/javascript', '.svg': 'image/svg+xml',
  '.png': 'image/png', '.woff2': 'font/woff2', '.json': 'application/json', '.webmanifest': 'application/manifest+json', '.xml': 'application/xml' };
const tryFile = async (p) => { try { return (await stat(p)).isFile() ? p : null; } catch { return null; } };
const server = createServer(async (req, res) => {
  const path = normalize(decodeURIComponent(new URL(req.url, 'http://x').pathname));
  const base = join(OUT, path);
  const file = (path.endsWith('/') && await tryFile(join(base, 'index.html'))) || await tryFile(base) || await tryFile(base + '.html');
  if (!file) { res.writeHead(404, { 'content-type': TYPES['.html'] }).end(await readFile(join(OUT, '404.html'))); return; }
  res.writeHead(200, { 'content-type': TYPES[extname(file)] || 'application/octet-stream' }).end(await readFile(file));
});
await new Promise((r) => server.listen(0, '127.0.0.1', r));
const base = `http://127.0.0.1:${server.address().port}`;
const browser = await chromium.launch();
for (const [path, want] of [['/', 'new'], ['/pripadova-studie.html', 'new'], ['/venture-studio.html', 'new'],
  ['/neexistuje', '404'], ['/puvodni/', 'old'], ['/puvodni/legent/', 'any']]) {
  const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });
  const errs = [];
  page.on('pageerror', (e) => errs.push(e.message));
  page.on('response', (r) => { if (r.status() >= 400 && !r.url().endsWith('/neexistuje')) errs.push(`${r.status()} ${r.url().replace(base, '')}`); });
  const res = await page.goto(base + path, { waitUntil: 'load' });
  await page.waitForTimeout(200);
  const info = await page.evaluate(() => ({
    newId: !!document.querySelector('link[href$="koncept.css"]'),
    oldId: !!document.querySelector('link[href$="assets/css/site.css"]'),
    oldLink: [...document.querySelectorAll('footer a')].some((a) => /Původní web/.test(a.textContent) && /puvodni\/(index\.html)?$/.test(a.getAttribute('href'))),
  }));
  if (want === '404' ? res.status() !== 404 : res.status() !== 200) fails.push(`${path}: HTTP ${res.status()}`);
  if ((want === 'new' || want === '404') && (!info.newId || info.oldId)) fails.push(`${path}: není v nové identitě`);
  if (want === 'new' && !info.oldLink) fails.push(`${path}: v patičce chybí odkaz „Původní web“`);
  if (want === 'old' && !info.oldId) fails.push(`${path}: původní web se nenačetl`);
  errs.forEach((e) => fails.push(`${path}: ${e}`));
  await page.close();
}
await browser.close(); server.close();
rmSync(OUT, { recursive: true, force: true });

if (fails.length) { console.error('✗ Pages chyby:\n  ' + fails.join('\n  ')); process.exit(1); }
console.log(`✓ Pages: hlavní web v nové identitě, původní v /puvodni/, odkazy v ${files.length} souborech v pořádku`);
