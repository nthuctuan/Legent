// Mobil 390 px: vypíše prvky, které přesahují vpravo za okno (mimo vrstvu šipky). Prázdný seznam = OK.
// node tools/koncept/overflow.mjs
import { chromium } from '../pw.mjs';
import { startServer } from '../serve.mjs';
const server = await startServer(0); const base = `http://127.0.0.1:${server.address().port}/koncept/`;
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 390, height: 844 } });
await p.goto(base); await p.waitForTimeout(800);
console.log(await p.evaluate(() => [...document.querySelectorAll('body *')].filter(e => e.getBoundingClientRect().right > innerWidth + 0.5 && !e.closest('.arrow')).map(e => e.className + '|' + e.textContent.trim().slice(0,30) + '|' + e.parentElement.className + ' ' + Math.round(e.getBoundingClientRect().right)).slice(0, 15)));
await b.close(); server.close();
