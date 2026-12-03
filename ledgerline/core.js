/* Ledgerline core: helpers, CSV import, state, charts. Everything runs in the browser; data stays on this device. */
'use strict';
const $ = s => document.querySelector(s), app = $('#app');
const LS = { get(k, d) { try { const v = localStorage.getItem(k); return v == null ? d : JSON.parse(v); } catch (e) { return d; } }, set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} } };
const esc = s => String(s == null ? '' : s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
const FULLMON = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
const fmt = (x, o = {}) => { if (x == null || !isFinite(x)) return '—'; const a = Math.abs(x), s = a >= 1e6 && o.short ? (a / 1e6).toFixed(1) + 'M' : a >= 1e4 && o.short ? (a / 1e3).toFixed(a >= 1e5 ? 0 : 1) + 'k' : a.toLocaleString('en-US', { minimumFractionDigits: o.dp || 0, maximumFractionDigits: o.dp || 0 }); return (x < 0 ? (o.paren ? '(' : '−') : '') + (o.nodollar ? '' : '$') + s + (x < 0 && o.paren ? ')' : ''); };
const fmt2 = x => fmt(x, { dp: 2 });
const median = a => { const s = a.slice().sort((x, y) => x - y), n = s.length; return n ? (n % 2 ? s[(n - 1) / 2] : (s[n / 2 - 1] + s[n / 2]) / 2) : null; };
const pct = (x, dp = 0) => x == null || !isFinite(x) ? '—' : (100 * x).toFixed(dp) + '%';
const mKey = d => d.slice(0, 7), mLabel = k => MON[+k.slice(5, 7) - 1] + ' ' + k.slice(2, 4), mName = k => FULLMON[+k.slice(5, 7) - 1];
const dLabel = iso => MON[+iso.slice(5, 7) - 1] + ' ' + (+iso.slice(8, 10));
const addDays = (iso, n) => { const d = new Date(iso + 'T12:00:00Z'); d.setUTCDate(d.getUTCDate() + n); return d.toISOString().slice(0, 10); };
const addMonths = (k, n) => { let [y, m] = k.split('-').map(Number); m += n; while (m > 12) { m -= 12; y++; } while (m < 1) { m += 12; y--; } return `${y}-${String(m).padStart(2, '0')}`; };
const todayISO = () => new Date().toISOString().slice(0, 10);
const sum = a => a.reduce((x, y) => x + y, 0), avg = a => a.length ? sum(a) / a.length : 0, cl = x => Math.max(0, Math.min(1, x));
const uid = () => Math.random().toString(36).slice(2, 10);
const ord = n => n + (n % 100 >= 11 && n % 100 <= 13 ? 'th' : ['th', 'st', 'nd', 'rd'][n % 10] || 'th');
const yrsMo = m => { if (!isFinite(m)) return 'never'; const y = Math.floor(m / 12), r = Math.round(m % 12); return (y ? y + (y === 1 ? ' year' : ' years') : '') + (y && r ? ' ' : '') + (r || !y ? r + (r === 1 ? ' month' : ' months') : ''); };
const futMonth = n => { const d = new Date(); d.setMonth(d.getMonth() + n); return FULLMON[d.getMonth()] + ' ' + d.getFullYear(); };
let toastT; const toast = m => { clearTimeout(toastT); let t = $('.toast'); if (!t) { t = document.createElement('div'); t.className = 'toast'; document.body.appendChild(t); } t.textContent = m; toastT = setTimeout(() => t.remove(), 2800); };

/* ---------------- icons ---------------- */
const IC = {
  home: '<path d="M3 11l9-7 9 7v9a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z"/>',
  pie: '<path d="M21 12A9 9 0 1 1 12 3v9z"/><path d="M15 3.5A9 9 0 0 1 20.5 9H15z"/>',
  plan: '<path d="M3 17l6-6 4 4 8-8"/><path d="M15 7h6v6"/>',
  doc: '<path d="M14 3H6a1 1 0 0 0-1 1v16a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1V8z"/><path d="M14 3v5h5M9 13h6M9 17h6"/>',
  list: '<path d="M8 6h13M8 12h13M8 18h13M3.5 6h.01M3.5 12h.01M3.5 18h.01"/>',
  wallet: '<rect x="3" y="6" width="18" height="14" rx="3"/><path d="M3 10h18M16 15h2"/><path d="M6 6V5a2 2 0 0 1 2-2h9"/>',
  card: '<rect x="2.5" y="5" width="19" height="14" rx="3"/><path d="M2.5 10h19M6.5 15h4"/>',
  loan: '<path d="M4 10l8-6 8 6M5 10v8M9.5 10v8M14.5 10v8M19 10v8M3 20h18"/>',
  grow: '<path d="M4 19V5M4 19h16"/><path d="M7 15l4-4 3 3 5-6"/>',
  bank: '<path d="M3 9l9-5 9 5M5 9v9M10 9v9M14 9v9M19 9v9M3 20h18"/>',
  ai: '<path d="M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8z"/><path d="M19 15l.8 2.2L22 18l-2.2.8L19 21l-.8-2.2L16 18l2.2-.8z"/>',
  send: '<path d="M5 12h14M13 6l6 6-6 6"/>',
  gear: '<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.5-1.1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z"/>',
  up: '<path d="M12 16V4M6 10l6-6 6 6M4 20h16"/>', down: '<path d="M12 4v12M6 10l6 6 6-6M4 20h16"/>',
  print: '<path d="M6 9V3h12v6M6 18H4a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2"/><rect x="6" y="14" width="12" height="7"/>',
  check: '<path d="M5 12l5 5L20 7"/>', alert: '<circle cx="12" cy="12" r="9"/><path d="M12 8v5M12 16.5v.01"/>',
  x: '<path d="M6 6l12 12M18 6L6 18"/>', lock: '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>',
  back: '<path d="M15 18l-6-6 6-6"/>', plus: '<path d="M12 5v14M5 12h14"/>', edit: '<path d="M4 20h4L19 9l-4-4L4 16z"/>',
  cal: '<rect x="3" y="5" width="18" height="16" rx="3"/><path d="M3 10h18M8 3v4M16 3v4"/>', user: '<circle cx="12" cy="8" r="4"/><path d="M4 21c1.5-4 4.5-6 8-6s6.5 2 8 6"/>',
  book: '<path d="M4 5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2z"/><path d="M4 19a2 2 0 0 1 2-2h13v4H6a2 2 0 0 1-2-2z"/>', target: '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>', shield: '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/>', bull: '<path d="M3 17l6-6 4 4 8-8"/><path d="M15 7h6v6"/>', bear: '<path d="M3 7l6 6 4-4 8 8"/><path d="M15 17h6v-6"/>', clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
  store: '<path d="M4 9l1.5-5h13L20 9M4 9v11h16V9M4 9h16M9 20v-6h6v6"/>', bolt: '<path d="M13 2L4 14h7l-1 8 9-12h-7z"/>'
};
const I = n => `<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${IC[n] || ''}</svg>`;
const LOGO = '<svg viewBox="0 0 32 32" aria-hidden="true"><defs><linearGradient id="lg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#7c5cff"/><stop offset=".5" stop-color="#5b6cff"/><stop offset="1" stop-color="#18c8b0"/></linearGradient></defs><rect width="32" height="32" rx="9" fill="url(#lg)"/><path d="M8 21l5-5 4 3 7-8" fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg>';

/* ---------------- CSV import ---------------- */
function parseCSV(text) {
  const rows = []; let row = [], cell = '', q = false;
  for (let i = 0; i < text.length; i++) { const ch = text[i];
    if (q) { if (ch === '"') { if (text[i + 1] === '"') { cell += '"'; i++; } else q = false; } else cell += ch; }
    else if (ch === '"') q = true; else if (ch === ',') { row.push(cell); cell = ''; } else if (ch === '\n' || ch === '\r') { if (ch === '\r' && text[i + 1] === '\n') i++; row.push(cell); rows.push(row); row = []; cell = ''; } else cell += ch; }
  if (cell !== '' || row.length) { row.push(cell); rows.push(row); }
  return rows.filter(r => r.some(c => c.trim() !== ''));
}
const money = s => { if (s == null) return NaN; let t = String(s).trim(); if (!t) return NaN; const neg = /^\(.*\)$/.test(t) || /^-/.test(t) || /-$/.test(t) || /\bDR\b/i.test(t); t = t.replace(/[^0-9.]/g, ''); const v = parseFloat(t); return isNaN(v) ? NaN : neg ? -v : v; };
function parseDate(s) {
  s = String(s || '').trim(); let m;
  if ((m = s.match(/^(\d{4})-(\d{1,2})-(\d{1,2})/))) return `${m[1]}-${m[2].padStart(2, '0')}-${m[3].padStart(2, '0')}`;
  if ((m = s.match(/^(\d{1,2})[\/-](\d{1,2})[\/-](\d{2,4})/))) { const y = m[3].length === 2 ? '20' + m[3] : m[3]; return `${y}-${m[1].padStart(2, '0')}-${m[2].padStart(2, '0')}`; }
  const d = new Date(s); return isNaN(d) ? null : d.toISOString().slice(0, 10);
}
/* Reads any bank or card CSV into [{date, desc, amt}] (inflows positive). */
function readBankCSV(text) {
  const rows = parseCSV(text); if (rows.length < 2) throw new Error('That file has no rows.');
  let hi = rows.findIndex(r => r.some(c => /date/i.test(c))); if (hi < 0) hi = 0;
  const H = rows[hi].map(h => h.trim().toLowerCase()), find = re => H.findIndex(h => re.test(h));
  const iD = find(/date/), iDesc = [/desc/, /memo|payee|narrative|merchant/, /name/, /transaction|details/].map(find).find(i => i >= 0) ?? -1, iAmt = find(/^amount|amount$|^amt/),
    iDr = find(/debit|withdraw|money out|paid out/), iCr = find(/credit|deposit|money in|paid in/), iBal = find(/balance/);
  if (iD < 0 || (iAmt < 0 && iDr < 0 && iCr < 0)) throw new Error('Could not find Date and Amount columns. Export your activity as CSV and try again.');
  const out = [];
  for (const r of rows.slice(hi + 1)) {
    const date = parseDate(r[iD]); if (!date) continue;
    let amt = iAmt >= 0 ? money(r[iAmt]) : NaN;
    if (isNaN(amt)) { const dr = iDr >= 0 ? money(r[iDr]) : NaN, cr = iCr >= 0 ? money(r[iCr]) : NaN; amt = (isNaN(cr) ? 0 : Math.abs(cr)) - (isNaN(dr) ? 0 : Math.abs(dr)); }
    if (!amt) continue;
    const desc = (iDesc >= 0 ? r[iDesc] : r.filter((_, i) => i !== iD && i !== iAmt).join(' ')).trim().replace(/\s+/g, ' ');
    out.push({ date, desc, amt: Math.round(amt * 100) / 100, bal: iBal >= 0 ? money(r[iBal]) : NaN });
  }
  if (!out.length) throw new Error('No transactions found in that file.');
  out.sort((a, b) => a.date < b.date ? -1 : a.date > b.date ? 1 : 0);
  let open = null; const fb = out.find(t => !isNaN(t.bal)); if (fb) { const i = out.indexOf(fb); open = fb.bal - sum(out.slice(0, i + 1).map(t => t.amt)); }
  return { rows: out, open };
}
const merchantKey = desc => desc.toLowerCase().replace(/[#*]\s*\d+|\d{3,}|\b(pos|debit|purchase|card|ach|ppd|web|id|ref)\b|[^a-z& ]/g, ' ').replace(/\s+/g, ' ').trim().split(' ').slice(0, 3).join(' ');
const pretty = desc => { const s = desc.replace(/[#*]\s*\w*\d\w*|\b\d{3,}\b|\.com(\/bill)?/gi, ' ').replace(/\b(ach|pos|debit|online|purchase|ppd|web|mktpl|inc|llc|pmt|autopay|e-payment|crd)\b|\s-\s/gi, ' ').replace(/\s+/g, ' ').trim().toLowerCase().replace(/\b[a-z]/g, c => c.toUpperCase()).split(' ').slice(0, 4).join(' ');
  return (s || desc).replace(/\b(Sba|Irs|Atm|Cvs|Amc|Usa)\b/g, w => w.toUpperCase()).replace(/'S\b/g, "'s"); };

/* Categorization: the user's learned rules first, then the mode's keyword rules, with a sign sanity check. */
function categorize(M, sp, desc, amt) {
  const d = ' ' + desc.toLowerCase() + ' ';
  for (const [pat, cat] of sp.rules) if (d.includes(pat)) return cat;
  for (const [pat, cat] of M.RULES) if (new RegExp(pat).test(d)) {
    const t = M.CATS[cat];
    if (amt > 0 && M.outOnly.includes(t)) continue;
    if (amt < 0 && M.inOnly.includes(t)) continue;
    return cat;
  }
  return 'Uncategorized';
}
function addTxns(M, sp, rows) {
  const seen = new Set(sp.txns.map(t => t.date + '|' + t.amt + '|' + t.desc)); let added = 0;
  for (const t of rows) { const k = t.date + '|' + t.amt + '|' + t.desc; if (seen.has(k)) continue; seen.add(k); sp.txns.push({ id: uid(), date: t.date, desc: t.desc, amt: t.amt, cat: categorize(M, sp, t.desc, t.amt) }); added++; }
  sp.txns.sort((a, b) => a.date < b.date ? -1 : a.date > b.date ? 1 : 0);
  return added;
}

/* ---------------- state ---------------- */
const blankP = () => ({ txns: [], rules: [], name: '', accts: [], view: 'home', sper: '1', method: 'avalanche', extra: 150, plan: 'debt', aff: { kind: 'one', amt: 800 }, grow: { mo: 200, yrs: 30, r: 7 }, inv: { tab: 'overview', hold: [], quiz: {}, tp: { dir: 'long', acct: null, risk: 1, entry: null, stop: null, target: null }, sig: {}, sym: '', lq: '' }, credit: { late: 'none', oldest: 3, avg: 2, inq: 1, newacc: 0 }, creditSim: null, goals: [], ret: { age: 25, retAge: 65, spend: 4000, ss: 1800, mo: 200, rate: 4 } });
const blankB = () => ({ txns: [], rules: [], open: 0, name: '', view: 'home', rep: 'sum', sper: '3', scen: { rev: 0, exp: 0 }, minCash: 5000, aff: { kind: 'hire', amt: 3000, wk: 2 } });
let S = LS.get('ll2', null);
if (!S) { S = { mode: 'personal', theme: 'light', v3: 1, p: blankP(), b: blankB() };
  const old = LS.get('ll_state', null);
  if (old && old.txns && old.txns.length) { Object.assign(S.b, { txns: old.txns, rules: old.rules || [], open: old.open || 0, name: old.name || '', minCash: old.minCash || 5000 }); S.mode = 'business'; } }
S.p = Object.assign(blankP(), S.p); S.p.inv = Object.assign(blankP().inv, S.p.inv || {}); S.p.credit = Object.assign(blankP().credit, S.p.credit || {}); S.p.ret = Object.assign(blankP().ret, S.p.ret || {}); S.b = Object.assign(blankB(), S.b);
const save = () => LS.set('ll2', S);
const UI = { q: '', onlyUnc: false, drill: null, lastView: '', txLim: 50 };
const isBiz = () => S.mode === 'business';
const SP = () => isBiz() ? S.b : S.p;
const hasData = sp => sp.txns.length > 0 || (sp.accts && sp.accts.length > 0);
const isSample = sp => / \(sample\)$/.test(sp.name || '');
const shortName = sp => (sp.name || '').replace(/ \(sample\)$/, '');
if (!S.v3) { S.v3 = 1; if (S.theme === 'auto') S.theme = 'light'; }
function applyTheme() { const r = document.documentElement; if (S.theme === 'auto') delete r.dataset.theme; else r.dataset.theme = S.theme; }

/* ---------------- charts ---------------- */
let gid = 0;
const spark = (vals, col = 'var(--acc)', style = '') => { vals = vals.filter(v => isFinite(v)); if (vals.length < 2) return ''; const W = 84, H = 34, lo = Math.min(...vals), hi = Math.max(...vals), r = hi - lo || 1;
  const pts = vals.map((v, i) => (i * W / (vals.length - 1)).toFixed(1) + ',' + (H - 4 - (H - 8) * (v - lo) / r).toFixed(1));
  return `<svg class="spark" viewBox="0 0 ${W} ${H}" preserveAspectRatio="none" style="${style}" aria-hidden="true"><path d="M${pts.join('L')}" fill="none" style="stroke:${col}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" vector-effect="non-scaling-stroke"/></svg>`; };
const ring = (score, col, label) => { const C = 2 * Math.PI * 62; return `<div class="ring"><svg viewBox="0 0 148 148" aria-hidden="true"><circle cx="74" cy="74" r="62" fill="none" style="stroke:rgba(255,255,255,.1)" stroke-width="13"/><circle class="arc" cx="74" cy="74" r="62" fill="none" style="stroke:${col};color:${col};--c:${C.toFixed(1)}" stroke-width="13" stroke-linecap="round" stroke-dasharray="${C.toFixed(1)}" stroke-dashoffset="${(C * (1 - score / 100)).toFixed(1)}"/></svg><div class="in"><div><b>${score}</b><span>${label}</span></div></div></div>`; };
function lineChart(o) {
  const W = 640, H = o.h || 230, pl = 54, pb = 26, pt = 14, iw = W - pl - 14, ih = H - pb - pt;
  const all = o.series.flatMap(s => s.pts); if (!all.length) return '';
  const xs = all.map(p => p[0]), x0 = Math.min(...xs), x1 = Math.max(...xs);
  let hi = Math.max(...all.map(p => p[1]), ...(o.refs || []).map(r => r.y)) * 1.08, lo = Math.min(0, ...all.map(p => p[1])); if (o.lo != null) { lo = o.lo; hi = o.hi; } if (hi <= lo) hi = lo + 1;
  const fy = o.fy || (t => fmt(t, { short: 1 }));
  const X = v => pl + iw * (v - x0) / Math.max(1e-9, x1 - x0), Y = v => pt + ih * (hi - v) / (hi - lo);
  let g = [lo, (lo + hi) / 2, hi].map(t => `<line x1="${pl}" x2="${W - 14}" y1="${Y(t)}" y2="${Y(t)}" style="stroke:var(--line)" stroke-dasharray="2 3"/><text x="${pl - 8}" y="${Y(t) + 4}" text-anchor="end">${fy(t)}</text>`).join('');
  for (const [v, l] of o.xl || []) g += `<text x="${X(v)}" y="${H - 6}" text-anchor="middle">${l}</text>`;
  for (const r of o.refs || []) g += `<line x1="${pl}" x2="${W - 14}" y1="${Y(r.y)}" y2="${Y(r.y)}" style="stroke:${r.col}" stroke-dasharray="5 4"/><text x="${W - 16}" y="${Y(r.y) - 6}" text-anchor="end" style="fill:${r.col}">${r.label}</text>`;
  if (o.split != null) g += `<line x1="${X(o.split)}" x2="${X(o.split)}" y1="${pt}" y2="${H - pb}" style="stroke:var(--line)"/><text x="${X(o.split) + 6}" y="${pt + 10}">${o.splitLabel || 'forecast →'}</text>`;
  const base = Y(Math.max(lo, 0));
  for (const s of o.series) { if (!s.pts.length) continue; const d = s.pts.map((p, j) => (j ? 'L' : 'M') + X(p[0]).toFixed(1) + ',' + Y(p[1]).toFixed(1)).join(' ');
    if (s.area) { const id = 'ga' + (++gid); g += `<defs><linearGradient id="${id}" x1="0" x2="0" y1="0" y2="1"><stop offset="0" style="stop-color:${s.col};stop-opacity:.22"/><stop offset="1" style="stop-color:${s.col};stop-opacity:0"/></linearGradient></defs><path d="${d} L${X(s.pts[s.pts.length - 1][0]).toFixed(1)},${base} L${X(s.pts[0][0]).toFixed(1)},${base} Z" style="fill:url(#${id})"/>`; }
    g += `<path d="${d}" fill="none" style="stroke:${s.col}" stroke-width="${s.w || 2.6}" ${s.dash ? 'stroke-dasharray="5 4"' : 'class="ln" pathLength="1"'} stroke-linejoin="round" stroke-linecap="round"/>`;
    if (s.end) { const p = s.pts[s.pts.length - 1]; g += `<circle cx="${X(p[0])}" cy="${Y(p[1])}" r="4" style="fill:${s.col};stroke:var(--surface)" stroke-width="2"/>`; } }
  return `<svg class="ch" viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(o.label || 'Chart')}">${g}</svg>`;
}
/* grouped monthly bars: groups = [{label, a, b, line}] */
function barsChart(groups, names) {
  const W = 640, H = 230, pl = 50, pb = 26, pt = 10, iw = W - pl - 10, ih = H - pb - pt;
  const hi = Math.max(1, ...groups.flatMap(g => [g.a, g.b, g.line])) * 1.05, lo = Math.min(0, ...groups.map(g => g.line)), y = v => pt + ih * (hi - v) / (hi - lo), bw = iw / groups.length;
  let s = [lo, 0, hi / 2, hi].filter((v, i, a) => a.indexOf(v) === i).map(t => `<line x1="${pl}" x2="${W - 10}" y1="${y(t)}" y2="${y(t)}" style="stroke:var(--line)" ${t ? 'stroke-dasharray="2 3"' : ''}/><text x="${pl - 8}" y="${y(t) + 4}" text-anchor="end">${fmt(t, { short: 1 })}</text>`).join('');
  const pts = [];
  groups.forEach((g, i) => { const x = pl + i * bw + bw * 0.17, w = bw * 0.3;
    s += `<rect x="${x}" y="${y(g.a)}" width="${w}" height="${Math.max(0, y(0) - y(g.a))}" rx="4" style="fill:var(--c1)"><title>${g.label} ${names[0]} ${fmt(g.a)}</title></rect>`;
    s += `<rect x="${x + w + 3}" y="${y(g.b)}" width="${w}" height="${Math.max(0, y(0) - y(g.b))}" rx="4" style="fill:var(--c2)"><title>${g.label} ${names[1]} ${fmt(g.b)}</title></rect>`;
    pts.push([x + w + 1.5, y(g.line), g]); s += `<text x="${pl + i * bw + bw / 2}" y="${H - 6}" text-anchor="middle">${g.label}</text>`; });
  s += `<polyline points="${pts.map(p => p[0] + ',' + p[1]).join(' ')}" fill="none" style="stroke:var(--c3)" stroke-width="2"/>` + pts.map(p => `<circle cx="${p[0]}" cy="${p[1]}" r="4.5" style="fill:var(--c3);stroke:var(--surface)" stroke-width="2"><title>${p[2].label} ${names[2]} ${fmt(p[2].line)}</title></circle>`).join('');
  return `<svg class="ch" viewBox="0 0 ${W} ${H}" role="img" aria-label="${names.join(', ')} by month">${s}</svg><div class="legend"><span><i style="background:var(--c1)"></i>${names[0]}</span><span><i style="background:var(--c2)"></i>${names[1]}</span><span><i style="background:var(--c3);border-radius:50%"></i>${names[2]}</span></div>`;
}
function miniBars(series, col) {
  const W = 640, H = 190, pl = 50, pb = 24, pt = 22, iw = W - pl - 10, ih = H - pb - pt, hi = Math.max(1, ...series.map(s => s[1])) * 1.05, bw = iw / series.length, y = v => pt + ih * (1 - v / hi);
  let g = [0, hi / 2, hi].map(t => `<line x1="${pl}" x2="${W - 10}" y1="${y(t)}" y2="${y(t)}" style="stroke:var(--line)" ${t ? 'stroke-dasharray="2 3"' : ''}/><text x="${pl - 8}" y="${y(t) + 4}" text-anchor="end">${fmt(t, { short: 1 })}</text>`).join('');
  series.forEach(([k, v], i) => { const cx = pl + i * bw + bw / 2, w = Math.min(54, bw * 0.56);
    g += `<rect x="${cx - w / 2}" y="${y(v)}" width="${w}" height="${y(0) - y(v)}" rx="6" style="fill:${col}"><title>${mLabel(k)} ${fmt(v)}</title></rect><text x="${cx}" y="${H - 6}" text-anchor="middle">${MON[+k.slice(5) - 1]}</text>${series.length <= 8 ? `<text x="${cx}" y="${y(v) - 6}" text-anchor="middle" style="fill:var(--sub);font-weight:600">${fmt(v, { short: 1 })}</text>` : ''}`; });
  return `<svg class="ch" viewBox="0 0 ${W} ${H}" role="img" aria-label="Monthly amounts">${g}</svg>`;
}
function donut(items, centerLabel) {
  const tot = sum(items.map(i => i[1])) || 1, R = 70, r = 47, C = 90; let a0 = -Math.PI / 2;
  const arcs = items.map(([n, v, col]) => { const a1 = a0 + 2 * Math.PI * Math.min(v / tot, 0.9999), la = a1 - a0 > Math.PI ? 1 : 0, p = (rr, a) => [C + rr * Math.cos(a), C + rr * Math.sin(a)];
    const [x0, y0] = p(R, a0), [x1, y1] = p(R, a1), [x2, y2] = p(r, a1), [x3, y3] = p(r, a0); a0 = a1;
    return `<path d="M${x0},${y0} A${R},${R} 0 ${la} 1 ${x1},${y1} L${x2},${y2} A${r},${r} 0 ${la} 0 ${x3},${y3} Z" style="fill:${col};stroke:var(--surface)" stroke-width="2"><title>${esc(n)} ${fmt(v)}</title></path>`; }).join('');
  return `<svg viewBox="0 0 180 180" style="width:170px;max-width:100%;display:block;margin:0 auto" role="img" aria-label="Spending breakdown">${arcs}<text x="90" y="85" text-anchor="middle" style="font:600 12px Inter;fill:var(--sub)">${centerLabel}</text><text x="90" y="105" text-anchor="middle" style="font:700 17px Inter;fill:var(--ink)">${fmt(tot, { short: 1 })}</text></svg>`;
}
const PAL = ['#13b886', '#f59e0b', '#6d5dfc', '#ec4899', '#3b82f6', '#f97316', '#14b8a6', '#a855f7', '#64748b', '#ef4467', '#84cc16', '#06b6d4', '#d946ef', '#4f46e5'];
const ini = c => c.split(/[\s&]+/).filter(Boolean).map(w => w[0]).join('').slice(0, 2).toUpperCase();
/* category rows: items [[cat, amount, change|null, color]] */
const catRows = (items, base, baseLabel) => { const mx = Math.max(1, ...items.map(i => i[1]));
  return `<div class="cats">${items.map(([c, v, ch, col]) => `<button class="cat" data-drill="${esc(c)}"><span class="dot" style="background:${col}">${ini(c)}</span><span style="min-width:0"><span class="nm"><span style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${esc(c)}</span>${base ? `<span class="sub small" style="font-weight:500;white-space:nowrap">${pct(v / base)} of ${baseLabel}</span>` : ''}</span><span class="bar"><i style="width:${(100 * v / mx).toFixed(1)}%;background:${col}"></i></span></span><span class="amt num">${fmt(v)}${ch == null || !isFinite(ch) ? '' : `<small class="${ch > 0.05 ? 'dn' : ch < -0.05 ? 'up' : 'mute'}">${ch >= 0 ? '▲' : '▼'} ${pct(Math.abs(ch))}</small>`}</span></button>`).join('')}</div>`; };
const kpi = (l, tip, v, d, cls, sp) => `<div class="card kpi"><div class="l">${l}${tip ? ` <span class="tip" data-t="${esc(tip)}" tabindex="0">?</span>` : ''}</div><div class="v num">${v}</div><div class="d ${cls || 'sub'}">${d}</div>${sp || ''}</div>`;
const insList = items => `<ul class="ins">${items.map(([c, t]) => `<li class="${c}"><span class="ic">${I(c === 'g' ? 'check' : 'alert')}</span><span>${t}</span></li>`).join('')}</ul>`;
const seg = (attr, cur, opts) => `<div class="seg" role="tablist">${opts.map(([k, n]) => `<button ${attr}="${k}" class="${String(cur) === String(k) ? 'on' : ''}" role="tab" aria-selected="${String(cur) === String(k)}">${n}</button>`).join('')}</div>`;
const chipQ = q => `<button class="chip" data-q="${esc(q)}">${I('ai')}${esc(q)}</button>`;
function download(name, rows) { const csv = rows.map(r => r.map(c => /[",\n]/.test(String(c)) ? `"${String(c).replace(/"/g, '""')}"` : c).join(',')).join('\n'); const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([csv], { type: 'text/csv' })); a.download = name; document.body.appendChild(a); a.click(); a.remove(); }
const donutItems = items => { const top = items.slice(0, 6).map(i => [i[0], i[1], i[3]]), rest = items.slice(6).reduce((s, i) => s + i[1], 0); return rest > 0 ? top.concat([['Other', rest, '#94a3b8']]) : top; };
