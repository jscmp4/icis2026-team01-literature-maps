#!/usr/bin/env node
// Render video/pitch.html to an MP4, one frame at a time, with headless Chrome and ffmpeg.
// No npm packages: Node 22+ (built-in fetch and WebSocket), Chrome or Edge, ffmpeg on PATH.
//
//   node video/render.mjs --part intro
//   node video/render.mjs --part intro --timing video/takes/timing_intro.json --audio video/takes/voice_intro.webm
//
// Options: --part all|intro|outro  --fps 30  --out file.mp4  --timing take.json  --audio voice.webm
//          --cap (burn in captions)  --from s  --to s  (render a slice to check it)  --chrome path
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const argv = process.argv.slice(2);
const opt = (name, def) => {
  const i = argv.indexOf('--' + name);
  if (i < 0) return def;
  const v = argv[i + 1];
  return v != null && !v.startsWith('--') ? v : true;
};
const sleep = ms => new Promise(r => setTimeout(r, ms));
const die = msg => { console.error(msg); process.exit(1); };

const part = opt('part', 'all');
const fps = +opt('fps', 30);
const timing = opt('timing', null);
const audio = opt('audio', null);
const cap = !!opt('cap', false);
const from = +opt('from', 0);
const to = opt('to', null);
const out = path.resolve(opt('out', path.join(HERE, 'out', `${part}${timing ? '' : '_default'}.mp4`)));
const chrome = opt('chrome', null) || [
  'C:/Program Files/Google/Chrome/Application/chrome.exe',
  'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser'].find(p => fs.existsSync(p));
if (!chrome) die('Chrome or Edge not found: pass --chrome <path>');
if (timing && !fs.existsSync(timing)) die(`No timing file: ${timing}`);
if (audio && audio !== true && !fs.existsSync(audio)) die(`No audio file: ${audio}`);
fs.mkdirSync(path.dirname(out), { recursive: true });

// 1. Headless browser with a DevTools port
const udd = fs.mkdtempSync(path.join(os.tmpdir(), 'pitch-render-'));
const browser = spawn(chrome, ['--headless', '--remote-debugging-port=0', `--user-data-dir=${udd}`, '--hide-scrollbars',
  '--mute-audio', '--force-device-scale-factor=1', '--window-size=1920,1080', '--no-first-run', '--no-default-browser-check',
  'about:blank'], { stdio: 'ignore' });
let port;
for (let i = 0; i < 150 && !port; i++) {
  try { port = fs.readFileSync(path.join(udd, 'DevToolsActivePort'), 'utf8').split('\n')[0].trim(); } catch { await sleep(100); }
}
if (!port) { browser.kill(); die('Chrome did not open a DevTools port'); }

// 2. A tiny DevTools Protocol client
const pages = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();
const ws = new WebSocket(pages.find(t => t.type === 'page').webSocketDebuggerUrl);
await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
let seq = 0;
const pending = new Map(), waiters = [];
ws.onmessage = ev => {
  const m = JSON.parse(ev.data);
  if (m.id && pending.has(m.id)) {
    const { res, rej } = pending.get(m.id); pending.delete(m.id);
    m.error ? rej(new Error(m.error.message)) : res(m.result);
  } else if (m.method) {
    for (const w of [...waiters]) if (w.method === m.method) { waiters.splice(waiters.indexOf(w), 1); w.res(m.params); }
  }
};
const send = (method, params = {}) => new Promise((res, rej) => {
  const id = ++seq; pending.set(id, { res, rej }); ws.send(JSON.stringify({ id, method, params }));
});
const once = method => new Promise(res => waiters.push({ method, res }));
const evaluate = async expression => {
  const r = await send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true });
  if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text);
  return r.result.value;
};

// 3. Load the page at 1920×1080
await send('Page.enable');
await send('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
const url = pathToFileURL(path.join(HERE, 'pitch.html')).href + `?render=1&part=${encodeURIComponent(part)}${cap ? '&cap=1' : ''}`;
const loaded = once('Page.loadEventFired');
await send('Page.navigate', { url });
await loaded;
for (let i = 0; i < 100 && !(await evaluate('window.__ready === true')); i++) await sleep(100);
if (timing) await evaluate(`__setTiming(${fs.readFileSync(timing, 'utf8')})`);
const total = await evaluate('__duration()');
const end = to != null ? Math.min(+to, total) : total;
const frames = Math.max(1, Math.round((end - from) * fps));
console.log(`${part}: ${total.toFixed(1)} s timeline, rendering ${from}–${end.toFixed(1)} s = ${frames} frames → ${out}`);

// 4. Frames → ffmpeg (H.264, plus the voice if given)
const ff = ['-y', '-hide_banner', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-'];
if (audio) ff.push('-ss', String(from), '-i', path.resolve(audio));
ff.push('-map', '0:v');
if (audio) ff.push('-map', '1:a', '-c:a', 'aac', '-b:a', '192k', '-af', 'apad');
ff.push('-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', String(fps),
  '-t', (frames / fps).toFixed(3), '-movflags', '+faststart', out);
const enc = spawn('ffmpeg', ff, { stdio: ['pipe', 'inherit', 'inherit'] });
const encDone = new Promise(r => enc.on('close', r));

const t0 = Date.now();
for (let f = 0; f < frames; f++) {
  await evaluate(`__seek(${(from + f / fps).toFixed(5)})`);
  const { data } = await send('Page.captureScreenshot', { format: 'jpeg', quality: 94 });
  if (!enc.stdin.write(Buffer.from(data, 'base64'))) await new Promise(r => enc.stdin.once('drain', r));
  if (f % fps === 0) process.stdout.write(`\r  ${(f / fps).toFixed(0)} / ${(frames / fps).toFixed(0)} s`);
}
enc.stdin.end();
const code = await encDone;
ws.close(); browser.kill();
await sleep(300);
try { fs.rmSync(udd, { recursive: true, force: true }); } catch { /* Chrome may still hold a file */ }
if (code !== 0) die(`\nffmpeg exited with ${code}`);
console.log(`\rDone in ${((Date.now() - t0) / 1000).toFixed(0)} s: ${out}`);
