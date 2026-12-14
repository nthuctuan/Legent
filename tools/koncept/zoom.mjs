// Detail jedné části stránky po malých krocích scrollu.
// node tools/koncept/zoom.mjs OUT šířka výška 'selektor:od:do:n'  (od/do v násobcích výšky okna od začátku sekce, n ≥ 2)
// např. node tools/koncept/zoom.mjs /tmp/gen 1440 900 '#rozvoj:0:1.2:12'
import { chromium } from '../pw.mjs';
import { startServer } from '../serve.mjs';
const [out, W, H, spec] = [process.argv[2], +process.argv[3], +process.argv[4], process.argv[5]];
const server = await startServer(0); const base = `http://127.0.0.1:${server.address().port}/koncept/`;
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: W, height: H } });
const errs = []; p.on('pageerror', e => errs.push(e.message));
await p.goto(base); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(600);
// spec: "sel:from:to:n" – scroll from section top + from*vh .. to*vh
const [sel, a, z, n] = spec.split(':');
const top = await p.evaluate(s => document.querySelector(s).getBoundingClientRect().top + scrollY, sel);
for (let i = 0; i < +n; i++) {
  const y = Math.round(top + (+a + (+z - +a) * i / (+n - 1)) * H);
  await p.evaluate(y => window.scrollTo({ top: y, behavior: 'instant' }), y); await p.waitForTimeout(500);
  await p.screenshot({ path: `${out}-${String(i).padStart(2, '0')}.png` });
}
console.log('errors', errs); await b.close(); server.close();
