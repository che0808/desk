/* Ledgerline assistant. Runs locally: reads your numbers and answers in plain English.
   A hosted Claude model can replace answer() later, once there is a backend to hold the API key. */
const CHAT = { p: [], b: [] }; let drawer, scrim;
const P_ = s => `<p>${s}</p>`, GO = (view, label, extra = '') => `<button class="go" data-go="${view}" ${extra}>${label} →</button>`;
const TBL = (head, rows) => `<div class="scroll" style="margin:0;padding:0"><table><tr>${head.map((h, i) => `<th class="${i ? 'n' : ''}">${h}</th>`).join('')}</tr>${rows.map(r => `<tr>${r.map((c, i) => `<td class="${i ? 'n' : ''}">${c}</td>`).join('')}</tr>`).join('')}</table></div>`;
const QCHIPS = qs => `<div class="chips" style="margin-top:8px;justify-content:flex-start">${qs.map(q => `<button class="chip" data-q="${esc(q)}">${esc(q)}</button>`).join('')}</div>`;
const SUGG = { p: ['What should I pay on my cards?', 'How do I get out of debt fastest?', 'Can I afford a $1,200 laptop?', 'How much did I spend on dining out?', 'What subscriptions do I have?', 'Should I invest or pay off debt?', 'Is my portfolio diversified?', 'What should I invest in?', 'How much do I need to retire?', 'Should I buy Tesla stock?', 'How do I invest for a few months?', 'What does bearish mean?', 'How healthy are my finances?', 'How can I raise my credit score?', 'What is APR?', 'How does credit utilization work?', 'What bills are coming up?'],
  b: ['How healthy is my business?', 'Why did profit change last month?', 'Can I afford to hire at $3,000/month?', 'Where is my money going?', 'How can I cut costs?', 'What if sales drop 20%?', 'What bills are coming up?', 'What is EBITDA?', 'When do I break even?', 'How long will my cash last?'] };

function parseAmt(q) { const re = /(\$)?\s?(\d[\d,]*(?:\.\d+)?)\s?(k\b|thousand|%|percent)?/g; let m;
  while ((m = re.exec(q))) { if (m[3] === '%' || m[3] === 'percent') continue; let v = parseFloat(m[2].replace(/,/g, '')); if (m[3] === 'k' || m[3] === 'thousand') v *= 1000; if (!m[1] && !m[3] && v <= 31) continue; return v; } return null; }
const parsePct = q => { const m = q.match(/(\d+(?:\.\d+)?)\s?(%|percent)/); return m ? +m[1] : null; };
const monthWord = q => /\b(jan(uary)?|feb(ruary)?|march|april|june|july|aug(ust)?|sept?(ember)?|oct(ober)?|nov(ember)?|dec(ember)?)\b/.test(q);
function findMonth(q, ks) { const re = /\b(jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|aug(?:ust)?|sep(?:t(?:ember)?)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)\b/; const m = q.match(re);
  if (!m) return /last month|this month/.test(q) ? ks[ks.length - 1] : null; const n = MON.findIndex(x => m[1].startsWith(x.toLowerCase())) + 1; return ks.slice().reverse().find(k => +k.slice(5) === n) || null; }
const SYN_B = [[/payroll|staff|wage|salar|employee|labou?r/, 'Payroll'], [/\brent\b|lease|landlord/, 'Rent'], [/\bads?\b|advertis|marketing|facebook|promot/, 'Marketing'], [/ingredient|inventory|food cost|cogs|cost of goods|supplier|beans|sysco/, 'Cost of goods sold'], [/subscription|software|\bapps?\b|saas/, 'Software'], [/utilit|electric|water|internet/, 'Utilities'], [/insurance/, 'Insurance'], [/card fee|processing|merchant fee|square fee/, 'Merchant fees'], [/bank fee/, 'Bank fees'], [/repair|maintenance|plumb/, 'Repairs & maintenance'], [/supplies/, 'Supplies'], [/travel|meals/, 'Travel & meals'], [/fuel|vehicle/, 'Vehicle & fuel'], [/accountant|lawyer|legal|cpa|professional/, 'Professional fees'], [/interest/, 'Interest expense'], [/\btax/, 'Income tax'], [/draw|pay myself|paid myself|owner pay/, 'Owner draw']];
const SYN_P = [[/dining|eat(ing)? out|restaurant|food deliver|takeout|doordash|uber eats|coffee|starbucks/, 'Dining out'], [/grocer|food\b/, 'Groceries'], [/rent|housing|apartment|mortgage/, 'Housing'], [/subscription|streaming|netflix|spotify/, 'Subscriptions'], [/shopping|amazon|clothes|target/, 'Shopping'], [/gas\b|fuel|car\b|transport|uber|lyft|parking/, 'Transportation'], [/utilit|electric|internet|phone bill|wifi/, 'Bills & utilities'], [/insurance/, 'Insurance'], [/entertain|movies|games|concert/, 'Entertainment'], [/travel|flight|hotel|trip/, 'Travel'], [/health|doctor|pharmacy|medical/, 'Health'], [/school|tuition|textbook|education/, 'Education'], [/fees?\b|interest charge/, 'Fees & interest'], [/haircut|salon|beauty|personal care/, 'Personal care'], [/loan payment|student loan payment|car payment/, 'Loan payments'], [/venmo|zelle/, 'Other spending']];
const findCat = (q, syn) => { for (const [re, c] of syn) if (re.test(q)) return c; return null; };

/* ---------- definitions (shared, with personal touches) ---------- */
const DEFS = [
  [/\bapr\b|annual percentage/, 'APR', 'APR (annual percentage rate) is the yearly interest rate on a balance you carry. Divide by 12 for the monthly rate: 24% APR is about 2% a month. On a credit card, it only applies to the part of your statement balance you don\'t pay by the due date.', X => X.mode === 'p' && X.A.debts.length ? `Your highest is <b>${Math.max(...X.A.debts.map(d => d.apr))}%</b> on ${esc(X.A.debts.slice().sort((a, b) => b.apr - a.apr)[0].name)}.` : ''],
  [/utiliz/, 'Credit utilization', 'Credit utilization is how much of your credit limits you\'re using: balance ÷ limit. It\'s one of the biggest factors in your credit score. Under 30% is good; under 10% is best. It\'s based on the balance your card reports each month, so paying before the statement closes helps.', X => X.mode === 'p' && X.A.util != null ? `Yours is <b>${pct(X.A.util)}</b> (${fmt(X.A.cardBal)} of ${fmt(X.A.cardLim)}).` : ''],
  [/credit score|fico/, 'Credit score', 'A credit score (usually FICO, 300 to 850) predicts how likely you are to repay. The biggest pieces: paying on time (about 35%), how much of your limits you use (about 30%), how long you\'ve had credit, the mix of accounts, and new applications. Paying every bill on time and keeping card balances low covers most of it.', () => ''],
  [/minimum payment/, 'Minimum payment', 'The minimum payment is the smallest amount you can pay to stay in good standing. It\'s usually around interest plus 1% of the balance, which is why paying only the minimum can take years and cost a lot in interest.', X => X.mode === 'p' && X.A.cards[0] ? `Your minimums add up to <b>${fmt(sum(X.A.cards.map(c => +c.min || 0)))}</b> a month on cards.` : ''],
  [/compound/, 'Compound interest', 'Compound interest means you earn interest on your interest. $100 a month at 7% for 30 years is $36,000 put in but grows to about $122,000. It works against you too: unpaid card interest gets added to the balance and charged interest.', () => ''],
  [/index fund|\betf\b/, 'Index funds and ETFs', 'An index fund buys every company in a market index, like the S&P 500, so one purchase spreads your money across hundreds of companies. They have very low fees and have beaten most professional stock pickers over long periods. An ETF is a fund that trades like a stock; many index funds are ETFs.', () => ''],
  [/roth/, 'Roth IRA', INV_NOTES['Roth IRA'], () => ''], [/401 ?\(?k\)?|employer match/, '401(k)', INV_NOTES['401(k)'], () => ''],
  [/emergency fund/, 'Emergency fund', 'An emergency fund is cash set aside for surprises: a car repair, a medical bill, a lost job. The usual goal is 3 to 6 months of spending in a high-yield savings account. Start with $1,000.', X => X.mode === 'p' && X.spend ? `For you, 3 months is <b>${fmt(3 * X.spend)}</b>. You have ${fmt(X.A.cash)} in cash.` : ''],
  [/avalanche|snowball/, 'Avalanche vs snowball', 'Two ways to pay off several debts. Avalanche: pay minimums on everything and put every extra dollar on the highest interest rate. It saves the most money. Snowball: put extra on the smallest balance first for quick wins. It keeps people motivated. Either beats paying only minimums.', () => ''],
  [/net worth/, 'Net worth', 'Net worth is everything you own minus everything you owe. It\'s the single best scoreboard for your finances over time. Negative is normal when you\'re young with student loans; what matters is that it trends up.', X => X.mode === 'p' && X.A.has ? `Yours is <b>${fmt(X.A.net)}</b>.` : ''],
  [/50.?30.?20|budget rule/, 'The 50/30/20 rule', 'A simple budget: about 50% of take-home pay on needs (rent, groceries, bills, minimum debt payments), 30% on wants, and 20% on savings and extra debt payoff.', () => ''],
  [/inflation/, 'Inflation', 'Inflation is prices rising over time, so the same dollar buys less. Cash in a regular account loses buying power; investments that grow faster than inflation keep it.', () => ''],
  [/diversif/, 'Diversification', 'Diversification means not putting all your eggs in one basket. Owning many companies, industries and countries means one bad pick can\'t sink you. A total-market index fund is diversified in one purchase.', () => ''],
  [/ebitda/, 'EBITDA', 'EBITDA is earnings before interest, taxes, depreciation and amortization: the profit from running the business, before loan costs, taxes and the accounting wear-and-tear on equipment. Lenders and buyers use it to compare businesses.', X => X.mode === 'b' ? `Yours averaged <b>${fmt(avg(lastM(X.B, 3).map(m => m.ebitda)))}</b> a month over the last 3 months.` : ''],
  [/gross (margin|profit)/, 'Gross margin', 'Gross margin is sales minus the direct cost of what you sold (ingredients, inventory, card fees), as a share of sales. It shows how much each sale contributes toward rent, payroll and profit.', X => X.mode === 'b' ? `Yours is <b>${pct(X.K.gm)}</b>: each $1 of sales leaves ${Math.round(100 * X.K.gm)}¢.` : ''],
  [/net (margin|income)/, 'Net income', 'Net income is what is left after every cost, including depreciation, interest and tax. Net margin is net income ÷ sales.', X => X.mode === 'b' ? `Yours averaged <b>${fmt(X.K.ni3)}</b> a month, a ${pct(X.K.nm)} margin.` : ''],
  [/cash ?flow/, 'Cash flow', 'Cash flow is money actually moving in and out. Profit and cash differ: buying equipment uses cash but is spread over years as depreciation; a loan brings cash but isn\'t income. The cash flow statement splits cash into operating, investing and financing.', X => X.mode === 'b' ? `Last month: <b>${fmt(X.K.cur.cfo)}</b> from operations, ${fmt(X.K.cur.ncf)} net change in cash.` : ''],
  [/balance sheet/, 'Balance sheet', 'A balance sheet is a snapshot of what you own (assets), what you owe (liabilities), and what\'s left for the owner (equity). Assets always equal liabilities plus equity.', X => X.mode === 'b' ? `Yours: ${fmt(X.K.cur.assets)} in assets, ${fmt(X.K.cur.loans)} owed, ${fmt(X.K.cur.equity)} equity.` : ''],
  [/income statement|p ?&amp; ?l|p ?& ?l|profit and loss/, 'Profit & loss', 'The profit & loss (income statement) shows sales, minus costs, equals profit, for a period like a month.', () => ''],
  [/depreciat/, 'Depreciation', 'Depreciation spreads the cost of equipment over its useful life. An $18,000 machine used for 5 years counts as $300 a month of cost, so one big purchase doesn\'t make a single month look terrible. It\'s not cash leaving; that happened when you bought it.', () => ''],
  [/runway/, 'Runway', 'Runway is how many months your cash would last at your current burn (how fast cash is falling). If cash is growing, runway isn\'t a concern.', X => X.mode === 'b' ? (X.K.burn ? `Yours is about <b>${X.K.runway.toFixed(1)} months</b>.` : 'Your cash is growing, so runway isn\'t a concern right now.') : ''],
  [/\bburn\b/, 'Burn rate', 'Burn rate is how much cash a business loses per month.', () => ''],
  [/retained earnings/, 'Retained earnings', 'Retained earnings are all the profit a business has kept since it started, after owner draws or dividends.', X => X.mode === 'b' ? `Yours: <b>${fmt(X.K.cur.re)}</b>.` : ''],
  [/working capital/, 'Working capital', 'Working capital is short-term assets minus short-term debts. It\'s the cushion that pays bills while you wait for sales to come in.', () => ''],
  [/accrual|cash basis/, 'Cash vs accrual', 'Cash basis records money when it moves. Accrual records sales when earned and costs when incurred, even if not paid yet. Ledgerline uses cash basis because it\'s built from bank data; your accountant may use accrual for taxes.', () => ''],
  [/cogs|cost of goods/, 'Cost of goods sold', 'COGS is the direct cost of what you sold: ingredients, inventory, materials and card processing fees. It rises and falls with sales.', () => ''],
  [/equity/, 'Equity', 'Equity is the part of the business (or your stuff) that\'s truly yours: assets minus debts.', () => '']
];
function defAnswer(d, X) { const extra = d[3](X); return P_(`<b>${d[1]}</b>`) + P_(d[2]) + (extra ? P_(extra) : ''); }

/* ---------- context ---------- */
function aiCtx() {
  if (isBiz()) { const c = bizCtx(); return c ? Object.assign({ mode: 'b' }, c) : null; }
  const c = perCtx(); return c.P || c.A.has ? Object.assign({ mode: 'p' }, c) : null;
}
function welcome() {
  const X = aiCtx(); if (!X) return P_("Hi! I'm your Ledgerline assistant. Import a CSV or add an account and I'll start explaining your numbers.");
  if (X.mode === 'b') return P_(`Hi! I've gone through <b>${X.sp.txns.length.toLocaleString()} transactions</b> for ${esc(shortName(X.sp) || 'your business')}. Your health score is <b>${X.H.score}</b> (${X.H.label.toLowerCase()}).`) + P_('Ask me anything about your numbers, or a finance term you keep hearing. A few ideas:') + QCHIPS(SUGG.b.slice(0, 4));
  return P_(`Hi${shortName(X.sp) ? ' ' + esc(shortName(X.sp)) : ''}! I've looked at ${X.P ? `<b>${X.sp.txns.length.toLocaleString()} transactions</b>` : 'your accounts'}${X.A.has && X.P ? ` and ${X.sp.accts.length} accounts` : ''}. ${X.score ? `Your money score is <b>${X.score.score}</b> (${X.score.label.toLowerCase()}).` : ''}`) + P_("Ask me what's going on with a card, how to get out of debt, whether you can afford something, or what any money term means.") + QCHIPS(SUGG.p.slice(0, 4));
}

/* ---------- answers ---------- */
function answer(q0) {
  const X = aiCtx(); if (!X) return P_('Import a CSV or add an account first and I\'ll take a look.');
  const q = ' ' + q0.toLowerCase().replace(/[’']/g, "'").replace(/[?!]+/g, ' ') + ' ', amt = parseAmt(q), isDef = /what('s| is| are| does)|explain|define|meaning|mean\b|how does|how do .* work/.test(q);
  if (isDef && !/my (credit )?score|my fico/.test(q) && !/my |i |me /.test(q.replace(/what('s| is) my/, ''))) { const d = DEFS.find(d => d[0].test(q)); if (d) return defAnswer(d, X); const l = X.mode === 'p' && LESSONS.find(l => l.re.test(q)); if (l) return lessonAnswer(l); }
  if (/^\s*(hi|hello|hey|yo|sup)\b/.test(q)) return welcome();
  return X.mode === 'b' ? answerB(q, X, amt, isDef) : answerP(q, X, amt, isDef);
}
const lessonAnswer = l => P_(`<b>${l.t}</b>: ${l.s}`) + P_(l.b) + P_(`<b>Why it matters:</b> ${l.w}`);
function answerP(q, X, amt, isDef) {
  const { sp, P, A, plan } = X;
  if (/(my|raise|improve|boost|increase|fix|build|good|estimate).*(credit|fico)|credit score.*(my|raise|improve|boost|increase|go up|good)|what('s| is) my (credit )?score/.test(q) && !/utiliz/.test(q)) { const C = creditScore(sp);
    if (!C) return P_('Add your credit cards (with limits) and any loans, and I can estimate your credit score.') + GO('credit', 'Open Credit');
    const T = creditTips(sp, C), weak = C.parts.slice().sort((a, b) => a[2] / a[1] - b[2] / b[1])[0];
    return P_(`My estimate is <b>${C.score}</b> (${C.band[2].toLowerCase()}), likely somewhere between ${C.score - 25} and ${C.score + 25}. That's an estimate from your accounts, not an official score.`)
      + P_(`What's holding it back most: <b>${weak[0].toLowerCase()}</b>. ${weak[3]}`)
      + `<ul style="margin:0 0 8px;padding-left:18px">${T.slice(0, 3).map(t => `<li><b>${t[1]}</b>${t[0] ? ` (about +${t[0]} points)` : ''}. ${t[2]}</li>`).join('')}</ul>` + GO('credit', 'See my credit breakdown'); }
  const card = findAcct(q, sp);
  if (card && !/afford|spend|spent/.test(q)) {
    const e = explainAcct(card, X); return P_(`<b>${esc(card.name)}</b>`) + e.html.replace(/<div class="xp">|<\/div>$/g, '').replace(/<h4>/g, '<p><b>').replace(/<\/h4>/g, '</b></p>') + GO('accounts', 'See all accounts'); }
  if (/afford|buy|purchase|can i get/.test(q) && amt) { sp.aff = { kind: /month|monthly|\/mo|a mo\b|per mo|lease|subscription/.test(q) ? 'monthly' : 'one', amt }; sp.plan = 'afford'; save();
    const v = document.createElement('div'); v.innerHTML = viewPlanP(perCtx()); const vd = v.querySelector('.verdict');
    return (vd ? P_(`<b>${vd.querySelector('.big').textContent}</b>`) + P_(vd.querySelector('p').innerHTML) : P_('I need your income and spending (import a CSV) to answer that well.')) + GO('plan', 'Open the afford-it planner', 'data-ptab="afford"'); }
  if (/(credit )?cards?\b/.test(q) && /pay|owe|minimum|what should|explain|doing|balance/.test(q) && A.cards.length) {
    const rows = A.cards.filter(c => +c.bal > 0).sort((a, b) => b.apr - a.apr);
    if (!rows.length) return P_('Your cards are all at $0. Use them for small things and pay in full each month to build credit.');
    return P_(`Here's what I'd pay this month, using your ${sp.method} plan with ${fmt(+sp.extra)} extra:`) + TBL(['Card', 'Owe', 'APR', 'Pay'], rows.map(c => [esc(c.name), fmt(+c.bal), c.apr + '%', `<b>${fmt(X.spare >= +c.bal ? +c.bal : Math.max(+c.min, plan ? plan.first[c.id] || 0 : 0))}</b>`]))
      + P_(X.spare >= sum(rows.map(c => +c.bal)) ? 'You have enough spare cash to clear them completely, which means $0 interest. That\'s the best move.' : `Why: carrying ${fmt(sum(rows.map(c => +c.bal)))} costs about <b>${fmt(sum(rows.map(c => c.bal * c.apr / 1200)))} a month</b> in interest. Always pay every minimum on time, then put extra on the highest rate first.`) + GO('accounts', 'See the full breakdown'); }
  if (!/invest|stock|401|roth|retire/.test(q) && /debt|pay (it )?off|payoff|debt.free|avalanche|snowball|which.*first/.test(q) && A.debts.length) {
    const base = payoff(A.debts, 0, sp.method, true);
    return P_(`You owe <b>${fmt(A.debt)}</b> across ${A.debts.length} debts. With minimums plus <b>${fmt(+sp.extra)} extra</b> a month using the <b>${sp.method}</b> method, you'd be debt-free around <b>${plan.never ? 'never at this pace' : futMonth(plan.months)}</b> and pay ${fmt(plan.interest)} in interest.`)
      + (base && !base.never && !plan.never ? P_(`Paying only minimums would cost ${fmt(base.interest)} and take ${yrsMo(base.months)}. Your plan saves <b>${fmt(base.interest - plan.interest)}</b>.`) : '')
      + P_('Order of attack: ' + plan.order.map((d, i) => `${i + 1}. ${esc(d.name)} (${d.apr}%)`).join(', ') + '. When one is paid off, its payment rolls into the next.') + GO('plan', 'Open my payoff plan', 'data-ptab="debt"'); }
  if (/retire|retirement|nest egg|how much do i need/.test(q) && !/roth ira\?|what is/.test(q)) { const R = sp.ret, st = styleOf(sp.inv), target = Math.max(0, (R.spend - R.ss) * 12) / (R.rate / 100), yrs = Math.max(1, R.retAge - R.age), B = backtest(MIXES[st], A.invest, +R.mo, Math.min(yrs, HY1 - HY0)), hit = B ? B.out.filter(o => o.real >= target).length / B.n : 0;
    return P_(`Your retirement number is about <b>${fmt(target)}</b> in today's dollars: ${fmt(R.spend)}/mo of spending minus ${fmt(R.ss)}/mo of Social Security, times 12, divided by a ${R.rate}% withdrawal rate.`)
      + P_(`Investing ${fmt(+R.mo)}/mo for ${yrs} years in a ${st} mix would have hit that in <b>${pct(hit)}</b> of historical periods since ${HY0}. ${hit < 0.75 ? 'Raise the monthly amount, retire a bit later, or plan to spend a little less.' : "You're on track. Keep it automatic."}`) + GO('plan', 'Open the retirement planner', 'data-ptab="retire"'); }
  if (/what (should|do|can) i (invest|buy|put)|which (funds?|etfs?|index)|what (funds?|etfs?)|where (should|do) i (put|invest)|how (do|should|can) i (start )?invest|best (fund|etf|index)|tell me what to (do|buy)/.test(q)) { const PL = investPlan(X), W = PL.w, F = FUNDS[sp.inv.broker || 'etf'];
    return PL.out.map(o => P_(`<b>${o[1]}.</b> ${o[2]}`)).join('')
      + P_(`<b>What to buy with each ${fmt(PL.mo)} (${PL.st} mix):</b>`) + TBL(['Fund', 'Per month'], [[`${F[1][0][0]} · ${F[1][0][1]}`, fmt(PL.mo * 0.7 * W.s)], [`${F[1][1][0]} · ${F[1][1][1]}`, fmt(PL.mo * 0.3 * W.s)], [`${F[1][2][0]} · ${F[1][2][1]}`, fmt(PL.mo * (W.b + W.c))]].filter(r => r[1] !== '$0'))
      + P_('Or one target-date index fund for your retirement year does the same thing automatically.') + P_('<span class="sub small">General guidance from your numbers, not individualized advice.</span>') + GO('invest', 'See my full plan', 'data-itab="overview"'); }
  if (/save more|earn more|make more|get rich|wealthy|build wealth|not enough money|broke/.test(q) && P) { const C = coachP(X);
    if (C) return P_(`<b>${C[1]}</b>`) + P_(C[2]) + GO('plan', 'Set savings goals', 'data-ptab="goals"'); }
  if (/position siz|how many shares|stop.?loss|risk.?reward|1% rule/.test(q)) { const l = LESSONS.find(l => l.re.test(q)); return lessonAnswer(l) + GO('invest', 'Open the trade planner', 'data-itab="short"'); }
  if (/should i (buy|sell|get into)|will .*(go up|go down|rise|fall|crash|moon)|predict|stock tips?|hot stock|(what|which|best|good) (stock|crypto|coin)s?|is .* a good (buy|investment)|price target/.test(q)) {
    return P_("Honest answer: I can't tell you whether a specific stock will go up, and neither can anyone else reliably. Professional fund managers mostly fail to beat a plain index fund over time. What I <i>can</i> do is help you judge it like a pro would:")
      + `<ul style="margin:0 0 8px;padding-left:18px"><li><b>Read the trend</b> with the bullish/bearish signal check (moving averages, higher highs, volume, RSI).</li><li><b>Size it safely</b> with the trade planner, so being wrong costs about 1% of your account.</li><li><b>Keep it small:</b> single stocks under 5–10% of what you invest, with the core in broad index funds.</li></ul>`
      + P_('<span class="sub small">Education, not investment advice.</span>') + GO('invest', 'Open the signal check', 'data-itab="short"'); }
  if (/short.?term|few months|couple (of )?months|next year|swing trad|day trad|quick (money|profit|gains)|flip/.test(q) && /invest|trad|money|stock|profit|gain|save/.test(q)) {
    return P_("It depends what the money is for. <b>If you'll need it within about 2 years</b> (rent, a car, tuition), don't put it in stocks: they can be down 20% exactly when you need it. High-yield savings, Treasury bills, CDs or a money market fund keep it safe and still pay interest.")
      + P_("<b>If you want to trade for a few months</b>, go in with eyes open: most short-term traders lose money (a big study of Brazilian day traders found about 97% of persistent ones did), and gains under a year are taxed like regular income. If you still want to learn, use a small amount, plan the exit before you enter, and risk about 1% per trade.")
      + GO('invest', 'See short-term options and the trade planner', 'data-itab="short"'); }
  if (/portfolio|allocation|diversif|my holdings|my investments|rebalanc|my mix/.test(q)) { const Pf = portfolio(sp), prof = profileOf(sp.inv.quiz);
    if (!Pf.H.length) return P_(`You have ${fmt(A.invest)} in investment accounts, but I don't know what's inside them yet. Add your holdings on the Invest page and I'll check how diversified you are.`) + GO('invest', 'Add holdings', 'data-itab="overview"');
    return P_(`Your portfolio is <b>${fmt(Pf.total)}</b>${Pf.gain != null ? `, ${Pf.gain >= 0 ? 'up' : 'down'} ${fmt(Math.abs(Pf.gain))} overall` : ''}. Diversification score: <b>${Pf.div}/100</b>.`)
      + TBL(['Slice', 'Share'], BUCKETS.filter(b => Pf.by[b[0]]).map(b => [b[1], pct(Pf.share(b[0]))])) + Pf.warn.map(w => P_(w[1])).join('')
      + (prof ? P_(`Your target as a <b>${prof.name}</b> investor is ${prof.t.US + prof.t.Intl}% stocks and ${prof.t.Bonds}% bonds.`) : P_('Take the 5-question style quiz on the Long-term tab to get a target mix.')) + GO('invest', 'See your long-term plan', 'data-itab="long"'); }
  if (/bull|bear/.test(q)) return lessonAnswer(LESSONS.find(l => l.t === (/ish/.test(q) ? 'Bullish and bearish signals' : 'Bull and bear markets'))) + GO('invest', 'Try the signal check', 'data-itab="short"');
  if (/invest|stock|401|roth|retire|ira\b/.test(q)) {
    const hd = X.highDebt.find(d => d.g === 'card');
    return P_(hd ? `My take: first grab any employer 401(k) match (free money), then pay off <b>${esc(hd.name)}</b> at ${hd.apr}%. Paying it off is a guaranteed ${hd.apr}% return, and no investment reliably beats that. After that, build 3 months of savings, then invest steadily.` : X.spend && A.cash < 3 * X.spend ? `You're close. Build your emergency fund to 3 months (${fmt(3 * X.spend)}) first, then invest steadily. Keep getting any employer match in the meantime.` : `You're in a good spot to invest. A low-cost total-market or S&P 500 index fund in a Roth IRA or 401(k), added to every month automatically, is the classic simple approach.`)
      + (A.invest ? P_(`You have ${fmt(A.invest)} invested${A.invContrib ? ` and add ${fmt(A.invContrib)} a month. At 7% a year that could be about <b>${fmt(fv(A.invest, A.invContrib, 7, 30))}</b> in 30 years` : ''}.`) : '') + P_('<span class="sub small">Education, not investment advice.</span>') + GO('invest', 'Open Invest', 'data-itab="overview"'); }
  if (/health|score|how am i doing|how('s| are) my finances|doing ok|overall/.test(q) && X.score) { const H = X.score, weak = H.parts.slice().sort((a, b) => a[1] / a[2] - b[1] / b[2])[0];
    return P_(`Your money score is <b>${H.score}/100</b>, ${H.label.toLowerCase()}.`) + TBL(['Part', 'Points'], H.parts.map(p => [p[0], `${Math.round(p[1])} / ${p[2]}`])) + P_(`Biggest opportunity: <b>${weak[0].toLowerCase()}</b>. ${weak[3]}`) + GO('home', 'See my home page'); }
  if (/subscri/.test(q)) { const subs = recurringP(sp).filter(r => r.cat === 'Subscriptions'); if (!subs.length) return P_("I don't see any repeating subscriptions yet.");
    return P_(`I found <b>${subs.length} subscriptions</b> costing <b>${fmt(sum(subs.map(s => s.amt)))} a month</b> (${fmt(12 * sum(subs.map(s => s.amt)))} a year):`) + TBL(['Service', 'Monthly'], subs.map(s => [esc(s.name), fmt2(s.amt)])) + P_('Quick test: if you didn\'t use it this week, cancel it. You can always sign back up.') + GO('spend', 'See spending'); }
  if (/upcoming|coming up|\bdue\b|bills/.test(q)) { const bl = X.bills; if (!bl.length) return P_('No upcoming bills found yet.');
    return P_(`Here's what's due in the next 30 days, about <b>${fmt(sum(bl.map(b => b.amt)))}</b> in total:`) + TBL(['Date', 'Bill', 'Amount'], bl.slice(0, 10).map(b => [dLabel(b.date), esc(b.name), fmt(b.amt)]).map(r => [r[0], r[1], r[2]])) + GO('home', 'Back to home'); }
  if (/emergency|rainy day|safety net/.test(q)) return defAnswer(DEFS.find(d => d[1] === 'Emergency fund'), X) + GO('accounts', 'See my savings');
  if (/save more|saving more|cut|spend less|reduce|tips|budget/.test(q) && P) { const L = P.M[P.k], cats = Object.entries(catSpend(sp, P.months.slice(-3))).filter(([c]) => CATS_P[c] === 'want').sort((a, b) => b[1] - a[1]).slice(0, 3);
    const subs = recurringP(sp).filter(r => r.cat === 'Subscriptions');
    return P_(`Lately you keep <b>${pct(P.kept3 / (P.inc3 || 1))}</b> of what you earn. Here's where the easiest money is:`)
      + `<ul style="margin:0 0 8px;padding-left:18px">${cats.map(([c, v]) => `<li><b>${esc(c)}</b>: ${fmt(v / 3)}/mo. Cutting a third saves ${fmt(v / 9)}/mo.</li>`).join('')}${subs.length ? `<li><b>Subscriptions</b>: ${subs.length} for ${fmt(sum(subs.map(s => s.amt)))}/mo. Cancel two and save ~${fmt(sum(subs.slice(-2).map(s => s.amt)))}.</li>` : ''}${A.cardBal ? `<li><b>Card interest</b>: about ${fmt(sum(A.cards.map(c => (+c.bal || 0) * (+c.apr || 0) / 1200)))}/mo. Paying cards down is a guaranteed saving.</li>` : ''}</ul>`
      + P_('Best trick: move savings automatically on payday, so you spend what\'s left instead of saving what\'s left.') + GO('spend', 'See my spending'); }
  if (P) { const cat = findCat(q, SYN_P), mk = findMonth(q, P.months);
    if (cat && /spend|spent|cost|much|pay|paying|on /.test(q)) { const ser = P.months.map(k => [k, -(P.M[k].cats[cat] || 0)]), cur = mk ? ser.find(s => s[0] === mk) : ser[ser.length - 1], a3 = avg(ser.slice(-3).map(s => s[1]));
      if (!a3 && !cur[1]) return P_(`I don't see any ${cat.toLowerCase()} spending.`);
      return P_(`You spent <b>${fmt(cur[1])}</b> on ${cat.toLowerCase()} in ${mName(cur[0])}, and about ${fmt(a3)} a month on average lately${P.inc3 ? `, which is ${pct(a3 / P.inc3)} of your income` : ''}.`) + TBL(['Month', 'Spent'], ser.slice(-6).map(s => [mLabel(s[0]), fmt(s[1])])) + GO('spend', 'Dig into ' + cat.toLowerCase(), `data-drill="${esc(cat)}"`); }
    if (/income|earn|make|paycheck|side hustle/.test(q)) return P_(`You've earned about <b>${fmt(P.inc3)} a month</b> lately.`) + TBL(['Month', 'Earned', 'Spent', 'Kept'], P.months.slice(-6).map(k => [mLabel(k), fmt(P.M[k].inc), fmt(P.M[k].spend), fmt(P.M[k].kept)]));
    if (/spend|spent|where.*(money|it) go/.test(q)) { const cs = Object.entries(catSpend(sp, [mk || P.k])).sort((a, b) => b[1] - a[1]).slice(0, 7);
      return P_(`In ${mName(mk || P.k)} you spent <b>${fmt(sum(cs.map(c => c[1])))}</b>. Top categories:`) + TBL(['Category', 'Spent'], cs.map(([c, v]) => [esc(c), fmt(v)])) + GO('spend', 'See spending'); } }
  if (/net worth|worth/.test(q) && A.has) return P_(`Your net worth is <b>${fmt(A.net)}</b>: ${fmt(A.assets)} you own minus ${fmt(A.debt)} you owe.`) + P_(A.net < 0 ? "Negative is normal early on, especially with student loans. What matters is that it climbs every year." : 'Nice. Keep it trending up.') + GO('accounts', 'See accounts');
  if (/cash|money do i have|balance|how much do i have/.test(q) && A.has) return P_(`You have <b>${fmt(A.cash)}</b> in checking and savings${X.spend ? `, about ${(A.cash / X.spend).toFixed(1)} months of spending` : ''}.`) + GO('accounts', 'See accounts');
  const d = DEFS.find(d => d[0].test(q)); if (d) return defAnswer(d, X);
  const ls = LESSONS.find(l => l.re.test(q)); if (ls) return lessonAnswer(ls) + GO('invest', 'More in Invest → Learn', 'data-itab="learn"');
  return P_("I'm not sure about that one yet. I can explain any of your cards, loans or investments, build a debt payoff plan, check if you can afford something, break down your spending, or explain money terms. Try one of these:") + QCHIPS(SUGG.p.slice(0, 6));
}
function answerB(q, X, amt) {
  const { sp, B, F, K, H } = X, ks = B.months, mk = findMonth(q, ks);
  if (/afford|hire|hiring|new employee|buy|purchase/.test(q) && (amt || /hire|hiring|employee/.test(q))) {
    if (!amt) return P_('How much would you pay them per month? For example:') + QCHIPS(['Can I afford to hire at $2,500/month?', 'Can I afford to hire at $4,000/month?']);
    const kind = /hire|hiring|employee|staff|worker/.test(q) ? 'hire' : /month|monthly|\/mo|per mo|lease/.test(q) ? 'monthly' : 'one';
    sp.aff = { kind, amt, wk: sp.aff.wk || 2 }; save(); const F2 = forecastB(sp, B, affOptsB(sp.aff)), V = verdictB(sp, K, F2, sp.aff);
    return P_(`<b>${V.big}</b>`) + P_(V.t) + GO('plan', 'See it on the forecast'); }
  const p = parsePct(q);
  if (p && /(sales|revenue|business)/.test(q)) { const dn = /drop|fall|fell|down|lose|decrease|cut|slow|lower/.test(q), ch = dn ? -p : p, F2 = forecastB(sp, B, { scen: { rev: ch, exp: 0 } }), dProfit = K.rev3 * p / 100 * K.gm;
    return P_(`If sales ${dn ? 'fell' : 'rose'} ${p}%, cash would ${dn ? 'bottom out' : 'sit'} at <b>${fmt(F2.min)}</b> over the next 13 weeks and end at <b>${fmt(F2.fEnd)}</b> (vs ${fmt(K.fEnd)} today).`) + P_(`Monthly profit would ${dn ? 'drop' : 'rise'} by about <b>${fmt(dProfit)}</b>, to ${fmt(K.ni3 + (dn ? -dProfit : dProfit))}, assuming ingredient costs move with sales.`) + GO('plan', 'Try it with the sliders'); }
  if (/health|score|how am i doing|how('s| is) (my|the) business|how are we doing|overall/.test(q)) { const weak = H.parts.slice().sort((a, b) => a[1] / a[2] - b[1] / b[2])[0];
    return P_(`Your health score is <b>${H.score}/100</b>, ${H.label.toLowerCase()}.`) + TBL(['Part', 'Points'], H.parts.map(p => [p[0], `${Math.round(p[1])} / ${p[2]}`])) + P_(`Weakest area: <b>${weak[0].toLowerCase()}</b>. ${weak[3]}`) + GO('home', 'See the dashboard'); }
  if (/why|what changed|what happened/.test(q) && /profit|income|margin|money|earn|lower|drop|down|change|up/.test(q)) {
    const k = mk || ks[ks.length - 1], i = ks.indexOf(k); if (i < 1) return P_('I need at least two months of data to compare.');
    const m = B.M[k], pm = B.M[ks[i - 1]], d = m.ni - pm.ni, cats = new Set(Object.keys(m.cats).concat(Object.keys(pm.cats)));
    const drv = [...cats].filter(c => ['rev', 'cogs', 'opex', 'int', 'tax', 'unc'].includes(CATS_B[c])).map(c => [c, (m.cats[c] || 0) - (pm.cats[c] || 0)]);
    if (Math.abs(m.dep - pm.dep) > 1) drv.push(['Depreciation', -(m.dep - pm.dep)]);
    drv.sort((a, b) => Math.abs(b[1]) - Math.abs(a[1])); const top = drv.slice(0, 4), t0 = top[0];
    let why = ''; if (t0) { const ty = CATS_B[t0[0]]; why = ty === 'rev' ? `The main driver was sales, which ${t0[1] >= 0 ? 'rose' : 'fell'} by ${fmt(Math.abs(t0[1]))}.` : ty === 'tax' ? `The main driver was income tax: an estimated tax payment of ${fmt(Math.abs(t0[1]))}. That's a one-off, not a change in how the business runs.` : `The main driver was ${t0[0].toLowerCase()}, which ${t0[1] < 0 ? 'cost' : 'saved'} ${fmt(Math.abs(t0[1]))} ${t0[1] < 0 ? 'more' : ''} than the month before.`; }
    return P_(`Profit was <b>${fmt(m.ni)}</b> in ${mName(k)} vs ${fmt(pm.ni)} in ${mName(ks[i - 1])}, ${d >= 0 ? 'up' : 'down'} <b>${fmt(Math.abs(d))}</b>.`) + TBL(['What moved', 'Effect on profit'], top.map(([c, v]) => [esc(c), `<span class="${v >= 0 ? 'up' : 'dn'}">${v >= 0 ? '+' : '−'}${fmt(Math.abs(v)).replace('−', '')}</span>`])) + P_(why) + GO('reports', 'Open the P&L', 'data-rep="is"'); }
  if (/runway|run out|how long|last me|survive/.test(q)) return (K.burn ? P_(`At your recent pace, cash falls about <b>${fmt(K.burn)} a month</b>, so your ${fmt(K.cash)} lasts about <b>${K.runway.toFixed(1)} months</b>.`) : P_(`You're not burning cash. Over the last 3 months cash grew about <b>${fmt(K.ncf3)} a month</b> after everything, including loan payments and owner draws. Runway isn't a worry right now.`)) + P_(`The 13-week forecast's low point is ${fmt(K.fMin)} (week of ${dLabel(K.fMinW.ws)}).`) + GO('plan', 'See the forecast');
  if (/upcoming|coming up|\bdue\b|bills|recurring/.test(q)) { const bl = billsB(F, 30); return P_(`About <b>${fmt(-sum(bl.map(b => b.amt)))}</b> in recurring bills over the next 30 days:`) + TBL(['Date', 'Bill', 'Amount'], bl.slice(0, 10).map(b => [dLabel(b.date), esc(b.name), fmt(-b.amt)])) + GO('plan', 'See the plan'); }
  if (/break.?even/.test(q)) { const be = K.fixed / (K.gm || 1); return P_(`You break even at about <b>${fmt(be)} in sales a month</b>.`) + P_(`Why: fixed costs (rent, payroll, software and so on) run about ${fmt(K.fixed)} a month, and each $1 of sales leaves ${Math.round(100 * K.gm)}¢ after direct costs. ${fmt(K.fixed)} ÷ ${pct(K.gm)} = ${fmt(be)}. You're averaging ${fmt(K.rev3)}, ${pct(Math.abs(K.rev3 / be - 1))} ${K.rev3 >= be ? 'above' : 'below'} it.`) + GO('reports', 'See all ratios', 'data-rep="ratio"'); }
  const cat = findCat(q, SYN_B);
  if (/cut|save money|reduce|lower (my )?(cost|expense)|improve|tips|advice|more profitable/.test(q)) { const L3 = lastM(B, 3), c = n => -avg(L3.map(m => m.cats[n] || 0)), rev = K.rev3, tips = [];
    tips.push([rev * 0.03, `<b>Raise prices 3%</b>: about +${fmt(rev * 0.03)} a month, almost all of it profit. Most customers won't notice.`]);
    if (c('Payroll') / rev > 0.28) tips.push([c('Payroll') * 0.05, `<b>Payroll</b> is ${pct(c('Payroll') / rev)} of sales. Matching shifts to your busiest hours could save ~5% (${fmt(c('Payroll') * 0.05)}/mo).`]);
    if (c('Cost of goods sold') / rev > 0.3) tips.push([c('Cost of goods sold') * 0.03, `<b>Cost of goods</b> is ${pct(c('Cost of goods sold') / rev)} of sales. Getting 3% better pricing from your main supplier saves ${fmt(c('Cost of goods sold') * 0.03)}/mo.`]);
    if (c('Merchant fees') / rev > 0.025) tips.push([rev * 0.003, `<b>Card fees</b> run ${pct(c('Merchant fees') / rev, 1)} of sales. Every 0.3% you negotiate off saves ${fmt(rev * 0.003)}/mo.`]);
    if (c('Software') > 100) tips.push([c('Software') * 0.25, `<b>Software</b>: ${fmt(c('Software'))}/mo. Audit what you actually use.`]);
    if (c('Rent') / rev > 0.1) tips.push([0, `<b>Rent</b> is ${pct(c('Rent') / rev)} of sales. If your lease renews soon, negotiate with these numbers in hand.`]);
    if (c('Bank fees') > 0) tips.push([c('Bank fees'), `<b>Bank fees</b>: ${fmt(c('Bank fees'))}/mo. Many business accounts have no monthly fee.`]);
    tips.sort((a, b) => b[0] - a[0]); return P_('Ranked by how much each could add to monthly profit:') + `<ol style="margin:0 0 8px;padding-left:20px">${tips.slice(0, 5).map(t => `<li style="margin-bottom:6px">${t[1]}</li>`).join('')}</ol>` + GO('spend', 'See spending'); }
  if (/biggest|largest|most expensive|top (expense|cost)|where.*(money|cash).*(go|going|went)|expenses/.test(q) && !cat) { const L3 = lastM(B, 3), o = {}; for (const m of L3) for (const [c, v] of Object.entries(m.cats)) if (v < 0 && MB.spendTypes.includes(CATS_B[c])) o[c] = (o[c] || 0) - v / 3;
    const top = Object.entries(o).sort((a, b) => b[1] - a[1]).slice(0, 6); return P_('Your biggest costs, averaged over the last 3 months:') + TBL(['Category', 'Per month', '% of sales'], top.map(([c, v]) => [esc(c), fmt(v), pct(v / K.rev3)])) + GO('spend', 'See all spending'); }
  if (cat) { if (monthWord(q) && !mk) return P_("I don't have that month in your data yet. Your data covers " + mName(ks[0]) + ' to ' + mName(ks[ks.length - 1]) + '.') + QCHIPS(['How much did I spend on ' + cat.toLowerCase() + ' last month?']);
    const ser = ks.map(k => [k, -(B.M[k].cats[cat] || 0)]), cur = mk ? ser.find(s => s[0] === mk) : ser[ser.length - 1], a3 = avg(ser.slice(-3).map(s => s[1]));
    if (!a3 && !cur[1]) return P_(`I don't see any ${cat.toLowerCase()} in your transactions.`);
    return P_(`${CATS_B[cat] === 'draw' ? 'You took out' : 'You spent'} <b>${fmt(cur[1])}</b> on ${cat.toLowerCase()} in ${mName(cur[0])}, and about ${fmt(a3)} a month over the last 3 months (${pct(a3 / K.rev3)} of sales).`) + TBL(['Month', 'Amount'], ser.slice(-6).map(s => [mLabel(s[0]), fmt(s[1])])) + (cat === 'Income tax' ? P_('Many owners set aside 25–30% of profit for taxes. Your CPA can give you the right number.') : '') + GO('spend', 'Dig into ' + cat.toLowerCase(), `data-drill="${esc(cat)}"`); }
  if (/profit|net income|make money|making money|earn|bottom line|margin/.test(q)) { const k = mk || ks[ks.length - 1];
    return P_(`Profit in ${mName(k)} was <b>${fmt(B.M[k].ni)}</b> on ${fmt(B.M[k].revenue)} of sales (${pct(B.M[k].ni / (B.M[k].revenue || 1))}).`) + TBL(['Month', 'Sales', 'Profit', 'Margin'], ks.slice(-6).map(k => [mLabel(k), fmt(B.M[k].revenue), fmt(B.M[k].ni), pct(B.M[k].ni / (B.M[k].revenue || 1))])) + GO('reports', 'Open the P&L', 'data-rep="is"'); }
  if (/revenue|sales|brought in|turnover|income/.test(q)) { const best = ks.slice().sort((a, b) => B.M[b].revenue - B.M[a].revenue)[0];
    return P_(`Sales averaged <b>${fmt(K.rev3)} a month</b> over the last 3 months${K.revGrowth != null ? `, ${K.revGrowth >= 0 ? 'up' : 'down'} ${pct(Math.abs(K.revGrowth))} on the 3 before` : ''}. Best month: ${mName(best)} at ${fmt(B.M[best].revenue)}.`) + TBL(['Month', 'Sales'], ks.slice(-6).map(k => [mLabel(k), fmt(B.M[k].revenue)])) + GO('home', 'See the dashboard'); }
  if (/cash|bank|balance|money do i have|how much money/.test(q)) return P_(`Cash is <b>${fmt(K.cash)}</b>. ${K.ncf3 >= 0 ? `It's been growing about ${fmt(K.ncf3)} a month` : `It's been falling about ${fmt(K.burn)} a month`}. In 13 weeks the forecast has it at ${fmt(K.fEnd)}, with a low of ${fmt(K.fMin)}.`) + GO('plan', 'See the forecast');
  if (/loan|debt|owe/.test(q)) { const L3 = lastM(B, 3), svc = avg(L3.map(m => m.interest - m.loanout)); return P_(`You owe <b>${fmt(K.cur.loans)}</b> on loans. Payments average ${fmt(svc)} a month (principal plus interest).`) + (svc > 0 ? P_(`Debt service coverage is <b>${(avg(L3.map(m => m.ebitda)) / svc).toFixed(2)}×</b>: your cash profit covers loan payments that many times. Banks like 1.25× or more.`) : ''); }
  const d = DEFS.find(d => d[0].test(q)); if (d) return defAnswer(d, X);
  const words = q.split(/[^a-z&]+/).filter(w => w.length >= 4 && !STOP.has(w));
  for (const w of words) { const hits = sp.txns.filter(t => t.desc.toLowerCase().includes(w)); if (hits.length) { const out = -sum(hits.filter(t => t.amt < 0).map(t => t.amt)), inn = sum(hits.filter(t => t.amt > 0).map(t => t.amt));
    return P_(`I found <b>${hits.length} transactions</b> matching "${esc(w)}": ${out ? `${fmt(out)} paid out` : ''}${out && inn ? ' and ' : ''}${inn ? `${fmt(inn)} received` : ''}, most recently ${dLabel(hits[hits.length - 1].date)}.`) + GO('txns', 'See them in Activity', `data-q2="${esc(w)}"`); } }
  return P_("I'm not sure about that one yet. I can answer questions about your sales, profit, cash, spending by category or payee, upcoming bills, and what-ifs like hiring or a big purchase. I can also explain finance terms.") + QCHIPS(SUGG.b.slice(0, 6));
}
function findAcct(q, sp) {
  let pool = sp.accts; if (/loan/.test(q)) pool = pool.filter(a => a.g === 'loan'); else if (/card/.test(q)) pool = pool.filter(a => a.g === 'card');
  let best = null, bs = 0;
  for (const a of pool) { const w = a.name.toLowerCase().split(/[\s()]+/).filter(x => x.length > 3 && !['card', 'loan', 'account', 'savings', 'checking', 'high-yield'].includes(x)), sc = w.filter(x => q.includes(x)).length; if (sc > bs) { bs = sc; best = a; } }
  if (!best && /student loan/.test(q)) best = sp.accts.find(a => a.type === 'Student loan'); if (!best && /(car|auto) loan/.test(q)) best = sp.accts.find(a => a.type === 'Auto loan');
  return best;
}
const STOP = new Set(['much', 'spend', 'spent', 'what', 'when', 'have', 'with', 'from', 'that', 'this', 'last', 'month', 'months', 'year', 'does', 'about', 'money', 'paid', 'many', 'show', 'tell', 'give', 'total', 'since', 'business', 'week', 'weeks', 'cost', 'costs', 'should', 'could', 'would', 'there', 'their', 'your', 'mine', 'make', 'help', 'please', 'want', 'need', 'know', 'they', 'were', 'them', 'over', 'into', 'more', 'less', 'like', 'just', 'good', 'well']);

/* ---------- drawer ---------- */
function ensureDrawer() {
  if (drawer) return;
  scrim = document.createElement('div'); scrim.className = 'scrim';
  drawer = document.createElement('aside'); drawer.className = 'drawer'; drawer.setAttribute('aria-label', 'Ledgerline assistant');
  drawer.innerHTML = `<div class="dh"><div class="av">${I('ai')}</div><div style="flex:1;min-width:0"><b>Ledgerline Assistant</b><span>Answers from your numbers · private, on this device</span></div><button class="btn ghost" data-x aria-label="Close assistant" style="padding:0 10px">${I('x')}</button></div>
    <div class="msgs" aria-live="polite"></div><div class="dchips"></div><form class="din"><input type="text" placeholder="Ask anything about your money…" aria-label="Ask a question" autocomplete="off" enterkeyhint="send"><button aria-label="Send">${I('send')}</button></form>`;
  document.body.append(scrim, drawer);
  scrim.onclick = closeDrawer; drawer.querySelector('[data-x]').onclick = closeDrawer;
  drawer.querySelector('form').onsubmit = e => { e.preventDefault(); const i = e.target.querySelector('input'), q = i.value.trim(); if (q) { i.value = ''; ask(q); } };
  drawer.addEventListener('click', e => { const c = e.target.closest('[data-q]'); if (c) { ask(c.dataset.q); return; } const g = e.target.closest('[data-go]'); if (g) { closeDrawer(); goTo(g.dataset.go, g.dataset); } });
  document.addEventListener('keydown', e => { if (e.key === 'Escape') closeDrawer(); });
}
function openDrawer() { ensureDrawer(); const log = CHAT[S.mode === 'business' ? 'b' : 'p']; if (!log.length) log.push({ who: 'bot', html: welcome() }); paintChat(); drawer.classList.add('on'); scrim.classList.add('on'); if (window.innerWidth > 900) setTimeout(() => drawer.querySelector('input').focus({ preventScroll: true }), 300); }
function closeDrawer() { if (!drawer) return; drawer.classList.remove('on'); scrim.classList.remove('on'); }
function paintChat(typing) {
  const key = isBiz() ? 'b' : 'p', log = CHAT[key], m = drawer.querySelector('.msgs'), asked = new Set(log.filter(c => c.who === 'me').map(c => c.text));
  m.innerHTML = log.map(c => `<div class="msg ${c.who}">${c.who === 'me' ? esc(c.text) : c.html}</div>`).join('') + (typing ? '<div class="msg bot"><span class="typing"><i></i><i></i><i></i></span></div>' : '');
  m.scrollTop = m.scrollHeight; drawer.querySelector('.dchips').innerHTML = SUGG[key].filter(q => !asked.has(q)).slice(0, 6).map(q => `<button class="chip" data-q="${esc(q)}">${esc(q)}</button>`).join('');
}
function ask(q) { openDrawer(); const log = CHAT[isBiz() ? 'b' : 'p']; log.push({ who: 'me', text: q }); paintChat(true);
  setTimeout(() => { let html; try { html = answer(q); } catch (e) { console.error(e); html = P_('Sorry, I tripped over that one. Try asking it a different way.'); } log.push({ who: 'bot', html }); paintChat(); }, 450 + Math.random() * 350); }
