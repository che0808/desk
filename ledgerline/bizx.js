/* Ledgerline business analysis: industry benchmarks, business Checkup, profit bridge, break-even, sales patterns,
   vendor price creep, unusual charges, taxes, owner pay, borrowing power and business value. */

/* Typical cost ranges as a share of sales for small businesses. Rules of thumb drawn from common industry guidance
   (restaurant prime-cost targets, retail gross-margin norms, agency/trade benchmarks); real numbers vary by location and model. */
const IND = {
  cafe: { n: 'Café / restaurant', nm: [0.05, 0.15], mult: [1.8, 2.8], b: { 'Cost of goods sold': [0.25, 0.35], Payroll: [0.25, 0.35], Rent: [0.05, 0.10], Marketing: [0.01, 0.04], 'Merchant fees': [0.02, 0.03], Utilities: [0.02, 0.05], Software: [0, 0.01] }, prime: 0.65 },
  retail: { n: 'Retail shop', nm: [0.03, 0.10], mult: [1.8, 2.6], b: { 'Cost of goods sold': [0.45, 0.60], Payroll: [0.10, 0.20], Rent: [0.05, 0.12], Marketing: [0.02, 0.05], 'Merchant fees': [0.02, 0.03], Utilities: [0.01, 0.03], Software: [0, 0.01] } },
  services: { n: 'Services / agency', nm: [0.10, 0.25], mult: [2, 3.2], b: { 'Cost of goods sold': [0, 0.30], Payroll: [0.30, 0.50], Rent: [0, 0.08], Marketing: [0.03, 0.08], Software: [0.01, 0.04], 'Professional fees': [0, 0.03] } },
  trades: { n: 'Trades / contractor', nm: [0.06, 0.15], mult: [2, 3], b: { 'Cost of goods sold': [0.35, 0.55], Payroll: [0.20, 0.32], Rent: [0, 0.05], Marketing: [0.02, 0.05], 'Vehicle & fuel': [0.02, 0.06], Insurance: [0.01, 0.04] } },
  ecom: { n: 'E-commerce', nm: [0.05, 0.15], mult: [2.5, 3.5], b: { 'Cost of goods sold': [0.30, 0.50], Marketing: [0.10, 0.25], Payroll: [0, 0.20], 'Merchant fees': [0.025, 0.035], Software: [0.01, 0.04], Rent: [0, 0.03] } },
  salon: { n: 'Salon / beauty', nm: [0.08, 0.15], mult: [1.5, 2.5], b: { 'Cost of goods sold': [0.08, 0.15], Payroll: [0.40, 0.55], Rent: [0.08, 0.15], Marketing: [0.02, 0.05], Supplies: [0.02, 0.06] } },
  solo: { n: 'Freelancer / solo', nm: [0.30, 0.60], mult: [0.5, 1.5], b: { 'Cost of goods sold': [0, 0.10], Software: [0.01, 0.05], Marketing: [0.01, 0.08], Rent: [0, 0.05] } },
  general: { n: 'Other small business', nm: [0.08, 0.15], mult: [2, 3], b: { 'Cost of goods sold': [0.20, 0.50], Payroll: [0.20, 0.35], Rent: [0.04, 0.10], Marketing: [0.02, 0.08], 'Merchant fees': [0.02, 0.03] } }
};
const DOW = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'], DOWF = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
const indOf = sp => IND[sp.ind] || IND.general;
const typeB = c => CATS_B[c] || 'unc';

/* ---------- profit bridge: why profit changed between two months ---------- */
function bridgeB(sp, B, k, pk) {
  const m = B.M[k], p = B.M[pk]; if (!m || !p) return null;
  const gmN = m.revenue ? m.gp / m.revenue : 0, gmP = p.revenue ? p.gp / p.revenue : 0, D = [];
  D.push({ l: 'Sales', v: (m.revenue - p.revenue) * gmP, why: `Sales ${m.revenue >= p.revenue ? 'rose' : 'fell'} ${fmt(Math.abs(m.revenue - p.revenue))} (${pct(Math.abs(m.revenue / (p.revenue || 1) - 1), 1)}). At your ${Math.round(gmP * 100)}¢ gross margin per $1, that moved profit by this much.` });
  D.push({ l: 'Gross margin', v: (gmN - gmP) * m.revenue, why: `You kept ${Math.round(gmN * 100)}¢ per $1 of sales after direct costs, vs ${Math.round(gmP * 100)}¢ the month before.` });
  const cats = new Set(Object.keys(m.cats).concat(Object.keys(p.cats)).filter(c => ['opex', 'unc'].includes(typeB(c))));
  const cnt = (mk, c) => sp.txns.filter(t => t.cat === c && mKey(t.date) === mk && t.amt < 0).length;
  for (const c of cats) { const cn = -(Math.min(0, m.cats[c] || 0)), cp = -(Math.min(0, p.cats[c] || 0)); if (Math.abs(cn - cp) < 1) continue;
    const nN = cnt(k, c), nP = cnt(pk, c);
    D.push({ l: c, v: -(cn - cp), why: `${fmt(cn)} vs ${fmt(cp)}${c === 'Payroll' && nN !== nP ? `. ${mName(k)} had ${nN} payroll runs vs ${nP}, which explains most of it` : nN !== nP && nN + nP <= 6 ? ` (${nN} charge${nN === 1 ? '' : 's'} vs ${nP})` : ''}.` }); }
  if (Math.abs(m.interest - p.interest) >= 1) D.push({ l: 'Interest', v: -(m.interest - p.interest), why: `${fmt(m.interest)} vs ${fmt(p.interest)}.` });
  if (Math.abs(m.dep - p.dep) >= 1) D.push({ l: 'Depreciation', v: -(m.dep - p.dep), why: 'Equipment cost spread over its useful life.' });
  if (Math.abs(m.taxP - p.taxP) >= 1) D.push({ l: 'Income tax paid', v: -(m.taxP - p.taxP), why: `${fmt(m.taxP)} vs ${fmt(p.taxP)}. Estimated tax payments land in the month you pay them.` });
  D.sort((a, b) => Math.abs(b.v) - Math.abs(a.v));
  const big = D.filter(d => Math.abs(d.v) >= Math.max(50, Math.abs(m.ni - p.ni) * 0.04)).slice(0, 7), rest = sum(D.filter(d => !big.includes(d)).map(d => d.v));
  if (Math.abs(rest) >= 1) big.push({ l: 'Everything else', v: rest, why: 'Smaller changes across other categories.' });
  return { k, pk, from: p.ni, to: m.ni, d: m.ni - p.ni, D: big };
}
function bridgeView(Br, compact, noun = 'Profit') {
  if (!Br) return '';
  const mx = Math.max(1, ...Br.D.map(d => Math.abs(d.v)));
  const sig = d => d.l !== 'Everything else' && Math.abs(d.v) >= Math.max(50, Math.abs(Br.d) * 0.08), up = Br.D.filter(d => d.v > 0 && sig(d)).sort((a, b) => b.v - a.v)[0], dn = Br.D.filter(d => d.v < 0 && sig(d)).sort((a, b) => a.v - b.v)[0];
  const story = `${noun} went from <b>${fmt(Br.from)}</b> in ${mName(Br.pk)} to <b>${fmt(Br.to)}</b> in ${mName(Br.k)}, <b class="${Br.d >= 0 ? 'up' : 'dn'}">${Br.d >= 0 ? 'up' : 'down'} ${fmt(Math.abs(Br.d))}</b>. ${dn ? `The biggest drag was <b>${esc(dn.l.toLowerCase())}</b> (${fmt(dn.v)})` : ''}${dn && up ? '; ' : ''}${up ? `the biggest help was <b>${esc(up.l.toLowerCase())}</b> (+${fmt(up.v)})` : ''}.`;
  return `<p class="small" style="margin:0 0 12px">${story}</p><div class="bridge">${Br.D.map(d => `<div class="br ${d.v >= 0 ? 'pos' : 'neg'}"><span class="bl">${esc(d.l)}</span><span class="bt"><i style="${d.v >= 0 ? 'left:50%' : 'right:50%'};width:${(50 * Math.abs(d.v) / mx).toFixed(1)}%"></i></span><b class="num ${d.v >= 0 ? 'up' : 'dn'}">${d.v >= 0 ? '+' : '−'}${fmt(Math.abs(d.v))}</b>${compact ? '' : `<em>${d.why}</em>`}</div>`).join('')}</div>`;
}

/* ---------- sales patterns ---------- */
function salesPatterns(sp, B) {
  const rev = sp.txns.filter(t => typeB(t.cat) === 'rev' && t.amt > 0); if (!rev.length) return null;
  const end = rev[rev.length - 1].date, from = addDays(end, -90), R = rev.filter(t => t.date > from), byD = Array(7).fill(0), occ = Array(7).fill(0);
  for (let d = addDays(from, 1); d <= end; d = addDays(d, 1)) occ[new Date(d + 'T12:00:00Z').getUTCDay()]++;
  for (const t of R) byD[new Date(t.date + 'T12:00:00Z').getUTCDay()] += t.amt;
  const per = byD.map((v, i) => occ[i] ? v / occ[i] : 0), open = per.map((v, i) => [i, v]).filter(x => x[1] > 0), closed = per.map((v, i) => [i, v]).filter(x => x[1] === 0).map(x => x[0]);
  const best = open.slice().sort((a, b) => b[1] - a[1])[0], worst = open.slice().sort((a, b) => a[1] - b[1])[0], openAvg = avg(open.map(x => x[1]));
  const ms = B.months, rv = ms.map(k => B.M[k].revenue), n = rv.length, xm = (n - 1) / 2, ym = avg(rv);
  const slope = n >= 3 ? sum(rv.map((y, i) => (i - xm) * (y - ym))) / sum(rv.map((_, i) => (i - xm) ** 2)) : 0;
  const cv = n >= 3 ? Math.sqrt(avg(rv.map(y => (y - ym) ** 2))) / (ym || 1) : null;
  const daysOpen = avg(ms.slice(-3).map(k => new Set(rev.filter(t => mKey(t.date) === k).map(t => t.date)).size));
  return { per, closed, best, worst, openAvg, slope, growthMo: ym ? slope / ym : 0, cv, next3: [1, 2, 3].map(i => Math.max(0, ym + slope * (n - 1 + i - xm))), daysOpen };
}
function dowChart(SPt) {
  const mx = Math.max(1, ...SPt.per), order = [1, 2, 3, 4, 5, 6, 0];
  return `<div class="dow">${order.map(i => `<div class="${SPt.best && i === SPt.best[0] ? 'best' : ''} ${SPt.per[i] === 0 ? 'off' : ''}"><b class="num">${SPt.per[i] ? fmt(SPt.per[i], { short: 1 }) : 'closed'}</b><i style="height:${(100 * SPt.per[i] / mx).toFixed(1)}%"></i><span>${DOW[i]}</span></div>`).join('')}</div>`;
}

/* ---------- vendors: price creep and unusual charges ---------- */
function vendorScan(sp, B) {
  const ms = B.months.slice(-6); if (ms.length < 4) return { creep: [], odd: [] };
  const by = {};
  for (const t of sp.txns) { if (t.amt >= 0 || !ms.includes(mKey(t.date)) || !['opex', 'cogs'].includes(typeB(t.cat)) || ['Payroll', 'Rent', 'Interest expense'].includes(t.cat)) continue; const k = merchantKey(t.desc); (by[k] = by[k] || { name: pretty(t.desc), cat: t.cat, m: {}, tx: [] }); by[k].m[mKey(t.date)] = (by[k].m[mKey(t.date)] || 0) - t.amt; by[k].tx.push(t); }
  const creep = [];
  for (const v of Object.values(by)) { const present = ms.filter(k => v.m[k]); if (present.length < 4) continue;
    const a = present.slice(0, 2), b = present.slice(-2), share = typeB(v.cat) === 'cogs', val = k => share ? v.m[k] / (B.M[k].revenue || 1) : v.m[k];
    const A = avg(a.map(val)), Bv = avg(b.map(val)); if (!A) continue; const ch = Bv / A - 1, perMo = share ? (Bv - A) * avg(b.map(k => B.M[k].revenue)) : Bv - A;
    if (ch >= 0.06 && perMo >= 40) creep.push({ name: v.name, cat: v.cat, ch, perMo, share, from: A, to: Bv, a: a[0], b: b[b.length - 1] }); }
  creep.sort((x, y) => y.perMo - x.perMo);
  const last = B.months[B.months.length - 1], odd = [];
  for (const t of sp.txns) { if (t.amt >= 0 || mKey(t.date) !== last || ['loanout', 'draw', 'xfer', 'tax'].includes(typeB(t.cat)) || -t.amt < 250) continue;
    const mk = merchantKey(t.desc), hist = sp.txns.filter(x => x.amt < 0 && ms.includes(mKey(x.date)) && mKey(x.date) !== last && merchantKey(x.desc) === mk).map(x => -x.amt);
    const med = hist.length ? hist.slice().sort((a, b) => a - b)[Math.floor(hist.length / 2)] : null;
    if (typeB(t.cat) === 'capex') odd.push({ t, why: 'Equipment purchase. Spread over about 5 years in your profit, but the cash left at once.' });
    else if (!hist.length) odd.push({ t, why: `First charge from this payee in ${ms.length} months.` });
    else if (med && -t.amt > 1.8 * med) odd.push({ t, why: `${(-t.amt / med).toFixed(1)}× the usual ${fmt(med)}.` }); }
  return { creep: creep.slice(0, 5), odd: odd.sort((a, b) => a.t.amt - b.t.amt).slice(0, 5) };
}

/* ---------- the business checkup ---------- */
const nextTaxDue = () => { const now = new Date(), y = now.getFullYear(), ds = [[y, 0, 15], [y, 3, 15], [y, 5, 15], [y, 8, 15], [y + 1, 0, 15]].map(([a, b, c]) => new Date(a, b, c)); return ds.find(d => d > now); };
const loanAmt = (pmt, apr, n) => { const r = apr / 1200; return pmt > 0 ? pmt * (1 - Math.pow(1 + r, -n)) / r : 0; };
function checkupB(X) {
  const { sp, B, K, F } = X, ind = indOf(sp), L3 = lastM(B, 3), rev = K.rev3 || 1, out = [], acts = [];
  const sec = (id, title, icon, status, summary, rows, finds, go) => out.push({ id, title, icon, status, summary, rows, finds: finds.filter(Boolean), go });
  const act = (impact, title, how, go) => acts.push({ impact, title, how, go });
  const cat = {}; for (const m of L3) for (const [c, v] of Object.entries(m.cats)) if (v < 0) cat[c] = (cat[c] || 0) - v / L3.length;
  const share = c => (cat[c] || 0) / rev;
  /* 1. profitability */
  const nm = K.nm, nmT = ind.nm, gm = K.gm, nmTrend = B.months.length >= 4 ? avg(lastM(B, 2).map(m => m.ni / (m.revenue || 1))) - avg(B.months.slice(-4, -2).map(k => B.M[k].ni / (B.M[k].revenue || 1))) : null;
  sec('profit', 'Profitability', 'grow', nm >= nmT[0] ? 'g' : nm >= 0 ? 'w' : 'r', `You keep <b>${Math.round(nm * 100)}¢</b> of every $1 of sales as profit. Typical for a ${ind.n.toLowerCase()}: ${pct(nmT[0])}–${pct(nmT[1])}.`,
    [['Net margin (3 mo)', pct(nm, 1), nm >= nmT[0] ? 'up' : 'dn', `typical ${pct(nmT[0])}–${pct(nmT[1])}`], ['Gross margin', pct(gm, 1), '', 'after direct costs'], ['EBITDA margin', pct(avg(L3.map(m => m.ebitda)) / rev, 1), '', 'before interest, tax, depreciation'], ['Profit per month', fmt(K.ni3), K.ni3 >= 0 ? 'up' : 'dn', '3-month average']],
    [nmTrend != null ? `Margin is ${nmTrend >= 0 ? 'improving' : 'slipping'}: ${nmTrend >= 0 ? '+' : ''}${(nmTrend * 100).toFixed(1)} points over the last 2 months vs the 2 before.` : null,
     ind.prime ? `Prime cost (food + labor) is <b>${pct(share('Cost of goods sold') + share('Payroll'))}</b> of sales. Operators aim for ${pct(ind.prime)} or less.` : null], 'reports');
  /* 2. cost structure vs industry */
  const over = [], rows2 = [];
  for (const [c, [lo, hi]] of Object.entries(ind.b)) { const s = share(c); if (!cat[c] && !lo) continue; rows2.push([c, pct(s, 1), s > hi + 0.005 ? 'dn' : 'up', `typical ${pct(lo)}–${pct(hi)}`]);
    if (s > hi + 0.005) over.push({ c, s, hi, save: (s - hi) * rev * 12 }); }
  over.sort((a, b) => b.save - a.save);
  sec('costs', 'Costs vs. similar businesses', 'pie', !over.length ? 'g' : over[0].save > rev * 0.24 ? 'r' : 'w', over.length ? `${over.length} cost${over.length > 1 ? 's run' : ' runs'} above the typical range for a ${ind.n.toLowerCase()}.` : `Every major cost sits inside the typical range for a ${ind.n.toLowerCase()}.`, rows2,
    over.map(o => `<b>${esc(o.c)}</b> is ${pct(o.s, 1)} of sales vs a typical top of ${pct(o.hi)}. Getting to ${pct(o.hi)} is worth about <b>${fmt(o.save)}/yr</b>.`), 'spend');
  over.forEach(o => act(o.save, `Bring ${o.c.toLowerCase()} down to ${pct(o.hi)} of sales`, o.c === 'Cost of goods sold' ? 'Re-quote your top two suppliers, trim waste and portion sizes, and reprice the items with the thinnest margin.' : o.c === 'Payroll' ? 'Match staffing to your busiest hours (see the weekday chart) and cross-train so slow shifts need fewer people.' : o.c === 'Rent' ? "Rent is hard to cut mid-lease. The lever is sales per square foot: more hours, more products, or subletting unused space. Note it for renewal." : o.c === 'Marketing' ? 'Keep only channels you can tie to sales. Pause the rest for a month and watch whether sales move.' : o.c === 'Merchant fees' ? 'Ask your processor for interchange-plus pricing or quote a competitor. Small businesses commonly get 0.2–0.5 points off.' : 'Review every charge in this category and cancel or renegotiate the largest.', 'spend'));
  /* 3. break-even */
  const fixed = avg(L3.map(m => m.opexP + m.interest)), be = gm > 0 ? fixed / gm : null, SPt = salesPatterns(sp, B), dOpen = SPt ? SPt.daysOpen : 26, safety = be ? 1 - be / rev : null, beDay = be ? Math.min(31, Math.ceil(30 * be / rev)) : null;
  sec('be', 'Break-even', 'target', safety == null ? 'r' : safety >= 0.15 ? 'g' : safety >= 0.05 ? 'w' : 'r', be ? `You need <b>${fmt(be)}</b> in sales a month to cover every cost. ${safety >= 0 ? `Each month, roughly the <b>first ${beDay} days pay the bills</b> and the rest is profit.` : 'You are currently below it.'}` : 'Gross margin is zero or negative, so no sales level covers your fixed costs.',
    [['Fixed costs / month', fmt(fixed), '', 'operating costs + interest'], ['Break-even sales / month', be ? fmt(be) : '—'], ['Per day open', be ? fmt(be / (dOpen || 26)) : '—', '', `${Math.round(dOpen)} days open a month`], ['Safety margin', safety == null ? '—' : pct(safety), safety >= 0.15 ? 'up' : 'dn', 'how far sales can fall before a loss']],
    [safety != null && safety < 0.15 ? `A ${pct(Math.max(0, safety))} cushion is thin. A slow month could tip you into a loss; lowering fixed costs moves break-even fastest.` : null,
     be ? `Every $1,000 of fixed cost you cut lowers break-even by about ${fmt(1000 / gm)} of sales.` : null], 'plan');
  /* 4. pricing lever */
  const p = 0.03, gain = rev * p * 12, maxLoss = p / (gm + p);
  if (gm > 0) act(gain, 'Test a 3% price increase', `Adds about ${fmt(rev * p)}/mo if customers stay. You could lose up to ${pct(maxLoss, 1)} of sales volume before it stops paying off. Start with your best sellers.`, 'plan');
  /* 5. cash */
  const months = K.buf, idle = Math.max(0, K.cash - 3 * K.exp3), idleGain = idle * 0.035;
  sec('cash', 'Cash & runway', 'wallet', K.fMin < sp.minCash ? 'r' : months >= 2 ? 'g' : 'w', `${fmt(K.cash)} in the bank covers <b>${months.toFixed(1)} months</b> of costs. ${K.ncf3 >= 0 ? `Cash is building about ${fmt(K.ncf3)} a month.` : `Cash is falling ${fmt(K.burn)} a month (${K.runway.toFixed(1)} months of runway).`}`,
    [['Cash today', fmt(K.cash)], ['Months of costs covered', months.toFixed(1), months >= 2 ? 'up' : 'dn', 'aim for 2–3'], ['13-week low', fmt(K.fMin), K.fMin < sp.minCash ? 'dn' : 'up', `week of ${dLabel(K.fMinW.ws)}`], ['Monthly cash trend', (K.ncf3 >= 0 ? '+' : '') + fmt(K.ncf3), K.ncf3 >= 0 ? 'up' : 'dn', 'after draws and loan payments']],
    [K.fMin < sp.minCash ? `The forecast dips below your ${fmt(sp.minCash)} minimum. Move a big purchase or draw, or line up a credit line before you need it.` : null,
     idle > 5000 ? `About ${fmt(idle)} sits beyond a 3-month cushion. A business high-yield savings or Treasury-bill account (around 3–4% recently) would earn about <b>${fmt(idleGain)}/yr</b>.` : null], 'plan');
  if (idle > 5000) act(idleGain, 'Put idle cash to work', `Keep 3 months of costs in checking and move about ${fmt(idle)} to business high-yield savings or T-bills.`, 'plan');
  /* 6. sales quality */
  if (SPt) { const wkend = (SPt.per[0] + SPt.per[6]) / 2, wkday = avg([1, 2, 3, 4, 5].map(i => SPt.per[i]).filter(v => v > 0));
    sec('sales', 'Sales patterns', 'grow', K.revGrowth == null ? 'g' : K.revGrowth >= 0 ? 'g' : K.revGrowth > -0.05 ? 'w' : 'r', `${K.revGrowth == null ? 'Sales trend needs 6 months to measure.' : `Sales are <b>${K.revGrowth >= 0 ? 'up' : 'down'} ${pct(Math.abs(K.revGrowth))}</b> vs the prior 3 months.`} ${SPt.best ? `${DOWF[SPt.best[0]]} is your best day (${fmt(SPt.best[1])}).` : ''}`,
      [['Trend', `${SPt.growthMo >= 0 ? '+' : ''}${pct(SPt.growthMo, 1)}/mo`, SPt.growthMo >= 0 ? 'up' : 'dn', 'fitted across all months'], ['Next 3 months (trend)', fmt(sum(SPt.next3)), '', 'if the trend holds'], ['Month-to-month swings', SPt.cv == null ? '—' : pct(SPt.cv), SPt.cv > 0.15 ? 'dn' : 'up', 'under 10% is steady'], ['Weekend vs weekday', wkday ? (wkend / wkday).toFixed(2) + '×' : '—', '', 'average sales per day']],
      [SPt.closed.length ? `No deposits on ${SPt.closed.map(i => DOWF[i]).join(' or ')}. If you opened ${SPt.closed.length > 1 ? 'one of those days' : 'that day'} and it sold like your slowest open day (${fmt(SPt.worst[1])}), that's about ${fmt(SPt.worst[1] * 4.3)} more sales a month, or ${fmt(SPt.worst[1] * 4.3 * gm)} gross profit before the extra staff and utilities.` : null,
       SPt.best && SPt.worst && SPt.best[1] > 1.4 * SPt.worst[1] ? `${DOWF[SPt.best[0]]} sells ${(SPt.best[1] / SPt.worst[1]).toFixed(1)}× ${DOWF[SPt.worst[0]]}. Schedule staff to match, and use ${DOWF[SPt.worst[0]]} for a promotion, events or prep.` : null,
       'Card deposits usually land a business day after the sale, so each bar may be a day late.'], null); }
  /* 7. taxes */
  const ebtYr = avg(L3.map(m => m.ebt)) * 12, rate = (sp.taxRate || 25) / 100, owed = Math.max(0, ebtYr * rate), mCount = B.months.length, paid = -sum(B.months.map(k => B.M[k].tax)), expected = owed * mCount / 12, short = expected - paid, due = nextTaxDue();
  sec('tax', 'Taxes', 'doc', short > owed * 0.15 ? 'r' : short > 0 ? 'w' : 'g', ebtYr > 0 ? `On about ${fmt(ebtYr)} a year of profit, set aside roughly <b>${fmt(owed / 12)} a month</b> (${Math.round(rate * 100)}%). ${short > 0 ? `You're about <b>${fmt(short)}</b> behind on that pace.` : 'Payments are on pace.'}` : 'No taxable profit at the current pace.',
    [['Estimated yearly tax', fmt(owed), '', `${Math.round(rate * 100)}% of ${fmt(ebtYr)} profit`], [`Paid in ${mCount} months`, fmt(paid)], ['Expected by now', fmt(expected)], ['Next quarterly due', due.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' }), '', `about ${fmt(owed / 4)}`]],
    [short > 0 ? `Move ${fmt(owed / 12)} a month into a separate "tax" savings account so April isn't a surprise. Underpaying estimates can add IRS penalties.` : null,
     'Owners of LLCs and sole proprietorships pay self-employment tax (15.3% on about 92% of profit) on top of income tax, which is why 25–30% is the common set-aside. An S-corp election can lower that once profit is steady; ask a CPA.'], null);
  if (short > 500) act(null, `Catch up on estimated taxes (${fmt(short)} behind)`, `Set aside ${fmt(owed / 12)} a month and pay about ${fmt(owed / 4)} by ${due.toLocaleDateString('en-US', { month: 'short', day: 'numeric' })}.`, null);
  /* 8. owner pay */
  const draw = -avg(L3.map(m => m.draw)), before = avg(L3.map(m => m.ncf - m.draw)), taxGap = Math.max(0, owed / 12 - paid / Math.max(1, mCount)), safe = Math.max(0, before - taxGap);
  sec('owner', 'Owner pay', 'user', draw <= safe ? 'g' : draw <= before ? 'w' : 'r', `You take <b>${fmt(draw)}/mo</b>. The business throws off about ${fmt(before)}/mo before your pay; after setting aside taxes, a sustainable draw is about <b>${fmt(safe)}/mo</b>.`,
    [['Your draw', fmt(draw) + '/mo'], ['Cash before your pay', fmt(before) + '/mo', before >= 0 ? 'up' : 'dn', 'after costs, equipment and loan payments'], ['Monthly tax set-aside', fmt(taxGap), '', 'not yet being paid'], ['Sustainable draw', fmt(safe) + '/mo', draw <= safe ? 'up' : 'dn']],
    [draw > safe ? `You're taking about ${fmt(draw - safe)} a month more than the business can support once taxes are set aside. Either trim the draw or fund the tax account first.` : `There's about ${fmt(safe - draw)} a month of room. Raise your pay only after the cash cushion and tax account are full.`], null);
  /* 9. debt & borrowing */
  const svc = -avg(L3.map(m => m.loanout + m.int)), ebitda = avg(L3.map(m => m.ebitda)), dscr = svc > 0 ? ebitda / svc : null, room = Math.max(0, ebitda / 1.25 - svc), cap = loanAmt(room, 11, 60), bal = lastM(B)[0].loans;
  sec('debt', 'Debt & borrowing power', 'loan', dscr == null ? 'g' : dscr >= 1.5 ? 'g' : dscr >= 1.25 ? 'w' : 'r', `${dscr != null ? `Profit covers your loan payments <b>${dscr.toFixed(1)}×</b> (lenders want 1.25× or more).` : 'No loan payments.'} On cash flow alone, you could support roughly <b>${fmt(cap, { short: 1 })}</b> of new borrowing (lenders also weigh credit, collateral and time in business).`,
    [['Loan balance', fmt(bal)], ['Debt payments / month', fmt(svc)], ['Coverage (DSCR)', dscr ? dscr.toFixed(2) + '×' : '—', dscr == null || dscr >= 1.25 ? 'up' : 'dn', 'EBITDA ÷ loan payments'], ['Estimated capacity', fmt(cap), '', 'at ~11% over 5 years']],
    ['Lenders usually want 2 years of tax returns, recent bank statements, and coverage of at least 1.25×. A line of credit opened while things are good is cheaper insurance than a loan taken in a pinch.'], 'reports');
  /* 10. vendors */
  const V = vendorScan(sp, B);
  if (V.creep.length || V.odd.length) { sec('vendors', 'Vendors & unusual charges', 'alert', V.creep.length ? 'w' : 'g', V.creep.length ? `${V.creep.length} vendor${V.creep.length > 1 ? 's are' : ' is'} costing more than a few months ago.` : 'No vendor price creep found.',
      V.creep.map(v => [v.name, `+${pct(v.ch)}`, 'dn', `${v.share ? 'as a share of sales' : 'per month'} · ≈${fmt(v.perMo)}/mo more`]).concat(V.odd.slice(0, 3).map(o => [pretty(o.t.desc), fmt(-o.t.amt), '', `${dLabel(o.t.date)} · unusual`])),
      V.odd.map(o => `<b>${esc(pretty(o.t.desc))}</b> ${fmt(-o.t.amt)} on ${dLabel(o.t.date)}: ${o.why}`), 'spend');
    V.creep.forEach(v => act(v.perMo * 12, v.cat === 'Marketing' ? `Check what ${v.name} is returning` : v.cat === 'Software' ? `Review ${v.name}` : `Push back on ${v.name}`, v.cat === 'Marketing' ? `Spend is up ${pct(v.ch)} since ${mName(v.a)}. Keep it only if you can tie it to sales: try a 2-week pause or a promo code and watch the deposits.` : `Up ${pct(v.ch)}${v.share ? ' relative to sales' : ''} since ${mName(v.a)}. Ask for the old rate or get a competing quote.`, 'spend')); }
  /* 11. value */
  const sde = ebitda * 12, mult = ind.mult, v0 = sde * mult[0], v1 = sde * mult[1];
  sec('value', 'What the business is worth', 'store', sde > 0 ? 'g' : 'w', sde > 0 ? `Small businesses like this often sell for <b>${mult[0]}–${mult[1]}×</b> owner earnings: roughly <b>${fmt(v0, { short: 1 })}–${fmt(v1, { short: 1 })}</b>.` : 'With no owner earnings yet, value would rest on assets and growth.',
    [["Owner's earnings (SDE)", fmt(sde), '', 'profit before your pay, interest, tax and depreciation, per year'], ['Typical multiple', `${mult[0]}–${mult[1]}×`, '', ind.n], ['Estimated value', `${fmt(v0, { short: 1 })}–${fmt(v1, { short: 1 })}`]],
    [`Every extra $1,000 a year of profit adds roughly ${fmt(1000 * mult[0])}–${fmt(1000 * mult[1])} of value. Buyers pay more for steady, documented, owner-independent sales.`, 'A rough guide only. A broker or valuation would look at assets, lease terms, trends and the local market.'], null);
  /* 12. books */
  const unc = sp.txns.filter(t => t.cat === 'Uncategorized').length;
  if (unc) { sec('books', 'Clean books', 'list', unc > 20 ? 'r' : 'w', `${unc} transactions still need a category, so the numbers above are less exact.`, [['Uncategorized', String(unc), 'dn']], ['Fix them in Activity; Ledgerline remembers your choice for that payee.'], 'txns'); }
  acts.sort((a, b) => (b.impact || 0) - (a.impact || 0));
  const W = { g: 100, w: 62, r: 25 }, score = Math.round(avg(out.map(o => W[o.status])));
  return { out, acts, score, worth: sum(acts.map(a => a.impact || 0)), V, SPt, be, beDay, fixed };
}
function viewCheckupB(X) {
  const { sp } = X, C = checkupB(X), lbl = { g: 'Good', w: 'Worth a look', r: 'Needs attention' }, cnt = s => C.out.filter(o => o.status === s).length;
  const goLbl = { spend: 'Spending', plan: 'Plan', reports: 'Reports', txns: 'Activity' };
  return `<div class="ph"><div><div class="eyebrow">Business checkup · ${esc(shortName(sp) || 'your business')}</div><h1>How the business <em>really</em> stacks up</h1></div><button class="btn" data-act="print">${I('doc')}Print</button></div>
  <div class="card mt"><div class="row" style="justify-content:space-between;gap:10px;flex-wrap:wrap"><div><b>Compare against</b><div class="tiny sub">Sets the typical cost ranges and value multiple.</div></div>
    <select data-ind="1" aria-label="Industry" style="min-width:220px">${Object.entries(IND).map(([k, v]) => `<option value="${k}" ${(sp.ind || 'general') === k ? 'selected' : ''}>${v.n}</option>`).join('')}</select></div></div>
  <div class="card hello ckhero mt"><div class="row" style="gap:22px;align-items:center;flex-wrap:wrap">${ring(C.score, C.score >= 75 ? '#2fd69c' : C.score >= 55 ? '#ffb547' : '#ff6b88', 'Checkup score')}
    <div style="flex:1;min-width:220px"><div class="big" style="font-size:22px">${C.score >= 80 ? 'A strong business, with upside left.' : C.score >= 60 ? 'Solid, with clear money on the table.' : 'Real problems, all fixable.'}</div><p style="margin:8px 0 12px;opacity:.85">I checked ${C.out.length} areas against a typical ${indOf(sp).n.toLowerCase()}: <b>${cnt('g')}</b> good, <b>${cnt('w')}</b> worth a look, <b>${cnt('r')}</b> need attention.${C.worth > 0 ? ` The fixes below are worth about <b>${fmt(C.worth)} a year</b> in profit.` : ''}</p>
    <div class="chips" style="justify-content:flex-start">${C.out.map(o => `<a class="pill ${o.status}" href="#ck-${o.id}">${o.title}</a>`).join('')}</div></div></div></div>
  <div class="card mt plan"><div class="hd"><h2>${I('ai')} Do these, in this order</h2><span class="pill ai">${C.acts.length} action${C.acts.length === 1 ? '' : 's'}</span></div>
    <ol class="cklist">${C.acts.map(a => `<li><div><b>${a.title}</b><p class="small sub" style="margin:3px 0 0">${a.how}</p></div><div class="n">${a.impact ? `<b class="up num">+${fmt(a.impact)}</b><span class="tiny sub">per year</span>` : '<span class="tiny sub">protects cash</span>'}${a.go ? `<button class="go" data-go="${a.go}">Open →</button>` : ''}</div></li>`).join('')}</ol></div>
  <div class="row mt" style="justify-content:space-between;align-items:center;gap:8px"><h2 style="margin:0">Every area</h2><button class="btn ghost" data-act="ckall">Open all</button></div><div class="ckgrid" style="margin-top:12px">${C.out.map(s => `<details class="card ck" id="ck-${s.id}"${s.status === 'r' ? ' open' : ''}><summary><div class="hd"><h2>${I(s.icon)} ${s.title}</h2><span class="pill ${s.status}">${lbl[s.status]}</span></div>
    <p class="cksum">${s.summary}</p></summary>
    <div class="ckrows">${s.rows.map(([k, v, c, sub]) => `<div><span>${esc(k)}</span><b class="num ${c || ''}">${v}</b>${sub ? `<em>${sub}</em>` : ''}</div>`).join('')}</div>
    ${s.id === 'sales' && C.SPt ? `<h4 class="lbl2 mt">Average sales by weekday · last 90 days</h4>${dowChart(C.SPt)}` : ''}
    ${s.finds.length ? `<ul class="ckfind">${s.finds.map(f => `<li>${f}</li>`).join('')}</ul>` : ''}
    ${s.id === 'tax' ? `<div class="slider" style="margin-top:10px"><span class="small">Set-aside rate</span><input type="range" min="15" max="40" step="1" value="${sp.taxRate || 25}" data-taxr="1" aria-label="Tax set-aside rate"><b class="num small">${sp.taxRate || 25}%</b></div>` : ''}
    ${s.go ? `<button class="go" data-go="${s.go}" style="margin-top:8px">Open ${goLbl[s.go] || s.go} →</button>` : ''}</details>`).join('')}</div>
  <p class="disc">Built from your bank transactions on a cash basis. Industry ranges are typical rules of thumb, not standards; your location, size and model matter. Tax figures are estimates for planning, not tax advice. Valuations are rough ranges. <button class="srcl" data-act="sources">Sources &amp; assumptions</button></p>`;
}
function wireBizx() {
  const A = (sel, fn) => app.querySelectorAll(sel).forEach(fn);
  A('[data-ind]', s => s.onchange = () => { S.b.ind = s.value; save(); liveRender(); });
  A('[data-taxr]', i => i.oninput = () => { S.b.taxRate = +i.value; save(); liveRender(); });
  A('[data-brk2]', b => b.onclick = () => { S.b.bridge = b.dataset.brk2; save(); liveRender(); });
  A('[data-lev]', i => i.oninput = () => { S.b.lev = S.b.lev || {}; S.b.lev[i.dataset.lev] = +i.value; save(); liveRender(); });
  A('[data-act="levreset"]', b => b.onclick = () => { S.b.lev = {}; save(); render(); });
  wirePlanB();
}

/* ---------- profit levers (Plan) ---------- */
function leversB(X) {
  const { sp, K } = X, L = Object.assign({ price: 0, vol: 0, cogs: 0, fixed: 0 }, sp.lev || {}), ind = indOf(sp);
  const R = K.rev3, C = R * (1 - K.gm), Fx = avg(lastM(X.B, 3).map(m => m.opexP + m.interest)), other = K.ni3 - (R - C - Fx);
  const R2 = R * (1 + L.price / 100) * (1 + L.vol / 100), C2 = C * (1 + L.vol / 100) * (1 + L.cogs / 100), F2 = Fx * (1 + L.fixed / 100), P2 = R2 - C2 - F2 + other, d = P2 - K.ni3, gm2 = R2 ? (R2 - C2) / R2 : 0, be2 = gm2 > 0 ? F2 / gm2 : null;
  const sl = (k, l, mn, mx, st, tip) => `<div class="slider"><span class="small">${l}</span><input type="range" min="${mn}" max="${mx}" step="${st}" value="${L[k]}" data-lev="${k}" aria-label="${l}"><b class="num small">${L[k] > 0 ? '+' : ''}${L[k]}%</b></div>`;
  return `<div class="card mt"><div class="hd"><h2>${I('bolt')} Profit levers</h2>${Object.values(L).some(v => v) ? '<button class="btn ghost" data-act="levreset">Reset</button>' : '<span class="pill ai">Drag to test</span>'}</div>
    <p class="sub small" style="margin:0 0 6px">Small changes compound. Each slider changes one thing and shows what it does to a normal month.</p>
    <div class="grid g2 top" style="gap:18px"><div>${sl('price', 'Prices', -10, 20, 1)}${sl('vol', 'Customers / volume', -30, 30, 1)}${sl('cogs', 'Supplier costs', -20, 20, 1)}${sl('fixed', 'Fixed costs', -30, 30, 1)}</div>
    <div class="grid g2" style="gap:10px;align-content:start">${[['Profit per month', fmt(P2), d >= 0 ? 'up' : 'dn', `${d >= 0 ? '+' : ''}${fmt(d)} vs now`], ['Per year', fmt(P2 * 12), '', `${d >= 0 ? '+' : ''}${fmt(d * 12)}`], ['Break-even sales', be2 ? fmt(be2) : '—', '', 'per month'], ['Business value', `${fmt(Math.max(0, (P2 - K.ni3 + avg(lastM(X.B, 3).map(m => m.ebitda))) * 12 * ind.mult[0]), { short: 1 })}+`, '', `${ind.mult[0]}× owner earnings`]].map(([l, v, c, s]) => `<div class="mini"><div class="tiny sub">${l}</div><b class="num ${c}">${v}</b><div class="tiny mute">${s}</div></div>`).join('')}</div></div>
    <p class="small" style="margin:12px 0 0">${L.price > 0 && L.vol < 0 ? `A ${L.price}% price rise still pays off as long as you lose less than ${pct(L.price / 100 / (K.gm + L.price / 100), 1)} of volume.` : `Rule of thumb from your numbers: a 1% price increase is worth <b>${fmt(R * 0.01)}/mo</b>, the same as cutting supplier costs ${pct(R * 0.01 / (C || 1), 1)} or growing volume ${pct(0.01 / K.gm, 1)}.`}</p></div>`;
}
const ckB = X => X._ck || (X._ck = checkupB(X));
function vendorCard(X) {
  const V = vendorScan(X.sp, X.B); if (!V.creep.length && !V.odd.length) return '';
  return `<div class="grid g2 mt">${V.creep.length ? `<div class="card"><div class="hd"><h2>${I('alert')} Costing more lately</h2><span class="pill w">${V.creep.length}</span></div>
    ${V.creep.map(v => `<div class="vrow"><div><b>${esc(v.name)}</b><span class="tiny sub">${esc(v.cat)} · ${mLabel(v.a)} → ${mLabel(v.b)}</span></div><div class="n"><b class="num dn">+${pct(v.ch)}</b><span class="tiny sub">≈${fmt(v.perMo)}/mo${v.share ? ', vs sales' : ''}</span></div></div>`).join('')}
    <p class="tiny mute" style="margin:10px 0 0">Supplier costs are compared as a share of sales, so normal growth isn't flagged. Ask for the old rate, or get one competing quote.</p></div>` : ''}
    ${V.odd.length ? `<div class="card"><div class="hd"><h2>${I('bolt')} Unusual this month</h2><span class="pill ai">${V.odd.length}</span></div>
    ${V.odd.map(o => `<div class="vrow"><div><b>${esc(pretty(o.t.desc))}</b><span class="tiny sub">${dLabel(o.t.date)} · ${o.why}</span></div><div class="n"><b class="num">${fmt(-o.t.amt)}</b></div></div>`).join('')}</div>` : ''}</div>`;
}

/* ---------- Plan tabs: goal, pricing, borrowing ---------- */
const baseB = X => { const { K, B } = X, L3 = lastM(B, 3), R = K.rev3, C = R * (1 - K.gm), Fx = avg(L3.map(m => m.opexP + m.interest)), other = K.ni3 - (R - C - Fx), SPt = salesPatterns(X.sp, B);
  return { R, C, Fx, other, gm: K.gm, days: SPt && SPt.daysOpen || 26, ebitda: avg(L3.map(m => m.ebitda)), svc: Math.max(0, -avg(L3.map(m => m.loanout + m.int))) }; };
const numIn = (k, v, step, lbl, pre = '$') => `<label class="field">${lbl}<span class="inpre">${pre ? `<i>${pre}</i>` : ''}<input type="number" min="0" step="${step}" value="${v}" data-bpl="${k}" inputmode="decimal" aria-label="${lbl}"></span></label>`;
function goalB(X) {
  const { sp, K } = X, Z = baseB(X), goal = +sp.goal || Math.max(1000, Math.round(K.ni3 * 1.25 / 500) * 500), gap = goal - K.ni3, need = (goal + Z.Fx - Z.other) / (Z.gm || 1);
  const ways = gap > 0 ? [['Raise prices', pct(gap / Z.R, 1), `everything else the same`], ['More sales', pct(gap / Z.gm / Z.R, 1), `about ${fmt(gap / Z.gm / Z.days)} more per day`], ['Cut fixed costs', pct(gap / Z.Fx, 1), `${fmt(gap)} a month out of ${fmt(Z.Fx)}`], ['A bit of each', `${pct(gap / 3 / Z.R, 1)} · ${pct(gap / 3 / Z.gm / Z.R, 1)} · ${pct(gap / 3 / Z.Fx, 1)}`, 'price · sales · fixed costs']] : [];
  return `<div class="card mt"><div class="hd"><h2>${I('target')} Profit goal</h2><span class="sub small">what it takes to earn more</span></div>
    <div class="slider"><span class="small">Monthly profit goal</span><input type="range" min="${Math.max(0, Math.round(K.ni3 / 2 / 500) * 500)}" max="${Math.max(5000, Math.round(K.ni3 * 3 / 500) * 500)}" step="250" value="${goal}" data-bgoal="1" aria-label="Monthly profit goal"><b class="num small">${fmt(goal)}</b></div>
    <div class="grid g3 kp3" style="gap:10px;margin-top:8px">${[['Profit now', fmt(K.ni3), 'per month, 3-month average'], ['Sales needed', fmt(need), `vs ${fmt(Z.R)} now (${need >= Z.R ? '+' : ''}${pct(need / Z.R - 1, 1)})`], ['Per day open', fmt(need / Z.days), `vs ${fmt(Z.R / Z.days)} now · ${Z.days} days a month`]].map(([l, v, s]) => `<div class="mini"><div class="tiny sub">${l}</div><b class="num">${v}</b><div class="tiny mute">${s}</div></div>`).join('')}</div>
    ${gap > 0 ? `<h4 class="lbl2 mt">Four ways to close the ${fmt(gap)} gap</h4><div class="ckrows">${ways.map(([l, v, s]) => `<div><span>${l}</span><b class="num">${v}</b><em>${s}</em></div>`).join('')}</div>
    <p class="small" style="margin:12px 0 0">Price is usually the fastest lever: the whole increase drops to profit. More sales only keeps the ${pct(Z.gm)} gross margin on each extra dollar. Fixed costs can only be cut so far.</p>` : `<p class="small" style="margin:12px 0 0">You're already at or above this goal. Drag it higher to see what the next step takes.</p>`}</div>`;
}
function pricingB(X) {
  const { sp } = X, Z = baseB(X), ind = indOf(sp), pc = Object.assign({ cost: 1.6, price: 5.25, units: 1500 }, sp.pc || {}), c = +pc.cost || 0, p = +pc.price || 0, u = +pc.units || 0;
  const gm = p ? (p - c) / p : 0, mu = c ? (p - c) / c : 0, contrib = p - c, cg = ind.b['Cost of goods sold'], tgt = cg ? 1 - avg(cg) : 0.6;
  const at = m => c / (1 - m), up = [0.25, 0.5, 1].map(x => [x, x * u * 12, contrib + x > 0 ? x / (contrib + x) : 0]);
  return `<div class="grid g12"><div class="card"><h2>Price one item</h2><p class="sub small" style="margin:4px 0 10px">Enter what one item costs you to make or buy, and what you charge.</p>
      <div class="row" style="gap:10px;flex-wrap:wrap">${numIn('cost', c, 0.05, 'Your cost')}${numIn('price', p, 0.05, 'Your price')}${numIn('units', u, 10, 'Sold per month', '')}</div>
      <div class="grid g2" style="gap:10px;margin-top:12px">${[['Gross margin', pct(gm, 1), gm >= (cg ? 1 - cg[1] : 0.5) ? 'up' : 'dn', cg ? `typical ${esc(ind.n.toLowerCase())}: ${pct(1 - cg[1])}–${pct(1 - cg[0])}` : 'after direct costs'], ['Markup', pct(mu), '', 'on top of cost'], ['Profit per item', fmt2(contrib), contrib > 0 ? 'up' : 'dn', 'before fixed costs'], ['Items to cover fixed costs', contrib > 0 ? Math.ceil(Z.Fx / contrib).toLocaleString() : '—', '', `a month (${fmt(Z.Fx)} fixed)`]].map(([l, v, cl2, s]) => `<div class="mini"><div class="tiny sub">${l}</div><b class="num ${cl2}">${v}</b><div class="tiny mute">${s}</div></div>`).join('')}</div>
      <p class="tiny mute" style="margin:10px 0 0">Margin and markup are often confused: a 100% markup is only a 50% margin.</p></div>
    <div class="card"><h2>What to charge</h2><div class="tscroll"><table class="trt" style="margin-top:6px"><thead><tr><th>Target margin</th><th class="num">Price</th><th class="num">vs now</th></tr></thead><tbody>
      ${[0.5, 0.6, tgt, 0.7, 0.75].filter((v, i, a) => a.indexOf(v) === i).sort((a, b) => a - b).map(m => `<tr${Math.abs(m - tgt) < 1e-9 ? ' style="font-weight:700"' : ''}><td>${pct(m)}${Math.abs(m - tgt) < 1e-9 ? ' <span class="pill">typical</span>' : ''}</td><td class="num">${fmt2(at(m))}</td><td class="num ${at(m) > p ? 'dn' : 'up'}">${at(m) >= p ? '+' : '−'}${fmt2(Math.abs(at(m) - p))}</td></tr>`).join('')}</tbody></table></div>
      <h4 class="lbl2 mt">Small price rises</h4><div class="ckrows">${up.map(([x, yr, lose]) => `<div><span>+${fmt2(x)} per item</span><b class="num up">+${fmt(yr)}/yr</b><em>still worth it unless you lose more than ${pct(lose, 1)} of sales</em></div>`).join('')}</div></div></div>
    <div class="card mt"><h2>Your whole business</h2><p class="small" style="margin:6px 0 0">Across everything you sell, you keep <b>${pct(Z.gm, 1)}</b> of each sales dollar after direct costs${cg ? `; a typical ${esc(ind.n.toLowerCase())} keeps ${pct(1 - cg[1])}–${pct(1 - cg[0])}` : ''}. A 1% price rise across the board is worth about <b>${fmt(Z.R * 0.01 * 12)} a year</b>. Start with best sellers that are priced below the target above, and with items customers don't compare on price.</p></div>`;
}
const pmtOf = (amt, apr, yrs) => { const r = apr / 1200, n = yrs * 12; return amt > 0 ? (r ? amt * r / (1 - Math.pow(1 + r, -n)) : amt / n) : 0; };
function borrowB(X) {
  const { sp } = X, Z = baseB(X), room = Math.max(0, Z.ebitda / 1.25 - Z.svc), cap = loanAmt(room, 11, 60), L = Object.assign({ amt: Math.max(5000, Math.round(Math.min(cap / 4, 50000) / 5000) * 5000), apr: 11, yrs: 5 }, sp.loan || {});
  const pmt = pmtOf(+L.amt, +L.apr, +L.yrs), tot = pmt * L.yrs * 12, dscr0 = Z.svc ? Z.ebitda / Z.svc : null, dscr1 = (Z.svc + pmt) ? Z.ebitda / (Z.svc + pmt) : null, cls = dscr1 == null ? 'g' : dscr1 >= 1.5 ? 'g' : dscr1 >= 1.25 ? 'w' : 'r';
  const LT = [['SBA 7(a) loan', '≈9.5–13.5%', 'Capped by the SBA at prime (7% in Dec 2026) + 3 to 6.5 points, depending on size. Up to 10 years. Cheapest for most small businesses, but slow and paperwork-heavy.'], ['Bank term loan', '≈8–13%', 'Needs 2+ years in business and good credit.'], ['Line of credit', '≈9–25%', 'Pay interest only on what you draw. Best for uneven cash flow.'], ['Online term loan', '≈15–45%', 'Fast, but often far pricier. Compare the APR, not the monthly payment.'], ['Merchant cash advance', 'often 40–150%+', 'Quoted as a "factor rate" (e.g. 1.3), which hides a very high APR. Usually a last resort.']];
  return `<div class="grid g12"><div class="card"><h2>Try a loan</h2>
      <div class="row" style="gap:10px;flex-wrap:wrap;margin-top:8px">${numIn('amt', L.amt, 1000, 'Amount')}${numIn('apr', L.apr, 0.5, 'APR %', '')}${numIn('yrs', L.yrs, 1, 'Years', '')}</div>
      <div class="grid g2" style="gap:10px;margin-top:12px">${[['Monthly payment', fmt(pmt), '', `${fmt(pmt * 12)} a year`], ['Total interest', fmt(tot - L.amt), '', `over ${L.yrs} years`], ['Coverage after', dscr1 ? dscr1.toFixed(2) + '×' : '—', cls === 'r' ? 'dn' : 'up', `now ${dscr0 ? dscr0.toFixed(2) + '×' : 'no loans'} · lenders want 1.25×+`], ['It must earn', fmt(pmt / (Z.gm || 1)), '', 'extra sales a month to pay for itself']].map(([l, v, c2, s]) => `<div class="mini"><div class="tiny sub">${l}</div><b class="num ${c2}">${v}</b><div class="tiny mute">${s}</div></div>`).join('')}</div>
      <div class="verdict ${cls} mt"><div><b>${cls === 'g' ? 'Comfortably affordable on current profit.' : cls === 'w' ? 'Affordable, with little room for a bad month.' : 'More than your profit can safely carry.'}</b><p class="small" style="margin:4px 0 0">Your earnings before interest and depreciation average ${fmt(Z.ebitda)} a month; ${fmt(Z.svc + pmt)} would go to loan payments. On cash flow alone you could support about <b>${fmt(cap, { short: 1 })}</b> at 11% over 5 years. Borrow for things that pay back (equipment, inventory that sells), not to cover losses.</p></div></div></div>
    <div class="card"><h2>Typical rates by lender</h2><p class="tiny mute" style="margin:4px 0 8px">Rough ranges as of late 2026 (SBA caps from SBA rules at a 7% prime rate; others vary widely by lender). Rates move with the market and your credit, so always compare written APR offers.</p>
      ${LT.map(([n, r, d]) => `<div class="vrow"><div><b>${n}</b><span class="tiny sub">${d}</span></div><div class="n"><b class="num">${r}</b><span class="tiny sub">APR</span></div></div>`).join('')}</div></div>`;
}
function affPayback(X) {
  const a = X.sp.aff, Z = baseB(X), m = a.kind === 'one' ? 0 : +a.amt * (a.kind === 'hire' ? 1.1 : 1);
  if (a.kind === 'one') return `<div class="ckrows mt"><div><span>To pay it back in 12 months</span><b class="num">${fmt(+a.amt / 12 / (Z.gm || 1))}</b><em>extra sales a month (you keep ${pct(Z.gm)} of each dollar)</em></div></div>`;
  return `<div class="ckrows mt"><div><span>Real monthly cost</span><b class="num">${fmt(m)}</b><em>${a.kind === 'hire' ? 'pay plus ~10% employer taxes and insurance' : 'per month'}</em></div><div><span>Extra sales to break even</span><b class="num">${fmt(m / (Z.gm || 1))}/mo</b><em>about ${fmt(m / (Z.gm || 1) / Z.days)} a day open</em></div><div><span>Share of current profit</span><b class="num ${m > X.K.ni3 ? 'dn' : ''}">${X.K.ni3 > 0 ? pct(m / X.K.ni3) : '—'}</b></div></div>`;
}
function fcMix(X) {
  const wk = X.F.weeks, o = {}; for (const w of wk) for (const [c, v] of Object.entries(w.lines)) if (v < 0) o[c] = (o[c] || 0) - v;
  const items = Object.entries(o).sort((a, b) => b[1] - a[1]), tot = sum(items.map(i => i[1])), inn = sum(wk.map(w => w.inflow));
  return `<div class="ckrows" style="border-top:0">${items.slice(0, 7).map(([c, v]) => `<div><span>${esc(c)}</span><b class="num">${fmt(v)}</b><em>${pct(v / (tot || 1))} of cash out · ${fmt(v / 13)}/wk</em></div>`).join('')}</div>
    <p class="small" style="margin:10px 0 0">${fmt(inn)} expected in, ${fmt(tot)} out over 13 weeks.</p>`;
}
function wirePlanB() {
  const A = (sel, fn) => app.querySelectorAll(sel).forEach(fn), sp = S.b;
  A('[data-bgoal]', i => i.oninput = () => { sp.goal = +i.value; save(); liveRender(); });
  A('[data-bpl]', i => i.onchange = () => { const k = i.dataset.bpl, v = Math.max(0, +i.value || 0); if (['cost', 'price', 'units'].includes(k)) sp.pc = Object.assign({}, sp.pc, { [k]: v }); else sp.loan = Object.assign({}, sp.loan, { [k]: k === 'yrs' ? Math.max(1, Math.min(30, v)) : v }); save(); render(); });
}
