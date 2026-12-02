/* Ledgerline Strategy Lab: backtests real rules on real daily data (lab-data.js, loaded on demand).
   Every rule only uses information available at the time: monthly signals are taken at the month's last close
   and applied from the next trading day. Costs: leveraged-ETF fee, financing at T-bill + 0.4%, 0.05% per trade. */
let LABD = null, LABLOAD = false; const LABC = new Map();
function labLoad() {
  if (LABD || LABLOAD) return; LABLOAD = true;
  const s = document.createElement('script'); s.src = 'lab-data.js?v=6';
  s.onload = () => { LABD = {}; for (const k of ['spx', 'ndx']) { const o = LAB[k], r = new Float64Array(o.r.split(',').map(v => +v / 10000)), mi = new Int32Array(r.length), [y0, m0] = o.start.split('-').map(Number), off = (y0 - 1950) * 12 + (m0 - 1); let d = 0;
      o.days.forEach((n, j) => { for (let i = 0; i < n; i++) mi[d++] = off + j; }); LABD[k] = { r, mi, last: o.last, off, nm: o.days.length }; } render(); };
  s.onerror = () => { LABLOAD = false; toast('Could not load market data. Check your connection.'); };
  document.head.appendChild(s);
}
const LAB_PRE = [
  { id: 'idx', name: 'Just the index', tag: 'Benchmark', p: { idx: 'spx', lev: 1, filter: 'none', vt: 0 }, how: 'Buy VOO (or any S&P 500 fund) and never sell.' },
  { id: 'trend', name: 'Trend-guarded', tag: 'Smaller crashes', p: { idx: 'spx', lev: 1, filter: 'm10', vt: 0 }, how: 'Last trading day of each month: if the S&P 500 closed above its 10-month average, hold VOO. If below, move to SGOV (T-bills).' },
  { id: 'trend2', name: 'Trend 2×', tag: 'Beat the index', p: { idx: 'spx', lev: 2, filter: 'm10', vt: 0 }, how: 'Same monthly check. Above the 10-month average: hold SSO (2× S&P 500). Below: SGOV.' },
  { id: 'smart', name: 'Smart leverage', tag: 'Best risk-adjusted', p: { idx: 'spx', lev: 2, filter: 'm10', vt: 25 }, how: 'Monthly: if above the 10-month average, size the position so it swings about 25% a year (more SSO in calm markets, less in wild ones, never over 2×); the rest in SGOV. Below the average: all SGOV.' },
  { id: 'max', name: 'Max aggression', tag: 'Chasing 20%', p: { idx: 'spx', lev: 3, filter: 'd200', vt: 0 }, how: 'Daily: S&P above its 200-day average → UPRO (3×). Below → SGOV. Trades about 6 times a year.' },
  { id: 'nq2', name: 'Nasdaq trend 2×', tag: 'Tech tilt', p: { idx: 'ndx', lev: 2, filter: 'm10', vt: 0 }, how: 'Monthly: Nasdaq-100 above its 10-month average → QLD (2× Nasdaq-100). Below → SGOV.' }
];
const LAB_ERAS = [[1950, 1972, 'Post-war boom'], [1973, 1982, '70s stagflation'], [1983, 1999, '80s–90s bull'], [2000, 2012, 'Lost decade'], [2013, 2026, 'Recent']];
function labSim(p) {
  const key = JSON.stringify(p); if (LABC.has(key)) return LABC.get(key);
  const D = LABD[p.idx], r = D.r, mi = D.mi, N = r.length, y0 = p.from || 0, y1 = p.to || 9999;
  const fee = (e) => Math.max(0, Math.min(1, e - 1)) * 0.009 / 252, rfD = m => (LAB.rf[Math.min(m, LAB.rf.length - 1)] || 0) / 100 / 252, divD = m => p.idx === 'ndx' ? 0.007 / 252 : (LAB.dy[Math.min(m, LAB.dy.length - 1)] || 0) / 100 / 252;
  let price = 1, E = 0, sig = p.filter === 'none' ? 1 : 0, L = p.lev; const me = [], p200 = [], rets20 = [];
  let v = 1, bh = 1, peak = 1, dd = 0, peakB = 1, ddB = 0, sw = 0, started = false;
  const yr = {}, mo = {}, eq = [], first = { y: null };
  for (let d = 0; d < N; d++) {
    const m = mi[d], year = 1950 + Math.floor(m / 12), rt = r[d] + divD(m), rf = rfD(m);
    // decide exposure for today from yesterday's info (already in sig/L)
    const target = (p.filter === 'none' ? 1 : sig) * L;
    if (year >= y0 && year <= y1) {
      if (!started) { started = true; first.y = year; E = target; }
      if (Math.abs(target - E) > 1e-9) { sw += Math.abs(target - E) > 0.3 ? 1 : 0; v *= 1 - 0.0005 * Math.abs(target - E); E = target; }
      const day = E * rt - Math.max(0, E - 1) * (rf + 0.004 / 252) + Math.max(0, 1 - E) * rf - fee(E);
      v *= 1 + day; bh *= 1 + rt;
      peak = Math.max(peak, v); dd = Math.min(dd, v / peak - 1); peakB = Math.max(peakB, bh); ddB = Math.min(ddB, bh / peakB - 1);
      (yr[year] = yr[year] || { s: 1, b: 1 }); yr[year].s *= 1 + day; yr[year].b *= 1 + rt;
      (mo[m] = mo[m] || { s: 1, b: 1, e: 0 }); mo[m].s *= 1 + day; mo[m].b *= 1 + rt; mo[m].e = E;
    }
    // update signals at today's close
    price *= 1 + r[d]; rets20.push(r[d]); if (rets20.length > 20) rets20.shift();
    if (p.filter === 'd200') { p200.push(price); if (p200.length > 200) p200.shift(); sig = p200.length === 200 && price > p200.reduce((a, b) => a + b) / 200 ? 1 : 0; }
    const monthEnd = d === N - 1 || mi[d + 1] !== m;
    if (monthEnd) {
      if (year >= y0 && year <= y1) eq.push([m, v, bh]);
      me.push(price); if (me.length > 10) me.shift();
      if (p.filter === 'm10') sig = me.length === 10 && price > me.reduce((a, b) => a + b) / 10 ? 1 : 0;
      if (p.vt) { const mu = rets20.reduce((a, b) => a + b) / rets20.length, sd = Math.sqrt(rets20.reduce((a, b) => a + (b - mu) ** 2, 0) / (rets20.length - 1)) * Math.sqrt(252); L = Math.round(Math.min(p.lev, (p.vt / 100) / Math.max(sd, 1e-4)) * 10) / 10; }
    }
  }
  const ms = Object.keys(mo).map(Number).sort((a, b) => a - b), yrs = Object.keys(yr).map(Number), n = ms.length / 12;
  const mrets = ms.map(k => mo[k].s - 1), mean = mrets.reduce((a, b) => a + b, 0) / mrets.length, sd = Math.sqrt(mrets.reduce((a, b) => a + (b - mean) ** 2, 0) / (mrets.length - 1)) * Math.sqrt(12);
  let w12 = 0; for (let i = 11; i < ms.length; i++) { let g = 1; for (let k = i - 11; k <= i; k++) g *= mo[ms[k]].s; w12 = Math.min(w12, g - 1); }
  const yrList = yrs.map(y => [y, yr[y].s - 1, yr[y].b - 1]), full = yrList.filter(([y]) => y < 2026 || (p.idx === 'spx' && y === 2026));
  const res = { p, cagr: Math.pow(v, 1 / n) - 1, cagrB: Math.pow(bh, 1 / n) - 1, vol: sd, dd, ddB, w12, years: n, sw: sw / n, v, bh,
    posM: mrets.filter(x => x > 0).length / mrets.length, avgM: mean, beatY: full.filter(y => y[1] > y[2]).length / Math.max(1, full.length), yrList, mo, ms, eq,
    worstY: yrList.reduce((a, b) => b[1] < a[1] ? b : a, [0, 9]), bestY: yrList.reduce((a, b) => b[1] > a[1] ? b : a, [0, -9]),
    now: { E: (p.filter === 'none' ? 1 : sig) * L, sig, L, date: D.last }, first: first.y, last: 1950 + Math.floor(mi[N - 1] / 12) };
  LABC.set(key, res); return res;
}
/* log-scale growth chart (strategy vs index) and drawdown chart */
function labChart(R) {
  const W = 640, H = 240, pl = 54, pr = 12, pt = 12, pb = 24, iw = W - pl - pr, ih = H - pt - pb, pts = R.eq, n = pts.length; if (n < 2) return '';
  const lv = pts.flatMap(q => [Math.log10(q[1]), Math.log10(q[2])]), lo = Math.floor(Math.min(0, ...lv)), hi = Math.ceil(Math.max(...lv));
  const X = i => pl + iw * i / (n - 1), Y = l => pt + ih * (hi - l) / Math.max(1e-9, hi - lo);
  let g = ''; for (let l = lo; l <= hi; l++) g += `<line x1="${pl}" x2="${W - pr}" y1="${Y(l)}" y2="${Y(l)}" style="stroke:var(--line)" stroke-dasharray="2 3"/><text x="${pl - 8}" y="${Y(l) + 4}" text-anchor="end">${fmt(10000 * 10 ** l, { short: 1 })}</text>`;
  const step = n > 300 ? 120 : n > 120 ? 60 : 24; pts.forEach((q, i) => { if (q[0] % step === 0) g += `<text x="${X(i)}" y="${H - 6}" text-anchor="middle">${1950 + q[0] / 12}</text>`; });
  const path = k => pts.map((q, i) => (i ? 'L' : 'M') + X(i).toFixed(1) + ',' + Y(Math.log10(q[k])).toFixed(1)).join('');
  return `<svg class="ch" viewBox="0 0 ${W} ${H}" role="img" aria-label="Growth of $10,000, log scale">${g}<path d="${path(2)}" fill="none" style="stroke:var(--mute)" stroke-width="1.8"/><path d="${path(1)}" fill="none" style="stroke:var(--ai)" stroke-width="2.4" class="ln" pathLength="1"/></svg>`;
}
function labDD(R) {
  const W = 640, H = 120, pl = 54, pr = 12, pt = 8, pb = 8, iw = W - pl - pr, ih = H - pt - pb, pts = R.eq, n = pts.length; let pk = 0, pkB = 0;
  const d = pts.map(q => { pk = Math.max(pk, q[1]); pkB = Math.max(pkB, q[2]); return [q[1] / pk - 1, q[2] / pkB - 1]; }), lo = Math.min(-0.1, ...d.flat());
  const X = i => pl + iw * i / (n - 1), Y = v => pt + ih * v / lo, path = k => 'M' + pl + ',' + pt + d.map((q, i) => 'L' + X(i).toFixed(1) + ',' + Y(q[k]).toFixed(1)).join('') + `L${W - pr},${pt}Z`;
  return `<svg class="ch" viewBox="0 0 ${W} ${H}" role="img" aria-label="Drawdowns"><text x="${pl - 8}" y="${pt + 4}" text-anchor="end">0%</text><text x="${pl - 8}" y="${H - pb}" text-anchor="end">${pct(lo, 0)}</text><path d="${path(1)}" style="fill:var(--mute);opacity:.18"/><path d="${path(0)}" style="fill:var(--neg);opacity:.35"/></svg>`;
}
const labHeat = v => { const a = Math.min(1, Math.abs(v) / 0.08); return v >= 0 ? `background:rgba(19,184,134,${(0.12 + a * 0.6).toFixed(2)})` : `background:rgba(239,68,103,${(0.12 + a * 0.6).toFixed(2)})`; };
function viewLab(X) {
  const iv = S.p.inv; if (!LABD) { labLoad(); return `<div class="card mt"><div class="empty" style="padding:30px"><div class="ic">${I('grow')}</div><h2 style="font-size:20px">Loading 77 years of daily market data…</h2><p class="small">S&amp;P 500 since 1950, Nasdaq-100 since 1985.</p></div></div>`; }
  const lp = Object.assign({ idx: 'spx', lev: 2, filter: 'm10', vt: 0, from: 0, to: 0, start: 10000, mo: +S.p.grow.mo || 200 }, iv.lab || {}); iv.lab = lp;
  const P = { idx: lp.idx, lev: +lp.lev, filter: lp.filter, vt: +lp.vt, from: +lp.from || 0, to: +lp.to || 0 }, R = labSim(P), idxName = lp.idx === 'ndx' ? 'Nasdaq-100' : 'S&P 500';
  const pre = LAB_PRE.map(x => ({ x, R: labSim(Object.assign({}, x.p, { from: 0, to: 0 })) })), sel = LAB_PRE.find(x => ['idx', 'lev', 'filter', 'vt'].every(k => String(x.p[k]) === String(P[k])));
  // ending money with contributions (monthly deposits into the strategy, using monthly returns)
  let vs = +lp.start || 0, vb = vs; for (const k of R.ms) { vs = vs * R.mo[k].s + (+lp.mo || 0); vb = vb * R.mo[k].b + (+lp.mo || 0); }
  const eras = LAB_ERAS.map(([a, b, n]) => { const E = labSim(Object.assign({}, P, { from: a, to: b })); return E.years > 0.5 && E.first ? [n, `${a}–${Math.min(b, E.last)}`, E] : null; }).filter(Boolean);
  const lostEra = eras.find(e => e[0] === 'Lost decade'), beatEras = eras.filter(e => e[2].cagr > e[2].cagrB).length;
  const E = R.now.E, sigTxt = P.filter === 'none' ? `Always ${E}× invested.` : R.now.sig ? `<b class="up">IN</b>: ${idxName} is above its ${P.filter === 'm10' ? '10-month' : '200-day'} average, so the rule holds <b>${E.toFixed(1)}×</b>.` : `<b class="dn">OUT</b>: ${idxName} is below its ${P.filter === 'm10' ? '10-month' : '200-day'} average, so the rule is in T-bills.`;
  const verdict = R.cagr > R.cagrB + 0.01 && R.dd >= R.ddB - 0.01 ? ['g', 'Beat the index with smaller crashes'] : R.cagr > R.cagrB + 0.01 && R.dd >= R.ddB - 0.06 ? ['g', 'Beat the index with similar-size crashes'] : R.cagr > R.cagrB + 0.01 ? ['w', 'Beat the index, but with bigger crashes'] : R.dd > R.ddB + 0.1 ? ['g', 'Similar or lower return, much smaller crashes'] : ['r', "Didn't beat simply holding the index"];
  const yrsRows = R.yrList.slice().reverse();
  const heatYears = [...new Set(R.ms.map(k => 1950 + Math.floor(k / 12)))].slice(-12).reverse();
  const tick = (k, v, label) => `<button data-labp="${k}" data-v="${v}" class="${String(lp[k]) === String(v) ? 'on' : ''}">${label}</button>`;
  return `<div class="card mt plan"><div class="hd"><h2>${I('grow')} Can anything beat the market? I tested it.</h2><span class="pill ai">${R.first ? '' : ''}Real daily data since 1950</span></div>
    <p class="small" style="margin:0 0 12px">I ran well-known rules from published research on <b>every trading day of the S&amp;P 500 since 1950</b> and the Nasdaq-100 since 1985, with fees, financing and trading costs included. Rules only use information available at the time. Here's what actually held up.</p>
    <div class="ports">${pre.map(({ x, R: Q }) => `<button class="port ${sel && sel.id === x.id ? 'on' : ''}" data-labpre="${x.id}"><div class="row" style="justify-content:space-between;gap:6px"><b>${x.name}</b><span class="pill ${x.id === 'smart' || x.id === 'trend2' ? 'g' : x.id === 'max' ? 'r' : ''}">${x.tag}</span></div>
      <div class="row" style="gap:16px;align-items:baseline"><div><div class="num" style="font:800 24px 'Plus Jakarta Sans'">${pct(Q.cagr, 1)}</div><span class="tiny sub">per year</span></div><div><div class="num dn" style="font:800 18px 'Plus Jakarta Sans'">${pct(Q.dd, 0)}</div><span class="tiny sub">worst drop</span></div><div><div class="num" style="font:800 18px 'Plus Jakarta Sans'">${pct(Q.beatY, 0)}</div><span class="tiny sub">yrs beat index</span></div></div>
      <div class="tiny sub">${x.p.idx === 'ndx' ? 'Nasdaq-100 1985–2024' : 'S&amp;P 500 1950–2026'} · index did ${pct(Q.cagrB, 1)}/yr, ${pct(Q.ddB, 0)}</div></button>`).join('')}</div>
    <div class="verdict ${R.cagr >= 0.2 ? 'w' : 'g'}" style="margin:14px 0 0"><div><div class="big" style="font-size:16px">The honest answer on 20% a year</div><p class="small" style="margin:6px 0 0">Since 1950, <b>nothing earned 20%+ without leverage</b>, and every leveraged version that got there had a crash of 70% or worse and <b>lost money from 2000 to 2012</b>. What did work, in every era: a <b>trend filter</b> (cuts crashes roughly in half) and <b>moderate leverage only while the trend is up</b>, which beat the S&amp;P by about 2–3% a year with crashes about the size of the index's own. That's the real, repeatable edge. Anyone promising 20% a year reliably is selling something.</p></div></div></div>

  <div class="grid g21 mt top"><div class="card"><div class="hd"><h2>Build and test your own</h2>${sel ? `<span class="pill ai">${sel.name}</span>` : '<span class="pill">Custom</span>'}</div>
    <div class="labctl">
      <div><div class="lbl2">Market</div><div class="seg">${tick('idx', 'spx', 'S&amp;P 500')}${tick('idx', 'ndx', 'Nasdaq-100')}</div></div>
      <div><div class="lbl2">Leverage</div><div class="seg">${tick('lev', 1, '1× (VOO/QQQ)')}${tick('lev', 2, '2× (SSO/QLD)')}${tick('lev', 3, '3× (UPRO/TQQQ)')}</div></div>
      <div><div class="lbl2">Trend filter: get out when the market's falling</div><div class="seg">${tick('filter', 'none', 'Off')}${tick('filter', 'm10', '10-month avg')}${tick('filter', 'd200', '200-day avg')}</div></div>
      <div><div class="lbl2">Volatility targeting: hold less when markets get wild</div><div class="seg">${tick('vt', 0, 'Off')}${tick('vt', 15, '15%')}${tick('vt', 20, '20%')}${tick('vt', 25, '25%')}${tick('vt', 30, '30%')}</div></div>
      <div><div class="lbl2">Years</div><div class="seg">${tick('from', 0, 'All')}${[1973, 2000, 2007, 2013].map(y => tick('from', y, 'From ' + y)).join('')}</div></div>
    </div>
    <div class="grid g3" style="gap:10px;margin-top:16px">${[['Per year', pct(R.cagr, 1), R.cagr >= R.cagrB ? 'up' : 'dn', `${idxName}: ${pct(R.cagrB, 1)}`], ['Worst drop', pct(R.dd, 0), 'dn', `${idxName}: ${pct(R.ddB, 0)}`], ['Worst 12 months', pct(R.w12, 0), 'dn', `${pct(R.posM, 0)} of months positive`], ['Avg. month', (R.avgM >= 0 ? '+' : '') + pct(R.avgM, 2), '', `swings ~${pct(R.vol, 0)}/yr`], ['Beat the index', pct(R.beatY, 0), '', 'of calendar years'], ['Trades', R.sw < 0.5 ? 'rarely' : `~${R.sw.toFixed(1)}/yr`, '', P.filter === 'm10' ? 'checked monthly' : P.filter === 'd200' ? 'checked daily' : P.vt ? 'resized monthly' : 'buy and hold']].map(([l, v, c, s]) => `<div class="mini"><div class="tiny sub">${l}</div><b class="num ${c}">${v}</b><div class="tiny mute">${s}</div></div>`).join('')}</div>
    <div class="lbl2" style="margin-top:18px">Growth of $10,000 (log scale) · <span style="color:var(--ai)">strategy</span> vs <span class="mute">${idxName}</span></div>${labChart(R)}
    <div class="lbl2">Drawdowns: how far below the last peak</div>${labDD(R)}</div>
  <div class="card" style="position:sticky;top:20px"><div class="verdict ${verdict[0]}" style="margin:0 0 12px"><div><div class="big" style="font-size:16px">${verdict[1]}</div><p class="small" style="margin:6px 0 0">${pct(R.cagr, 1)}/yr vs ${pct(R.cagrB, 1)} for the ${idxName}, worst drop ${pct(R.dd, 0)} vs ${pct(R.ddB, 0)}. Beat the index in ${beatEras} of ${eras.length} market eras.${lostEra ? ` In the 2000–2012 lost decade: ${pct(lostEra[2].cagr, 1)}/yr vs ${pct(lostEra[2].cagrB, 1)}.` : ''}</p></div></div>
    <div class="lbl2">Signal as of ${R.now.date}</div><p class="small" style="margin:0 0 12px">${sigTxt} <span class="tiny mute">Data ends ${R.now.date}; check the current chart before acting.</span></p>
    <div class="lbl2">With your money</div><p class="small" style="margin:0 0 12px">Starting with <input type="number" class="inl" data-labn="start" value="${lp.start}" step="1000" aria-label="Starting amount"> and adding <input type="number" class="inl" data-labn="mo" value="${lp.mo}" step="50" aria-label="Monthly amount">/mo from ${R.first}: <b>${fmt(vs, { short: 1 })}</b> with this rule vs <b>${fmt(vb, { short: 1 })}</b> in the plain index. <span class="tiny mute">(Not adjusted for inflation.)</span></p>
    <div class="lbl2">How to run it</div><p class="small" style="margin:0 0 12px">${sel ? sel.how : `Hold ${P.lev === 1 ? (lp.idx === 'ndx' ? 'QQQ' : 'VOO') : P.lev === 2 ? (lp.idx === 'ndx' ? 'QLD' : 'SSO') : (lp.idx === 'ndx' ? 'TQQQ' : 'UPRO')} when the rule is in, SGOV when out.`} Do it in a <b>Roth IRA or 401(k) brokerage window</b>: every switch is a taxable sale in a regular account.</p>
    <div class="lbl2">Know the risks</div><ul class="small" style="margin:0;padding-left:18px"><li>2× and 3× funds only exist since 2006–2010; earlier years are simulated from the index with their fees and financing.</li><li>Trend rules get "whipsawed": sell, then buy back higher. Expect several false alarms per decade.</li><li>Leveraged funds reset daily; in choppy markets they lose value even if the index is flat. That's included here.</li><li>Past patterns can stop working once widely known. Size it so a −50% year wouldn't change your life.</li></ul></div></div>

  <div class="grid g2 mt top"><div class="card"><div class="hd"><h2>Every market era</h2><span class="pill">${idxName}</span></div>
    <div class="scroll"><table><tr><th>Era</th><th class="n">Strategy</th><th class="n">Index</th><th class="n">Worst drop</th></tr>${eras.map(([n, y, E]) => `<tr><td><b>${n}</b> <span class="tiny sub">${y}</span></td><td class="n ${E.cagr >= E.cagrB ? 'up' : 'dn'}"><b>${pct(E.cagr, 1)}</b></td><td class="n">${pct(E.cagrB, 1)}</td><td class="n dn">${pct(E.dd, 0)} <span class="tiny sub">vs ${pct(E.ddB, 0)}</span></td></tr>`).join('')}</table></div>
    <p class="tiny mute" style="margin:10px 0 0">A rule that only works in one era is luck. Look for one that holds up in most of them, especially 1973–82 and 2000–12.</p></div>
  <div class="card"><div class="hd"><h2>Month by month</h2><span class="pill">last ${heatYears.length} years</span></div>
    <div class="scroll"><table class="heat"><tr><th></th>${MON.map(m => `<th>${m[0]}</th>`).join('')}<th class="n">Year</th></tr>${heatYears.map(y => { const row = R.yrList.find(q => q[0] === y); return `<tr><td><b>${y}</b></td>${MON.map((_, j) => { const k = (y - 1950) * 12 + j, c = R.mo[k]; return c ? `<td style="${labHeat(c.s - 1)}" title="${MON[j]} ${y}: ${pct(c.s - 1, 1)} (index ${pct(c.b - 1, 1)})${c.e === 0 ? ' · in T-bills' : ''}">${c.e === 0 ? '·' : Math.round((c.s - 1) * 100)}</td>` : '<td></td>'; }).join('')}<td class="n ${row && row[1] >= 0 ? 'up' : 'dn'}"><b>${row ? pct(row[1], 0) : ''}</b></td></tr>`; }).join('')}</table></div>
    <p class="tiny mute" style="margin:10px 0 0">Numbers are % gain that month; "·" means the rule was in T-bills. Hover or tap a cell for the index's return.</p></div></div>
  <div class="card mt"><div class="hd"><h2>Every calendar year</h2><span class="pill">${R.yrList.length} years</span></div>
    <div class="yrs">${yrsRows.map(([y, s, b]) => `<div class="yr" title="${y}: strategy ${pct(s, 1)}, index ${pct(b, 1)}"><span>${y}</span><i style="${labHeat(s / 3)}">${pct(s, 0)}</i><em>${pct(b, 0)}</em></div>`).join('')}</div>
    <p class="tiny mute" style="margin:10px 0 0">Top number: the strategy. Bottom: the ${idxName}. Sources: S&amp;P 500 daily closes 1950–2026 with dividends from Robert Shiller's data; Nasdaq-100 daily closes 1985–2024; 3-month T-bill rates (Federal Reserve). Research behind the rules: Faber (2007) on 10-month trend filters, Gayed &amp; Bilello (2016) "Leverage for the Long Run", Moreira &amp; Muir (2017) on volatility targeting. Educational, not advice.</p></div>`;
}
function wireLab() {
  const iv = S.p.inv, A = (sel, fn) => app.querySelectorAll(sel).forEach(fn);
  A('[data-labpre]', b => b.onclick = () => { const x = LAB_PRE.find(q => q.id === b.dataset.labpre); iv.lab = Object.assign({}, iv.lab, x.p); save(); liveRender(); });
  A('[data-labp]', b => b.onclick = () => { const k = b.dataset.labp, v = b.dataset.v; iv.lab[k] = isNaN(+v) ? v : +v; save(); liveRender(); });
  A('[data-labn]', i => i.oninput = () => { iv.lab[i.dataset.labn] = +i.value || 0; save(); liveRender(); });
}
