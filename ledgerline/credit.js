/* Ledgerline credit score estimate. Not a real score: no credit pull, no bureau data.
   A points model built on how FICO-style scores weigh payment history (35%), amounts owed (30%),
   length of history (15%), new credit (10%) and credit mix (10%), using the user's own accounts and answers. */
const CR_Q = [
  ['late', 'Late payments', 'Any payment 30+ days late in the last 7 years?', [['none', 'Never'], ['old', 'Once, 2+ years ago'], ['one', 'Once, in the last 2 years'], ['many', 'More than once'], ['bad', 'Collections, 90+ days late or default']]],
  ['oldest', 'Oldest account', 'How long ago did you open your first card or loan?', [[0.5, 'Under 1 year'], [1.5, '1–2 years'], [3, '2–4 years'], [5.5, '4–7 years'], [9, '7–12 years'], [15, '12+ years']]],
  ['avg', 'Average account age', 'Roughly, the average age of all your accounts.', [[0.5, 'Under 1 year'], [2, '1–3 years'], [5, '3–7 years'], [9, '7+ years']]],
  ['inq', 'Credit applications', 'How many times did you apply for credit in the last 12 months?', [[0, 'None'], [1, '1'], [2, '2'], [3.5, '3–4'], [5, '5 or more']]],
  ['newacc', 'New accounts', 'Accounts opened in the last 12 months?', [[0, 'None'], [1, '1'], [2, '2 or more']]]
];
const CR_BANDS = [[300, 579, 'Poor', '#ef4467'], [580, 669, 'Fair', '#f97316'], [670, 739, 'Good', '#e8b10c'], [740, 799, 'Very good', '#13b886'], [800, 850, 'Exceptional', '#0ea575']];
const crBand = s => CR_BANDS.find(b => s <= b[1]) || CR_BANDS[4];
function utilPts(u) { return u == null ? -25 : u === 0 ? -12 : u < 0.1 ? 0 : u < 0.3 ? -25 : u < 0.5 ? -50 : u < 0.75 ? -70 : u < 0.9 ? -95 : -120; }
function creditScore(sp, over) {
  const A = acctTotals(sp), c = Object.assign({}, sp.credit, over || {}), cards = A.cards, loans = A.loans;
  if (!cards.length && !loans.length) return null;
  const util = over && over.util != null ? over.util : A.util, maxU = Math.max(0, ...cards.filter(x => +x.limit).map(x => +x.bal / +x.limit));
  const parts = [];
  const late = { none: 0, old: -25, one: -75, many: -120, bad: -170 }[c.late] || 0;
  parts.push(['Payment history', 35, late, c.late === 'none' ? 'Every payment on time. This is the most important factor and yours is perfect.' : c.late === 'old' ? 'One old late payment. Its effect fades over time and disappears after 7 years.' : c.late === 'one' ? 'A recent late payment can cost 60–110 points. It hurts less every month you pay on time.' : c.late === 'many' ? 'Several late payments weigh heavily. Autopay for at least the minimum stops new ones.' : 'Collections or serious delinquencies do the most damage. They fall off after 7 years; paying on time from here rebuilds.']);
  const u = utilPts(util) - (maxU > 0.9 ? 10 : 0);
  parts.push(['Credit card use', 30, u, util == null ? 'No credit card limits on file. Add your cards (with limits) for a better estimate.' : `You're using <b>${pct(util)}</b> of your total limits${maxU > 0.9 ? ', and one card is nearly maxed out' : ''}. ${util < 0.1 ? (util === 0 ? 'Zero is fine, but a small balance (1–9%) reporting each month scores slightly better.' : 'Under 10% is the sweet spot.') : util < 0.3 ? 'Good. Under 10% is even better.' : 'Over 30% starts to pull your score down. This is the fastest factor to fix: it updates as soon as a lower balance reports.'}`]);
  const ol = c.oldest < 1 ? -80 : c.oldest < 2 ? -60 : c.oldest < 4 ? -40 : c.oldest < 7 ? -20 : c.oldest < 12 ? -8 : 0, av = c.avg < 1 ? -15 : c.avg < 3 ? -8 : 0;
  parts.push(['Length of history', 15, ol + av, `Your oldest account is about ${c.oldest < 1 ? 'under a year' : yrsMo(Math.round(c.oldest * 12))} old. ${ol + av < -30 ? 'This one only improves with time. Keep your oldest card open, even if you rarely use it.' : 'A solid track record. Keep old accounts open to protect it.'}`]);
  const iq = c.inq === 0 ? 0 : c.inq <= 1 ? -5 : c.inq <= 2 ? -10 : c.inq <= 4 ? -20 : -35, na = c.newacc >= 2 ? -12 : c.newacc >= 1 ? -4 : 0;
  parts.push(['New credit', 10, iq + na, iq + na === 0 ? 'No recent applications. Nice.' : 'Each application is a "hard inquiry" worth a few points for about a year (it disappears from reports after 2). Rate-shopping for one car or student loan within ~2 weeks counts as one.']);
  const mix = cards.length && loans.length ? 0 : -15;
  parts.push(['Credit mix', 10, mix, mix ? `You only have ${cards.length ? 'credit cards' : 'loans'}. A mix of cards and installment loans helps a little, but never take a loan just for this.` : 'You have both cards and installment loans. Good mix.']);
  const raw = 838 + sum(parts.map(p => p[2])), score = Math.round(Math.max(300, Math.min(850, raw)));
  return { score, band: crBand(score), parts, util, maxU, A };
}
function creditTips(sp, R) {
  const tips = [], A = R.A;
  if (R.util != null && R.util >= 0.1 && A.cardLim) for (const t of [0.29, 0.09]) if (R.util > t) { const pay = A.cardBal - t * A.cardLim, s2 = creditScore(sp, { util: t }).score;
    if (s2 > R.score) tips.push([s2 - R.score, `Pay your cards down to ${fmt(t * A.cardLim)} total (${t < 0.1 ? 'under 10%' : 'under 30%'})`, `That means paying about ${fmt(pay)} before your statement closing date. Scores usually update within a month or two.`]); }
  if (sp.credit.late !== 'none') tips.push([null, 'Turn on autopay for every minimum payment', 'One more late payment can cost far more than anything else on this list. Autopay makes it impossible to forget.']);
  if (R.maxU > 0.9) tips.push([10, 'Get your fullest card under 90%', 'Scores look at each card, not just your total. A maxed-out card is a red flag on its own.']);
  if (R.util != null && A.cardLim && A.cardBal > 0) tips.push([null, 'Ask for a credit limit increase', 'A higher limit lowers your utilization instantly. Many card issuers do this with no hard inquiry; ask first.']);
  if (sp.credit.inq >= 2) tips.push([null, 'Pause new applications for a while', 'Inquiries stop counting after 12 months. Waiting before your next application helps, especially before a car loan or apartment.']);
  tips.push([null, 'Keep your oldest card open', 'Closing it shortens your history and lowers your total limit, which raises utilization.']);
  return tips;
}
function gauge(score, col) {
  const a = Math.PI * (1 - (score - 300) / 550), x = 120 + 96 * Math.cos(a), y = 120 - 96 * Math.sin(a), f = (score - 300) / 550;
  return `<svg viewBox="0 0 240 138" class="gauge" aria-hidden="true"><defs><linearGradient id="cg" x1="0" x2="1"><stop offset="0" stop-color="#ef4467"/><stop offset=".35" stop-color="#f97316"/><stop offset=".6" stop-color="#e8b10c"/><stop offset=".8" stop-color="#13b886"/><stop offset="1" stop-color="#0ea575"/></linearGradient></defs>
    <path d="M24 120 A96 96 0 0 1 216 120" fill="none" stroke="rgba(255,255,255,.1)" stroke-width="16" stroke-linecap="round"/>
    <path d="M24 120 A96 96 0 0 1 216 120" fill="none" stroke="url(#cg)" stroke-width="16" stroke-linecap="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="${(1 - f).toFixed(3)}" class="gfill" style="--o:${(1 - f).toFixed(3)}"/>
    <circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="11" fill="#fff" stroke="${col}" stroke-width="5" class="gdot"/>
    <text x="24" y="137" font-size="10" fill="rgba(255,255,255,.5)" text-anchor="middle">300</text><text x="216" y="137" font-size="10" fill="rgba(255,255,255,.5)" text-anchor="middle">850</text></svg>`;
}
function viewCredit(X) {
  const sp = S.p, R = creditScore(sp);
  if (!R) return `<div class="ph"><div><div class="eyebrow">Credit</div><h1>Your credit, <em>estimated</em></h1></div></div><div class="card empty"><div class="ic">${I('card')}</div><h2>Add a card or loan first</h2><p>Your estimate is built from your credit cards (balances and limits) and loans, plus a few quick questions.</p><button class="btn p" data-act="addacct" data-g="card">${I('plus')}Add a card or loan</button></div>`;
  const [lo, hi, label, col] = R.band, tips = creditTips(sp, R), uNow = R.util;
  const imp = p => { const r = p[2] / (p[1] * 4.5); return r >= -0.05 ? ['g', 'Strong'] : r >= -0.45 ? ['w', 'Okay'] : ['r', 'Hurting you']; };
  const tab = stab('cr', 'over', ['over', 'cards', 'time', 'unlock']);
  const simU = sp.creditSim == null ? (uNow == null ? 0.3 : Math.round(uNow * 100)) : sp.creditSim, simR = R.A.cardLim ? creditScore(sp, { util: simU / 100 }) : null;
  return `<div class="ph"><div><div class="eyebrow">Credit · estimate, not official</div><h1>Your credit, <em>estimated</em></h1></div><button class="chip" data-q="How can I raise my credit score?">${I('ai')}How can I raise it?</button></div>
  <div class="card ihero credhero"><div class="cg">${gauge(R.score, col)}<div class="gnum"><b class="num">${R.score}</b><span class="pill" style="background:${col}33;color:#fff">${label}</span></div></div>
    <div><div class="lbl">Estimated FICO®-style score</div><h2 style="margin:6px 0 10px;font:800 clamp(22px,2.6vw,30px)/1.15 'Plus Jakarta Sans';letter-spacing:-.03em">${R.score >= 740 ? 'Lenders would see you as a strong borrower.' : R.score >= 670 ? "You'd qualify for most cards and loans." : R.score >= 580 ? "You'd get approved for some things, at higher rates." : 'Approvals will be hard for now, but this is fixable.'}</h2>
    <p style="margin:0;color:rgba(255,255,255,.74)">Likely range <b style="color:#fff">${Math.max(300, R.score - 25)}–${Math.min(850, R.score + 25)}</b>. Built from your accounts and answers below. No credit check, so it can't affect your score.${tips[0] && tips[0][0] ? ` Your quickest win could add about <b style="color:#7cf0c6">+${tips[0][0]} points</b>.` : ''}</p>
    <div class="bands">${CR_BANDS.map(b => `<span class="${b[2] === label ? 'on' : ''}" style="--b:${b[3]}"><i></i>${b[2]}<em>${b[0]}–${b[1]}</em></span>`).join('')}</div></div></div>
  <div class="mt">${stabs('cr', tab, [['over', 'Overview'], ['cards', 'Your cards'], ['time', 'Timeline'], ['unlock', 'What it unlocks']])}</div>
  ${tab === 'cards' ? crCards(sp, R) : tab === 'time' ? crTime(X, R) : tab === 'unlock' ? crUnlock(R) : `<div class="grid g21 top"><div class="card"><div class="hd"><h2>What's driving it</h2><span class="sub small">How scores are weighted</span></div>
      ${R.parts.map((p, i) => { const [c, t] = imp(p), q = CR_Q.filter(q => (i === 0 && q[0] === 'late') || (i === 2 && ['oldest', 'avg'].includes(q[0])) || (i === 3 && ['inq', 'newacc'].includes(q[0])));
        return `<div class="fac"><div class="row" style="justify-content:space-between;gap:10px"><div class="row" style="gap:10px"><span class="wt">${p[1]}%</span><b>${p[0]}</b></div><span class="pill ${c}">${t}</span></div>
          <div class="ubar fbar" style="margin:10px 0 8px"><i style="width:${Math.max(4, 100 + 100 * p[2] / (p[1] * 4.8)).toFixed(0)}%;background:${c === 'g' ? 'var(--acc)' : c === 'w' ? 'var(--warn)' : 'var(--neg)'}"></i></div>
          <p class="small sub" style="margin:0">${p[1]}% of a typical score. ${p[3]}</p>
          ${q.map(([k, t2, d, opts]) => `<div class="crq"><span class="small"><b>${t2}:</b> ${d}</span>${`<select data-cr="${k}" aria-label="${t2}">${opts.map(o => `<option value="${o[0]}" ${String(sp.credit[k]) === String(o[0]) ? 'selected' : ''}>${o[1]}</option>`).join('')}</select>`}</div>`).join('')}</div>`; }).join('')}</div>
    <div><div class="card"><div class="hd"><h2>Raise it</h2><span class="pill ai">${I('ai')}For you</span></div><div class="acts">${tips.slice(0, 5).map((t, i) => `<div class="act ${t[0] ? 'g' : 'w'}"><span class="n">${i + 1}</span><div><b>${t[1]}${t[0] ? ` <span class="pill g" style="margin-left:4px">+${t[0]} pts</span>` : ''}</b><p>${t[2]}</p></div></div>`).join('')}</div></div>
      ${simR ? `<div class="card mt"><h2>What if my cards were at…</h2><p class="small sub" style="margin:6px 0 10px">You're at ${pct(uNow)} now (${fmt(R.A.cardBal)} of ${fmt(R.A.cardLim)}).</p>
        <div class="slider"><span class="small">Utilization</span><input type="range" min="0" max="100" step="1" value="${simU}" data-crsim="1" aria-label="Card utilization"><b class="num small">${simU}%</b></div>
        <div class="tout"><div><span>Balances</span><b class="num">${fmt(simU / 100 * R.A.cardLim)}</b></div><div><span>Estimated score</span><b class="num ${simR.score > R.score ? 'up' : simR.score < R.score ? 'dn' : ''}">${simR.score} ${simR.score !== R.score ? `(${simR.score > R.score ? '+' : ''}${simR.score - R.score})` : ''}</b></div></div></div>` : ''}
      <div class="card mt"><h2>Check the real thing (free)</h2><div class="slist" style="margin-top:8px">
        <div class="it"><span class="pill g">1</span><div class="small"><b>Your card's app.</b> Most banks and card issuers show a free FICO or VantageScore, updated monthly.</div></div>
        <div class="it"><span class="pill g">2</span><div class="small"><b>AnnualCreditReport.com.</b> Free reports from Equifax, Experian and TransUnion. Check them for mistakes and dispute any you find.</div></div>
        <div class="it"><span class="pill g">3</span><div class="small"><b>Freeze your credit</b> at all three bureaus. Free, and it blocks anyone opening accounts in your name.</div></div></div>
        <p class="tiny mute" style="margin:10px 0 0">Your scores differ by bureau and model (FICO 8, FICO 10, VantageScore 3.0/4.0), often by 20+ points. Mortgage lenders still use older FICO versions.</p></div></div></div>`}
  <p class="disc">An estimate for education, not your actual credit score. It isn't from a credit bureau and isn't used by lenders. FICO is a registered trademark of Fair Isaac Corporation; Ledgerline isn't affiliated with it. <button class="srcl" data-act="sources">Sources &amp; assumptions</button></p>`;
}
function wireCredit() {
  app.querySelectorAll('[data-cr]').forEach(s => s.onchange = () => { const k = s.dataset.cr; S.p.credit[k] = k === 'late' ? s.value : +s.value; save(); render(); });
  app.querySelectorAll('[data-crsim]').forEach(r => { r.oninput = () => { S.p.creditSim = +r.value; liveRender(); }; r.onchange = () => save(); });
}

/* ---------- credit tabs ---------- */
const scoreCards = (sp, fn) => { const sp2 = Object.assign({}, sp, { accts: sp.accts.map(a => a.g === 'card' ? Object.assign({}, a, { bal: Math.max(0, fn(a)) }) : a) }); const r = creditScore(sp2); return r ? r.score : null; };
function crCards(sp, R) {
  const cards = R.A.cards; if (!cards.length) return `<div class="card"><p class="sub">No credit cards on file. Add one in Accounts to see per-card advice.</p></div>`;
  const all9 = scoreCards(sp, a => Math.min(+a.bal || 0, 0.09 * (+a.limit || 0))), all0 = scoreCards(sp, () => 0);
  return `<div class="grid g3 kp3">${[['Total used', R.A.cardLim ? pct(R.A.cardBal / R.A.cardLim) : '—', `${fmt(R.A.cardBal)} of ${fmt(R.A.cardLim)}`], ['Every card under 9%', all9 != null ? `${all9 - R.score >= 0 ? '+' : ''}${all9 - R.score} pts` : '—', `pay ${fmt(sum(cards.map(a => Math.max(0, (+a.bal || 0) - 0.09 * (+a.limit || 0)))))} before statements close`], ['All paid to $0', all0 != null ? `${all0 - R.score >= 0 ? '+' : ''}${all0 - R.score} pts` : '—', 'scores like a tiny reported balance (1–9%) slightly better than $0']].map(([l, v, s2]) => `<div class="mini"><div class="tiny sub">${l}</div><b class="num">${v}</b><div class="tiny mute">${s2}</div></div>`).join('')}</div>
    <div class="card mt"><div class="tscroll"><table class="trt"><thead><tr><th>Card</th><th class="num">Balance</th><th class="num hm">Limit</th><th class="num">Used</th><th class="num">Pay to reach 9%</th><th class="num hm">Score gain</th></tr></thead><tbody>
    ${cards.map(a => { const b = +a.bal || 0, l = +a.limit || 0, u = l ? b / l : null, need = Math.max(0, b - 0.09 * l), g = l && need ? scoreWith(sp, a.id, { bal: 0.09 * l }) : null;
      return `<tr><td><b>${esc(a.name)}</b><div class="tiny sub">${+a.apr || 0}% APR${+a.due ? ` · due the ${ord(+a.due)}` : ''}</div></td><td class="num">${fmt(b)}</td><td class="num hm">${l ? fmt(l) : '—'}</td><td class="num ${u > 0.3 ? 'dn' : u > 0.09 ? '' : 'up'}">${u == null ? '—' : pct(u)}</td><td class="num">${need ? fmt(need) : '✓'}</td><td class="num hm">${g != null ? `${g - R.score >= 0 ? '+' : ''}${g - R.score}` : '—'}</td></tr>`; }).join('')}</tbody></table></div></div>
    <div class="grid g2 mt"><div class="card"><h2>${I('cal')} The statement-date trick</h2><p class="small" style="margin:8px 0 0">Card companies report the balance on your <b>statement</b>, not on your due date. If you pay most of a card down a few days <b>before the statement closes</b>, a much smaller balance is reported, and your score can rise the next month, even if you use the card the same amount.</p><p class="small sub" style="margin:8px 0 0">The closing date is usually about 21–25 days before the due date, and it's printed on your statement.</p></div>
      <div class="card"><h2>${I('shield')} Rules that protect your score</h2><ul class="ckfind" style="margin-top:8px"><li>Autopay at least the minimum on every card. One payment 30+ days late can cost 60–110 points and stays 7 years.</li><li>Keep your oldest cards open, even unused. Use them for a small charge every few months so they aren't closed.</li><li>Asking for a higher limit lowers your usage instantly. Many issuers do it without a hard inquiry; ask first.</li><li>Space out new applications: each one is a hard inquiry, and new accounts lower your average account age.</li></ul></div></div>`;
}
function crTime(X, R) {
  const sp = S.p, A = R.A, plan = X.plan; if (!A.cardBal || !plan || plan.never) return `<div class="card"><h2>Your score over time</h2><p class="small sub" style="margin:8px 0 0">${A.cardBal ? 'Your payments only cover the interest, so the balance never falls. Raise your monthly payment in Plan → Debt to see a timeline.' : 'No card balances, so the biggest short-term lever (utilization) is already maxed. From here, your score mainly grows with time: on-time payments and older accounts.'}</p></div>`;
  const start = plan.series[0] ? plan.series[0][1] : A.debt, pts = [], mx = Math.min(plan.months, 60);
  for (let m = 0; m <= mx; m++) { const sn = plan.snaps[m] || {}, bal = a => sn[a.id] != null ? sn[a.id] : m ? 0 : +a.bal || 0; pts.push([m, scoreCards(sp, bal), sum(A.cards.map(bal))]); }
  const fin = pts[pts.length - 1], peak = pts.reduce((x, y) => y[1] > x[1] ? y : x, pts[0]), hit = t => pts.find(p => p[1] >= t), m740 = R.score < 740 ? hit(740) : null, m670 = R.score < 670 ? hit(670) : null, now = Date.now();
  const chart = lineChart({ series: [{ pts: pts.map(p => [now + p[0] * 30.4 * 864e5, p[1]]), col: 'var(--ai)', area: false }], xl: [0, Math.round(mx / 3), Math.round(2 * mx / 3), mx].map(m => [now + m * 30.4 * 864e5, futMonth(m)]), refs: [{ y: 740, label: '740 very good', col: 'var(--acc)' }, { y: 670, label: '670 good', col: 'var(--warn)' }], label: 'Estimated score as card balances fall', lo: Math.max(300, Math.floor((Math.min(...pts.map(p => p[1])) - 40) / 10) * 10), hi: Math.min(850, Math.ceil((Math.max(...pts.map(p => p[1]), 740) + 20) / 10) * 10), fy: t => String(Math.round(t)) });
  return `<div class="grid g21"><div class="card"><div class="hd"><h2>Your score as you pay down cards</h2><span class="sub small">${fmt(+sp.extra || 0)}/mo extra · ${sp.method === 'snowball' ? 'snowball' : 'avalanche'}</span></div>${chart}
      <p class="small" style="margin:10px 0 0">Following your Plan, card balances reach $0 around <b>${futMonth((pts.find(p => p[2] <= 0.5) || fin)[0])}</b>, and your estimate climbs from <b>${R.score}</b> to about <b>${fin[1]}</b>${peak[1] > fin[1] + 3 ? ` (it peaks near ${peak[1]} around ${futMonth(peak[0])}, while a small balance is still reported; scoring models slightly prefer 1–9% usage to 0%)` : ''}.${m740 ? ` You'd cross 740 (very good) around ${futMonth(m740[0])}.` : ''}${m670 ? ` You'd cross 670 (good) around ${futMonth(m670[0])}.` : ''}</p></div>
    <div class="card"><h2>Milestones</h2><div class="ckrows" style="margin-top:8px">${[[0.3, 'Cards under 30%'], [0.1, 'Cards under 10%'], [0, 'Cards paid off']].map(([u, l]) => { const p = pts.find(x => A.cardLim && x[2] / A.cardLim <= u + 1e-9); return `<div><span>${l}</span><b class="num">${p ? (p[0] ? futMonth(p[0]) : 'now') : '—'}</b><em>${p ? `estimate ${p[1]}` : 'beyond 5 years'}</em></div>`; }).join('')}</div>
      <p class="tiny mute" style="margin:10px 0 0">This only models card balances (utilization), the part that moves fastest. On-time payments and older accounts add more points over time. Uses the exact month-by-month balances from your debt plan (minimums on everything, extra to the ${sp.method === 'snowball' ? 'smallest balance' : 'highest rate'} first). Change it in Plan → Debt.</p><button class="go" data-go="plan" data-ptab="debt">Open Debt plan →</button></div></div>`;
}
/* new-car APR: Experian, Q2 2026 averages by tier. 30-yr mortgage: Experian/Curinos Nov 2026 (760: 7.21%, 620: 8.01%) and FICO (780+: 7.14%); below ~620 most conventional lenders decline (FHA allows 580+). */
const CR_TIERS = [[781, 850, 'Super prime', 4.41, 7.15, 21], [661, 780, 'Prime', 6.15, 7.3, 23], [601, 660, 'Near prime', 9.71, 8.0, 26], [501, 600, 'Subprime', 13.52, null, 28], [300, 500, 'Deep subprime', 16.11, null, 29]];
function crUnlock(R) {
  const me = CR_TIERS.findIndex(t => R.score >= t[0]), best = CR_TIERS[0], tot = (amt, apr, n) => pmtOf(amt, apr, n / 12) * n - amt, mp = (amt, apr) => pmtOf(amt, apr, 30);
  const car = t => tot(30000, t[3], 60), home = t => t[4] ? mp(300000, t[4]) : null;
  return `<div class="card"><div class="hd"><h2>What your score costs or saves</h2><span class="sub small">${fmt(30000)} car loan · ${fmt(300000)} mortgage</span></div><div class="tscroll"><table class="trt"><thead><tr><th>Score</th><th class="num">Car loan APR</th><th class="num">Interest over 5 yrs</th><th class="num">Mortgage rate</th><th class="num hm">Monthly payment</th></tr></thead><tbody>
    ${CR_TIERS.map((t, i) => `<tr${i === me ? ' style="background:var(--ai-soft)"' : ''}><td><b>${t[0]}–${t[1]}</b><div class="tiny sub">${t[2]}${i === me ? ' · <b>you</b>' : ''}</div></td><td class="num">≈${t[3]}%</td><td class="num">${fmt(car(t))}</td><td class="num">${t[4] ? '≈' + t[4] + '%' : t[0] >= 501 ? 'FHA only (580+)' : 'hard to get'}</td><td class="num hm">${home(t) ? fmt(home(t)) : '—'}</td></tr>`).join('')}</tbody></table></div>
    ${me > 0 ? `<p class="small" style="margin:12px 0 0">Moving from <b>${CR_TIERS[me][2].toLowerCase()}</b> to <b>${CR_TIERS[me - 1][2].toLowerCase()}</b> would save about <b>${fmt(car(CR_TIERS[me]) - car(CR_TIERS[me - 1]))}</b> on a ${fmt(30000)} car loan${home(CR_TIERS[me]) && home(CR_TIERS[me - 1]) ? ` and <b>${fmt((home(CR_TIERS[me]) - home(CR_TIERS[me - 1])) * 12)} a year</b> on a ${fmt(300000)} mortgage` : ''}.</p>` : `<p class="small" style="margin:12px 0 0">You're in the top tier: lenders' best rates are open to you. Shop at least three lenders anyway; rates still vary between them.</p>`}
    <p class="tiny mute" style="margin:10px 0 0">Car-loan APRs are Experian's average new-car rates by credit tier (Q2 2026). Mortgage rates are 30-year fixed averages by score from Experian/Curinos and FICO (Nov 2026). Lenders use their own score bands, and rates move with the market. Credit scores also affect insurance prices in most states, apartment applications and card approvals.</p></div>`;
}
