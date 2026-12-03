/* Ledgerline app shell: landing, navigation, shared views (activity, category detail), settings, import, events. */
const NAV = {
  p: [['home', 'Home', 'home'], ['checkup', 'Checkup', 'target'], ['accounts', 'Accounts', 'wallet'], ['credit', 'Credit', 'shield'], ['spend', 'Spending', 'pie'], ['invest', 'Invest', 'grow'], ['plan', 'Plan', 'plan'], ['txns', 'Activity', 'list']],
  b: [['home', 'Home', 'home'], ['checkup', 'Checkup', 'target'], ['spend', 'Spending', 'pie'], ['plan', 'Plan', 'plan'], ['reports', 'Reports', 'doc'], ['txns', 'Activity', 'list']]
};
const MODE = () => isBiz() ? MB : MP;
const fileInput = (cls = '') => `<input type="file" class="file ${cls}" accept=".csv,text/csv,.json,application/json" hidden multiple>`;

function shell(body) {
  const sp = SP(), key = isBiz() ? 'b' : 'p', nm = shortName(sp) || (isBiz() ? 'Your business' : 'You');
  const last = sp.txns.length ? sp.txns[sp.txns.length - 1].date : null;
  const sw = `<div class="modesw" role="tablist" aria-label="Mode"><button data-mode="personal" class="${!isBiz() ? 'on' : ''}" role="tab" aria-selected="${!isBiz()}">Personal</button><button data-mode="business" class="${isBiz() ? 'on' : ''}" role="tab" aria-selected="${isBiz()}">Business</button></div>`;
  return `<aside class="side"><a class="brand" href="#" data-go="home">${LOGO}Ledgerline</a>${sw}
    <div class="biz"><div class="av" style="${isBiz() ? '' : 'background:linear-gradient(135deg,var(--ai),#9a7bff)'}">${esc((nm.trim()[0] || 'L').toUpperCase())}</div><div style="min-width:0"><b>${esc(nm)}</b><span>${isSample(sp) ? 'Sample data' : last ? 'Through ' + dLabel(last) : 'Getting started'}</span></div></div>
    <nav class="nav" aria-label="Main">${NAV[key].map(([k, n, i]) => `<button data-go="${k}" class="${sp.view === k ? 'on' : ''}">${I(i)}${n}</button>`).join('')}</nav>
    <div class="foot"><div class="askcard"><b>${I('ai')}Ask Ledgerline</b><p>${isBiz() ? 'Questions about your business, answered in plain English.' : 'What should I pay? Can I afford it? Ask anything.'}</p><button class="btn ai" data-act="ask" style="width:100%">Ask a question</button></div>
    <div class="row" style="gap:6px"><label class="btn ghost" style="flex:1;justify-content:flex-start">${I('up')}Import CSV${fileInput()}</label><button class="btn ghost" data-act="settings" aria-label="Settings" style="padding:0 10px">${I('gear')}</button></div></div></aside>
  <header class="mtop">${sw}<span class="sp"></span><label class="btn ghost" aria-label="Import CSV" style="padding:0 10px">${I('up')}${fileInput()}</label><button class="btn ghost" data-act="settings" aria-label="Settings" style="padding:0 10px">${I('gear')}</button></header>
  <main class="main"><div class="wrap${UI.anim ? ' fade-in' : ''}">${isSample(sp) ? `<div class="row small" style="justify-content:space-between;background:var(--ai-soft);color:var(--ai);border-radius:12px;padding:9px 14px;margin-bottom:18px;font-weight:600"><span>${I('ai')} You're exploring sample data${isBiz() ? ' for a fictional café' : ' for a fictional person'}.</span><label style="cursor:pointer;text-decoration:underline">Use my own data${fileInput()}</label></div>` : ''}${body}</div></main>
  <nav class="bnav" aria-label="Main" style="grid-template-columns:repeat(${NAV[key].filter(n => key === 'b' || n[0] !== 'txns').length},1fr)">${NAV[key].filter(n => key === 'b' || n[0] !== 'txns').map(([k, n, i]) => `<button data-go="${k}" class="${sp.view === k ? 'on' : ''}">${I(i)}${n}</button>`).join('')}</nav>
  <button class="fab" data-act="ask" aria-label="Ask Ledgerline">${I('ai')}<span>Ask Ledgerline</span></button>`;
}
function viewLanding() {
  const tick = t => `<li>${I('check')}<span>${t}</span></li>`;
  return `<div class="ltop"><div class="land"><nav class="lnav"><a class="brand" href="#">${LOGO}Ledgerline</a><div class="row" style="gap:6px"><button class="btn ghost" data-act="sample">Try the demo</button><label class="btn p">${I('up')}<span>Import</span>${fileInput()}</label></div></nav>
  <section class="lhero"><span class="pill g">${I('lock')} Free · private · no sign-up</span>
    <h1>All your money.<br><em>Finally explained.</em></h1>
    <p>Cards, loans, spending, investments and your side business in one place, with an assistant that tells you what's going on and what to do next, in plain English.</p>
    <div class="row"><button class="btn p lg" data-act="sample">See it with sample data</button><label class="btn lg">${I('up')}Import a bank CSV${fileInput()}</label></div>
    <div class="trust"><span>${I('lock')}Your data never leaves your device</span><span>${I('check')}Works with any bank's CSV</span><span>${I('check')}Personal and business</span></div>
    <div class="shotwrap"><img src="img/hero.png" alt="The Ledgerline home screen: a money score, net worth, cash, spending and debt, with personalized next steps" onerror="this.parentNode.style.display='none'"></div></section></div></div>
  <div class="land"><section class="lmodes"><div class="card"><span class="pill ai">${I('user')} Personal</span><h3>See everything. <em class="serif" style="color:var(--ai)">Know what to do.</em></h3><p class="sub" style="margin:0">Not just "you owe $1,850, minimum $57." Ledgerline tells you what that balance costs, what to pay, and why.</p>
      <ul>${tick('Every card, loan and account in one view')}${tick('Debt payoff plan with your debt-free date')}${tick('Spending, subscriptions and upcoming bills')}${tick('"Can I afford it?" in one tap')}${tick('Investing: your style, your mix, bull/bear signals and a trade planner')}</ul></div>
    <div class="card"><span class="pill g">${I('store')} Business</span><h3>Real financials. <em class="serif">No accountant-speak.</em></h3><p class="sub" style="margin:0">Turn a business bank export into the statements a lender or buyer would ask for, plus a forecast you can steer.</p>
      <ul>${tick('Health score and plain-English insights')}${tick('Profit & loss, cash flow and balance sheet that tie out')}${tick('13-week cash forecast with what-if sliders')}${tick('"Can I afford to hire?" with the math shown')}${tick('One-click monthly report as a PDF')}</ul></div></section>
  <section class="lband"><div><span class="pill" style="background:rgba(245,158,11,.14);color:#b45309">${I('bull')} Invest</span><h2>Invest with a plan, <em>not a hunch.</em></h2><p class="sub" style="font-size:16.5px">Find your investing style, see exactly what to add to stay on target, check whether a stock's chart looks bullish or bearish, and size a trade so being wrong only costs a little. 35 plain-English lessons, with deeper notes for experts.</p></div>
    <div class="card" style="padding:22px"><div class="row" style="justify-content:space-between"><b>Signal check · sample</b><span class="pill g">Leaning bullish</span></div><div class="meter" style="margin:18px 0 8px"><i style="left:68%"></i></div><div class="row tiny sub" style="justify-content:space-between"><span>Bearish</span><span>Neutral</span><span>Bullish</span></div>
      <div class="tout" style="margin-top:16px"><div><span>Risk/reward</span><b class="num">2.0 : 1</b></div><div><span>Shares</span><b class="num">16</b></div><div><span>If wrong</span><b class="num dn">−$96</b></div><div><span>Break-even win rate</span><b class="num">33%</b></div></div></div></section>
  <section class="lband"><div><span class="pill ai">${I('ai')} Built-in assistant</span><h2>Ask your money <em>anything.</em></h2><p class="sub" style="font-size:16.5px">"What should I pay on my cards?" "How do I get out of debt fastest?" "Why was profit down in March?" "What's APR?" Get answers from your own numbers, with the reasoning shown, so you learn as you go.</p></div>
    <div class="card" style="padding:18px;display:flex;flex-direction:column;gap:10px"><div class="msg me">What should I pay on my Chase card?</div><div class="msg bot"><p>You owe <b>$1,850</b> on a $3,000 limit, so you're using <b>62%</b> of it. Over 30% can pull your credit score down.</p><p>At 24.99% APR that balance costs about <b>$38.53 a month</b> in interest. Paying only the $57 minimum would take <b>4 years and 7 months</b> and cost $1,266 in interest.</p><p><b>What I'd do:</b> pay $207 this month. It's your highest rate, so extra here saves the most.</p></div></div></section>
  <section class="drop" id="drop"><div class="empty" style="padding:0"><div class="ic">${I('up')}</div></div><h2 style="margin:0 0 6px;font-size:20px">Drop a bank or card CSV here</h2><p class="sub small" style="margin:0 0 16px">Chase, Bank of America, Wells Fargo, Capital One, Discover, Mercury and more. Anything with a date and an amount.</p><label class="btn p">Choose a file${fileInput()}</label></section>
  <footer class="lfoot"><span>Ledgerline · built by a finance student</span><span>Education, not financial, tax or investment advice.</span></footer></div>`;
}
function viewOnboard() {
  const b = isBiz();
  return `<div class="ph"><div><div class="eyebrow">${b ? 'Business' : 'Personal'}</div><h1>${b ? 'Set up your <em>business</em>' : "Let's set up <em>your money</em>"}</h1></div></div>
  <div class="grid ${b ? 'g2' : 'g3'}">
    <div class="card empty"><div class="ic">${I('up')}</div><h2 style="font-size:24px">Import a CSV</h2><p class="small">${b ? 'Export your business checking activity as CSV from your bank.' : 'Export checking or credit card activity from your bank\'s website.'}</p><label class="btn p">${I('up')}Choose file${fileInput()}</label></div>
    ${b ? '' : `<div class="card empty"><div class="ic">${I('card')}</div><h2 style="font-size:24px">Add accounts</h2><p class="small">Cards, loans, savings and investments. Takes a minute.</p><button class="btn p" data-act="addacct">${I('plus')}Add account</button></div>`}
    <div class="card empty"><div class="ic">${I('ai')}</div><h2 style="font-size:24px">Explore a sample</h2><p class="small">${b ? 'A fictional café with 6 months of data.' : 'A fictional 24-year-old with cards, loans and a side hustle.'}</p><button class="btn" data-act="sample1">Load the sample</button></div></div>`;
}
function viewDrill(c) {
  const sp = SP(), M = MODE(), isIn = ['inc', 'rev'].includes(M.CATS[c]), tx = sp.txns.filter(t => t.cat === c && (isIn ? t.amt > 0 : t.amt < 0)).map(t => Object.assign({}, t, { amt: -Math.abs(t.amt) })), ks = [...new Set(sp.txns.map(t => mKey(t.date)))].sort();
  const ser = ks.map(k => [k, -sum(tx.filter(t => mKey(t.date) === k).map(t => t.amt))]), a3 = avg(ser.slice(-3).map(s => s[1])), lastV = ser.length ? ser[ser.length - 1][1] : 0, prevV = ser.length > 1 ? ser[ser.length - 2][1] : null;
  const by = {}; for (const t of tx.filter(t => ks.slice(-3).includes(mKey(t.date)))) { const k = merchantKey(t.desc) || t.desc; by[k] = by[k] || { name: pretty(t.desc), tot: 0, n: 0 }; by[k].tot -= t.amt; by[k].n++; }
  const pay = Object.values(by).sort((a, b) => b.tot - a.tot).slice(0, 8), col = PAL[Object.keys(M.CATS).indexOf(c) % PAL.length];
  const inc3 = isBiz() ? (books(sp) ? avg(lastM(books(sp), 3).map(m => m.revenue)) : 0) : (pbooks(sp) ? pbooks(sp).inc3 : 0);
  return `<button class="btn ghost" data-drill="" style="margin:-6px 0 6px -10px">${I('back')}Spending</button>
  <div class="ph"><div><div class="eyebrow">Category</div><h1>${esc(c)}</h1></div><button class="chip" data-q="${isBiz() ? `How much did I spend on ${esc(c.toLowerCase())}?` : `How much did I spend on ${esc(c.toLowerCase())}?`}">${I('ai')}Ask about this</button></div>
  <div class="grid g3">${kpi('Average per month', 'Last 3 months.', fmt(a3), `${fmt(a3 * 12)} a year`, 'sub')}${kpi(`Share of ${isBiz() ? 'sales' : 'income'}`, '', inc3 ? pct(a3 / inc3) : '—', 'last 3 months', 'sub')}${kpi('Latest month', '', fmt(lastV), prevV == null ? '' : `${lastV >= prevV ? '▲' : '▼'} ${fmt(Math.abs(lastV - prevV))} vs month before`, prevV == null ? '' : lastV > prevV ? 'dn' : 'up')}</div>
  <div class="grid g21 mt"><div class="card"><div class="hd"><h2>By month</h2></div>${miniBars(ser.slice(-12), col)}</div>
    <div class="card"><div class="hd"><h2>Who you paid</h2><span class="sub small">Last 3 months</span></div><div class="slist">${pay.map(p => `<div class="it"><div style="flex:1;min-width:0"><b style="font-size:14px">${esc(p.name)}</b><div class="tiny sub">${p.n} payment${p.n > 1 ? 's' : ''}</div></div><b class="num">${fmt(p.tot)}</b></div>`).join('') || '<p class="sub small">Nothing in the last 3 months.</p>'}</div></div></div>
  <div class="card mt"><div class="hd"><h2>Recent transactions</h2><button class="btn ghost" data-act="txcat" data-c="${esc(c)}">Recategorize in Activity</button></div><div class="scroll"><table><tr><th>Date</th><th>Description</th><th class="n">Amount</th></tr>${tx.slice(-15).reverse().map(t => `<tr><td class="sub">${dLabel(t.date)}</td><td style="white-space:normal">${esc(t.desc)}</td><td class="n num">${fmt2(-t.amt)}</td></tr>`).join('')}</table></div></div>`;
}
function viewSpendB(X) {
  const { sp, B } = X, n = sp.sper === '1' ? 1 : sp.sper === '3' ? 3 : B.months.length, cur = B.months.slice(-n), prev = B.months.length >= 2 * n ? B.months.slice(-2 * n, -n) : null;
  const by = ms => { const set = new Set(ms), o = {}; for (const t of sp.txns) if (t.amt < 0 && set.has(mKey(t.date)) && MB.spendTypes.includes(CATS_B[t.cat] || 'unc')) o[t.cat] = (o[t.cat] || 0) - t.amt; return o; };
  const cs = by(cur), ps = prev ? by(prev) : null, rev = sum(cur.map(k => B.M[k].revenue)), tot = sum(Object.values(cs));
  const items = Object.entries(cs).sort((a, b) => b[1] - a[1]).map(([c, v]) => [c, v, ps && ps[c] ? v / ps[c] - 1 : null, PAL[Object.keys(CATS_B).indexOf(c) % PAL.length]]);
  const fixedC = ['Rent', 'Payroll', 'Software', 'Insurance', 'Utilities', 'Interest expense'], fixed = sum(items.filter(i => fixedC.includes(i[0])).map(i => i[1]));
  return `<div class="ph"><div><div class="eyebrow">Spending · ${n === 1 ? mName(cur[0]) : mLabel(cur[0]) + ' – ' + mLabel(cur[cur.length - 1])}</div><h1>Where the money <em>goes</em></h1></div>${seg('data-sper', sp.sper, [['1', 'Last month'], ['3', '3 months'], ['all', 'All time']])}</div>
  <div class="grid g12"><div class="card">${donut(donutItems(items), 'Spent')}
    <div class="grid g2" style="gap:10px;margin-top:16px"><div><div class="sub tiny">Total spent</div><div class="num" style="font-size:20px;font-weight:700">${fmt(tot)}</div><div class="tiny sub">${pct(tot / (rev || 1))} of sales</div></div><div><div class="sub tiny">Fixed costs <span class="tip" data-t="Costs that stay about the same no matter how much you sell: rent, payroll, software, insurance, utilities, interest." tabindex="0">?</span></div><div class="num" style="font-size:20px;font-weight:700">${fmt(fixed)}</div><div class="tiny sub">${pct(fixed / (tot || 1))} of spending</div></div></div></div>
    <div class="card"><div class="hd"><h2>By category</h2><span class="sub small">Tap to dig in</span></div>${catRows(items, rev, 'sales')}</div></div>${vendorCard(X)}`;
}
function viewTxns() {
  const sp = SP(), M = MODE(), q = UI.q.toLowerCase(), list = sp.txns.filter(t => (!UI.onlyUnc || t.cat === 'Uncategorized') && (!q || t.desc.toLowerCase().includes(q) || t.cat.toLowerCase().includes(q))).slice().reverse();
  const unc = sp.txns.filter(t => t.cat === 'Uncategorized').length, lim = UI.txLim || 50, shown = list.slice(0, lim), opts = c => Object.keys(M.CATS).map(n => `<option ${n === c ? 'selected' : ''}>${n}</option>`).join('');
  if (!sp.txns.length) return `<div class="ph"><div><div class="eyebrow">Activity</div><h1>Transactions</h1></div></div>${noTxns(isBiz() ? 'business bank activity' : 'bank or card activity')}`;
  return `<div class="ph"><div><div class="eyebrow">${sp.txns.length.toLocaleString()} transactions${unc ? ` · ${unc} need a category` : ''}</div><h1>Activity</h1></div><button class="btn" data-act="csvtx">${I('down')}Export</button></div>
  <div class="row" style="margin-bottom:14px"><input type="search" id="q" placeholder="Search payee or category" value="${esc(UI.q)}" style="flex:1;min-width:200px;max-width:360px" aria-label="Search transactions">${seg('data-unc', UI.onlyUnc ? 1 : 0, [[0, 'All'], [1, `Needs review${unc ? ' (' + unc + ')' : ''}`]])}</div>
  <div class="card"><p class="sub small" style="margin:0 0 10px">Change a category and Ledgerline offers to apply it to every transaction from the same payee, and remembers it for future imports.</p>
  <div class="scroll"><table><tr><th>Date</th><th>Description</th><th>Category</th><th class="n">Amount</th></tr>
  ${shown.map(t => `<tr><td class="sub">${dLabel(t.date)}</td><td style="white-space:normal;min-width:180px">${esc(t.desc)}</td><td><select data-cat="${t.id}" aria-label="Category">${opts(t.cat)}</select></td><td class="n num ${t.amt < 0 ? '' : 'up'}">${fmt2(t.amt)}</td></tr>`).join('')}
  </table></div>${list.length > lim ? `<div class="row" style="justify-content:space-between;margin-top:12px;gap:8px;flex-wrap:wrap"><span class="sub small">Showing the latest ${lim} of ${list.length.toLocaleString()}. Search to narrow down.</span><button class="btn" data-act="txmore">Show ${Math.min(100, list.length - lim)} more</button></div>` : ''}</div>`;
}
/* Every outside fact the app relies on, with its value, date and source, plus how each estimate is made. */
function openSources() {
  const d = document.createElement('div'); d.className = 'modal'; d.setAttribute('role', 'dialog'); d.setAttribute('aria-modal', 'true');
  const row = (what, val, src) => `<div class="srow"><div><b>${what}</b><div class="tiny sub">${src}</div></div><span class="num">${val}</span></div>`;
  const tiers = CR_TIERS.map(t => `${t[2]} ${t[0]}–${t[1]}: car ${t[3]}%${t[4] ? `, mortgage ${t[4]}%` : ''}`).join(' · ');
  const mixes = Object.entries(MIXES).map(([n, w]) => `${n} ${realRate(w).toFixed(1)}%`).join(' · ');
  d.innerHTML = `<div class="card fade-in" style="width:min(680px,100%)"><div class="hd"><h2 style="font-size:18px">Sources &amp; assumptions</h2><button class="btn ghost" data-x aria-label="Close" style="padding:0 10px">${I('x')}</button></div>
  <p class="small sub" style="margin:0 0 12px">Your own numbers come only from the accounts and transactions you enter. Everything else is listed here with where it comes from. Rates change; these were checked in December 2026.</p>
  <h3 class="srch">Fixed for ${LIMITS.year} (official)</h3>
  ${row('IRA / Roth IRA contribution limit', fmt(LIMITS.ira), 'IRS, 2026 limits (irs.gov). Roth phases out from $153k single / $242k married.')}
  ${row('401(k) employee limit', fmt(LIMITS.k401), 'IRS, 2026 limits (irs.gov). Extra catch-up allowed from age 50.')}
  ${row('HSA limit, self / family', `${fmt(LIMITS.hsa)} / ${fmt(LIMITS.hsaF)}`, 'IRS Rev. Proc. 2025-19.')}
  ${row('Pattern day-trader rule', 'replaced', 'FINRA: replaced by intraday margin rules on June 4, 2026; brokers may phase in until Oct 2027. $2,000 margin minimum remains.')}
  <h3 class="srch">Market rates (change often)</h3>
  ${row('High-yield savings used in tips', `~${HYSA}%`, 'Set a little under top online accounts (about 4.3–5.0%, Dec 2026; NerdWallet, Motley Fool rate surveys).')}
  ${row('Loan rates by credit tier', 'see Credit', `Car loans: Experian State of the Automotive Finance Market, Q2 2026. Mortgages: national averages by score, Nov 2026. ${tiers}.`)}
  ${row('SBA 7(a) loan', '≈9.5–13.5%', 'SBA maximums: prime (7% in Dec 2026) + 3 to 6.5 points, by loan size.')}
  ${row('Bank term loan / line of credit', '≈8–13%', 'Typical ranges from lender marketplaces (NerdWallet, Lendio). Your quote depends on credit, time in business and collateral.')}
  <h3 class="srch">History and research</h3>
  ${row('Stock, bond and inflation history', '1872–2025', 'Robert Shiller\'s market data (S&P composite total return, 10-year Treasury, CPI). Uses yearly averages, so single years can differ a few points from calendar-year figures.')}
  ${row('Typical yearly return after inflation, 30-year periods since 1928', 'by mix', mixes + '. Every projection in the app uses this one basis and shows results in today\'s dollars.')}
  ${row('Retirement savings by age', '1× at 30 … 10× at 67', 'Fidelity\'s savings guideline (multiples of salary).')}
  ${row('Safe withdrawal rate', '4%', 'William Bengen (1994) and the Trinity study; a rule of thumb, not a guarantee.')}
  ${row('Credit score weights', '35 / 30 / 15 / 10 / 10', 'FICO: payment history, amounts owed, length of history, new credit, credit mix (myFICO).')}
  <h3 class="srch">How each estimate is made</h3>
  ${row('Credit score', 'estimate ±25', 'A points model using FICO\'s published weights and your answers. Not from a credit bureau; your real scores vary by bureau and model.')}
  ${row('30-day cash forecast', 'tested', 'Paychecks and bills on their usual days, plus your everyday spending pace over the last 60 days. The app re-runs it from past dates in your own history and shows how far off it was.')}
  ${row('13-week business forecast', 'tested', 'Recurring bills on their usual days, other costs at their 12-week weekly average, sales following half the recent trend. Range = normal weekly swings over 13 weeks. Tested on your history the same way.')}
  ${row('Rules of thumb', 'guides', '50/30/20 budget (Elizabeth Warren, All Your Worth, 2005); 3–6 months emergency fund; under 30% card use. Common planning guides, not laws.')}
  ${row('Business cost ranges', 'guides', 'Typical shares of sales by industry from common small-business guidance (e.g. restaurant prime cost, retail margins). Real numbers vary by location and model.')}
  <p class="tiny mute" style="margin:12px 0 0">Education, not financial, tax or investment advice.</p>
  <button class="btn p" data-x style="margin-top:12px">Done</button></div>`;
  document.body.appendChild(d); const close = () => d.remove();
  d.querySelectorAll('[data-x]').forEach(b => b.onclick = close); d.onclick = e => { if (e.target === d) close(); };
  document.addEventListener('keydown', function esc(e) { if (e.key === 'Escape') { close(); document.removeEventListener('keydown', esc); } });
}
function openSettings() {
  const sp = SP(), d = document.createElement('div'); d.className = 'modal'; d.setAttribute('role', 'dialog'); d.setAttribute('aria-modal', 'true');
  d.innerHTML = `<div class="card fade-in"><div class="hd"><h2 style="font-size:18px">Settings</h2><button class="btn ghost" data-x aria-label="Close" style="padding:0 10px">${I('x')}</button></div>
  <div class="grid" style="gap:14px"><label class="field">${isBiz() ? 'Business name' : 'Your name'}<input type="text" id="s_name" value="${esc(shortName(sp))}"></label>
  ${isBiz() ? `<label class="field">Opening cash balance<input type="number" id="s_open" value="${sp.open}"><span class="tiny mute" style="font-weight:500">The bank balance the day before your first transaction. Filled in automatically when your CSV has a balance column.</span></label>
  <label class="field">Minimum cash to keep<input type="number" id="s_min" value="${sp.minCash}" step="500"></label>` : ''}
  <div class="field aikey">Claude AI assistant <span class="pill ${aiKey() ? 'g' : ''}" style="margin-left:4px">${aiKey() ? 'Connected' : 'Off'}</span>
    <span class="tiny mute" style="font-weight:500">Paste an Anthropic API key to have Claude answer your questions with your real numbers. Get one at console.anthropic.com (usage is billed to your Anthropic account, typically a few cents per question). The key is saved <b>only in this browser</b>, is never included in exports, and is sent only to Anthropic.</span>
    <div class="row" style="gap:8px"><input type="password" id="s_key" placeholder="${aiKey() ? '•••••••• saved' : 'sk-ant-…'}" autocomplete="off" style="flex:1;min-width:0"><button class="btn" data-s="key">${aiKey() ? 'Replace' : 'Save'}</button>${aiKey() ? '<button class="btn" data-s="nokey" style="color:var(--neg)">Remove</button>' : ''}</div></div>
  <div class="field">Appearance${seg('data-theme-set', S.theme, [['auto', 'Auto'], ['light', 'Light'], ['dark', 'Dark']])}</div>
  <div class="field">Install as an app<span class="tiny sub" style="font-weight:500">${window.matchMedia && matchMedia('(display-mode: standalone)').matches ? 'You are using the installed app. ✓' : `<b>iPhone/iPad:</b> open this page in Safari, tap Share, then <b>Add to Home Screen</b>. <b>Android/Chrome:</b> ${UI.installEvt ? '' : 'tap ⋮ then <b>Install app</b>, or '}use the button below. <b>Computer:</b> click the install icon in the address bar. It opens full-screen, works offline, and keeps your data on this device.`}</span>${UI.installEvt ? '<button class="btn p" data-s="install" style="margin-top:6px">Install Ledgerline</button>' : ''}</div>
  <div class="row" style="border-top:1px solid var(--line);padding-top:14px"><button class="btn" data-s="sample">Load sample data</button><button class="btn" data-s="clear" style="color:var(--neg)">Delete ${isBiz() ? 'business' : 'personal'} data</button></div>
  <button class="btn" data-s="sources">Sources &amp; assumptions</button>
  <p class="tiny mute" style="margin:0">Everything is stored in this browser only. Clearing your browser data removes it.</p>
  <button class="btn p" data-x>Done</button></div></div>`;
  document.body.appendChild(d);
  const close = () => { d.remove(); render(); };
  d.querySelectorAll('[data-x]').forEach(b => b.onclick = close); d.onclick = e => { if (e.target === d) close(); };
  d.querySelector('#s_name').onchange = e => { sp.name = e.target.value.trim(); save(); };
  const so = d.querySelector('#s_open'); if (so) so.onchange = e => { sp.open = +e.target.value || 0; save(); };
  const sm = d.querySelector('#s_min'); if (sm) sm.onchange = e => { sp.minCash = +e.target.value || 0; save(); };
  d.querySelectorAll('[data-theme-set]').forEach(b => b.onclick = () => { S.theme = b.dataset.themeSet; save(); applyTheme(); d.querySelectorAll('[data-theme-set]').forEach(x => x.classList.toggle('on', x === b)); });
  { const ib = d.querySelector('[data-s="install"]'); if (ib) ib.onclick = async () => { const ev = UI.installEvt; if (!ev) return; ev.prompt(); const r = await ev.userChoice; UI.installEvt = null; d.remove(); toast(r && r.outcome === 'accepted' ? 'Installed. Open it from your home screen.' : 'Install cancelled'); }; }
  d.querySelector('[data-s="key"]').onclick = () => { const v = d.querySelector('#s_key').value.trim(); if (!v) return; if (!/^sk-ant-/.test(v) && !confirm("That doesn't look like an Anthropic key (they start with sk-ant-). Save it anyway?")) return; setAiKey(v); d.remove(); openSettings(); toast('Claude connected. Open the assistant and ask anything.'); };
  const nk = d.querySelector('[data-s="nokey"]'); if (nk) nk.onclick = () => { setAiKey(''); d.remove(); openSettings(); toast('Claude key removed from this browser.'); };
  d.querySelector('[data-s="sources"]').onclick = () => { d.remove(); openSources(); };
  d.querySelector('[data-s="sample"]').onclick = () => { d.remove(); loadSamples(isBiz() ? 'b' : 'p'); };
  d.querySelector('[data-s="clear"]').onclick = () => { if (confirm(`Delete all ${isBiz() ? 'business' : 'personal'} data from this device?`)) { if (isBiz()) S.b = blankB(); else S.p = blankP(); CHAT[isBiz() ? 'b' : 'p'].length = 0; save(); close(); } };
}
function loadSamples(which) {
  if (!which || which === 'p') loadSamplePersonal(); if (!which || which === 'b') loadSampleBiz();
  if (!which) S.mode = 'personal'; CHAT.p.length = 0; CHAT.b.length = 0; UI.drill = null; UI.anim = true; save(); render(); window.scrollTo(0, 0);
  toast(which === 'b' ? 'Loaded a sample café' : which === 'p' ? 'Loaded a sample person' : 'Loaded sample data. Switch to Business to see the café.');
}
function readFiles(files) {
  const fs = [...files]; if (!fs.length) return;
  if (!hasData(S.p) && !hasData(S.b)) S.mode = 'personal';
  const sp = SP(), M = MODE(); let n = 0, added = 0;
  if (isSample(sp)) { if (isBiz()) S.b = blankB(); else S.p = blankP(); CHAT[isBiz() ? 'b' : 'p'].length = 0; }
  fs.forEach(f => { const r = new FileReader(); r.onload = () => { const s2 = SP();
    const txt = String(r.result);
    if (/^\s*\{/.test(txt) || isBrokerCSV(txt)) { try { S.mode = 'personal'; const k = /^\s*\{/.test(txt) ? importSnapshot(JSON.parse(txt)) : importBrokerCSV(txt); const p = S.p; p.view = 'invest'; p.inv.tab = 'trades'; save(); render(); window.scrollTo(0, 0); toast(`Loaded ${k} trades. Stored only on this device.`); } catch (e) { toast(e.message || 'Could not read that file'); } ++n; return; }
    try { const res = readBankCSV(txt); added += addTxns(M, s2, res.rows); if (isBiz() && res.open != null && isFinite(res.open) && !s2.open) s2.open = Math.round(res.open * 100) / 100; } catch (e) { toast(e.message); }
    if (++n === fs.length && added) { s2.view = 'home'; UI.anim = true; save(); render(); toast(`Imported ${added} transactions into ${isBiz() ? 'Business' : 'Personal'}`); } }; r.readAsText(f); });
}
function goTo(view, ds = {}) {
  const sp = SP(); sp.view = view; if (ds.rep) sp.rep = ds.rep; if (ds.ptab) sp.plan = ds.ptab; if (ds.itab) sp.inv.tab = ds.itab;
  UI.drill = ds.drill !== undefined ? ds.drill || null : view === 'spend' ? UI.drill : null; if (ds.q2) UI.q = ds.q2; UI.txLim = 50;
  UI.anim = true; save(); render(); window.scrollTo(0, 0);
}

/* ---------------- render & events ---------------- */
function pageBody() {
  const sp = SP();
  const valid = NAV[isBiz() ? 'b' : 'p'].map(n => n[0]); if (!valid.includes(sp.view)) sp.view = 'home';
  if (!hasData(sp)) return viewOnboard();
  if (sp.view === 'txns') return viewTxns();
  if (isBiz()) { const X = bizCtx();
    return !X ? viewOnboard() : sp.view === 'spend' ? (UI.drill ? viewDrill(UI.drill) : viewSpendB2(X)) : sp.view === 'plan' ? viewPlanB(X) : sp.view === 'reports' ? viewReportsB(X) : sp.view === 'checkup' ? viewCheckupB(X) : viewHomeB(X); }
  const X = perCtx();
  return sp.view === 'spend' ? (UI.drill ? viewDrill(UI.drill) : viewSpendP2(X)) : sp.view === 'plan' ? viewPlanP(X) : sp.view === 'invest' ? viewInvest(X) : sp.view === 'checkup' ? viewCheckup(X) : sp.view === 'credit' ? viewCredit(X) : sp.view === 'accounts' ? viewAccountsP(X) : viewHomeP(X);
}
function render() {
  applyTheme();
  if (!hasData(S.p) && !hasData(S.b)) { app.innerHTML = viewLanding(); wire(); return; }
  app.innerHTML = shell(pageBody()); if (UI.anim) countUp(); UI.anim = false; wire(); segFit();
}
/* keep the chosen section tab in view on narrow screens, and fade the edge when more tabs are off-screen */
function segFit() { document.querySelectorAll('.stabs .seg').forEach(s => { const on = s.querySelector('button.on'); if (on && s.scrollWidth > s.clientWidth) s.scrollLeft = Math.max(0, on.offsetLeft - (s.clientWidth - on.offsetWidth) / 2); const f = () => s.classList.toggle('more', s.scrollLeft + s.clientWidth < s.scrollWidth - 4); f(); s.onscroll = f; }); }
/* live update: rebuild the page off-screen and patch only what changed, so a slider keeps working mid-drag */
function morph(a, b) {
  if (a.nodeType !== b.nodeType || a.nodeName !== b.nodeName) { a.replaceWith(b); return; }
  if (a.nodeType === 3 || a.nodeType === 8) { if (a.data !== b.data) a.data = b.data; return; }
  if (a.nodeType !== 1) return;
  const keepOpen = a.nodeName === 'DETAILS';
  for (const at of [...b.attributes]) if (a.getAttribute(at.name) !== at.value && !(keepOpen && at.name === 'open')) a.setAttribute(at.name, at.value);
  for (const at of [...a.attributes]) if (!b.hasAttribute(at.name) && !(keepOpen && at.name === 'open')) a.removeAttribute(at.name);
  if (/INPUT|SELECT|TEXTAREA/.test(a.nodeName)) { if (a !== document.activeElement && b.value !== undefined && a.value !== b.value) a.value = b.value; if (a.nodeName !== 'SELECT') return; }
  const ac = [...a.childNodes], bc = [...b.childNodes];
  for (let i = 0; i < Math.max(ac.length, bc.length); i++) { if (!ac[i]) a.appendChild(bc[i]); else if (!bc[i]) ac[i].remove(); else morph(ac[i], bc[i]); }
}
let liveQ = 0;
function liveRender() {
  if (liveQ) return; liveQ = requestAnimationFrame(() => { liveQ = 0;
    if (!hasData(S.p) && !hasData(S.b)) return; const t = document.createElement('div'); t.innerHTML = shell(pageBody());
    const ac = [...app.childNodes], bc = [...t.childNodes]; for (let i = 0; i < Math.max(ac.length, bc.length); i++) { if (!ac[i]) app.appendChild(bc[i]); else if (!bc[i]) ac[i].remove(); else morph(ac[i], bc[i]); }
    app.querySelectorAll('.fade-in').forEach(e => e.classList.remove('fade-in')); wire(); document.querySelectorAll('.stabs .seg').forEach(s => s.classList.toggle('more', s.scrollLeft + s.clientWidth < s.scrollWidth - 4)); });
}
/* numbers count up from zero when a page opens */
function countUp() {
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  app.querySelectorAll('.kpi .v, .ihero .big, .ring .in b, .tout b, .gnum b, .credlink b').forEach(el => {
    const txt = el.textContent, m = txt.match(/^([^\d]*?)([\d,]+(?:\.\d+)?)(.*)$/); if (!m || el.children.length) return;
    const target = parseFloat(m[2].replace(/,/g, '')), dp = (m[2].split('.')[1] || '').length, t0 = performance.now(), dur = 900;
    const step = t => { const k = Math.min(1, (t - t0) / dur), e = 1 - Math.pow(1 - k, 3), v = target * e;
      el.textContent = m[1] + v.toLocaleString('en-US', { minimumFractionDigits: dp, maximumFractionDigits: dp }) + m[3]; if (k < 1) requestAnimationFrame(step); else el.textContent = txt; };
    requestAnimationFrame(step); });
}
function wire() {
  const sp = SP(), A = (sel, fn) => app.querySelectorAll(sel).forEach(fn);
  A('[data-go]', b => b.onclick = e => { e.preventDefault(); goTo(b.dataset.go, b.dataset); });
  A('[data-drill]', b => b.onclick = () => { SP().view = 'spend'; UI.drill = b.dataset.drill || null; UI.anim = true; save(); render(); window.scrollTo(0, 0); });
  A('.file', i => i.onchange = () => { readFiles(i.files); i.value = ''; });
  A('[data-q]', b => b.onclick = () => ask(b.dataset.q));
  A('[data-mode]', b => b.onclick = () => { if (S.mode === b.dataset.mode) return; S.mode = b.dataset.mode; UI.drill = null; UI.q = ''; UI.onlyUnc = false; UI.anim = true; save(); render(); window.scrollTo(0, 0); });
  const dz = $('#drop'); if (dz) { dz.ondragover = e => { e.preventDefault(); dz.classList.add('over'); }; dz.ondragleave = () => dz.classList.remove('over'); dz.ondrop = e => { e.preventDefault(); dz.classList.remove('over'); readFiles(e.dataTransfer.files); }; }
  document.body.ondragover = e => e.preventDefault(); document.body.ondrop = e => { e.preventDefault(); if (e.dataTransfer.files.length) readFiles(e.dataTransfer.files); };
  A('[data-act]', b => b.onclick = e => { const a = b.dataset.act;
    if (a === 'sample') loadSamples(); if (a === 'sample1') loadSamples(isBiz() ? 'b' : 'p');
    if (a === 'ckall') { const D = [...app.querySelectorAll('details.ck')], o = D.some(d => !d.open); D.forEach(d => d.open = o); b.textContent = o ? 'Close all' : 'Open all'; }
    if (a === 'txmore') { UI.txLim = (UI.txLim || 50) + 100; render(); }
    if (a === 'ask') openDrawer(); if (a === 'settings') openSettings(); if (a === 'sources') openSources(); if (a === 'print') window.print();
    if (a === 'addacct') openAcctForm(null, b.dataset.g);
    if (a === 'reset') { sp.scen = { rev: 0, exp: 0 }; save(); render(); }
    if (a === 'txcat') { sp.view = 'txns'; UI.q = b.dataset.c; UI.drill = null; save(); render(); window.scrollTo(0, 0); }
    if (a === 'csvtx') download(`ledgerline-${S.mode}-transactions.csv`, [['date', 'description', 'category', 'amount']].concat(sp.txns.map(t => [t.date, t.desc, t.cat, t.amt.toFixed(2)])));
    if (a === 'csvfc') { const X = bizCtx(); download('ledgerline-13-week-forecast.csv', [['week_start', 'cash_in', 'cash_out', 'net', 'ending_cash']].concat(X.F.weeks.map(w => [w.ws, w.inflow.toFixed(2), w.outflow.toFixed(2), w.net.toFixed(2), w.cash.toFixed(2)]))); }
    if (a === 'csvstmt') { const X = bizCtx(), t = document.createElement('table'); t.innerHTML = '<tr><th></th>' + X.B.months.map(k => `<th>${mLabel(k)}</th>`).join('') + '<th>Total</th></tr>' + stmtRows(sp, X.B, sp.rep);
      download(`ledgerline-${sp.rep}.csv`, [...t.querySelectorAll('tr')].map(tr => [...tr.children].map(td => td.textContent.replace(/[$,]/g, '').replace(/^\((.*)\)$/, '-$1').replace('−', '-')))); } });
  A('[data-edit]', b => b.onclick = () => openAcctForm(b.dataset.edit));
  A('[data-rep]', b => { if (!b.dataset.go) b.onclick = () => { sp.rep = b.dataset.rep; save(); render(); }; });
  A('[data-sper]', b => b.onclick = () => { sp.sper = b.dataset.sper; save(); render(); });
  A('[data-st]', b => b.onclick = () => { const i = b.dataset.st.indexOf(':'); S.ui = S.ui || {}; S.ui[b.dataset.st.slice(0, i)] = b.dataset.st.slice(i + 1); save(); render(); });
  wireSpendx();
  A('a[href^="#ck-"]', a => a.onclick = () => { const d = document.getElementById(a.getAttribute('href').slice(1)); if (d) d.open = true; });
  A('[data-ptab]', b => { if (!b.dataset.go) b.onclick = () => { sp.plan = b.dataset.ptab; save(); render(); }; });
  A('[data-method]', b => b.onclick = () => { sp.method = b.dataset.method; save(); render(); });
  A('[data-growr]', b => b.onclick = () => { sp.grow.r = +b.dataset.growr; save(); render(); });
  A('[data-unc]', b => b.onclick = () => { UI.onlyUnc = b.dataset.unc === '1'; render(); });
  A('[data-affk]', b => b.onclick = () => { sp.aff.kind = b.dataset.affk; save(); render(); });
  const aa = $('#aff_amt'); if (aa) aa.oninput = () => { sp.aff.amt = Math.max(0, +aa.value || 0); save(); liveRender(); };
  const aw = $('#aff_wk'); if (aw) aw.onchange = () => { sp.aff.wk = +aw.value; save(); render(); };
  const live = (sel, show, set) => A(sel, r => { r.oninput = () => { set(r, +r.value); liveRender(); }; r.onchange = () => save(); });
  live('[data-scen]', v => (v > 0 ? '+' : '') + v + '%', (r, v) => sp.scen[r.dataset.scen] = v);
  live('[data-min]', v => fmt(v, { short: 1 }), (r, v) => sp.minCash = v);
  live('[data-extra]', v => fmt(v), (r, v) => sp.extra = v);
  live('[data-grow]', v => fmt(v), (r, v) => sp.grow[r.dataset.grow] = v);
  if (isBiz()) wireBizx();
  if (!isBiz() && sp.view === 'invest') wireInvest(); if (!isBiz() && sp.view === 'credit') wireCredit(); if (!isBiz() && sp.view === 'plan') wirePlanX();
  A('[data-cat]', s => s.onchange = () => { const t = sp.txns.find(x => x.id === s.dataset.cat); if (!t) return; t.cat = s.value; const key = merchantKey(t.desc);
    const same = sp.txns.filter(x => x !== t && merchantKey(x.desc) === key && x.cat !== s.value && Math.sign(x.amt) === Math.sign(t.amt));
    if (key && same.length && confirm(`Also set ${same.length} other "${key}" transaction${same.length > 1 ? 's' : ''} to ${s.value}, and remember it for future imports?`)) { same.forEach(x => x.cat = s.value); sp.rules = sp.rules.filter(r => r[0] !== key); sp.rules.unshift([key, s.value]); }
    save(); render(); });
  const q = $('#q'); if (q) q.oninput = () => { UI.q = q.value; const p = q.selectionStart; render(); const n = $('#q'); n.focus(); n.setSelectionRange(p, p); };
}
UI.anim = true; render();

/* installable app: keep the browser's install prompt for the Settings button */
window.addEventListener('beforeinstallprompt', e => { e.preventDefault(); UI.installEvt = e; });
