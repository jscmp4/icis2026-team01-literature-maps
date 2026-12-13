// Render every slide of slides/index.html to a 1920x1080 PNG (for checking, and as a fallback).
//
//   node slides/tools/snap.mjs [deck.html]      -> slides/out/snap/01.png ...
//
// Needs Node 22+ and Chrome or Edge. Serves the repo root on a private port.
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import http from 'node:http';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..');
const DECK = process.argv[2] || 'slides/index.html';
const OUT = path.join(ROOT, 'slides', 'out', 'snap');
const sleep = ms => new Promise(r => setTimeout(r, ms));
const chrome = ['C:/Program Files/Google/Chrome/Application/chrome.exe',
  'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/usr/bin/google-chrome'].find(p => fs.existsSync(p));
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json',
  '.svg': 'image/svg+xml', '.png': 'image/png', '.mp4': 'video/mp4' };
const server = http.createServer((req, res) => {
  const f = path.join(ROOT, decodeURIComponent(new URL(req.url, 'http://x').pathname));
  if (!f.startsWith(ROOT)) { res.writeHead(403); return res.end(); }
  fs.readFile(f, (e, b) => { if (e) { res.writeHead(404); return res.end(); }
    res.writeHead(200, { 'Content-Type': TYPES[path.extname(f).toLowerCase()] || 'application/octet-stream' }); res.end(b); });
});
await new Promise(r => server.listen(0, '127.0.0.1', r));
const udd = fs.mkdtempSync(path.join(os.tmpdir(), 'slides-snap-'));
const browser = spawn(chrome, ['--headless', '--remote-debugging-port=0', `--user-data-dir=${udd}`, '--hide-scrollbars',
  '--mute-audio', '--autoplay-policy=no-user-gesture-required', '--no-first-run', 'about:blank'], { stdio: 'ignore' });
let port;
for (let i = 0; i < 150 && !port; i++) { try { port = fs.readFileSync(path.join(udd, 'DevToolsActivePort'), 'utf8').split('\n')[0].trim(); } catch { await sleep(100); } }
const pages = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();
const ws = new WebSocket(pages.find(t => t.type === 'page').webSocketDebuggerUrl);
await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
let seq = 0; const pending = new Map();
ws.onmessage = ev => { const m = JSON.parse(ev.data); if (m.id && pending.has(m.id)) { const { res, rej } = pending.get(m.id); pending.delete(m.id); m.error ? rej(new Error(m.error.message)) : res(m.result); } };
const send = (method, params = {}) => new Promise((res, rej) => { const id = ++seq; pending.set(id, { res, rej }); ws.send(JSON.stringify({ id, method, params })); });
const evaluate = async expression => { const r = await send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true }); return r.result.value; };

await send('Page.enable');
await send('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
await send('Page.navigate', { url: `http://127.0.0.1:${server.address().port}/${DECK}?print#1` });
for (let i = 0; i < 100 && !(await evaluate('!!window.__deck').catch(() => false)); i++) await sleep(100);
await sleep(800);
const n = await evaluate('window.__deck.count');
fs.mkdirSync(OUT, { recursive: true });
for (let i = 0; i < n; i++) {
  await evaluate(`window.__deck.show(${i})`);
  await sleep(i === 5 ? 2500 : 700);                       // the demo slide: let a frame of the video appear
  const { data } = await send('Page.captureScreenshot', { format: 'png' });
  const f = path.join(OUT, `${String(i + 1).padStart(2, '0')}.png`);
  fs.writeFileSync(f, Buffer.from(data, 'base64'));
  console.log(path.relative(ROOT, f));
}
browser.kill(); server.close(); process.exit(0);
