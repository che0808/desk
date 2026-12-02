/* Ledgerline — bank export → P&L, cash flow statement, balance sheet, KPIs and a 13-week cash forecast.
   Everything runs in the browser; data is saved only on this device. */
(function () {
'use strict';
const $ = s => document.querySelector(s), app = $('#app');
const LS = { get(k, d) { try { const v = localStorage.getItem(k); return v == null ? d : JSON.parse(v); } catch (e) { return d; } }, set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} } };
const esc = s => String(s == null ? '' : s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

/* ---------------- chart of accounts ---------------- */
/* t: how each category flows into the statements
   rev  revenue (P&L, operating cash)      cogs cost of goods sold (P&L, operating)
   opex operating expense (P&L, operating) tax  income tax (P&L, operating)
   int  interest expense (P&L, operating)  capex equipment purchase (balance sheet asset, investing; depreciated)
   loanin loan proceeds (liability, financing) loanout loan principal repaid (liability, financing)
   contrib owner contribution (equity, financing) draw owner draw (equity, financing)  xfer internal transfer (ignored) */
const CATS = {
  'Revenue': 'rev', 'Other income': 'rev',
  'Cost of goods sold': 'cogs', 'Merchant fees': 'cogs',
  'Payroll': 'opex', 'Rent': 'opex', 'Utilities': 'opex', 'Software': 'opex', 'Marketing': 'opex', 'Insurance': 'opex',
  'Professional fees': 'opex', 'Repairs & maintenance': 'opex', 'Supplies': 'opex', 'Travel & meals': 'opex', 'Vehicle & fuel': 'opex', 'Bank fees': 'opex', 'Other expense': 'opex',
  'Interest expense': 'int', 'Income tax': 'tax',
  'Equipment purchase': 'capex',
  'Loan proceeds': 'loanin', 'Loan principal': 'loanout',
  'Owner contribution': 'contrib', 'Owner draw': 'draw',
  'Transfer': 'xfer', 'Uncategorized': 'unc'
};
const CAT_NAMES = Object.keys(CATS);
const DEFAULT_RULES = [
  ['loan proceeds|loan deposit|sba loan|loan disbursement|line of credit advance', 'Loan proceeds'],
  ['loan payment|loan pmt|sba pmt|kabbage|ondeck|bluevine', 'Loan principal'],
  ['owner contribution|capital contribution|owner deposit', 'Owner contribution'],
  ['owner draw|\\bdraw\\b|distribution|transfer to personal|to savings - owner', 'Owner draw'],
  ['transfer to savings|transfer from savings|internal transfer|online transfer', 'Transfer'],
  ['loan interest|interest charge', 'Interest expense'],
  ['\\birs\\b|state tax|franchise tax|estimated tax|usataxpymt', 'Income tax'],
  ['square fee|stripe fee|processing fee|merchant fee', 'Merchant fees'],
  ['monthly service fee|overdraft|wire fee|bank fee|atm fee', 'Bank fees'],
  ['equipment|machine|espresso|computer purchase|apple store|best buy|vehicle purchase|trailer', 'Equipment purchase'],
  ['interest earned|interest paid to you|refund', 'Other income'],
  ['sysco|us foods|restaurant depot|costco|wholesale|supplier|inventory|roaster|webstaurant|home depot pro', 'Cost of goods sold'],
  ['gusto|\\badp\\b|paychex|payroll|rippling|justworks|wages', 'Payroll'],
  ['\\brent\\b|\\blease\\b|property mgmt|landlord', 'Rent'],
  ['electric|power|water|gas co|comcast|xfinity|verizon|at&t|t-mobile|spectrum|utility|internet', 'Utilities'],
  ['adobe|google workspace|gsuite|microsoft|quickbooks|intuit|slack|zoom|notion|canva|dropbox|squarespace|wix|godaddy|openai|software|subscription', 'Software'],
  ['facebk|facebook|meta ads|google ads|instagram|yelp|mailchimp|advertising|marketing|print shop|vistaprint', 'Marketing'],
  ['insurance|geico|state farm|progressive|hiscox|next insurance', 'Insurance'],
  ['\\bcpa\\b|accountant|attorney|legal|law office|bookkeep|consult', 'Professional fees'],
  ['repair|maintenance|plumb|hvac|service call', 'Repairs & maintenance'],
  ['amazon|staples|office depot|supplies|uline', 'Supplies'],
  ['uber|lyft|airline|delta|united|hotel|airbnb|restaurant|doordash|grubhub|starbucks', 'Travel & meals'],
  ['shell|chevron|exxon|bp |fuel|gas station|auto parts|parking', 'Vehicle & fuel'],
  ['stripe|square|shopify pay|toast|clover|paypal transfer|venmo cashout|deposit|zelle from|client payment|invoice', 'Revenue']
];

/* ---------------- state ---------------- */
const S = Object.assign({ txns: [], rules: [], open: 0, name: '', view: 'home', stmt: 'is', per: 'm', scen: { rev: 0, exp: 0 }, minCash: 5000, q: '', onlyUnc: false }, LS.get('ll_state', {}));
const save = () => LS.set('ll_state', { txns: S.txns, rules: S.rules, open: S.open, name: S.name, view: S.view, stmt: S.stmt, per: S.per, scen: S.scen, minCash: S.minCash });
let toastT; const toast = m => { clearTimeout(toastT); let t = $('.toast'); if (!t) { t = document.createElement('div'); t.className = 'toast'; document.body.appendChild(t); } t.textContent = m; toastT = setTimeout(() => t.remove(), 2600); };

/* ---------------- formatting ---------------- */
const fmt = (x, o = {}) => { if (x == null || !isFinite(x)) return '—'; const a = Math.abs(x), s = a >= 1e6 && o.short ? (a / 1e6).toFixed(1) + 'M' : a >= 1e4 && o.short ? (a / 1e3).toFixed(1) + 'k' : a.toLocaleString('en-US', { minimumFractionDigits: o.dp || 0, maximumFractionDigits: o.dp || 0 }); return (x < 0 ? (o.paren ? '(' : '−') : '') + (o.nodollar ? '' : '$') + s + (x < 0 && o.paren ? ')' : ''); };
const pct = (x, dp = 0) => x == null || !isFinite(x) ? '—' : (100 * x).toFixed(dp) + '%';
const MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
const mKey = d => d.slice(0, 7), mLabel = k => MON[+k.slice(5, 7) - 1] + ' ' + k.slice(2, 4);
const addDays = (iso, n) => { const d = new Date(iso + 'T12:00:00Z'); d.setUTCDate(d.getUTCDate() + n); return d.toISOString().slice(0, 10); };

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
function importCSV(text) {
  const rows = parseCSV(text); if (rows.length < 2) throw new Error('That file has no rows.');
  let hi = rows.findIndex(r => r.some(c => /date/i.test(c))); if (hi < 0) hi = 0;
  const H = rows[hi].map(h => h.trim().toLowerCase()), find = re => H.findIndex(h => re.test(h));
  const iD = find(/date/), iDesc = [/desc/, /memo|payee|narrative|merchant/, /name/, /transaction|details/].map(find).find(i => i >= 0) ?? -1, iAmt = find(/^amount|amount$|^amt/),
    iDr = find(/debit|withdraw|money out|paid out/), iCr = find(/credit|deposit|money in|paid in/), iBal = find(/balance/);
  if (iD < 0 || (iAmt < 0 && iDr < 0 && iCr < 0)) throw new Error('Could not find Date and Amount columns. Export your bank activity as CSV and try again.');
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
  /* opening balance: from the balance column if present */
  let open = null; const fb = out.find(t => !isNaN(t.bal)); if (fb) { const i = out.indexOf(fb); open = fb.bal - out.slice(0, i + 1).reduce((a, t) => a + t.amt, 0); }
  const seen = new Set(S.txns.map(t => t.date + '|' + t.amt + '|' + t.desc)); let added = 0;
  for (const t of out) { const k = t.date + '|' + t.amt + '|' + t.desc; if (seen.has(k)) continue; seen.add(k); S.txns.push({ id: Math.random().toString(36).slice(2, 10), date: t.date, desc: t.desc, amt: t.amt, cat: categorize(t.desc, t.amt) }); added++; }
  S.txns.sort((a, b) => a.date < b.date ? -1 : 1);
  if (open != null && isFinite(open) && !S.open) S.open = Math.round(open * 100) / 100;
  return { added, total: out.length, open };
}
function categorize(desc, amt) {
  const d = ' ' + desc.toLowerCase() + ' ';
  for (const [pat, cat] of S.rules) if (d.includes(pat)) return cat;
  for (const [pat, cat] of DEFAULT_RULES) if (new RegExp(pat).test(d)) {
    const t = CATS[cat];   /* sanity: inflows can't be expenses and vice versa, except refunds/proceeds */
    if (amt > 0 && ['cogs', 'opex', 'tax', 'int', 'capex', 'loanout', 'draw'].includes(t)) continue;
    if (amt < 0 && ['rev', 'loanin', 'contrib'].includes(t)) continue;
    return cat;
  }
  return 'Uncategorized';
}
const merchantKey = desc => desc.toLowerCase().replace(/[#*]\s*\d+|\d{3,}|\b(pos|debit|purchase|card|ach|ppd|web|id|ref)\b|[^a-z& ]/g, ' ').replace(/\s+/g, ' ').trim().split(' ').slice(0, 3).join(' ');

/* ---------------- sample business ---------------- */
function sampleData() {
  /* Fictional coffee roaster & café, 6 full months. Deterministic pseudo-random so the numbers are stable. */
  let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  const T = [], today = new Date(), end = new Date(Date.UTC(today.getUTCFullYear(), today.getUTCMonth(), 0)), start = new Date(Date.UTC(end.getUTCFullYear(), end.getUTCMonth() - 5, 1));
  const push = (d, desc, amt) => T.push({ date: d.toISOString().slice(0, 10), desc, amt: Math.round(amt * 100) / 100 });
  for (let d = new Date(start), i = 0; d <= end; d.setUTCDate(d.getUTCDate() + 1), i++) {
    const dow = d.getUTCDay(), dom = d.getUTCDate(), mi = (d.getUTCFullYear() - start.getUTCFullYear()) * 12 + d.getUTCMonth() - start.getUTCMonth(), grow = 1 + 0.035 * mi, season = [1, .96, 1.04, 1.08, 1.12, 1.18][mi] || 1;
    if (dow !== 1) { const sales = (dow === 6 || dow === 0 ? 2850 : 2020) * grow * season * (0.85 + 0.3 * rnd()); push(d, 'SQUARE INC DEPOSIT ' + (1000 + i), sales); push(d, 'SQUARE FEE ' + (1000 + i), -sales * 0.029); }
    if (dow === 2) push(d, 'SYSCO FOODS #4471', -(2600 + 500 * rnd()) * grow * season);
    if (dow === 4) push(d, 'BLUE HILL GREEN COFFEE SUPPLIER', -(1100 + 300 * rnd()) * grow);
    if (dom === 1) push(d, 'ACH RENT - MAPLE PROPERTY MGMT', -6200);
    if (dom === 15 || dom === 28) push(d, 'GUSTO PAYROLL', -(9800 + 900 * rnd()) * (1 + 0.02 * mi));
    if (dom === 5) { push(d, 'CITY ELECTRIC & WATER', -(780 + 160 * rnd())); push(d, 'COMCAST BUSINESS INTERNET', -189.99); }
    if (dom === 3) { push(d, 'SQUARESPACE SUBSCRIPTION', -36); push(d, 'QUICKBOOKS INTUIT', -90); push(d, 'GOOGLE WORKSPACE', -28.8); }
    if (dom === 10) push(d, 'META ADS FACEBK', -(420 + 260 * rnd()));
    if (dom === 12) push(d, 'NEXT INSURANCE GENERAL LIABILITY', -312);
    if (dom === 25 && mi % 2 === 1) push(d, 'AMAZON MKTPL SUPPLIES', -(240 + 200 * rnd()));
    if (dom === 18 && mi === 3) push(d, 'ABC PLUMBING REPAIR SERVICE CALL', -640);
    if (dom === 26) push(d, 'ONLINE TRANSFER OWNER DRAW', -4000);
    if (dom === 9 && mi === 1) push(d, 'SBA LOAN PROCEEDS DEPOSIT', 25000);
    if (dom === 14 && mi === 1) push(d, 'LA MARZOCCO ESPRESSO MACHINE EQUIPMENT', -18400);
    if (dom === 22 && mi >= 2) { push(d, 'SBA LOAN PMT PRINCIPAL', -620); push(d, 'SBA LOAN INTEREST CHARGE', -170 + 4 * mi); }
    if (dom === 15 && mi === 3) push(d, 'IRS USATAXPYMT ESTIMATED TAX', -3500);
    if (dom === 28) push(d, 'MONTHLY SERVICE FEE', -15);
  }
  return T.filter(t => t.amt !== 0);
}
function loadSample() {
  S.rules = []; S.txns = sampleData().map(t => Object.assign({ id: Math.random().toString(36).slice(2, 10), cat: categorize(t.desc, t.amt) }, t));
  S.open = 18500; S.name = 'Northside Coffee Roasters (sample)'; S.view = 'overview'; save(); render(); toast('Loaded 6 months of a sample café');
}

/* ---------------- the books ---------------- */
const DEP_MONTHS = 60;   /* straight-line depreciation on equipment, 5 years */
function books() {
  const tx = S.txns.filter(t => CATS[t.cat] !== 'xfer');
  if (!tx.length) return null;
  const months = []; { let k = mKey(tx[0].date); const last = mKey(tx[tx.length - 1].date); while (k <= last) { months.push(k); const [y, m] = k.split('-').map(Number); k = m === 12 ? `${y + 1}-01` : `${y}-${String(m + 1).padStart(2, '0')}`; } }
  const M = {}; for (const k of months) M[k] = { cats: {}, rev: 0, cogs: 0, opex: 0, int: 0, tax: 0, capex: 0, loanin: 0, loanout: 0, contrib: 0, draw: 0, unc: 0, uncIn: 0, uncOut: 0, net: 0 };
  for (const t of tx) { const m = M[mKey(t.date)], ty = CATS[t.cat] || 'unc'; m.cats[t.cat] = (m.cats[t.cat] || 0) + t.amt; m.net += t.amt;
    if (ty === 'unc') { m.unc += t.amt; if (t.amt > 0) m.uncIn += t.amt; else m.uncOut += t.amt; } else m[ty] += t.amt; }
  /* uncategorized: inflows treated as other income, outflows as other expense, so statements still tie to cash */
  let capexCum = 0, depCum = 0, loans = 0, equityAdj = 0, cash = S.open, re = 0; const vintages = [];
  for (const k of months) { const m = M[k];
    const revenue = m.rev + m.uncIn, cogs = -m.cogs, gp = revenue - cogs, opex = -m.opex - m.uncOut;
    let dep = 0; for (const v of vintages) dep += v / DEP_MONTHS; dep = Math.min(dep, capexCum - depCum);
    const ebitda = gp - opex, ebit = ebitda - dep, interest = -m.int, ebt = ebit - interest, tax = -m.tax, ni = ebt - tax;
    if (m.capex) vintages.push(-m.capex);
    capexCum += -m.capex; depCum += dep; loans += m.loanin + m.loanout; equityAdj += m.contrib + m.draw; re += ni;
    const cfo = ni + dep, cfi = m.capex, cff = m.loanin + m.loanout + m.contrib + m.draw, ncf = cfo + cfi + cff; cash += ncf;
    Object.assign(m, { revenue, cogsP: cogs, gp, opexP: opex, ebitda, dep, ebit, interest, ebt, taxP: tax, ni, cfo, cfi, cff, ncf, cash,
      nfa: capexCum - depCum, loans, equity: S.open + equityAdj + re, contribCum: equityAdj, re, assets: cash + capexCum - depCum });
    m.check = Math.abs(m.assets - (m.loans + m.equity)) < 0.5 && Math.abs(m.ncf - m.net) < 0.5;
  }
  return { months, M };
}
const last = (B, n = 1) => B.months.slice(-n).map(k => B.M[k]);
const avg = a => a.length ? a.reduce((x, y) => x + y, 0) / a.length : 0;

/* ---------------- 13-week forecast ---------------- */
function forecast(B) {
  const tx = S.txns.filter(t => CATS[t.cat] !== 'xfer'); if (!tx.length) return null;
  const end = tx[tx.length - 1].date, from = addDays(end, -83), recent = tx.filter(t => t.date > from);
  const lastMonths = B.months.slice(-4), recurring = [], seenKey = {};
  /* recurring: same merchant hitting in ≥3 of the last 4 months → schedule on the same day of month */
  const byM = {}; for (const t of tx.filter(t => lastMonths.includes(mKey(t.date)))) { const k = merchantKey(t.desc) + '|' + t.cat + '|' + Math.sign(t.amt); (byM[k] = byM[k] || []).push(t); }
  for (const [k, arr] of Object.entries(byM)) { const ms = new Set(arr.map(t => mKey(t.date))); const per = arr.length / ms.size;
    if (ms.size >= 3 && per <= 2.2 && Math.abs(avg(arr.map(t => t.amt))) >= 50) { const days = [...new Set(arr.map(t => +t.date.slice(8, 10)))]; recurring.push({ k, cat: arr[0].cat, amt: avg(arr.map(t => t.amt)), days: days.length <= 2 ? days : [Math.round(avg(days))], per: Math.round(per) }); seenKey[k] = 1; } }
  const nonRec = recent.filter(t => !seenKey[merchantKey(t.desc) + '|' + t.cat + '|' + Math.sign(t.amt)] && !['capex', 'loanin', 'contrib', 'tax'].includes(CATS[t.cat]));
  const weeklyByCat = {}; for (const t of nonRec) weeklyByCat[t.cat] = (weeklyByCat[t.cat] || 0) + t.amt / 12;
  const rs = 1 + S.scen.rev / 100, es = 1 + S.scen.exp / 100, isRev = c => ['rev'].includes(CATS[c]) || (CATS[c] === 'unc');
  const weeks = []; let cash = B.M[B.months[B.months.length - 1]].cash;
  for (let w = 0; w < 13; w++) {
    const ws = addDays(end, 1 + 7 * w), we = addDays(ws, 6); let inflow = 0, outflow = 0; const lines = {};
    const add = (cat, a) => { const v = a * (a > 0 && isRev(cat) ? rs : a < 0 && !['loanout', 'draw'].includes(CATS[cat]) ? es : 1); lines[cat] = (lines[cat] || 0) + v; if (v > 0) inflow += v; else outflow += v; };
    for (const [cat, a] of Object.entries(weeklyByCat)) add(cat, a);
    for (const r of recurring) for (let d = ws; d <= we; d = addDays(d, 1)) if (r.days.includes(+d.slice(8, 10))) add(r.cat, r.amt / (r.days.length > 1 ? 1 : 1));
    cash += inflow + outflow; weeks.push({ ws, we, inflow, outflow, net: inflow + outflow, cash, lines });
  }
  return { weeks, recurring, start: B.M[B.months[B.months.length - 1]].cash };
}

/* ---------------- charts ---------------- */
function barsChart(B, n = 6) {
  const ks = B.months.slice(-n), W = 640, H = 230, pl = 46, pb = 26, pt = 10, iw = W - pl - 10, ih = H - pb - pt;
  const vals = ks.map(k => [B.M[k].revenue, B.M[k].cogsP + B.M[k].opexP + B.M[k].interest + B.M[k].taxP + B.M[k].dep, B.M[k].ni]);
  const hi = Math.max(1, ...vals.flat()), lo = Math.min(0, ...vals.map(v => v[2])), y = v => pt + ih * (hi - v) / (hi - lo), bw = iw / ks.length;
  const ticks = [lo, 0, hi / 2, hi].filter((v, i, a) => a.indexOf(v) === i);
  let g = ticks.map(t => `<line x1="${pl}" x2="${W - 10}" y1="${y(t)}" y2="${y(t)}" stroke="var(--line)" ${t ? 'stroke-dasharray="2 3"' : ''}/><text x="${pl - 8}" y="${y(t) + 4}" text-anchor="end">${fmt(t, { short: 1 })}</text>`).join('');
  ks.forEach((k, i) => { const [r, e, ni] = vals[i], x = pl + i * bw + bw * 0.16, w = bw * 0.3;
    g += `<rect x="${x}" y="${y(r)}" width="${w}" height="${y(0) - y(r)}" rx="3" fill="var(--c1)"><title>${mLabel(k)} revenue ${fmt(r)}</title></rect>`;
    g += `<rect x="${x + w + 3}" y="${y(e)}" width="${w}" height="${y(0) - y(e)}" rx="3" fill="var(--c2)"><title>${mLabel(k)} expenses ${fmt(e)}</title></rect>`;
    g += `<circle cx="${x + w + 1.5}" cy="${y(ni)}" r="4.5" fill="var(--c3)" stroke="var(--panel)" stroke-width="2"><title>${mLabel(k)} net income ${fmt(ni)}</title></circle>`;
    g += `<text x="${pl + i * bw + bw / 2}" y="${H - 6}" text-anchor="middle">${mLabel(k)}</text>`; });
  const pts = ks.map((k, i) => `${pl + i * bw + bw * 0.16 + bw * 0.3 + 1.5},${y(vals[i][2])}`).join(' ');
  return `<svg class="ch" viewBox="0 0 ${W} ${H}"><g>${g}</g><polyline points="${pts}" fill="none" stroke="var(--c3)" stroke-width="2"/>${''}</svg>
  <div class="legend"><span><i style="background:var(--c1)"></i>Revenue</span><span><i style="background:var(--c2)"></i>Expenses</span><span><i style="background:var(--c3);border-radius:50%"></i>Net income</span></div>`;
}
function cashChart(B, F) {
  /* daily cash balance from transactions + forecast weeks */
  const tx = S.txns.filter(t => CATS[t.cat] !== 'xfer'); let c = S.open; const pts = []; let lastD = null;
  for (const t of tx) { c += t.amt; if (t.date !== lastD) pts.push([t.date, c]); else pts[pts.length - 1][1] = c; lastD = t.date; }
  const fp = F ? F.weeks.map(w => [w.we, w.cash]) : [];
  const all = pts.concat(fp), W = 640, H = 230, pl = 52, pb = 26, pt = 10, iw = W - pl - 10, ih = H - pb - pt;
  const t0 = Date.parse(all[0][0]), t1 = Date.parse(all[all.length - 1][0]), x = d => pl + iw * (Date.parse(d) - t0) / Math.max(1, t1 - t0);
  const hi = Math.max(...all.map(p => p[1]), S.minCash) * 1.08, lo = Math.min(0, ...all.map(p => p[1])), y = v => pt + ih * (hi - v) / (hi - lo);
  let g = [lo, hi / 2, hi].map(t => `<line x1="${pl}" x2="${W - 10}" y1="${y(t)}" y2="${y(t)}" stroke="var(--line)" stroke-dasharray="2 3"/><text x="${pl - 8}" y="${y(t) + 4}" text-anchor="end">${fmt(t, { short: 1 })}</text>`).join('');
  g += `<line x1="${pl}" x2="${W - 10}" y1="${y(S.minCash)}" y2="${y(S.minCash)}" stroke="var(--warn)" stroke-dasharray="5 4"/><text x="${W - 12}" y="${y(S.minCash) - 5}" text-anchor="end" style="fill:var(--warn)">minimum ${fmt(S.minCash, { short: 1 })}</text>`;
  const ml = []; for (const k of B.months) ml.push(`<text x="${x(k + '-15')}" y="${H - 6}" text-anchor="middle">${MON[+k.slice(5) - 1]}</text>`);
  const area = `M${x(pts[0][0])},${y(0 > lo ? 0 : lo)} ` + pts.map(p => `L${x(p[0])},${y(p[1])}`).join(' ') + ` L${x(pts[pts.length - 1][0])},${y(0 > lo ? 0 : lo)} Z`;
  const line = pts.map((p, i) => (i ? 'L' : 'M') + x(p[0]) + ',' + y(p[1])).join(' ');
  const fl = fp.length ? 'M' + x(pts[pts.length - 1][0]) + ',' + y(pts[pts.length - 1][1]) + ' ' + fp.map(p => 'L' + x(p[0]) + ',' + y(p[1])).join(' ') : '';
  return `<svg class="ch" viewBox="0 0 ${W} ${H}"><defs><linearGradient id="ga" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="var(--c1)" stop-opacity=".22"/><stop offset="1" stop-color="var(--c1)" stop-opacity="0"/></linearGradient></defs>${g}${ml.join('')}
    <path d="${area}" fill="url(#ga)"/><path d="${line}" fill="none" stroke="var(--c1)" stroke-width="2"/>${fl ? `<path d="${fl}" fill="none" stroke="var(--c1)" stroke-width="2" stroke-dasharray="5 4"/>` : ''}
    ${fp.length ? `<line x1="${x(pts[pts.length - 1][0])}" x2="${x(pts[pts.length - 1][0])}" y1="${pt}" y2="${H - pb}" stroke="var(--line)"/><text x="${x(pts[pts.length - 1][0]) + 6}" y="${pt + 12}">forecast →</text>` : ''}</svg>`;
}
function donut(items) {
  const tot = items.reduce((a, b) => a + b[1], 0) || 1, R = 70, r = 46, C = 90; let a0 = -Math.PI / 2; const cols = ['var(--c1)', 'var(--c3)', 'var(--c4)', 'var(--c2)', '#a78bfa', '#94a3b8'];
  const arcs = items.map(([n, v], i) => { const a1 = a0 + 2 * Math.PI * v / tot, la = a1 - a0 > Math.PI ? 1 : 0, p = (rr, a) => [C + rr * Math.cos(a), C + rr * Math.sin(a)];
    const [x0, y0] = p(R, a0), [x1, y1] = p(R, a1), [x2, y2] = p(r, a1), [x3, y3] = p(r, a0); const d = `M${x0},${y0} A${R},${R} 0 ${la} 1 ${x1},${y1} L${x2},${y2} A${r},${r} 0 ${la} 0 ${x3},${y3} Z`; a0 = a1;
    return `<path d="${d}" fill="${cols[i % cols.length]}" stroke="var(--panel)" stroke-width="2"><title>${esc(n)} ${fmt(v)}</title></path>`; }).join('');
  return `<div class="row" style="align-items:center;gap:18px;flex-wrap:nowrap"><svg viewBox="0 0 180 180" style="width:150px;flex:none">${arcs}<text x="90" y="86" text-anchor="middle" style="font:600 12px Inter;fill:var(--sub)">Monthly</text><text x="90" y="104" text-anchor="middle" style="font:700 15px Inter;fill:var(--ink)">${fmt(tot, { short: 1 })}</text></svg>
    <div style="flex:1;min-width:0">${items.map(([n, v], i) => `<div class="row small" style="justify-content:space-between;flex-wrap:nowrap;padding:3px 0"><span style="overflow:hidden;text-overflow:ellipsis"><i style="display:inline-block;width:9px;height:9px;border-radius:3px;margin-right:7px;background:${cols[i % cols.length]}"></i>${esc(n)}</span><b class="num">${pct(v / tot)}</b></div>`).join('')}</div></div>`;
}

/* ---------------- analysis ---------------- */
function kpis(B, F) {
  const L3 = last(B, 3), P3 = B.months.length >= 6 ? B.months.slice(-6, -3).map(k => B.M[k]) : null, cur = last(B)[0];
  const rev3 = avg(L3.map(m => m.revenue)), ni3 = avg(L3.map(m => m.ni)), ncf3 = avg(L3.map(m => m.ncf)), gm = avg(L3.map(m => m.gp)) / (rev3 || 1);
  const burn = ncf3 < 0 ? -ncf3 : 0, runway = burn ? cur.cash / burn : null;
  const fMin = F ? Math.min(...F.weeks.map(w => w.cash)) : null, fMinW = F ? F.weeks.find(w => w.cash === fMin) : null;
  return { cur, rev3, ni3, ncf3, gm, nm: ni3 / (rev3 || 1), burn, runway, revGrowth: P3 ? rev3 / avg(P3.map(m => m.revenue)) - 1 : null, cash: cur.cash, fMin, fMinW, fEnd: F ? F.weeks[12].cash : null };
}
function insights(B, K, F) {
  const out = [], L3 = last(B, 3), rev = K.rev3 || 1;
  const catAvg = {}; for (const m of L3) for (const [c, v] of Object.entries(m.cats)) if (v < 0 && ['opex', 'cogs'].includes(CATS[c])) catAvg[c] = (catAvg[c] || 0) - v / 3;
  const top = Object.entries(catAvg).sort((a, b) => b[1] - a[1]);
  if (K.revGrowth != null) out.push([K.revGrowth >= 0 ? 'g' : 'w', `Revenue is <b>${K.revGrowth >= 0 ? 'up' : 'down'} ${pct(Math.abs(K.revGrowth))}</b> over the last 3 months vs the 3 before.`]);
  out.push([K.gm >= 0.5 ? 'g' : 'w', `Gross margin is <b>${pct(K.gm)}</b>: each $1 of sales leaves ${Math.round(100 * K.gm)}¢ after direct costs.`]);
  if (top[0]) out.push(['g', `Biggest cost: <b>${esc(top[0][0])}</b> at ${fmt(top[0][1])}/month, <b>${pct(top[0][1] / rev)}</b> of revenue.`]);
  const rent = catAvg['Rent']; if (rent && rent / rev > 0.12) out.push(['w', `Rent is <b>${pct(rent / rev)}</b> of revenue. Under 10% is a common target for this kind of business.`]);
  const pr = catAvg['Payroll']; if (pr && pr / rev > 0.35) out.push(['w', `Payroll is <b>${pct(pr / rev)}</b> of revenue, on the high side. Check scheduling against busy hours.`]);
  out.push([K.ni3 >= 0 ? 'g' : 'w', `Average net income <b>${fmt(K.ni3)}/month</b> (${pct(K.nm)} margin) over the last 3 months.`]);
  if (K.burn) out.push(['w', `Cash is falling about <b>${fmt(K.burn)}/month</b>. At this pace there are <b>${K.runway.toFixed(1)} months</b> of runway.`]);
  else out.push(['g', `Cash grew about <b>${fmt(K.ncf3)}/month</b> after all spending, loan payments and owner draws.`]);
  if (F && K.fMin < S.minCash) out.push(['w', `Forecast dips to <b>${fmt(K.fMin)}</b> the week of ${K.fMinW.ws.slice(5)}, below your ${fmt(S.minCash)} minimum.`]);
  const unc = S.txns.filter(t => t.cat === 'Uncategorized').length; if (unc) out.push(['w', `<b>${unc} transactions</b> are uncategorized. Review them in Transactions for accurate statements.`]);
  return out;
}

/* ---------------- views ---------------- */
const ICON = { up: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 16V4M6 10l6-6 6 6M4 20h16"/></svg>', pr: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 9V3h12v6M6 18H4a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2"/><rect x="6" y="14" width="12" height="7"/></svg>' };
const LOGO = '<svg viewBox="0 0 32 32"><rect width="32" height="32" rx="9" fill="var(--acc)"/><path d="M8 21l5-5 4 3 7-8" fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/><path d="M8 25h16" stroke="#fff" stroke-opacity=".5" stroke-width="2" stroke-linecap="round"/></svg>';
function shell(body) {
  const has = S.txns.length, tabs = [['overview', 'Overview'], ['statements', 'Statements'], ['forecast', 'Forecast'], ['txns', 'Transactions'], ['report', 'Report']];
  return `<header class="top"><div class="in"><a class="logo" href="#" data-go="home" style="text-decoration:none;color:inherit">${LOGO}Ledgerline</a>
    ${has ? `<nav class="tabs">${tabs.map(([k, n]) => `<button data-go="${k}" class="${S.view === k ? 'on' : ''}">${n}</button>`).join('')}</nav>` : '<div style="flex:1"></div>'}
    <label class="btn p" style="cursor:pointer">${ICON.up}<span>Import CSV</span><input type="file" id="file" accept=".csv,text/csv" hidden multiple></label></div></header><main>${body}</main>`;
}
function viewHome() {
  return `<section class="hero"><div><div class="pill" style="margin-bottom:16px">Free · private · no sign-up</div><h1>Your bank export,<br>turned into <em>real financials.</em></h1>
    <p class="sub" style="font-size:18px;max-width:520px;margin:18px 0 26px">Drop in a CSV from any bank. Get an income statement, cash flow statement, balance sheet, KPIs and a 13-week cash forecast in seconds.</p>
    <div class="row"><button class="btn p" data-act="sample" style="min-height:48px;padding:0 22px">See it with a sample business</button><label class="btn" style="min-height:48px;padding:0 22px;cursor:pointer">${ICON.up}Import my CSV<input type="file" class="file2" accept=".csv,text/csv" hidden multiple></label></div>
    <p class="sub small" style="margin-top:16px">Your data never leaves this device. Nothing is uploaded anywhere.</p></div>
    <div class="drop" id="drop"><div style="font-size:40px;line-height:1">⇪</div><h2 style="margin:10px 0 4px">Drop a bank CSV here</h2><p class="sub small" style="margin:0">Chase, Bank of America, Wells Fargo, Mercury, Square… any export with a date and amount.</p></div></section>
  <div class="feat">
    <div class="card"><span class="pill">01</span><h2>Three statements that tie out</h2><p class="sub small" style="margin:0">P&amp;L, cash flow and balance sheet built from every transaction, with a live check that assets equal liabilities plus equity.</p></div>
    <div class="card"><span class="pill">02</span><h2>13-week cash forecast</h2><p class="sub small" style="margin:0">Detects rent, payroll and other recurring bills, projects weekly cash and flags the week you'd dip below your minimum.</p></div>
    <div class="card"><span class="pill">03</span><h2>Client-ready report</h2><p class="sub small" style="margin:0">One click to a clean monthly financial snapshot you can save as PDF and send.</p></div></div>`;
}
function viewOverview(B, F, K) {
  const ins = insights(B, K, F);
  const L3 = last(B, 3), exp = {}; for (const m of L3) for (const [c, v] of Object.entries(m.cats)) if (v < 0 && ['opex', 'cogs', 'int', 'unc'].includes(CATS[c])) exp[c] = (exp[c] || 0) - v / 3;
  let items = Object.entries(exp).sort((a, b) => b[1] - a[1]); if (items.length > 6) { const o = items.slice(5).reduce((a, b) => a + b[1], 0); items = items.slice(0, 5).concat([['Everything else', o]]); }
  const kp = (l, v, d, cls) => `<div class="card kpi"><div class="l">${l}</div><div class="v num">${v}</div><div class="d ${cls || 'sub'}">${d}</div></div>`;
  return `<div class="hd"><div><div class="sub small">${esc(S.name || 'Your business')} · ${mLabel(B.months[0])} – ${mLabel(B.months[B.months.length - 1])}</div><h1>Financial <em>overview</em></h1></div>
    <span class="check ${B.M[B.months[B.months.length - 1]].check ? '' : 'bad'}">${B.M[B.months[B.months.length - 1]].check ? '✓ Books balance' : '! Check opening balance'}</span></div>
  <div class="grid kpis">
    ${kp('Cash today', fmt(K.cash), K.burn ? `${K.runway.toFixed(1)} months runway` : 'Cash-flow positive', K.burn ? 'dn' : 'up')}
    ${kp('Revenue · 3-mo avg', fmt(K.rev3), K.revGrowth == null ? 'per month' : `${K.revGrowth >= 0 ? '▲' : '▼'} ${pct(Math.abs(K.revGrowth), 1)} vs prior 3 mo`, K.revGrowth == null ? '' : K.revGrowth >= 0 ? 'up' : 'dn')}
    ${kp('Net income · 3-mo avg', fmt(K.ni3), `${pct(K.nm, 1)} net margin`, K.ni3 >= 0 ? 'up' : 'dn')}
    ${kp('Cash in 13 weeks', fmt(K.fEnd), `low point ${fmt(K.fMin)}`, K.fMin < S.minCash ? 'dn' : 'sub')}
  </div>
  <div class="grid two" style="margin-top:14px">
    <div class="card"><div class="ch"><h2>Cash balance</h2><span class="sub small">actual · 13-week forecast</span></div>${cashChart(B, F)}</div>
    <div class="card"><div class="ch"><h2>What the numbers say</h2></div><ul class="ins">${ins.slice(0, 6).map(([c, t]) => `<li class="${c}"><span class="ic">${c === 'g' ? '✓' : '!'}</span><span>${t}</span></li>`).join('')}</ul></div>
  </div>
  <div class="grid half" style="margin-top:14px">
    <div class="card"><div class="ch"><h2>Revenue, expenses &amp; profit</h2><span class="sub small">by month</span></div>${barsChart(B)}</div>
    <div class="card"><div class="ch"><h2>Where the money goes</h2><span class="sub small">avg of last 3 months</span></div>${donut(items)}</div>
  </div>`;
}
function stmtRows(B, kind) {
  const ks = B.months, M = B.M, row = (l, f, cls, o) => `<tr class="${cls || ''}"><td>${l}</td>${ks.map(k => { const v = f(M[k]); return `<td class="n ${v < 0 && !(o && o.noNeg) ? 'neg' : ''}">${fmt(v, { paren: 1 })}</td>`; }).join('')}${o && o.total === false ? '<td></td>' : `<td class="n"><b>${fmt(ks.reduce((a, k) => a + f(M[k]), 0), { paren: 1 })}</b></td>`}</tr>`;
  const sec = l => `<tr class="sec"><td colspan="${ks.length + 2}">${l}</td></tr>`;
  const catRow = (c, sign) => row(c, m => sign * (m.cats[c] || 0), 'ind');
  const used = t => CAT_NAMES.filter(c => CATS[c] === t && ks.some(k => M[k].cats[c]));
  const lastOnly = (l, f, cls) => `<tr class="${cls || ''}"><td>${l}</td>${ks.map(k => `<td class="n">${fmt(f(M[k]), { paren: 1 })}</td>`).join('')}<td></td></tr>`;
  if (kind === 'is') return sec('Revenue') + used('rev').map(c => catRow(c, 1)).join('') + (ks.some(k => M[k].uncIn) ? row('Uncategorized income', m => m.uncIn, 'ind') : '') + row('Total revenue', m => m.revenue, 'tot') +
    sec('Cost of goods sold') + used('cogs').map(c => catRow(c, -1)).join('') + row('Gross profit', m => m.gp, 'tot') + `<tr class="ind"><td>Gross margin</td>${ks.map(k => `<td class="n">${pct(M[k].gp / (M[k].revenue || 1), 1)}</td>`).join('')}<td class="n">${pct(ks.reduce((a, k) => a + M[k].gp, 0) / (ks.reduce((a, k) => a + M[k].revenue, 0) || 1), 1)}</td></tr>` +
    sec('Operating expenses') + used('opex').map(c => catRow(c, -1)).join('') + (ks.some(k => M[k].uncOut) ? row('Uncategorized expenses', m => -m.uncOut, 'ind') : '') + row('Total operating expenses', m => m.opexP, 'tot') +
    row('EBITDA', m => m.ebitda, 'tot') + row('Depreciation', m => m.dep, 'ind') + row('Operating income (EBIT)', m => m.ebit, 'tot') + row('Interest expense', m => m.interest, 'ind') + row('Income tax', m => m.taxP, 'ind') + row('Net income', m => m.ni, 'gt');
  if (kind === 'cf') return sec('Operating activities') + row('Net income', m => m.ni, 'ind') + row('Add back: depreciation', m => m.dep, 'ind') + row('Cash from operations', m => m.cfo, 'tot') +
    sec('Investing activities') + row('Equipment purchases', m => m.cfi, 'ind') + row('Cash from investing', m => m.cfi, 'tot') +
    sec('Financing activities') + row('Loan proceeds', m => m.loanin, 'ind') + row('Loan principal repaid', m => m.loanout, 'ind') + row('Owner contributions', m => m.contrib, 'ind') + row('Owner draws', m => m.draw, 'ind') + row('Cash from financing', m => m.cff, 'tot') +
    row('Net change in cash', m => m.ncf, 'tot') + lastOnly('Ending cash', m => m.cash, 'gt');
  return sec('Assets') + lastOnly('Cash', m => m.cash, 'ind') + lastOnly('Equipment, net of depreciation', m => m.nfa, 'ind') + lastOnly('Total assets', m => m.assets, 'tot') +
    sec('Liabilities') + lastOnly('Loans payable', m => m.loans, 'ind') + lastOnly('Total liabilities', m => m.loans, 'tot') +
    sec("Owner's equity") + lastOnly('Opening equity', () => S.open, 'ind') + lastOnly('Owner contributions less draws', m => m.contribCum, 'ind') + lastOnly('Retained earnings', m => m.re, 'ind') + lastOnly('Total equity', m => m.equity, 'tot') +
    lastOnly('Total liabilities & equity', m => m.loans + m.equity, 'gt') +
    `<tr><td class="sub small">Balance check</td>${ks.map(k => `<td class="n">${M[k].check ? '<span class="up">✓</span>' : '<span class="dn">✗</span>'}</td>`).join('')}<td></td></tr>`;
}
function viewStatements(B) {
  const names = { is: 'Income statement', cf: 'Cash flow statement', bs: 'Balance sheet' };
  return `<div class="hd"><div><div class="sub small">${esc(S.name || 'Your business')} · monthly, cash basis</div><h1>${names[S.stmt].replace(/(\w+)$/, '<em>$1</em>')}</h1></div>
    <div class="row"><div class="seg">${Object.entries({ is: 'P&L', cf: 'Cash flow', bs: 'Balance sheet' }).map(([k, n]) => `<button data-stmt="${k}" class="${S.stmt === k ? 'on' : ''}">${n}</button>`).join('')}</div><button class="btn" data-act="csvstmt">Export CSV</button></div></div>
  <div class="card"><div class="scroll"><table class="st"><tr><th></th>${B.months.map(k => `<th class="n">${mLabel(k)}</th>`).join('')}<th class="n">${S.stmt === 'bs' ? '' : 'Total'}</th></tr>${stmtRows(B, S.stmt)}</table></div></div>
  <div class="grid half" style="margin-top:14px">
    <div class="card"><h2>How these are built</h2><p class="sub small" style="margin:8px 0 0">Every bank transaction maps to an account. Revenue and expenses flow to the P&amp;L. Equipment is capitalized and depreciated over 5 years, so a big purchase doesn't wipe out one month's profit. Loans and owner money go to the balance sheet and financing cash flows. Net income + depreciation − capex ± financing = change in cash, which is why the statements tie out.</p></div>
    <div class="card"><h2>Settings</h2><div class="row" style="margin-top:10px"><label class="small sub">Business name <input type="text" id="s_name" value="${esc(S.name)}" placeholder="Your business" style="display:block;margin-top:4px;width:240px"></label>
      <label class="small sub">Opening cash balance <input type="number" id="s_open" value="${S.open}" style="display:block;margin-top:4px;width:160px"></label></div>
      <p class="sub tiny" style="margin:8px 0 0">Opening balance is the bank balance the day before the first transaction. It's filled in automatically if your CSV has a balance column.</p></div></div>`;
}
function viewForecast(B, F, K) {
  const wk = F.weeks, cats = [...new Set(wk.flatMap(w => Object.keys(w.lines)))].sort((a, b) => Math.abs(wk.reduce((s, w) => s + (w.lines[b] || 0), 0)) - Math.abs(wk.reduce((s, w) => s + (w.lines[a] || 0), 0)));
  const ins = cats.filter(c => wk.reduce((s, w) => s + (w.lines[c] || 0), 0) > 0), outs = cats.filter(c => !ins.includes(c));
  const lab = w => { const d = new Date(w.ws + 'T12:00:00Z'); return MON[d.getUTCMonth()] + ' ' + d.getUTCDate(); };
  const line = c => `<tr class="ind"><td>${esc(c)}</td>${wk.map(w => { const v = w.lines[c] || 0; return `<td class="n ${v < 0 ? 'neg' : ''}">${v ? fmt(v, { paren: 1 }) : '–'}</td>`; }).join('')}<td class="n"><b>${fmt(wk.reduce((s, w) => s + (w.lines[c] || 0), 0), { paren: 1 })}</b></td></tr>`;
  return `<div class="hd"><div><div class="sub small">Starting cash ${fmt(F.start)} · ${F.recurring.length} recurring items detected</div><h1>13-week cash <em>forecast</em></h1></div>
    <span class="check ${K.fMin < S.minCash ? 'bad' : ''}">${K.fMin < S.minCash ? '! Dips below minimum' : '✓ Stays above minimum'}</span></div>
  <div class="grid two"><div class="card"><div class="ch"><h2>Projected cash</h2><span class="sub small">dashed = forecast</span></div>${cashChart(B, F)}</div>
    <div class="card"><h2>What if…</h2><p class="sub small" style="margin:6px 0 10px">Stress-test the forecast.</p>
      <div class="slider"><span class="small">Sales change</span><input type="range" min="-50" max="50" step="5" value="${S.scen.rev}" data-scen="rev"><b class="num small">${S.scen.rev > 0 ? '+' : ''}${S.scen.rev}%</b></div>
      <div class="slider"><span class="small">Costs change</span><input type="range" min="-30" max="50" step="5" value="${S.scen.exp}" data-scen="exp"><b class="num small">${S.scen.exp > 0 ? '+' : ''}${S.scen.exp}%</b></div>
      <div class="slider"><span class="small">Minimum cash</span><input type="range" min="0" max="50000" step="1000" value="${S.minCash}" data-min="1"><b class="num small">${fmt(S.minCash, { short: 1 })}</b></div>
      <div class="grid" style="grid-template-columns:1fr 1fr;margin-top:14px"><div><div class="sub tiny">Cash in 13 weeks</div><div class="num" style="font-size:22px;font-weight:650">${fmt(K.fEnd)}</div></div><div><div class="sub tiny">Lowest point</div><div class="num ${K.fMin < S.minCash ? 'dn' : ''}" style="font-size:22px;font-weight:650">${fmt(K.fMin)}</div></div></div>
      <button class="btn" data-act="reset" style="margin-top:12px">Reset scenario</button></div></div>
  <div class="card" style="margin-top:14px"><div class="ch"><h2>Week by week</h2><button class="btn" data-act="csvfc">Export CSV</button></div><div class="scroll"><table class="st">
    <tr><th>Week of</th>${wk.map(w => `<th class="n">${lab(w)}</th>`).join('')}<th class="n">13 wk</th></tr>
    <tr><td><b>Starting cash</b></td>${wk.map((w, i) => `<td class="n">${fmt(i ? wk[i - 1].cash : F.start, { paren: 1 })}</td>`).join('')}<td></td></tr>
    <tr class="sec"><td colspan="15">Cash in</td></tr>${ins.map(line).join('')}
    <tr class="sec"><td colspan="15">Cash out</td></tr>${outs.map(line).join('')}
    <tr class="tot"><td>Net cash flow</td>${wk.map(w => `<td class="n ${w.net < 0 ? 'neg' : ''}">${fmt(w.net, { paren: 1 })}</td>`).join('')}<td class="n"><b>${fmt(wk.reduce((s, w) => s + w.net, 0), { paren: 1 })}</b></td></tr>
    <tr class="gt"><td>Ending cash</td>${wk.map(w => `<td class="n ${w.cash < S.minCash ? 'neg' : ''}">${fmt(w.cash, { paren: 1 })}</td>`).join('')}<td></td></tr></table></div>
    <p class="sub tiny" style="margin:10px 0 0">Recurring items (same payee in 3 of the last 4 months) are placed on their usual day of the month. Everything else uses its weekly average over the last 12 weeks. One-off equipment purchases, loans and owner contributions are left out.</p></div>`;
}
function viewTxns() {
  const q = S.q.toLowerCase(), list = S.txns.filter(t => (!S.onlyUnc || t.cat === 'Uncategorized') && (!q || t.desc.toLowerCase().includes(q) || t.cat.toLowerCase().includes(q))).slice().reverse();
  const unc = S.txns.filter(t => t.cat === 'Uncategorized').length, shown = list.slice(0, 400);
  const opts = c => CAT_NAMES.map(n => `<option ${n === c ? 'selected' : ''}>${n}</option>`).join('');
  return `<div class="hd"><div><div class="sub small">${S.txns.length.toLocaleString()} transactions · ${unc} uncategorized</div><h1>Transactions</h1></div>
    <div class="row"><input type="search" id="q" placeholder="Search payee or category" value="${esc(S.q)}" style="width:230px"><label class="small row" style="gap:6px"><input type="checkbox" id="onlyUnc" ${S.onlyUnc ? 'checked' : ''}>Uncategorized only</label><button class="btn" data-act="clear" style="color:var(--neg)">Clear all data</button></div></div>
  <div class="card"><p class="sub small" style="margin:0 0 10px">Change a category and Ledgerline asks to apply it to every transaction from the same payee, and remembers it for future imports.</p>
  <div class="scroll"><table><tr><th>Date</th><th>Description</th><th>Category</th><th class="n">Amount</th></tr>
  ${shown.map(t => `<tr><td class="sub">${t.date}</td><td style="white-space:normal;min-width:200px">${esc(t.desc)}</td><td><select data-cat="${t.id}">${opts(t.cat)}</select> ${t.cat === 'Uncategorized' ? '<span class="pill u">review</span>' : ''}</td><td class="n num ${t.amt < 0 ? '' : 'up'}">${fmt(t.amt, { dp: 2 })}</td></tr>`).join('')}
  </table></div>${list.length > 400 ? `<p class="sub small">Showing the latest 400 of ${list.length}. Search to narrow down.</p>` : ''}</div>`;
}
function viewReport(B, F, K) {
  const k = B.months[B.months.length - 1], m = B.M[k], pk = B.months[B.months.length - 2], p = pk ? B.M[pk] : null, ins = insights(B, K, F);
  const ch = (a, b) => b ? (a - b) / Math.abs(b || 1) : null, row = (l, a, b, cls) => `<tr class="${cls || ''}"><td>${l}</td><td class="n">${fmt(a, { paren: 1 })}</td><td class="n">${b == null ? '—' : fmt(b, { paren: 1 })}</td><td class="n ${ch(a, b) == null ? '' : ch(a, b) >= 0 ? 'up' : 'dn'}">${ch(a, b) == null ? '—' : (ch(a, b) >= 0 ? '+' : '') + pct(ch(a, b))}</td></tr>`;
  const mName = d => { const [y, mm] = d.split('-'); return ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'][+mm - 1] + ' ' + y; };
  return `<div class="hd noprint"><div><div class="sub small">Ready to print or save as PDF</div><h1>Monthly <em>report</em></h1></div><button class="btn p" data-act="print">${ICON.pr}Save as PDF</button></div>
  <div class="report"><div class="row" style="justify-content:space-between;align-items:flex-start"><div><div class="sub small" style="text-transform:uppercase;letter-spacing:.12em;font-weight:600">Financial snapshot</div><h1 style="font-size:40px;margin-top:6px">${esc(S.name || 'Your business')}</h1><div class="sub">${mName(k)}</div></div><div class="logo" style="font-size:14px">${LOGO}Ledgerline</div></div>
    <div class="grid kpis" style="margin:26px 0">${[['Revenue', fmt(m.revenue)], ['Net income', fmt(m.ni)], ['Cash at month end', fmt(m.cash)], ['13-week low', fmt(K.fMin)]].map(([l, v]) => `<div class="kpi"><div class="l">${l}</div><div class="v num" style="font-size:22px">${v}</div></div>`).join('')}</div>
    <h2 style="margin-bottom:6px">Profit &amp; loss</h2><table><tr><th></th><th class="n">${mLabel(k)}</th><th class="n">${pk ? mLabel(pk) : ''}</th><th class="n">Change</th></tr>
      ${row('Revenue', m.revenue, p && p.revenue)}${row('Cost of goods sold', -m.cogsP, p && -p.cogsP)}${row('Gross profit', m.gp, p && p.gp, 'tot')}${row('Operating expenses', -m.opexP, p && -p.opexP)}${row('EBITDA', m.ebitda, p && p.ebitda, 'tot')}${row('Depreciation, interest & tax', -(m.dep + m.interest + m.taxP), p && -(p.dep + p.interest + p.taxP))}${row('Net income', m.ni, p && p.ni, 'gt')}</table>
    <h2 style="margin:26px 0 6px">Cash</h2><table><tr><th></th><th class="n">${mLabel(k)}</th><th class="n">${pk ? mLabel(pk) : ''}</th><th class="n">Change</th></tr>
      ${row('Cash from operations', m.cfo, p && p.cfo)}${row('Cash from investing', m.cfi, p && p.cfi)}${row('Cash from financing', m.cff, p && p.cff)}${row('Net change in cash', m.ncf, p && p.ncf, 'tot')}${row('Ending cash', m.cash, p && p.cash, 'gt')}</table>
    <h2 style="margin:26px 0 8px">Highlights</h2><ul class="ins">${ins.slice(0, 5).map(([c, t]) => `<li class="${c}"><span class="ic">${c === 'g' ? '✓' : '!'}</span><span>${t}</span></li>`).join('')}</ul>
    <div style="margin-top:22px">${cashChart(B, F)}</div>
    <p class="sub tiny" style="margin-top:20px">Prepared from bank transactions on a cash basis. Equipment depreciated straight-line over 5 years. Unaudited; for management use.</p></div>`;
}

/* ---------------- render & events ---------------- */
function render() {
  const B = S.txns.length ? books() : null; if (!B && S.view !== 'home') S.view = 'home';
  const F = B ? forecast(B) : null, K = B ? kpis(B, F) : null;
  const body = !B ? viewHome() : { home: viewHome, overview: () => viewOverview(B, F, K), statements: () => viewStatements(B), forecast: () => viewForecast(B, F, K), txns: viewTxns, report: () => viewReport(B, F, K) }[S.view]();
  app.innerHTML = shell(body); wire(B, F);
}
function readFiles(files) {
  let n = 0, added = 0; const fs = [...files]; if (!fs.length) return;
  fs.forEach(f => { const r = new FileReader(); r.onload = () => { try { const res = importCSV(String(r.result)); added += res.added; } catch (e) { toast(e.message); } if (++n === fs.length) { if (added) { if (S.view === 'home') S.view = 'overview'; if (S.name.includes('(sample)')) S.name = ''; save(); render(); toast(`Imported ${added} transactions`); } } }; r.readAsText(f); });
}
function download(name, rows) { const csv = rows.map(r => r.map(c => /[",\n]/.test(String(c)) ? `"${String(c).replace(/"/g, '""')}"` : c).join(',')).join('\n'); const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([csv], { type: 'text/csv' })); a.download = name; document.body.appendChild(a); a.click(); a.remove(); }
function wire(B, F) {
  app.querySelectorAll('[data-go]').forEach(b => b.onclick = e => { e.preventDefault(); S.view = b.dataset.go; save(); render(); window.scrollTo(0, 0); });
  app.querySelectorAll('#file,.file2').forEach(i => i.onchange = () => readFiles(i.files));
  const dz = $('#drop'); if (dz) { dz.ondragover = e => { e.preventDefault(); dz.classList.add('over'); }; dz.ondragleave = () => dz.classList.remove('over'); dz.ondrop = e => { e.preventDefault(); dz.classList.remove('over'); readFiles(e.dataTransfer.files); }; }
  document.body.ondragover = e => e.preventDefault(); document.body.ondrop = e => { e.preventDefault(); if (e.dataTransfer.files.length) readFiles(e.dataTransfer.files); };
  app.querySelectorAll('[data-act]').forEach(b => b.onclick = () => { const a = b.dataset.act;
    if (a === 'sample') loadSample();
    if (a === 'print') window.print();
    if (a === 'reset') { S.scen = { rev: 0, exp: 0 }; save(); render(); }
    if (a === 'clear' && confirm('Delete all transactions and rules from this device?')) { S.txns = []; S.rules = []; S.open = 0; S.name = ''; S.view = 'home'; save(); render(); }
    if (a === 'csvstmt') { const tmp = document.createElement('table'); tmp.innerHTML = '<tr><th></th>' + B.months.map(k => `<th>${mLabel(k)}</th>`).join('') + '<th>Total</th></tr>' + stmtRows(B, S.stmt);
      download(`ledgerline-${S.stmt}.csv`, [...tmp.querySelectorAll('tr')].map(tr => [...tr.children].map(td => td.textContent.replace(/[$,]/g, '').replace(/^\((.*)\)$/, '-$1').replace('−', '-')))); }
    if (a === 'csvfc') download('ledgerline-13-week-forecast.csv', [['week_start', 'cash_in', 'cash_out', 'net', 'ending_cash']].concat(F.weeks.map(w => [w.ws, w.inflow.toFixed(2), w.outflow.toFixed(2), w.net.toFixed(2), w.cash.toFixed(2)])));
  });
  app.querySelectorAll('[data-stmt]').forEach(b => b.onclick = () => { S.stmt = b.dataset.stmt; save(); render(); });
  app.querySelectorAll('[data-scen]').forEach(r => { r.oninput = () => { r.nextElementSibling.textContent = (r.value > 0 ? '+' : '') + r.value + '%'; }; r.onchange = () => { S.scen[r.dataset.scen] = +r.value; save(); render(); }; });
  app.querySelectorAll('[data-min]').forEach(r => { r.oninput = () => { r.nextElementSibling.textContent = fmt(+r.value, { short: 1 }); }; r.onchange = () => { S.minCash = +r.value; save(); render(); }; });
  app.querySelectorAll('[data-cat]').forEach(s => s.onchange = () => { const t = S.txns.find(x => x.id === s.dataset.cat); if (!t) return; t.cat = s.value; const key = merchantKey(t.desc);
    const same = S.txns.filter(x => x !== t && merchantKey(x.desc) === key && x.cat !== s.value && Math.sign(x.amt) === Math.sign(t.amt));
    if (key && same.length && confirm(`Also set ${same.length} other "${key}" transaction${same.length > 1 ? 's' : ''} to ${s.value}, and remember it for future imports?`)) { same.forEach(x => x.cat = s.value); S.rules = S.rules.filter(r => r[0] !== key); S.rules.unshift([key, s.value]); }
    save(); render(); });
  const q = $('#q'); if (q) { q.oninput = () => { S.q = q.value; const p = q.selectionStart; render(); const n = $('#q'); n.focus(); n.setSelectionRange(p, p); }; }
  const ou = $('#onlyUnc'); if (ou) ou.onchange = () => { S.onlyUnc = ou.checked; render(); };
  const sn = $('#s_name'); if (sn) sn.onchange = () => { S.name = sn.value.trim(); save(); render(); };
  const so = $('#s_open'); if (so) so.onchange = () => { S.open = +so.value || 0; save(); render(); };
}
render();
})();
