// Hodiny v Kontaktu: ručička se posouvá o 6° za sekundu a po návratu do sekce začíná znovu od nuly.
// node tools/koncept/tick.mjs
import { chromium } from '../pw.mjs';
import { startServer } from '../serve.mjs';
const server = await startServer(0); const base = `http://127.0.0.1:${server.address().port}/koncept/`;
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1440, height: 900 } });
await p.goto(base); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(500);
const hand = () => p.evaluate(() => document.querySelector('.arrow__body').getAttribute('d').split('M')[1].slice(0, 40));
await p.evaluate(() => scrollTo({ top: document.documentElement.scrollHeight, behavior: 'instant' }));
for (let i = 0; i < 4; i++) { await p.waitForTimeout(1300); console.log('t', i, await hand()); }
await p.evaluate(() => scrollTo({ top: document.querySelector('#otazky').offsetTop, behavior: 'instant' })); await p.waitForTimeout(600);
await p.evaluate(() => scrollTo({ top: document.documentElement.scrollHeight, behavior: 'instant' })); await p.waitForTimeout(400);
console.log('after re-enter', await hand());
await p.waitForTimeout(1300); console.log('+1.3s', await hand());
await b.close(); server.close();
