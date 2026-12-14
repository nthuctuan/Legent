// Sada snímků celé stránky koncept/ (kontrola průběhu šipky) + chyby JS a vodorovné přetečení.
// node tools/koncept/sheet.mjs OUT [šířka=1440] [výška=900] [počet=24] [scrolly,oddělené,čárkou]
// → OUT-00.png … ; přehled: python3 tools/koncept/montage.py OUT 6 0.25
import { chromium } from '../pw.mjs';
import { startServer } from '../serve.mjs';
const [out, W, H, N] = [process.argv[2], +process.argv[3] || 1440, +process.argv[4] || 900, +process.argv[5] || 24];
const server = await startServer(0); const base = `http://127.0.0.1:${server.address().port}/koncept/`;
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: W, height: H } });
const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => m.type()==='error' && errs.push(m.text()));
await p.goto(base); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(800);
const DH = await p.evaluate(() => document.documentElement.scrollHeight);
const stops = process.argv[6] ? process.argv[6].split(',').map(Number) : Array.from({length:N},(_,i)=>Math.round((DH-H)*i/(N-1)));
let i=0;
for (const y of stops) {
  await p.evaluate(y => window.scrollTo({top:y, behavior:'instant'}), y); await p.waitForTimeout(700);
  await p.screenshot({ path: `${out}-${String(i++).padStart(2,'0')}.png` });
}
console.log('H', DH, 'errors', errs, 'sw', await p.evaluate(() => document.documentElement.scrollWidth - innerWidth));
await b.close(); server.close();
