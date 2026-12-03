/* Ledgerline Checkup: one full diagnostic of everything (cash flow, spending, cash, cards, loans, credit,
   investments, accounts & taxes, retirement), each with a status, the numbers, and a fix priced in dollars per year. */
const HYSA = 4; // conservative high-yield savings APY: top online accounts paid ~4.3–5.0% in Dec 2026 (NerdWallet, Motley Fool); rates are variable
const CAT_BENCH = { Housing: [0.30, 'Rent or mortgage under ~30% of take-home pay leaves room for everything else.'], Transportation: [0.15, 'Car payment, gas, insurance and transit under ~15%.'], Groceries: [0.12, 'Around 10–12% is typical for one person.'],
  'Dining out': [0.06, 'Eating out is the most common budget leak; ~5% is a comfortable cap.'], Shopping: [0.07, 'Clothes, Amazon and the like.'], Subscriptions: [0.02, 'Streaming, apps and memberships add up quietly.'], Entertainment: [0.05, ''], Travel: [0.06, ''], 'Personal care': [0.03, ''] };
function checkup(X) {
  const { sp, P, A } = X, out = [], acts = [];
  const sec = (id, title, icon, status, summary, rows, finds, go) => out.push({ id, title, icon, status, summary, rows, finds, go });
  const act = (impact, title, how, go) => acts.push({ impact, title, how, go });
  const inc = P ? P.inc3 : 0, spend = P ? P.spend3 : 0, kept = P ? P.kept3 : 0, rate = inc ? kept / inc : null;
  /* 1. cash flow */
  if (P) { const ms = P.months, cur = ms.slice(-3), prev = ms.slice(-6, -3), avgS = ks => ks.length ? avg(ks.map(k => P.M[k].spend)) : null, chg = prev.length ? avgS(cur) / avgS(prev) - 1 : null;
    const L = cur.map(k => P.M[k]), sh = t => inc ? avg(L.map(m => m[t])) / inc : 0, need = sh('need'), want = sh('want'), save = rate;
    const st = rate == null ? 'w' : rate < 0 ? 'r' : rate < 0.1 ? 'w' : 'g';
    sec('flow', 'Cash flow', 'grow', st, rate == null ? 'Add income to see this.' : rate < 0 ? `You spend ${fmt(-kept)} a month more than you earn.` : `You keep ${pct(rate)} of what you earn (${fmt(kept)}/mo).`,
      [['Take-home income', fmt(inc) + '/mo'], ['Spending', fmt(spend) + '/mo'], ['Kept', fmt(kept) + '/mo', kept >= 0 ? 'up' : 'dn'], ['Spending trend', chg == null ? 'n/a' : (chg >= 0 ? '+' : '') + pct(chg) + ' vs prior 3 mo', chg > 0.05 ? 'dn' : chg < -0.05 ? 'up' : ''],
       ['Needs / wants / saved', `${pct(need, 0)} / ${pct(want, 0)} / ${pct(Math.max(0, save), 0)}`]],
      [need > 0.5 ? `Needs take ${pct(need, 0)} of income (50% is the classic guide). Housing and transport are usually the lever.` : `Needs are ${pct(need, 0)} of income: within the 50/30/20 guide.`,
       want > 0.3 ? `Wants are ${pct(want, 0)}; 30% is the guide. Trimming to 30% frees ${fmt((want - 0.3) * inc)}/mo.` : `Wants are ${pct(want, 0)}, under the 30% guide.`,
       chg != null && chg > 0.05 ? `Spending is up ${pct(chg)} versus the 3 months before. Check what changed.` : null].filter(Boolean), 'spend');
    if (rate != null && rate < 0.15) { const gap = 0.15 * inc - kept; act(gap * 12, `Close the savings gap: ${fmt(gap)}/mo`, `Reaching a 15% saving rate takes ${fmt(gap)} more a month: about ${Math.ceil(gap / (inc / 173))} extra hours at your pay, or cuts from the categories flagged below.`, 'spend'); }
    /* 2. spending categories vs benchmarks */
    const cats = {}; for (const k of cur) for (const [c, v] of Object.entries(P.M[k].cats)) if (v < 0) cats[c] = (cats[c] || 0) - v / cur.length;
    const over = Object.entries(CAT_BENCH).map(([c, [b, why]]) => [c, cats[c] || 0, b * inc, why]).filter(x => x[1] > 0).map(x => x.concat([x[1] - x[2]]));
    const bad = over.filter(x => x[4] > 15).sort((a, b) => b[4] - a[4]), subs = recurringP(sp).filter(r => r.cat === 'Subscriptions'), subT = sum(subs.map(s => s.amt));
    sec('spend', 'Spending by category', 'pie', bad.length >= 2 ? 'w' : 'g', bad.length ? `${bad.length} categor${bad.length > 1 ? 'ies are' : 'y is'} above typical, ${fmt(sum(bad.map(b => b[4])))}/mo over.` : 'Every category is within typical ranges.',
      over.sort((a, b) => b[1] - a[1]).map(([c, v, cap]) => [c, `${fmt(v)}/mo · ${pct(v / inc, 0)}`, v > cap + 15 ? 'dn' : '', `guide ≤ ${fmt(cap)}`]),
      bad.map(([c, v, cap, why, o]) => `<b>${c}</b>: ${fmt(v)}/mo is ${fmt(o)} over a typical ${fmt(cap)}. ${why}`).concat(subs.length ? [`<b>${subs.length} subscriptions</b> cost ${fmt(subT)}/mo (${fmt(subT * 12)}/yr): ${subs.slice(0, 6).map(s => `${esc(s.name)} ${fmt(s.amt)}`).join(', ')}.`] : []), 'spend');
    if (bad[0]) act(bad[0][4] * 12, `Trim ${bad[0][0].toLowerCase()} by ${fmt(bad[0][4])}/mo`, `It's your biggest overspend vs. typical. Even halfway there is ${fmt(bad[0][4] * 6)} a year.`, 'spend');
    if (subT > 40) act(subT * 12 / 3, 'Review your subscriptions', `You pay ${fmt(subT)}/mo across ${subs.length}. Dropping a third of that would save ${fmt(subT * 4)} a year. Spending → Recurring lets you tick the ones you'd cancel.`, 'spend');
  }
  /* 2b. spending habits, income, subscriptions, next 30 days */
  if (P && P.months.length >= 2) { const L3 = P.months.slice(-3), M = merchantsOf(sp, false, L3), keep = everyday(sp, false), smallT = sp.txns.filter(t => L3.includes(mKey(t.date)) && t.amt < 0 && -t.amt < 15 && keep(t)), smallS = -sum(smallT.map(t => t.amt)) / L3.length;
    const freq = M.filter(m => m.n >= 6 && m.avg < 60 && ['want', 'unc'].includes(CATS_P[m.cat] || 'unc')).sort((a, b) => b.total - a.total), dow = Array(7).fill(0), cnt = Array(7).fill(0);
    for (const k of L3) dailyOf(sp, false, k, keep).forEach((v, i) => { const w = new Date(+k.slice(0, 4), +k.slice(5, 7) - 1, i + 1).getDay(); dow[w] += v; cnt[w]++; });
    const per = dow.map((v, i) => cnt[i] ? v / cnt[i] : 0), wk = (per[0] + per[6]) / 2 / (avg(per.slice(1, 6)) || 1), dine = M.filter(m => m.cat === 'Dining out'), dineN = sum(dine.map(m => m.n)) / L3.length;
    const zero = avg(L3.map(k => dailyOf(sp, false, k, keep).filter(v => !v).length));
    sec('habits', 'Spending habits', 'clock', (freq.length && freq[0].total / L3.length > 60) || wk > 1.6 ? 'w' : 'g', `${fmt(smallS)} a month goes on purchases under $15${freq[0] ? `; your most frequent stop is ${esc(freq[0].name)} (${Math.round(freq[0].n / L3.length)}× a month)` : ''}.`,
      [['Small purchases', `${Math.round(smallT.length / L3.length)}/mo`, '', `${fmt(smallS)} a month, under $15 each`], ['Dining out', `${dineN.toFixed(0)}×/mo`, '', `${fmt(sum(dine.map(m => m.total)) / L3.length)} a month`], ['Weekend vs weekday', wk.toFixed(1) + '×', wk > 1.6 ? 'dn' : '', 'everyday spending per day'], ['No-spend days', `${zero.toFixed(0)}/mo`, '', 'days with no everyday purchases']],
      [freq[0] ? `<b>${esc(freq[0].name)}</b>: ${freq[0].n} visits in 3 months at about ${fmt2(freq[0].avg)}. Halving it saves ~${fmt(freq[0].total / 2 * 4)} a year.` : null, wk > 1.6 ? `Weekends run ${wk.toFixed(1)}× weekdays. A set weekend amount (cash or a separate card) is the easiest fix.` : null,
       smallS > 150 ? `Small purchases feel free but add up to ${fmt(smallS * 12)} a year. Try a 24-hour pause on anything unplanned.` : null].filter(Boolean), 'spend');
    if (freq[0] && freq[0].total / L3.length > 60) act(freq[0].total / 2 * 4, `Halve your ${esc(freq[0].name)} visits`, `${freq[0].n} visits in the last ${L3.length} months, ${fmt2(freq[0].avg)} each on average. Small, frequent spending is the easiest to cut without feeling it.`, 'spend');
    /* income */
    const L6 = P.months.slice(-6), incs = L6.map(k => P.M[k].inc), cv = avg(incs) ? Math.sqrt(avg(incs.map(v => (v - avg(incs)) ** 2))) / avg(incs) : 0, pays = paydaysP(sp), main = pays[0];
    const incT = sp.txns.filter(t => L3.includes(mKey(t.date)) && t.amt > 0 && CATS_P[t.cat] === 'inc'), side = main ? incT.filter(t => pretty(t.desc) !== main.name) : [], sideM = sum(side.map(t => t.amt)) / L3.length, trend = slope(incs) / (avg(incs) || 1);
    sec('income', 'Income', 'bank', cv > 0.25 ? 'w' : pays.length ? 'g' : 'w', main ? `Main paycheck: ${esc(main.name)}, ${main.per}, about ${fmt(main.amt)}.${sideM > 20 ? ` Plus ${fmt(sideM)}/mo from other sources.` : ''}` : 'I couldn\'t find a regular paycheck.',
      [['Average income', fmt(avg(incs)) + '/mo', '', 'last 6 months'], ['Month-to-month swing', pct(cv, 0), cv > 0.25 ? 'dn' : '', cv > 0.25 ? 'irregular' : 'steady'], ['Other income', fmt(sideM) + '/mo', '', side.length ? [...new Set(side.map(t => pretty(t.desc)))].slice(0, 3).map(esc).join(', ') : 'none'], ['Trend', `${trend >= 0 ? '+' : ''}${pct(trend, 1)}/mo`, trend < -0.01 ? 'dn' : trend > 0.01 ? 'up' : '']],
      [cv > 0.25 ? 'Your income swings a lot. Budget from your lowest normal month and save the extra from bigger months; aim for a larger emergency fund (4–6 months).' : 'Steady income makes automatic saving easy: schedule transfers for the day after payday.',
       P.months.some(k => sp.txns.filter(t => mKey(t.date) === k && t.amt > 0 && /payroll|direct dep|salary/i.test(t.desc)).length >= 3) && main && main.step === 14 ? 'Paid every 2 weeks: two months a year have a third paycheck. Send that whole check to savings or debt and you\'ll never miss it.' : null,
       sideM < 50 ? 'One income source. Even a small side income (a few hours a week) is the fastest way to speed up every goal; raising income has no ceiling, cutting spending does.' : null].filter(Boolean), 'home');
    /* subscriptions */
    const R = recurringP(sp), subs = R.filter(r => r.cat === 'Subscriptions'), O = oddP(sp, P), stream = subs.filter(r => /netflix|hulu|disney|max|hbo|peacock|paramount|spotify|apple|youtube|prime video|audible|sirius/i.test(r.name)), subY = sum(subs.map(r => r.amt)) * 12;
    if (subs.length) { sec('subs', 'Subscriptions & bills', 'list', O.hikes.length || stream.length >= 4 ? 'w' : 'g', `${subs.length} subscriptions cost ${fmt(subY)} a year; ${R.length} repeating charges in all.`,
      subs.slice(0, 6).map(r => [esc(r.name), fmt2(r.amt) + '/mo', '', fmt(r.amt * 12) + '/yr']),
      [O.hikes.length ? `<b>Price increases:</b> ${O.hikes.map(h => `${esc(h.name)} ${fmt2(h.from)} → ${fmt2(h.to)}`).join(', ')}.` : null, stream.length >= 3 ? `${stream.length} streaming/music services (${fmt(sum(stream.map(r => r.amt)))}/mo). Rotating them, one or two at a time, usually cuts this in half.` : null,
       'Spending → Recurring lets you tick the ones you\'d cancel and see the yearly total.'].filter(Boolean), 'spend'); }
    /* next 30 days */
    const FP = forecastP(X); if (FP) sec('next30', 'Next 30 days', 'cal', FP.low.bal < 0 ? 'r' : FP.low.bal < 200 ? 'w' : 'g', `${FP.chk ? 'Checking' : 'Cash'} bottoms out at ${fmt(FP.low.bal)} around ${dLabel(FP.low.d)}. Safe to spend: ${fmt(FP.perDay)} a day.`,
      [['Bills due', fmt(sum(X.bills.map(b => b.amt))), '', `${X.bills.length} in the next 30 days`], ['Next paycheck', FP.next ? dLabel(FP.next.d) : 'none found'], ['Lowest balance', fmt(FP.low.bal), FP.low.bal < 0 ? 'dn' : '', dLabel(FP.low.d)], ['In 30 days', fmt(FP.end), FP.end >= FP.start ? 'up' : 'dn', `${FP.end >= FP.start ? '+' : ''}${fmt(FP.end - FP.start)}`]],
      X.bills.slice().sort((a, b) => b.amt - a.amt).slice(0, 3).map(b => `${dLabel(b.date)}: <b>${esc(b.name)}</b> ${fmt(b.amt)}`), 'home');
  }
  /* 3. cash & emergency fund */
  const cashA = sp.accts.filter(a => a.g === 'cash'), chk = sum(cashA.filter(a => a.type === 'Checking').map(a => +a.bal || 0)), sav = cashA.filter(a => a.type === 'Savings'), hy = sav.filter(a => /high|hys|ally|marcus|sofi|wealthfront|capital one 360|amex|discover/i.test(a.name));
  const em = spend ? A.cash / spend : null, extraChk = spend ? Math.max(0, chk - 1.2 * spend) : 0, savLow = sum(sav.filter(a => !hy.includes(a)).map(a => +a.bal || 0));
  sec('cash', 'Cash & emergency fund', 'wallet', em == null ? 'w' : em >= 3 ? 'g' : em >= 1 ? 'w' : 'r', em == null ? (cashA.length ? `You have ${fmt(A.cash, { dp: A.cash < 10 ? 2 : 0 })} in cash. Import your bank activity so I can measure how many months that covers.` : 'Add your checking and savings.') : `Your cash covers ${em.toFixed(1)} months of spending.`,
    [['Cash total', fmt(A.cash)], ['Months covered', em == null ? 'n/a' : em.toFixed(1), em >= 3 ? 'up' : 'dn', 'goal 3–6'], ['In checking', fmt(chk)], ['In savings', fmt(sum(sav.map(a => +a.bal || 0))), '', hy.length ? 'high-yield ✓' : '']],
    [em != null && em < 3 ? `To reach 3 months you need ${fmt(3 * spend - A.cash)} more. At ${fmt(Math.max(50, kept * 0.5))}/mo that's ${Math.ceil((3 * spend - A.cash) / Math.max(50, kept * 0.5))} months.` : null,
     extraChk > 200 ? `${fmt(extraChk)} is sitting in checking beyond what you need for a month of bills. In a high-yield savings account at ~${HYSA}% that earns about ${fmt(extraChk * HYSA / 100)} a year.` : null,
     savLow > 500 ? `${fmt(savLow)} is in a savings account that may pay near 0%. High-yield accounts pay ~${HYSA}% (${fmt(savLow * HYSA / 100)}/yr).` : null,
     hy.length && extraChk <= 200 ? 'Your savings is in a high-yield account. Good.' : null].filter(Boolean), 'accounts');
  if (extraChk > 200 || savLow > 500) act((extraChk + savLow) * HYSA / 100, `Move ${fmt(extraChk + savLow)} into high-yield savings`, `Earns ~${HYSA}% instead of ~0%. Takes 10 minutes and is FDIC-insured.`, 'accounts');
  if (em != null && em < 3) act(null, 'Build the emergency fund to 3 months', `${fmt(3 * spend - A.cash)} to go. It's what keeps a surprise bill off a 25% card.`, 'plan');
  /* 4. cards */
  if (A.cards.length) { const R = creditScore(sp), cardInt = sum(A.cards.map(c => (+c.bal || 0) * (+c.apr || 0) / 100)), bal = A.cardBal, avgApr = bal ? cardInt / bal * 100 : 0;
    const btM = Math.min(15, X.plan ? X.plan.months : 15), bt = bal > 1000 && R && R.score >= 670 ? bal * 0.55 * avgApr / 100 * btM / 12 - 0.03 * bal : 0;
    sec('cards', 'Credit cards', 'card', bal === 0 ? 'g' : avgApr > 15 ? 'r' : 'w', bal ? `${fmt(bal)} owed, costing about ${fmt(cardInt)} a year in interest.` : 'No card balances. Perfect.',
      A.cards.map(c => { const u = +c.limit ? +c.bal / +c.limit : null; return [esc(c.name), `${fmt(+c.bal || 0)} · ${+c.apr || 0}%`, u > 0.3 ? 'dn' : '', u == null ? '' : `${pct(u, 0)} used · ${fmt((+c.bal || 0) * (+c.apr || 0) / 1200)}/mo interest`]; }),
      [bal && X.plan ? `Pay order (highest rate first): ${X.plan.order.filter(d => d.g === 'card').map(d => esc(d.name)).join(' → ')}. With ${fmt(+sp.extra || 0)}/mo extra you're debt-free by ${futMonth(X.plan.months)}.` : null,
       bt > 50 ? `<b>Balance transfer:</b> with an estimated ${R.score} score you'd likely qualify for a 0% transfer card (usually 15–21 months; fees run 3–5%, so ${fmt(0.03 * bal)}–${fmt(0.05 * bal)}). That would save roughly <b>${fmt(bt)}</b> in interest if you pay it off during the promo.` : null,
       R && R.util > 0.3 ? `Total card use is ${pct(R.util)}, costing points on your credit estimate. See each card's "What's going on?" for exact score gains.` : null].filter(Boolean), 'accounts');
    if (bal) act(cardInt, `Pay down ${fmt(bal)} of card debt`, `It's a guaranteed ${avgApr.toFixed(1)}% return: better than any investment. Avalanche order, autopay the minimums.`, 'plan');
    if (bt > 50) act(bt, 'Consider a 0% balance transfer', `Could save ~${fmt(bt)} net of the fee. Only if you stop using the old card and pay it off before the promo ends.`, 'accounts');
  }
  /* 5. loans */
  if (A.loans.length) { const rows = A.loans.map(l => { const apr = +l.apr || 0, b = +l.bal || 0; return [esc(l.name), `${fmt(b)} · ${apr}%`, apr >= 8 ? 'dn' : '', `${fmt(+l.min || 0)}/mo · ${fmt(b * apr / 1200)} interest/mo`]; });
    const finds = A.loans.map(l => { const apr = +l.apr || 0, b = +l.bal || 0;
      if (l.type === 'Student loan') return `<b>${esc(l.name)}</b>: if federal, keep it federal (income-driven plans, forgiveness options). At ${apr}% it's cheaper than card debt; don't rush extra payments while cards carry 18%+.`;
      const sc = (creditScore(sp) || { score: 700 }).score, tier = CR_TIERS.find(t => sc >= t[0]) || CR_TIERS[CR_TIERS.length - 1], gap = apr - tier[3];
      if (l.type === 'Auto loan' && gap >= 0.75) { const s = b * gap / 100 * 0.6; act(s, `Shop a refinance on ${esc(l.name)}`, `You pay ${apr}%. Borrowers with a ${tier[0]}–${tier[1]} score averaged ${tier[3]}% on new-car loans in Q2 2026 (Experian). Getting near that would save roughly ${fmt(s)} a year (a bit less as the balance falls). Credit unions are often cheapest; several rate quotes within 14 days count as one inquiry.`, 'accounts'); return `<b>${esc(l.name)}</b>: ${apr}% is above what good-credit borrowers often get from credit unions. A refinance could save ~${fmt(s)}/yr.`; }
      if (l.type === 'Mortgage') return `<b>${esc(l.name)}</b>: refinancing usually pays when you can drop the rate ~1 point and will stay 3+ years past the closing costs.`;
      return apr >= 10 ? `<b>${esc(l.name)}</b>: ${apr}% is expensive; pay it right after cards.` : `<b>${esc(l.name)}</b>: ${apr}% is reasonable. Pay on schedule.`; });
    finds.push(`Extra money rule: debt over ~7% → pay it down; under ~5% → investing usually wins over time; in between, either is fine.`);
    sec('loans', 'Loans', 'loan', A.loans.some(l => +l.apr >= 10) ? 'r' : A.loans.some(l => +l.apr >= 7) ? 'w' : 'g', `${fmt(A.loanBal)} across ${A.loans.length} loan${A.loans.length > 1 ? 's' : ''}, ${fmt(sum(A.loans.map(l => +l.min || 0)))}/mo in payments.`, rows, finds, 'accounts'); }
  /* 6. credit */
  const CR = creditScore(sp); if (CR) { const T = creditTips(sp, CR);
    sec('credit', 'Credit score (estimate)', 'shield', CR.score >= 740 ? 'g' : CR.score >= 670 ? 'w' : 'r', `Estimated ${CR.score} (${CR.band[2].toLowerCase()}).`, CR.parts.map(p => [p[0], p[2] ? p[2] + ' pts' : 'full marks', p[2] < -20 ? 'dn' : p[2] === 0 ? 'up' : '', `${p[1]}% of score`]),
      T.slice(0, 3).map(t => `<b>${t[1]}</b>${t[0] ? ` (+${t[0]} pts)` : ''}: ${t[2]}`), 'credit');
    if (CR.score < 740) act(null, T[0] ? T[0][1] : 'Raise your credit score', `Every tier up (670 → 740 → 800) means cheaper car loans, mortgages and insurance. ${T[0] && T[0][0] ? `Worth about +${T[0][0]} points.` : ''}`, 'credit'); }
  /* 7. investments: allocation drift, concentration */
  const PF = portfolio(sp), st = styleOf(sp.inv), tgt = (PROFILES[st] || PROFILES.Growth).t;
  if (PF.total > 0) { const drift = BUCKETS.map(([k, n, c]) => [k, n, c, PF.H.length ? PF.share(k) : null, tgt[k] / 100]);
    const trades = PF.H.length ? drift.map(d => [d[1], (d[4] - d[3]) * PF.total]).filter(d => Math.abs(d[1]) > Math.max(25, PF.total * 0.02)) : [], big = drift.filter(d => d[3] != null && Math.abs(d[3] - d[4]) > 0.05);
    const singles = PF.H.filter(h => h.cls === 'Single stock'), crypto = PF.H.filter(h => h.cls === 'Crypto'), val = h => (+h.shares || 0) * (+h.price || 0);
    sec('inv', 'Investments & diversification', 'grow', !PF.H.length ? 'w' : big.length >= 2 || PF.warn.length >= 2 ? 'w' : 'g', PF.H.length ? `${fmt(PF.total)} invested · ${big.length ? `${big.length} part${big.length > 1 ? 's are' : ' is'} more than 5 points off your ${st.toLowerCase()} target` : `on target for a ${st.toLowerCase()} mix`}.` : 'Add your holdings to check diversification.',
      drift.filter(d => d[3] != null && (d[3] > 0 || d[4] > 0)).map(([k, n, c, a, t]) => [n, `${pct(a, 0)} now`, Math.abs(a - t) > 0.05 ? 'dn' : 'up', `target ${pct(t, 0)}`]),
      [trades.length ? `<b>To rebalance</b> (${st}): ${trades.map(([n, d]) => `${d > 0 ? 'add' : 'trim'} ${fmt(Math.abs(d))} ${n.toLowerCase()}`).join(', ')}. Easiest way: point new contributions at what's under target instead of selling (no taxes).` : null,
       singles.length ? `Single stocks are ${pct(sum(singles.map(val)) / PF.total)} of the portfolio (${singles.map(h => esc(h.sym)).join(', ')}). Keep each under 5% and all of them under ~10%.` : null,
       crypto.length ? `Crypto is ${pct(sum(crypto.map(val)) / PF.total)}. Fine at ≤5% if you can watch it drop 70%.` : null].concat(PF.warn.filter(w => w[0] !== 'g').map(w => w[1])).filter(Boolean), 'invest');
    if (trades.length) act(null, 'Rebalance your portfolio', `Direct your next deposits to: ${trades.filter(t => t[1] > 0).map(t => t[0].toLowerCase()).join(', ') || 'your index funds'}.`, 'invest'); }
  { const FP = typeof forecastP === 'function' ? forecastP(X) : null; if (FP && FP.low.bal < 0) act(null, `Avoid an overdraft around ${dLabel(FP.low.d)}`, `At your usual pace checking dips to ${fmt(FP.low.bal)}. Move money in from savings before then or keep everyday spending under ${fmt(FP.perDay)} a day.`, 'home'); }
  /* 7b. trading habits (from an imported brokerage history) */
  const BS = typeof brkSummary === 'function' ? brkSummary() : null;
  if (BS) { const st = BS.st, bad = st.flags.filter(f => f[0] !== 'g');
    sec('trade', 'Trading habits', 'bolt', bad.some(f => f[0] === 'r') ? 'r' : bad.length ? 'w' : 'g', `${st.all.n} closed trades, ${st.all.net >= 0 ? 'up' : 'down'} ${fmt2(Math.abs(st.all.net))} realized.`,
      [['Win rate', pct(st.all.wr), '', `${st.all.w} won · ${st.all.l} lost`]].concat(Object.entries(st.by).map(([k, g]) => [KIND_LBL[k], (g.net >= 0 ? '+' : '') + fmt2(g.net), g.net >= 0 ? 'up' : 'dn', `${g.n} trade${g.n > 1 ? 's' : ''}`])),
      bad.map(f => f[1]), 'trades');
    if (bad.length) act(null, 'Set a per-trade and daily loss limit', `Your history shows: ${bad.map(f => f[1].toLowerCase()).slice(0, 2).join('; ')}. Fixed limits stop small losses from turning into big ones.`, 'trades'); }
  /* 8. accounts & taxes */
  const roth = sp.accts.filter(a => a.type === 'Roth IRA'), k401 = sp.accts.filter(a => a.type === '401(k)'), brk = sp.accts.filter(a => a.type === 'Brokerage'), hsa = sp.accts.filter(a => a.type === 'HSA');
  const iraIn = sum(roth.map(a => (+a.contrib || 0) * 12)), iraRoom = Math.max(0, LIMITS.ira - iraIn), brkIn = sum(brk.map(a => (+a.contrib || 0) * 12));
  sec('tax', 'Accounts & taxes', 'doc', !roth.length && !k401.length ? 'w' : iraRoom > 0 && brkIn > 0 ? 'w' : 'g', `Using ${roth.length + k401.length + hsa.length} tax-advantaged account${roth.length + k401.length + hsa.length === 1 ? '' : 's'}.`,
    [['Roth IRA', roth.length ? `${fmt(iraIn)}/yr in` : 'none', '', `${LIMITS.year} limit ${fmt(LIMITS.ira)}`], ['401(k)', k401.length ? `${fmt(sum(k401.map(a => (+a.contrib || 0) * 12)))}/yr in` : 'none on file', '', `limit ${fmt(LIMITS.k401)}`], ['Taxable brokerage', brk.length ? `${fmt(brkIn)}/yr in` : 'none'], ['HSA', hsa.length ? 'yes' : 'none on file', '', `limit ${fmt(LIMITS.hsa)} single / ${fmt(LIMITS.hsaF)} family`]],
    [!k401.length ? 'No 401(k) on file. If your job offers one with a match, contribute at least enough to get the full match: it\'s an instant 50–100% return.' : null,
     roth.length && iraRoom > 0 ? `You have ${fmt(iraRoom)} of Roth IRA room left this year. Growth in a Roth is never taxed, so it's the best place for long-term money after any 401(k) match.` : !roth.length ? `No Roth IRA. For most people early in their career it's usually the best account for long-term investing (${fmt(LIMITS.ira)}/yr limit).` : null,
     brkIn > 0 && iraRoom > 0 ? `You're adding to a taxable brokerage while your Roth IRA has room. Redirect that ${fmt(brkIn)}/yr to the Roth first.` : null,
     'Where to hold what: bonds and trend/trading strategies inside IRAs or 401(k)s (their income and frequent sales are taxed otherwise); broad stock index funds work fine in a taxable account.'].filter(Boolean), 'invest');
  if (roth.length && iraRoom > 600 && kept > 0) act(null, `Fill more of your Roth IRA (${fmt(iraRoom)} room)`, `Even ${fmt(Math.min(iraRoom / 12, Math.max(50, kept * 0.25)))}/mo more gets you closer, tax-free forever.`, 'invest');
  /* 9. retirement */
  const r = sp.ret, need = Math.max(0, (r.spend - r.ss) * 12) / (r.rate / 100), B = backtest(MIXES[st], A.invest, +r.mo, Math.min(Math.max(1, r.retAge - r.age), HY1 - HY0)), hit = B ? B.out.filter(o => o.real >= need).length / B.n : null;
  if (hit != null) { sec('ret', 'Retirement', 'target', hit >= 0.75 ? 'g' : hit >= 0.4 ? 'w' : 'r', `At ${fmt(+r.mo)}/mo you'd reach your ${fmt(need, { short: 1 })} goal in ${pct(hit)} of historical periods.`,
    [['Goal (today\'s $)', fmt(need, { short: 1 })], ['Have now', fmt(A.invest)], ['Saving', fmt(+r.mo) + '/mo'], ['Typical outcome', B ? fmt(B.medReal, { short: 1 }) : '—', '', 'in today\'s dollars']],
    [hit < 0.75 ? 'The Plan → Retirement tab finds the exact monthly amount that worked in 3 of 4 historical periods. Starting at 24 instead of 34 roughly halves what you need to save each month.' : 'On track historically. Increase contributions with each raise to stay there.'], 'plan');
    if (hit < 0.5) act(null, 'Raise retirement saving', 'See Plan → Retirement for the monthly amount that historically worked.', 'plan'); }
  /* 10. net worth: what you add each month = what you keep + loan principal paid down + expected investment growth */
  if (A.has && (A.assets || A.debt)) { const k = P ? kept : 0, grow = A.invest * 0.05 / 12, int = sum(A.debts.map(d => d.bal * d.apr / 1200)), prin = P ? sum(A.loans.filter(l => +l.bal > 0).map(l => Math.max(0, Math.min(+l.bal, (+l.min || 0) - (+l.bal) * (+l.apr || 0) / 1200)))) : 0, mo = k + prin + grow, y1 = A.net + mo * 12, y5 = A.net + mo * 60;
    /* Fidelity's guideline: save 1x salary by 30, 3x by 40, 6x by 50, 8x by 60, 10x by 67 (assumes saving from 25). Interpolated by age. */
    const age = sp.ret && +sp.ret.age, FG = [[25, 0], [30, 1], [40, 3], [50, 6], [60, 8], [67, 10]], gx = age ? (() => { if (age >= 67) return 10; for (let i = 1; i < FG.length; i++) if (age <= FG[i][0]) { const [a0, x0] = FG[i - 1], [a1, x1] = FG[i]; return x0 + (x1 - x0) * (age - a0) / (a1 - a0); } return 10; })() : null, gross = inc * 12 / 0.75;
    sec('nw', 'Net worth', 'grow', A.net < 0 && mo <= 0 ? 'r' : A.net < 0 || mo <= 0 ? 'w' : 'g', `You're worth ${fmt(A.net)} today${mo ? ` and ${mo > 0 ? 'adding' : 'losing'} about ${fmt(Math.abs(mo))} a month` : ''}.`,
      [['Own', fmt(A.assets), '', 'cash + investments'], ['Owe', fmt(A.debt), A.debt ? 'dn' : '', int ? `${fmt(int)}/mo in interest` : ''], ['Monthly change', `${mo >= 0 ? '+' : '−'}${fmt(Math.abs(mo))}`, mo >= 0 ? 'up' : 'dn', `${fmt(k)} kept${prin ? ` + ${fmt(prin)} loan principal` : ''}${grow >= 1 ? ` + ${fmt(grow)} growth` : ''}`], ['In 1 year', fmt(y1), y1 >= A.net ? 'up' : 'dn', 'at this pace'], ['In 5 years', fmt(y5), y5 >= A.net ? 'up' : 'dn', 'before raises; investments at ~5%']],
      [int > 0 && mo > 0 ? `Interest costs ${fmt(int)} a month, ${pct(int / (mo + int))} of what your money would otherwise add. Paying the highest rate first cuts this fastest.` : null,
       gx != null && P && age >= 25 ? `Fidelity's guideline is to have about ${gx.toFixed(1)}× your salary saved for retirement at ${age} (1× by 30, 3× by 40, 6× by 50). You have ${fmt(A.invest)} invested, about ${(A.invest / gross).toFixed(2)}× an estimated ${fmt(gross, { short: 1 })} salary (take-home ÷ 0.75). It assumes saving ~15% a year from 25, so treat it as a yardstick.` : null,
       mo <= 0 ? 'Net worth is shrinking. The first goal is any positive month: see Cash flow above.' : null].filter(Boolean), 'accounts'); }
  /* overall */
  const w = { g: 100, w: 60, r: 20 }, score = Math.round(avg(out.map(s => w[s.status])));
  acts.sort((a, b) => (b.impact || 0) - (a.impact || 0));
  return { out, acts, score, worth: sum(acts.map(a => a.impact || 0)) };
}
function viewCheckup(X) {
  const C = checkup(X), lbl = { g: 'Good', w: 'Worth a look', r: 'Needs attention' }, cnt = s => C.out.filter(o => o.status === s).length;
  return `<div class="ph"><div><div class="eyebrow">Full diagnostic · everything in one place</div><h1>Your money <em>checkup</em></h1></div><button class="btn" data-act="print">${I('doc')}Print</button></div>
  <div class="card hello ckhero"><div class="row" style="gap:22px;align-items:center;flex-wrap:wrap">${ring(C.score, C.score >= 75 ? '#2fd69c' : C.score >= 55 ? '#ffb547' : '#ff6b88', 'Checkup score')}
    <div style="flex:1;min-width:220px"><div class="big" style="font-size:22px">${C.score >= 80 ? 'Strong overall.' : C.score >= 60 ? 'Solid, with clear fixes.' : 'Some real problems, all fixable.'}</div><p style="margin:8px 0 12px;opacity:.85">I checked ${C.out.length} areas: <b>${cnt('g')}</b> good, <b>${cnt('w')}</b> worth a look, <b>${cnt('r')}</b> need attention.${C.worth > 0 ? ` The fixes below are worth about <b>${fmt(C.worth)} a year</b>.` : ''}</p>
    <div class="chips" style="justify-content:flex-start">${C.out.map(o => `<a class="pill ${o.status}" href="#ck-${o.id}">${o.title}</a>`).join('')}</div></div></div></div>
  <div class="card mt plan"><div class="hd"><h2>${I('ai')} Do these, in this order</h2><span class="pill ai">${C.acts.length} action${C.acts.length === 1 ? '' : 's'}</span></div>
    <ol class="cklist">${C.acts.slice(0, 5).map(a => `<li><div><b>${a.title}</b><p class="small sub" style="margin:3px 0 0">${a.how}</p></div><div class="n">${a.impact ? `<b class="up num">+${fmt(a.impact)}</b><span class="tiny sub">per year</span>` : '<span class="tiny sub">long-term</span>'}${a.go ? `<button class="go" data-go="${a.go === 'trades' ? 'invest" data-itab="trades' : a.go}">Open →</button>` : ''}</div></li>`).join('')}</ol>${C.acts.length > 5 ? `<details class="more"><summary>${C.acts.length - 5} more action${C.acts.length - 5 > 1 ? 's' : ''}</summary><ol class="cklist" start="6">${C.acts.slice(5).map(a => `<li><div><b>${a.title}</b><p class="small sub" style="margin:3px 0 0">${a.how}</p></div><div class="n">${a.impact ? `<b class="up num">+${fmt(a.impact)}</b><span class="tiny sub">per year</span>` : '<span class="tiny sub">long-term</span>'}${a.go ? `<button class="go" data-go="${a.go === 'trades' ? 'invest" data-itab="trades' : a.go}">Open →</button>` : ''}</div></li>`).join('')}</ol></details>` : ''}</div>
  <div class="row mt" style="justify-content:space-between;align-items:center;gap:8px"><h2 style="margin:0">Every area</h2><button class="btn ghost" data-act="ckall">Open all</button></div><div class="ckgrid" style="margin-top:12px">${C.out.map(s => `<details class="card ck" id="ck-${s.id}"${s.status === 'r' ? ' open' : ''}><summary><div class="hd"><h2>${I(s.icon)} ${s.title}</h2><span class="pill ${s.status}">${lbl[s.status]}</span></div>
    <p class="cksum">${s.summary}</p></summary>
    <div class="ckrows">${s.rows.map(([k, v, c, sub]) => `<div><span>${k}</span><b class="num ${c || ''}">${v}</b>${sub ? `<em>${sub}</em>` : ''}</div>`).join('')}</div>
    ${s.finds.length ? `<ul class="ckfind">${s.finds.map(f => `<li>${f}</li>`).join('')}</ul>` : ''}
    ${s.go ? `<button class="go" data-go="${s.go === 'trades' ? 'invest" data-itab="trades' : s.go}" style="margin-top:8px">Open ${({ trades: 'Your trades', spend: 'Spending', accounts: 'Accounts', credit: 'Credit', invest: 'Invest', plan: 'Plan' })[s.go] || s.go} →</button>` : ''}</details>`).join('')}</div>
  <div class="row mt" style="gap:8px"><button class="btn" data-go="txns">${I('list')}All activity</button><button class="btn" data-go="accounts">${I('wallet')}Accounts</button></div>
  <p class="disc">This checkup uses the balances and transactions you've entered. Guides (30% housing, 50/30/20, 3-month emergency fund) are common planning rules of thumb, not laws. Rates for savings, refinancing and balance transfers vary; check current offers. <button class="srcl" data-act="sources">Sources &amp; assumptions</button></p>`;
}
