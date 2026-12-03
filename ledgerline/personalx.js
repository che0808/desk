/* Ledgerline personal analysis: 30-day cash forecast with safe-to-spend, why this month was different, unusual charges and price hikes. */

/* paychecks and other repeating income: project their next dates from the usual spacing */
function paydaysP(sp) {
  const inc = sp.txns.filter(t => t.amt > 0 && CATS_P[t.cat] === 'inc'); if (!inc.length) return [];
  const last = inc[inc.length - 1].date, from = addDays(last, -75), by = {};
  for (const t of inc) if (t.date > from) (by[merchantKey(t.desc)] = by[merchantKey(t.desc)] || []).push(t);
  const out = [];
  for (const arr of Object.values(by)) { if (arr.length < 2) continue;
    const gaps = arr.slice(1).map((t, i) => (Date.parse(t.date) - Date.parse(arr[i].date)) / 864e5).sort((a, b) => a - b), gap = gaps[Math.floor(gaps.length / 2)];
    if (gap < 5 || gap > 35) continue;
    const step = gap <= 9 ? 7 : gap <= 16 ? 14 : gap <= 20 ? 15 : 30, amt = avg(arr.slice(-3).map(t => t.amt));
    out.push({ name: pretty(arr[arr.length - 1].desc), last: arr[arr.length - 1].date, step, amt, per: step === 7 ? 'weekly' : step === 14 ? 'every 2 weeks' : step === 15 ? 'twice a month' : 'monthly' }); }
  return out.sort((a, b) => b.amt - a.amt);
}
function forecastP(X) {
  const { sp, A } = X; if (!X.P || !A.has) return null;
  const t0 = X.asOf || todayISO(), pays = paydaysP(sp), bills = billsP(sp, A, 30, X.asOf), rec = new Set(recurringP(sp).map(r => r.k));
  const tx = sp.txns, end = tx[tx.length - 1].date, from = addDays(end, -60);
  const flex = sum(tx.filter(t => t.date > from && t.amt < 0 && ['need', 'want', 'unc'].includes(CATS_P[t.cat] || 'unc') && !rec.has(merchantKey(t.desc) + '|' + t.cat)).map(t => -t.amt)) / 60;
  const chk = sum(sp.accts.filter(a => a.type === 'Checking').map(a => +a.bal || 0)), start = chk || A.cash, days = []; let bal = start;
  const payOn = d => pays.filter(p => { let x = p.last; while (x < d) x = addDays(x, p.step); return x === d; });
  let fixedBal = start, fixedMin = start;
  for (let i = 1; i <= 30; i++) { const d = addDays(t0, i), pin = payOn(d), bout = bills.filter(b => b.date === d), dn = sum(pin.map(p => p.amt)) - sum(bout.map(b => b.amt));
    bal += dn - flex; fixedBal += dn; fixedMin = Math.min(fixedMin, fixedBal); days.push({ d, bal, pin, bout }); }
  const low = days.reduce((m, x) => x.bal < m.bal ? x : m, days[0]), next = days.find(x => x.pin.length);
  const before = next ? days.filter(x => x.d < next.d) : days, billsBefore = sum(before.flatMap(x => x.bout).map(b => b.amt));
  const nDays = next ? Math.max(1, before.length + 1) : 30, buffer = 100, safe = Math.max(0, Math.min(start - billsBefore, fixedMin) - buffer), perDay = safe / nDays;
  return { start, chk: !!chk, days, low, next, flex, safe, perDay, nDays, billsBefore, pays, end: days[days.length - 1].bal };
}
/* Self-test on YOUR history: pretend it's 30–90 days ago, forecast the next 30 days, compare with what really happened. */
function fcCheckP(sp) {
  const tx = sp.txns; if (tx.length < 40) return null; const end = tx[tx.length - 1].date, key = tx.length + end + sp.accts.length; if (fcCheckP.k === key) return fcCheckP.v;
  const ty = t => CATS_P[t.cat] || 'unc', out = [];
  for (const back of [30, 45, 60, 75, 90]) { const D = addDays(end, -back); if (D < addDays(tx[0].date, 60)) continue;
    const s2 = Object.assign({}, sp, { txns: tx.filter(t => t.date <= D) }), F = forecastP({ sp: s2, A: acctTotals(s2), P: pbooks(s2), asOf: D }); if (!F) continue;
    const win = tx.filter(t => t.date > D && t.date <= addDays(D, 30)), act = sum(win.filter(t => ty(t) === 'inc' || ['need', 'want', 'debt'].includes(ty(t)) || ty(t) === 'unc').map(t => t.amt));
    const spent = -sum(win.filter(t => ['need', 'want', 'debt'].includes(ty(t)) || (ty(t) === 'unc' && t.amt < 0)).map(t => t.amt));
    out.push({ D, pred: F.end - F.start, act, err: Math.abs(F.end - F.start - act), spent }); }
  const v = out.length >= 2 ? { n: out.length, med: median(out.map(o => o.err)), spent: avg(out.map(o => o.spent)), out } : null;
  fcCheckP.k = key; return fcCheckP.v = v;
}
function forecastCardP(X) {
  const F = forecastP(X); if (!F) return '';
  const t = Date.parse(todayISO()), pts = [[t, F.start]].concat(F.days.map(x => [Date.parse(x.d), x.bal]));
  const chart = lineChart({ series: [{ pts, col: 'var(--ai)', area: true }], xl: [0, 10, 20, 30].map(i => { const d = addDays(todayISO(), i); return [Date.parse(d), dLabel(d)]; }), refs: [{ y: 0, label: '$0', col: 'var(--neg)' }], label: 'Projected balance, next 30 days' });
  const warn = F.low.bal < 0, tight = !warn && F.low.bal < 200;
  return `<div class="grid g21 mt"><div class="card"><div class="hd"><h2>Next 30 days</h2><span class="sub small">${F.chk ? 'Checking' : 'Cash'} balance, projected</span></div>${chart}
    <p class="small" style="margin:10px 0 0">${warn ? `<b class="dn">Heads up:</b> at your usual pace, ${F.chk ? 'checking' : 'cash'} dips to <b class="dn">${fmt(F.low.bal)}</b> around ${dLabel(F.low.d)}. Move money in before then or hold off on extras; an overdraft fee usually costs about $35.` : tight ? `It gets tight around ${dLabel(F.low.d)} (low of ${fmt(F.low.bal)}). Keep extras small until payday.` : `Lowest point: <b>${fmt(F.low.bal)}</b> around ${dLabel(F.low.d)}. You're covered.`} Includes ${F.pays.length ? F.pays.map(p => `${esc(p.name)} (${p.per}, ~${fmt(p.amt)})`).join(', ') : 'no regular income I could find'}, your bills, and about ${fmt(F.flex)} a day of everyday spending.</p></div>
    <div class="card safe"><div class="lbl2">Safe to spend</div><div class="big num ${F.perDay < 15 ? 'dn' : ''}">${fmt(F.perDay)}<span class="sub small" style="font-weight:600"> / day</span></div>
      <p class="small" style="margin:6px 0 12px">${F.next ? `Until your next paycheck on <b>${dLabel(F.next.d)}</b> (${F.nDays} days): ${fmt(F.safe)} after ${fmt(F.billsBefore)} of bills, a $100 cushion, and making sure every bill in the next 30 days still clears.` : `For the next 30 days: ${fmt(F.safe)} after bills and a $100 cushion.`}</p>
      ${(() => { const C = fcCheckP(X.sp); return C ? `<p class="tiny mute" style="margin:0 0 10px">Tested on your own history: from ${C.n} past dates, this forecast's 30-day result was typically off by ${fmt(C.med)} (about ${pct(C.med / (C.spent || 1))} of a month's spending).</p>` : ''; })()}<div class="ckrows"><div><span>Everyday spending pace</span><b class="num">${fmt(F.flex)}/day</b><em>last 60 days, excluding bills</em></div><div><span>In 30 days</span><b class="num ${F.end < F.start ? 'dn' : 'up'}">${fmt(F.end)}</b><em>${F.end >= F.start ? '+' : ''}${fmt(F.end - F.start)} vs today</em></div></div></div></div>`;
}

/* why this month was different: change in what you kept, broken down */
function bridgeP(sp, P) {
  if (!P || !P.pk) return null; const m = P.M[P.k], p = P.M[P.pk], D = [];
  if (Math.abs(m.inc - p.inc) >= 1) D.push({ l: 'Income', v: m.inc - p.inc, why: `${fmt(m.inc)} vs ${fmt(p.inc)}${(() => { const c = (k) => sp.txns.filter(t => mKey(t.date) === k && t.amt > 0 && CATS_P[t.cat] === 'inc' && /payroll|direct dep|salary/i.test(t.desc)).length, a = c(P.k), b = c(P.pk); return a !== b ? `. ${mName(P.k)} had ${a} paychecks vs ${b}` : ''; })()}.` });
  const cs = new Set(Object.keys(m.cats).concat(Object.keys(p.cats)).filter(c => ['need', 'want', 'debt', 'unc'].includes(CATS_P[c] || 'unc')));
  for (const c of cs) { const a = -Math.min(0, m.cats[c] || 0), b = -Math.min(0, p.cats[c] || 0); if (Math.abs(a - b) >= 1) D.push({ l: c, v: -(a - b), why: `${fmt(a)} vs ${fmt(b)}.` }); }
  D.sort((a, b) => Math.abs(b.v) - Math.abs(a.v));
  const big = D.slice(0, 6), rest = sum(D.slice(6).map(d => d.v)); if (Math.abs(rest) >= 1) big.push({ l: 'Everything else', v: rest, why: 'Smaller changes.' });
  return { k: P.k, pk: P.pk, from: p.kept, to: m.kept, d: m.kept - p.kept, D: big };
}

/* unusual charges and price hikes */
function oddP(sp, P) {
  if (!P) return { odd: [], hikes: [] };
  const last = P.k, by = {}; for (const t of sp.txns) if (t.amt < 0 && ['need', 'want', 'unc'].includes(CATS_P[t.cat] || 'unc')) (by[merchantKey(t.desc)] = by[merchantKey(t.desc)] || []).push(t);
  const odd = [], hikes = [];
  for (const t of sp.txns) { if (t.amt >= 0 || mKey(t.date) !== last || -t.amt < 75 || !['need', 'want', 'unc'].includes(CATS_P[t.cat] || 'unc')) continue;
    const hist = (by[merchantKey(t.desc)] || []).filter(x => mKey(x.date) < last).map(x => -x.amt).sort((a, b) => a - b), med = hist.length ? hist[Math.floor(hist.length / 2)] : null;
    if (!hist.length && -t.amt >= 100) odd.push({ t, why: 'First time paying this merchant.' }); else if (med && -t.amt > 2.2 * med && -t.amt - med >= 40) odd.push({ t, why: `${(-t.amt / med).toFixed(1)}× your usual ${fmt(med)}.` }); }
  for (const r of recurringP(sp)) { const arr = (by[r.k.split('|')[0]] || []).filter(t => t.cat === r.cat); if (arr.length < 2) continue;
    const prev = arr.slice(0, -1).slice(-3).map(t => -t.amt), a = prev[prev.length - 1], b = -arr[arr.length - 1].amt; if (prev.length < 2 || Math.max(...prev) - Math.min(...prev) > 0.01 * a) continue; if (b > a * 1.03 && b - a >= 0.5) hikes.push({ name: r.name, from: a, to: b, yr: (b - a) * 12 }); }
  return { odd: odd.sort((a, b) => a.t.amt - b.t.amt).slice(0, 5), hikes };
}
function spendInsightsP(X) {
  const { sp, P } = X; if (!P || !P.pk) return '';
  const Br = bridgeP(sp, P), O = oddP(sp, P);
  return `<div class="grid g2 mt" style="align-items:start"><div class="card"><div class="hd"><h2>Why ${mName(P.k)} was different</h2><span class="sub small">vs ${mName(P.pk)}</span></div>${bridgeView(Br, false, 'What you kept')}</div>
    <div class="card"><div class="hd"><h2>${I('bolt')} Worth a second look</h2>${O.odd.length + O.hikes.length ? `<span class="pill w">${O.odd.length + O.hikes.length}</span>` : '<span class="pill g">All normal</span>'}</div>
    ${O.hikes.map(h => `<div class="vrow"><div><b>${esc(h.name)} raised its price</b><span class="tiny sub">${fmt2(h.from)} → ${fmt2(h.to)}. Check for a cheaper plan or cancel.</span></div><div class="n"><b class="num dn">+${fmt2(h.yr)}</b><span class="tiny sub">a year</span></div></div>`).join('')}
    ${O.odd.map(o => `<div class="vrow"><div><b>${esc(pretty(o.t.desc))}</b><span class="tiny sub">${dLabel(o.t.date)} · ${esc(o.t.cat)} · ${o.why}</span></div><div class="n"><b class="num">${fmt(-o.t.amt)}</b></div></div>`).join('')}
    ${O.odd.length + O.hikes.length ? '<p class="tiny mute" style="margin:10px 0 0">Don\'t recognize one? Call the number on your card; unauthorized charges are usually refunded if you report them quickly.</p>' : `<p class="small sub">No unusual charges or price increases in ${mName(P.k)}. I check every charge over $75 against your history, and every subscription for price changes.</p>`}</div></div>`;
}
