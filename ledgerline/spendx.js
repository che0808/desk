/* Ledgerline Spending (personal + business): tabs for overview, budgets, categories, trends, merchants/vendors, recurring and a spending calendar. */

/* ---------- section tabs (shared) ---------- */
const stab = (k, d, ok) => { const v = (S.ui || {})[k]; return !v || (ok && !ok.includes(v)) ? d : v; };
const stabs = (k, cur, opts) => `<div class="stabs">${seg('data-st', k + ':' + cur, opts.map(([v, n]) => [k + ':' + v, n]))}</div>`;

/* ---------- data helpers ---------- */
const MODEX = b => b ? { M: MB, CATS: CATS_B, col: c => PAL[Object.keys(CATS_B).indexOf(c) % PAL.length] } : { M: MP, CATS: CATS_P, col: c => colP(c) };
const isSpend = (b, t) => t.amt < 0 && MODEX(b).M.spendTypes.includes(MODEX(b).CATS[t.cat] || 'unc');
function catMonthly(sp, b, months) { const o = {}, ix = Object.fromEntries(months.map((k, i) => [k, i])); for (const t of sp.txns) { const i = ix[mKey(t.date)]; if (i == null || !isSpend(b, t)) continue; (o[t.cat] = o[t.cat] || months.map(() => 0))[i] -= t.amt; } return o; }
function merchantsOf(sp, b, months) { const set = new Set(months), o = {};
  for (const t of sp.txns) { if (!set.has(mKey(t.date)) || !isSpend(b, t) || (!b && (CATS_P[t.cat] === 'debt' || t.cat === 'Housing'))) continue; const k = merchantKey(t.desc) || t.desc; const m = o[k] = o[k] || { k, name: pretty(t.desc), cat: t.cat, total: 0, n: 0, last: t.date, amts: [] }; m.total -= t.amt; m.n++; m.amts.push(-t.amt); if (t.date > m.last) m.last = t.date; }
  return Object.values(o).map(m => Object.assign(m, { avg: m.total / m.n })).sort((a, b2) => b2.total - a.total); }
function dailyOf(sp, b, k, keep) { const n = new Date(+k.slice(0, 4), +k.slice(5, 7), 0).getDate(), d = Array(n).fill(0); for (const t of sp.txns) if (mKey(t.date) === k && isSpend(b, t) && (!keep || keep(t))) d[+t.date.slice(8, 10) - 1] -= t.amt; return d; }
/* everyday spending: leaves out rent, payroll, bills and other repeating charges so patterns aren't driven by the 1st of the month */
function everyday(sp, b) { if (b) { const X = bizCtx(), rk = new Set((X ? X.F.recurring : []).map(r => r.name)); return t => !['Payroll', 'Rent', 'Interest expense', 'Taxes', 'Insurance'].includes(t.cat) && !rk.has(pretty(t.desc)); }
  const rk = new Set(recurringP(sp).map(r => r.k)); return t => ['need', 'want', 'unc'].includes(CATS_P[t.cat] || 'unc') && t.cat !== 'Housing' && !rk.has(merchantKey(t.desc) + '|' + t.cat); }
const slope = v => { const n = v.length; if (n < 2) return 0; const xm = (n - 1) / 2, ym = avg(v); const den = sum(v.map((_, i) => (i - xm) ** 2)); return den ? sum(v.map((y, i) => (i - xm) * (y - ym))) / den : 0; };

/* ---------- charts ---------- */
function stackBars(months, series) {
  const W = 640, H = 210, P = 26, tot = months.map((_, i) => sum(series.map(s => s.vals[i] || 0))), mx = Math.max(1, ...tot), bw = (W - P * 2) / months.length * 0.62, gap = (W - P * 2) / months.length;
  let bars = ''; months.forEach((k, i) => { let y = H - 22; series.forEach(s => { const h = (H - 40) * (s.vals[i] || 0) / mx; if (h > 0) { y -= h; bars += `<rect x="${P + i * gap + (gap - bw) / 2}" y="${y}" width="${bw}" height="${h}" fill="${s.col}" rx="2"><title>${esc(s.name)} · ${mLabel(k)}: ${fmt(s.vals[i])}</title></rect>`; } });
    bars += `<text x="${P + i * gap + gap / 2}" y="${H - 6}" text-anchor="middle" class="ax">${MON[+k.slice(5) - 1]}</text><text x="${P + i * gap + gap / 2}" y="${H - 26 - (H - 40) * tot[i] / mx}" text-anchor="middle" class="ax b">${fmt(tot[i], { short: 1 })}</text>`; });
  return `<svg viewBox="0 0 ${W} ${H}" class="sbars" role="img" aria-label="Spending by category each month">${bars}</svg><div class="legend">${series.map(s => `<span><i style="background:${s.col}"></i>${esc(s.name)}</span>`).join('')}</div>`;
}
function calHeat(k, vals, extra = {}) {
  const first = new Date(+k.slice(0, 4), +k.slice(5, 7) - 1, 1).getDay(), sorted = vals.filter(v => v > 0).sort((a, b) => a - b), cap = sorted.length ? sorted[Math.floor(sorted.length * 0.9)] || sorted[sorted.length - 1] : 1;
  const cells = Array(first).fill('<div class="cd e"></div>').concat(vals.map((v, i) => { const a = v > 0 ? 0.12 + 0.78 * Math.min(1, v / cap) : 0, mark = extra[i + 1];
    return `<div class="cd${v ? '' : ' z'}${mark ? ' pd' : ''}" style="${v ? `background:rgba(109,93,252,${a.toFixed(2)});${a > 0.55 ? 'color:#fff' : ''}` : ''}" title="${dLabel(k + '-' + String(i + 1).padStart(2, '0'))}: ${fmt(v)}${mark ? ' · ' + mark : ''}"><b>${i + 1}</b><span>${v ? fmt(v, { short: 1 }) : '·'}</span></div>`; }));
  return `<div class="cal">${['S', 'M', 'T', 'W', 'T', 'F', 'S'].map(d => `<div class="ch">${d}</div>`).join('')}${cells.join('')}</div>`;
}
const trendCell = (v) => { const s = slope(v), m = avg(v) || 1, r = s / m; if (avg(v) < 20) return '<span class="num sub">—</span>'; return `<span class="num ${r > 0.03 ? 'dn' : r < -0.03 ? 'up' : 'sub'}">${r > 0.03 ? '▲' : r < -0.03 ? '▼' : '→'} ${pct(Math.abs(r))}/mo</span>`; };

/* ---------- PERSONAL ---------- */
function viewSpendP2(X) {
  const { sp, P } = X; if (!P) return `<div class="ph"><div><div class="eyebrow">Spending</div><h1>Where your money <em>goes</em></h1></div></div>${noTxns('bank or card activity')}`;
  const tab = stab('psp', 'over', ['over', 'bud', 'trend', 'merch', 'rec', 'cal']);
  const n = sp.sper === '1' ? 1 : sp.sper === '3' ? 3 : P.months.length, cur = P.months.slice(-n), per = n === 1 ? mName(cur[0]) : `${mLabel(cur[0])} – ${mLabel(cur[cur.length - 1])}`;
  const head = `<div class="ph"><div><div class="eyebrow">Spending · ${per}</div><h1>Where your money <em>goes</em></h1></div>${['over', 'merch'].includes(tab) ? seg('data-sper', sp.sper, [['1', 'Last month'], ['3', '3 months'], ['all', 'All time']]) : ''}</div>
    ${stabs('psp', tab, [['over', 'Overview'], ['bud', 'Budgets'], ['trend', 'Trends'], ['merch', 'Merchants'], ['rec', 'Recurring'], ['cal', 'Calendar']])}`;
  let body = '';
  if (tab === 'over') {
    const prev = P.months.length >= 2 * n ? P.months.slice(-2 * n, -n) : null, cs = catSpend(sp, cur), ps = prev ? catSpend(sp, prev) : null, inc = sum(cur.map(k => P.M[k].inc)), tot = sum(Object.values(cs));
    const items = Object.entries(cs).sort((a, b) => b[1] - a[1]).map(([c, v]) => [c, v, ps && ps[c] ? v / ps[c] - 1 : null, colP(c)]);
    const needs = sum(cur.map(k => P.M[k].need + P.M[k].debt)), wants = sum(cur.map(k => P.M[k].want)), saved = Math.max(0, inc - needs - wants);
    const bar = (l, v, t, col) => `<div class="r53"><span><i style="background:${col}"></i><b>${l}</b> <span class="sub small">target ${pct(t)}</span></span><b class="num">${inc ? pct(v / inc) : '—'}</b></div>`;
    body = `<div class="grid g12"><div class="card">${donut(donutItems(items), 'Spent')}
      <h2 style="margin-top:14px">The 50/30/20 check</h2><div class="stack" style="margin-top:10px"><i style="width:${pct(inc ? needs / Math.max(inc, needs + wants) : 0)};background:var(--c1)"></i><i style="width:${pct(inc ? wants / Math.max(inc, needs + wants) : 0)};background:var(--c3)"></i><i style="flex:1;background:var(--c4)"></i></div>
      ${bar('Needs', needs, 0.5, 'var(--c1)')}${bar('Wants', wants, 0.3, 'var(--c3)')}${bar('Saved', saved, 0.2, 'var(--c4)')}
      <p class="small sub" style="margin:10px 0 0">${inc ? (wants / inc > 0.3 ? `Wants are ${pct(wants / inc)} of income. Trimming toward 30% frees about ${fmt((wants - 0.3 * inc) / n)} a month.` : saved / inc >= 0.2 ? 'You hit the 20% savings target.' : `You keep ${pct(saved / inc)}. Each 5 points closer to 20% is about ${fmt(0.05 * inc / n)} a month.`) : ''}</p>${everydayBox(sp, cur)}</div>
      <div class="card"><div class="hd"><h2>By category</h2><span class="sub small">${fmt(tot)} · tap to dig in</span></div>${catRows(items, inc, 'income')}</div></div>${spendInsightsP(X)}`;
  } else if (tab === 'bud') body = budgetsP(X);
  else if (tab === 'trend') body = trendsTab(sp, false, P.months.slice(-6), P.months.slice(-6).map(k => P.M[k].inc));
  else if (tab === 'merch') body = merchTab(sp, false, cur, n);
  else if (tab === 'rec') body = recurTabP(X);
  else body = calTab(sp, false, P.months);
  return head + body;
}
/* everyday spending (no rent, loans or repeating bills): what a normal day costs */
function everydayBox(sp, cur) {
  const ev = everyday(sp, false), T = sp.txns.filter(t => cur.includes(mKey(t.date)) && isSpend(false, t) && ev(t)); if (T.length < 5) return '';
  const today = todayISO(), days = sum(cur.map(k => mKey(today) === k ? +today.slice(8, 10) : new Date(+k.slice(0, 4), +k.slice(5, 7), 0).getDate())), tot = -sum(T.map(t => t.amt));
  const big = T.slice().sort((a, b) => a.amt - b.amt)[0];
  return `<h2 style="margin-top:18px">Everyday spending</h2><p class="sub tiny" style="margin:2px 0 10px">Leaves out rent, loans and repeating bills.</p><div class="grid g3 kp3">${[['Per day', fmt(tot / days), `${fmt(tot / days * 7)} a week`], ['Purchases', String(T.length), `about ${(T.length / days * 7).toFixed(1)} a week`], ['Typical buy', fmt(tot / T.length), `largest ${fmt(-big.amt)}, ${esc(pretty(big.desc))}`]].map(([l, v, s]) => `<div class="mini"><div class="tiny sub">${l}</div><b class="num">${v}</b><div class="tiny mute">${s}</div></div>`).join('')}</div>`;
}
function budgetsP(X) {
  const { sp, P } = X, k = P.k, L3 = P.months.slice(-3), CM = catMonthly(sp, false, L3), now = mKey(todayISO()) === k, dIn = new Date(+k.slice(0, 4), +k.slice(5, 7), 0).getDate(), day = now ? new Date().getDate() : dIn;
  const B = sp.budgets || {}, cats = Object.keys(CM).filter(c => ['need', 'want'].includes(CATS_P[c])).sort((a, b) => avg(CM[b]) - avg(CM[a]));
  const spent = c => CM[c][CM[c].length - 1] || 0, inc = P.inc3, totB = sum(cats.map(c => +B[c] || 0)), totS = sum(cats.map(spent)), has = cats.some(c => B[c]);
  const row = c => { const b = +B[c] || 0, s = spent(c), a3 = avg(CM[c]), pace = now ? s / day * dIn : s, r = b ? pace / b : 0, st = !b ? '' : r > 1.05 ? 'r' : r > 0.9 ? 'w' : 'g';
    return `<div class="bud ${st}"><div class="bh"><b>${esc(c)}</b><span class="tiny sub">avg ${fmt(a3)}/mo · ${CATS_P[c] === 'need' ? 'need' : 'want'}</span></div>
      <div class="bb"><i style="width:${b ? Math.min(100, 100 * s / b).toFixed(1) : 0}%"></i>${now && b ? `<u style="left:${Math.min(100, 100 * day / dIn)}%"></u>` : ''}</div>
      <div class="bf"><span class="num">${fmt(s)}${b ? ` of <input type="number" min="0" step="10" inputmode="decimal" value="${b}" data-bud="${esc(c)}" aria-label="${esc(c)} budget">` : ` <button class="go" data-budset="${esc(c)}" data-v="${Math.ceil(a3 / 10) * 10}">Set ${fmt(Math.ceil(a3 / 10) * 10)}</button>`}</span>${b ? `<b class="num ${st === 'r' ? 'dn' : st === 'w' ? '' : 'up'}">${s <= b ? `${fmt(b - s)} left` : `${fmt(s - b)} over`}</b>` : ''}</div></div>`; };
  return `<div class="grid g3 kp3">${[['Budgeted', has ? fmt(totB) : '—', has ? `${pct(totB / (inc || 1))} of income` : 'set one below'], [`Spent in ${MON[+k.slice(5) - 1]}`, fmt(totS), has ? `${totS <= totB ? fmt(totB - totS) + ' under' : fmt(totS - totB) + ' over'}` : 'needs + wants'], ['If you stick to it', has ? fmt(inc - totB - sum(Object.keys(CM).filter(c => !cats.includes(c)).map(c => avg(CM[c])))) : '—', 'left each month to save or pay debt']].map(([l, v, s]) => `<div class="mini"><div class="tiny sub">${l}</div><b class="num">${v}</b><div class="tiny mute">${s}</div></div>`).join('')}</div>
    <div class="card mt"><div class="hd"><h2>Monthly budgets</h2><div class="row" style="gap:6px"><button class="btn" data-act="budauto">${I('ai')}${has ? 'Reset to suggested' : 'Build my budget'}</button>${has ? '<button class="btn ghost" data-act="budclear">Clear</button>' : ''}</div></div>
    <p class="small sub" style="margin:0 0 12px">Suggested budgets use your 3-month average, with wants trimmed 10%. ${now ? `The tick shows where you should be today (day ${day} of ${dIn}).` : `Showing ${mName(k)}, the latest full month in your data.`}</p>
    <div class="buds">${cats.map(row).join('')}</div></div>`;
}
function trendsTab(sp, b, months, incomes) {
  const CM = catMonthly(sp, b, months), cats = Object.keys(CM).sort((x, y) => sum(CM[y]) - sum(CM[x])), top = cats.slice(0, 6), rest = cats.slice(6), M = MODEX(b);
  const series = top.map(c => ({ name: c, col: M.col(c), vals: CM[c] })).concat(rest.length ? [{ name: 'Other', col: '#94a3b8', vals: months.map((_, i) => sum(rest.map(c => CM[c][i]))) }] : []);
  const rows = cats.map(c => { const v = CM[c], h = Math.floor(v.length / 2), a = avg(v.slice(0, h)), z = avg(v.slice(h)); return { c, v, a, z, d: z - a }; }).sort((x, y) => Math.abs(y.d) - Math.abs(x.d));
  const up = rows.filter(r => r.d > 20)[0], dn = rows.filter(r => r.d < -20)[0], totals = months.map((_, i) => sum(cats.map(c => CM[c][i])));
  return `<div class="card"><div class="hd"><h2>${b ? 'Costs' : 'Spending'} by month</h2><span class="sub small">${months.length} months</span></div>${stackBars(months, series)}
      <p class="small" style="margin:10px 0 0">${b ? 'Costs are' : 'Spending is'} ${trendCell(totals)} on average.${up ? ` Biggest riser: <b>${esc(up.c)}</b> (${fmt(up.a)} → ${fmt(up.z)} a month).` : ''}${dn ? ` Biggest drop: <b>${esc(dn.c)}</b> (${fmt(dn.a)} → ${fmt(dn.z)}).` : ''}${incomes ? ` ${b ? 'Sales' : 'Income'} ${trendCell(incomes)}.` : ''}</p></div>
    <div class="card mt"><div class="hd"><h2>Every category</h2><span class="sub small">first half vs second half of the period</span></div><div class="tscroll"><table class="trt"><thead><tr><th>Category</th><th class="num">Avg / mo</th><th class="num hm">Then → now</th><th class="num">Trend</th><th class="hm">Shape</th></tr></thead><tbody>
      ${rows.map(r => `<tr><td><i class="kd" style="background:${M.col(r.c)}"></i>${esc(r.c)}</td><td class="num">${fmt(avg(r.v))}</td><td class="num hm">${fmt(r.a)} → ${fmt(r.z)}</td><td class="num">${trendCell(r.v)}</td><td class="hm">${spark(r.v, M.col(r.c))}</td></tr>`).join('')}</tbody></table></div></div>`;
}
function merchTab(sp, b, months, n) {
  /* months (in all history) a merchant shows up in: a single visit ever isn't projected over a year */
  const moBy = {}; for (const t of sp.txns) if (t.amt < 0) { const k = merchantKey(t.desc) || t.desc; (moBy[k] = moBy[k] || new Set()).add(mKey(t.date)); } const seenMo = k => moBy[k] ? moBy[k].size : 0;
  const L = merchantsOf(sp, b, months), M = MODEX(b), perYr = 12 / n, freq = L.filter(m => m.n >= Math.max(3, n * 3) && m.avg < 60).sort((x, y) => y.n - x.n)[0], small = sp.txns.filter(t => months.includes(mKey(t.date)) && isSpend(b, t) && -t.amt < 15), top = L[0];
  const conc = b ? (() => { const cg = L.filter(m => CATS_B[m.cat] === 'cogs'), t = sum(cg.map(m => m.total)); return cg[0] && t ? [cg[0], cg[0].total / t] : null; })() : null;
  return `<div class="grid g3 kp3">${[[b ? 'Vendors paid' : 'Places you spent', String(L.length), `${months.length} month${months.length > 1 ? 's' : ''}`], [b ? 'Top vendor' : 'Top merchant', top ? esc(top.name) : '—', top ? `${fmt(top.total)} · ${pct(top.total / (sum(L.map(m => m.total)) || 1))} of spending` : ''], [b ? 'Small purchases' : 'Small purchases', String(small.length), `under $15 · ${fmt(-sum(small.map(t => t.amt)))} total`]].map(([l, v, s]) => `<div class="mini"><div class="tiny sub">${l}</div><b class="num" style="font-size:17px">${v}</b><div class="tiny mute">${s}</div></div>`).join('')}</div>${b ? '' : '<p class="tiny mute" style="margin:8px 2px 0">Rent and loan payments are left out here; they\'re under Recurring.</p>'}
    ${freq ? `<div class="verdict w mt"><div><b>${esc(freq.name)}: ${freq.n} visits, ${fmt(freq.total)}</b><p class="small" style="margin:4px 0 0">About ${fmt2(freq.avg)} each time. Cutting visits in half saves about <b>${fmt(freq.total / 2 * perYr)} a year</b>. Small, frequent purchases are usually the easiest place to find money.</p></div></div>` : ''}
    ${conc && conc[1] > 0.5 ? `<div class="verdict w mt"><div><b>${esc(conc[0].name)} is ${pct(conc[1])} of your supply spending</b><p class="small" style="margin:4px 0 0">Relying on one supplier is a risk if they raise prices or run short. One competing quote a year keeps them honest.</p></div></div>` : ''}
    <div class="card mt"><div class="tscroll"><table class="trt"><thead><tr><th>${b ? 'Vendor' : 'Merchant'}</th><th class="num">${b ? 'Payments' : 'Visits'}</th><th class="num hm">Avg</th><th class="num">Total</th><th class="num hm">Yearly pace</th></tr></thead><tbody>
      ${L.slice(0, 25).map(m => `<tr><td class="wr"><i class="kd" style="background:${M.col(m.cat)}"></i><b>${esc(m.name)}</b><div class="tiny sub">${esc(m.cat)} · last ${dLabel(m.last)}</div></td><td class="num">${m.n}</td><td class="num hm">${fmt2(m.avg)}</td><td class="num"><b>${fmt(m.total)}</b></td><td class="num hm">${seenMo(m.k) > 1 ? fmt(m.total * perYr) : '<span class="mute">one-off</span>'}</td></tr>`).join('')}</tbody></table></div>${L.length > 25 ? `<p class="tiny mute" style="margin:8px 0 0">Top 25 of ${L.length}.</p>` : ''}</div>`;
}
function recurTabP(X) {
  const { sp } = X, R = recurringP(sp), cancel = new Set(sp.cancel || []), subs = R.filter(r => r.cat === 'Subscriptions'), bills = R.filter(r => r.cat !== 'Subscriptions'), saveYr = sum(R.filter(r => cancel.has(r.k)).map(r => r.amt * 12));
  const t0 = todayISO(), nextD = r => { let d = todayISO().slice(0, 8) + String(Math.min(28, r.day)).padStart(2, '0'); if (d < t0) { const k = addMonths(mKey(t0), 1); d = k + '-' + String(Math.min(28, r.day)).padStart(2, '0'); } return d; };
  const row = r => `<label class="rrow ${cancel.has(r.k) ? 'x' : ''}"><input type="checkbox" data-cancel="${esc(r.k)}" ${cancel.has(r.k) ? 'checked' : ''}><div><b>${esc(r.name)}</b><span class="tiny sub">${esc(r.cat)} · next ~${dLabel(nextD(r))}</span></div><div class="n"><b class="num">${fmt2(r.amt)}</b><span class="tiny sub">${fmt(r.amt * 12)}/yr</span></div></label>`;
  return `<div class="grid g3 kp3">${[['Repeating charges', String(R.length), `${fmt(sum(R.map(r => r.amt)))} a month`], ['Subscriptions', fmt(sum(subs.map(r => r.amt)) * 12) + '/yr', `${subs.length} services`], ['Marked to cancel', saveYr ? `+${fmt(saveYr)}/yr` : '—', saveYr ? 'saved if you cancel them' : 'tick any you could drop']].map(([l, v, s], i) => `<div class="mini"><div class="tiny sub">${l}</div><b class="num ${i === 2 && saveYr ? 'up' : ''}">${v}</b><div class="tiny mute">${s}</div></div>`).join('')}</div>
    <div class="grid g2 mt"><div class="card"><div class="hd"><h2>Subscriptions</h2><b class="num">${fmt(sum(subs.map(r => r.amt)))}/mo</b></div>${subs.map(row).join('') || '<p class="sub small">None found.</p>'}<p class="tiny mute" style="margin:10px 0 0">Tick the ones you'd cancel to see the yearly savings. Many services offer a cheaper plan if you start to cancel.</p></div>
      <div class="card"><div class="hd"><h2>Bills & other repeats</h2><b class="num">${fmt(sum(bills.map(r => r.amt)))}/mo</b></div>${bills.map(row).join('') || '<p class="sub small">None found.</p>'}<p class="tiny mute" style="margin:10px 0 0">Phone, internet and insurance can often be cut 10–25% by calling to ask for a loyalty rate or switching.</p></div></div>`;
}
function calTab(sp, b, months) {
  const k = stab(b ? 'bcalm' : 'pcalm', months[months.length - 1], months), vals = dailyOf(sp, b, k), dIn = vals.length, tot = sum(vals), zero = vals.filter(v => !v).length;
  /* patterns use everyday spending over all months shown, so one month's rent day doesn't skew them */
  const keep = everyday(sp, b), ev = dailyOf(sp, b, k, keep), dow = Array(7).fill(0), cnt = Array(7).fill(0);
  for (const m of months.slice(-3)) dailyOf(sp, b, m, keep).forEach((v, i) => { const w = new Date(+m.slice(0, 4), +m.slice(5, 7) - 1, i + 1).getDay(); dow[w] += v; cnt[w]++; });
  const per = dow.map((v, i) => cnt[i] ? v / cnt[i] : 0), wkend = (per[0] + per[6]) / 2, wkday = avg(per.slice(1, 6)), big = vals.map((v, i) => [i + 1, v]).sort((x, y) => y[1] - x[1])[0], bigE = ev.map((v, i) => [i + 1, v]).sort((x, y) => y[1] - x[1])[0], evTot = sum(ev);
  const pay = {}, payDays = []; if (!b) for (const t of sp.txns) if (mKey(t.date) === k && t.amt > 0 && CATS_P[t.cat] === 'inc' && t.amt > 300) { pay[+t.date.slice(8, 10)] = 'payday'; payDays.push(+t.date.slice(8, 10)); }
  let after = 0, aN = 0, other = 0, oN = 0; if (payDays.length) ev.forEach((v, i) => { const d = i + 1, near = payDays.some(p => d >= p && d <= p + 2); if (near) { after += v; aN++; } else { other += v; oN++; } });
  const pe = aN && oN ? (after / aN) / ((other / oN) || 1) : null;
  return `${seg('data-st', (b ? 'bcalm' : 'pcalm') + ':' + k, months.slice(-6).map(m => [(b ? 'bcalm' : 'pcalm') + ':' + m, MON[+m.slice(5) - 1]]))}
    <div class="grid g21 mt"><div class="card"><div class="hd"><h2>${mName(k)}</h2><b class="num">${fmt(tot)}</b></div>${calHeat(k, vals, pay)}<p class="tiny mute" style="margin:8px 0 0">Darker = more spent that day${b ? '' : '. Outlined days are paydays'}.</p></div>
      <div class="card"><h2>What the calendar shows</h2><div class="ckrows" style="margin-top:8px">
        <div><span>${b ? 'Days with no costs' : 'No-spend days'}</span><b class="num">${zero}</b><em>of ${dIn}</em></div>
        <div><span>Biggest day</span><b class="num">${fmt(big[1])}</b><em>${dLabel(k + '-' + String(big[0]).padStart(2, '0'))}</em></div>
        <div><span>Everyday spending</span><b class="num">${fmt(evTot)}</b><em>${fmt(evTot / dIn)} a day, leaving out ${b ? 'rent, payroll and bills' : 'rent and bills'}</em></div>
        ${bigE && bigE[1] > 0 ? `<div><span>Biggest everyday day</span><b class="num">${fmt(bigE[1])}</b><em>${dLabel(k + '-' + String(bigE[0]).padStart(2, '0'))}</em></div>` : ''}
        <div><span>Weekend vs weekday</span><b class="num">${wkday ? (wkend / wkday).toFixed(2) + '×' : '—'}</b><em>everyday spending per day, last 3 months</em></div>
        <div><span>Busiest weekday</span><b class="num">${DOWF[per.indexOf(Math.max(...per))]}</b><em>${fmt(Math.max(...per))} a day on average</em></div>
        ${pe ? `<div><span>Payday effect</span><b class="num ${pe > 1.3 ? 'dn' : ''}">${pe.toFixed(2)}×</b><em>spending in the 3 days after payday</em></div>` : ''}</div>
        <p class="small" style="margin:12px 0 0">${b ? 'Big days are usually payroll, rent and supplier runs. Spreading supplier orders evenly smooths cash.' : pe && pe > 1.3 ? `You spend ${pe.toFixed(1)}× more right after payday. Moving savings out automatically on payday (before you see it) is the most reliable fix.` : wkday && wkend > wkday * 1.4 ? `Weekends run ${(wkend / wkday).toFixed(1)}× weekdays. A weekend spending cap is an easy win.` : `${zero} no-spend days this month. Each extra one is roughly ${fmt(tot / Math.max(1, dIn - zero))} kept.`}</p></div></div>`;
}

/* ---------- BUSINESS ---------- */
function viewSpendB2(X) {
  const { sp, B } = X, tab = stab('bsp', 'over', ['over', 'cats', 'trend', 'vend', 'rec', 'cal']);
  const n = sp.sper === '1' ? 1 : sp.sper === '3' ? 3 : B.months.length, cur = B.months.slice(-n), prev = B.months.length >= 2 * n ? B.months.slice(-2 * n, -n) : null;
  const head = `<div class="ph"><div><div class="eyebrow">Spending · ${n === 1 ? mName(cur[0]) : mLabel(cur[0]) + ' – ' + mLabel(cur[cur.length - 1])}</div><h1>Where the money <em>goes</em></h1></div>${['over', 'cats', 'vend'].includes(tab) ? seg('data-sper', sp.sper, [['1', 'Last month'], ['3', '3 months'], ['all', 'All time']]) : ''}</div>
    ${stabs('bsp', tab, [['over', 'Overview'], ['cats', 'vs. industry'], ['trend', 'Trends'], ['vend', 'Vendors'], ['rec', 'Recurring'], ['cal', 'Calendar']])}`;
  const by = ms => { const set = new Set(ms), o = {}; for (const t of sp.txns) if (set.has(mKey(t.date)) && isSpend(true, t)) o[t.cat] = (o[t.cat] || 0) - t.amt; return o; };
  const cs = by(cur), ps = prev ? by(prev) : null, rev = sum(cur.map(k => B.M[k].revenue)), tot = sum(Object.values(cs)), col = MODEX(true).col;
  const items = Object.entries(cs).sort((a, b) => b[1] - a[1]).map(([c, v]) => [c, v, ps && ps[c] ? v / ps[c] - 1 : null, col(c)]);
  let body = '';
  if (tab === 'over') {
    const fixedC = ['Rent', 'Payroll', 'Software', 'Insurance', 'Utilities', 'Interest expense'], fixed = sum(items.filter(i => fixedC.includes(i[0])).map(i => i[1]));
    const ch = ps ? items.map(([c, v]) => [c, v - (ps[c] || 0) * (n === B.months.length ? 0 : 1)]).filter(x => Math.abs(x[1]) >= 50).sort((a, b) => Math.abs(b[1]) - Math.abs(a[1])).slice(0, 5) : [];
    body = `<div class="grid g12"><div class="card">${donut(donutItems(items), 'Spent')}
      <div class="grid g2" style="gap:10px;margin-top:14px"><div class="mini"><div class="tiny sub">Total spent</div><b class="num">${fmt(tot)}</b><div class="tiny mute">${pct(tot / (rev || 1))} of sales</div></div><div class="mini"><div class="tiny sub">Fixed costs</div><b class="num">${fmt(fixed / n)}/mo</b><div class="tiny mute">${pct(fixed / (tot || 1))} of spending</div></div></div>
      ${ch.length ? `<h4 class="lbl2 mt">Biggest changes vs the period before</h4>${ch.map(([c, d]) => `<div class="r53"><span>${esc(c)}</span><b class="num ${d > 0 ? 'dn' : 'up'}">${d > 0 ? '+' : '−'}${fmt(Math.abs(d))}</b></div>`).join('')}` : ''}</div>
      <div class="card"><div class="hd"><h2>By category</h2><span class="sub small">tap to dig in</span></div>${catRows(items, rev, 'sales')}</div></div>${vendorCard(X)}`;
  } else if (tab === 'cats') {
    const ind = indOf(sp), L6 = B.months.slice(-6), CM = catMonthly(sp, true, L6), rv6 = L6.map(k => B.M[k].revenue);
    body = `<div class="card"><div class="hd"><h2>Each cost vs. a typical ${esc(ind.n.toLowerCase())}</h2><button class="btn ghost" data-go="checkup">Change industry</button></div><div class="cmp">
      ${items.map(([c, v]) => { const s = v / (rev || 1), r = ind.b[c], mx = Math.max(0.5, r ? r[1] * 1.6 : s * 1.4, s * 1.15), st = r ? (s > r[1] + 0.005 ? 'r' : s < r[0] - 0.005 ? 'lo' : 'g') : '';
        const sh = CM[c] ? CM[c].map((x, i) => x / (rv6[i] || 1)) : [];
        return `<div class="cmprow"><div class="ct"><b>${esc(c)}</b><span class="tiny sub">${fmt(v / n)}/mo${r ? ` · typical ${pct(r[0])}–${pct(r[1])}` : ''}</span></div><div class="cbar">${r ? `<s style="left:${(100 * r[0] / mx).toFixed(1)}%;width:${(100 * (r[1] - r[0]) / mx).toFixed(1)}%"></s>` : ''}<i class="${st}" style="left:${Math.min(98, 100 * s / mx).toFixed(1)}%"></i></div><b class="num ${st === 'r' ? 'dn' : ''}">${pct(s, 1)}</b>${sh.length > 1 ? `<span class="hm">${spark(sh, col(c))}</span>` : ''}</div>`; }).join('')}</div>
      <p class="tiny mute" style="margin:12px 0 0">Shaded band = typical range for this industry. Dot = you, as a share of sales. Sparkline = the last 6 months as a share of sales, so you can see whether a cost is creeping up even while sales grow.</p></div>`;
  } else if (tab === 'trend') body = trendsTab(sp, true, B.months.slice(-6), B.months.slice(-6).map(k => B.M[k].revenue));
  else if (tab === 'vend') body = merchTab(sp, true, cur, n) + vendorCard(X);
  else if (tab === 'rec') {
    const R = X.F.recurring.filter(r => r.amt < 0 && !['draw', 'loanout'].includes(CATS_B[r.cat])), m = sum(R.map(r => -r.amt * r.days.length));
    body = `<div class="grid g3 kp3">${[['Recurring bills', String(R.length), 'same payee 3 of the last 4 months'], ['Per month', fmt(m), `${pct(m / (X.K.rev3 || 1))} of sales`], ['Per year', fmt(m * 12), 'committed before you sell anything']].map(([l, v, s]) => `<div class="mini"><div class="tiny sub">${l}</div><b class="num">${v}</b><div class="tiny mute">${s}</div></div>`).join('')}</div>
      <div class="card mt">${R.sort((a, b) => a.amt * a.days.length - b.amt * b.days.length).map(r => `<div class="vrow"><div><b>${esc(r.name)}</b><span class="tiny sub">${esc(r.cat)} · around the ${r.days.map(ord).join(' & ')}</span></div><div class="n"><b class="num">${fmt(-r.amt * r.days.length)}/mo</b><span class="tiny sub">${fmt(-r.amt * r.days.length * 12)}/yr</span></div></div>`).join('')}
      <p class="tiny mute" style="margin:10px 0 0">Software, insurance and phone/internet are worth re-quoting once a year. Card processing can usually be negotiated after 6 months of steady volume.</p></div>`;
  } else body = calTab(sp, true, B.months);
  return head + body;
}
function wireSpendx() {
  const A = (sel, fn) => app.querySelectorAll(sel).forEach(fn), sp = SP();
  A('[data-bud]', i => i.onchange = () => { sp.budgets = sp.budgets || {}; const v = +i.value; if (v > 0) sp.budgets[i.dataset.bud] = v; else delete sp.budgets[i.dataset.bud]; save(); render(); });
  A('[data-budset]', b => b.onclick = () => { sp.budgets = sp.budgets || {}; sp.budgets[b.dataset.budset] = +b.dataset.v; save(); render(); });
  A('[data-act="budauto"]', b => b.onclick = () => { const P = pbooks(sp), CM = catMonthly(sp, false, P.months.slice(-3)); sp.budgets = {}; for (const [c, v] of Object.entries(CM)) if (['need', 'want'].includes(CATS_P[c])) sp.budgets[c] = Math.ceil(avg(v) * (CATS_P[c] === 'want' ? 0.9 : 1) / 10) * 10; save(); render(); toast('Budget built from your last 3 months'); });
  A('[data-act="budclear"]', b => b.onclick = () => { sp.budgets = {}; save(); render(); });
  A('[data-cancel]', i => i.onchange = () => { const s = new Set(sp.cancel || []); i.checked ? s.add(i.dataset.cancel) : s.delete(i.dataset.cancel); sp.cancel = [...s]; save(); render(); });
}
