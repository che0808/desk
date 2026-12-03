/* Ledgerline personal mode: spending, accounts, debt payoff, investing, money score, plain-English explainers. */
const CATS_P = {
  'Paycheck': 'inc', 'Side hustle': 'inc', 'Other income': 'inc',
  'Housing': 'need', 'Bills & utilities': 'need', 'Groceries': 'need', 'Transportation': 'need', 'Insurance': 'need', 'Health': 'need', 'Education': 'need', 'Fees & interest': 'need',
  'Loan payments': 'debt',
  'Dining out': 'want', 'Shopping': 'want', 'Subscriptions': 'want', 'Entertainment': 'want', 'Travel': 'want', 'Personal care': 'want', 'Cash & ATM': 'want', 'Gifts & giving': 'want', 'Other spending': 'want',
  'Savings & investing': 'save', 'Card payment': 'xfer', 'Transfer': 'xfer', 'Uncategorized': 'unc'
};
const RULES_P = [
  ['payment thank you|thank you for your payment|payment received|autopay payment|mobile payment', 'Card payment'],
  ['payroll|direct dep|dir dep|paycheck|salary', 'Paycheck'],
  ['dasher|doordash pay|uber.*(payout|earnings)|lyft payout|instacart shopper|etsy|shopify|fiverr|upwork|payout|grubhub driver', 'Side hustle'],
  ['credit crd|credit card|card payment|crd pmt|card autopay|e-payment|epayment|discover payment|capital one payment|amex|citi card|apple card', 'Card payment'],
  ['navient|nelnet|mohela|aidvantage|great lakes|edfinancial|student loan|dept of ed|sallie mae|auto loan|car payment|toyota financial|honda financial|ally auto|loan pmt|loan payment|upstart|sofi loan|affirm|klarna|afterpay', 'Loan payments'],
  ['transfer to savings|to savings|fidelity|vanguard|schwab|robinhood|acorns|betterment|wealthfront|coinbase|\\broth\\b|401k|ira contrib|stash', 'Savings & investing'],
  ['transfer from|online transfer|internal transfer', 'Transfer'],
  ['interest earned|interest paid|refund|cashback|cash back|venmo from|zelle from|cash app from', 'Other income'],
  ['interest charge|late fee|overdraft|monthly service fee|atm fee|annual fee|foreign transaction', 'Fees & interest'],
  ['\\brent\\b|apartment|\\bapts\\b|property|landlord|mortgage|\\bhoa\\b', 'Housing'],
  ['uber eats|doordash|grubhub|postmates|mcdonald|chipotle|starbucks|restaurant|cafe|pizza|taco|chick-fil-a|wendy|subway|dunkin|panera|burger|sweetgreen|\\bbar\\b|grill|kitchen|diner|coffee', 'Dining out'],
  ['netflix|spotify|hulu|disney|hbo|\\bmax\\b|youtube|apple\\.com|icloud|chatgpt|openai|prime video|amazon prime|peacock|paramount|crunchyroll|adobe|xbox|playstation|nintendo|planet fitness|\\bgym\\b|patreon|audible|duolingo', 'Subscriptions'],
  ['electric|power|water|internet|comcast|xfinity|verizon|t-mobile|at&t|spectrum|utility|gas co', 'Bills & utilities'],
  ['kroger|safeway|trader joe|whole foods|aldi|publix|\\bheb\\b|grocery|wegmans|food lion|sprouts|instacart', 'Groceries'],
  ['shell|chevron|exxon|bp |mobil|gas station|fuel|uber|lyft|parking|metro|transit|toll|autozone', 'Transportation'],
  ['geico|progressive|state farm|allstate|insurance|lemonade', 'Insurance'],
  ['cvs|walgreens|pharmacy|doctor|dental|medical|clinic|hospital|health', 'Health'],
  ['tuition|university|college|bookstore|chegg|textbook|udemy', 'Education'],
  ['airline|delta|united|southwest|jetblue|airbnb|hotel|expedia', 'Travel'],
  ['ticketmaster|\\bamc\\b|steam|movie|cinema|concert|bowling|stubhub|fandango', 'Entertainment'],
  ['salon|barber|nails|sephora|ulta|\\bspa\\b', 'Personal care'],
  ['\\batm\\b|cash withdrawal', 'Cash & ATM'],
  ['amazon|amzn|target|walmart|best buy|nike|shein|zara|h&m|apple store|ikea|ebay|costco|old navy', 'Shopping'],
  ['venmo|zelle|cash app|paypal', 'Other spending'],
  ['deposit', 'Other income']
];
const MP = { key: 'p', CATS: CATS_P, RULES: RULES_P, inOnly: ['inc'], outOnly: ['need', 'want', 'debt'], spendTypes: ['need', 'want', 'debt', 'unc'] };
const ACCT_TYPES = { 'Checking': 'cash', 'Savings': 'cash', 'Credit card': 'card', 'Student loan': 'loan', 'Auto loan': 'loan', 'Personal loan': 'loan', 'Mortgage': 'loan', '401(k)': 'invest', 'Roth IRA': 'invest', 'Brokerage': 'invest', 'Crypto': 'invest', 'HSA': 'invest' };
const GROUP = { cash: ['Cash', 'wallet', '#0e7a5f'], card: ['Credit cards', 'card', '#d94f70'], loan: ['Loans', 'loan', '#e08a1e'], invest: ['Investments', 'grow', '#5b4ff5'] };

function samplePersonal() {
  /* Fictional 24-year-old with a job and a delivery side hustle; 4 full months ending last month. */
  let seed = 11; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647, pick = a => a[Math.floor(rnd() * a.length)];
  const T = [], today = new Date(), end = new Date(Date.UTC(today.getUTCFullYear(), today.getUTCMonth(), 0)), start = new Date(Date.UTC(end.getUTCFullYear(), end.getUTCMonth() - 3, 1));
  const push = (d, desc, amt) => T.push({ date: d.toISOString().slice(0, 10), desc, amt: Math.round(amt * 100) / 100 });
  for (let d = new Date(start), i = 0; d <= end; d.setUTCDate(d.getUTCDate() + 1), i++) {
    const dow = d.getUTCDay(), dom = d.getUTCDate();
    if (dow === 5 && Math.floor(i / 7) % 2 === 0) push(d, 'BRIGHTLINE MEDIA PAYROLL DIRECT DEP', 1480);
    if (dow === 1) push(d, 'DOORDASH DASHER PAYOUT', 85 + 110 * rnd());
    if (dom === 1) push(d, 'ZELLE TO RIVERSIDE APTS RENT', -1150);
    if (dom === 5) push(d, 'CITY POWER & WATER UTILITY', -(58 + 34 * rnd()));
    if (dom === 8) push(d, 'SPECTRUM INTERNET', -65);
    if (dom === 12) push(d, 'T-MOBILE WIRELESS', -45);
    if (dom === 2) push(d, 'APPLE.COM/BILL ICLOUD', -2.99);
    if (dom === 3) push(d, 'SPOTIFY USA', -11.99);
    if (dom === 7) push(d, 'NETFLIX.COM', -15.49);
    if (dom === 15) push(d, 'OPENAI CHATGPT SUBSCR', -20);
    if (dom === 17) push(d, 'PLANET FITNESS CLUB FEES', -24.99);
    if (dom === 21) push(d, 'HULU 877-8244858', -9.99);
    if (dom === 25) push(d, 'XBOX GAME PASS MICROSOFT', -16.99);
    if (dow === 0) push(d, pick(["TRADER JOE'S #552", 'KROGER #318', "TRADER JOE'S #552"]), -(48 + 52 * rnd()));
    if (rnd() < 0.42) push(d, pick(['CHIPOTLE 2291', 'STARBUCKS STORE 1177', 'DOORDASH*SWEETGREEN', 'CHICK-FIL-A #0442', 'JOES PIZZA', 'UBER EATS*TACO SPOT']), -(9 + 24 * rnd()));
    if (dow === 3) push(d, 'SHELL OIL 5741', -(34 + 14 * rnd()));
    if (rnd() < 0.12) push(d, pick(['AMAZON.COM*MK3', 'TARGET 00021', 'AMAZON.COM*AB7', 'NIKE.COM']), -(18 + 70 * rnd()));
    if (rnd() < 0.05) push(d, pick(['AMC THEATRES 112', 'STEAM GAMES', 'TICKETMASTER']), -(14 + 40 * rnd()));
    if (rnd() < 0.06) push(d, 'VENMO PAYMENT', -(15 + 30 * rnd()));
    if (dom === 20) push(d, 'GEICO AUTO INSURANCE', -128);
    if (dom === 10) push(d, 'NELNET STUDENT LOAN PMT', -196);
    if (dom === 15) push(d, 'TOYOTA FINANCIAL SERVICES AUTO LOAN', -285);
    if (dom === 18) push(d, 'CHASE CREDIT CRD AUTOPAY', -(120 + 60 * rnd()));
    if (dom === 22) push(d, 'DISCOVER E-PAYMENT', -35);
    if (dom === 2) push(d, 'ONLINE TRANSFER TO SAVINGS', -100);
    if (dom === 16) push(d, 'FIDELITY ROTH IRA CONTRIB', -100);
    if (dom === 14 && i < 40) push(d, 'CVS PHARMACY 2210', -23.48);
  }
  return T;
}
function loadSamplePersonal() {
  const sp = S.p = blankP(); sp.name = 'Alex (sample)';
  sp.txns = samplePersonal().map(t => Object.assign({ id: uid(), cat: categorize(MP, sp, t.desc, t.amt) }, t));
  sp.accts = [
    { type: 'Checking', name: 'Chase Total Checking', bal: 1240 }, { type: 'Savings', name: 'Ally High-Yield Savings', bal: 2150 },
    { type: 'Credit card', name: 'Chase Freedom Unlimited', bal: 1850, limit: 3000, apr: 24.99, min: 57, due: 18 },
    { type: 'Credit card', name: 'Discover it Student', bal: 420, limit: 1500, apr: 18.99, min: 35, due: 22 },
    { type: 'Student loan', name: 'Federal student loan (Nelnet)', bal: 18400, apr: 5.5, min: 196, due: 10 },
    { type: 'Auto loan', name: 'Toyota auto loan', bal: 9200, apr: 7.9, min: 285, due: 15 },
    { type: 'Roth IRA', name: 'Fidelity Roth IRA', bal: 3400, contrib: 100 }, { type: 'Brokerage', name: 'Robinhood', bal: 650, contrib: 0 }
  ].map(a => Object.assign({ id: uid(), g: ACCT_TYPES[a.type] }, a));
  sp.inv.hold = sampleHoldings(); sp.inv.quiz = { h: 4, d: 3, e: 2, g: 3, s: 2 }; sp.credit = { late: 'none', oldest: 5.5, avg: 2, inq: 1, newacc: 1 };
  sp.goals = [{ id: uid(), name: 'Emergency fund', target: 9500, saved: 2150, months: 24 }, { id: uid(), name: 'Apartment deposit + move', target: 2400, saved: 300, months: 8 }, { id: uid(), name: 'Spring break trip', target: 900, saved: 150, months: 4 }];
  sp.ret = { age: 24, retAge: 65, spend: 4000, ss: 1800, mo: 100, rate: 4 };
}

/* ---------------- analysis ---------------- */
function pbooks(sp) {
  const tx = sp.txns.filter(t => CATS_P[t.cat] !== 'xfer'); if (!tx.length) return null;
  const months = []; { let k = mKey(tx[0].date); const lk = mKey(tx[tx.length - 1].date); while (k <= lk) { months.push(k); k = addMonths(k, 1); } }
  const M = {}; for (const k of months) M[k] = { cats: {}, inc: 0, need: 0, want: 0, debt: 0, save: 0 };
  for (const t of tx) { const m = M[mKey(t.date)], ty = CATS_P[t.cat] || 'unc'; m.cats[t.cat] = (m.cats[t.cat] || 0) + t.amt;
    if (ty === 'inc') m.inc += t.amt; else if (ty === 'unc') { if (t.amt > 0) m.inc += t.amt; else m.want -= t.amt; } else m[ty] -= t.amt; }
  for (const k of months) { const m = M[k]; m.spend = m.need + m.want + m.debt; m.kept = m.inc - m.spend; m.rate = m.inc ? m.kept / m.inc : null; }
  const L = months.slice(-3).map(k => M[k]);
  return { months, M, k: months[months.length - 1], pk: months[months.length - 2], inc3: avg(L.map(m => m.inc)), spend3: avg(L.map(m => m.spend)), save3: avg(L.map(m => m.save)), kept3: avg(L.map(m => m.kept)) };
}
function acctTotals(sp) {
  const a = sp.accts, g = t => a.filter(x => x.g === t), n = v => +v || 0;
  const cards = g('card'), loans = g('loan'), cash = sum(g('cash').map(x => n(x.bal))), invest = sum(g('invest').map(x => n(x.bal)));
  const cardBal = sum(cards.map(x => n(x.bal))), cardLim = sum(cards.map(x => n(x.limit))), loanBal = sum(loans.map(x => n(x.bal)));
  const debts = cards.concat(loans).filter(x => n(x.bal) > 0).map(x => ({ id: x.id, name: x.name, bal: n(x.bal), apr: n(x.apr), min: n(x.min), g: x.g, due: x.due }));
  return { cash, invest, cards, loans, cardBal, cardLim, loanBal, debt: cardBal + loanBal, assets: cash + invest, net: cash + invest - cardBal - loanBal, debts, mins: sum(debts.map(d => d.min)), invContrib: sum(g('invest').map(x => n(x.contrib))), util: cardLim ? cardBal / cardLim : null, has: a.length > 0 };
}
function minOnly(bal, apr, pay) { const r = apr / 100 / 12; let b = bal, m = 0, int = 0; if (pay <= b * r + 0.01) return { never: true, months: Infinity, interest: Infinity };
  while (b > 0.005 && m < 600) { const i = b * r; int += i; b = b + i - pay; m++; } return { never: false, months: m, interest: int }; }
function payoff(debts, extra, method, noRoll) {
  const ds = debts.filter(d => d.bal > 0).map(d => Object.assign({}, d)); if (!ds.length) return null;
  const order = () => ds.filter(d => d.bal > 0.005).sort(method === 'snowball' ? (a, b) => a.bal - b.bal : (a, b) => b.apr - a.apr);
  const budget = sum(ds.map(d => d.min)) + extra; let m = 0, interest = 0; const series = [[0, sum(ds.map(d => d.bal))]], snaps = [Object.fromEntries(ds.map(d => [d.id, d.bal]))], paidOff = [], first = {};
  while (ds.some(d => d.bal > 0.005) && m < 600) { m++;
    for (const d of ds) if (d.bal > 0) { const i = d.bal * d.apr / 100 / 12; d.bal += i; interest += i; }
    let left = budget;
    for (const d of ds) if (d.bal > 0) { const p = Math.min(d.min, d.bal, left); d.bal -= p; left -= p; if (m === 1) first[d.id] = (first[d.id] || 0) + p; }
    if (noRoll) left = Math.min(left, extra);
    for (const d of order()) { if (left <= 0.005) break; const p = Math.min(left, d.bal); d.bal -= p; left -= p; if (m === 1) first[d.id] = (first[d.id] || 0) + p; }
    for (const d of ds) if (d.bal <= 0.005 && !paidOff.find(x => x.id === d.id)) { d.bal = 0; paidOff.push({ id: d.id, name: d.name, m }); }
    series.push([m, sum(ds.map(d => Math.max(0, d.bal)))]); snaps.push(Object.fromEntries(ds.map(d => [d.id, Math.max(0, d.bal)]))); }
  return { months: m, interest, series, snaps, paidOff, first, never: m >= 600, budget, order: debts.filter(d => d.bal > 0).slice().sort(method === 'snowball' ? (a, b) => a.bal - b.bal : (a, b) => b.apr - a.apr) };
}
const fv = (pv, mo, r, yrs) => { const i = r / 100 / 12; let b = pv; for (let k = 0; k < yrs * 12; k++) b = b * (1 + i) + mo; return b; };
function recurringP(sp) {
  const tx = sp.txns; if (!tx.length) return [];
  const lastK = mKey(tx[tx.length - 1].date), ks = [addMonths(lastK, -2), addMonths(lastK, -1), lastK], by = {};
  for (const t of tx) if (t.amt < 0 && ks.includes(mKey(t.date)) && ['need', 'want', 'debt', 'save'].includes(CATS_P[t.cat])) { const k = merchantKey(t.desc) + '|' + t.cat; (by[k] = by[k] || []).push(t); }
  const out = [];
  for (const [k, arr] of Object.entries(by)) { const ms = new Set(arr.map(t => mKey(t.date))), amts = arr.map(t => -t.amt);
    if (ms.size >= 2 && arr.length / ms.size <= 1.4 && Math.max(...amts) / Math.min(...amts) <= 1.7) out.push({ k, name: pretty(arr[arr.length - 1].desc), cat: arr[0].cat, amt: avg(amts), day: Math.round(avg(arr.map(t => +t.date.slice(8, 10)))) }); }
  return out.sort((a, b) => b.amt - a.amt);
}
function billsP(sp, A, days = 30, asOf) {
  const t0 = asOf || todayISO(), out = [], rec = recurringP(sp).filter(r => r.cat !== 'Savings & investing' && !(A.loans.length && r.cat === 'Loan payments'));
  for (let i = 0; i <= days; i++) { const d = addDays(t0, i), dom = +d.slice(8, 10);
    for (const r of rec) if (r.day === dom) out.push({ date: d, name: r.name, cat: r.cat, amt: r.amt });
    for (const a of A.cards.concat(A.loans)) if (+a.bal > 0 && +a.due === dom) out.push({ date: d, name: a.name, cat: a.g === 'card' ? `Minimum ${fmt(+a.min)} · balance ${fmt(+a.bal)}` : 'Loan payment', amt: +a.min || 0, acct: a.id }); }
  return out;
}
function scoreP(sp, P, A) {
  const parts = [];
  if (P && P.inc3 > 0) parts.push(['Saving rate', 25 * cl(P.kept3 / P.inc3 / 0.2), 25, `You keep ${pct(P.kept3 / P.inc3)} of what you earn. 20% or more earns full marks.`]);
  if (P && P.spend3 > 0 && A.has) parts.push(['Emergency fund', 25 * cl(A.cash / P.spend3 / 3), 25, `Your cash covers ${(A.cash / P.spend3).toFixed(1)} months of spending. 3 or more is the goal.`]);
  if (A.cardLim) parts.push(['Credit card use', 20 * cl((0.7 - A.util) / 0.6), 20, `Cards are at ${pct(A.util)} of their limits. Under 10% is best, under 30% is good.`]);
  if (A.has && P && P.inc3 > 0) parts.push(['Debt load', A.mins ? 15 * cl((0.4 - A.mins / P.inc3) / 0.3) : 15, 15, A.mins ? `Minimum debt payments take ${pct(A.mins / P.inc3)} of income. Under 10% is ideal.` : 'No debt payments. Nice.']);
  if (A.has || (P && P.save3)) { const contrib = A.invContrib + (P ? Math.max(0, P.save3 - A.invContrib) : 0), inc = P ? P.inc3 : 0;
    parts.push(['Investing for later', inc ? 15 * cl(contrib / inc / 0.1) : A.invest > 0 ? 10 : 0, 15, inc ? `You put ${pct(contrib / inc)} of income toward savings and investing. 10% or more earns full marks.` : 'Add income data to measure this.']); }
  /* a score needs real income and spending; one or two account balances alone would make it meaningless */
  if (!parts.length || !(P && P.inc3 > 0 && P.spend3 > 0)) return null;
  const score = Math.round(100 * sum(parts.map(p => p[1])) / sum(parts.map(p => p[2]))), [label, cls, col] = gradeLabel(score);
  return { score, label, cls, col, parts };
}
function catSpend(sp, months) { const set = new Set(months), o = {}; for (const t of sp.txns) if (t.amt < 0 && set.has(mKey(t.date)) && MP.spendTypes.includes(CATS_P[t.cat] || 'unc')) o[t.cat] = (o[t.cat] || 0) - t.amt; return o; }
const colP = c => PAL[Object.keys(CATS_P).indexOf(c) % PAL.length];

/* ---------------- explainers ---------------- */
function perCtx() {
  const sp = S.p, P = pbooks(sp), A = acctTotals(sp), plan = payoff(A.debts, +sp.extra || 0, sp.method), score = scoreP(sp, P, A);
  const spend = P ? P.spend3 : 0, bl = billsP(sp, A, 30), billsNonDebt = sum(bl.filter(b => !b.acct).map(b => b.amt));
  const spare = Math.max(0, A.cash - spend - billsNonDebt), highDebt = A.debts.filter(d => d.apr >= 8).sort((a, b) => b.apr - a.apr);
  return { sp, P, A, plan, score, spend, bills: bl, spare, highDebt };
}
const xp = (status, parts) => `<div class="xp">${parts.filter(Boolean).map(([h, b]) => `${h === 'rec' ? `<h4>What I'd do</h4><div class="rec">${b}</div>` : `<h4>${h}</h4><p>${b}</p>`}`).join('')}</div>`;
/* credit-score what-ifs for one account: re-run the estimate with this account changed */
function scoreWith(sp, id, patch) { const sp2 = Object.assign({}, sp, { accts: patch === null ? sp.accts.filter(a => a.id !== id) : sp.accts.map(a => a.id === id ? Object.assign({}, a, patch) : a) }); const r = creditScore(sp2); return r ? r.score : null; }
const ptsTxt = d => d > 0 ? `<b class="up">+${d} pts</b>` : d < 0 ? `<b class="dn">${d} pts</b>` : '<b>about 0 pts</b>';
function cardCredit(c, X) {
  const sp = X.sp, R = creditScore(sp); if (!R) return null;
  const bal = +c.bal || 0, lim = +c.limit || 0, u = lim ? bal / lim : null, due = +c.due || 1, close = ((due - 22 + 60) % 30) + 1;
  const rows = [];
  const A0 = R.A; let lastS = R.score;
  if (lim) for (const [t, lbl] of [[0.29, 'under 30%'], [0.09, 'under 10%'], [0.02, 'to 1–2%']]) if (u > t + 0.005) { const nb = Math.round(t * lim), s2 = scoreWith(sp, c.id, { bal: nb }), tot = A0.cardLim ? (A0.cardBal - bal + nb) / A0.cardLim : null;
    rows.push([`Pay ${fmt(bal - nb)} <span class="tiny sub">→ ${fmt(nb)} left, ${lbl}</span>`, null, tot == null ? '—' : pct(tot), s2 - R.score, s2 > lastS]); lastS = Math.max(lastS, s2); }
  const late = creditScore(sp, { late: sp.credit.late === 'none' || sp.credit.late === 'old' ? 'one' : 'many' }).score - R.score;
  const closed = scoreWith(sp, c.id, { limit: 0 });
  let h = `Your estimated score is <b>${R.score}</b>. This card shows the bureaus a <b>${u == null ? 'balance with no limit on file' : pct(u) + ' utilization'}</b>${R.util != null ? `, and together your cards are at <b>${pct(R.util)}</b>` : ''}. Scores look at both numbers, so ${u > 0.9 ? 'a nearly maxed-out card costs extra points on its own, even if your total is fine.' : u > 0.3 ? 'this card is dragging your score down right now.' : 'this card is helping, not hurting.'}`;
  if (rows.length) { h += `</p>${TBL(['If you…', 'All cards', 'Score'], rows.map(r => [r[0], r[2], r[4] ? ptsTxt(r[3]) : `${ptsTxt(r[3])} <span class="tiny mute">(no extra)</span>`]))}<p>`;
    if (rows.some(r => !r[4])) h += `<span class="small sub">Why some rows add nothing extra: scores mostly react to <i>thresholds</i> (30%, 10%) on your <b>total</b> across all cards, and your other cards keep the total above the next one. Lowering your total is what moves the score, so any card you pay down counts; paying the highest-rate one first also saves the most interest.</span>`; }
  h += `</p><p><b>Timing matters:</b> the balance that gets reported is the one on your <i>statement closing date</i>, usually about 3 weeks before the due date (so around the <b>${ord(close)}</b> for a card due on the ${ord(due)}; check your statement). Pay before that date and the lower balance is what the bureaus see, often within 30 days. Utilization has no memory: once the balance drops, the points come back.`;
  h += ` <br><br><b>The one thing to never do:</b> pay 30+ days late. That's reported for 7 years and would cost about ${ptsTxt(late)} on your estimate. A payment 1–29 days late usually only costs a fee, not points, so if you slip, pay before day 30.`;
  if (lim && closed != null && closed < R.score) h += ` <br><br><b>Thinking of closing it?</b> You'd lose its ${fmt(lim)} limit, so your total utilization would jump and your estimate would drop about ${ptsTxt(closed - R.score)}. If it has no annual fee, keep it open and put one small bill on it.`;
  return h;
}
function loanCredit(l, X) {
  const sp = X.sp, R = creditScore(sp); if (!R) return null;
  const late = creditScore(sp, { late: sp.credit.late === 'none' || sp.credit.late === 'old' ? 'one' : 'many' }).score - R.score, gone = scoreWith(sp, l.id, null);
  let h = `Every on-time payment on this loan adds to your <b>payment history</b>, the biggest part of your score (35%). It's also an <i>installment</i> loan, which gives you a healthier <b>credit mix</b> next to your cards. A payment 30+ days late would cost about ${ptsTxt(late)} on your estimate (estimated score ${R.score}) and stays for 7 years, so autopay is worth it.`;
  if (gone != null && gone < R.score) h += ` <br><br><b>A quirk worth knowing:</b> paying this off can dip your score a little (about ${ptsTxt(gone - R.score)} here) because it's your only installment loan. That's normal and temporary. Never keep paying interest just to protect a few points.`;
  else h += ` <br><br>Paying it off early won't hurt: the closed account stays on your report, in good standing, for up to 10 years.`;
  return h;
}
function explainCard(c, X) {
  const bal = +c.bal || 0, lim = +c.limit || 0, apr = +c.apr || 0, min = +c.min || 0, util = lim ? bal / lim : null, mi = bal * apr / 100 / 12, mo = minOnly(bal, apr, min);
  if (!bal) return { status: 'g', html: xp('g', [["What's going on", `Nothing owed. Using this card for a small bill and paying it in full each month is one of the easiest ways to build credit.`]]) };
  const top = X.plan && X.plan.order[0], isTop = top && top.id === c.id, planPay = X.plan ? X.plan.first[c.id] || min : min, to30 = lim ? Math.max(0, bal - 0.3 * lim) : 0;
  let rec;
  if (X.spare >= bal) rec = `Pay the full <b>${fmt2(bal)}</b> by the ${ord(+c.due || 1)}. Paying the whole statement balance means <b>$0 interest</b>, and your card use drops to 0%. You'd still have about ${fmt(X.A.cash - bal)} in cash.`;
  else rec = `Pay <b>${fmt(Math.max(planPay, min))}</b> this month (the minimum is ${fmt(min)}).` + (isTop ? ` This card charges your highest rate, so every extra dollar here saves the most. That's called the <i>avalanche</i> method.` : top ? ` Pay the minimum here and put extra toward <b>${esc(top.name)}</b> first: it charges ${top.apr}%, more than this card.` : '') + (to30 > 0 ? ` Getting the balance under ${fmt(0.3 * lim)} (30% of the limit) would also help your credit score.` : '');
  rec += ` <br><br><span class="sub small">Never miss the minimum: a late payment can cost a fee of $30 or more and stays on your credit report for years. Autopay for at least the minimum is a good safety net.</span>`;
  return { status: util > 0.5 || mo.never ? 'r' : util > 0.3 ? 'w' : 'g', html: xp('', [
    ["What's going on", `You owe <b>${fmt2(bal)}</b>${lim ? ` on a <b>${fmt(lim)}</b> limit, so you're using <b>${pct(util)}</b> of it.` : '.'} ${util == null ? '' : util > 0.3 ? 'Card companies report this to the credit bureaus, and using more than 30% can pull your score down. Under 10% is best.' : `That's ${util <= 0.1 ? 'excellent' : 'healthy'} for your credit score: under 30% is good and under 10% is best.`}`],
    ['What it costs you', `At <b>${apr}% APR</b>, carrying this balance costs about <b>${fmt2(mi)} in interest every month</b>, roughly ${fmt(mi * 12)} a year. Interest only applies when you don't pay the full statement balance.`],
    ['If you only pay the minimum', mo.never ? `The ${fmt(min)} minimum barely covers the interest, so the balance would never go down.` : `Paying just ${fmt(min)} a month, it would take <b>${yrsMo(mo.months)}</b> and cost <b>${fmt(mo.interest)}</b> in interest${mo.interest > bal * 0.4 ? `, on top of the ${fmt(bal)} you already owe` : ''}.`],
    (h => h && ['How it affects your credit score', h])(cardCredit(c, X)),
    ['rec', rec]]) };
}
function explainLoan(l, X) {
  const bal = +l.bal || 0, apr = +l.apr || 0, min = +l.min || 0, mi = bal * apr / 100 / 12, mo = minOnly(bal, apr, min), mo2 = minOnly(bal, apr, min + 50);
  if (!bal) return { status: 'g', html: xp('', [["What's going on", 'Paid off. That payment is now free money for your next goal.']]) };
  let rec;
  if (l.type === 'Student loan') rec = `If this is a federal loan, you may qualify for an income-driven repayment plan that ties your payment to your income, and some jobs (government, nonprofit, teaching) can qualify for forgiveness. Check studentaid.gov before paying extra or refinancing: moving federal loans to a private lender gives up those protections.` + (apr < 6 ? ` At ${apr}%, this is fairly cheap debt. Paying off credit cards first, or investing, usually does more for you than extra payments here.` : '');
  else if (apr >= 8) rec = `At ${apr}%, every extra dollar here is a guaranteed ${apr}% return. Once any credit card debt is gone, this is the next one to attack.`;
  else rec = `At ${apr}%, this is fairly cheap debt. Pay it on time; extra money usually does more good paying off cards or building savings first.`;
  return { status: apr >= 8 ? 'w' : 'g', html: xp('', [
    ["What's going on", `Of your <b>${fmt(min)}</b> monthly payment, about <b>${fmt(mi)}</b> goes to interest and <b>${fmt(Math.max(0, min - mi))}</b> actually pays down the ${fmt(bal)} you owe.`],
    ['Your timeline', mo.never ? `The payment doesn't cover the interest, so the balance is growing. Call your lender.` : `At this pace you're done in <b>${yrsMo(mo.months)}</b> (around ${futMonth(mo.months)}), paying about <b>${fmt(mo.interest)}</b> in interest along the way.`],
    (h => h && ['How it affects your credit score', h])(loanCredit(l, X)),
    !mo.never && !mo2.never ? ['One small change', `Add just $50 a month and you'd be done <b>${yrsMo(mo.months - mo2.months)} sooner</b> and save about <b>${fmt(mo.interest - mo2.interest)}</b> in interest.`] : null,
    ['rec', rec]]) };
}
const INV_NOTES = {
  'Roth IRA': 'A Roth IRA is a retirement account you fund with money you already paid tax on. It grows tax-free and comes out tax-free in retirement. There is a yearly contribution limit, and you can take out what you put in (not the growth) at any time.',
  '401(k)': 'A 401(k) is a retirement account through your job. Money goes in before tax, which lowers your tax bill today. If your employer matches contributions, that match is free money, so contribute at least enough to get all of it.',
  'Brokerage': 'A regular investing account. There are no special tax breaks, but you can take money out any time. Gains are taxed when you sell.',
  'Crypto': 'Crypto can rise or fall 50% or more in a year. Many planners suggest keeping it to a small slice, around 5% or less, of what you invest.',
  'HSA': 'A health savings account is triple tax-advantaged: money goes in before tax, grows tax-free, and comes out tax-free for medical costs. If you can pay medical bills from cash, it doubles as a retirement account.'
};
function explainInvest(v, X) {
  const bal = +v.bal || 0, c = +v.contrib || 0, J10 = projReal(bal, c, 10), J30 = projReal(bal, c, 30), f10 = J10.mid, f30 = J30.mid, hd = X.highDebt.filter(d => d.g === 'card')[0];
  return { status: 'g', html: xp('', [
    ['What this is', INV_NOTES[v.type] || 'An investment account.'],
    ['Where it could go', `${c ? `Adding ${fmt(c)} a month` : 'Even with nothing more added'}, a typical historical result for your mix (the middle of every start year since 1928, after inflation) grows this to about <b>${fmt(f10)}</b> in 10 years and <b>${fmt(f30)}</b> in 30, in today's dollars. 1 in 10 thirty-year periods ended below ${fmt(J30.lo)}, and 1 in 10 above ${fmt(J30.hi)}. You'd have put in ${fmt(bal + c * 360)} in total; the rest is compound growth, which is interest earning interest.`],
    ['rec', hd ? `You're paying <b>${hd.apr}%</b> on ${esc(hd.name)}. Paying that off is a guaranteed ${hd.apr}% return, which is hard to beat by investing. Keep collecting any 401(k) match, and point extra money at the card first.` : `Keep it steady. Low-cost index funds that own the whole market are the usual starting point, and staying invested matters more than timing the market.`],
    ['', '<span class="sub small">Estimates assume a constant return. Real markets go up and down. This is education, not investment advice.</span>']]) };
}
function explainCash(a, X) {
  const bal = +a.bal || 0, sp = X.spend, mo = sp ? bal / sp : null;
  if (a.type === 'Savings') return { status: mo != null && mo < 1 ? 'w' : 'g', html: xp('', [
    ["What's going on", sp ? `This covers about <b>${mo.toFixed(1)} months</b> of your spending (${fmt(sp)} a month).` : `You have ${fmt(bal)} saved.`],
    sp ? ['The goal', `An emergency fund of 3 to 6 months of spending (<b>${fmt(3 * sp)}</b> to ${fmt(6 * sp)}) means a surprise bill or a lost job doesn't end up on a credit card. ${bal < 1000 ? 'Start with $1,000.' : bal < 3 * sp ? `You're ${pct(bal / (3 * sp))} of the way to 3 months.` : "You're there. Anything beyond this can go to investing."}`] : null,
    ['rec', 'Keep this in a high-yield savings account. They pay many times what a standard bank savings account pays, with the same FDIC protection. If yours pays under about 1%, it may be worth moving.']]) };
  return { status: 'g', html: xp('', [["What's going on", `Your everyday account. ${sp ? `It holds about ${(bal / sp).toFixed(1)} months of spending.` : ''} Keep enough here for the next month of bills and a small buffer, and move the rest to savings where it earns interest.`]]) };
}
function explainAcct(a, X) { return a.g === 'card' ? explainCard(a, X) : a.g === 'loan' ? explainLoan(a, X) : a.g === 'invest' ? explainInvest(a, X) : explainCash(a, X); }
function actionsP(X) {
  const { sp, P, A, plan, spend } = X, out = [];
  const cards = A.cards.filter(c => +c.bal > 0).sort((a, b) => +b.apr - +a.apr);
  if (cards.length) { const c = cards[0], pay = X.spare >= +c.bal ? +c.bal : Math.max(+c.min, plan ? plan.first[c.id] || 0 : 0);
    out.push(['r', `Pay ${fmt(pay)} on ${esc(c.name)} by the ${ord(+c.due || 1)}`, X.spare >= +c.bal ? `You can cover the full balance and pay $0 interest. Carrying it costs about ${fmt(+c.bal * c.apr / 1200)} a month at ${c.apr}%.` : `It's your highest-rate debt at ${c.apr}%. Paying more than the ${fmt(+c.min)} minimum here saves the most interest.`, `Explain my ${c.name}`]); }
  if (spend && A.has && A.cash < spend) out.push(['w', A.cash < 1000 ? 'Build a $1,000 starter emergency fund' : `Grow your emergency fund to ${fmt(spend)}`, `Right now your cash covers ${(A.cash / spend).toFixed(1)} months of spending. A cushion keeps surprises off your credit card.`, 'How big should my emergency fund be?']);
  const subs = recurringP(sp).filter(r => r.cat === 'Subscriptions');
  if (subs.length >= 3) { const t = sum(subs.map(s => s.amt)); out.push(['w', `Review ${subs.length} subscriptions (${fmt(t)}/mo)`, `That's ${fmt(t * 12)} a year. Cancel one or two you don't use every week.`, 'What subscriptions do I have?']); }
  if (P && P.inc3) { const L = P.M[P.k], din = L.cats['Dining out'] ? -L.cats['Dining out'] : 0;
    if (din / P.inc3 > 0.08) out.push(['w', `Dining out was ${fmt(din)} in ${mName(P.k)}`, `That's ${pct(din / L.inc)} of what you earned. Cooking a few more meals to cut it by a third frees about ${fmt(din / 3)} a month.`, 'How can I save more money?']);
    { const C = coachP(X); if (C) out.push([C[0], C[1], C[2], 'How can I save more money?']); } }
  if (!P) out.push(['w', 'Import your bank activity', `I can see your balances${A.has ? ` (${fmt(A.cash, { dp: A.cash < 10 ? 2 : 0 })} in cash)` : ''} but not your income or spending yet. Download the last 3 months as a CSV from your bank and card websites and drop them here. Then I can tell you your saving rate, emergency fund and where money leaks.`, 'How do I import my bank CSV?']);
  if (!P && A.has && A.cash < 1000) out.push(['w', 'Build a $1,000 starter emergency fund', `You have ${fmt(A.cash, { dp: A.cash < 10 ? 2 : 0 })} in cash. $1,000 set aside covers most surprise bills (car repair, phone, a doctor visit) without a credit card. Automate a small amount every payday until you get there.`, 'How big should my emergency fund be?']);
  if (!X.highDebt.some(d => d.g === 'card') && A.has && spend > 0 && A.cash >= spend * 3 && A.invContrib === 0) out.push(['g', 'Start investing automatically', 'Your cards are clear and your cushion is solid. Even $100 a month into a low-cost index fund adds up over time.', 'Should I invest or pay off debt?']);
  if (!out.length) out.push(['g', "You're on track", 'No urgent moves. Keep paying everything on time and let your savings grow.', 'How healthy are my finances?']);
  return out.slice(0, 4);
}

/* ---------------- personal views ---------------- */
function noTxns(what) { return `<div class="card empty"><div class="ic">${I('up')}</div><h2>Import your ${what}</h2><p>Download your activity as a CSV from your bank or card's website, then drop it here. Everything stays on this device.</p><label class="btn p">${I('up')}Import CSV<input type="file" class="file" accept=".csv,text/csv" hidden multiple></label></div>`; }
function viewHomeP(X) {
  const { sp, P, A, score: H } = X, hr = new Date().getHours(), bl = X.bills, acts = actionsP(X), L = P && P.M[P.k];
  const head = H ? { Excellent: "You're in great shape.", Good: "You're doing well.", Fair: 'Solid start, with room to grow.', 'Needs attention': "Let's get you on track." }[H.label] : 'Welcome.';
  let story = ''; if (L) story += `In ${mName(P.k)} you earned <b>${fmt(L.inc)}</b> and spent <b>${fmt(L.spend)}</b>, so you kept <b>${fmt(L.kept)}</b>${L.inc ? ` (${pct(L.kept / L.inc)})` : ''}. `;
  if (A.debt) story += `You owe <b>${fmt(A.debt)}</b> across ${A.debts.length} debt${A.debts.length > 1 ? 's' : ''}${A.util != null ? `, and your cards are at <b>${pct(A.util)}</b> of their limits` : ''}. `;
  if (bl[0]) story += `Next up: <b>${esc(bl[0].name)}</b>, ${fmt(bl[0].amt)} on ${dLabel(bl[0].date)}.`;
  const spk = P ? P.months.map(k => P.M[k]) : [];
  const top = L ? Object.entries(catSpend(sp, [P.k])).sort((a, b) => b[1] - a[1]).slice(0, 5).map(([c, v]) => [c, v, null, colP(c)]) : [];
  return `<div class="ph"><div><div class="eyebrow">${hr < 12 ? 'Good morning' : hr < 18 ? 'Good afternoon' : 'Good evening'}${shortName(sp) ? ', ' + esc(shortName(sp)) : ''}</div><h1>Here's your money, <em>explained.</em></h1></div><button class="btn" data-act="addacct">${I('plus')}Add account</button></div>
  <div class="card hello">${H ? ring(H.score, H.col, 'Money score') : ring(0, 'var(--line)', 'Money score')}<div>${H ? `<span class="pill ${H.cls}">${H.label}</span>` : ''}<h2 style="margin-top:10px">${head}</h2><p>${story || 'Add your accounts and import a bank CSV to get your money score.'}</p>${(() => { const C = creditScore(sp); return C ? `<button class="credlink" data-go="credit"><span>Estimated credit score</span><b>${C.score}</b><i style="background:${C.band[3]}">${C.band[2]}</i>→</button>` : ''; })()}<div class="chips">${['What should I pay on my cards?', 'How do I get out of debt fastest?', 'Can I afford a $1,200 laptop?', 'What is APR?'].map(chipQ).join('')}</div></div></div>
  <div class="grid g4 mt">
    ${kpi('Net worth', 'Everything you own (cash and investments) minus everything you owe (cards and loans). Negative is normal early on with student loans; the trend is what matters.', fmt(A.net), `${fmt(A.assets, { short: 1 })} owned · ${fmt(A.debt, { short: 1 })} owed`, A.net >= 0 ? 'up' : 'sub')}
    ${kpi('Cash', 'Checking plus savings.', fmt(A.cash), X.spend ? `${(A.cash / X.spend).toFixed(1)} months of spending` : 'checking + savings', X.spend && A.cash < X.spend ? 'dn' : 'sub')}
    ${L ? kpi('Spent · ' + MON[+P.k.slice(5) - 1], 'Everything that went out, except card payments (already counted when you bought things), transfers and money you saved.', fmt(L.spend), `of ${fmt(L.inc)} earned`, L.spend > L.inc ? 'dn' : 'sub', spark(spk.map(m => m.spend), 'var(--c3)')) : kpi('Spending', '', '—', 'import a CSV to see this')}
    ${kpi('Debt', 'Credit cards plus loans.', fmt(A.debt), A.util != null ? `cards at ${pct(A.util)} of limit` : `${A.debts.length} accounts`, A.util > 0.3 ? 'dn' : 'sub')}
  </div>
  <div class="grid g21 mt"><div class="card"><div class="hd"><h2>Do this next</h2><span class="pill ai">${I('ai')}Personalized</span></div><div class="acts">${acts.map(([c, t, w, q], i) => `<div class="act ${c}"><span class="n">${i + 1}</span><div><b>${t}</b><p>${w}</p><button class="chip" data-q="${esc(q)}">${I('ai')}${esc(q)}</button></div></div>`).join('')}</div></div>
    <div class="card"><div class="hd"><h2>Coming up</h2><span class="sub small">Next 30 days</span></div>${bl.length ? bl.slice(0, 7).map(b => `<div class="bill"><div class="dd"><b>${+b.date.slice(8)}</b><span>${MON[+b.date.slice(5, 7) - 1]}</span></div><div style="flex:1;min-width:0"><b style="font-size:14px;display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${esc(b.name)}</b><div class="sub tiny">${esc(b.cat)}</div></div><b class="num">${fmt(b.amt)}</b></div>`).join('') : '<p class="sub small">Import a CSV or add cards and loans to see upcoming bills.</p>'}</div></div>
  ${forecastCardP(X)}
  ${P ? `<div class="grid g2 mt"><div class="card"><div class="hd"><h2>Money in vs out</h2><span class="sub small">By month</span></div>${barsChart(P.months.slice(-6).map(k => ({ label: MON[+k.slice(5) - 1], a: P.M[k].inc, b: P.M[k].spend, line: P.M[k].kept })), ['Earned', 'Spent', 'Kept'])}</div>
    <div class="card"><div class="hd"><h2>Where it went in ${MON[+P.k.slice(5) - 1]}</h2><button class="btn ghost" data-go="spend">See all</button></div>${catRows(top, L.inc, 'income')}</div></div>` : ''}
  ${H ? `<details class="more"><summary>How the money score works</summary><div><table><tr><th>Part</th><th class="n">Points</th><th>Why</th></tr>${H.parts.map(p => `<tr><td><b>${p[0]}</b></td><td class="n">${Math.round(p[1])} / ${p[2]}</td><td style="white-space:normal">${p[3]}</td></tr>`).join('')}</table></div></details>` : ''}`;
}
function acctCard(a, X, open) {
  const [, icon, col] = GROUP[a.g], e = explainAcct(a, X), bal = +a.bal || 0;
  let sub = a.type, facts = '';
  if (a.g === 'card') { const u = +a.limit ? bal / +a.limit : 0; facts = `<div><div class="ubar"><i style="width:${Math.min(100, 100 * u).toFixed(1)}%;background:${u > 0.5 ? 'var(--neg)' : u > 0.3 ? 'var(--warn)' : 'var(--acc)'}"></i></div><div class="row tiny sub" style="justify-content:space-between;margin-top:5px"><span>${pct(u)} used</span><span>${fmt(+a.limit)} limit</span></div></div><div class="facts"><span>APR <b>${+a.apr || 0}%</b></span><span>Minimum <b>${fmt(+a.min || 0)}</b></span><span>Due <b>${a.due ? ord(+a.due) : '—'}</b></span><span>Interest <b>${fmt(bal * (+a.apr || 0) / 1200)}/mo</b></span>${(() => { const R = creditScore(X.sp), s0 = R && bal > 0 && +a.limit ? scoreWith(X.sp, a.id, { bal: Math.round(0.02 * +a.limit) }) : null; return s0 != null && s0 > R.score ? `<span>Paid down <b class="up">+${s0 - R.score} pts</b></span>` : ''; })()}</div>`; }
  if (a.g === 'loan') { const mo = minOnly(bal, +a.apr || 0, +a.min || 0); facts = `<div class="facts"><span>APR <b>${+a.apr || 0}%</b></span><span>Payment <b>${fmt(+a.min || 0)}</b></span><span>Due <b>${a.due ? ord(+a.due) : '—'}</b></span><span>Paid off <b>${mo.never ? 'never at this rate' : futMonth(mo.months)}</b></span></div>`; }
  if (a.g === 'invest') facts = `<div class="facts"><span>Adding <b>${fmt(+a.contrib || 0)}/mo</b></span><span>In 30 yrs <b>${fmt(projReal(bal, +a.contrib || 0, 30).mid, { short: 1 })}</b> <span class="tiny mute">today's $</span></span></div>`;
  return `<div class="card acct"><div class="top"><div class="ic" style="background:${col}">${I(icon)}</div><div class="nm" style="min-width:0"><b>${esc(a.name)}</b><span>${esc(sub)}</span></div><div class="bal"><b class="num ${a.g === 'card' || a.g === 'loan' ? '' : ''}">${fmt2(bal)}</b><span>${a.g === 'card' || a.g === 'loan' ? 'owed' : 'balance'}</span></div><button class="btn ghost" data-edit="${a.id}" aria-label="Edit ${esc(a.name)}" style="padding:0 8px;min-height:34px">${I('edit')}</button></div>
    ${facts}<details class="explain" ${open ? 'open' : ''}><summary>${I('ai')}${a.g === 'invest' ? 'What could this become?' : "What's going on?"}<span class="pill ${e.status}" style="margin-left:6px">${e.status === 'g' ? 'Looks good' : e.status === 'w' ? 'Worth a look' : 'Needs attention'}</span></summary>${e.html}</details></div>`;
}
function viewAccountsP(X) {
  const { sp, A } = X, firstRed = sp.accts.find(a => explainAcct(a, X).status === 'r');
  const sec = g => { const list = sp.accts.filter(a => a.g === g), [name] = GROUP[g];
    return `<div class="sec-h"><h3>${name}${list.length ? ` · ${fmt(sum(list.map(a => +a.bal || 0)))}` : ''}</h3><button class="btn ghost" data-act="addacct" data-g="${g}">${I('plus')}Add</button></div>${list.length ? `<div class="grid g2 top">${list.map(a => acctCard(a, X, firstRed && a.id === firstRed.id)).join('')}</div>` : `<button class="card" data-act="addacct" data-g="${g}" style="width:100%;text-align:center;color:var(--sub);cursor:pointer;border-style:dashed;box-shadow:none">${I('plus')} Add ${g === 'card' ? 'a credit card' : g === 'loan' ? 'a student, car or other loan' : g === 'invest' ? 'a 401(k), IRA or brokerage account' : 'a checking or savings account'}</button>`}`; };
  return `<div class="ph"><div><div class="eyebrow">Everything in one place</div><h1>Your <em>accounts</em></h1></div><button class="btn p" data-act="addacct">${I('plus')}Add account</button></div>
  <div class="grid g3">${kpi('You own', 'Cash plus investments.', fmt(A.assets), `${fmt(A.cash, { short: 1 })} cash · ${fmt(A.invest, { short: 1 })} invested`, 'sub')}${kpi('You owe', 'Credit cards plus loans.', fmt(A.debt), `${fmt(A.cardBal, { short: 1 })} cards · ${fmt(A.loanBal, { short: 1 })} loans`, 'sub')}${kpi('Net worth', 'What you own minus what you owe.', fmt(A.net), A.net >= 0 ? 'in the green' : 'normal with student loans; watch the trend', A.net >= 0 ? 'up' : 'sub')}</div>
  ${['card', 'loan', 'cash', 'invest'].map(sec).join('')}
  <p class="disc">You enter balances yourself for now, and they stay on this device. Automatic bank connections are planned. <button class="srcl" data-act="sources">Sources &amp; assumptions</button></p>`;
}
function viewSpendP(X) {
  const { sp, P } = X; if (!P) return `<div class="ph"><div><div class="eyebrow">Spending</div><h1>Where your money <em>goes</em></h1></div></div>${noTxns('bank or card activity')}`;
  const n = sp.sper === '1' ? 1 : sp.sper === '3' ? 3 : P.months.length, cur = P.months.slice(-n), prev = P.months.length >= 2 * n ? P.months.slice(-2 * n, -n) : null;
  const cs = catSpend(sp, cur), ps = prev ? catSpend(sp, prev) : null, inc = sum(cur.map(k => P.M[k].inc)), tot = sum(Object.values(cs));
  const items = Object.entries(cs).sort((a, b) => b[1] - a[1]).map(([c, v]) => [c, v, ps && ps[c] ? v / ps[c] - 1 : null, colP(c)]);
  const needs = sum(cur.map(k => P.M[k].need + P.M[k].debt)), wants = sum(cur.map(k => P.M[k].want)), saved = Math.max(0, inc - needs - wants);
  const bar = (l, v, t, col) => `<div style="margin-top:12px"><div class="row" style="justify-content:space-between;font-size:14px"><span><i style="display:inline-block;width:10px;height:10px;border-radius:3px;background:${col};margin-right:7px"></i><b>${l}</b> <span class="sub small">target ${pct(t)}</span></span><b class="num">${pct(inc ? v / inc : 0)}</b></div></div>`;
  const subs = recurringP(sp).filter(r => r.cat === 'Subscriptions'), incs = {}; for (const t of sp.txns) if (t.amt > 0 && cur.includes(mKey(t.date)) && CATS_P[t.cat] === 'inc') incs[t.cat] = (incs[t.cat] || 0) + t.amt;
  const per = n === 1 ? mName(cur[0]) : `${mLabel(cur[0])} – ${mLabel(cur[cur.length - 1])}`;
  return `<div class="ph"><div><div class="eyebrow">Spending · ${per}</div><h1>Where your money <em>goes</em></h1></div>${seg('data-sper', sp.sper, [['1', 'Last month'], ['3', '3 months'], ['all', 'All time']])}</div>
  <div class="grid g12"><div class="card">${donut(donutItems(items), 'Spent')}
    <h2 style="margin-top:16px">The 50/30/20 check <span class="tip" data-t="A popular rule of thumb: about 50% of take-home pay on needs, 30% on wants, and 20% on savings and extra debt payoff." tabindex="0">?</span></h2>
    <div class="stack" style="margin-top:12px"><i style="width:${pct(inc ? needs / Math.max(inc, needs + wants) : 0)};background:var(--c1)"></i><i style="width:${pct(inc ? wants / Math.max(inc, needs + wants) : 0)};background:var(--c3)"></i><i style="flex:1;background:var(--c4)"></i></div>
    ${bar('Needs', needs, 0.5, 'var(--c1)')}${bar('Wants', wants, 0.3, 'var(--c3)')}${bar('Saved', saved, 0.2, 'var(--c4)')}
    <p class="small sub" style="margin:12px 0 0">${inc ? (wants / inc > 0.3 ? `Wants are running at ${pct(wants / inc)} of income. Trimming them toward 30% would free about ${fmt((wants - 0.3 * inc) / n)} a month.` : saved / inc >= 0.2 ? 'You hit the 20% savings target. Excellent.' : 'Your wants are in range. The next win is raising what you keep toward 20%.') : ''}</p></div>
    <div class="card"><div class="hd"><h2>By category</h2><span class="sub small">${fmt(tot)} total · tap to dig in</span></div>${catRows(items, inc, 'income')}</div></div>
  <div class="grid g2 mt"><div class="card"><div class="hd"><h2>Subscriptions</h2><b class="num">${fmt(sum(subs.map(s => s.amt)))}/mo</b></div>${subs.length ? `<div class="slist">${subs.map(s => `<div class="it"><span class="dot" style="width:32px;height:32px;border-radius:10px;display:grid;place-items:center;color:#fff;font-weight:700;font-size:12px;background:${colP('Subscriptions')}">${ini(s.name)}</span><div style="flex:1;min-width:0"><b style="font-size:14px">${esc(s.name)}</b><div class="tiny sub">around the ${ord(s.day)} · ${fmt(s.amt * 12)}/yr</div></div><b class="num">${fmt2(s.amt)}</b></div>`).join('')}</div><p class="small sub" style="margin:10px 0 0">Found by spotting the same charge in 2 or more of the last 3 months. Anything you haven't used this week is a cancel candidate.</p>` : '<p class="sub small">No repeating subscriptions found.</p>'}</div>
    <div class="card"><div class="hd"><h2>Money in</h2><b class="num">${fmt(inc)}</b></div>${catRows(Object.entries(incs).sort((a, b) => b[1] - a[1]).map(([c, v]) => [c, v, null, colP(c)]), 0)}<p class="small sub" style="margin:10px 0 0">${incs['Side hustle'] ? `Your side hustle brought in ${fmt(incs['Side hustle'])}. Turn on Business mode to track it like a business, including taxes you may owe on it.` : 'Income from paychecks, side work and other deposits.'}</p></div></div>${spendInsightsP(X)}`;
}
function viewPlanP(X) {
  const { sp, A, P, plan } = X, tab = ['afford', 'goals', 'retire'].includes(sp.plan) ? sp.plan : 'debt';
  let body = '';
  if (tab === 'goals') body = viewGoals(X);
  else if (tab === 'retire') body = viewRetire(X);
  else if (tab === 'debt') {
    if (!A.debts.length) body = `<div class="card empty"><div class="ic">${I('card')}</div><h2>Add your cards and loans</h2><p>Enter balances, rates and minimum payments, and Ledgerline builds a payoff plan and shows your debt-free date.</p><button class="btn p" data-act="addacct" data-g="card">${I('plus')}Add a card or loan</button></div>`;
    else { const base = payoff(A.debts, 0, sp.method, true), pl = plan, mins = A.mins;
      const sv = base && !base.never && !pl.never ? base.interest - pl.interest : null;
      body = `<div class="grid g21"><div class="card"><div class="hd"><h2>Your path to debt-free</h2><span class="sub small">Total owed over time</span></div>
        ${lineChart({ series: [{ pts: base.series.filter((p, i) => i % 3 === 0 || i === base.series.length - 1).map(p => [p[0], p[1]]), col: 'var(--mute)', dash: true }, { pts: pl.series.map(p => [p[0], p[1]]), col: 'var(--acc)', area: true, end: true }], xl: [0, 12, 24, 36, 60, 120, 180, 240].filter(m => m <= Math.max(base.months, pl.months)).map(m => [m, m ? (m / 12) + 'y' : 'now']), label: 'Debt payoff' })}
        <div class="legend"><span><i style="background:var(--acc)"></i>Your plan</span><span><i style="background:var(--mute)"></i>Minimums only</span></div></div>
        <div class="card"><h2>Your plan</h2><div style="margin:10px 0 4px">${seg('data-method', sp.method, [['avalanche', 'Avalanche'], ['snowball', 'Snowball']])}</div>
          <p class="small sub" style="margin:6px 0 10px">${sp.method === 'avalanche' ? '<b>Avalanche:</b> extra money goes to the highest interest rate first. Saves the most money.' : '<b>Snowball:</b> extra money goes to the smallest balance first. Quick wins keep you motivated.'}</p>
          <div class="slider"><span class="small">Extra / month</span><input type="range" min="0" max="1500" step="25" value="${sp.extra}" data-extra="1" aria-label="Extra per month"><b class="num small">${fmt(+sp.extra)}</b></div>
          <div class="grid g2" style="gap:10px;margin-top:10px"><div><div class="sub tiny">Debt-free</div><div style="font-size:20px;font-weight:700">${pl.never ? 'Never' : futMonth(pl.months)}</div><div class="tiny sub">${pl.never ? 'raise the extra amount' : yrsMo(pl.months)}</div></div><div><div class="sub tiny">Interest you'll pay</div><div class="num" style="font-size:20px;font-weight:700">${pl.never ? '—' : fmt(pl.interest)}</div>${sv != null && sv > 1 ? `<div class="tiny up">saves ${fmt(sv)} vs minimums</div>` : ''}</div></div>
          <p class="tiny mute" style="margin:10px 0 0">Total each month: ${fmt(pl.budget)} (${fmt(mins)} in minimums + ${fmt(+sp.extra)} extra).</p></div></div>
      <div class="grid g2 mt"><div class="card"><div class="hd"><h2>This month, pay</h2><span class="pill ai">${I('ai')}From your plan</span></div><div class="slist">${pl.order.map(d => `<div class="it"><div style="flex:1;min-width:0"><b style="font-size:14px">${esc(d.name)}</b><div class="tiny sub">${d.apr}% APR · owe ${fmt(d.bal)}</div></div><div style="text-align:right"><b class="num">${fmt(pl.first[d.id] || 0)}</b>${(pl.first[d.id] || 0) > d.min + 0.5 ? '<div class="tiny up">min + extra</div>' : '<div class="tiny sub">minimum</div>'}</div></div>`).join('')}</div></div>
        <div class="card"><div class="hd"><h2>Payoff order</h2></div><div class="slist">${pl.paidOff.map((d, i) => `<div class="it"><span class="pill ${i ? '' : 'g'}">${i + 1}</span><div style="flex:1;min-width:0"><b style="font-size:14px">${esc(d.name)}</b></div><span class="small sub">${futMonth(d.m)}</span></div>`).join('') || '<p class="sub small">Increase the extra amount to see a payoff date.</p>'}</div>
          <p class="small sub" style="margin:10px 0 0">When a debt is paid off, its payment rolls into the next one. That's why the plan speeds up over time.</p></div></div>`; }
  } else if (tab === 'afford') {
    const a = sp.aff, amt = +a.amt || 0, inc = P ? P.inc3 : 0, surplus = P ? P.kept3 : 0, spend = X.spend, hd = X.highDebt.find(d => d.g === 'card');
    let cls = 'g', big = '', t = '';
    if (a.kind === 'one') { const after = A.cash - amt;
      if (after >= spend * 3) { big = 'Yes, comfortably.'; t = `You'd still have ${fmt(after)} in cash, about ${(after / (spend || 1)).toFixed(1)} months of spending.`; }
      else if (after >= spend) { cls = 'w'; big = 'Yes, but it eats into your cushion.'; t = `You'd have ${fmt(after)} left, about ${(after / (spend || 1)).toFixed(1)} months of spending. Make sure it's a need, not just a want.`; }
      else { cls = 'r'; big = 'Not yet.'; t = surplus > 0 ? `Paying cash would leave you with less than a month of spending. You've been keeping about ${fmt(surplus)} a month, so you could save for it in about <b>${Math.ceil(amt / surplus)} month${Math.ceil(amt / surplus) > 1 ? 's' : ''}</b>.` : `Paying cash would leave you with less than a month of spending, and right now you're spending more than you earn.`; }
      if (hd) { const r = hd.apr / 1200, pmt = amt * r / (1 - Math.pow(1 + r, -12)); t += ` Putting it on ${esc(hd.name)} at ${hd.apr}% and paying it off over a year would cost about <b>${fmt(pmt * 12 - amt)}</b> in interest.`; } }
    else { const after = surplus - amt;
      cls = after >= inc * 0.1 ? 'g' : after >= 0 ? 'w' : 'r'; big = cls === 'g' ? 'Yes, it fits.' : cls === 'w' ? "It fits, but it's tight." : "It doesn't fit yet.";
      t = `You've kept about ${fmt(surplus)} a month lately. With this, you'd keep <b>${fmt(after)}</b>${inc ? ` (${pct(after / inc)} of income)` : ''}.${cls === 'r' ? ` You'd need to cut about ${fmt(-after)} a month elsewhere first.` : ''} Over a year, that's ${fmt(amt * 12)}.`; }
    body = `<div class="grid g2"><div class="card"><div class="hd"><h2>Can I afford it?</h2><span class="pill ai">${I('ai')}Instant answer</span></div>${seg('data-affk', a.kind, [['one', 'One-time purchase'], ['monthly', 'New monthly cost']])}
      <label class="field" style="margin-top:12px">${a.kind === 'one' ? 'Price' : 'Cost per month'}<input type="number" id="aff_amt" value="${a.amt}" min="0" step="50" inputmode="decimal"></label>
      ${amt > 0 && (P || A.has) ? `<div class="verdict ${cls}"><div><div class="big">${big}</div><p class="small" style="margin:6px 0 0">${t}</p></div></div>` : ''}</div>
      <div class="card"><h2>How I decide</h2><div class="slist" style="margin-top:8px">
        <div class="it"><span class="pill g">1</span><div class="small">Keep at least one month of spending (${fmt(spend)}) in cash, and ideally three.</div></div>
        <div class="it"><span class="pill g">2</span><div class="small">A new monthly cost should leave you keeping 10% or more of what you earn.</div></div>
        <div class="it"><span class="pill g">3</span><div class="small">If it goes on a credit card, pay it off before the due date. Otherwise the real price includes interest.</div></div></div></div></div>`;
  }
  return `<div class="ph"><div><div class="eyebrow">Plan ahead</div><h1>${{ debt: 'Get out of <em>debt</em>', afford: 'Can I <em>afford it?</em>', goals: 'Save for <em>what matters</em>', retire: 'Plan your <em>retirement</em>' }[tab]}</h1></div>${seg('data-ptab', tab, [['debt', 'Debt payoff'], ['goals', 'Goals'], ['retire', 'Retirement'], ['afford', 'Afford it?']])}</div>${body}`;
}
function openAcctForm(id, g) {
  const sp = S.p, a = id ? sp.accts.find(x => x.id === id) : { type: g === 'card' ? 'Credit card' : g === 'loan' ? 'Student loan' : g === 'invest' ? 'Roth IRA' : 'Checking' };
  const d = document.createElement('div'); d.className = 'modal'; d.setAttribute('role', 'dialog'); d.setAttribute('aria-modal', 'true');
  const draw = () => { const gg = ACCT_TYPES[a.type], f = (k, l, ph, step) => `<label class="field">${l}<input type="number" data-f="${k}" value="${a[k] == null ? '' : a[k]}" placeholder="${ph}" step="${step || 'any'}" inputmode="decimal"></label>`;
    d.innerHTML = `<div class="card fade-in"><div class="hd"><h2 style="font-size:18px">${id ? 'Edit account' : 'Add an account'}</h2><button class="btn ghost" data-x aria-label="Close" style="padding:0 10px">${I('x')}</button></div>
    <div class="form"><label class="field">Type<select data-type>${Object.keys(ACCT_TYPES).map(t => `<option ${t === a.type ? 'selected' : ''}>${t}</option>`).join('')}</select></label>
    <label class="field">Name<input type="text" data-f="name" value="${esc(a.name || '')}" placeholder="${gg === 'card' ? 'Chase Freedom' : gg === 'loan' ? 'Student loan' : gg === 'invest' ? 'Fidelity Roth IRA' : 'Checking'}"></label>
    ${f('bal', gg === 'card' || gg === 'loan' ? 'Balance owed' : 'Balance', '0.00', '0.01')}
    ${gg === 'card' ? f('limit', 'Credit limit', '3000') : ''}${gg === 'card' || gg === 'loan' ? f('apr', 'APR (%)', '24.99') + f('min', gg === 'card' ? 'Minimum payment' : 'Monthly payment', '35') + f('due', 'Due day of month', '15', '1') : ''}
    ${gg === 'invest' ? f('contrib', 'You add per month', '100') : ''}</div>
    <p class="tiny mute" style="margin:12px 0 0">${gg === 'card' ? 'Find these on your statement or in your card app: balance, limit, APR (purchase rate), minimum payment and due date.' : gg === 'loan' ? 'Your loan servicer\'s site shows the balance, interest rate and monthly payment.' : 'Stays on this device only.'}</p>
    <div class="row" style="margin-top:16px">${id ? `<button class="btn" data-del style="color:var(--neg)">Delete</button>` : ''}<span class="sp"></span><button class="btn" data-x>Cancel</button><button class="btn p" data-save>${id ? 'Save' : 'Add account'}</button></div></div>`;
    d.querySelector('[data-type]').onchange = e => { read(); a.type = e.target.value; draw(); };
    d.querySelectorAll('[data-x]').forEach(b => b.onclick = () => d.remove());
    d.querySelector('[data-save]').onclick = () => { read(); a.g = ACCT_TYPES[a.type]; if (!a.name) a.name = a.type; a.bal = +a.bal || 0; if (!id) { a.id = uid(); sp.accts.push(a); } save(); d.remove(); render(); toast(id ? 'Saved' : 'Account added'); };
    const del = d.querySelector('[data-del]'); if (del) del.onclick = () => { if (confirm('Delete this account?')) { sp.accts = sp.accts.filter(x => x.id !== id); save(); d.remove(); render(); } };
    const first = d.querySelector('[data-f="name"]'); if (first && !id && window.innerWidth > 900) first.focus(); };
  const read = () => d.querySelectorAll('[data-f]').forEach(i => { a[i.dataset.f] = i.type === 'number' ? (i.value === '' ? null : +i.value) : i.value.trim(); });
  d.onclick = e => { if (e.target === d) d.remove(); };
  draw(); document.body.appendChild(d);
}
