// Clean screenshots of the web app for the slides: the same saved run and person as the demo
// video (video/demo.html CFG), no cursor, no captions, at 2x for a sharp projector image.
//
//   node slides/tools/shots.mjs            -> slides/assets/app_*.png
//
// Needs Node 22+ and Chrome or Edge. Serves the repo root on a private port (no server needed).
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import http from 'node:http';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..');
const OUT = path.join(ROOT, 'slides', 'assets');
const RUN = '../runs/showcase_story.json';   // same run as the demo video
const PERSON = 'Wim De Neys';                 // same person the demo clicks
const W = 1440, H = 1000, SCALE = 2;
const sleep = ms => new Promise(r => setTimeout(r, ms));

const chrome = ['C:/Program Files/Google/Chrome/Application/chrome.exe',
  'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/usr/bin/google-chrome']
  .find(p => fs.existsSync(p));
if (!chrome) { console.error('Chrome or Edge not found'); process.exit(1); }

const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css',
  '.json': 'application/json', '.svg': 'image/svg+xml', '.png': 'image/png' };
const server = http.createServer((req, res) => {
  const p = decodeURIComponent(new URL(req.url, 'http://x').pathname);
  const f = path.join(ROOT, p);
  if (!f.startsWith(ROOT)) { res.writeHead(403); return res.end(); }
  fs.readFile(f, (e, b) => {
    if (e) { res.writeHead(404); return res.end(); }
    res.writeHead(200, { 'Content-Type': TYPES[path.extname(f).toLowerCase()] || 'application/octet-stream' });
    res.end(b);
  });
});
await new Promise(r => server.listen(0, '127.0.0.1', r));
const sport = server.address().port;

const udd = fs.mkdtempSync(path.join(os.tmpdir(), 'slides-shots-'));
const browser = spawn(chrome, ['--headless', '--remote-debugging-port=0', `--user-data-dir=${udd}`, '--hide-scrollbars',
  '--no-first-run', '--no-default-browser-check', 'about:blank'], { stdio: 'ignore' });
let port;
for (let i = 0; i < 150 && !port; i++) {
  try { port = fs.readFileSync(path.join(udd, 'DevToolsActivePort'), 'utf8').split('\n')[0].trim(); } catch { await sleep(100); }
}
const pages = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();
const ws = new WebSocket(pages.find(t => t.type === 'page').webSocketDebuggerUrl);
await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
let seq = 0;
const pending = new Map();
ws.onmessage = ev => {
  const m = JSON.parse(ev.data);
  if (m.id && pending.has(m.id)) { const { res, rej } = pending.get(m.id); pending.delete(m.id); m.error ? rej(new Error(m.error.message)) : res(m.result); }
};
const send = (method, params = {}) => new Promise((res, rej) => { const id = ++seq; pending.set(id, { res, rej }); ws.send(JSON.stringify({ id, method, params })); });
const evaluate = async expression => {
  const r = await send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true });
  if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text);
  return r.result.value;
};

await send('Page.enable');
await send('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: SCALE, mobile: false });
await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: 'light' }] });
await send('Page.navigate', { url: `http://127.0.0.1:${sport}/app/web/index.html?run=${encodeURIComponent(RUN)}&mode=supervisor&theme=light` });
for (let i = 0; i < 100 && !(await evaluate(`document.querySelectorAll('#map .pn').length > 0`).catch(() => false)); i++) await sleep(100);
await sleep(1200);                                          // let the map's entry animation settle

// Hide the source bar, then select the demo's person.
await evaluate(`(() => { const s = document.querySelector('.srcbar'); if (s) s.style.display = 'none'; })()`);
const clicked = await evaluate(`(() => {
  const g = [...document.querySelectorAll('#map .pn')].find(n => n.getAttribute('aria-label') === ${JSON.stringify(PERSON)});
  if (!g) return false;
  g.dispatchEvent(new MouseEvent('click', { bubbles: true })); return true; })()`);
if (!clicked) console.warn(`could not find ${PERSON} on the map; using the default selection`);
await sleep(900);

async function shot(name, selector, pad = 0) {
  const r = await evaluate(`(() => { const e = document.querySelector(${JSON.stringify(selector)}); if (!e) return null;
    const b = e.getBoundingClientRect(); return { x: b.left + scrollX, y: b.top + scrollY, w: b.width, h: b.height }; })()`);
  if (!r) { console.warn(`missing ${selector}`); return; }
  const clip = { x: Math.max(0, r.x - pad), y: Math.max(0, r.y - pad), width: r.w + 2 * pad, height: r.h + 2 * pad, scale: 1 };
  const { data } = await send('Page.captureScreenshot', { format: 'png', clip, captureBeyondViewport: true });
  fs.mkdirSync(OUT, { recursive: true });
  fs.writeFileSync(path.join(OUT, `${name}.png`), Buffer.from(data, 'base64'));
  console.log(`${name}.png  ${Math.round(clip.width * SCALE)}x${Math.round(clip.height * SCALE)}`);
}

await shot('app_map', '#res');
await shot('app_detail', '#detail');
await shot('app_team', '#team', 0);
await shot('app_aspects', '#chips');
await shot('app_stats', '#stats');

browser.kill();
server.close();
process.exit(0);
