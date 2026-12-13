#!/usr/bin/env node
// AI voice-over for a video page: one speech clip per beat, beat lengths fitted to the speech,
// one audio track, and the timing file render.mjs reads. Node 22+, ffmpeg; no npm packages.
//
//   node video/voice.mjs --list-voices                  ElevenLabs voices on your account
//   node video/voice.mjs --voice Brian --render         clips, track, timing, then the MP4
//   node video/voice.mjs --provider local --render      Windows placeholder voice, no key needed
//
// ElevenLabs reads the whole narration in ONE take (continuous delivery, no restarts between lines),
// with character timestamps; the take is cut at the pauses between lines and each line is laid on its
// beat. --per-line voices each line on its own instead (the old way; choppier).
//
// Options: --page demo.html   --provider elevenlabs|local   --voice <name or id>   --per-line
//          --model eleven_multilingual_v2   --speed 1.0   --stability 0.5   --style 0
//          --lead 0.3 (silence before each line)   --tail 0.5 (after it)   --render   --from/--to (passed on)
// The key is read from ELEVENLABS_API_KEY (environment or the repo's .env); it is never printed.
// Clips are cached in video/takes/tts/, so changing one line regenerates only that line.

import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import crypto from 'node:crypto';
import { spawnSync, spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(HERE, '..');
const argv = process.argv.slice(2);
const opt = (k, d) => { const i = argv.indexOf('--' + k); if (i < 0) return d; const v = argv[i + 1]; return v == null || v.startsWith('--') ? true : v; };
const die = m => { console.error(m); process.exit(1); };

const page = opt('page', 'demo.html');
const provider = opt('provider', 'elevenlabs');
const model = opt('model', 'eleven_multilingual_v2');
const speed = Number(opt('speed', 1.0));
const stability = Number(opt('stability', 0.45));
const similarity = Number(opt('similarity', 0.8));
const style = Number(opt('style', 0.15));
const MINK = Number(opt('min', 0.8));       // a beat never shrinks below this share of its default length
const LEAD = Number(opt('lead', provider === 'elevenlabs' && !opt('per-line', false) ? 0.1 : 0.3)), TAIL = Number(opt('tail', 0.5));
const base = path.basename(page, '.html');
const TAKES = path.join(HERE, 'takes');

// ---------- key ----------
function apiKey() {
  if (process.env.ELEVENLABS_API_KEY) return process.env.ELEVENLABS_API_KEY.trim();
  const env = path.join(ROOT, '.env');
  if (fs.existsSync(env)) {
    const m = fs.readFileSync(env, 'utf8').match(/^\s*ELEVENLABS_API_KEY\s*=\s*["']?([^"'\r\n]+)/m);
    if (m) return m[1].trim();
  }
  die('No ElevenLabs key. Add a line ELEVENLABS_API_KEY=... to the repo\'s .env (git-ignored), or run with --provider local.');
}
const XI = 'https://api.elevenlabs.io';
async function xi(pathname, init = {}) {
  for (let attempt = 0; ; attempt++) {
    const r = await fetch(XI + pathname, { ...init, headers: { 'xi-api-key': apiKey(), ...(init.headers || {}) } });
    if (r.ok) return r;
    const body = (await r.text()).slice(0, 400);
    if ((r.status === 429 || r.status >= 500) && attempt < 4) { await new Promise(s => setTimeout(s, 1500 * 2 ** attempt)); continue; }
    if (r.status === 401) die(`ElevenLabs refused the key (401). Check ELEVENLABS_API_KEY in .env. ${body}`);
    die(`ElevenLabs ${r.status} on ${pathname}: ${body}`);
  }
}
async function voices() { return (await (await xi('/v1/voices')).json()).voices || []; }

if (opt('list-voices', false)) {
  const vs = await voices();
  vs.sort((a, b) => (a.category || '').localeCompare(b.category || '') || a.name.localeCompare(b.name));
  for (const v of vs) {
    const l = v.labels || {};
    console.log(`${v.name.padEnd(34)} ${v.voice_id}  ${(v.category || '').padEnd(12)} ${[l.gender, l.age, l.accent, l.description || l.descriptive, l.use_case].filter(Boolean).join(', ')}`);
  }
} else await main();

// (no process.exit after a fetch: on Windows it can trip a libuv assertion while sockets close)
async function main() {

// ---------- narration from the page ----------
const html = fs.readFileSync(path.join(HERE, page), 'utf8');
const m = html.match(/const BEATS = (\[[\s\S]*?\n\]);/);
if (!m) die(`${page} has no BEATS list (only pages built like demo.html are supported).`);
const BEATS = vm.runInNewContext('(' + m[1] + ')');

// ---------- the voice ----------
let voiceId = null, voiceName = null;
if (provider === 'elevenlabs') {
  const want = opt('voice', null);
  if (want && /^[A-Za-z0-9]{20}$/.test(want)) { voiceId = want; voiceName = want; }
  else {
    const vs = await voices();
    const find = n => vs.find(v => v.name.toLowerCase() === n.toLowerCase()) || vs.find(v => v.name.toLowerCase().startsWith(n.toLowerCase()));
    const pick = want ? find(want) : ['Brian', 'Daniel', 'George', 'Alice', 'Sarah', 'Matilda'].map(find).find(Boolean);
    if (!pick) die(want ? `No voice called "${want}" on this account. See: node video/voice.mjs --list-voices` : 'No default voice found; pass --voice (see --list-voices).');
    voiceId = pick.voice_id; voiceName = pick.name;
  }
} else if (provider === 'local') {
  voiceName = opt('voice', 'Microsoft Zira Desktop');
} else die(`Unknown provider: ${provider}`);

const settings = provider === 'elevenlabs'
  ? { model, voice_settings: { stability, similarity_boost: similarity, style, use_speaker_boost: true, speed } }
  : { rate: Math.round((speed - 1) * 10) };
const tag = provider === 'elevenlabs' ? `el-${voiceId}-${model}` : `local-${voiceName.replace(/\W+/g, '_')}`;
const CLIPS = path.join(TAKES, 'tts', tag);
fs.mkdirSync(CLIPS, { recursive: true });

async function speak(text, prev, next, file) {
  if (provider === 'elevenlabs') {
    const r = await xi(`/v1/text-to-speech/${voiceId}?output_format=mp3_44100_128`, {
      method: 'POST', headers: { 'content-type': 'application/json', accept: 'audio/mpeg' },
      body: JSON.stringify({ text, model_id: model, voice_settings: settings.voice_settings, seed: 7,
        ...(prev ? { previous_text: prev } : {}), ...(next ? { next_text: next } : {}) })
    });
    fs.writeFileSync(file, Buffer.from(await r.arrayBuffer()));
  } else {
    const txt = file + '.txt'; fs.writeFileSync(txt, text, 'utf8');
    const ps = `Add-Type -AssemblyName System.Speech; $s = New-Object System.Speech.Synthesis.SpeechSynthesizer; ` +
      `$s.SelectVoice('${voiceName.replace(/'/g, "''")}'); $s.Rate = ${settings.rate}; $s.SetOutputToWaveFile('${file.replace(/'/g, "''")}'); ` +
      `$s.Speak([IO.File]::ReadAllText('${txt.replace(/'/g, "''")}')); $s.Dispose()`;
    const r = spawnSync('powershell', ['-NoProfile', '-Command', ps], { encoding: 'utf8' });
    fs.rmSync(txt, { force: true });
    if (r.status !== 0 || !fs.existsSync(file)) die(`Local voice failed: ${r.stderr || r.stdout}`);
  }
}
const seconds = f => Number(spawnSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], { encoding: 'utf8' }).stdout.trim());

// ---------- clips ----------
const ext = provider === 'elevenlabs' ? 'mp3' : 'wav';
const rows = [];
let made = 0, chars = 0;
const single = provider === 'elevenlabs' && !opt('per-line', false);
if (single) {
  // one take of the whole narration, with per-character timestamps
  const lines = BEATS.map(b => (b.say || '').trim());
  const text = lines.filter(Boolean).join(' ');
  const key = crypto.createHash('sha1').update(JSON.stringify(['take', text, voiceId, settings])).digest('hex').slice(0, 12);
  const file = path.join(CLIPS, `take-${key}.mp3`), alignFile = path.join(CLIPS, `take-${key}.json`);
  if (!fs.existsSync(file) || !fs.existsSync(alignFile)) {
    process.stdout.write(`  voicing the whole narration in one take (${text.length} characters)…`);
    const r = await xi(`/v1/text-to-speech/${voiceId}/with-timestamps?output_format=mp3_44100_128`, {
      method: 'POST', headers: { 'content-type': 'application/json' },
      body: JSON.stringify({ text, model_id: model, voice_settings: settings.voice_settings, seed: 7 })
    });
    const j = await r.json();
    fs.writeFileSync(file, Buffer.from(j.audio_base64, 'base64'));
    fs.writeFileSync(alignFile, JSON.stringify({ text, alignment: j.alignment, normalized_alignment: j.normalized_alignment }));
    made = 1; chars = text.length; console.log(' ok');
  }
  const al = JSON.parse(fs.readFileSync(alignFile, 'utf8')).alignment;
  const A = al.characters.join(''), st = al.character_start_times_seconds, en = al.character_end_times_seconds;
  const total = seconds(file);
  // where each line starts and ends in the take
  let pos = 0;
  const spans = lines.map(line => {
    if (!line) return null;
    let i = A.indexOf(line, pos);
    if (i < 0) i = A.indexOf(line.slice(0, 16), pos);
    if (i < 0) die(`Could not find this line in the take's timestamps: "${line}"`);
    const j = Math.min(A.length - 1, i + line.length - 1);
    pos = j + 1;
    let e = 0; for (let x = i; x <= j; x++) e = Math.max(e, en[x]);
    return { a: st[i], b: e };
  });
  // cut halfway through each pause, so every piece keeps its own breath
  const spoken = spans.map((s, i) => s ? i : -1).filter(i => i >= 0);
  const cut = {};
  spoken.forEach((i, n) => {
    const prev = spoken[n - 1], next = spoken[n + 1];
    const from = prev == null ? 0 : (spans[prev].b + spans[i].a) / 2;
    const to = next == null ? total : (spans[i].b + spans[next].a) / 2;
    cut[i] = { from, to };
  });
  const isLast = i => i === BEATS.length - 1;
  BEATS.forEach((b, i) => {
    const c = cut[i];
    if (!c) { rows.push({ id: b.id, def: b.dur, dur: b.dur, clip: null, speech: 0 }); return; }
    const len = c.to - c.from, speech = spans[i].b - spans[i].a;
    const dur = Math.max(b.dur * MINK, +(LEAD + len + (isLast(i) ? TAIL : 0.1)).toFixed(3));
    rows.push({ id: b.id, def: b.dur, dur, clip: file, from: c.from, to: c.to, speech });
  });
  console.log(`${made ? '1 new take' : 'Take from cache'}${made ? ` (${chars} characters sent)` : ''}, ${total.toFixed(1)} s. Voice: ${voiceName}, ${model}.`);
}
for (let i = 0; i < BEATS.length && !single; i++) {
  const b = BEATS[i], text = (b.say || '').trim();
  if (!text) { rows.push({ id: b.id, def: b.dur, dur: b.dur, clip: null, speech: 0 }); continue; }
  const prev = (BEATS[i - 1] || {}).say || '', next = (BEATS[i + 1] || {}).say || '';
  const key = crypto.createHash('sha1').update(JSON.stringify([text, prev, next, settings])).digest('hex').slice(0, 12);
  const file = path.join(CLIPS, `${b.id}-${key}.${ext}`);
  if (!fs.existsSync(file)) { process.stdout.write(`  voicing ${b.id}…`); await speak(text, prev, next, file); made++; chars += text.length; console.log(' ok'); }
  const speech = seconds(file);
  // the beat fits the line; its moves stretch or shrink with it (never below 80% of the default)
  const dur = Math.max(b.dur * 0.8, +(LEAD + speech + (b.id === BEATS.at(-1).id ? TAIL * 2 : TAIL)).toFixed(3));
  rows.push({ id: b.id, def: b.dur, dur, clip: file, speech });
}
if (!single) console.log(`${made} new clip(s) (${chars} characters sent), ${rows.length - made} from cache. Voice: ${voiceName}${provider === 'elevenlabs' ? `, ${model}` : ' (local placeholder)'}.`);

// ---------- one track, laid out on the beats ----------
const inputs = [], parts = [];
let k = 0;
rows.forEach((r, i) => {
  if (r.clip) {
    inputs.push('-i', r.clip);
    const cutIt = r.from != null
      ? `atrim=start=${r.from.toFixed(4)}:end=${r.to.toFixed(4)},asetpts=N/SR/TB,afade=t=in:d=0.02,afade=t=out:st=${Math.max(0, r.to - r.from - 0.03).toFixed(4)}:d=0.03,` : '';
    parts.push(`[${k++}:a]aformat=sample_fmts=fltp:sample_rates=44100:channel_layouts=stereo,${cutIt}adelay=${Math.round(LEAD * 1000)}:all=1,apad,atrim=0:${r.dur},asetpts=N/SR/TB[b${i}]`);
  } else parts.push(`anullsrc=r=44100:cl=stereo,atrim=0:${r.dur},asetpts=N/SR/TB[b${i}]`);
});
const graph = parts.join(';') + ';' + rows.map((_, i) => `[b${i}]`).join('') +
  `concat=n=${rows.length}:v=0:a=1,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=44100[out]`;
const tag2 = provider === 'elevenlabs' ? 'ai' : 'local';
const track = path.join(TAKES, `voice_${base}_${tag2}.wav`);
const timing = path.join(TAKES, `timing_${base}_${tag2}.json`);
const ff = spawnSync('ffmpeg', ['-v', 'error', '-y', ...inputs, '-filter_complex', graph, '-map', '[out]', '-ac', '2', track], { encoding: 'utf8' });
if (ff.status !== 0) die(`ffmpeg failed: ${ff.stderr}`);
fs.writeFileSync(timing, JSON.stringify({ page: base, source: 'voice.mjs', provider, voice: voiceName, model: provider === 'elevenlabs' ? model : null,
  cues: rows.map(r => ({ scene: r.id, beat: 0, dur: r.dur })) }, null, 1));

let t = 0;
console.log('\n beat        start   length  speech  (default)');
for (const r of rows) {
  const k = r.dur / r.def, flag = k > 1.3 ? `  ← moves ${k.toFixed(2)}× slower; shorten the line?` : '';
  console.log(` ${r.id.padEnd(10)} ${t.toFixed(1).padStart(6)}  ${r.dur.toFixed(1).padStart(6)}  ${r.speech.toFixed(1).padStart(6)}  (${r.def})${flag}`);
  t += r.dur;
}
console.log(`\nTotal ${t.toFixed(1)} s.\n  track:  ${path.relative(ROOT, track)}\n  timing: ${path.relative(ROOT, timing)}`);

if (opt('render', false)) {
  const out = path.join(HERE, 'out', `${base}_${tag2}.mp4`);
  const pass = ['from', 'to', 'fps'].flatMap(o => opt(o, null) != null ? ['--' + o, String(opt(o))] : []);
  const args = [path.join(HERE, 'render.mjs'), '--page', page, '--timing', timing, '--audio', track, '--out', out, ...pass];
  console.log(`\nRendering → ${path.relative(ROOT, out)}`);
  const p = spawn(process.execPath, args, { stdio: 'inherit' });
  p.on('exit', c => { process.exitCode = c ?? 1; });
}
}
