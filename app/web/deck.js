/* Scholar finder: shortlist deck (deck.html). One person at a time from a RunResult
   (app/CONTRACT.md): shortlist them or set them aside, watch the aspect coverage fill, and get a
   backup when setting someone aside leaves their aspect uncovered (DP3).
   The order is the pipeline's; this page never re-ranks. Bands and conflicts only filter.
   Classic script, no library, works from a static server and offline. */
'use strict';
(() => {
const $ = id => document.getElementById(id);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const Q = new URLSearchParams(location.search);
const API = (Q.get('api') || '').replace(/\/+$/, '');
const MODES = ['supervisor', 'reviewer', 'collaborator'];
const BAND = { early: 'Early career', mid: 'Mid career', senior: 'Senior' };
const FUTURE = { supervisor: 'Your future supervisor', collaborator: 'Your future collaborator' };
const OPEN_TO = { supervisor: 'Open to a new PhD student', collaborator: 'Open to a new co-author' };
const LIMIT = 110; // px of drag that counts as a choice
const root = document.documentElement;
const reduced = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
const plural = (n, one, many) => `${n} ${n === 1 ? one : (many || one + 's')}`;
const trunc = (s, n) => { s = String(s ?? ''); return s.length > n ? s.slice(0, n - 1).trimEnd() + '…' : s; };
const safeUrl = u => (typeof u === 'string' && /^https?:\/\//i.test(u) ? u : null);
const yr = s => { const m = /^(\d{4})/.exec(String(s || '')); return m ? +m[1] : null; };

let D = null; // the loaded run, indexed
const S = {
  mode: 'reviewer', view: 'loading', src: '',
  queue: [],   // cards still to see: {id, team?, backup?: aspect id, for?: person id, via?: 'alt'|'top'}
  hist: [],    // choices so far: {id, choice: 'yes'|'no', item, before: queue before the choice}
  open: false, // seniority evidence open on the current card
  busy: false, copyFail: '',
};

/* ---------- index a run ---------- */
function index(run) {
  if (!run || typeof run !== 'object' || !Array.isArray(run.aspects) || !Array.isArray(run.people)) throw new Error('this is not a run result (no aspects or people)');
  const d = { run };
  d.aspects = run.aspects.filter(a => a && a.id);
  d.slot = {}; d.A = {};
  d.aspects.forEach((a, i) => { d.slot[a.id] = (i % 6) + 1; d.A[a.id] = a; a.label = a.label || a.id; });
  d.P = {};
  for (const p of run.people) {
    if (!p || !p.id) continue;
    p.fit = p.fit && typeof p.fit === 'object' ? p.fit : {};
    p.evidence = Array.isArray(p.evidence) ? p.evidence : [];
    p.name = p.name || p.id;
    d.P[p.id] = p;
  }
  // Aspects a person covers, in the order the user sees them.
  d.covers = p => {
    const ids = Array.isArray(p.aspects_covered) && p.aspects_covered.length ? p.aspects_covered : Object.keys(p.fit).filter(k => p.fit[k] > 0);
    return d.aspects.map(a => a.id).filter(id => ids.includes(id));
  };
  d.best = p => { let b = null, f = 0; for (const a of d.aspects) { const v = p.fit[a.id] || 0; if (v > f) { f = v; b = a.id; } } return b; };
  d.top = {};
  for (const a of d.aspects) {
    let ids = run.top && Array.isArray(run.top[a.id]) ? run.top[a.id] : null;
    // Older runs without `top`: the contract's rule (fit decides the order).
    if (!ids) ids = Object.values(d.P).filter(p => p.fit[a.id] > 0).sort((x, y) => y.fit[a.id] - x.fit[a.id]).map(p => p.id);
    d.top[a.id] = ids.filter(id => d.P[id]);
  }
  d.teams = run.teams || {};
  const ctx = run.context || {};
  d.subs = new Set((ctx.submitting_authors || []).map(x => x && x.id).filter(Boolean));
  d.paths = run.paths || {};
  d.year = yr((run.stats || {}).openalex_date) || yr(run.created) || new Date().getFullYear();
  d.cut = Object.assign({ early_below_years: 8, senior_from_years: 15 }, (run.settings || {}).band_cutoffs || {});
  return d;
}
const vars = aid => { const k = D.slot[aid]; return k ? `--c:var(--a${k}c);--t:var(--a${k}t);--s:var(--a${k}s)` : '--c:var(--line2);--t:var(--muted);--s:var(--soft)'; };
const label = aid => (D.A[aid] && D.A[aid].label) || aid;
const team = m => { const t = D.teams[m] || {}; return { members: (t.members || []).filter(id => D.P[id]), covers: t.covers || {}, early_pick: t.early_pick || null }; };
function oaUrl(p) { return safeUrl(p.openalex_url) || (!D.run.sample && /^A\d+$/.test(p.id) ? 'https://openalex.org/' + p.id : null); }
function paperUrl(e) {
  const doi = typeof e.doi === 'string' ? (/^10\./.test(e.doi) ? 'https://doi.org/' + e.doi : e.doi) : null;
  const u = safeUrl(doi);
  if (u) return { url: u, kind: 'DOI' };
  if (!D.run.sample && e.work_id && /^W\d+$/.test(e.work_id)) return { url: 'https://openalex.org/' + e.work_id, kind: 'OpenAlex' };
  return null;
}

/* ---------- role filter and deck order ---------- */
// Why a person is left out in this role ('' = in). Filters only; never an order.
function outReason(p, m) {
  if (D.subs.has(p.id) || p.kind === 'submitting_author') return 'sub';
  if (m === 'supervisor' && p.band === 'early') return 'early';
  if (m === 'reviewer' && p.conflict) return 'conflict';
  return '';
}
const ok = (id, m = S.mode) => !!D.P[id] && !outReason(D.P[id], m);

// The role's team first (pipeline order), then the per-aspect `top` lists taking turns:
// each round takes the next person from every aspect and orders that round by fit.
// Each aspect's own order is kept as the pipeline gave it.
function buildDeck(m) {
  const out = [], seen = new Set();
  const add = (id, extra) => { if (seen.has(id) || !ok(id, m)) return; seen.add(id); out.push(Object.assign({ id }, extra)); };
  team(m).members.forEach(id => add(id, { team: true }));
  const ptr = {};
  D.aspects.forEach(a => { ptr[a.id] = 0; });
  for (;;) {
    const round = [];
    for (const a of D.aspects) {
      const L = D.top[a.id];
      while (ptr[a.id] < L.length && (seen.has(L[ptr[a.id]]) || !ok(L[ptr[a.id]], m) || round.some(r => r.id === L[ptr[a.id]]))) ptr[a.id]++;
      if (ptr[a.id] < L.length) { const id = L[ptr[a.id]++]; round.push({ id, f: D.P[id].fit[a.id] || 0, k: round.length }); }
    }
    if (!round.length) break;
    round.sort((x, y) => y.f - x.f || x.k - y.k).forEach(r => add(r.id, {}));
  }
  return out;
}
function leftOut(m) {
  const pool = new Set([...team(m).members, ...D.aspects.flatMap(a => D.top[a.id])]);
  const n = { early: 0, conflict: 0, sub: 0 };
  pool.forEach(id => { const r = D.P[id] && outReason(D.P[id], m); if (r) n[r]++; });
  return n;
}

/* ---------- shortlist and coverage ---------- */
const shortlist = () => S.hist.filter(h => h.choice === 'yes').map(h => h.id);
const passed = () => S.hist.filter(h => h.choice === 'no').map(h => h.id);
function covered() { const s = new Set(); shortlist().forEach(id => D.covers(D.P[id]).forEach(a => s.add(a))); return s; }
// The honest note for an aspect with few close people (role filter applied, as in app.js).
function thinInfo(a, m) {
  const all = D.top[a.id].length, kept = D.top[a.id].filter(id => ok(id, m)).length;
  let n = kept;
  if (a.thin && a.n_close != null) n = Math.min(n, a.n_close);
  if (n >= 3 && !a.thin) return null;
  // Say "after ..." only when this role's filter is what made the aspect thin(ner).
  const after = kept < all ? { reviewer: ' after conflicts are removed', supervisor: ' after early-career people are left out', collaborator: '' }[m] : '';
  const who = plural(n, 'person', 'people');
  return {
    n, chip: n ? `only ${n} close` : 'nobody close',
    msg: (n ? `Only ${who} close${after}.` : `Nobody close${after}.`) + (a.papers_found != null ? ` We read ${a.papers_found} papers for this aspect.` : ''),
    searched: a.searched || '',
  };
}

/* ---------- choices ---------- */
function decide(choice) {
  if (S.view !== 'deck' || S.busy || !S.queue.length) return;
  const item = S.queue[0], before = S.queue.map(x => Object.assign({}, x));
  S.busy = true;
  flyOut(choice, () => {
    S.hist.push({ id: item.id, choice, item, before });
    S.queue.shift();
    S.open = false;
    const p = D.P[item.id];
    let say = choice === 'yes' ? `Shortlisted ${p.name}.` : `${p.name}: not for this project.`;
    if (choice === 'no') say += backupAfter(item.id);
    S.busy = false;
    if (!S.queue.length) { S.view = 'end'; say += ' That was the last card.'; }
    render(true);
    announce(say);
    if (choice === 'no' && S.queue[0] && S.queue[0].backup) toast(`Backup for ${label(S.queue[0].backup)}`);
  });
}
// DP3: if the person set aside was the shortlist's only hope so far for their best aspect,
// the next card is the best remaining person for that aspect: the run's alternates when it has
// them (paths, chair runs), else that aspect's `top` list. Pipeline order either way.
function backupAfter(pid) {
  const p = D.P[pid], b = D.best(p);
  if (!b || covered().has(b)) return '';
  const pt = D.paths[pid];
  const alts = pt ? [...(pt.alternates_same_circle || []), ...(pt.alternates_other_circle || [])].filter(id => D.P[id] && (D.P[id].fit[b] || 0) > 0) : [];
  const done = new Set(S.hist.map(h => h.id));
  const pick = [...alts, ...D.top[b]].find(id => id !== pid && !done.has(id) && ok(id));
  if (!pick) { toast(`Nobody else close on ${label(b)} is left`); return ` Nobody else close on ${label(b)} is left.`; }
  const i = S.queue.findIndex(x => x.id === pick);
  const item = i >= 0 ? S.queue.splice(i, 1)[0] : { id: pick };
  S.queue.unshift(Object.assign({}, item, { backup: b, for: pid, via: alts.includes(pick) ? 'alt' : 'top' }));
  return ` Next: ${D.P[pick].name}, backup for ${label(b)}.`;
}
function undo() {
  if (S.busy || !S.hist.length) return;
  const h = S.hist.pop();
  S.queue = h.before;
  S.open = false;
  S.view = 'deck';
  render(true);
  announce(`Undone. Back to ${D.P[h.id].name}.`);
}
function flip(id, choice) { // change a choice from the end screen
  const h = S.hist.find(x => x.id === id);
  if (h) { h.choice = choice; render(); announce(choice === 'yes' ? `Shortlisted ${D.P[id].name}.` : `Removed ${D.P[id].name} from the shortlist.`); }
}
function start(m, quiet) {
  S.mode = m;
  document.body.dataset.mode = m;
  document.querySelectorAll('#modes button').forEach(b => { const on = b.dataset.m === m; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); });
  S.queue = buildDeck(m); S.hist = []; S.open = false; S.busy = false; S.copyFail = '';
  S.view = S.queue.length ? 'deck' : 'end';
  setMapLink();
  render(true);
  if (!quiet) toast(`Started over in ${m} mode`);
}

/* ---------- drawing ---------- */
function chips(p) { return D.covers(p).map(a => `<span class="dk-chip" style="${vars(a)}"><i></i>${esc(label(a))}</span>`).join(''); }
function paperHtml(e) {
  const u = paperUrl(e), meta = [e.venue, e.year].filter(x => x != null && x !== '').map(esc).join(' · ');
  const a = D.A[e.aspect];
  return `<li class="pp"><i style="background:${D.slot[e.aspect] ? `var(--a${D.slot[e.aspect]}c)` : 'var(--line2)'}" title="${a ? esc(a.label) : ''}"></i><div class="ppt">${esc(e.title || 'Untitled')}<small>${meta}${u ? `${meta ? ' · ' : ''}<a href="${esc(u.url)}" target="_blank" rel="noopener">${u.kind} ↗</a>` : ''}</small></div></li>`;
}
function senHtml(p) {
  const s = p.seniority;
  if (!s) return '<p>Not enough public data for a career band.</p>';
  const rows = [
    ['First paper', s.first_year ? `${s.first_year}${s.career_years != null ? `, ${plural(s.career_years, 'year')} ago` : ''}` : 'unknown'],
    ['Papers, last 3 years', s.recent_papers != null ? String(s.recent_papers) : 'unknown'],
    ['Last author on', s.last_author_share != null ? (s.last_author_share > 0 ? `${Math.round(s.last_author_share * 100)}% of them` : 'none') : 'unknown'],
    ['Supervises', s.supervises != null ? (s.supervises > 0 ? plural(s.supervises, 'early-career first author') : 'none yet') : 'unknown'],
    ['ORCID job title', s.orcid_title || 'empty'],
  ];
  let h = '<dl>' + rows.map(([k, v]) => `<dt>${k}</dt><dd>${esc(v)}</dd>`).join('') + '</dl>';
  if (s.note) h += `<div class="wnbox">${esc(s.note)}</div>`;
  h += `<p>Band from public OpenAlex data: under ${D.cut.early_below_years} years since the first paper is early career, ${D.cut.senior_from_years} or more is senior. Bands only filter; they never change the order.</p>`;
  return h;
}
function cardHtml(item) {
  const p = D.P[item.id], m = S.mode, t = team(m), open = S.open;
  let h = `<article class="dk-card cur" aria-label="${esc(p.name)}">`;
  h += '<span class="dk-stamp yes" aria-hidden="true">Shortlist</span><span class="dk-stamp no" aria-hidden="true">Not for this project</span>';
  if (item.backup) {
    const prev = D.P[item.for];
    h += `<div class="dk-backup" style="${vars(item.backup)}"><b>Backup for ${esc(label(item.backup))}</b>${esc(prev ? prev.name : 'The last person')} was not for this project, and nobody on your shortlist covers ${esc(label(item.backup))} yet.${item.via === 'alt' ? ' Picked from the run’s alternates.' : ''}</div>`;
  }
  const tags = [];
  if (t.members.includes(p.id)) {
    const cv = D.aspects.filter(a => t.covers[a.id] === p.id).map(a => a.label);
    tags.push(`<span class="dk-tag acc">In the suggested ${m} team${cv.length ? ' · covers ' + esc(cv.join(', ')) : ''}</span>`);
  }
  if (m === 'reviewer' && t.early_pick === p.id) tags.push('<span class="dk-tag early">Early-career pick</span>');
  h += `<div class="dk-tags">${tags.join('')}</div>`;
  const band = p.band ? `${BAND[p.band] || esc(p.band)}` : 'Career band: n/a';
  h += `<div class="dk-head"><div><div class="dk-name">${esc(p.name)}</div>${p.institution ? `<div class="dk-inst">${esc(p.institution)}</div>` : ''}</div>`;
  h += `<button class="band ${p.band ? esc(p.band) : 'none'} dk-bandbtn" data-sen aria-expanded="${open}" aria-controls="dk-sen" title="Show the public signals behind this band">${band} <span aria-hidden="true">▾</span></button></div>`;
  h += `<div class="dk-sen" id="dk-sen"${open ? '' : ' hidden'}>${senHtml(p)}</div>`;
  h += `<div class="dk-asp">${chips(p)}</div>`;
  if (p.why) h += `<p class="dk-why">${esc(p.why)}</p>`;
  const ev = p.evidence.slice(0, 3);
  h += `<h3>Evidence: ${ev.length ? plural(ev.length, 'paper') : 'no papers in this run'}</h3>`;
  if (ev.length) h += `<ul class="dk-ev">${ev.map(paperHtml).join('')}</ul>`;
  const links = [], oa = oaUrl(p);
  if (oa) links.push(`<a href="${esc(oa)}" target="_blank" rel="noopener">OpenAlex profile ↗</a>`);
  if (p.orcid) links.push(`<a href="${esc('https://orcid.org/' + String(p.orcid).replace(/^https?:\/\/orcid\.org\//i, ''))}" target="_blank" rel="noopener">ORCID ↗</a>`);
  if (links.length) h += `<div class="dk-links">${links.join('')}</div>`;
  return h + '</article>';
}
function projTitle() {
  const t = String(D.run.project || '').trim();
  const first = (/^(.{12,}?[.!?])\s/.exec(t + ' ') || [])[1] || t;
  return trunc(first, 90) || 'Untitled project';
}
function drawCov() {
  const cov = covered(), N = D.aspects.length, cur = S.view === 'deck' && S.queue[0] ? D.P[S.queue[0].id] : null;
  const would = new Set(cur ? D.covers(cur).filter(a => !cov.has(a)) : []);
  let h = `<div class="dk-covhead"><span class="dk-proj" title="${esc(D.run.project || '')}">${esc(projTitle())}</span><span class="dk-covn">Your shortlist covers <b>${cov.size} of ${N}</b> aspects</span></div>`;
  h += `<div class="dk-meter" aria-hidden="true">${D.aspects.map(a => `<i class="${cov.has(a.id) ? 'on' : would.has(a.id) ? 'would' : ''}" style="${vars(a.id)}"></i>`).join('')}</div>`;
  h += '<div class="dk-segs">' + D.aspects.map(a => {
    const on = cov.has(a.id), t = thinInfo(a, S.mode);
    const by = shortlist().filter(id => D.covers(D.P[id]).includes(a.id)).map(id => D.P[id].name);
    const tip = on ? 'Covered by ' + by.join(', ') : would.has(a.id) ? 'This card would add it' : 'Not covered yet';
    return `<span class="dk-seg${on ? ' on' : would.has(a.id) ? ' would' : ''}" style="${vars(a.id)}" title="${esc(tip)}"><i></i><span>${esc(a.label)}</span>${t ? `<em>${esc(t.chip)}</em>` : ''}</span>`;
  }).join('') + '</div>';
  h += `<p class="dk-would">${would.size ? `This card would add <b>${[...would].map(a => esc(label(a))).join(', ')}</b>.` : ''}</p>`;
  $('cov').innerHTML = h;
}
function drawDeck(entering) {
  const cur = S.queue[0], next = S.queue[1], n = S.hist.length;
  // The card underneath is an empty shell: it shows that more cards follow, nothing else.
  $('stage').innerHTML = (next ? '<div class="dk-card peek" aria-hidden="true"></div>' : '') + cardHtml(cur);
  const card = $('stage').querySelector('.dk-card.cur');
  if (entering && !reduced()) card.classList.add('in');
  bindDrag(card);
  const yes = shortlist().length;
  $('count').textContent = `Card ${n + 1} of ${n + S.queue.length} · ${yes} shortlisted · ${n - yes} not for this project`;
  const lo = leftOut(S.mode);
  $('filter').textContent = {
    supervisor: lo.early ? `${plural(lo.early, 'early-career person', 'early-career people')} left out` : 'Early career left out',
    reviewer: lo.conflict ? `${plural(lo.conflict, 'person', 'people')} with a conflict left out` : 'No conflicts found',
    collaborator: 'Everyone close, any career stage',
  }[S.mode];
  $('undo').disabled = !n;
}
function drawEnd() {
  const sl = shortlist(), cov = covered(), m = S.mode, N = D.aspects.length;
  const miss = D.aspects.filter(a => !cov.has(a.id));
  let h = '<div class="dk-panel">';
  h += `<div class="dk-endhead"><h2>Your shortlist</h2><span class="pill">${esc(m)} mode</span></div>`;
  h += `<p class="muted">${plural(sl.length, 'person', 'people')} · covers ${cov.size} of ${N} aspects${S.queue.length ? ` · ${plural(S.queue.length, 'card')} not seen yet` : ''}. Nobody has been contacted; this list stays in your browser.</p>`;
  if (!sl.length) h += '<p class="dk-empty">Nobody shortlisted yet.</p>';
  else h += '<ol class="dk-list">' + sl.map((id, i) => slHtml(id, i)).join('') + '</ol>';
  if (miss.length) {
    h += '<h3>Not covered yet</h3>' + miss.map(a => {
      const np = passed().filter(id => (D.P[id].fit[a.id] || 0) > 0).length;
      const nl = S.queue.filter(x => (D.P[x.id].fit[a.id] || 0) > 0).length;
      const bits = [];
      if (np) bits.push(`${plural(np, 'person', 'people')} close on it ${np === 1 ? 'was' : 'were'} not for this project`);
      if (nl) bits.push(`${plural(nl, 'card')} close on it not seen yet`);
      return `<div class="dk-note" style="${vars(a.id)}"><i></i><div><b>${esc(a.label)}</b>: nobody on your shortlist covers it.${bits.length ? ' ' + bits.join('; ') + '.' : ''}</div></div>`;
    }).join('');
  }
  const thin = D.aspects.map(a => [a, thinInfo(a, m)]).filter(x => x[1]);
  if (thin.length) {
    h += '<h3>Thin aspects</h3>' + thin.map(([a, t]) => `<div class="dk-note thin" style="${vars(a.id)}"><i></i><div><b>${esc(a.label)}</b>: ${esc(t.msg)}${t.searched ? `<small>Searched: “${esc(t.searched)}”</small>` : ''}</div></div>`).join('');
  }
  h += '<div class="dk-row">';
  h += `<button class="btn" id="copy"${sl.length ? '' : ' disabled'}>Copy shortlist</button>`;
  if (S.queue.length) h += '<button class="btn ghost" id="back">Back to the cards</button>';
  if (S.hist.length) h += '<button class="btn ghost" id="undo2">Undo last choice</button>';
  h += '<button class="btn ghost" id="restart">Start over</button>';
  if (m !== 'reviewer') h += '<button class="btn ghost" id="future">Next: a look ahead →</button>';
  h += '</div>';
  if (S.copyFail) h += `<textarea class="dk-copybox" id="copybox" readonly aria-label="Shortlist as text">${esc(S.copyFail)}</textarea>`;
  const ps = passed();
  if (ps.length) {
    h += `<details class="dk-passed"><summary>Not for this project (${ps.length})</summary><ul>` + ps.map(id => {
      const p = D.P[id];
      return `<li><b>${esc(p.name)}</b><span class="muted">${[p.institution, D.covers(p).map(label).join(', ')].filter(Boolean).map(esc).join(' · ')}</span><button class="linkbtn" data-pick="${esc(id)}">Shortlist instead</button></li>`;
    }).join('') + '</ul></details>';
  }
  $('endview').innerHTML = h + '</div>';
}
function slHtml(id, i) {
  const p = D.P[id];
  let h = `<li class="dk-sl"><div class="dk-slh"><span class="dk-num">${i + 1}</span><div><b>${esc(p.name)}</b>${p.institution ? `<div class="muted">${esc(p.institution)}</div>` : ''}</div>`;
  h += `${p.band ? `<span class="band ${esc(p.band)}">${BAND[p.band] || esc(p.band)}</span>` : '<span class="band none">n/a</span>'}<button class="linkbtn" data-unpick="${esc(id)}">Remove</button></div>`;
  h += `<div class="dk-asp">${chips(p)}</div>`;
  if (p.why) h += `<p class="dk-why">${esc(p.why)}</p>`;
  if (p.evidence.length) h += `<ul class="dk-ev">${p.evidence.slice(0, 3).map(paperHtml).join('')}</ul>`;
  return h + '</li>';
}
function drawTeaser() {
  const m = S.mode;
  let h = '<div class="dk-panel dk-tz">';
  h += '<span class="pill">Future · a concept, not built</span>';
  h += '<h2>Two-sided matching, opt-in for both sides</h2>';
  h += '<p class="muted">Today the shortlist is one-sided: you read public papers, and nobody is told. Next, scholars could choose to be findable, and an introduction happens only when both sides say yes.</p>';
  h += '<div class="dk-tzpair">';
  h += `<div class="dk-tzcard you"><small>You</small><b>${esc(projTitle())}</b><div class="dk-asp">${D.aspects.map(a => `<span class="dk-chip" style="${vars(a.id)}"><i></i>${esc(a.label)}</span>`).join('')}</div><span class="dk-yes">✓ yes</span></div>`;
  h += '<div class="dk-tzlink" aria-hidden="true"><span>⇄</span><span>both say yes</span></div>';
  h += `<div class="dk-tzcard them"><small>Opted in to be found</small><div class="dk-tzq" aria-hidden="true">?</div><b>${FUTURE[m]}</b><span class="muted">${OPEN_TO[m]}</span><span class="dk-yes">✓ yes</span></div>`;
  h += '</div>';
  h += '<ol class="dk-tzsteps">';
  h += '<li><b>Today:</b> you build a shortlist from public papers. No contact details, nothing is sent.</li>';
  h += `<li><b>Opt in:</b> scholars who want to be found say what they are open to (${m === 'supervisor' ? 'supervising, which topics' : 'co-authoring, which topics'}).</li>`;
  h += '<li><b>Both say yes:</b> only then does either side hear of the other’s interest. A no is never shown to anyone.</li>';
  h += '</ol>';
  h += '<p class="dk-tznote">Reviewers stay out of this: reviewing is blind, and invitations go through the journal.</p>';
  h += '<div class="dk-row"><button class="btn ghost" id="tzback">← Back to the shortlist</button><button class="btn ghost" id="tzrestart">Start over</button></div>';
  $('teaserview').innerHTML = h + '</div>';
}
function render(entering) {
  if (!D) return;
  if (S.view === 'deck' && !S.queue.length) S.view = 'end';
  if (S.view === 'teaser' && S.mode === 'reviewer') S.view = 'end';
  const was = document.body.dataset.view;
  document.body.dataset.view = S.view;
  $('deckview').hidden = S.view !== 'deck';
  $('endview').hidden = S.view !== 'end';
  $('teaserview').hidden = S.view !== 'teaser';
  $('emptyview').hidden = true;
  drawCov();
  if (S.view === 'deck') drawDeck(entering);
  else if (S.view === 'end') drawEnd();
  else if (S.view === 'teaser') drawTeaser();
  if (was !== S.view && was !== 'loading') scrollTo(0, 0);
}

/* ---------- dragging ---------- */
function setDrag(card, dx) {
  card.style.transform = dx ? `translateX(${dx}px) rotate(${(dx / 24).toFixed(2)}deg)` : '';
  card.style.setProperty('--py', Math.max(0, Math.min(1, dx / LIMIT)).toFixed(2));
  card.style.setProperty('--pn', Math.max(0, Math.min(1, -dx / LIMIT)).toFixed(2));
}
function bindDrag(card) {
  let id = null, sx = 0, sy = 0, dx = 0, on = false;
  card.addEventListener('pointerdown', e => {
    if (S.busy || e.button !== 0 || e.target.closest('a,button,.dk-sen')) return;
    id = e.pointerId; sx = e.clientX; sy = e.clientY; dx = 0; on = false;
  });
  card.addEventListener('pointermove', e => {
    if (e.pointerId !== id) return;
    const x = e.clientX - sx, y = e.clientY - sy;
    if (!on) {
      if (Math.abs(y) > 14 && Math.abs(y) > Math.abs(x)) { id = null; return; } // a scroll, not a drag
      if (Math.abs(x) < 8) return;
      on = true;
      try { card.setPointerCapture(id); } catch (err) { /* pointer already gone */ }
      card.classList.add('drag');
    }
    dx = x;
    setDrag(card, dx);
  });
  const end = e => {
    if (e.pointerId !== id) return;
    id = null;
    if (!on) return;
    on = false;
    if (e.type === 'pointerup' && Math.abs(dx) >= LIMIT) decide(dx > 0 ? 'yes' : 'no');
    else { card.classList.remove('drag'); setDrag(card, 0); }
  };
  card.addEventListener('pointerup', end);
  card.addEventListener('pointercancel', end);
}
function flyOut(choice, done) {
  const card = $('stage').querySelector('.dk-card.cur');
  if (!card || reduced()) { done(); return; }
  card.classList.remove('drag', 'in');
  card.style.transform = '';
  card.style.setProperty(choice === 'yes' ? '--py' : '--pn', '1');
  card.classList.add(choice === 'yes' ? 'out-yes' : 'out-no');
  let fired = false;
  const fin = () => { if (!fired) { fired = true; done(); } };
  card.addEventListener('transitionend', e => { if (e.propertyName === 'transform') fin(); });
  setTimeout(fin, 380);
}

/* ---------- copy ---------- */
function shortlistText() {
  const r = D.run, sl = shortlist(), cov = covered(), m = S.mode;
  const L = [`Shortlist (${m} mode), Scholar finder`];
  if (r.project) L.push('Project: ' + trunc(String(r.project).replace(/\s+/g, ' ').trim(), 300));
  L.push(`Run: ${r.name || 'unnamed'}${r.created ? ', ' + String(r.created).slice(0, 10) : ''}${r.sample ? ' (SAMPLE DATA: names and papers are made up)' : ''}`);
  L.push('');
  sl.forEach((id, i) => {
    const p = D.P[id];
    L.push(`${i + 1}. ${p.name}${p.institution ? ' (' + p.institution + ')' : ''}`);
    L.push(`   Aspects: ${D.covers(p).map(label).join(', ') || 'none'}`);
    const oa = oaUrl(p);
    if (oa) L.push(`   OpenAlex: ${oa}`);
    if (p.why) L.push(`   Why: ${p.why}`);
    p.evidence.slice(0, 3).forEach(e => {
      const u = paperUrl(e), meta = [e.year, e.venue].filter(x => x != null && x !== '').join(', ');
      L.push(`   - ${e.title || 'Untitled'}${meta ? ' (' + meta + ')' : ''}${u ? ' ' + u.url : ''}`);
    });
    L.push('');
  });
  L.push(`Covered: ${D.aspects.filter(a => cov.has(a.id)).map(a => a.label).join(', ') || 'none'}`);
  L.push(`Not covered: ${D.aspects.filter(a => !cov.has(a.id)).map(a => a.label).join(', ') || 'none'}`);
  D.aspects.forEach(a => { const t = thinInfo(a, m); if (t) L.push(`Note on ${a.label}: ${t.msg}${t.searched ? ' Searched: ' + t.searched : ''}`); });
  L.push('', 'From public bibliographic data (OpenAlex). The order is fit to this project; nobody is rated.');
  return L.join('\n');
}
async function copyShortlist() {
  const text = shortlistText(), n = shortlist().length;
  let done = false;
  try { await navigator.clipboard.writeText(text); done = true; } catch (e) { /* not allowed here */ }
  if (!done) {
    const ta = document.createElement('textarea');
    ta.value = text; ta.setAttribute('readonly', ''); ta.style.position = 'fixed'; ta.style.opacity = '0';
    document.body.append(ta); ta.select();
    try { done = document.execCommand('copy'); } catch (e) { done = false; }
    ta.remove();
  }
  if (done) { S.copyFail = ''; toast(`Copied ${plural(n, 'person', 'people')} as plain text`); }
  else {
    S.copyFail = text; drawEnd();
    const box = $('copybox'); if (box) { box.focus(); box.select(); }
    toast('The browser blocked copying: the text is selected below');
  }
}

/* ---------- small things ---------- */
let tt;
function toast(t) { const e = $('toast'); e.textContent = t; e.classList.add('on'); clearTimeout(tt); tt = setTimeout(() => e.classList.remove('on'), 2200); }
function announce(t) { $('live').textContent = ''; setTimeout(() => { $('live').textContent = t; }, 30); }
function setMapLink() {
  const q = new URLSearchParams();
  ['run', 'api', 'theme'].forEach(k => { if (Q.get(k)) q.set(k, Q.get(k)); });
  q.set('mode', S.mode);
  $('maplink').href = 'index.html?' + q.toString();
  const u = new URL(location.href);
  u.searchParams.set('mode', S.mode);
  try { history.replaceState(null, '', u); } catch (e) { /* file: pages */ }
}
function toggleSen(force) {
  const panel = $('dk-sen'), btn = $('stage').querySelector('.dk-card.cur [data-sen]');
  if (!panel || !btn) return;
  S.open = force != null ? force : !S.open;
  panel.hidden = !S.open;
  btn.setAttribute('aria-expanded', S.open);
}

/* ---------- loading ---------- */
function load(run, src) {
  D = index(run);
  S.src = src;
  $('sample').hidden = !run.sample;
  const qm = Q.get('mode');
  start(MODES.includes(qm) ? qm : (MODES.includes(S.mode) ? S.mode : 'reviewer'), true);
}
async function getJSON(url, ms) {
  const ctl = new AbortController(), timer = setTimeout(() => ctl.abort(), ms || 10000);
  let r;
  try { r = await fetch(url, { cache: 'no-cache', signal: ctl.signal }); }
  catch (e) { throw new Error(location.protocol === 'file:' ? 'the browser does not let a page opened from disk read files' : 'not reachable'); }
  finally { clearTimeout(timer); }
  if (!r.ok) throw new Error(`${r.status} ${r.statusText || 'error'}`);
  try { return await r.json(); } catch (e) { throw new Error('not valid JSON'); }
}
function showEmpty(msg) {
  document.body.dataset.view = 'empty';
  ['deckview', 'endview', 'teaserview'].forEach(id => { $(id).hidden = true; });
  $('emptyview').hidden = false;
  $('emptymsg').textContent = msg;
}
async function boot() {
  const runParam = Q.get('run');
  // Same order as the main page: ?run=, else the server's saved demo, then the files.
  const tries = runParam ? [runParam] : [API + '/api/runs/demo', '../runs/demo.json', '../fixtures/sample_run.json'];
  let last = null;
  for (const url of tries) {
    try { load(await getJSON(url, url.includes('/api/') ? 4000 : 10000), 'from ' + url); return; }
    catch (e) { last = { url, e }; }
  }
  showEmpty(location.protocol === 'file:'
    ? 'This page was opened from disk, so the browser will not let it read run files by itself. Choose a saved run file.'
    : `Could not read ${last.url}: ${last.e.message}. Choose a saved run file.`);
}

/* ---------- events ---------- */
$('yes').addEventListener('click', () => decide('yes'));
$('no').addEventListener('click', () => decide('no'));
$('undo').addEventListener('click', undo);
$('finish').addEventListener('click', () => { S.view = 'end'; render(); });
$('stage').addEventListener('click', e => { if (e.target.closest('.dk-card.cur [data-sen]')) toggleSen(); });
$('modes').addEventListener('click', e => { const b = e.target.closest('[data-m]'); if (b && D && b.dataset.m !== S.mode) start(b.dataset.m); });
$('endview').addEventListener('click', e => {
  const t = e.target.closest('button');
  if (!t) return;
  if (t.id === 'copy') copyShortlist();
  else if (t.id === 'back') { S.view = 'deck'; render(true); }
  else if (t.id === 'undo2') undo();
  else if (t.id === 'restart') start(S.mode);
  else if (t.id === 'future') { S.view = 'teaser'; render(); }
  else if (t.dataset.unpick) flip(t.dataset.unpick, 'no');
  else if (t.dataset.pick) flip(t.dataset.pick, 'yes');
});
$('teaserview').addEventListener('click', e => {
  const t = e.target.closest('button');
  if (!t) return;
  if (t.id === 'tzback') { S.view = 'end'; render(); }
  else if (t.id === 'tzrestart') start(S.mode);
});
addEventListener('keydown', e => {
  if (!D || e.ctrlKey || e.metaKey || e.altKey) return;
  if (e.target.closest && e.target.closest('input,textarea,select,[contenteditable]')) return;
  if (S.view === 'deck') {
    if (e.key === 'ArrowRight') { e.preventDefault(); decide('yes'); }
    else if (e.key === 'ArrowLeft') { e.preventDefault(); decide('no'); }
    else if (e.key === 'Backspace') { e.preventDefault(); undo(); }
    else if (e.key === 'Escape' && S.open) toggleSen(false);
  } else if (S.view === 'end' && e.key === 'Backspace' && S.hist.length) { e.preventDefault(); undo(); }
});
$('file').addEventListener('change', async e => {
  const f = e.target.files[0];
  e.target.value = '';
  if (!f) return;
  try { load(JSON.parse(await f.text()), 'from file ' + f.name); toast(`Opened ${f.name}`); }
  catch (err) { showEmpty(`Could not open ${f.name}: ${err.message}.`); }
});
$('theme').addEventListener('click', () => {
  const dark = root.dataset.theme ? root.dataset.theme === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches;
  root.dataset.theme = dark ? 'light' : 'dark';
  try { localStorage.setItem('sf-theme', root.dataset.theme); } catch (e) { /* private mode */ }
});

// For tests: ScholarFinderDeck.load(runResult) shows a run without any server.
window.ScholarFinderDeck = {
  load: (run, src) => load(run, src || 'loaded by script'),
  state: () => ({ mode: S.mode, view: S.view, queue: S.queue.map(x => Object.assign({}, x)), shortlist: shortlist(), passed: passed() }),
};
boot();
})();
