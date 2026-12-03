/* Ledgerline deeper planning: blunt coaching, savings goals, retirement (tested against real market history). */
function coachP(X) {
  const P = X.P; if (!P || !P.inc3) return null;
  const inc = P.inc3, kept = P.kept3, r = kept / inc, hourly = inc / 173, wants = P.want3 != null ? P.want3 : null;
  if (kept < 0) return ['r', `You're spending ${fmt(-kept)} a month more than you earn`, `That gap is coming out of savings or going on a card, and it compounds. You need to close ${fmt(-kept)} a month: cut it from wants, earn it (at about ${fmt(hourly)}/hour that's roughly ${Math.ceil(-kept / hourly)} extra hours a month), or both. Do this before anything else.`];
  if (r < 0.1) { const gap = 0.2 * inc - kept;
    return ['w', `Real talk: you keep ${pct(r)} of what you earn. Aim for 20%.`, `Getting there takes about <b>${fmt(gap)} more a month</b>. You can cut some, but cutting has a floor and earning doesn't. At roughly ${fmt(hourly)}/hour, that's about <b>${Math.ceil(gap / hourly)} extra hours a month</b>, a raise of ${pct(gap * 12 / (inc * 12), 0)}, or a side gig. Ask for a raise with numbers, pick up shifts, or sell a skill. Your income is your biggest wealth-building tool right now.`]; }
  return null;
}
const GOAL_KINDS = [['Emergency fund', 'shield'], ['Apartment or move', 'home'], ['Car', 'loan'], ['Trip', 'cal'], ['Home down payment', 'home'], ['Wedding', 'user'], ['Other', 'target']];
function goalWhere(mo) { return mo <= 24 ? ['High-yield savings or T-bills', 'You need it soon: keep it safe, still earning about 4%.'] : mo <= 60 ? ['CDs, T-bills or a conservative mix', 'A few years out: mostly bonds and cash, a little stock at most.'] : ['Invest it (moderate to growth mix)', '5+ years out: stocks have historically come out ahead over this long.']; }
function viewGoals(X) {
  const sp = S.p, G = sp.goals, keep = X.P ? Math.max(0, X.P.kept3) : 0;
  const rows = G.map(g => { const left = Math.max(0, +g.target - +g.saved), mo = Math.max(1, +g.months), need = left / mo, p = +g.target ? Math.min(1, +g.saved / +g.target) : 0; return { g, left, mo, need, p, where: goalWhere(mo) }; });
  const tot = sum(rows.map(r => r.need)), cls = !rows.length ? 'g' : tot <= keep * 0.8 ? 'g' : tot <= keep ? 'w' : 'r';
  return `<div class="card mt"><div class="hd"><h2>Your goals</h2><button class="btn p" data-act="addgoal">${I('plus')}Add a goal</button></div>
    ${rows.length ? `<div class="verdict ${cls}" style="margin:0 0 6px"><div><div class="big" style="font-size:18px">Your goals need ${fmt(tot)} a month. You keep about ${fmt(keep)}.</div><p class="small" style="margin:6px 0 0">${cls === 'g' ? 'That fits, with room to spare. Set up automatic transfers for each goal on payday.' : cls === 'w' ? "It fits, barely. One surprise bill and something slips. Push back a date or trim the target on your least important goal." : `You're ${fmt(tot - keep)} a month short. Either push dates back, lower a target, or raise what you keep (cut spending or earn more). Rank them: emergency fund first, always.`}</p></div></div>` : ''}
    <div class="goals">${rows.map(({ g, left, mo, need, p, where }) => `<div class="goal"><div class="row" style="justify-content:space-between;gap:10px;align-items:flex-start"><div style="min-width:0;flex:1"><input type="text" class="gname" data-goal="${g.id}" data-k="name" value="${esc(g.name)}" aria-label="Goal name"><div class="tiny sub">${p >= 1 ? 'Done! 🎉' : `${fmt(left)} to go · ${futMonth(mo)}`}</div></div><div style="text-align:right"><b class="num" style="font-size:20px">${fmt(need)}</b><div class="tiny sub">per month</div></div></div>
      <div class="ubar fbar" style="margin:12px 0"><i style="width:${(100 * p).toFixed(1)}%;background:var(--grad)"></i></div>
      <div class="gin"><label class="field">Goal<input type="number" data-goal="${g.id}" data-k="target" value="${g.target}" step="100" inputmode="decimal"></label><label class="field">Saved<input type="number" data-goal="${g.id}" data-k="saved" value="${g.saved}" step="50" inputmode="decimal"></label></div>
      <div class="slider" style="margin:10px 0 0"><span class="small">Months</span><input type="range" min="1" max="120" value="${mo}" data-goal="${g.id}" data-k="months" aria-label="Months to goal"><b class="num small">${mo}</b></div>
      <div class="row tiny" style="justify-content:space-between;margin-top:8px;gap:8px"><span><b>Keep it in:</b> ${where[0]}</span><button class="btn ghost" data-delgoal="${g.id}" style="min-height:34px;padding:0 10px;color:var(--mute)">Remove</button></div></div>`).join('')}</div>
    ${!rows.length ? '<p class="sub small">Add something you\'re saving for: an emergency fund, a move, a car, a trip.</p>' : ''}</div>
    <div class="card mt"><h2>How to actually hit them</h2><div class="slist" style="margin-top:8px">
      <div class="it"><span class="pill g">1</span><div class="small"><b>One account per goal.</b> Most online banks (Ally, SoFi, Capital One 360, Marcus) let you make free sub-accounts or "buckets". Seeing "Car: $1,240" makes it real.</div></div>
      <div class="it"><span class="pill g">2</span><div class="small"><b>Automate on payday.</b> Money you never see is money you don't spend. Set each transfer to the monthly amount above.</div></div>
      <div class="it"><span class="pill g">3</span><div class="small"><b>Match the place to the timeline.</b> Under 2 years: savings or T-bills. 2–5 years: CDs or a conservative mix. 5+ years: invest.</div></div></div></div>`;
}
function retireSuccess(w, rate, yrs) {
  let ok = 0, n = 0;
  for (let s = HY0; s + yrs - 1 <= HY1; s++) { let v = 1, draw = rate, fail = false;
    for (let k = 0; k < yrs; k++) { const i = hi(s + k); v -= draw; if (v <= 0) { fail = true; break; } v *= 1 + yrRet(i, w); draw *= 1 + HIST.cpi[i] / 100; }
    n++; if (!fail) ok++; }
  return n ? ok / n : null;
}
function viewRetire(X) {
  const sp = S.p, R = sp.ret, A = X.A, st = styleOf(sp.inv), W = MIXES[st], yrs = Math.max(1, R.retAge - R.age);
  const needYr = Math.max(0, (R.spend - R.ss) * 12), rate = R.rate / 100, target = needYr / rate, have = A.invest, mo = +R.mo;
  const B = backtest(W, have, mo, Math.min(yrs, HY1 - HY0)), hit = B ? B.out.filter(o => o.real >= target).length / B.n : null;
  let need75 = null; if (B) { let lo = 0, hiM = 20000; for (let k = 0; k < 30; k++) { const m = (lo + hiM) / 2, b = backtest(W, have, m, Math.min(yrs, HY1 - HY0)); if (b.out.filter(o => o.real >= target).length / b.n >= 0.75) hiM = m; else lo = m; } need75 = Math.ceil(hiM / 5) * 5; }
  const succ = retireSuccess(W, rate, 30), succ40 = retireSuccess(W, rate, 40);
  const bars = B ? histBars(Object.assign({}, B, { put: target }), true).replace(/You put in [^<]*/, 'Your goal ' + fmt(target, { short: 1 })) : '';
  const cls = hit == null ? 'w' : hit >= 0.75 ? 'g' : hit >= 0.4 ? 'w' : 'r';
  return `<div class="grid g12 mt top"><div class="card"><h2>Your numbers</h2>
      ${[['age', 'Your age', 16, 70, 1, v => v], ['retAge', 'Retire at', 40, 75, 1, v => v], ['spend', "Monthly spending in retirement (today's dollars)", 1000, 12000, 100, v => fmt(v)], ['ss', 'Expected Social Security / pension per month', 0, 4000, 50, v => fmt(v)], ['mo', 'You invest each month', 0, 5000, 25, v => fmt(v)], ['rate', 'Yearly withdrawal rate', 3, 5, 0.25, v => v + '%']].map(([k, l, a, b, s, f]) => `<div class="slider col"><span class="small">${l}</span><input type="range" min="${a}" max="${b}" step="${s}" value="${R[k]}" data-ret="${k}" aria-label="${l}"><b class="num small">${f(R[k])}</b></div>`).join('')}
      <p class="tiny mute" style="margin:8px 0 0">Social Security's average retirement benefit is about $2,000/month. See your own estimate at ssa.gov/myaccount. Starting from ${fmt(have)} invested, ${st} mix (change it on Invest).</p></div>
    <div><div class="card retgoal"><div class="lbl2">${I('target')} Your retirement number</div><div class="big num" style="font:800 clamp(34px,4.5vw,48px)/1.05 'Plus Jakarta Sans';letter-spacing:-.04em;margin:8px 0 4px">${fmt(target)}</div>
        <p class="small" style="margin:0">in today's dollars. That's ${fmt(needYr)} a year of spending your savings must cover, ÷ a ${R.rate}% withdrawal rate. ${R.rate == 4 ? 'The "4% rule" comes from William Bengen (1994) and the Trinity study: a 4% first-year withdrawal, raised with inflation, lasted 30 years in nearly all historical periods.' : ''}</p>
        <div class="verdict ${cls}" style="margin-top:14px"><div><div class="big" style="font-size:18px">${hit == null ? '' : hit >= 0.75 ? "You're on track." : hit >= 0.4 ? "You're partway there." : 'At this pace, you fall short.'}</div>
          <p class="small" style="margin:6px 0 0">Investing ${fmt(mo)}/mo for ${yrs} years would have reached your number in <b>${pct(hit)}</b> of historical periods. ${need75 != null ? `To reach it in at least 3 out of 4, invest about <b>${fmt(need75)}/mo</b>${need75 > mo ? ` (${fmt(need75 - mo)} more)` : ''}.` : ''} ${need75 > mo && R.retAge < 70 ? `Or retire a few years later: every extra year adds contributions and growth, and shortens how long the money must last.` : ''}</p></div></div></div>
      <div class="card mt"><div class="hd"><h2>Every ${Math.min(yrs, HY1 - HY0)}-year period since ${HY0}</h2><span class="sub small">today's dollars</span></div>${bars}
        <p class="small sub" style="margin:8px 0 0">Each bar: what your plan would have grown to, starting in that year. Bars above the line hit your number.</p></div>
      <div class="card mt"><h2>Will it last once you retire?</h2><div class="tout"><div><span>Lasts 30 years</span><b class="num ${succ >= 0.9 ? 'up' : 'dn'}">${pct(succ)}</b></div><div><span>Lasts 40 years</span><b class="num ${succ40 >= 0.9 ? 'up' : 'dn'}">${pct(succ40)}</b></div></div>
        <p class="small" style="margin:10px 0 0">Share of historical start years where withdrawing ${R.rate}% (raised with inflation each year) from a ${st} portfolio never ran out. ${succ < 0.9 ? 'Under 90% is risky: lower the rate or plan to be flexible in bad years.' : 'Strong. Retiring early (40+ years) is where lower rates matter most.'}</p></div></div></div>`;
}
function wirePlanX() {
  const sp = S.p, A = (sel, fn) => app.querySelectorAll(sel).forEach(fn);
  A('[data-ret]', r => r.oninput = () => { sp.ret[r.dataset.ret] = +r.value; liveRender(); }); A('[data-ret]', r => r.onchange = () => save());
  A('[data-goal]', i => i.oninput = () => { const g = sp.goals.find(x => x.id === i.dataset.goal); if (!g) return; g[i.dataset.k] = i.type === 'text' ? i.value : +i.value || 0; save(); liveRender(); });
  A('[data-delgoal]', b => b.onclick = () => { sp.goals = sp.goals.filter(g => g.id !== b.dataset.delgoal); save(); render(); });
  A('[data-act="addgoal"]', b => b.onclick = () => { const used = new Set(sp.goals.map(g => g.name)), k = GOAL_KINDS.find(k => !used.has(k[0])) || ['New goal'];
    sp.goals.push({ id: uid(), name: k[0], target: k[0] === 'Emergency fund' ? Math.round(3 * (perCtx().spend || 1000) / 100) * 100 : 2000, saved: 0, months: 12 }); save(); render(); });
}
