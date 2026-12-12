/* Scholar finder web app: renders a RunResult (app/CONTRACT.md) and talks to the API when one
   is running. Classic script (no modules) so the page also works when opened from disk. */
'use strict';
(() => {
const $ = id => document.getElementById(id);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const f1 = n => Math.round(n * 10) / 10;
const sleep = ms => new Promise(r => setTimeout(r, ms));
const Q = new URLSearchParams(location.search);
const API = (Q.get('api') || '').replace(/\/+$/, '');
const W = 800;
const MODES = ['supervisor', 'reviewer', 'collaborator'];
const BAND = { early: 'Early career', mid: 'Mid career', senior: 'Senior' }, SHORT = { early: 'Early', mid: 'Mid', senior: 'Senior' };
const HINT = { supervisor: 'early career faded', reviewer: 'conflicts crossed out', collaborator: 'everyone close, any stage' };
const SIGL = ['Papers, last 3 years', 'Last author on', 'Supervises', 'ORCID job title'];
const svg = $('map'), res = $('res'), root = document.documentElement;

const S = {
  run: null, src: '', mode: 'reviewer', chair: false, view: 'aspect', sel: null,
  declined: {}, picked: [], server: null, savedRuns: [], busy: false, edit: null, reveal: false, health: null,
  draft: { split: '', aspects: [], subs: [], chair: null, ctxBase: '', runSubs: [] },
};
let D = null; // index of the loaded run

/* ---------- small helpers ---------- */
function initials(name) {
  const s = String(name || '').trim();
  if (!s) return '?';
  if (/^[぀-ヿ㐀-鿿가-힯]/.test(s)) return Array.from(s)[0];
  const w = s.split(/[\s\-‐]+/).filter(x => /\p{L}/u.test(x));
  if (!w.length) return Array.from(s)[0].toUpperCase();
  const a = Array.from(w[0].replace(/^\P{L}+/u, ''))[0] || '';
  const b = w.length > 1 ? Array.from(w[w.length - 1].replace(/^\P{L}+/u, ''))[0] || '' : '';
  return (a + b).toUpperCase();
}
const trunc = (s, n) => { s = String(s ?? ''); return s.length > n ? s.slice(0, Math.max(1, n - 1)).trimEnd() + '…' : s; };
function wrap(t, max, lines) {
  const out = [];
  let cur = '';
  // Words break at spaces, and after a hyphen when a word is too long ("Difference-in-").
  for (const w of String(t || '').match(/\S+?-(?=\S)|\S+/g) || []) {
    const glue = cur.endsWith('-') ? '' : ' ';
    if (!cur) cur = w;
    else if ((cur + glue + w).length <= max) cur += glue + w;
    else { out.push(cur); cur = w; }
  }
  if (cur) out.push(cur);
  if (out.length > lines) { out.length = lines; out[lines - 1] = out[lines - 1] + '…'; }
  return out.map(l => trunc(l, max + (l.endsWith('…') ? 1 : 0)));
}
function safeUrl(u) { return typeof u === 'string' && /^https?:\/\//i.test(u) ? u : null; }
function fmtDay(s) { const d = new Date(String(s).length === 10 ? s + 'T12:00:00Z' : s); return isNaN(d) ? String(s) : d.toLocaleDateString('en-GB', { day: 'numeric', month: 'short' }); }
function fmtWhen(s) { const d = new Date(s); return isNaN(d) ? '' : d.toLocaleString('en-GB', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' }); }
const plural = (n, one, many) => `${n} ${n === 1 ? one : (many || one + 's')}`;
const cc = id => D && D.slot[id] ? `var(--a${D.slot[id]}c)` : 'var(--line2)';
const ct = id => D && D.slot[id] ? `var(--a${D.slot[id]}t)` : 'var(--muted)';
const cs = id => D && D.slot[id] ? `var(--a${D.slot[id]}s)` : 'var(--soft)';
const nameOf = id => (D && ((D.P[id] && D.P[id].name) || D.names[id])) || id;
const chairOn = () => S.mode === 'reviewer' && S.chair;
const faded = (id, m) => { const p = D.P[id]; return !!p && ((m === 'supervisor' && p.band === 'early') || (m === 'reviewer' && !!p.conflict)); };
// Sample runs carry made-up ids, so only real runs get a profile link built from the id.
function oaUrl(p) { return safeUrl(p.openalex_url) || (D && !D.run.sample && /^A\d+$/.test(p.id) ? 'https://openalex.org/' + p.id : null); }

/* ---------- index a run ---------- */
function index(run) {
  const d = { run };
  d.aspects = (run.aspects || []).filter(a => a && a.id);
  d.slot = {};
  d.aspects.forEach((a, i) => { d.slot[a.id] = (i % 6) + 1; a.label = a.label || a.id; });
  d.aspectById = Object.fromEntries(d.aspects.map(a => [a.id, a]));
  d.P = {};
  for (const p of run.people || []) {
    if (!p || !p.id) continue;
    p.fit = p.fit && typeof p.fit === 'object' ? p.fit : {};
    p.evidence = Array.isArray(p.evidence) ? p.evidence : [];
    p.name = p.name || p.id;
    d.P[p.id] = p;
  }
  d.fitAspects = p => d.aspects.filter(a => p.fit[a.id] > 0).map(a => a.id);
  d.fbest = p => Math.max(0, ...d.aspects.map(a => p.fit[a.id] || 0));
  d.onMap = new Set(Object.values(d.P).filter(p => d.fitAspects(p).length).map(p => p.id));
  d.fmax = Math.max(0.01, ...[...d.onMap].map(id => d.fbest(d.P[id])));
  d.R = id => 11 + 13 * (d.fbest(d.P[id]) / d.fmax);
  d.top = {};
  for (const a of d.aspects) {
    let ids = run.top && Array.isArray(run.top[a.id]) ? run.top[a.id] : null;
    if (!ids) ids = [...d.onMap].filter(id => d.P[id].fit[a.id] > 0).sort((x, y) => d.P[y].fit[a.id] - d.P[x].fit[a.id]);
    d.top[a.id] = ids.filter(id => d.P[id]).slice(0, 10);
  }
  d.teams = run.teams || {};
  const ctx = run.context || {};
  d.subs = new Set((ctx.submitting_authors || []).map(x => x && x.id).filter(Boolean));
  d.chair = ctx.chair && ctx.chair.id ? ctx.chair : null;
  d.contacts = new Set(d.chair ? (d.chair.contacts || []) : []);
  d.paths = run.paths || {};
  d.names = {};
  (ctx.submitting_authors || []).forEach(x => { if (x && x.id) d.names[x.id] = x.name; });
  if (d.chair) d.names[d.chair.id] = d.chair.name || 'You';
  Object.values(d.paths).forEach(pt => (pt.via || []).forEach(v => { if (v && v.id && v.name) d.names[v.id] = v.name; }));
  d.circles = (run.circles || []).map(c => ({ id: c.id, label: c.label, members: (c.members || []).filter(id => d.P[id]) }));
  d.circleById = Object.fromEntries(d.circles.map(c => [String(c.id), c]));
  d.circleOfId = {};
  d.circles.forEach(c => c.members.forEach(id => { if (!d.circleOfId[id]) d.circleOfId[id] = c; }));
  d.edges = (run.coauthor_edges || []).filter(e => Array.isArray(e) && e.length >= 2);
  const N = d.aspects.length <= 4 ? 5 : 4;
  d.majors = new Set();
  for (const a of d.aspects) d.top[a.id].slice(0, N).forEach(id => d.onMap.has(id) && d.majors.add(id));
  for (const m of MODES) {
    const t = d.teams[m] || {};
    (t.members || []).forEach(id => d.onMap.has(id) && d.majors.add(id));
    if (t.early_pick && d.onMap.has(t.early_pick)) d.majors.add(t.early_pick);
  }
  const yr = s => { const m = /^(\d{4})/.exec(String(s || '')); return m ? +m[1] : null; };
  d.year = yr((run.stats || {}).openalex_date) || yr(run.created) || new Date().getFullYear();
  d.cut = Object.assign({ early_below_years: 8, senior_from_years: 15 }, (run.settings || {}).band_cutoffs || {});
  d.holdout = readHoldout(run, d);
  d.real = new Set(d.holdout ? d.holdout.authors.filter(a => a.found).map(a => a.id) : []);
  layoutRun(d);
  return d;
}
// Optional `holdout` block (showcase runs made from a held-out test paper): the paper and its real
// authors, revealed on demand. The pipeline never writes it.
function readHoldout(run, d) {
  const h = run.holdout;
  if (!h || typeof h !== 'object' || !Array.isArray(h.authors)) return null;
  const overall = Array.isArray(run.top_overall) ? run.top_overall : [];
  const authors = h.authors.filter(a => a && (a.id || a.name)).map(a => {
    const id = String(a.id || ''), found = !!(id && d.P[id]);
    return { id, name: a.name || (found ? d.P[id].name : id), found, earlier: a.has_earlier_work, overall: found ? overall.indexOf(id) + 1 || null : null };
  });
  if (!authors.length) return null;
  return { title: h.title || 'Untitled', venue: h.journal || h.venue || '', year: h.year || '', doi: h.doi || '', before: h.before_year || null, note: h.note || '', authors };
}

/* Positions for both views. The pipeline sends no coordinates: this is the web app's job. */
function layoutRun(d) {
  d.pos = {};
  d.groupOf = {};
  const P = id => (d.pos[id] = d.pos[id] || {});
  // Inner circles: one bubble per co-author circle.
  const rIn = id => d.onMap.has(id) ? (d.majors.has(id) ? d.R(id) + 6 : 16) : 15;
  const groups = [], placed = new Set();
  for (const c of d.circles) {
    const ids = c.members.filter(id => !placed.has(id));
    ids.forEach(id => placed.add(id));
    if (ids.length) groups.push({ key: 'c' + c.id, label: c.label || 'Circle ' + c.id, ids, sub: ids.some(id => d.subs.has(id)) });
  }
  const singles = [...d.onMap].filter(id => !placed.has(id));
  singles.forEach(id => placed.add(id));
  const soloGroups = groups.filter(g => g.ids.length === 1 && !g.sub);
  if (soloGroups.length + singles.length > 5) {
    const ids = soloGroups.map(g => g.ids[0]).concat(singles);
    for (const g of soloGroups) groups.splice(groups.indexOf(g), 1);
    groups.push({ key: 'solo', label: 'no co-authors among these people', ids });
  } else singles.forEach(id => groups.push({ key: 's' + id, label: '', ids: [id] }));
  // Big runs: keep only circles with someone who matters on screen (a face on the map, a path
  // contact or alternate, a submitting author); count the rest so the view can say so.
  d.hidden = { circles: 0, people: 0 };
  if (d.onMap.size > 40) {
    const keep = new Set([...d.majors, ...d.real]);
    Object.values(d.paths).forEach(pt => [...(pt.alternates_same_circle || []), ...(pt.alternates_other_circle || []), ...(pt.via || []).map(v => v.id)].forEach(id => keep.add(id)));
    for (let i = groups.length - 1; i >= 0; i--) {
      const g = groups[i];
      if (g.sub) continue;
      if (g.key === 'solo') { const n = g.ids.length; g.ids = g.ids.filter(id => keep.has(id)); d.hidden.people += n - g.ids.length; if (g.ids.length) continue; }
      else if (g.ids.some(id => keep.has(id))) continue;
      else { d.hidden.circles++; d.hidden.people += g.ids.length; }
      groups.splice(i, 1);
    }
  }
  const subsLeft = [...d.subs].filter(id => d.P[id] && !placed.has(id));
  subsLeft.forEach(id => placed.add(id));
  if (subsLeft.length) groups.push({ key: 'subs', label: 'Submitting authors', ids: subsLeft, sub: true });
  if (d.chair) {
    const cts = [...d.contacts].filter(id => !placed.has(id) && id !== d.chair.id);
    cts.forEach(id => placed.add(id));
    groups.push({ key: 'chair', label: 'Your circle', ids: [d.chair.id, ...cts], chair: true, first: true });
  }
  for (const g of groups) {
    const rs = g.ids.map(id => g.chair ? (id === d.chair.id ? 20 : 14) : rIn(id));
    const { pts, R } = Layout.arrange(rs, g.ids);
    const top = g.label ? 14 : 0;
    g.pts = pts.map(p => ({ x: p.x, y: p.y + top / 2 }));
    g.R = R + top / 2;
    g.Rp = g.R + (g.sub ? 18 : 0);
    g.ids.forEach(id => { d.groupOf[id] = g.key; });
  }
  const bubbles = groups.map(g => ({ g, R: g.Rp, first: !!g.first }));
  Layout.pack(bubbles, 1.6);
  let minx = Infinity, maxx = -Infinity, miny = Infinity, maxy = -Infinity;
  for (const b of bubbles) { minx = Math.min(minx, b.x - b.R); maxx = Math.max(maxx, b.x + b.R); miny = Math.min(miny, b.y - b.R); maxy = Math.max(maxy, b.y + b.R); }
  if (!bubbles.length) { minx = miny = -1; maxx = maxy = 1; }
  const bw = maxx - minx, bh = maxy - miny;
  // s scales everything (when the circles do not fit); sp spreads only the centres apart, so a
  // small set of circles uses the whole box without growing the faces.
  let s = Math.min(1, (W - 24) / bw);
  const H = Math.max(525, Math.min(700, bh * s + 24));
  s = Math.min(s, (H - 24) / bh);
  // Stretching centres by factors >= 1 on each axis never brings two circles closer.
  const spread = (key, half, mid) => {
    if (s < 1 || bubbles.length < 2) return s;
    let lo = 1, hi = 2.5;
    const fits = f => bubbles.every(b => Math.abs((b[key] - mid) * f) + b.R <= half + 0.5);
    for (let i = 0; i < 24; i++) { const m = (lo + hi) / 2; if (fits(m)) lo = m; else hi = m; }
    return Math.min(lo, 1.8);
  };
  const mx = (minx + maxx) / 2, my = (miny + maxy) / 2;
  const spx = spread('x', (W - 24) / 2, mx), spy = spread('y', (H - 24) / 2, my);
  for (const b of bubbles) {
    const g = b.g;
    g.x = W / 2 + (b.x - mx) * spx; g.y = H / 2 + (b.y - my) * spy; g.Rs = g.R * s;
    g.ids.forEach((id, i) => { const q = P(id); q.cx = g.x + g.pts[i].x * s; q.cy = g.y + g.pts[i].y * s; });
  }
  d.k = s; d.H = H; d.groups = groups;
  // By aspect: hubs on a ring, each person at the fit-weighted average of their hubs.
  d.hubs = Layout.hubs(d.aspects.map(a => a.id), W, H);
  const hubAt = Object.fromEntries(d.hubs.map(h => [h.id, h]));
  const C = { x: W / 2, y: H / 2 };
  const nodes = [...d.onMap].map(id => {
    const p = d.P[id];
    let vx = 0, vy = 0, ws = 0;
    for (const a of d.fitAspects(p)) { const w = p.fit[a] ** 2; vx += w * (hubAt[a].x - C.x); vy += w * (hubAt[a].y - C.y); ws += w; }
    const sh = 0.5 + 0.28 * (d.fbest(p) / d.fmax);
    const tx = C.x + (vx / ws) * sh, ty = C.y + (vy / ws) * sh, j = Layout.hash(id) * 2 * Math.PI;
    return { id, x: tx + Math.cos(j) * 8, y: ty + Math.sin(j) * 8, tx, ty, r: d.majors.has(id) ? d.R(id) + 6 : 5 };
  });
  Layout.relax(nodes, d.hubs.map(h => ({ x: h.x, y: h.y, r: h.r })), W, H);
  nodes.forEach(n => { const q = P(n.id); q.ax = n.x; q.ay = n.y; });
}

/* ---------- teams, thin aspects ---------- */
function teamOf(m) {
  const t = (D && D.teams[m]) || {};
  return { members: (t.members || []).filter(id => D.P[id]), covers: t.covers || {}, missing: t.missing || [], early_pick: t.early_pick || null };
}
function activeMembers(m) {
  const t = teamOf(m), ch = chairOn();
  const act = t.members.filter(id => !(ch && S.declined[id]));
  return ch ? act.concat(S.picked.filter(id => !t.members.includes(id) && D.P[id])) : act;
}
function alts() {
  const s = new Set();
  if (chairOn()) for (const id in S.declined) if (S.declined[id] && D.paths[id]) {
    [...(D.paths[id].alternates_same_circle || []), ...(D.paths[id].alternates_other_circle || [])].forEach(x => s.add(x));
  }
  return s;
}
function thinInfo(a, m) {
  if (!a) return null;
  const ids = D.top[a.id] || [];
  let n = (m === 'reviewer' ? ids.filter(id => !D.P[id].conflict) : ids).length;
  if (m === 'reviewer' && a.thin && a.n_close != null) n = Math.min(n, a.n_close);
  if (n >= 3) return null;
  const after = m === 'reviewer' ? ' after filters' : '';
  const who = plural(n, 'person', 'people');
  return {
    n,
    short: n ? `only ${who} close` : 'nobody close',
    chip: n ? `only ${n} close` : 'nobody close',
    msg: (n ? `Only ${who} close${after}.` : `Nobody close${after}.`) + (a.papers_found != null ? ` We read ${a.papers_found} papers for this aspect.` : ''),
    searched: a.searched || '',
  };
}

/* ---------- SVG pieces ---------- */
function ring(cx, cy, r, fit, sw) {
  const v = D.aspects.filter(a => fit[a.id] > 0), tot = v.reduce((t, a) => t + fit[a.id], 0);
  if (!tot) return '';
  const C = 2 * Math.PI * r;
  let off = 0, h = '';
  for (const a of v) {
    const L = (C * fit[a.id]) / tot;
    h += `<circle cx="${f1(cx)}" cy="${f1(cy)}" r="${f1(r)}" fill="none" stroke="${cc(a.id)}" stroke-width="${sw}" stroke-dasharray="${f1(Math.max(L - (v.length > 1 ? 3 : 0), 1))} ${f1(C)}" stroke-dashoffset="${f1(-off)}" transform="rotate(-90 ${f1(cx)} ${f1(cy)})"/>`;
    off += L;
  }
  return h;
}
const cross = (cx, cy, r, cls) => `<path${cls ? ` class="${cls}"` : ''} d="M${f1(cx - r)} ${f1(cy - r)}L${f1(cx + r)} ${f1(cy + r)}M${f1(cx + r)} ${f1(cy - r)}L${f1(cx - r)} ${f1(cy + r)}" stroke="var(--bad)" stroke-width="2.5"/>`;
function face(id, cx, cy, r, o = {}) {
  const p = D.P[id] || {}, sub = D.subs.has(id);
  let h = sub || o.noring ? '' : ring(cx, cy, r + (r < 13 ? 3 : 4), p.fit || {}, r < 13 ? 3.5 : 5);
  h += `<circle class="face" cx="${f1(cx)}" cy="${f1(cy)}" r="${f1(r)}" fill="${o.gray || sub || o.soft ? 'var(--soft)' : 'var(--face)'}" stroke="${sub ? 'var(--bad)' : o.stroke || 'var(--line2)'}" stroke-width="${sub ? 1.5 : 1}"/>`;
  const ini = o.text || initials(nameOf(id));
  const fs = Math.max(8, Math.min(15, r * (Array.from(ini).length > 1 ? 0.68 : 0.8)));
  h += `<text x="${f1(cx)}" y="${f1(cy + fs * 0.36)}" class="ini" style="font-size:${f1(fs)}px">${esc(ini)}</text>`;
  if (p.band === 'early') { const br = Math.max(3.5, Math.min(5.5, r * 0.28)); h += `<circle cx="${f1(cx + r * 0.78)}" cy="${f1(cy - r * 0.78)}" r="${f1(br)}" fill="#639922" stroke="var(--face)" stroke-width="1.5"/>`; }
  if (o.cross) h += cross(cx, cy, r);
  return h;
}
const avatar = (id, r) => { const w = 2 * r + 14; return `<svg width="${w}" height="${w}" viewBox="0 0 ${w} ${w}" aria-hidden="true">${face(id, r + 7, r + 7, r)}</svg>`; };
function xnode(id, x, y, r, o) {
  return `<g class="xn" data-p="${esc(id)}" tabindex="0" role="button" aria-label="${esc(nameOf(id))}"><circle class="altr" cx="${f1(x)}" cy="${f1(y)}" r="${f1(r + 8)}" fill="none" stroke="var(--accent)" stroke-width="3"/>${face(id, x, y, r, o)}</g>`;
}
const isChairSide = id => !!D.chair && (id === D.chair.id || D.groupOf[id] === 'chair');
// Name tags for revealed real authors, placed per view: below, above, right or left of the node,
// whichever stays inside the map and clear of the other real authors' rings and tags. Offsets are
// in screen units relative to the node's centre; the tag is drawn at full size in both views.
const RV_H = 44;
const rvName = id => trunc(D.P[id].name, 30);
const rvW = id => Math.max(104, Math.min(280, Array.from(rvName(id)).length * 8.9 + 26));
const rvR = id => D.majors.has(id) ? D.R(id) : 11;
function placeTags(view) {
  const s = view === 'c' ? D.k : 1, out = {}, boxes = [];
  const at = id => { const q = D.pos[id]; return view === 'c' ? (q.cx == null ? null : [q.cx, q.cy]) : [q.ax, q.ay]; };
  const ids = [...D.real].filter(id => D.onMap.has(id) && at(id)).sort((a, b) => (D.holdout.authors.find(x => x.id === a).overall || 999) - (D.holdout.authors.find(x => x.id === b).overall || 999));
  for (const id of ids) { const [x, y] = at(id), r = (rvR(id) + 19) * s; boxes.push([x - r, y - r, x + r, y + r]); }
  const hit = (b, c) => b[0] < c[2] && c[0] < b[2] && b[1] < c[3] && c[1] < b[3];
  for (const id of ids) {
    const [x, y] = at(id), w = rvW(id), r = (rvR(id) + 19) * s;
    const cands = [[0, r + 4 + RV_H / 2], [0, -(r + 4 + RV_H / 2)], [r + 6 + w / 2, 0], [-(r + 6 + w / 2), 0]];
    let best = null;
    for (const [ox, oy] of cands) {
      const cx = Math.min(W - 4 - w / 2, Math.max(4 + w / 2, x + ox)), cy = y + oy;
      if (cy - RV_H / 2 < 4 || cy + RV_H / 2 > D.H - 4) continue;
      const b = [cx - w / 2, cy - RV_H / 2, cx + w / 2, cy + RV_H / 2];
      const t = { dx: cx - x, top: cy - RV_H / 2 - y, b };
      if (!best) best = t;
      if (!boxes.some(c => hit(b, c))) { best = t; break; }
    }
    if (!best) best = { dx: 0, top: r + 4, b: [x, y, x, y] };
    boxes.push(best.b);
    out[id] = best;
  }
  return out;
}
function rvLabel(id, t, s, cls) {
  if (!t) return '';
  const w = rvW(id);
  return `<g class="rvp ${cls}" transform="scale(${(1 / s).toFixed(4)})"><rect x="${f1(t.dx - w / 2)}" y="${f1(t.top)}" width="${f1(w)}" height="${RV_H}" rx="9"/><text class="rvk" x="${f1(t.dx)}" y="${f1(t.top + 16)}">REAL AUTHOR</text><text class="rvn" x="${f1(t.dx)}" y="${f1(t.top + 35)}">${esc(rvName(id))}</text></g>`;
}

function buildMap() {
  const H = D.H, k = D.k;
  svg.setAttribute('viewBox', `0 0 ${W} ${f1(H)}`);
  let h = '<g class="lay-aspect">';
  for (const hb of D.hubs) {
    // Largest font whose wrapped label fits the hub; the full label is in the tooltip.
    const a = D.aspectById[hb.id];
    let fs = 0, lines = [];
    for (const [f, n] of [[hb.r >= 56 ? 16 : 15, 2], [13, 3], [12, 3], [11, 3]]) {
      fs = f; lines = wrap(a.label, Math.floor((1.75 * hb.r) / (f * 0.55)), n);
      if (!lines.some(l => l.endsWith('…'))) break;
    }
    h += `<g class="hubg" data-a="${esc(a.id)}"><title>${esc(a.label)}${a.query ? ': ' + esc(a.query) : ''}</title>`;
    h += `<circle class="hc" cx="${f1(hb.x)}" cy="${f1(hb.y)}" r="${hb.r}" fill="${cc(a.id)}" fill-opacity=".14" stroke="${cc(a.id)}" stroke-opacity=".6"/>`;
    lines.forEach((t, i) => { const y = hb.y + (i - (lines.length - 1) / 2) * fs * 1.2 + fs * 0.36; h += `<text x="${f1(hb.x)}" y="${f1(y)}" class="hub" style="font-size:${fs}px" fill="${ct(a.id)}">${esc(t)}</text>`; });
    h += `<text x="${f1(hb.x)}" y="${f1(hb.y + hb.r + 20)}" class="cap thin-l"></text></g>`;
  }
  for (const id of D.majors) {
    const p = D.P[id], q = D.pos[id];
    for (const hb of D.hubs) { const f = p.fit[hb.id]; if (f > 0) h += `<line class="al" data-p="${esc(id)}" x1="${f1(q.ax)}" y1="${f1(q.ay)}" x2="${f1(hb.x)}" y2="${f1(hb.y)}" stroke="${cc(hb.id)}" stroke-width="${f1(1 + (2.4 * f) / D.fmax)}" stroke-opacity=".45"/>`; }
  }
  h += '</g><g class="lay-circle">';
  const capFs = f1(Math.max(11, 13 * k));
  for (const g of D.groups) {
    if (g.chair) continue;
    h += `<circle class="bub${g.sub ? ' subc' : ''}" cx="${f1(g.x)}" cy="${f1(g.y)}" r="${f1(g.Rs)}" fill="var(--bubble)" stroke="var(--line2)" stroke-dasharray="6 5"/>`;
    if (g.label) h += `<text x="${f1(g.x)}" y="${f1(g.y - g.Rs + 14 * k + 1)}" class="cap" style="font-size:${capFs}px">${esc(trunc(g.label, Math.max(8, Math.floor((g.Rs * 2) / 7))))}</text>`;
    if (g.sub) h += `<text x="${f1(g.x)}" y="${f1(g.y + g.Rs + 13)}" class="cap rv-t" style="fill:var(--bad);font-size:12px">with the submitting authors</text>`;
  }
  if (D.hidden.circles || D.hidden.people) h += `<text x="${W / 2}" y="${f1(H - 6)}" class="cap" style="font-size:12px">Showing circles with a top match. Hidden here: ${D.hidden.circles ? plural(D.hidden.circles, 'smaller circle') + ', ' : ''}${plural(D.hidden.people, 'person', 'people')}.</text>`;
  for (const [a, b, n] of D.edges) {
    if (isChairSide(a) || isChairSide(b)) continue;
    const p = D.pos[a], q = D.pos[b];
    if (!p || !q || p.cx == null || q.cx == null) continue;
    const same = D.groupOf[a] === D.groupOf[b];
    h += `<line x1="${f1(p.cx)}" y1="${f1(p.cy)}" x2="${f1(q.cx)}" y2="${f1(q.cy)}" stroke="var(--line2)" stroke-width="${f1((1 + Math.min(+n || 1, 5) * 0.35) * Math.max(k, 0.7))}"${same ? '' : ' stroke-dasharray="4 5"'}/>`;
  }
  h += '</g>';
  const cg = D.groups.find(g => g.chair);
  if (cg) {
    h += '<g class="lay-circle ae">';
    h += `<circle cx="${f1(cg.x)}" cy="${f1(cg.y)}" r="${f1(cg.Rs)}" fill="none" stroke="var(--accent)" stroke-width="1.5" stroke-dasharray="6 5"/><text x="${f1(cg.x)}" y="${f1(cg.y - cg.Rs + 14 * k + 1)}" class="cap" style="fill:var(--accent);font-size:${capFs}px">Your circle</text>`;
    const you = D.pos[D.chair.id];
    const ln = (p, q) => `<line x1="${f1(p.cx)}" y1="${f1(p.cy)}" x2="${f1(q.cx)}" y2="${f1(q.cy)}" stroke="var(--accent)" stroke-width="2" stroke-opacity=".7"/>`;
    for (const c of D.contacts) { const q = D.pos[c]; if (q && q.cx != null) h += ln(you, q); }
    for (const [a, b] of D.edges) {
      if (!(isChairSide(a) || isChairSide(b)) || a === D.chair.id || b === D.chair.id) continue;
      const p = D.pos[a], q = D.pos[b];
      if (p && q && p.cx != null && q.cx != null) h += ln(p, q);
    }
    for (const id of cg.ids) {
      const q = D.pos[id];
      if (id === D.chair.id) h += `<g class="you"><title>${esc(D.chair.name || 'You')} (chair / AE)</title>${face(id, q.cx, q.cy, 18 * k, { text: 'You', soft: true, stroke: 'var(--accent)', noring: true })}</g>`;
      else h += xnode(id, q.cx, q.cy, 12 * k, { stroke: 'var(--accent)', soft: true });
    }
    h += '</g>';
  }
  h += '<g class="lay-circle">';
  for (const g of D.groups) if (!g.chair) for (const id of g.ids) if (!D.onMap.has(id)) { const q = D.pos[id]; h += xnode(id, q.cx, q.cy, 12 * k); }
  h += '</g><g id="people">';
  const tagsA = D.real.size ? placeTags('a') : {}, tagsC = D.real.size ? placeTags('c') : {};
  const ids = [...D.onMap].sort((a, b) => (D.majors.has(a) ? D.R(a) : 0) - (D.majors.has(b) ? D.R(b) : 0));
  for (const id of ids) {
    const p = D.P[id], q = D.pos[id], major = D.majors.has(id);
    h += `<g class="pn${major ? '' : ' minor'}" data-p="${esc(id)}" tabindex="0" role="button" aria-label="${esc(p.name)}" style="transform:translate(${f1(q.ax)}px,${f1(q.ay)}px) scale(1)">`;
    const deco = R => `<circle class="halo" r="${f1(R + 13)}" fill="none" stroke="var(--ink)" stroke-width="1.3" stroke-dasharray="4 4"/><circle class="altr" r="${f1(R + 9)}" fill="none" stroke="var(--accent)" stroke-width="3"/>`;
    const rv = D.real.has(id), rR = rvR(id);
    if (rv) h += `<g class="rv rvb"><circle class="rvh" r="${f1(rR + 19)}"/><circle class="rvr" r="${f1(rR + 11)}"/></g>`;
    if (major) { const R = D.R(id); h += deco(R) + face(id, 0, 0, R) + cross(0, 0, R, 'x'); }
    else {
      h += `<g class="dotv">${deco(4.5)}<circle r="9" fill="transparent"/><circle class="face" r="4.5" fill="var(--line2)"/>${cross(0, 0, 6, 'x')}</g>`;
      h += `<g class="facev">${deco(11)}${face(id, 0, 0, 11)}${cross(0, 0, 11, 'x')}</g>`;
    }
    if (rv) h += `<g class="rv rvf">${rvLabel(id, tagsA[id], 1, 'rvl-a')}${rvLabel(id, tagsC[id], k, 'rvl-c')}</g>`;
    h += '</g>';
  }
  svg.innerHTML = h + '</g>';
}

function updateMap() {
  const m = S.mode, T = new Set(activeMembers(m)), al = alts(), ch = chairOn(), circ = S.view === 'circle';
  const kk = Math.round(D.k * 1000) / 1000;
  for (const g of svg.querySelectorAll('.pn')) {
    const id = g.dataset.p, p = D.P[id], q = D.pos[id];
    g.style.transform = circ && q.cx != null ? `translate(${f1(q.cx)}px,${f1(q.cy)}px) scale(${kk})` : `translate(${f1(q.ax)}px,${f1(q.ay)}px) scale(1)`;
    g.classList.toggle('gone', circ && q.cx == null);
    g.classList.toggle('team', T.has(id));
    g.classList.toggle('faded', faded(id, m));
    g.classList.toggle('cf', m === 'reviewer' && !!p.conflict);
    g.classList.toggle('sel', S.sel === id);
    g.classList.toggle('dec', ch && !!S.declined[id]);
    g.classList.toggle('alt', al.has(id));
    g.classList.toggle('real', S.reveal && D.real.has(id));
  }
  // Revealed authors are drawn last, so their rings and tags sit on top of everyone else.
  if (S.reveal) for (const g of svg.querySelectorAll('.pn.real')) if (g.nextElementSibling) g.parentNode.appendChild(g);
  for (const l of svg.querySelectorAll('.al')) l.classList.toggle('dim', faded(l.dataset.p, m));
  for (const g of svg.querySelectorAll('.xn')) { g.classList.toggle('alt', al.has(g.dataset.p)); g.classList.toggle('sel', S.sel === g.dataset.p); }
  for (const g of svg.querySelectorAll('.hubg')) {
    const t = thinInfo(D.aspectById[g.dataset.a], m);
    g.classList.toggle('thin', !!t);
    g.querySelector('.thin-l').textContent = t ? t.short : '';
  }
}

/* ---------- list ---------- */
function bandPill(p) { return p.band ? `<span class="band ${esc(p.band)}">${SHORT[p.band] || esc(p.band)}</span>` : '<span class="band none" title="career band: not enough data">n/a</span>'; }
function drawList() {
  const m = S.mode, el = $('list');
  el.style.setProperty('--n', Math.max(1, D.aspects.length));
  el.innerHTML = D.aspects.map(a => {
    let h = `<div><div class="lh"><i style="background:${cc(a.id)}"></i><span title="${esc(a.label)}">${esc(a.label)}</span></div>`;
    const ids = D.top[a.id];
    h += ids.map(id => {
      const p = D.P[id], f = p.fit[a.id] || 0, rv = S.reveal && D.real.has(id);
      const rt = rv ? '<span class="rtag">real author</span>' : '';
      if (m === 'reviewer' && p.conflict) return `<div class="lrow struck${rv ? ' real' : ''}" title="${esc(p.name)}">${avatar(id, 12)}<div><b>${esc(p.name)}</b><small>removed: ${esc(p.conflict)}</small>${rt}</div></div>`;
      return `<button class="lrow${faded(id, m) && !rv ? ' dim' : ''}${S.sel === id ? ' on' : ''}${rv ? ' real' : ''}" data-p="${esc(id)}" title="${esc(p.name)}${p.institution ? ' · ' + esc(p.institution) : ''}">${avatar(id, 12)}<div><b>${esc(p.name)}</b>${rt}<span class="lbar"><span class="trk"><i style="width:${f1((100 * f) / D.fmax)}%;background:${cc(a.id)}"></i></span>${bandPill(p)}</span></div></button>`;
    }).join('');
    const t = thinInfo(a, m);
    if (t) h += `<div class="thinbox">${esc(t.msg)}${t.searched ? `<small>Searched: ${esc(t.searched)}</small>` : ''}</div>`;
    else if (!ids.length) h += '<div class="lempty">Nobody close.</div>';
    return h + '</div>';
  }).join('');
}

/* ---------- reveal (runs with a held-out paper) ---------- */
// Where a found author stands: rank in top_overall and in each aspect's top list.
function realPlace(a) {
  if (!D.onMap.has(a.id)) return 'in the results, but not close on any aspect';
  const rk = D.aspects.map(x => ({ x, r: D.top[x.id].indexOf(a.id) + 1 })).filter(v => v.r).sort((u, v) => u.r - v.r);
  const parts = [];
  if (a.overall) parts.push(`<b>#${a.overall} overall</b>`);
  rk.slice(0, 2).forEach(v => parts.push(`<b>#${v.r}</b> for <span style="color:${ct(v.x.id)}">${esc(v.x.label)}</span>`));
  if (rk.length > 2) parts.push(`${rk.length - 2} more aspect${rk.length > 3 ? 's' : ''}`);
  return parts.length ? parts.join(' · ') : 'on the map, outside the 10 closest for every aspect';
}
// Found authors, best placed first: overall rank, then best aspect rank, then fit.
function foundReal() {
  const key = a => D.onMap.has(a.id) ? [a.overall || 999, Math.min(999, ...D.aspects.map(x => D.top[x.id].indexOf(a.id) + 1 || 999)), -D.fbest(D.P[a.id])] : [1e4, 1e4, 0];
  const f = D.holdout ? D.holdout.authors.filter(a => a.found) : [];
  return f.sort((u, v) => { const x = key(u), y = key(v); return x[0] - y[0] || x[1] - y[1] || x[2] - y[2]; });
}
function bestReal() { const f = foundReal().filter(a => D.onMap.has(a.id)); return f.length ? f[0].id : null; }
function drawReveal() {
  const ho = D.holdout, b = $('reveal'), el = $('rvnote');
  b.hidden = !ho;
  b.textContent = S.reveal ? 'Hide the real authors' : 'Reveal the real authors';
  b.classList.toggle('ghost', !!S.reveal);
  b.setAttribute('aria-pressed', !!S.reveal);
  el.hidden = !ho || !S.reveal;
  if (el.hidden) { el.innerHTML = ''; return; }
  const doi = safeUrl(/^10\./.test(ho.doi) ? 'https://doi.org/' + ho.doi : ho.doi);
  const cite = `“${esc(ho.title)}”${ho.venue ? `, <i>${esc(ho.venue)}</i>` : ''}${ho.year ? `, ${esc(ho.year)}` : ''}`;
  const full = `${ho.title}${ho.venue ? ', ' + ho.venue : ''}${ho.year ? ', ' + ho.year : ''}`;
  let h = `<div class="rvh1"><span class="rvk2">Held-out paper</span>${doi ? `<a class="rvt" href="${esc(doi)}" target="_blank" rel="noopener" title="${esc(full)}">${cite}</a>` : `<span class="rvt" title="${esc(full)}">${cite}</span>`}</div>`;
  const found = foundReal(), miss = ho.authors.filter(a => !a.found);
  h += `<div class="rvrow"><span class="rvsum">Found <b>${found.length}</b> of ${plural(ho.authors.length, 'real author')}${found.length ? ':' : '.'}</span>`;
  h += found.map(a => `<button class="rva${S.sel === a.id ? ' on' : ''}" data-p="${esc(a.id)}" title="${esc(a.name)}: ${esc(realPlace(a).replace(/<[^>]+>/g, ''))}">${avatar(a.id, 11)}<b>${esc(a.name)}</b><span>${realRank(a)}</span></button>`).join('');
  if (miss.length) h += `<span class="rvmiss">Not found: ${miss.map(a => esc(a.name) + (a.earlier === false ? ' (no earlier work to find)' : '')).join(', ')}.</span>`;
  h += '</div>';
  // Say what the tool was given in this run: a reviewer showcase may enter the real authors as
  // submitting authors (they are then crossed out as reviewers), so never claim they were hidden.
  const given = ho.authors.filter(a => D.subs.has(a.id));
  const saw = ho.before ? `The tool saw only work published before ${esc(ho.before)}, without this paper` : 'The tool did not see this paper';
  h += given.length
    ? `<div class="rvfoot">${saw}. Its authors were entered as submitting authors, so reviewer mode crosses them out.</div>`
    : `<div class="rvfoot" title="${esc(ho.note)}">${saw}, and was not told the authors.</div>`;
  el.innerHTML = h;
}
// Short rank for the author chip: overall rank, else the best aspect rank.
function realRank(a) {
  if (!D.onMap.has(a.id)) return 'not close on any aspect';
  if (a.overall) return `#${a.overall} overall`;
  const rk = D.aspects.map(x => ({ x, r: D.top[x.id].indexOf(a.id) + 1 })).filter(v => v.r).sort((u, v) => u.r - v.r)[0];
  return rk ? `#${rk.r} for ${esc(rk.x.label)}` : 'on the map, outside the top 10';
}

/* ---------- detail panel ---------- */
function career(p) {
  const s = p.seniority, Y = D.year, fy = s.first_year;
  const y0 = Math.min(Y - 26, fy ? fy - 2 : Y - 26), x = y => 10 + (y - y0) * (300 / (Y - y0));
  const eS = Y - (D.cut.early_below_years ?? 8), sE = Y - (D.cut.senior_from_years ?? 15);
  let h = `<svg viewBox="0 0 320 70" width="100%" role="img" aria-label="${fy ? `First paper ${fy}` : 'Career'}">`;
  h += `<rect x="${f1(x(y0))}" y="22" width="${f1(x(sE) - x(y0))}" height="14" fill="var(--senior-s)"/><rect x="${f1(x(sE))}" y="22" width="${f1(x(eS) - x(sE))}" height="14" fill="var(--mid-s)"/><rect x="${f1(x(eS))}" y="22" width="${f1(x(Y) - x(eS))}" height="14" fill="var(--early-s)"/>`;
  h += `<text x="${f1((x(y0) + x(sE)) / 2)}" y="52" class="cap">senior</text><text x="${f1((x(sE) + x(eS)) / 2)}" y="52" class="cap">mid</text><text x="${f1((x(eS) + x(Y)) / 2)}" y="52" class="cap">early</text>`;
  if (fy) {
    const fx = x(fy), anc = fx < 70 ? 'start' : fx > 250 ? 'end' : 'middle', dx = anc === 'start' ? -2 : anc === 'end' ? 2 : 0;
    h += `<rect x="${f1(fx)}" y="27" width="${f1(Math.max(2, x(Y) - fx))}" height="4" rx="2" fill="var(--ink)" opacity=".7"/>`;
    h += `<path d="M${f1(fx)} 17 L${f1(fx)} 36" stroke="var(--ink)" stroke-width="1.5"/><text x="${f1(fx + dx)}" y="13" class="cap" style="fill:var(--ink);font-weight:600;text-anchor:${anc}">first paper ${fy}</text>`;
  }
  return h + `<text x="${f1(x(y0))}" y="68" class="cap" style="text-anchor:start">${y0}</text><text x="${f1(x(Y))}" y="68" class="cap" style="text-anchor:end">${Y}</text></svg>`;
}
function signals(s) {
  const v = [
    s.recent_papers != null ? plural(s.recent_papers, 'paper') : 'unknown',
    s.last_author_share != null ? (s.last_author_share > 0 ? `${Math.round(s.last_author_share * 100)}% of them` : 'none') : 'unknown',
    s.supervises != null ? (s.supervises > 0 ? plural(s.supervises, 'early-career first author') : 'none yet') : 'unknown',
    s.orcid_title || 'empty',
  ];
  return '<div class="sig">' + v.map((t, i) => `<div><small>${SIGL[i]}</small>${esc(t)}</div>`).join('') + '</div>';
}
function paper(e) {
  const doi = typeof e.doi === 'string' ? (/^10\./.test(e.doi) ? 'https://doi.org/' + e.doi : e.doi) : null;
  const url = safeUrl(doi) || (e.work_id && /^W\d+$/.test(e.work_id) ? 'https://openalex.org/' + e.work_id : null);
  const a = D.aspectById[e.aspect], t = esc(e.title || 'Untitled');
  return `<div class="pp"><i style="background:${cc(e.aspect)}" title="${a ? esc(a.label) : ''}"></i><div class="ppt">${url ? `<a href="${esc(url)}" target="_blank" rel="noopener">${t}</a>` : t}${e.venue ? `<small>${esc(e.venue)}</small>` : ''}</div><span>${esc(e.year ?? '')}</span></div>`;
}
function circleName(p) {
  const c = D.circleOfId[p.id] || (p.circle != null ? D.circleById[String(p.circle)] : null);
  if (!c || c.members.length < 2) return '';
  return c.label ? 'circle: ' + c.label : 'circle ' + c.id;
}
function drawDetail() {
  const el = $('detail'), id = S.sel, p = D && D.P[id];
  if (!p) { el.innerHTML = '<h2>Details</h2><p class="muted">Pick a person on the map or in the list to see their papers.</p>'; return; }
  const m = S.mode, sen = p.seniority;
  let h = `<div class="who">${avatar(id, 24)}<div><div class="nm">${esc(p.name)}</div><div>`;
  h += p.band ? `<span class="band ${esc(p.band)}">${BAND[p.band] || esc(p.band)}</span>` : '<span class="band none">career band: not enough data</span>';
  const cn = circleName(p);
  if (cn) h += ` <span class="muted">· ${esc(cn)}</span>`;
  h += '</div></div></div>';
  if (p.institution) h += `<div class="inst muted">${esc(p.institution)}</div>`;
  const tags = [];
  if (S.reveal && D.real.has(id)) tags.push('<span class="tag real">real author of the held-out paper</span>');
  if (D.subs.has(id)) tags.push('<span class="tag bad">submitting author</span>');
  if (D.contacts.has(id)) tags.push('<span class="tag acc">your co-author</span>');
  if (teamOf(m).members.includes(id)) tags.push(`<span class="tag">in the ${m} team</span>`);
  if (S.picked.includes(id) && chairOn()) tags.push('<span class="tag acc">alternate</span>');
  if (tags.length) h += `<div>${tags.join(' ')}</div>`;
  const links = [], oa = oaUrl(p);
  if (oa) links.push(`<a href="${esc(oa)}" target="_blank" rel="noopener">OpenAlex profile</a>`);
  if (p.orcid) links.push(`<a href="${esc('https://orcid.org/' + String(p.orcid).replace(/^https?:\/\/orcid\.org\//i, ''))}" target="_blank" rel="noopener">ORCID</a>`);
  if (links.length) h += `<div class="links">${links.join('')}</div>`;
  if (m === 'reviewer' && p.conflict) h += `<div class="cfbox">Removed: ${esc(p.conflict)}.</div>`;
  if (S.declined[id] && chairOn()) h += '<div class="cfbox">Declined. Alternates are marked on the map.</div>';
  if (D.onMap.has(id)) {
    h += '<h3>Fit by aspect</h3>' + D.aspects.map(a => {
      const f = p.fit[a.id] || 0;
      return `<div class="fr" title="${f ? 'fit ' + f.toFixed(2) : 'not close'}"><span style="color:${ct(a.id)}">${esc(a.label)}</span><span class="trk"><i style="width:${f1((100 * f) / D.fmax)}%;background:${cc(a.id)}"></i></span></div>`;
    }).join('');
  }
  if (sen) {
    h += '<h3>Career</h3>' + career(p) + signals(sen);
    if (sen.note) h += `<div class="wnbox">${esc(sen.note)}</div>`;
  } else if (D.onMap.has(id)) h += '<h3>Career</h3><p class="muted">Not enough public data for a career band.</p>';
  const c = D.circleOfId[id], mates = c ? c.members.filter(k => k !== id) : [];
  h += '<h3>Inner circle</h3>';
  h += mates.length
    ? `<div class="mates">${mates.slice(0, 14).map(k => `<button class="mate" data-p="${esc(k)}" title="${esc(nameOf(k))}" aria-label="${esc(nameOf(k))}">${avatar(k, 11)}</button>`).join('')}<span class="muted">${mates.length + 1} people who publish together${mates.length > 14 ? `, ${mates.length - 14} not shown` : ''}</span></div>`
    : '<p class="muted">No co-authors among the people found.</p>';
  if (D.onMap.has(id) || p.why) {
    h += '<h3>Why</h3>' + (p.why ? `<p class="why">“${esc(p.why)}”</p><div class="muted" style="font-size:12px;margin-top:3px">Written by the LLM from the papers below only.</div>` : '<p class="muted">No summary for this person.</p>');
    h += '<h3>Evidence</h3>' + (p.evidence.length ? p.evidence.map(paper).join('') : '<p class="muted">No evidence papers in this run.</p>');
  }
  el.innerHTML = h;
}

/* ---------- team and path to yes ---------- */
function drawTeam() {
  const m = S.mode, t = teamOf(m), ch = chairOn(), act = activeMembers(m), el = $('team');
  if (!t.members.length) { el.innerHTML = '<p class="muted">No team: nobody is close enough on any aspect.</p>'; return; }
  const list = t.members.concat(ch ? S.picked.filter(id => !t.members.includes(id) && D.P[id]) : []);
  let h = list.map(id => {
    const p = D.P[id], dec = ch && S.declined[id], alt = !t.members.includes(id);
    const tag = dec ? '<span class="tag bad">declined</span>' : alt ? '<span class="tag acc">alternate</span>' : m === 'reviewer' && id === t.early_pick ? '<span class="tag">early-career pick</span>' : '';
    return `<button class="mem${S.sel === id ? ' on' : ''}${dec ? ' dec' : ''}" data-p="${esc(id)}" title="${esc(p.name)}${p.institution ? ' · ' + esc(p.institution) : ''}">${avatar(id, 20)}<span class="n2">${esc(p.name)}</span><span class="sq">${D.aspects.map(a => `<i title="${esc(a.label)}" style="background:${p.fit[a.id] > 0 ? cc(a.id) : 'var(--soft)'}"></i>`).join('')}</span>${tag}</button>`;
  }).join('');
  const cov = D.aspects.map(a => act.some(id => D.P[id].fit[a.id] > 0 || t.covers[a.id] === id));
  h += `<div class="meter"><div><div class="mbar">${D.aspects.map((a, k) => `<i title="${esc(a.label)}" style="background:${cov[k] ? cc(a.id) : 'var(--soft)'}"></i>`).join('')}</div><div class="muted" style="margin-top:5px">aspects covered</div></div><div class="big">${cov.filter(Boolean).length}/${D.aspects.length}</div></div>`;
  const circ = new Set(act.map(id => D.circleOfId[id] ? 'c' + D.circleOfId[id].id : 'own' + id)).size;
  h += `<div class="facts"><div><b>${circ}</b>different circles</div><div><div class="mix">${act.map(id => bandPill(D.P[id])).join('')}</div>career mix</div>${m === 'reviewer' ? `<div><b>${act.filter(id => D.P[id].band === 'early').length}</b>early career</div>` : ''}</div>`;
  const miss = D.aspects.filter((a, k) => !cov[k]);
  if (miss.length) h += `<div class="teamwarn">Nobody in this team covers: ${miss.map(a => esc(a.label)).join(', ')}.${miss.some(a => t.missing.includes(a.id)) ? ' The search found nobody close enough for it.' : ''}</div>`;
  el.innerHTML = h;
}
function pathCard(id) {
  const x = D.paths[id], p = D.P[id], dec = !!S.declined[id];
  const you = '<circle cx="36" cy="62" r="19" fill="var(--soft)" stroke="var(--accent)"/><text x="36" y="67" class="ini" style="font-size:13px">You</text>';
  let h = '';
  if (!x) h = `<line x1="56" y1="62" x2="216" y2="62" stroke="var(--line2)" stroke-width="2" stroke-dasharray="5 5"/>${you}${face(id, 244, 62, 18)}<text x="140" y="120" class="cap">no path computed for this person</text>`;
  else if (!dec) {
    const v = (x.via || [])[0];
    if (v) {
      const vn = v.name || nameOf(v.id), more = x.via.length - 1, jp = v.joint_papers;
      h += '<line x1="55" y1="62" x2="125" y2="62" stroke="var(--accent)" stroke-width="2"/><line x1="155" y1="62" x2="216" y2="62" stroke="var(--accent)" stroke-width="2"/>' + you;
      h += `<g><title>${esc(vn)}</title><circle cx="140" cy="62" r="15" fill="var(--soft)" stroke="var(--accent)"/><text x="140" y="66" class="ini" style="font-size:11px">${esc(initials(vn))}</text></g>` + face(id, 244, 62, 18);
      h += `<text x="140" y="112" class="cap">via ${esc(trunc(vn, 28))}</text><text x="140" y="130" class="cap">${jp != null ? plural(jp, 'joint paper') : 'joint papers'}${more > 0 ? ` · ${plural(more, 'more contact')}` : ''}</text>`;
    } else h += `<line x1="56" y1="62" x2="216" y2="62" stroke="var(--line2)" stroke-width="2" stroke-dasharray="5 5"/>${you}${face(id, 244, 62, 18)}<text x="140" y="120" class="cap">no shared contact: cold invitation</text>`;
  } else {
    h += face(id, 34, 82, 16, { gray: 1, cross: 1 }) + '<line x1="56" y1="74" x2="100" y2="50" stroke="var(--line2)" stroke-width="1.5"/><line x1="56" y1="90" x2="100" y2="116" stroke="var(--line2)" stroke-width="1.5"/>';
    const bub = (cy, ids, lbl, ly) => {
      ids = (ids || []).filter(a => D.P[a]);
      const show = ids.slice(0, 3), more = ids.length - show.length;
      let s = `<ellipse cx="192" cy="${cy}" rx="86" ry="25" fill="var(--bubble)" stroke="var(--line2)" stroke-dasharray="4 4"/><text x="192" y="${ly}" class="cap">${lbl}</text>`;
      if (!ids.length) return s + `<text x="192" y="${cy + 4}" class="cap">none found</text>`;
      s += show.map((a, k) => `<g class="alt" data-a="${esc(a)}" tabindex="0" role="button" aria-label="Add ${esc(nameOf(a))} to alternates"><title>${esc(nameOf(a))}: add to alternates</title>${face(a, 192 + (k - (show.length - 1) / 2) * 44 - (more ? 12 : 0), cy, 12)}</g>`).join('');
      if (more) s += `<text x="${f1(192 + ((show.length - 1) / 2) * 44 + 6)}" y="${cy + 4}" class="cap" style="text-anchor:start">+${more}</text>`;
      return s;
    };
    h += bub(48, x.alternates_same_circle, 'same inner circle', 15) + bub(122, x.alternates_other_circle, 'another circle, same aspect', 90);
  }
  return `<div class="pc"><div class="pcn" title="${esc(p.name)}">${esc(p.name)}</div><svg viewBox="0 0 280 152" role="img" aria-label="Path to ${esc(p.name)}">${h}</svg><button class="btn small${dec ? ' ghost' : ''}" data-dec="${esc(id)}">${dec ? 'Undo' : 'Declined'}</button></div>`;
}
function drawPath() {
  const el = $('path'), t = teamOf('reviewer');
  if (!D.chair) { el.innerHTML = '<p class="muted">Add yourself as chair under "Submitting authors and chair" and run again: we then show the co-authors you share with each reviewer, and who fits next after a decline.</p>'; return; }
  el.innerHTML = t.members.map(pathCard).join('') || '<p class="muted">No reviewer team to show.</p>';
}

/* ---------- aspects (editable draft) ---------- */
function draftState() {
  const proj = $('project').value.trim();
  const projChanged = proj !== (S.draft.split || '').trim();
  const run = D ? D.aspects : [], asp = S.draft.aspects;
  const aspChanged = asp.length !== run.length || asp.some((a, i) => !run[i] || a.src !== run[i].id || a.label.trim() !== run[i].label || (a.query || '').trim() !== (run[i].query || '').trim());
  const ctxChanged = ctxKey(S.draft) !== S.draft.ctxBase;
  // A different project (not a reworded one) should not inherit the loaded run's submitting authors.
  const newProject = !!D && projChanged && !!S.draft.split && !sameProject(proj, S.draft.split);
  const staleSubs = newProject ? S.draft.subs.filter(x => (S.draft.runSubs || []).includes(x.id)) : [];
  return { proj, projChanged, aspChanged, ctxChanged, newProject, staleSubs };
}
// Word overlap of two project texts: fixing a typo keeps the project, pasting a new one does not.
function sameProject(a, b) {
  const words = t => new Set(String(t).toLowerCase().match(/\p{L}{4,}/gu) || []);
  const A = words(a), B = words(b);
  if (!A.size || !B.size) return false;
  let n = 0;
  A.forEach(w => { if (B.has(w)) n++; });
  return n / (A.size + B.size - n) >= 0.5;
}
const ctxKey = dr => JSON.stringify([dr.subs.map(x => x.id), dr.chair ? dr.chair.id : null]);
function drawChips() {
  const dr = S.draft.aspects;
  let h = dr.map((a, i) => {
    const src = a.src && D && D.aspectById[a.src] ? D.aspectById[a.src] : null;
    const same = src && a.label.trim() === src.label && (a.query || '').trim() === (src.query || '').trim();
    const th = same ? thinInfo(src, S.mode) : null;
    const bg = src ? cs(src.id) : 'var(--soft)', fg = src ? ct(src.id) : 'var(--ink)', dot = src ? cc(src.id) : 'var(--line2)';
    return `<div class="chip${S.edit === i ? ' on' : ''}" data-i="${i}" style="background:${bg};color:${fg}" title="${esc(a.query || '')}"><i style="background:${dot}"></i><span contenteditable="true" spellcheck="false" data-i="${i}" role="textbox" aria-label="Aspect name">${esc(a.label)}</span>${th ? `<em>${esc(th.chip)}</em>` : ''}<button data-k="${i}" aria-label="Remove aspect ${esc(a.label)}">×</button></div>`;
  }).join('');
  h += `<button class="chip add" id="add"${dr.length >= 6 ? ' disabled title="At most 6 aspects"' : ''}>+ add aspect</button>`;
  $('chips').innerHTML = h;
  drawEditor();
  drawDirty();
}
function drawEditor() {
  const a = S.draft.aspects[S.edit];
  $('aed').hidden = !a;
  if (!a) return;
  if (document.activeElement !== $('aedl')) $('aedl').value = a.label;
  if (document.activeElement !== $('aedq')) $('aedq').value = a.query || '';
  const src = a.src && D && D.aspectById[a.src];
  $('aeds').textContent = src && src.searched && (a.query || '').trim() === (src.query || '').trim() ? `Searched: ${src.searched}` : (a.query || '').trim() ? 'Not searched yet: press Run again.' : 'No search text yet: the name is used.';
}
function openEditor(i) {
  if (S.edit === i) return;
  S.edit = i;
  $('chips').querySelectorAll('.chip[data-i]').forEach(c => c.classList.toggle('on', +c.dataset.i === i));
  drawEditor();
}
function drawDirty() {
  const st = draftState();
  let label = 'Find people', hint = '';
  if (!D || st.projChanged || !S.draft.aspects.length) hint = D && st.projChanged ? 'Project changed: it will be split into aspects again.' + (st.staleSubs.length ? ` The previous project's ${st.staleSubs.length > 1 ? 'submitting authors are' : 'submitting author is'} dropped.` : '') : '';
  else if (st.aspChanged || st.ctxChanged) { label = 'Run again'; hint = st.aspChanged ? 'Searches the edited aspects; unchanged ones come from the cache.' : 'Uses the new submitting authors and chair.'; }
  const ex = examplesOnly();
  if (ex) { label = 'Find people'; hint = offMsg(); }
  $('run').textContent = S.busy ? 'Working…' : label;
  $('run').disabled = S.busy || ex;
  $('runhint').textContent = S.busy ? '' : hint;
  $('runhint').classList.toggle('offnote', ex && !S.busy);
  $('dirty').textContent = D && !S.busy && !ex && !st.projChanged && st.aspChanged ? 'Aspects edited: press Run again to update the people.' : '';
}

/* ---------- submitting authors and chair ---------- */
function drawCtx() {
  const dr = S.draft;
  $('subs').innerHTML = dr.subs.map((x, i) => `<span class="tok" title="${esc(x.id)}"><span>${esc(x.name || x.id)}</span><button data-si="${i}" aria-label="Remove ${esc(x.name || x.id)}">×</button></span>`).join('');
  $('chtok').innerHTML = dr.chair ? `<span class="tok" title="${esc(dr.chair.id)}"><span>${esc(dr.chair.name || dr.chair.id)}</span><button data-ci="1" aria-label="Remove chair">×</button></span>` : '';
  $('chq').hidden = !!dr.chair;
  const parts = [];
  if (dr.subs.length) parts.push(plural(dr.subs.length, 'submitting author'));
  if (dr.chair) parts.push('chair: ' + (dr.chair.name || dr.chair.id));
  $('ctxsum').textContent = parts.join(' · ') || 'optional';
  drawDirty();
}
function picker(inp, box, onPick) {
  let timer = null, items = [], on = -1, seq = 0;
  const close = () => { box.innerHTML = ''; inp.setAttribute('aria-expanded', 'false'); items = []; on = -1; };
  const render = (list, note) => {
    items = list; on = list.length ? 0 : -1;
    box.innerHTML = list.map((x, i) => `<button type="button" data-i="${i}" class="${i === on ? 'on' : ''}" role="option">${esc(x.name || x.id)}<small>${[x.institution, x.works_count != null ? plural(x.works_count, 'work') : '', x.id].filter(Boolean).map(esc).join(' · ')}</small></button>`).join('') + (note ? `<p>${esc(note)}</p>` : '');
    inp.setAttribute('aria-expanded', box.innerHTML ? 'true' : 'false');
  };
  const choose = x => { if (x) onPick({ id: x.id, name: x.name || x.id }); inp.value = ''; close(); };
  inp.addEventListener('input', () => {
    clearTimeout(timer);
    const q = inp.value.trim();
    if (q.length < 2) { close(); return; }
    if (examplesOnly()) { render([], offMsg()); return; }
    const direct = /^A\d{3,}$/i.test(q) ? [{ id: q.toUpperCase(), name: q.toUpperCase(), institution: 'OpenAlex author id, as typed' }] : [];
    timer = setTimeout(async () => {
      const my = ++seq;
      render(direct, 'Searching…');
      try {
        const r = await api('/api/author?q=' + encodeURIComponent(q), { timeout: 15000 });
        if (my !== seq) return;
        const list = (Array.isArray(r) ? r : []).filter(x => x && x.id).slice(0, 8);
        render(direct.concat(list), list.length ? '' : 'Nobody found under that name.');
      } catch (e) {
        if (my !== seq) return;
        render(direct, e.offline ? 'Author search needs the server, which is not running. You can paste an OpenAlex author id (A…).' : e.message);
      }
    }, 350);
  });
  inp.addEventListener('keydown', e => {
    if (e.key === 'Escape') { close(); return; }
    if (!items.length) return;
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      e.preventDefault();
      on = (on + (e.key === 'ArrowDown' ? 1 : -1) + items.length) % items.length;
      box.querySelectorAll('button').forEach((b, i) => b.classList.toggle('on', i === on));
    } else if (e.key === 'Enter') { e.preventDefault(); choose(items[on]); }
  });
  box.addEventListener('mousedown', e => e.preventDefault());
  box.addEventListener('click', e => { const b = e.target.closest('button[data-i]'); if (b) choose(items[+b.dataset.i]); });
  inp.addEventListener('blur', () => setTimeout(close, 150));
}

/* ---------- stats, source, banner ---------- */
function drawStats() {
  const st = D.run.stats || {}, se = D.run.settings || {};
  const n = v => (v == null ? '–' : Number(v).toLocaleString('en'));
  const cost = st.cost_usd == null ? '–' : st.cost_usd > 0 && st.cost_usd < 0.005 ? '<$0.01' : '$' + Number(st.cost_usd).toFixed(2);
  let h = `<div><b>${n(st.searches)}</b>searches</div><div><b>${n(st.papers_read)}</b>papers read</div><div><b>${n(st.people_scored)}</b>people scored</div><div><b>${esc(cost)}</b>cost</div>`;
  if (st.seconds != null) h += `<div><b>${Number(st.seconds).toFixed(st.seconds < 10 ? 1 : 0)} s</b>time</div>`;
  const parts = ['OpenAlex' + (st.openalex_date ? `, ${st.from_cache ? 'cached' : 'fetched'} ${fmtDay(st.openalex_date)}` : '')];
  if (se.llm_model) parts.push(se.llm_model);
  h += `<div>${parts.map(esc).join(' · ')}</div>`;
  $('stats').innerHTML = h;
}
function drawSrc() {
  const r = D.run, when = r.created ? fmtWhen(r.created) : '';
  $('src').innerHTML = `Showing <b>${esc(r.name || 'run')}</b>${when ? ' · ' + esc(when) : ''} · ${esc(S.src)}`;
}
function drawServer() {
  const el = $('srv'), ex = examplesOnly(), pub = !!(S.server && S.health && S.health.public);
  el.classList.toggle('up', !!S.server && !ex);
  el.classList.toggle('ex', ex);
  el.textContent = S.server === null ? 'server: checking' : ex ? 'examples only' : S.server ? 'server: connected' : 'server: not running';
  el.title = (ex ? offMsg() : S.server ? `API at ${API || location.origin}` : 'Saved runs still work. Live search needs the server.') + ' Click to check again.';
  const sel = $('saved');
  sel.hidden = !S.server || !S.savedRuns.length;
  sel.setAttribute('aria-label', pub ? 'Example runs' : 'Saved runs');
  sel.innerHTML = `<option value="">${pub ? 'Examples…' : 'Saved runs…'}</option>` + S.savedRuns.map(r => `<option value="${esc(r.name)}">${esc(r.name)}${r.project ? ' – ' + esc(trunc(r.project, 40)) : ''}</option>`).join('');
  drawLive();
}
// Live public copy: the privacy note shows before anyone types, and the project box takes at most
// the server's limit. Examples only: Find people is off (drawDirty) and the pickers do not search.
function drawLive() {
  const h = S.health, pl = publicLive(), note = pl ? String(h.privacy_note || '') : '';
  $('privacy').hidden = !note;
  $('privacy').textContent = note;
  const mx = pl ? Math.floor(Number(h.max_project_chars)) : 0;
  if (mx > 0) $('project').maxLength = mx; else $('project').removeAttribute('maxlength');
  drawDirty();
}

/* ---------- drawing everything ---------- */
function drawAll() {
  if (!D) return;
  $('hint').textContent = HINT[S.mode];
  res.dataset.view = S.view;
  document.querySelectorAll('#views button').forEach(b => { b.classList.toggle('on', b.dataset.v === S.view); b.setAttribute('aria-pressed', b.dataset.v === S.view); });
  updateMap(); drawList(); drawDetail(); drawTeam(); drawPath(); drawReveal();
  if (!$('chips').contains(document.activeElement)) drawChips();
}
function applyMode() {
  document.body.dataset.mode = S.mode;
  document.querySelectorAll('#modes button').forEach(b => { b.classList.toggle('on', b.dataset.m === S.mode); b.setAttribute('aria-pressed', b.dataset.m === S.mode); });
  $('chair').checked = S.chair;
  document.body.classList.toggle('is-chair', S.chair);
  drawAll();
}
function setMode(m) { S.mode = m; if (m !== 'reviewer') S.chair = false; applyMode(); }
function pick(id, scroll) {
  if (!D || !D.P[id]) return;
  S.sel = id;
  updateMap(); drawList(); drawDetail(); drawTeam(); drawReveal();
  if (scroll && matchMedia('(max-width:860px)').matches) $('detail').scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}
let tt;
function toast(t) { const e = $('toast'); e.textContent = t; e.classList.add('on'); clearTimeout(tt); tt = setTimeout(() => e.classList.remove('on'), 2200); }
function runMsg(html, err) { const e = $('runmsg'); e.innerHTML = html || ''; e.classList.toggle('err', !!err); }
function setSteps(st) { $('steps').querySelectorAll('li').forEach((l, i) => { l.className = st[i] || ''; }); }
const stepsNow = () => [...$('steps').querySelectorAll('li')].map(l => l.className);

/* ---------- loading runs ---------- */
function loadRun(run, src) {
  if (!run || typeof run !== 'object' || !Array.isArray(run.aspects) || !Array.isArray(run.people)) throw new Error('this is not a run result (no aspects or people)');
  const first = !D;
  D = index(run);
  S.run = run; S.src = src; S.declined = {}; S.picked = []; S.edit = null;
  const ctx = run.context || {};
  S.draft = {
    split: run.project || '',
    aspects: D.aspects.map(a => ({ label: a.label, query: a.query || '', src: a.id })),
    // The sample's context ids are made up, so they are never sent to the API.
    subs: run.sample ? [] : (ctx.submitting_authors || []).filter(x => x && x.id).map(x => ({ id: x.id, name: x.name })),
    chair: !run.sample && D.chair ? { id: D.chair.id, name: D.chair.name } : null,
  };
  S.draft.ctxBase = ctxKey(S.draft);
  S.draft.runSubs = S.draft.subs.map(x => x.id);
  $('project').value = run.project || '';
  if (first) {
    const qm = Q.get('mode'), qv = Q.get('view');
    S.mode = MODES.includes(qm) ? qm : 'reviewer';
    S.chair = Q.get('chair') ? Q.get('chair') === '1' && S.mode === 'reviewer' : S.mode === 'reviewer' && !!D.chair;
    if (['aspect', 'circle', 'list'].includes(qv)) S.view = qv;
  }
  const t = teamOf(S.mode).members;
  S.sel = t[0] || (run.top_overall || []).find(id => D.P[id]) || [...D.onMap][0] || null;
  // A held-out paper's authors stay hidden until "Reveal" (or ?reveal=1 on the first load).
  S.reveal = first && Q.get('reveal') === '1' && !!D.holdout;
  if (S.reveal) S.sel = bestReal() || S.sel;
  document.body.classList.remove('no-run');
  $('sample').hidden = !run.sample;
  setSteps(['done', 'done', 'done', 'done']);
  buildMap(); drawChips(); drawCtx(); drawStats(); drawSrc(); applyMode();
}
async function getJSON(url) {
  let r;
  try { r = await fetch(url, { cache: 'no-cache' }); }
  catch (e) { throw new Error(location.protocol === 'file:' ? 'the browser does not let a page opened from disk read files' : 'not reachable'); }
  if (!r.ok) throw new Error(`${r.status} ${r.statusText || 'error'}`);
  try { return await r.json(); } catch (e) { throw new Error('not valid JSON'); }
}
// A call that finds no server updates the header status too (the server may stop while the page is open).
function wentOffline() { if (S.server) { S.server = false; S.savedRuns = []; S.health = null; drawServer(); } }
async function api(path, { method = 'GET', body, timeout = 15000, quiet = false } = {}) {
  const gone = () => { if (!quiet) wentOffline(); };
  const ctl = new AbortController(), timer = setTimeout(() => ctl.abort(), timeout);
  let r;
  try {
    r = await fetch(API + path, { method, headers: body ? { 'Content-Type': 'application/json' } : {}, body: body ? JSON.stringify(body) : undefined, signal: ctl.signal });
  } catch (e) {
    const err = new Error(e.name === 'AbortError' ? `No answer from the server after ${Math.round(timeout / 1000)} s.` : 'The server is not reachable.');
    err.offline = e.name !== 'AbortError';
    if (err.offline) gone();
    throw err;
  } finally { clearTimeout(timer); }
  const txt = await r.text();
  let j = null;
  try { j = JSON.parse(txt); } catch (e) { /* not JSON */ }
  if (!r.ok) {
    const err = new Error((j && (j.error || j.detail || j.message)) || `The server answered ${r.status} ${r.statusText || ''}`.trim());
    err.status = r.status;
    err.offline = !j && [404, 405, 501].includes(r.status); // a plain file server, not our API
    if (err.offline) gone();
    throw err;
  }
  if (j === null) { const err = new Error('The server sent something that is not JSON.'); err.offline = true; gone(); throw err; }
  // The public copy streams a long run: HTTP 200 at once, spaces while it works, then the JSON. A
  // run that fails after that point arrives as {"error", "status"} with HTTP 200. It is an error,
  // not a missing server, so there is no fallback and the header stays as it is.
  if (j && typeof j === 'object' && !Array.isArray(j) && typeof j.error === 'string' && !j.schema) {
    const err = new Error(j.error);
    err.status = j.status;
    throw err;
  }
  return j;
}
async function probeServer() {
  try {
    const r = await api('/api/runs', { timeout: 2500 });
    S.server = true; S.savedRuns = Array.isArray(r) ? r.filter(x => x && x.name) : [];
    // The team's server has no public/live fields, so nothing below changes there.
    try { const h = await api('/api/health', { timeout: 2500, quiet: true }); S.health = h && typeof h === 'object' && !Array.isArray(h) ? h : null; }
    catch (e) { S.health = null; }
  } catch (e) { S.server = !e.offline && e.status != null; S.savedRuns = []; S.health = null; }
  drawServer();
}
// Public copy (deploy/public_server.py): live search off ("examples only"), or on with a privacy note.
const examplesOnly = () => !!(S.server && S.health && S.health.live === false);
const publicLive = () => !!(S.server && S.health && S.health.public && S.health.live === true);
const offMsg = () => String((S.health && S.health.message) || 'Live search is off on this server: pick an example from the menu.');
function showEmpty(msg) {
  document.body.classList.add('no-run');
  $('emptymsg').textContent = msg;
  $('src').textContent = 'No run loaded';
}
async function boot() {
  const probe = probeServer();
  const runParam = Q.get('run');
  const tries = runParam ? [['url', runParam]] : [['api', 'demo'], ['api', null], ['url', '../runs/demo.json'], ['url', '../fixtures/sample_run.json']];
  let last = null;
  for (const [kind, where] of tries) {
    try {
      if (kind === 'api') {
        await probe;
        if (!S.server) continue;
        const name = where || (S.savedRuns.find(r => r.name !== 'demo') || {}).name;
        if (!name) continue;
        loadRun(await api('/api/runs/' + encodeURIComponent(name), { timeout: 10000 }), `saved run "${name}" from the server`);
      } else loadRun(await getJSON(where), 'from ' + where);
      break;
    } catch (e) { last = { where, e }; }
  }
  if (!D) {
    const disk = location.protocol === 'file:';
    showEmpty(disk
      ? 'This page was opened from disk, so the browser will not let it read run files by itself. Drop a saved run below, or choose one.'
      : last ? `Could not read ${last.where}: ${last.e.message}. Drop a saved run below, or choose one.` : 'No run found. Drop a saved run below, or choose one.');
  }
  await probe;
}
async function openFile(f) {
  if (!f) return;
  try {
    loadRun(JSON.parse(await f.text()), 'from file ' + f.name);
    runMsg('');
    toast(`Opened ${f.name}`);
  } catch (e) {
    const m = `Could not open ${f.name}: ${e.message}.`;
    if (!D) $('emptymsg').textContent = m; else runMsg(esc(m), true);
    toast(m);
  }
}

/* ---------- live search ---------- */
function request(project) {
  return {
    project,
    aspects: S.draft.aspects.map((a, i) => ({ id: 'a' + (i + 1), label: a.label.trim() || 'Aspect ' + (i + 1), query: (a.query || '').trim() || a.label.trim() })),
    submitting_authors: S.draft.subs.map(x => x.id),
    chair: S.draft.chair ? S.draft.chair.id : null,
    use_cache_only: Q.get('cache') === '1',
  };
}
function errHtml(e) {
  if (e.offline) return `No server answered at <code>${esc(API || location.origin)}</code>. The run on screen still works. For live search, start the server with <code>python -m app.backend.server</code> and open <code>http://127.0.0.1:8800</code>.`;
  return esc(e.message || String(e));
}
async function findPeople() {
  if (S.busy || examplesOnly()) return;
  const st = draftState();
  if (!st.proj) { runMsg('Describe your project first: a few sentences are enough.', true); return; }
  const split = !D || st.projChanged || !S.draft.aspects.length;
  const prev = stepsNow(), t0 = performance.now();
  const prevSubs = S.draft.subs.slice(), dropped = st.staleSubs;
  S.busy = true; runMsg(''); drawDirty();
  document.body.classList.add('busy');
  let timer = null;
  try {
    if (dropped.length) {
      S.draft.subs = S.draft.subs.filter(x => !dropped.includes(x));
      drawCtx();
    }
    if (split) {
      setSteps(['run', '', '', '']);
      runMsg('Splitting the project into aspects…');
      const r = await api('/api/aspects', { method: 'POST', body: { project: st.proj }, timeout: 90000 });
      if (!r || !Array.isArray(r.aspects) || !r.aspects.length) throw new Error('The server returned no aspects.');
      S.draft.aspects = r.aspects.slice(0, 6).map(a => ({ label: String(a.label || a.id || 'Aspect'), query: String(a.query || a.label || ''), src: null }));
      S.draft.split = st.proj; S.edit = null;
      drawChips();
    }
    setSteps(['done', 'run', '', '']);
    const tick = () => {
      const s = Math.round((performance.now() - t0) / 1000);
      runMsg(`Searching papers and scoring people… ${s} s` + (s >= 8 ? ' (new searches take about 30 s; repeated ones come from the cache)' : ''));
    };
    tick(); timer = setInterval(tick, 1000);
    const run = await api('/api/run', { method: 'POST', body: request(st.proj), timeout: 300000 });
    clearInterval(timer); timer = null;
    const fast = matchMedia('(prefers-reduced-motion: reduce)').matches;
    for (let i = 2; i < 4 && !fast; i++) { setSteps(['done', 'done', i === 3 ? 'done' : 'run', i === 3 ? 'run' : '']); await sleep(200); }
    S.busy = false;
    loadRun(run, 'live run');
    if (!S.server) probeServer();
    const secs = Math.round((performance.now() - t0) / 1000), c = (run.stats || {}).cost_usd;
    const gone = dropped.length ? ` Dropped the previous project's submitting ${dropped.length > 1 ? 'authors' : 'author'} (${esc(dropped.map(x => x.name || x.id).join(', '))}): add this project's under "Submitting authors and chair".` : '';
    runMsg(`Done in ${secs} s${c != null ? `, OpenAlex cost $${Number(c).toFixed(3)}` : ''}.${gone}`);
  } catch (e) {
    setSteps(prev);
    if (dropped.length && S.draft.split !== st.proj) { S.draft.subs = prevSubs; drawCtx(); } // the split failed: nothing changed
    runMsg(errHtml(e), true);
  } finally {
    if (timer) clearInterval(timer);
    document.body.classList.remove('busy');
    S.busy = false; drawDirty();
  }
}

/* ---------- copy shortlist ---------- */
async function copyText(t) {
  try { await navigator.clipboard.writeText(t); return true; } catch (e) {
    const ta = document.createElement('textarea');
    ta.value = t; ta.style.position = 'fixed'; ta.style.opacity = '0';
    document.body.append(ta); ta.select();
    let ok = false;
    try { ok = document.execCommand('copy'); } catch (e2) { ok = false; }
    ta.remove();
    return ok;
  }
}
function shortlist() {
  const m = S.mode, act = activeMembers(m), st = D.run.stats || {};
  const head = { supervisor: 'Possible supervisors', reviewer: 'Suggested reviewers', collaborator: 'Possible collaborators' }[m];
  const L = [`${head} for: ${trunc(String(D.run.project || '').replace(/\s+/g, ' '), 160)}`, ''];
  for (const id of act) {
    const p = D.P[id], asp = D.aspects.filter(a => p.fit[a.id] > 0).map(a => a.label).join(', '), ev = p.evidence[0], oa = oaUrl(p);
    L.push(`${p.name}${p.institution ? ', ' + p.institution : ''} (${p.band ? BAND[p.band] : 'career band n/a'}): ${asp || 'no close aspect'}`);
    if (ev) L.push(`  e.g. "${ev.title}" (${ev.year ?? 'n.d.'})`);
    if (oa) L.push('  ' + oa);
  }
  const dec = chairOn() ? teamOf(m).members.filter(id => S.declined[id]) : [];
  if (dec.length) L.push('', 'Declined: ' + dec.map(id => D.P[id].name).join(', '));
  L.push('', `From Scholar finder (OpenAlex data${st.openalex_date ? ' of ' + st.openalex_date : ''}). Order is by fit to the project; it is not a judgement of anyone's quality.`);
  return L.join('\n');
}

/* ---------- tooltip ---------- */
const tip = $('tip');
function tipHtml(id) {
  if (D.chair && id === D.chair.id) return `<b>${esc(D.chair.name || 'You')}</b><small>you, the chair / AE</small>`;
  const p = D.P[id];
  if (!p) return `<b>${esc(nameOf(id))}</b>${D.contacts.has(id) ? '<small>your co-author</small>' : ''}`;
  const asp = D.aspects.filter(a => p.fit[a.id] > 0).sort((a, b) => p.fit[b.id] - p.fit[a.id]).map(a => a.label);
  let h = `<b>${esc(p.name)}</b>`;
  if (p.institution) h += `<small>${esc(p.institution)}</small>`;
  if (asp.length) h += `<small>close on: ${esc(asp.join(', '))}</small>`;
  if (p.band) h += `<small>${BAND[p.band]}</small>`;
  if (D.subs.has(id)) h += '<small>submitting author</small>';
  if (D.contacts.has(id)) h += '<small>your co-author</small>';
  if (S.mode === 'reviewer' && p.conflict) h += `<small style="color:var(--bad)">conflict: ${esc(p.conflict)}</small>`;
  return h;
}
function moveTip(e) {
  const r = tip.getBoundingClientRect();
  let x = e.clientX + 14, y = e.clientY + 14;
  if (x + r.width > innerWidth - 8) x = e.clientX - r.width - 10;
  if (y + r.height > innerHeight - 8) y = e.clientY - r.height - 10;
  tip.style.left = x + 'px'; tip.style.top = y + 'px';
}
svg.addEventListener('pointerover', e => {
  const g = e.target.closest('.pn,.xn,.you');
  if (!g || !D) return;
  const id = g.classList.contains('you') ? D.chair.id : g.dataset.p;
  tip.innerHTML = tipHtml(id); tip.hidden = false; moveTip(e);
});
svg.addEventListener('pointermove', e => { if (!tip.hidden) moveTip(e); });
svg.addEventListener('pointerout', e => { const to = e.relatedTarget; if (!to || !to.closest || !to.closest('.pn,.xn,.you')) tip.hidden = true; });
svg.addEventListener('pointerleave', () => { tip.hidden = true; });

/* ---------- events ---------- */
$('modes').addEventListener('click', e => { const b = e.target.closest('button'); if (b && D) setMode(b.dataset.m); });
$('views').addEventListener('click', e => { const b = e.target.closest('button'); if (b && D) { S.view = b.dataset.v; tip.hidden = true; drawAll(); } });
$('chair').addEventListener('change', e => { S.chair = e.target.checked; if (S.chair) S.mode = 'reviewer'; if (D) applyMode(); });
svg.addEventListener('click', e => { const g = e.target.closest('.pn,.xn'); if (g) pick(g.dataset.p, true); });
svg.addEventListener('keydown', e => { const g = e.target.closest('.pn,.xn'); if (g && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); pick(g.dataset.p, true); } });
$('list').addEventListener('click', e => { const b = e.target.closest('.lrow[data-p]'); if (b) pick(b.dataset.p, true); });
$('team').addEventListener('click', e => { const b = e.target.closest('.mem'); if (b) pick(b.dataset.p, true); });
$('detail').addEventListener('click', e => { const b = e.target.closest('.mate'); if (b) pick(b.dataset.p); });
$('reveal').addEventListener('click', () => {
  if (!D || !D.holdout) return;
  S.reveal = !S.reveal;
  if (S.reveal) S.sel = bestReal() || S.sel;
  tip.hidden = true;
  drawAll();
  // Bring the note and the map into view together, just under the sticky header.
  if (S.reveal) {
    const top = res.getBoundingClientRect().top - document.querySelector('header').offsetHeight - 8;
    if (Math.abs(top) > 40) window.scrollBy({ top, behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
  }
});
$('rvnote').addEventListener('click', e => { const b = e.target.closest('.rva'); if (b) pick(b.dataset.p, true); });
function addAlt(id) {
  if (!S.picked.includes(id)) S.picked.push(id);
  toast(`${nameOf(id)} added to alternates`);
  updateMap(); drawTeam();
}
$('path').addEventListener('click', e => {
  const d = e.target.closest('[data-dec]');
  if (d) { const id = d.dataset.dec; S.declined[id] = !S.declined[id]; drawAll(); return; }
  const a = e.target.closest('.alt');
  if (a) addAlt(a.dataset.a);
});
$('path').addEventListener('keydown', e => { const a = e.target.closest('.alt'); if (a && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); addAlt(a.dataset.a); } });
$('copy').addEventListener('click', async () => { if (D) toast((await copyText(shortlist())) ? 'Shortlist copied' : 'Copy is blocked here'); });
$('run').addEventListener('click', findPeople);
$('project').addEventListener('input', drawDirty);
// aspect chips
const chips = $('chips');
chips.addEventListener('click', e => {
  const k = e.target.closest('[data-k]');
  if (k) {
    const i = +k.dataset.k;
    S.draft.aspects.splice(i, 1);
    if (S.edit === i) S.edit = null; else if (S.edit > i) S.edit--;
    drawChips(); return;
  }
  if (e.target.closest('#add')) {
    if (S.draft.aspects.length >= 6) return;
    S.draft.aspects.push({ label: 'New aspect', query: '', src: null });
    S.edit = S.draft.aspects.length - 1;
    drawChips();
    const sp = chips.querySelector(`span[data-i="${S.edit}"]`);
    if (sp) { sp.focus(); document.getSelection().selectAllChildren(sp); }
    return;
  }
  const c = e.target.closest('.chip[data-i]');
  if (c) { openEditor(+c.dataset.i); if (!e.target.closest('span[contenteditable]')) c.querySelector('span[contenteditable]').focus(); }
});
chips.addEventListener('focusin', e => { const sp = e.target.closest('span[contenteditable]'); if (sp) openEditor(+sp.dataset.i); });
chips.addEventListener('input', e => {
  const sp = e.target.closest('span[contenteditable]');
  if (!sp) return;
  const a = S.draft.aspects[+sp.dataset.i];
  if (!a) return;
  a.label = sp.textContent.replace(/\s+/g, ' ').trim();
  if (S.edit === +sp.dataset.i && document.activeElement !== $('aedl')) $('aedl').value = a.label;
  drawDirty();
});
chips.addEventListener('keydown', e => { const sp = e.target.closest('span[contenteditable]'); if (sp && (e.key === 'Enter' || e.key === 'Escape')) { e.preventDefault(); sp.blur(); } });
chips.addEventListener('paste', e => {
  const sp = e.target.closest('span[contenteditable]');
  if (!sp) return;
  e.preventDefault();
  document.execCommand('insertText', false, (e.clipboardData.getData('text/plain') || '').replace(/\s+/g, ' ').slice(0, 60));
});
chips.addEventListener('focusout', e => {
  const sp = e.target.closest('span[contenteditable]');
  if (!sp) return;
  const a = S.draft.aspects[+sp.dataset.i];
  if (a && !a.label) a.label = 'Aspect ' + (+sp.dataset.i + 1);
  setTimeout(() => { if (!chips.contains(document.activeElement)) drawChips(); }, 0);
});
$('aedl').addEventListener('input', () => {
  const a = S.draft.aspects[S.edit];
  if (!a) return;
  a.label = $('aedl').value.replace(/\s+/g, ' ').trim();
  const sp = chips.querySelector(`span[data-i="${S.edit}"]`);
  if (sp) sp.textContent = a.label;
  drawDirty();
});
$('aedq').addEventListener('input', () => {
  const a = S.draft.aspects[S.edit];
  if (!a) return;
  a.query = $('aedq').value;
  const c = chips.querySelector(`.chip[data-i="${S.edit}"]`);
  if (c) c.title = a.query;
  drawEditor(); drawDirty();
});
$('aedx').addEventListener('click', () => { const a = S.draft.aspects[S.edit]; if (a && !a.label) a.label = 'Aspect ' + (S.edit + 1); S.edit = null; drawChips(); });
// submitting authors and chair
picker($('subq'), $('subsugg'), x => { if (!S.draft.subs.some(s => s.id === x.id)) S.draft.subs.push(x); drawCtx(); });
picker($('chq'), $('chsugg'), x => { S.draft.chair = x; drawCtx(); });
$('subs').addEventListener('click', e => { const b = e.target.closest('[data-si]'); if (b) { S.draft.subs.splice(+b.dataset.si, 1); drawCtx(); } });
$('chtok').addEventListener('click', e => { if (e.target.closest('[data-ci]')) { S.draft.chair = null; drawCtx(); } });
// files, saved runs, theme
$('srv').addEventListener('click', async () => { S.server = null; drawServer(); await probeServer(); toast(examplesOnly() ? 'Examples only: live search is off on this server' : S.server ? 'Server connected' : 'Server still not running'); });
$('open').addEventListener('click', () => $('file').click());
$('drop').addEventListener('click', e => { e.preventDefault(); $('file').click(); });
$('drop').addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); $('file').click(); } });
$('file').addEventListener('change', e => { openFile(e.target.files[0]); e.target.value = ''; });
$('save').addEventListener('click', () => {
  if (!S.run) return;
  const b = new Blob([JSON.stringify(S.run, null, 1)], { type: 'application/json' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(b);
  a.download = (S.run.name || 'run').replace(/[^\w.-]+/g, '_') + '.json';
  document.body.append(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 2000);
});
$('saved').addEventListener('change', async e => {
  const name = e.target.value;
  if (!name) return;
  try { loadRun(await api('/api/runs/' + encodeURIComponent(name), { timeout: 10000 }), `saved run "${name}" from the server`); runMsg(''); }
  catch (err) { runMsg(errHtml(err), true); }
  e.target.value = '';
});
$('theme').addEventListener('click', () => {
  const dark = root.dataset.theme ? root.dataset.theme === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches;
  root.dataset.theme = dark ? 'light' : 'dark';
  try { localStorage.setItem('sf-theme', root.dataset.theme); } catch (e) { /* private mode */ }
});
let dragN = 0;
const hasFiles = e => [...((e.dataTransfer && e.dataTransfer.types) || [])].includes('Files');
addEventListener('dragenter', e => { if (hasFiles(e)) { dragN++; document.body.classList.add('dragging'); e.preventDefault(); } });
addEventListener('dragleave', e => { if (hasFiles(e) && --dragN <= 0) { dragN = 0; document.body.classList.remove('dragging'); } });
addEventListener('dragover', e => { if (hasFiles(e)) e.preventDefault(); });
addEventListener('drop', e => {
  if (!hasFiles(e)) return;
  e.preventDefault(); dragN = 0; document.body.classList.remove('dragging');
  openFile(e.dataTransfer.files[0]);
});

// For tests and embedding: ScholarFinder.load(runResult) shows a run without any server.
window.ScholarFinder = { load: (run, src) => loadRun(run, src || 'loaded by script'), state: () => ({ mode: S.mode, chair: S.chair, view: S.view, sel: S.sel, server: S.server }) };
boot();
})();
