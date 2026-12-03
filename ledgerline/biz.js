/* Ledgerline business mode: cash-basis books, three statements, 13-week forecast, health score. */
const CATS_B = {
  'Revenue': 'rev', 'Other income': 'rev',
  'Cost of goods sold': 'cogs', 'Merchant fees': 'cogs',
  'Payroll': 'opex', 'Rent': 'opex', 'Utilities': 'opex', 'Software': 'opex', 'Marketing': 'opex', 'Insurance': 'opex',
  'Professional fees': 'opex', 'Repairs & maintenance': 'opex', 'Supplies': 'opex', 'Travel & meals': 'opex', 'Vehicle & fuel': 'opex', 'Bank fees': 'opex', 'Other expense': 'opex',
  'Interest expense': 'int', 'Income tax': 'tax', 'Equipment purchase': 'capex',
  'Loan proceeds': 'loanin', 'Loan principal': 'loanout', 'Owner contribution': 'contrib', 'Owner draw': 'draw',
  'Transfer': 'xfer', 'Uncategorized': 'unc'
};
const RULES_B = [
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
const MB = { key: 'b', CATS: CATS_B, RULES: RULES_B, inOnly: ['rev', 'loanin', 'contrib'], outOnly: ['cogs', 'opex', 'tax', 'int', 'capex', 'loanout', 'draw'], spendTypes: ['cogs', 'opex', 'int', 'tax', 'unc'] };

function sampleBiz() {
  /* Fictional coffee roaster & café, 6 full months ending last month. Deterministic pseudo-random. */
  let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  const T = [], today = new Date(), end = new Date(Date.UTC(today.getUTCFullYear(), today.getUTCMonth(), 0)), start = new Date(Date.UTC(end.getUTCFullYear(), end.getUTCMonth() - 5, 1));
  const push = (d, desc, amt) => T.push({ date: d.toISOString().slice(0, 10), desc, amt: Math.round(amt * 100) / 100 });
  for (let d = new Date(start), i = 0; d <= end; d.setUTCDate(d.getUTCDate() + 1), i++) {
    const dow = d.getUTCDay(), dom = d.getUTCDate(), mi = (d.getUTCFullYear() - start.getUTCFullYear()) * 12 + d.getUTCMonth() - start.getUTCMonth(), grow = 1 + 0.02 * mi, season = [1, .96, 1.04, 1.08, 1.12, 1.18][mi] || 1;
    if (dow !== 1) { const sales = (dow === 6 || dow === 0 ? 2250 : 1520) * grow * season * (0.85 + 0.3 * rnd()); push(d, 'SQUARE INC DEPOSIT ' + (1000 + i), sales); push(d, 'SQUARE FEE ' + (1000 + i), -sales * 0.029); }
    if (dow === 2) push(d, 'SYSCO FOODS #4471', -(2150 + 400 * rnd()) * grow * season);
    if (dow === 4) push(d, 'BLUE HILL GREEN COFFEE SUPPLIER', -(1100 + 300 * rnd()) * grow);
    if (dom === 1) push(d, 'ACH RENT - MAPLE PROPERTY MGMT', -6200);
    if (dom === 15 || dom === 28) push(d, 'GUSTO PAYROLL', -(8600 + 700 * rnd()) * (1 + 0.02 * mi));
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
function loadSampleBiz() { const sp = S.b = blankB(); sp.txns = sampleBiz().map(t => Object.assign({ id: uid(), cat: categorize(MB, sp, t.desc, t.amt) }, t)); sp.open = 18500; sp.name = 'Northside Coffee Roasters (sample)'; sp.ind = 'cafe'; }

/* ---------------- the books ---------------- */
const DEP_MONTHS = 60;
function books(sp) {
  const tx = sp.txns.filter(t => CATS_B[t.cat] !== 'xfer'); if (!tx.length) return null;
  const months = []; { let k = mKey(tx[0].date); const lastK = mKey(tx[tx.length - 1].date); while (k <= lastK) { months.push(k); k = addMonths(k, 1); } }
  const M = {}; for (const k of months) M[k] = { cats: {}, rev: 0, cogs: 0, opex: 0, int: 0, tax: 0, capex: 0, loanin: 0, loanout: 0, contrib: 0, draw: 0, unc: 0, uncIn: 0, uncOut: 0, net: 0 };
  for (const t of tx) { const m = M[mKey(t.date)], ty = CATS_B[t.cat] || 'unc'; m.cats[t.cat] = (m.cats[t.cat] || 0) + t.amt; m.net += t.amt;
    if (ty === 'unc') { m.unc += t.amt; if (t.amt > 0) m.uncIn += t.amt; else m.uncOut += t.amt; } else m[ty] += t.amt; }
  let capexCum = 0, depCum = 0, loans = 0, equityAdj = 0, cash = sp.open, re = 0; const vintages = [];
  for (const k of months) { const m = M[k];
    const revenue = m.rev + m.uncIn, cogs = -m.cogs, gp = revenue - cogs, opex = -m.opex - m.uncOut;
    let dep = 0; for (const v of vintages) dep += v / DEP_MONTHS; dep = Math.min(dep, capexCum - depCum);
    const ebitda = gp - opex, ebit = ebitda - dep, interest = -m.int, ebt = ebit - interest, tax = -m.tax, ni = ebt - tax;
    if (m.capex) vintages.push(-m.capex);
    capexCum += -m.capex; depCum += dep; loans += m.loanin + m.loanout; equityAdj += m.contrib + m.draw; re += ni;
    const cfo = ni + dep, cfi = m.capex, cff = m.loanin + m.loanout + m.contrib + m.draw, ncf = cfo + cfi + cff; cash += ncf;
    Object.assign(m, { revenue, cogsP: cogs, gp, opexP: opex, ebitda, dep, ebit, interest, ebt, taxP: tax, ni, cfo, cfi, cff, ncf, cash, nfa: capexCum - depCum, loans, equity: sp.open + equityAdj + re, contribCum: equityAdj, re, assets: cash + capexCum - depCum, exp: cogs + opex + interest + tax });
    m.check = Math.abs(m.assets - (m.loans + m.equity)) < 0.5 && Math.abs(m.ncf - m.net) < 0.5;
  }
  return { months, M };
}
const lastM = (B, n = 1) => B.months.slice(-n).map(k => B.M[k]);

function forecastB(sp, B, o = {}) {
  const tx = sp.txns.filter(t => CATS_B[t.cat] !== 'xfer'); if (!tx.length) return null;
  const end = tx[tx.length - 1].date, from = addDays(end, -83), recent = tx.filter(t => t.date > from);
  const lastMonths = B.months.slice(-4), recurring = [], seenKey = {}, byM = {};
  for (const t of tx) if (lastMonths.includes(mKey(t.date))) { const k = merchantKey(t.desc) + '|' + t.cat + '|' + Math.sign(t.amt); (byM[k] = byM[k] || []).push(t); }
  for (const [k, arr] of Object.entries(byM)) { const ms = new Set(arr.map(t => mKey(t.date))), per = arr.length / ms.size;
    if (ms.size >= (lastMonths.length >= 4 ? 3 : 2) && per <= 2.2 && Math.abs(avg(arr.map(t => t.amt))) >= 50) { const days = [...new Set(arr.map(t => +t.date.slice(8, 10)))];
      recurring.push({ k, name: pretty(arr[arr.length - 1].desc), cat: arr[0].cat, amt: avg(arr.map(t => t.amt)), days: (() => { const cl = []; for (const d of arr.map(t => +t.date.slice(8, 10)).sort((x, y) => x - y)) { const c = cl[cl.length - 1]; if (c && d - c[c.length - 1] <= 4) c.push(d); else cl.push([d]); } return per >= 1.4 && cl.length >= 2 ? cl.map(c => Math.round(avg(c))) : [Math.round(avg(arr.map(t => +t.date.slice(8, 10))))]; })() }); seenKey[k] = 1; } }
  const nonRec = recent.filter(t => !seenKey[merchantKey(t.desc) + '|' + t.cat + '|' + Math.sign(t.amt)] && !['capex', 'loanin', 'contrib', 'tax'].includes(CATS_B[t.cat]));
  /* weekly averages over the history actually available (up to 12 weeks), so a newer business isn't understated */
  const nW = Math.min(12, ((Date.parse(end) - Date.parse(tx[0].date > from ? tx[0].date : addDays(from, 1))) / 864e5 + 1) / 7);
  const weekly = {}; for (const t of nonRec) weekly[t.cat] = (weekly[t.cat] || 0) + t.amt / nW;
  /* sales trend: least-squares slope of weekly sales over the last 26 weeks, damped by half and capped, so a growing (or shrinking)
     business isn't projected flat. Supplier costs and card fees move with sales; fixed bills don't. Backtested on the sample: cut 13-week error roughly in half. */
  const wkRev = []; for (let i = 25; i >= 0; i--) { const we0 = addDays(end, -7 * i), ws0 = addDays(we0, -6); if (ws0 < tx[0].date) continue; wkRev.push(sum(tx.filter(t => t.date >= ws0 && t.date <= we0 && CATS_B[t.cat] === 'rev').map(t => t.amt))); }
  const wAvg = avg(wkRev.slice(-12)) || 1, slopeW = wkRev.length >= 8 ? (() => { const n = wkRev.length, xm = (n - 1) / 2, ym = avg(wkRev); return sum(wkRev.map((y, i) => (i - xm) * (y - ym))) / sum(wkRev.map((_, i) => (i - xm) ** 2)); })() : 0;
  const trend = w => Math.max(0.85, Math.min(1.25, 1 + 0.5 * slopeW / wAvg * (w + 6.5))), isVar = c => ['rev', 'cogs'].includes(CATS_B[c]) || c === 'Merchant fees';
  /* likely range: week-to-week swings in net cash over the last 12 weeks */
  const wkNet = []; for (let i = 11; i >= 0; i--) { const we0 = addDays(end, -7 * i), ws0 = addDays(we0, -6); if (ws0 < tx[0].date) continue; wkNet.push(sum(recent.filter(t => t.date >= ws0 && t.date <= we0 && !['capex', 'loanin', 'contrib', 'tax'].includes(CATS_B[t.cat])).map(t => t.amt))); }
  const sdW = Math.sqrt(avg(wkNet.map(v => (v - avg(wkNet)) ** 2)));
  const sc = o.scen || sp.scen, rs = 1 + sc.rev / 100, es = 1 + sc.exp / 100, isRev = c => CATS_B[c] === 'rev' || CATS_B[c] === 'unc';
  const weeks = []; let cash = B.M[B.months[B.months.length - 1]].cash; const start = cash;
  for (let w = 0; w < 13; w++) {
    const ws = addDays(end, 1 + 7 * w), we = addDays(ws, 6); let inflow = 0, outflow = 0; const lines = {};
    const raw = (cat, v) => { lines[cat] = (lines[cat] || 0) + v; if (v > 0) inflow += v; else outflow += v; };
    const add = (cat, a) => raw(cat, a * (a > 0 && isRev(cat) ? rs : a < 0 && !['loanout', 'draw'].includes(CATS_B[cat]) ? es : 1));
    for (const [cat, a] of Object.entries(weekly)) add(cat, a * (isVar(cat) && !o.flat ? trend(w) : 1));
    for (const r of recurring) for (let d = ws; d <= we; d = addDays(d, 1)) { const dm = new Date(+d.slice(0, 4), +d.slice(5, 7), 0).getDate(); /* a bill due on the 31st lands on the 30th in a 30-day month */ if (r.days.some(x => Math.min(x, dm) === +d.slice(8, 10))) add(r.cat, r.amt); }
    if (o.weekly && w >= (o.from || 0)) raw(o.cat || 'Payroll', o.weekly);
    if (o.one && w === (o.from || 0)) raw('Equipment purchase', o.one);
    cash += inflow + outflow; weeks.push({ ws, we, inflow, outflow, net: inflow + outflow, cash, lines });
  }
  const min = Math.min(...weeks.map(w => w.cash));
  return { weeks, recurring, start, end, min, minW: weeks.find(w => w.cash === min), fEnd: weeks[12].cash, trendPct: wkRev.length >= 8 ? 0.5 * slopeW / wAvg : null, band: sdW * Math.sqrt(wkNet.length >= 4 ? 13 : 0) || 0, histW: Math.round(nW) };
}
function billsB(F, days = 30) { const out = []; for (let i = 1; i <= days; i++) { const d = addDays(F.end, i), dom = +d.slice(8, 10); for (const r of F.recurring) if (r.amt < 0 && CATS_B[r.cat] !== 'draw' && r.days.includes(dom)) out.push(Object.assign({ date: d }, r)); } return out; }
function kpisB(sp, B, F) {
  const L3 = lastM(B, 3), P3 = B.months.length >= 6 ? B.months.slice(-6, -3).map(k => B.M[k]) : null, cur = lastM(B)[0], prev = B.months.length > 1 ? B.M[B.months[B.months.length - 2]] : null;
  const rev3 = avg(L3.map(m => m.revenue)), ni3 = avg(L3.map(m => m.ni)), ncf3 = avg(L3.map(m => m.ncf)), exp3 = avg(L3.map(m => m.exp)), gm = avg(L3.map(m => m.gp)) / (rev3 || 1);
  const burn = ncf3 < 0 ? -ncf3 : 0;
  return { cur, prev, k: B.months[B.months.length - 1], pk: B.months[B.months.length - 2], rev3, ni3, ncf3, exp3, gm, nm: ni3 / (rev3 || 1), burn, runway: burn ? cur.cash / burn : null, revGrowth: P3 ? rev3 / avg(P3.map(m => m.revenue)) - 1 : null, cash: cur.cash, fMin: F.min, fMinW: F.minW, fEnd: F.fEnd, buf: cur.cash / (exp3 || 1), fixed: avg(L3.map(m => m.opexP + m.interest)) };
}
const gradeLabel = s => s >= 80 ? ['Excellent', 'g', 'var(--acc)'] : s >= 65 ? ['Good', 'g', 'var(--acc)'] : s >= 50 ? ['Fair', 'w', 'var(--warn)'] : ['Needs attention', 'r', 'var(--neg)'];
function healthB(sp, K) {
  const unc = sp.txns.filter(t => t.cat === 'Uncategorized').length / (sp.txns.length || 1);
  const parts = [
    ['Profitability', 25 * cl(K.nm / 0.15), 25, `${pct(K.nm)} net margin. 15% or more earns full marks.`],
    ['Cash trend', K.ncf3 >= 0 ? 25 : 25 * cl(K.runway / 12), 25, K.ncf3 >= 0 ? `Cash growing about ${fmt(K.ncf3)} a month.` : `${K.runway.toFixed(1)} months of runway at the current burn.`],
    ['Cash cushion', 25 * cl(K.buf / 3), 25, `${K.buf.toFixed(1)} months of expenses in the bank. 3 or more is ideal.`],
    ['Growth', K.revGrowth == null ? 10 : 15 * cl((K.revGrowth + 0.1) / 0.2), 15, K.revGrowth == null ? 'Needs 6 months of data to measure.' : `Sales ${K.revGrowth >= 0 ? 'up' : 'down'} ${pct(Math.abs(K.revGrowth))} vs the prior 3 months.`],
    ['Clean books', 10 * cl(1 - unc * 5), 10, unc ? `${pct(unc)} of transactions still need a category.` : 'Every transaction has a category.']
  ];
  const score = Math.round(sum(parts.map(p => p[1]))), [label, cls, col] = gradeLabel(score);
  return { score, label, cls, col, parts };
}
function insightsB(sp, B, K) {
  const out = [], L3 = lastM(B, 3), rev = K.rev3 || 1, catAvg = {};
  for (const m of L3) for (const [c, v] of Object.entries(m.cats)) if (v < 0 && ['opex', 'cogs'].includes(CATS_B[c])) catAvg[c] = (catAvg[c] || 0) - v / 3;
  const top = Object.entries(catAvg).sort((a, b) => b[1] - a[1]);
  if (K.revGrowth != null) out.push([K.revGrowth >= 0 ? 'g' : 'w', `Sales are <b>${K.revGrowth >= 0 ? 'up' : 'down'} ${pct(Math.abs(K.revGrowth))}</b> over the last 3 months vs the 3 before.`]);
  out.push([K.gm >= 0.5 ? 'g' : 'w', `Each $1 of sales leaves <b>${Math.round(100 * K.gm)}¢</b> after the direct cost of what you sold (gross margin).`]);
  if (top[0]) out.push(['g', `Biggest cost: <b>${esc(top[0][0])}</b> at ${fmt(top[0][1])} a month, ${pct(top[0][1] / rev)} of sales.`]);
  const rent = catAvg['Rent']; if (rent && rent / rev > 0.12) out.push(['w', `Rent is <b>${pct(rent / rev)}</b> of sales. Under 10% is a common target.`]);
  const pr = catAvg['Payroll']; if (pr && pr / rev > 0.35) out.push(['w', `Payroll is <b>${pct(pr / rev)}</b> of sales, on the high side. Check staffing against busy hours.`]);
  if (K.burn) out.push(['w', `Cash is falling about <b>${fmt(K.burn)} a month</b>. That's <b>${K.runway.toFixed(1)} months</b> of runway.`]);
  else out.push(['g', `Cash grew about <b>${fmt(K.ncf3)} a month</b> after everything, including loan payments and owner draws.`]);
  if (K.fMin < sp.minCash) out.push(['w', `The forecast dips to <b>${fmt(K.fMin)}</b> the week of ${dLabel(K.fMinW.ws)}, below your ${fmt(sp.minCash)} minimum.`]);
  const unc = sp.txns.filter(t => t.cat === 'Uncategorized').length; if (unc) out.push(['w', `<b>${unc} transactions</b> need a category. Fix them in Activity for accurate numbers.`]);
  return out;
}
const grade = (x, g, w, lower) => !isFinite(x) ? '' : lower ? (x <= g ? 'g' : x <= w ? 'w' : 'r') : (x >= g ? 'g' : x >= w ? 'w' : 'r');
function ratiosB(B, K) {
  const L = lastM(B, 3), s = f => sum(L.map(f)), rev = s(m => m.revenue) || 1, ser = f => B.months.map(k => f(B.M[k])), cat = c => -sum(L.map(m => m.cats[c] || 0));
  const debtSvc = s(m => m.interest - m.loanout), dscr = debtSvc > 0 ? s(m => m.ebitda) / debtSvc : null, cur = K.cur, de = cur.equity > 0 ? cur.loans / cur.equity : null, be = K.fixed / (K.gm || 1);
  const r = (n, x, v, ok, sr, d, b, pctSer) => ({ n, x, v, ok, sr, d, b, pctSer });
  return [
    r('Gross margin', s(m => m.gp) / rev, pct(s(m => m.gp) / rev), grade(s(m => m.gp) / rev, .5, .3), ser(m => m.gp / (m.revenue || 1)), 'Of every $1 of sales, what is left after the direct cost of what you sold.', 'Healthy: 50%+ for cafés and retail, 60%+ for services.'),
    r('Operating margin', s(m => m.ebit) / rev, pct(s(m => m.ebit) / rev), grade(s(m => m.ebit) / rev, .1, 0), ser(m => m.ebit / (m.revenue || 1)), 'Profit from running the business, before interest and tax, as a share of sales.', 'Healthy: 10%+.'),
    r('Net margin', s(m => m.ni) / rev, pct(s(m => m.ni) / rev), grade(s(m => m.ni) / rev, .08, 0), ser(m => m.ni / (m.revenue || 1)), 'What you keep from each dollar of sales after every cost.', 'Healthy: 8%+ for small businesses.'),
    r('Payroll to sales', cat('Payroll') / rev, pct(cat('Payroll') / rev), grade(cat('Payroll') / rev, .3, .38, 1), ser(m => -(m.cats.Payroll || 0) / (m.revenue || 1)), 'How much of your sales goes to paying your team.', 'Typical: 25–35% for restaurants and cafés.'),
    r('Rent to sales', cat('Rent') / rev, pct(cat('Rent') / rev), grade(cat('Rent') / rev, .1, .15, 1), ser(m => -(m.cats.Rent || 0) / (m.revenue || 1)), 'Occupancy cost as a share of sales.', 'Target: under 10%.'),
    r('Months of cash', K.buf, K.buf.toFixed(1), grade(K.buf, 3, 1), ser(m => m.cash / (m.exp || 1)), 'How many months of expenses your bank balance would cover with zero sales.', 'Healthy: 3 or more.'),
    r('Debt to equity', de, de == null ? '—' : de.toFixed(2) + '×', de == null ? '' : grade(de, 1, 2, 1), ser(m => m.equity > 0 ? m.loans / m.equity : 0), 'How much you owe for every $1 of value that belongs to you.', 'Comfortable: under 1×.'),
    r('Debt service coverage', dscr, dscr == null ? '—' : dscr.toFixed(2) + '×', dscr == null ? '' : grade(dscr, 1.25, 1), ser(m => (m.interest - m.loanout) > 0 ? m.ebitda / (m.interest - m.loanout) : 0), 'Cash profit compared with your loan payments. Banks check this before lending.', 'Banks usually want 1.25× or more.'),
    r('Break-even sales', be, fmt(be) + '/mo', grade(K.rev3 / be, 1.15, 1), null, `The monthly sales you need to cover fixed costs (${fmt(K.fixed)}) at your ${pct(K.gm)} gross margin.`, `You're averaging ${fmt(K.rev3)}, ${pct(Math.abs(K.rev3 / be - 1))} ${K.rev3 >= be ? 'above' : 'below'} break-even.`)
  ];
}
function stmtRows(sp, B, kind) {
  const ks = B.months, M = B.M, row = (l, f, cls) => `<tr class="${cls || ''}"><td>${l}</td>${ks.map(k => { const v = f(M[k]); return `<td class="n ${v < -0.005 ? 'neg' : ''}">${fmt(v, { paren: 1 })}</td>`; }).join('')}<td class="n"><b>${fmt(sum(ks.map(k => f(M[k]))), { paren: 1 })}</b></td></tr>`;
  const sec = l => `<tr class="sec"><td colspan="${ks.length + 2}">${l}</td></tr>`, catRow = (c, sg) => row(c, m => sg * (m.cats[c] || 0), 'ind');
  const used = t => Object.keys(CATS_B).filter(c => CATS_B[c] === t && ks.some(k => M[k].cats[c]));
  const lastOnly = (l, f, cls) => `<tr class="${cls || ''}"><td>${l}</td>${ks.map(k => `<td class="n">${fmt(f(M[k]), { paren: 1 })}</td>`).join('')}<td></td></tr>`;
  if (kind === 'is') return sec('Revenue') + used('rev').map(c => catRow(c, 1)).join('') + (ks.some(k => M[k].uncIn) ? row('Uncategorized income', m => m.uncIn, 'ind') : '') + row('Total revenue', m => m.revenue, 'tot') +
    sec('Cost of goods sold') + used('cogs').map(c => catRow(c, -1)).join('') + row('Gross profit', m => m.gp, 'tot') + `<tr class="ind"><td>Gross margin</td>${ks.map(k => `<td class="n">${pct(M[k].gp / (M[k].revenue || 1), 1)}</td>`).join('')}<td class="n">${pct(sum(ks.map(k => M[k].gp)) / (sum(ks.map(k => M[k].revenue)) || 1), 1)}</td></tr>` +
    sec('Operating expenses') + used('opex').map(c => catRow(c, -1)).join('') + (ks.some(k => M[k].uncOut) ? row('Uncategorized expenses', m => -m.uncOut, 'ind') : '') + row('Total operating expenses', m => m.opexP, 'tot') +
    row('EBITDA', m => m.ebitda, 'tot') + row('Depreciation', m => m.dep, 'ind') + row('Operating income (EBIT)', m => m.ebit, 'tot') + row('Interest expense', m => m.interest, 'ind') + row('Income tax', m => m.taxP, 'ind') + row('Net income', m => m.ni, 'gt');
  if (kind === 'cf') return sec('Operating activities') + row('Net income', m => m.ni, 'ind') + row('Add back: depreciation', m => m.dep, 'ind') + row('Cash from operations', m => m.cfo, 'tot') +
    sec('Investing activities') + row('Equipment purchases', m => m.cfi, 'ind') + row('Cash from investing', m => m.cfi, 'tot') +
    sec('Financing activities') + row('Loan proceeds', m => m.loanin, 'ind') + row('Loan principal repaid', m => m.loanout, 'ind') + row('Owner contributions', m => m.contrib, 'ind') + row('Owner draws', m => m.draw, 'ind') + row('Cash from financing', m => m.cff, 'tot') +
    row('Net change in cash', m => m.ncf, 'tot') + lastOnly('Ending cash', m => m.cash, 'gt');
  return sec('Assets') + lastOnly('Cash', m => m.cash, 'ind') + lastOnly('Equipment, net of depreciation', m => m.nfa, 'ind') + lastOnly('Total assets', m => m.assets, 'tot') +
    sec('Liabilities') + lastOnly('Loans payable', m => m.loans, 'ind') + lastOnly('Total liabilities', m => m.loans, 'tot') +
    sec("Owner's equity") + lastOnly('Opening equity', () => sp.open, 'ind') + lastOnly('Owner contributions less draws', m => m.contribCum, 'ind') + lastOnly('Retained earnings', m => m.re, 'ind') + lastOnly('Total equity', m => m.equity, 'tot') +
    lastOnly('Total liabilities & equity', m => m.loans + m.equity, 'gt') + `<tr><td class="sub small">Balance check</td>${ks.map(k => `<td class="n">${M[k].check ? '<span class="up">✓</span>' : '<span class="dn">✗</span>'}</td>`).join('')}<td></td></tr>`;
}
function affOptsB(a) { const amt = Math.abs(+a.amt || 0); return a.kind === 'hire' ? { weekly: -amt * 1.1 * 12 / 52, cat: 'Payroll', from: +a.wk } : a.kind === 'monthly' ? { weekly: -amt * 12 / 52, cat: 'Other expense', from: +a.wk } : { one: -amt, from: +a.wk }; }
function verdictB(sp, K, F2, a) {
  const monthly = a.kind === 'one' ? 0 : (+a.amt) * (a.kind === 'hire' ? 1.1 : 1), newNi = K.ni3 - monthly;
  const cls = F2.min >= sp.minCash ? 'g' : F2.min >= 0 ? 'w' : 'r', big = cls === 'g' ? 'Yes, comfortably.' : cls === 'w' ? 'Yes, but it gets tight.' : 'Not yet.';
  let t = `Cash would bottom out at <b>${fmt(F2.min)}</b> (week of ${dLabel(F2.minW.ws)}) and end the 13 weeks at <b>${fmt(F2.fEnd)}</b>.`;
  if (monthly) t += ` Monthly profit would go from ${fmt(K.ni3)} to <b>${fmt(newNi)}</b>${newNi < 0 ? ', which is a loss' : ''}.`;
  if (a.kind === 'hire') t += ' Includes about 10% extra for payroll taxes.';
  if (cls === 'w') t += ` That's below your ${fmt(sp.minCash)} safety minimum, so keep an eye on it.`;
  if (cls === 'r') t += ` You'd need about ${fmt(-F2.min + sp.minCash)} more cash, more sales, or a later start date.`;
  return { cls, big, t };
}

/* ---------------- business views ---------------- */
/* Self-test on YOUR history: forecast 13 weeks from 5 past dates, compare with what really happened. */
function fcCheckB(sp) {
  const all = sp.txns; if (all.length < 40) return null; const end = all[all.length - 1].date, key = all.length + end; if (fcCheckB.k === key) return fcCheckB.v;
  const skip = t => CATS_B[t.cat] === 'xfer' || ['capex', 'loanin', 'contrib', 'tax'].includes(CATS_B[t.cat]), out = [];
  for (const back of [91, 105, 120, 135, 150]) { const D = addDays(end, -back); if (D < addDays(all[0].date, 56)) continue;
    const s2 = Object.assign({}, sp, { txns: all.filter(t => t.date <= D), scen: { rev: 0, exp: 0 } }), B2 = books(s2); if (!B2) continue; const F = forecastB(s2, B2); if (!F) continue;
    const done = F.weeks.filter(w => w.we <= end); if (done.length < 13) continue; const last = s2.txns[s2.txns.length - 1].date, w1 = done[12].we;
    const win = all.filter(t => t.date > last && t.date <= w1 && !skip(t)), act = sum(win.map(t => t.amt)), pred = sum(done.map(w => w.net)), rev = sum(win.filter(t => CATS_B[t.cat] === 'rev').map(t => t.amt));
    out.push({ D, pred, act, errPct: Math.abs(pred - act) / (rev || 1), inBand: Math.abs(pred - act) <= F.band }); }
  const v = out.length >= 2 ? { n: out.length, med: median(out.map(o => o.errPct)), inBand: out.filter(o => o.inBand).length, out } : null;
  fcCheckB.k = key; return fcCheckB.v = v;
}
function bizCtx() { const sp = S.b, B = books(sp); if (!B) return null; const F = forecastB(sp, B), K = kpisB(sp, B, F), H = healthB(sp, K); return { sp, B, F, K, H }; }
function cashSeries(sp) { const tx = sp.txns.filter(t => CATS_B[t.cat] !== 'xfer'); let c = sp.open; const pts = []; let lastD = null;
  for (const t of tx) { c += t.amt; if (t.date !== lastD) pts.push([Date.parse(t.date), c]); else pts[pts.length - 1][1] = c; lastD = t.date; } return pts; }
function cashChartB(X, F2) {
  const { sp, B, F } = X, pts = cashSeries(sp), last = pts[pts.length - 1], fp = [last].concat(F.weeks.map(w => [Date.parse(w.we), w.cash]));
  const series = [{ pts, col: 'var(--c1)', area: true }, { pts: fp, col: 'var(--c1)', dash: true, end: true }];
  if (F2) series.push({ pts: [last].concat(F2.weeks.map(w => [Date.parse(w.we), w.cash])), col: 'var(--ai)', dash: true, end: true });
  return lineChart({ series, xl: B.months.map(k => [Date.parse(k + '-15'), MON[+k.slice(5) - 1]]), refs: [{ y: sp.minCash, label: 'minimum ' + fmt(sp.minCash, { short: 1 }), col: 'var(--warn)' }], split: last[0], label: 'Cash balance and forecast' })
    + `<div class="legend"><span><i style="background:var(--c1)"></i>Actual</span><span><i style="background:var(--c1);opacity:.5"></i>Forecast</span>${F2 ? '<span><i style="background:var(--ai)"></i>With your plan</span>' : ''}<span><i style="background:var(--warn)"></i>Your minimum</span></div>`;
}
function viewHomeB(X) {
  const { sp, B, F, K, H } = X, m = K.cur, p = K.prev, rc = p ? (m.revenue - p.revenue) / Math.abs(p.revenue || 1) : null, hr = new Date().getHours();
  const head = { Excellent: 'Your business is in great shape.', Good: 'Your business is in good shape.', Fair: 'Steady, with a few spots to watch.', 'Needs attention': 'A few things need your attention.' }[H.label];
  const story = `${mName(K.k)} brought in <b>${fmt(m.revenue)}</b> in sales${rc == null ? '' : ` (${rc >= 0 ? 'up' : 'down'} ${pct(Math.abs(rc))} on ${mName(K.pk)})`} and you kept <b>${fmt(m.ni)}</b> as profit. Cash is <b>${fmt(K.cash)}</b>, ${K.ncf3 >= 0 ? `growing about ${fmt(K.ncf3)} a month` : `falling about ${fmt(K.burn)} a month`}. ${K.fMin < sp.minCash ? `Heads up: the forecast dips to ${fmt(K.fMin)} the week of ${dLabel(K.fMinW.ws)}.` : 'The next 13 weeks look covered.'}`;
  const exp = {}; for (const mm of lastM(B, 3)) for (const [c, v] of Object.entries(mm.cats)) if (v < 0 && MB.spendTypes.includes(CATS_B[c])) exp[c] = (exp[c] || 0) - v / 3;
  const top = Object.entries(exp).sort((a, b) => b[1] - a[1]).slice(0, 5).map(([c, v]) => [c, v, null, PAL[Object.keys(CATS_B).indexOf(c) % PAL.length]]);
  const ins = insightsB(sp, B, K);
  return `<div class="ph"><div><div class="eyebrow">${hr < 12 ? 'Good morning' : hr < 18 ? 'Good afternoon' : 'Good evening'} · ${esc(shortName(sp) || 'Your business')}</div><h1>Here's how business <em>is going.</em></h1></div><button class="btn" data-go="reports" data-rep="sum">${I('doc')}Monthly report</button></div>
  <div class="card hello">${ring(H.score, H.col, 'Health score')}<div><span class="pill ${H.cls}">${H.label}</span><h2 style="margin-top:10px">${head}</h2><p>${story}</p><div class="chips">${['Why did profit change last month?', 'Can I afford to hire at $3,000/month?', 'How can I cut costs?', 'What is EBITDA?'].map(chipQ).join('')}</div></div></div>
  <div class="grid g4 mt">
    ${kpi('Cash today', 'Your bank balance at the end of the latest month in your data.', fmt(K.cash), K.burn ? `${K.runway.toFixed(1)} months of runway` : `▲ ${fmt(K.ncf3, { short: 1 })}/mo trend`, K.burn ? 'dn' : 'up', spark(B.months.map(k => B.M[k].cash)))}
    ${kpi('Sales · ' + MON[+K.k.slice(5) - 1], 'Money that came in from customers this month (cash basis).', fmt(m.revenue), rc == null ? 'this month' : `${rc >= 0 ? '▲' : '▼'} ${pct(Math.abs(rc), 1)} vs last month`, rc == null ? '' : rc >= 0 ? 'up' : 'dn', spark(B.months.map(k => B.M[k].revenue)))}
    ${kpi('Profit · ' + MON[+K.k.slice(5) - 1], 'Net income: sales minus every business cost, including depreciation, interest and tax. Owner draws are not costs.', fmt(m.ni), `${pct(m.ni / (m.revenue || 1), 1)} of sales`, m.ni >= 0 ? 'up' : 'dn', spark(B.months.map(k => B.M[k].ni), 'var(--c3)'))}
    ${kpi('Cash in 13 weeks', 'Projected from your recurring bills and recent weekly averages.', fmt(K.fEnd), `Low point ${fmt(K.fMin, { short: 1 })}`, K.fMin < sp.minCash ? 'dn' : 'sub', spark(F.weeks.map(w => w.cash), 'var(--ai)'))}
  </div>
  <div class="grid g21 mt"><div class="card"><div class="hd"><h2>Cash balance</h2><span class="sub small">Actual and next 13 weeks</span></div>${cashChartB(X)}</div>
    <div class="card"><div class="hd"><h2>Your week</h2><span class="sub small">Avg sales per day · 90 days</span></div>${(() => { const SPt = salesPatterns(sp, B); return SPt ? dowChart(SPt) + `<p class="small" style="margin:10px 0 0">${SPt.best ? `<b>${DOWF[SPt.best[0]]}</b> is your best day at ${fmt(SPt.best[1])}${SPt.worst && SPt.worst[0] !== SPt.best[0] ? `; <b>${DOWF[SPt.worst[0]]}</b> is slowest at ${fmt(SPt.worst[1])}` : ''}.` : ''} ${SPt.closed.length ? `Closed ${SPt.closed.map(i => DOWF[i] + 's').join(' and ')}.` : ''} Break-even is about <b>${fmt(ckB(X).be / (SPt.daysOpen || 26))}</b> a day.</p>` : '<p class="sub">No sales yet.</p>'; })()}</div></div>
  <div class="card plan mt"><div class="hd"><h2>${I('ai')} Do this next</h2><button class="btn ghost" data-go="checkup">Full checkup</button></div>${(() => { const C = ckB(X); return `<ol class="cklist cols3">${C.acts.slice(0, 3).map(a => `<li><div><b>${a.title}</b><p class="small sub" style="margin:3px 0 0">${a.how}</p></div><div class="n">${a.impact ? `<b class="up num">+${fmt(a.impact, { short: 1 })}</b><span class="tiny sub">a year</span>` : '<span class="tiny sub">protects cash</span>'}</div></li>`).join('')}</ol>`; })()}<details style="margin-top:10px"><summary class="small sub" style="cursor:pointer;font-weight:600">What else I noticed (${ins.length})</summary><div style="margin-top:10px">${insList(ins)}</div></details></div>
  <div class="grid g2 mt"><div class="card"><div class="hd"><h2>Why profit changed</h2><span class="sub small">${mLabel(K.k)} vs ${K.pk ? mLabel(K.pk) : ''}</span></div>${K.pk ? bridgeView(bridgeB(sp, B, K.k, K.pk), true) + '<button class="go" data-q="Why did profit change last month?">Explain it in detail →</button>' : '<p class="sub">Needs two months of data.</p>'}</div>
    <div class="card"><div class="hd"><h2>Sales, costs &amp; profit</h2><span class="sub small">By month</span></div>${barsChart(B.months.slice(-6).map(k => ({ label: MON[+k.slice(5) - 1], a: B.M[k].revenue, b: B.M[k].exp + B.M[k].dep, line: B.M[k].ni })), ['Sales', 'Costs', 'Profit'])}</div></div>
  <div class="mt"><div class="card"><div class="hd"><h2>Where the money goes</h2><button class="btn ghost" data-go="spend">See all</button></div>${catRows(top, K.rev3, 'sales')}<p class="tiny mute" style="margin:8px 0 0">Monthly average, last 3 months. Tap a category to dig in.</p></div></div>
  <details class="more"><summary>How the health score works</summary><div><table><tr><th>Part</th><th class="n">Points</th><th>Why</th></tr>${H.parts.map(p => `<tr><td><b>${p[0]}</b></td><td class="n">${Math.round(p[1])} / ${p[2]}</td><td style="white-space:normal">${p[3]}</td></tr>`).join('')}</table></div></details>`;
}
function viewPlanB(X) {
  const { sp, B, F, K } = X, a = sp.aff, F2 = +a.amt > 0 ? forecastB(sp, B, affOptsB(a)) : null, V = F2 ? verdictB(sp, K, F2, a) : null, bl = billsB(F, 30);
  const wk = F.weeks, cats = [...new Set(wk.flatMap(w => Object.keys(w.lines)))], tot = c => sum(wk.map(w => w.lines[c] || 0));
  cats.sort((x, y) => Math.abs(tot(y)) - Math.abs(tot(x)));
  const line = c => `<tr class="ind"><td>${esc(c)}</td>${wk.map(w => { const v = w.lines[c] || 0; return `<td class="n ${v < 0 ? 'neg' : ''}">${v ? fmt(v, { paren: 1 }) : '–'}</td>`; }).join('')}<td class="n"><b>${fmt(tot(c), { paren: 1 })}</b></td></tr>`;
  const tab = stab('bpl', 'fc', ['fc', 'lev', 'aff', 'price', 'borrow']);
  const head = `<div class="ph"><div><div class="eyebrow">Plan ahead${tab === 'fc' ? ` · ${F.recurring.length} recurring bills found` : ''}</div><h1>${{ fc: 'The next <em>13 weeks</em>', lev: 'Grow your <em>profit</em>', aff: 'Can I <em>afford</em> it?', price: 'Price it <em>right</em>', borrow: 'Borrow <em>wisely</em>' }[tab]}</h1></div>${tab === 'fc' ? `<span class="pill ${K.fMin < sp.minCash ? 'w' : 'g'}">${K.fMin < sp.minCash ? 'Dips below your minimum' : 'Stays above your minimum'}</span>` : ''}</div>
  ${stabs('bpl', tab, [['fc', 'Cash forecast'], ['lev', 'Levers & goals'], ['aff', 'Can I afford it?'], ['price', 'Pricing'], ['borrow', 'Borrowing']])}`;
  if (tab === 'lev') return head + leversB(X).replace('card mt', 'card') + goalB(X);
  if (tab === 'price') return head + pricingB(X);
  if (tab === 'borrow') return head + borrowB(X);
  if (tab === 'aff') return head + `<div class="grid g2"><div class="card"><div class="hd"><h2>Can I afford it?</h2><span class="pill ai">${I('ai')}Instant answer</span></div>
      ${seg('data-affk', a.kind, [['hire', 'Hire someone'], ['monthly', 'Monthly cost'], ['one', 'One-time buy']])}
      <div class="row" style="margin-top:12px;align-items:flex-end"><label class="field" style="flex:1;min-width:140px">${a.kind === 'hire' ? 'Monthly pay' : a.kind === 'monthly' ? 'Cost per month' : 'Price'}<input type="number" id="aff_amt" value="${a.amt}" min="0" step="100" inputmode="decimal"></label>
      <label class="field">Starting<select id="aff_wk">${[[0, 'This week'], [2, 'In 2 weeks'], [4, 'In a month'], [8, 'In 2 months']].map(([v, n]) => `<option value="${v}" ${+a.wk === v ? 'selected' : ''}>${n}</option>`).join('')}</select></label></div>
      ${V ? `<div class="verdict ${V.cls}"><div><div class="big">${V.big}</div><p class="small" style="margin:6px 0 0">${V.t}</p></div></div>` : '<p class="small sub" style="margin:12px 0 0">Enter an amount to see whether cash stays above your minimum for the next 13 weeks.</p>'}
      ${+a.amt > 0 ? affPayback(X) : ''}</div>
    <div class="card"><div class="hd"><h2>Projected cash${F2 ? ' with it' : ''}</h2></div>${cashChartB(X, F2)}</div></div>`;
  return head + `<div class="grid g21"><div class="card"><div class="hd"><h2>Projected cash</h2><span class="sub small">Dashed = forecast</span></div>${cashChartB(X, null)}</div>
    <div class="card"><h2>What if…</h2><p class="sub small" style="margin:4px 0 8px">Drag to stress-test the forecast.</p>
      <div class="slider"><span class="small">Sales</span><input type="range" min="-50" max="50" step="5" value="${sp.scen.rev}" data-scen="rev" aria-label="Sales change"><b class="num small">${sp.scen.rev > 0 ? '+' : ''}${sp.scen.rev}%</b></div>
      <div class="slider"><span class="small">Costs</span><input type="range" min="-30" max="50" step="5" value="${sp.scen.exp}" data-scen="exp" aria-label="Cost change"><b class="num small">${sp.scen.exp > 0 ? '+' : ''}${sp.scen.exp}%</b></div>
      <div class="slider"><span class="small">Minimum cash</span><input type="range" min="0" max="50000" step="1000" value="${sp.minCash}" data-min="1" aria-label="Minimum cash"><b class="num small">${fmt(sp.minCash, { short: 1 })}</b></div>
      <div class="grid g2" style="margin-top:12px;gap:10px"><div><div class="sub tiny">Cash in 13 weeks</div><div class="num" style="font-size:22px;font-weight:700">${fmt(K.fEnd)}</div>${F.band ? `<div class="sub tiny num">likely ${fmt(K.fEnd - F.band, { short: 1 })} – ${fmt(K.fEnd + F.band, { short: 1 })}</div>` : ''}</div><div><div class="sub tiny">Lowest point</div><div class="num ${K.fMin < sp.minCash ? 'dn' : ''}" style="font-size:22px;font-weight:700">${fmt(K.fMin)}</div></div></div>
      ${F.histW < 8 ? `<p class="small" style="margin:12px 0 0;color:var(--warn)">Only ${F.histW} week${F.histW === 1 ? '' : 's'} of history so far. Treat this as a rough guide until you have 2–3 months.</p>` : `<p class="sub tiny" style="margin:12px 0 0">${F.trendPct == null || Math.abs(F.trendPct) < 0.001 ? 'Sales projected flat (no clear trend).' : `Sales trend built in: ${F.trendPct > 0 ? '+' : ''}${(100 * F.trendPct).toFixed(1)}% a week (half the recent trend, to stay cautious).`} The range is how much your weekly cash normally swings, added up over 13 weeks.</p>`}${(() => { const C = fcCheckB(sp); return C ? `<p class="tiny mute" style="margin:8px 0 0">Tested on your own history: from ${C.n} past dates, the 13-week result was off by a median ${pct(C.med, 1)} of sales, and the real outcome landed inside the range ${C.inBand} of ${C.n} times.</p>` : ''; })()}
      ${sp.scen.rev || sp.scen.exp ? '<button class="btn" data-act="reset" style="margin-top:12px">Reset</button>' : ''}</div></div>
  <div class="grid g2 mt"><div class="card"><div class="hd"><h2>Where the cash goes, 13 weeks</h2></div>${fcMix(X)}</div>
    <div class="card"><div class="hd"><h2>Bills in the next 30 days</h2><b class="num">${fmt(-sum(bl.map(b => b.amt)))}</b></div><div>${bl.length ? bl.slice(0, 7).map(b => `<div class="bill"><div class="dd"><b>${+b.date.slice(8)}</b><span>${MON[+b.date.slice(5, 7) - 1]}</span></div><div style="flex:1;min-width:0"><b style="font-size:14px">${esc(b.name)}</b><div class="sub tiny">${esc(b.cat)}</div></div><b class="num">${fmt(-b.amt)}</b></div>`).join('') : '<p class="sub small">No recurring bills found yet.</p>'}</div></div></div>
  <details class="more"><summary>Week by week</summary><div><div class="row" style="justify-content:flex-end;margin-bottom:8px"><button class="btn" data-act="csvfc">${I('down')}Export CSV</button></div><div class="scroll"><table class="st">
    <tr><th>Week of</th>${wk.map(w => `<th class="n">${dLabel(w.ws)}</th>`).join('')}<th class="n">13 wk</th></tr>
    <tr><td><b>Starting cash</b></td>${wk.map((w, i) => `<td class="n">${fmt(i ? wk[i - 1].cash : F.start, { paren: 1 })}</td>`).join('')}<td></td></tr>
    <tr class="sec"><td colspan="15">Cash in</td></tr>${cats.filter(c => tot(c) > 0).map(line).join('')}<tr class="sec"><td colspan="15">Cash out</td></tr>${cats.filter(c => tot(c) <= 0).map(line).join('')}
    <tr class="tot"><td>Net cash flow</td>${wk.map(w => `<td class="n ${w.net < 0 ? 'neg' : ''}">${fmt(w.net, { paren: 1 })}</td>`).join('')}<td class="n"><b>${fmt(sum(wk.map(w => w.net)), { paren: 1 })}</b></td></tr>
    <tr class="gt"><td>Ending cash</td>${wk.map(w => `<td class="n ${w.cash < sp.minCash ? 'neg' : ''}">${fmt(w.cash, { paren: 1 })}</td>`).join('')}<td></td></tr></table></div>
    <p class="sub tiny" style="margin:10px 0 0">Recurring bills (same payee in 3 of the last 4 months, or 2 of 3 for a newer business) land on their usual day or days. Everything else uses its weekly average over the last 12 weeks; sales, supplier costs and card fees follow the recent sales trend, damped by half and capped. One-off equipment, loans, owner money and estimated taxes are left out.</p></div></details>`;
}
function viewReportsB(X) {
  const { sp, B, K } = X, r = sp.rep, title = { sum: 'Monthly <em>report</em>', is: 'Profit &amp; <em>loss</em>', cf: 'Cash <em>flow</em>', bs: 'Balance <em>sheet</em>', ratio: 'Key <em>ratios</em>' }[r];
  let body;
  if (r === 'sum') body = reportB(X);
  else if (r === 'ratio') body = `<div class="grid g3">${ratiosB(B, K).map(x => `<div class="card"><div class="row" style="justify-content:space-between"><span class="small sub" style="font-weight:600">${x.n}</span>${x.ok ? `<span class="pill ${x.ok}">${x.ok === 'g' ? 'Healthy' : x.ok === 'w' ? 'Watch' : 'Concern'}</span>` : ''}</div><div class="num" style="font-size:28px;font-weight:700;letter-spacing:-.02em;margin:6px 0 2px">${x.v}</div>${x.sr ? spark(x.sr, 'var(--acc)', 'width:100%;height:36px;display:block;margin:6px 0') : ''}<p class="small" style="margin:6px 0 0">${x.d}</p><p class="tiny mute" style="margin:6px 0 0">${x.b}</p></div>`).join('')}</div><p class="disc">Ratios use the last 3 months. Benchmarks are general rules of thumb; they vary by industry. <button class="srcl" data-act="sources">Sources &amp; assumptions</button></p>`;
  else body = `<div class="card"><div class="scroll"><table class="st"><tr><th></th>${B.months.map(k => `<th class="n">${mLabel(k)}</th>`).join('')}<th class="n">${r === 'bs' ? '' : 'Total'}</th></tr>${stmtRows(sp, B, r)}</table></div></div>
    <details class="more"><summary>How these statements are built</summary><div><p class="sub small" style="margin:0">Every bank transaction maps to an account. Sales and costs flow to the profit &amp; loss. Equipment is depreciated over 5 years, so a big purchase doesn't wipe out one month's profit. Loans and owner money go to the balance sheet and financing cash flow. Net income + depreciation − equipment ± financing = change in cash, which is why the three statements tie out every month.</p></div></details>`;
  return `<div class="ph noprint"><div><div class="eyebrow">${esc(shortName(sp) || 'Your business')} · cash basis</div><h1>${title}</h1></div><div class="row">${r === 'sum' ? `<button class="btn p" data-act="print">${I('print')}Save as PDF</button>` : ['is', 'cf', 'bs'].includes(r) ? `<span class="pill ${lastM(B)[0].check ? 'g' : 'w'}">${lastM(B)[0].check ? '✓ Books balance' : 'Check opening balance'}</span><button class="btn" data-act="csvstmt">${I('down')}CSV</button>` : ''}</div></div>
  <div class="noprint" style="margin-bottom:16px">${seg('data-rep', r, [['sum', 'Summary'], ['is', 'Profit & loss'], ['cf', 'Cash flow'], ['bs', 'Balance sheet'], ['ratio', 'Ratios']])}</div>${body}`;
}
function reportB(X) {
  const { sp, B, K } = X, k = K.k, m = K.cur, pk = K.pk, p = K.prev, ins = insightsB(sp, B, K);
  const ch = (a, b) => b ? (a - b) / Math.abs(b || 1) : null, row = (l, a, b, cls) => { const c = ch(a, b); return `<tr class="${cls || ''}"><td>${l}</td><td class="n">${fmt(a, { paren: 1 })}</td><td class="n">${b == null ? '—' : fmt(b, { paren: 1 })}</td><td class="n ${c == null ? '' : c >= 0 ? 'up' : 'dn'}">${c == null ? '—' : (c >= 0 ? '+' : '') + pct(c)}</td></tr>`; };
  const hd = `<tr><th></th><th class="n">${mLabel(k)}</th><th class="n">${pk ? mLabel(pk) : ''}</th><th class="n">Change</th></tr>`;
  return `<div class="report"><div class="row" style="justify-content:space-between;align-items:flex-start"><div><div class="sub small" style="text-transform:uppercase;letter-spacing:.12em;font-weight:600">Financial snapshot</div><h1 class="serif" style="font-size:40px;margin:6px 0 0;line-height:1.05">${esc(shortName(sp) || 'Your business')}</h1><div class="sub">${mName(k)} ${k.slice(0, 4)}</div></div><div class="brand" style="font-size:14px;padding:0">${LOGO}Ledgerline</div></div>
    <div class="grid g4" style="margin:26px 0">${[['Revenue', fmt(m.revenue)], ['Net income', fmt(m.ni)], ['Cash at month end', fmt(m.cash)], ['13-week low', fmt(K.fMin)]].map(([l, v]) => `<div class="rk"><div class="l">${l}</div><div class="v num">${v}</div></div>`).join('')}</div>
    <h2 style="margin-bottom:6px;font-size:15px">Profit &amp; loss</h2><table>${hd}${row('Revenue', m.revenue, p && p.revenue)}${row('Cost of goods sold', -m.cogsP, p && -p.cogsP)}${row('Gross profit', m.gp, p && p.gp, 'tot')}${row('Operating expenses', -m.opexP, p && -p.opexP)}${row('EBITDA', m.ebitda, p && p.ebitda, 'tot')}${row('Depreciation, interest & tax', -(m.dep + m.interest + m.taxP), p && -(p.dep + p.interest + p.taxP))}${row('Net income', m.ni, p && p.ni, 'gt')}</table>
    <h2 style="margin:26px 0 6px;font-size:15px">Cash</h2><table>${hd}${row('Cash from operations', m.cfo, p && p.cfo)}${row('Cash from investing', m.cfi, p && p.cfi)}${row('Cash from financing', m.cff, p && p.cff)}${row('Net change in cash', m.ncf, p && p.ncf, 'tot')}${row('Ending cash', m.cash, p && p.cash, 'gt')}</table>
    <h2 style="margin:26px 0 8px;font-size:15px">Highlights</h2>${insList(ins.slice(0, 5))}
    <p class="sub tiny" style="margin-top:20px">Prepared from bank transactions on a cash basis. Equipment depreciated straight-line over 5 years. Unaudited; for management use.</p></div>`;
}
