/* Ledgerline Invest: portfolio check, long-term plan, short-term money and trading education, lessons.
   Education, not investment advice: nothing here tells anyone to buy or sell a specific security. */
const ASSETS = {
  'US stocks (index fund)': ['#6d5dfc', 'US'], 'International stocks (index fund)': ['#18c8b0', 'Intl'], 'Single stock': ['#f59e0b', 'US'],
  'Bonds': ['#3b82f6', 'Bonds'], 'Cash / money market': ['#94a3b8', 'Cash'], 'Crypto': ['#ec4899', 'Other'], 'Other': ['#64748b', 'Other']
};
const BUCKETS = [['US', 'US stocks', '#6d5dfc'], ['Intl', 'International stocks', '#18c8b0'], ['Bonds', 'Bonds', '#3b82f6'], ['Cash', 'Cash', '#94a3b8'], ['Other', 'Crypto & other', '#ec4899']];
const PROFILES = {
  Conservative: { t: { US: 28, Intl: 12, Bonds: 50, Cash: 10, Other: 0 }, d: 'You care most about not losing money. Expect smaller swings and slower growth.' },
  Moderate: { t: { US: 42, Intl: 18, Bonds: 35, Cash: 5, Other: 0 }, d: 'A balance of growth and stability. A classic "60/40" style mix.' },
  Growth: { t: { US: 56, Intl: 24, Bonds: 20, Cash: 0, Other: 0 }, d: 'You have time and can ride out drops for higher long-run growth.' },
  Aggressive: { t: { US: 63, Intl: 27, Bonds: 10, Cash: 0, Other: 0 }, d: 'Maximum long-term growth. Big swings are part of the deal, and you won\'t sell in a crash.' }
};
const QUIZ = [
  ['h', 'When will you need most of this money?', ['Within 3 years', '3 to 7 years', '7 to 15 years', '15+ years']],
  ['d', 'If your investments fell 30% in a few months, you would…', ['Sell everything', 'Sell some', 'Hold and wait', 'Buy more while it\'s cheap']],
  ['e', 'How much investing experience do you have?', ['None', 'A little', 'Some', 'A lot']],
  ['g', 'What matters most for this money?', ['Not losing it', 'Beating inflation', 'Steady growth', 'Maximum growth']],
  ['s', 'Do you have an emergency fund and steady income?', ['No', 'Somewhat', 'Yes', 'Yes, very secure']]
];
const SIGNALS = [
  ['mkt', 'Overall market', 'Is the S&P 500 above its 200-day moving average?', ['Below', 'Not sure', 'Above'], 1],
  ['ma50', 'Price vs 50-day average', 'Is the stock above its 50-day moving average?', ['Below', 'Right at it', 'Above'], 1.2],
  ['cross', '50-day vs 200-day', 'Is the 50-day average above the 200-day? (a "golden cross")', ['Below', 'Crossing', 'Above'], 1],
  ['hh', 'Price pattern', 'Higher highs and higher lows (uptrend), or lower ones (downtrend)?', ['Lower lows', 'Sideways', 'Higher highs'], 1.2],
  ['rsi', 'RSI (14-day)', 'Over 70 is stretched; under 30 is washed out.', ['Over 70', '40–60', 'Under 30'], 0.6],
  ['vol', 'Volume', 'Is trading heavier on up days or on down days?', ['Down days', 'Similar', 'Up days'], 0.8],
  ['news', 'Latest news or earnings', 'Better or worse than expected?', ['Worse', 'Mixed / none', 'Better'], 0.8],
  ['val', 'Valuation', 'P/E compared with similar companies and its own history.', ['Expensive', 'In line', 'Cheap'], 0.5]
];
const L = (cat, t, s, b, w, re, c) => ({ cat, t, s, b, w, re, c });
const LESSONS = [
  L('Basics', 'Stocks', 'A small piece of a company.', 'A share of stock is a tiny slice of ownership in a company. When the company grows its profits over time, its shares tend to become worth more, and some companies pay part of their profits to shareholders as dividends. A single company can also fall a lot, or go to zero.', 'Owning hundreds of companies through one fund means one bad company can\'t sink you.', /what (is|are) (a )?(stock|share)s?\b/, '#6d5dfc'),
  L('Basics', 'Bonds', 'A loan you make, paid back with interest.', 'A bond is a loan to a government or company. They pay you interest and return the money at the end of the term. Bonds usually swing much less than stocks and grow more slowly. When interest rates rise, existing bond prices fall, and the reverse.', 'Bonds are the shock absorber in a portfolio. More bonds means smaller drops and slower growth.', /\bbonds?\b/, '#3b82f6'),
  L('Basics', 'Bull and bear markets', 'Up markets and down markets.', 'A <b>bull market</b> is a long stretch of rising prices; a <b>bear market</b> is a drop of 20% or more from a recent high. <b>Bullish</b> means you expect prices to rise, <b>bearish</b> that you expect them to fall. Historically, S&amp;P 500 bear markets have lasted under a year on average, while bull markets have run for several years.', 'Bear markets are normal and temporary for broad index funds. Selling during one locks in the loss.', /bull|bear/, '#13b886'),
  L('Basics', 'ETFs and index funds', 'Hundreds of companies in one purchase.', 'An index fund buys every company in an index, like the S&amp;P 500 (about 500 large US companies) or a total-market index (thousands). An ETF is a fund that trades like a stock during the day; many index funds are ETFs. Fees are often under 0.10% a year.', 'Over long periods, most professional stock pickers fail to beat a simple low-cost index fund after fees.', /index fund|\betf\b/, '#18c8b0'),
  L('Basics', 'Market cap', 'How big a company is.', 'Market capitalization is share price × number of shares: the total value the market puts on a company. Large caps (over about $10 billion) tend to be steadier; small caps can grow faster but swing more.', 'A total-market fund already holds large, mid and small companies in the right proportions.', /market cap/, '#a855f7'),
  L('Basics', 'Dividends', 'A share of the profits, paid in cash.', 'Some companies pay shareholders a portion of profits, usually every quarter. The dividend yield is the yearly dividend ÷ share price. Reinvesting dividends automatically buys more shares and speeds up compounding.', 'Turn on dividend reinvestment (DRIP) in long-term accounts.', /dividend/, '#14b8a6'),
  L('Basics', 'Volatility', 'How much prices swing.', 'Volatility measures how much and how fast prices move. Stocks are more volatile than bonds; single stocks and crypto are far more volatile than index funds. High volatility isn\'t the same as a bad investment, but it is harder to hold through.', 'The right mix is one you can stick with when it drops 20–30%.', /volatil/, '#ef4467'),
  L('Basics', 'P/E ratio', 'How expensive a stock is.', 'The price-to-earnings ratio is the share price ÷ yearly profit per share. A P/E of 25 means investors pay $25 for each $1 of yearly profit. High P/E usually means the market expects fast growth; if that growth doesn\'t come, the stock can fall hard.', 'Compare a P/E with similar companies and the company\'s own history, not with a single "good" number.', /p\/?e ratio|price.to.earnings|\bp\/e\b/, '#f97316'),
  L('Long-term', 'Compound growth', 'Your money earning money on its money.', 'Returns earn returns of their own. $200 a month for 30 years is $72,000 put in; at a 7% average yearly return it grows to roughly $244,000. Most of that growth happens in the later years, which is why starting early matters more than starting big.', 'Time is the most powerful ingredient. Even small amounts started at 20 beat larger amounts started at 35.', /compound/, '#6d5dfc'),
  L('Long-term', 'Dollar-cost averaging', 'Invest the same amount on a schedule.', 'Instead of guessing the best day to buy, you invest a fixed amount every week or month. When prices are low, your money buys more shares; when they\'re high, fewer. It takes emotion and timing out of the process.', 'Automate it on payday and you never have to decide "is now a good time?"', /dollar.cost|\bdca\b/, '#13b886'),
  L('Long-term', 'Asset allocation', 'Your mix of stocks, bonds and cash.', 'Asset allocation is how your money is split between stocks (growth), bonds (stability) and cash (safety). It explains most of how a portfolio behaves, far more than which individual funds you pick. A common starting point is "110 minus your age" in stocks.', 'Pick a mix that matches your timeline and how you\'d react to a crash, then stick with it.', /allocation/, '#3b82f6'),
  L('Long-term', 'Rebalancing', 'Resetting your mix back to target.', 'Over time, whatever grows fastest becomes a bigger share of your portfolio. Rebalancing (once a year, or when something drifts more than 5 points) brings it back to target. The easiest way: point new money at whatever is under target, so you don\'t have to sell.', 'It forces you to buy low and sell high automatically.', /rebalanc/, '#14b8a6'),
  L('Long-term', 'Fees and expense ratios', 'Small percentages, big dollars.', 'Funds charge a yearly fee called the expense ratio. On $10,000 growing 7% for 30 years, a 0.05% fee leaves about $75,000; a 1% fee leaves about $57,000. That\'s roughly $18,000 lost to a fee that sounded tiny.', 'Look for broad index funds with expense ratios under 0.10%.', /expense ratio|\bfees?\b.*fund/, '#ef4467'),
  L('Long-term', 'Target-date funds', 'A whole portfolio in one fund.', 'A target-date fund (like "2065 Fund") holds a full mix of stocks and bonds and automatically gets more conservative as the year approaches. Pick the year near when you\'ll retire and you\'re done.', 'The simplest good option for a 401(k) or IRA if you don\'t want to manage anything.', /target.date/, '#a855f7'),
  L('Long-term', 'Time in the market', 'Crashes happen. Staying in matters.', 'The S&amp;P 500 fell about 37% in 2008, about 34% in a few weeks in early 2020, and about 18% in 2022. Each time, investors who stayed in a broad index fund eventually recovered and went on to new highs; the 2020 drop recovered within about five months. Those who sold often missed the rebound.', 'Have a plan before the next drop: keep investing, don\'t sell broad index funds in a panic.', /crash|time in the market|timing the market/, '#13b886'),
  L('Short-term & trading', 'Bullish and bearish signals', 'Reading the trend.', 'Traders call a stock bullish when its trend is up: higher highs and higher lows, price above key moving averages, strong volume on up days. Bearish is the opposite. Signals describe what price <i>has been</i> doing; they don\'t guarantee what it will do next.', 'Use signals to choose when to be careful, not to feel certain.', /bullish|bearish|signal|trend/, '#13b886'),
  L('Short-term & trading', 'Moving averages', 'The trend, smoothed out.', 'A 50-day moving average is the average closing price over the last 50 trading days. Price above it suggests an uptrend. When the 50-day crosses above the 200-day it\'s called a <b>golden cross</b> (bullish); crossing below is a <b>death cross</b> (bearish). They lag, because they\'re built from past prices.', 'Good for seeing the trend at a glance; poor at calling exact turning points.', /moving average|golden cross|death cross|\b(50|200).day/, '#6d5dfc'),
  L('Short-term & trading', 'Support and resistance', 'Price levels that keep mattering.', 'Support is a price where buyers have repeatedly stepped in and stopped a fall; resistance is where sellers have repeatedly capped a rise. When a level finally breaks, it often flips: old resistance becomes new support.', 'Traders often place stop-losses just beyond these levels.', /support|resistance/, '#3b82f6'),
  L('Short-term & trading', 'RSI', 'Is the move stretched?', 'The Relative Strength Index runs from 0 to 100 and measures how strong recent gains are versus losses, usually over 14 days. Above 70 is called overbought; below 30, oversold. In a strong trend RSI can stay above 70 for a long time, so it\'s a caution flag, not a sell signal.', 'Treat extremes as "don\'t chase," not "it must reverse."', /\brsi\b|overbought|oversold/, '#f59e0b'),
  L('Short-term & trading', 'Volume', 'How many shares changed hands.', 'Volume shows conviction. A breakout on heavy volume is more meaningful than one on light volume. Heavy selling volume on down days can signal big holders getting out.', 'Moves without volume behind them fail more often.', /volume/, '#14b8a6'),
  L('Short-term & trading', 'Earnings and catalysts', 'News that moves prices fast.', 'Companies report earnings every quarter. Stocks can jump or drop 10% or more overnight on the results, gapping right past your stop-loss. Product launches, lawsuits and interest-rate decisions are catalysts too.', 'Know the next earnings date before you buy for a short-term trade.', /earnings|catalyst/, '#ec4899'),
  L('Short-term & trading', 'Stop-loss orders', 'Your exit, decided in advance.', 'A stop-loss automatically sells if the price falls to a level you choose, capping your loss. Set it where your reason for the trade would be proven wrong (for example, just under support), not at a random percentage. Overnight gaps can skip past a stop, so losses can be bigger than planned.', 'Decide your exit before you enter. In the moment, emotions take over.', /stop.?loss/, '#ef4467'),
  L('Short-term & trading', 'Risk/reward and position sizing', 'The math that keeps traders alive.', 'Risk/reward compares what you could lose (entry to stop) with what you could gain (entry to target). At 2:1 you only need to be right about 33% of the time to break even. Position sizing means buying only enough shares that hitting your stop loses a small, fixed share of your account, commonly 1%.', 'Size, not being right, decides whether a trader survives. Use the trade planner on this page.', /risk.?reward|position siz|how many shares|1% rule/, '#6d5dfc'),
  L('Short-term & trading', 'Market vs limit orders', 'How your order gets filled.', 'A market order buys or sells right away at the best available price, which can be worse than you expect in a fast market. A limit order only fills at your price or better, but might not fill at all.', 'Use limit orders for anything thinly traded or volatile.', /limit order|market order/, '#a855f7'),
  L('Short-term & trading', 'Short selling', 'Betting a stock will fall.', 'Shorting means borrowing shares, selling them, and hoping to buy them back cheaper. If the stock rises instead, your loss has no ceiling, and you pay interest to borrow the shares. A "short squeeze" can send prices up violently.', 'Most individual investors should not short stocks.', /short sell|shorting|\bshort squeeze/, '#ef4467'),
  L('Short-term & trading', 'Options', 'Contracts with leverage, and expiration dates.', 'An option gives the right to buy (call) or sell (put) a stock at a set price before a date. Small price moves can create large percentage gains, but options lose value as time passes and often expire worthless. Selling options can carry very large risk.', 'Learn them on paper before using real money, and never with money you need.', /\boptions?\b|\bcalls?\b|\bputs?\b/, '#f97316'),
  L('Taxes & accounts', 'Capital gains tax', 'Hold over a year to pay less.', 'Profit from selling an investment held one year or less is a short-term gain, taxed at your regular income-tax rate. Held more than a year, it\'s a long-term gain with lower rates (0%, 15% or 20% at the federal level, depending on income). Gains inside a Roth IRA or 401(k) aren\'t taxed this way.', 'Short-term trading in a regular account can lose a big slice of profits to taxes.', /capital gain|tax/, '#13b886'),
  L('Taxes & accounts', 'Retirement accounts', '401(k), Roth IRA and HSA.', 'A 401(k) comes through your job; contributions lower your taxes today, and many employers match part of what you put in. A Roth IRA is funded with after-tax money and grows tax-free. An HSA (with a high-deductible health plan) is tax-free going in, growing and coming out for medical costs. Each has yearly contribution limits.', 'Usual order: get the full 401(k) match, then a Roth IRA, then more 401(k) or a regular account.', /401|roth|ira\b|hsa/, '#6d5dfc'),
  L('Taxes & accounts', 'Wash sale rule', 'Why you can\'t sell and instantly rebuy.', 'If you sell at a loss and buy the same or a "substantially identical" investment within 30 days before or after, the IRS disallows the loss for that tax year. The loss gets added to the cost of the new shares instead.', 'Matters if you sell losers for tax purposes. Wait 31 days or buy something different.', /wash sale/, '#64748b'),
  L('Risk', 'Emergency fund first', 'Cash before investing.', 'Keep 3 to 6 months of spending in a high-yield savings account before investing beyond any employer match. Otherwise a surprise bill could force you to sell investments at a bad time or run up a credit card.', 'It\'s what lets you hold steady when markets fall.', /emergency/, '#13b886'),
  L('Risk', 'Where to park short-term money', 'For money you need within about 2 years.', 'High-yield savings accounts (FDIC insured, withdraw any time), Treasury bills (4 to 52 weeks, backed by the US government, interest is free of state tax), CDs (fixed rate, penalty to withdraw early) and money market funds (very low risk). Stocks can easily be down 20% exactly when you need the money.', 'Money for rent, tuition, a car or a move belongs here, not in stocks.', /t.?bills?|treasur|\bcds?\b|money market|high.yield|park/, '#3b82f6'),
  L('Risk', 'Crypto', 'High risk, high volatility.', 'Bitcoin and other crypto assets have risen enormously and have also fallen 70% or more several times. They don\'t produce earnings or interest, so their price depends on what the next buyer will pay. Many planners suggest keeping crypto to 5% or less of what you invest.', 'Only invest what you could watch drop by half without selling.', /crypto|bitcoin|\bbtc\b|ethereum/, '#ec4899'),
  L('Risk', 'The reality of day trading', 'Most people lose.', 'Research on day traders is sobering. A study of Brazilian day traders found that about 97% of those who kept at it for more than 300 days lost money. Costs, taxes and competing against professionals with better data add up.', 'If you trade, use a small "learning" amount you can afford to lose, and keep the rest in long-term index funds.', /day trad/, '#ef4467'),
  L('Risk', 'Pattern day trader rule', 'The $25,000 rule.', 'Under FINRA\'s pattern day trader rule, making four or more day trades within five business days in a margin account requires at least $25,000 in the account, or the broker restricts trading. The rule has been under review, so check your broker\'s current policy.', 'Small accounts that trade often get flagged quickly.', /pattern day|\bpdt\b/, '#64748b'),
  L('Risk', 'Margin', 'Investing with borrowed money.', 'Margin is a loan from your broker to buy more than you could with your own cash. It magnifies gains and losses, you pay interest, and if prices fall far enough the broker can sell your holdings without asking (a margin call).', 'Avoid margin until you have years of experience.', /margin/, '#ef4467')
];

/* deeper notes for people who already know the basics */
const PRO = {
  'Bonds': 'Price sensitivity to rates ≈ duration. A fund with a 6-year duration falls about 6% if rates rise 1 point. Short-duration and T-bill funds barely move; long Treasuries can swing like stocks (−30%+ in 2022).',
  'Bull and bear markets': 'Since 1928 the S&amp;P 500 has had roughly two dozen bear markets. Corrections (−10%) happen about once every year or two on average. Drawdown depth and recovery time vary widely: 2020 took months, 2000–02 took about 7 years in nominal terms.',
  'ETFs and index funds': 'Cap-weighted index funds hold companies in proportion to market value, so turnover and costs stay low. Check expense ratio, tracking difference vs the index and bid/ask spread. ETFs are usually more tax-efficient than mutual funds in taxable accounts because of in-kind redemptions.',
  'P/E ratio': 'Trailing P/E uses the last 12 months of earnings; forward P/E uses analyst estimates. PEG = P/E ÷ expected growth rate. Cyclical companies often look cheapest (low P/E) at their earnings peak, right before profits fall.',
  'Volatility': 'Usually measured as annualized standard deviation of returns. Broad US stocks run about 15–20% a year; single stocks often 30–60%; Bitcoin has frequently exceeded 60%. The VIX measures expected 30-day S&amp;P 500 volatility implied by options prices.',
  'Compound growth': 'FV = PV(1+r)ⁿ + PMT × ((1+r)ⁿ − 1) ÷ r, using monthly r and n here. Rule of 72: money doubles in about 72 ÷ rate years (≈10 years at 7%). Sequence of returns matters once you start withdrawing.',
  'Dollar-cost averaging': 'Lump-sum investing has historically beaten DCA about two-thirds of the time (markets rise more often than they fall), but DCA reduces regret and timing risk. For a paycheck, you\'re DCA-ing by default.',
  'Asset allocation': 'Brinson-style studies found allocation explains the large majority of the variation in a portfolio\'s returns over time. Bonds and stocks have had low or negative correlation for long stretches, but not always (both fell in 2022).',
  'Rebalancing': 'Calendar (yearly) and threshold (±5 points absolute, or ±25% relative) methods both work. Rebalance inside tax-advantaged accounts or with new contributions to avoid realizing gains.',
  'Time in the market': 'Missing the 10 best days over a 20-year span has historically cut returns roughly in half, and many of the best days come within weeks of the worst ones, which is why selling after a drop is so costly.',
  'Bullish and bearish signals': 'Trend-following (time-series momentum) has academic support across asset classes over 3–12 month horizons, but it suffers whipsaws in choppy markets. Combine trend, breadth and volume; a single indicator is noise.',
  'Moving averages': 'SMA weights every day equally; EMA weights recent days more and reacts faster. The 200-day SMA is widely watched, which makes it partly self-fulfilling. Crossovers lag and generate many false signals in sideways markets.',
  'RSI': 'RSI = 100 − 100 ÷ (1 + average gain ÷ average loss), over 14 periods using Wilder smoothing. Bullish divergence: price makes a lower low while RSI makes a higher low. In uptrends, RSI tends to range 40–90; in downtrends, 10–60.',
  'Support and resistance': 'Levels are zones, not exact prices. They matter more on higher timeframes, with more touches and with heavy volume at the level. Round numbers and prior gaps often act as levels.',
  'Risk/reward and position sizing': 'Shares = (account × risk%) ÷ |entry − stop|. Expectancy = win% × avg win − loss% × avg loss. The Kelly criterion gives a theoretical optimal fraction, but most traders use a quarter-Kelly or less because estimates of edge are noisy.',
  'Stop-loss orders': 'A stop becomes a market order when triggered, so gaps can fill far below it; a stop-limit avoids that but may not fill at all. ATR-based stops (e.g. 2× the 14-day average true range) adapt to each stock\'s volatility.',
  'Options': 'Value = intrinsic + time value. Greeks: delta (price sensitivity), theta (daily time decay), vega (sensitivity to implied volatility), gamma (how fast delta changes). Implied volatility often collapses after earnings ("IV crush"), hurting option buyers even when they get the direction right.',
  'Short selling': 'Costs include the borrow fee (can exceed 50%/yr on hard-to-borrow names) and any dividends paid while short. Short interest and days-to-cover show how crowded a short is.',
  'Capital gains tax': 'High earners may owe the 3.8% net investment income tax on top. Tax-loss harvesting offsets gains, plus up to $3,000 of ordinary income per year, with the rest carried forward. Specific-lot identification lets you choose which shares you sell.',
  'Fees and expense ratios': 'Fee drag compounds: ending value scales by roughly (1 − fee)ⁿ. Also watch fund turnover (hidden trading costs), advisory fees (often ~1%) and bid/ask spreads on thinly traded ETFs.',
  'Margin': 'Reg T requires 50% initial margin; brokers require roughly 25–30% maintenance or more. At 2× leverage a 50% drop wipes out the equity entirely, before interest.',
  'Crypto': 'Correlation with tech stocks has risen in risk-off periods, so it diversifies less than it once seemed to. Custody matters: exchange failures (e.g. FTX in 2022) have wiped out customer balances.'
};

/* ---------------- analysis ---------------- */
function portfolio(sp) {
  const H = sp.inv.hold, A = acctTotals(sp), val = h => (+h.shares || 0) * (+h.price || 0), cost = h => (+h.shares || 0) * (+h.cost || 0);
  const total = H.length ? sum(H.map(val)) : A.invest, basis = sum(H.map(cost)), by = {}, byCls = {};
  for (const h of H) { const b = (ASSETS[h.cls] || ASSETS.Other)[1]; by[b] = (by[b] || 0) + val(h); byCls[h.cls] = (byCls[h.cls] || 0) + val(h); }
  const share = b => total ? (by[b] || 0) / total : 0, warn = [];
  for (const h of H) { const s = total ? val(h) / total : 0; if (h.cls === 'Single stock' && s > 0.1) warn.push(['w', `<b>${esc(h.sym)}</b> is ${pct(s)} of your portfolio. Many planners keep any single stock under 5–10%, because one company can fall 50% or more.`]); }
  if ((byCls['Crypto'] || 0) / (total || 1) > 0.1) warn.push(['w', `Crypto is ${pct(byCls['Crypto'] / total)} of your portfolio. It can drop 70% or more; 5% or less is a common guideline.`]);
  if (H.length && share('Intl') === 0) warn.push(['w', 'No international stocks. Companies outside the US are about a third of the world\'s stock market; owning some spreads your risk.']);
  if (H.length && share('Cash') > 0.2) warn.push(['w', `${pct(share('Cash'))} is sitting in cash. Fine for short-term money, but over decades cash tends to lose to inflation.`]);
  if (H.length && !warn.length) warn.push(['g', 'Nicely diversified: no single holding or risky slice is too big.']);
  const single = (byCls['Single stock'] || 0) / (total || 1), spec = (byCls['Crypto'] || 0) / (total || 1);
  const div = H.length ? Math.round(100 - 120 * Math.max(0, single - 0.1) - 150 * Math.max(0, spec - 0.05) - (share('Intl') === 0 ? 15 : 0) - Math.max(0, H.length < 2 ? 20 : 0)) : null;
  return { H, A, total, basis, gain: H.length && basis ? total - basis : null, by, byCls, share, warn, div: div == null ? null : Math.max(0, Math.min(100, div)) };
}
function profileOf(q) {
  const ks = QUIZ.map(x => x[0]); if (!ks.every(k => q[k])) return null;
  const s = sum(ks.map(k => +q[k])), name = s <= 9 ? 'Conservative' : s <= 13 ? 'Moderate' : s <= 17 ? 'Growth' : 'Aggressive';
  return { name, s, short: +q.h === 1, ...PROFILES[name] };
}
function investSteps(X) {
  const { sp, A } = X, cash = A.cash, spend = X.spend;
  return [
    ['Starter emergency fund ($1,000)', 'Keeps small surprises off your credit card.', cash >= 1000],
    ['Get your full employer 401(k) match', "If your job matches, it's an instant 50–100% return. Ask HR if you're not sure.", sp.accts.some(a => a.type === '401(k)' && +a.contrib > 0)],
    ['Pay off high-interest debt', 'Credit cards and anything above about 8%. A guaranteed return, with no risk.', !X.highDebt.length],
    ['Emergency fund of 3–6 months', spend ? `For you that's ${fmt(3 * spend)} to ${fmt(6 * spend)}.` : 'Three to six months of spending.', spend ? cash >= 3 * spend : false],
    ['Fund a Roth IRA', 'Tax-free growth for retirement. Low-cost index funds are the usual pick.', sp.accts.some(a => a.type === 'Roth IRA' && +a.contrib > 0)],
    ['Invest more for the long term', 'Raise your 401(k), open a brokerage account, or save for a home.', false]];
}
function signalRead(sig) {
  const ans = SIGNALS.filter(s => sig[s[0]] != null); if (!ans.length) return null;
  const sc = sum(ans.map(s => +sig[s[0]] * s[4])) / sum(SIGNALS.map(s => s[4]));
  const label = sc <= -0.45 ? 'Bearish' : sc <= -0.15 ? 'Leaning bearish' : sc < 0.15 ? 'Mixed / neutral' : sc < 0.45 ? 'Leaning bullish' : 'Bullish';
  return { sc, label, cls: sc >= 0.15 ? 'g' : sc <= -0.15 ? 'r' : 'w', pro: ans.filter(s => +sig[s[0]] > 0), con: ans.filter(s => +sig[s[0]] < 0), n: ans.length };
}
function tradeCalc(tp, acctDefault) {
  const acct = +tp.acct || acctDefault || 1000, e = +tp.entry, st = +tp.stop, tg = +tp.target, long = tp.dir !== 'short';
  if (!e || !st) return { acct, ok: false };
  const rps = long ? e - st : st - e, rew = tg ? (long ? tg - e : e - tg) : null;
  if (rps <= 0) return { acct, ok: false, err: long ? 'For a bullish (long) trade, the stop must be below your entry price.' : 'For a bearish (short) trade, the stop must be above your entry price.' };
  if (rew != null && rew <= 0) return { acct, ok: false, err: long ? 'Your target should be above your entry.' : 'Your target should be below your entry.' };
  let sh = Math.floor(acct * tp.risk / 100 / rps), capped = false; if (sh * e > acct) { sh = Math.floor(acct / e); capped = true; }
  const rr = rew != null ? rew / rps : null;
  return { acct, ok: true, rps, rew, sh, cost: sh * e, loss: sh * rps, gain: rew != null ? sh * rew : null, rr, be: rr ? 1 / (1 + rr) : null, pctAcct: sh * e / acct, capped, long };
}

/* ---------------- view ---------------- */
function viewInvest(X) {
  const sp = S.p, iv = sp.inv, P = portfolio(sp), prof = profileOf(iv.quiz), tab = iv.tab;
  const stack = P.total && P.H.length ? BUCKETS.filter(b => P.by[b[0]]).map(b => `<i style="width:${(100 * P.share(b[0])).toFixed(2)}%;background:${b[2]}" title="${b[1]} ${pct(P.share(b[0]))}"></i>`).join('') : '';
  const yrs = 30, f30 = fv(P.total, X.A.invContrib, 7, yrs);
  const hero = `<div class="card ihero"><div class="row" style="justify-content:space-between;align-items:flex-start"><div><div class="lbl">Your investments${isSample(sp) ? ' · sample prices' : ''}</div><div class="big num">${fmt(P.total)}</div>
      ${P.gain != null ? `<span class="pill ${P.gain >= 0 ? 'g' : 'r'}" style="${P.gain >= 0 ? 'background:rgba(47,214,156,.2);color:#7cf0c6' : 'background:rgba(255,107,136,.2);color:#ffb0c0'}">${P.gain >= 0 ? '▲' : '▼'} ${fmt(Math.abs(P.gain))} (${pct(Math.abs(P.gain) / (P.basis || 1), 1)}) all time</span>` : ''}</div>
      <div class="row" style="gap:26px"><div class="stat"><b>${fmt(X.A.invContrib)}/mo</b><span>you add</span></div><div class="stat"><b>${fmt(f30, { short: 1 })}</b><span>in 30 yrs at 7%</span></div><div class="stat"><b>${prof ? prof.name : '—'}</b><span>risk profile</span></div></div></div>
    ${stack ? `<div class="stack" style="margin-top:22px">${stack}</div><div class="legend" style="color:rgba(255,255,255,.7)">${BUCKETS.filter(b => P.by[b[0]]).map(b => `<span><i style="background:${b[2]}"></i>${b[1]} ${pct(P.share(b[0]))}</span>`).join('')}</div>` : ''}
    <div class="chips" style="justify-content:flex-start">${['Should I invest or pay off debt?', 'What does bullish mean?', 'How should I invest for a few months?'].map(chipQ).join('')}</div></div>`;
  let body = '';
  if (tab === 'overview') {
    const steps = investSteps(X), now = steps.findIndex(s => !s[2]);
    body = `<div class="grid g21 mt top"><div class="card"><div class="hd"><h2>Your holdings</h2><button class="btn ghost" data-act="addhold">${I('plus')}Add</button></div>
        ${P.H.length ? P.H.slice().sort((a, b) => b.shares * b.price - a.shares * a.price).map(h => { const v = h.shares * h.price, g = h.cost ? v - h.shares * h.cost : null, col = (ASSETS[h.cls] || ASSETS.Other)[0];
          return `<div class="hold"><span class="tk" style="background:${col}">${esc(String(h.sym || '?').slice(0, 4).toUpperCase())}</span><div style="min-width:0"><b style="font-size:14px;display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${esc(h.name || h.sym)}</b><span class="tiny sub">${esc(h.cls)} · ${+h.shares} × ${fmt2(+h.price)}</span></div><div class="gl" style="text-align:right">${g == null ? '' : `<b class="small ${g >= 0 ? 'up' : 'dn'}">${g >= 0 ? '+' : '−'}${pct(Math.abs(g) / (h.shares * h.cost || 1), 1)}</b>`}</div><button class="btn ghost" data-ehold="${h.id}" style="padding:0 8px;min-height:34px;justify-content:flex-end"><b class="num">${fmt(v)}</b></button></div>`; }).join('')
          : `<div class="empty" style="padding:20px"><p class="small">Add what you own (funds, stocks, crypto) to see your mix and get a diversification check.</p><button class="btn p" data-act="addhold">${I('plus')}Add a holding</button></div>`}
        <p class="tiny mute" style="margin:10px 0 0">You enter prices yourself for now. Live prices are planned.</p></div>
      <div class="card"><div class="hd"><h2>Portfolio check</h2>${P.div != null ? `<span class="pill ${P.div >= 80 ? 'g' : P.div >= 60 ? 'w' : 'r'}">Diversification ${P.div}/100</span>` : ''}</div>${P.H.length ? insList(P.warn) : '<p class="sub small">Add holdings to get a check.</p>'}
        ${prof && P.H.length ? `<p class="small sub" style="margin:12px 0 0">Compared with your <b>${prof.name}</b> target, see the Long-term tab for exactly what to add.</p>` : ''}</div></div>
      <div class="card mt"><div class="hd"><h2>What to do with your next dollar</h2><span class="pill ai">${I('ai')}You're on step ${now + 1} of 6</span></div>${steps.map((s, i) => `<div class="step ${s[2] ? 'done' : i === now ? 'now' : ''}"><span class="ck">${s[2] ? I('check') : ''}</span><div><b>${s[0]}</b><p>${s[1]}</p></div></div>`).join('')}</div>`;
  } else if (tab === 'long') {
    const g = sp.grow, pts = [], put = []; for (let y = 0; y <= g.yrs; y++) { pts.push([y, fv(P.total, +g.mo, +g.r, y)]); put.push([y, P.total + g.mo * 12 * y]); }
    const fin = pts[pts.length - 1][1], inP = put[put.length - 1][1];
    let profCard;
    if (!prof) { const qi = QUIZ.findIndex(x => !iv.quiz[x[0]]);
      profCard = `<div class="card"><div class="hd"><h2>Find your investing style</h2><span class="pill ai">Question ${qi + 1} of ${QUIZ.length}</span></div><p class="sub small" style="margin:0">Five quick questions. Your answers set a target mix of stocks, bonds and cash.</p>
        <h3 style="margin:18px 0 0;font-size:17px;letter-spacing:-.02em">${QUIZ[qi][1]}</h3><div class="qz">${QUIZ[qi][2].map((o, i) => `<button data-quiz="${QUIZ[qi][0]}" data-v="${i + 1}">${esc(o)}</button>`).join('')}</div>
        <div class="stack" style="height:6px">${QUIZ.map((x, i) => `<i style="flex:1;background:${i < qi ? 'var(--brand)' : 'var(--line2)'}"></i>`).join('')}</div></div>`; }
    else { const rows = BUCKETS.map(([k, n, c]) => { const cur = P.H.length ? 100 * P.share(k) : null, t = prof.t[k], diff = cur == null ? null : t - cur;
        return `<tr><td><i style="display:inline-block;width:9px;height:9px;border-radius:3px;background:${c};margin-right:8px"></i>${n}</td><td class="n"><b>${t}%</b></td><td class="n">${cur == null ? '—' : cur.toFixed(0) + '%'}</td><td class="n">${diff == null ? '—' : Math.abs(diff) < 5 ? '<span class="sub">On target</span>' : diff > 0 ? `<span class="up">Add ~${fmt(diff / 100 * P.total)}</span>` : `<span class="wn">Over by ${fmt(-diff / 100 * P.total)}</span>`}</td></tr>`; }).join('');
      profCard = `<div class="card"><div class="hd"><h2>Your style: ${prof.name}</h2><button class="btn ghost" data-act="retake">Retake</button></div><p class="small" style="margin:0 0 6px">${prof.d}</p>
        ${prof.short ? `<div class="verdict w" style="margin:10px 0"><div><div class="big" style="font-size:16px">You need this money within 3 years</div><p class="small" style="margin:4px 0 0">Money you'll need that soon usually shouldn't be in stocks at all. See the Short-term tab for safer places to keep it.</p></div></div>` : ''}
        <div style="margin:14px 0">${donut(BUCKETS.filter(b => prof.t[b[0]]).map(b => [b[1], prof.t[b[0]], b[2]]), 'Target')}</div>
        <div class="scroll"><table><tr><th>Asset</th><th class="n">Target</th><th class="n">You</th><th class="n">Next move</th></tr>${rows}</table></div>
        <p class="tiny mute" style="margin:10px 0 0">Tip: fix gaps by pointing new contributions at what's under target, rather than selling (selling can trigger taxes).</p></div>`; }
    body = `<div class="grid g2 mt top">${profCard}
      <div class="card"><h2>Build it simply</h2><p class="small sub" style="margin:6px 0 12px">Most long-term investors need only two or three low-cost index funds, or a single target-date fund.</p>
        <div class="slist">${[['US total stock market index fund', 'Thousands of US companies in one fund. Examples: VTI, FSKAX, SWTSX.', '#6d5dfc'], ['International stock index fund', 'Companies outside the US. Examples: VXUS, FTIHX.', '#18c8b0'], ['US bond index fund', 'Stability when stocks fall. Examples: BND, FXNAX.', '#3b82f6'], ['Or: one target-date fund', 'Pick the year you\'ll retire (e.g. 2065). It holds the whole mix and adjusts itself.', '#a855f7']].map(([t, d, c]) => `<div class="it" style="align-items:flex-start"><span style="width:10px;height:10px;border-radius:3px;background:${c};margin-top:6px;flex:none"></span><div><b style="font-size:14.5px">${t}</b><div class="small sub">${d}</div></div></div>`).join('')}</div>
        <p class="tiny mute" style="margin:10px 0 0">Funds named only as common examples of each type, not recommendations. Look for expense ratios under 0.10%.</p></div></div>
      <div class="grid g21 mt"><div class="card"><div class="hd"><h2>Where steady investing could take you</h2><span class="sub small">${fmt(P.total)} today</span></div>${lineChart({ series: [{ pts: put, col: 'var(--mute)', dash: true }, { pts, col: '#7c5cff', area: true, end: true }], xl: pts.filter(p => p[0] % (g.yrs > 20 ? 10 : 5) === 0).map(p => [p[0], p[0] ? p[0] + 'y' : 'now']), label: 'Investment growth' })}
          <div class="legend"><span><i style="background:#7c5cff"></i>Projected value</span><span><i style="background:var(--mute)"></i>What you put in</span></div></div>
        <div class="card"><h2>Try it</h2>
          <div class="slider"><span class="small">Each month</span><input type="range" min="0" max="2000" step="25" value="${g.mo}" data-grow="mo" aria-label="Monthly investment"><b class="num small">${fmt(+g.mo)}</b></div>
          <div class="slider"><span class="small">Years</span><input type="range" min="5" max="45" step="1" value="${g.yrs}" data-grow="yrs" aria-label="Years"><b class="num small">${g.yrs}</b></div>
          <div style="margin:8px 0">${seg('data-growr', g.r, [[5, '5% careful'], [7, '7% typical'], [9, '9% hopeful']])}</div>
          <div class="tout"><div><span>In ${g.yrs} years</span><b class="num">${fmt(fin, { short: 1 })}</b></div><div><span>From growth</span><b class="num up">${fmt(fin - inP, { short: 1 })}</b></div></div>
          <p class="tiny mute" style="margin:10px 0 0">The US stock market has averaged roughly 10% a year over the long run before inflation (about 7% after), with big swings along the way. Not a promise.</p></div></div>
      <div class="card mt"><div class="hd"><h2>When it drops (and it will)</h2><span class="pill">${I('shield')}Stay the course</span></div>
        <div class="grid g3">${[['2008', '−37%', 'Global financial crisis. Broad index investors who held on were back to new highs within about 4 to 5 years.'], ['2020', '−34%', 'COVID crash in about a month. Recovered to its old high within about five months.'], ['2022', '−18%', 'Inflation and rising rates. Recovered and went on to new highs in 2024.']].map(([y, d, t]) => `<div><div class="row" style="gap:8px"><b style="font:800 26px 'Plus Jakarta Sans';letter-spacing:-.03em" class="dn">${d}</b><span class="pill">${y}</span></div><p class="small sub" style="margin:6px 0 0">${t}</p></div>`).join('')}</div>
        <p class="small" style="margin:16px 0 0"><b>The plan:</b> keep investing on schedule, don't sell broad index funds in a panic, and rebalance once a year. Drops are when steady investing buys the most shares.</p></div>`;
  } else if (tab === 'short') {
    const tp = iv.tp, T = tradeCalc(tp, Math.round(P.total) || 1000), R = signalRead(iv.sig);
    body = `<div class="grid g2 mt top"><div class="card"><div class="hd"><h2>Money you'll need soon</h2><span class="pill">${I('clock')}Under ~2 years</span></div>
        <p class="small sub" style="margin:0 0 10px">For a car, a move, tuition or rent, the goal is to <b>not lose it</b>. Stocks can be down 20% exactly when you need the money.</p>
        <div class="scroll"><table><tr><th>Option</th><th>Access</th><th>Risk</th></tr>${[['High-yield savings', 'Any time', 'FDIC insured'], ['Treasury bills', '4–52 weeks', 'US government backed; no state tax'], ['CDs', 'Fixed term', 'FDIC insured; early-withdrawal penalty'], ['Money market fund', '1–2 days', 'Very low; not FDIC']].map(r => `<tr><td><b>${r[0]}</b></td><td>${r[1]}</td><td style="white-space:normal" class="small sub">${r[2]}</td></tr>`).join('')}</table></div>
        <p class="small" style="margin:12px 0 0">${X.spend ? `You have ${fmt(X.A.cash)} in cash. Your 3-month cushion would be ${fmt(3 * X.spend)}.` : ''} Rates change often; compare current yields at your bank, TreasuryDirect or your broker.</p></div>
      <div class="card" style="background:linear-gradient(150deg,var(--warn-soft),transparent 70%),var(--surface)"><div class="hd"><h2>Trading for a few months: the honest version</h2></div>
        <ul class="ins">${[['w', 'Nobody can reliably predict where a stock goes in the next few months, including professionals with far better data.'], ['w', 'About 97% of Brazilian day traders who kept at it for over 300 days lost money (Chague, De-Losso & Giovannetti study).'], ['w', 'Short-term gains are taxed at your regular income rate. Hold over a year and the rate drops.'], ['g', 'If you trade: use a small learning amount (5–10% of what you invest at most), plan every trade before you enter, and risk about 1% of your account per trade.']].map(([c, t]) => `<li class="${c}"><span class="ic">${I(c === 'g' ? 'check' : 'alert')}</span><span>${t}</span></li>`).join('')}</ul></div></div>
      <div class="grid g2 mt top"><div class="card"><div class="hd"><h2>Bullish or bearish?</h2><span class="pill ai">${I('ai')}Signal check</span></div>
        <p class="small sub" style="margin:0 0 4px">Look at a chart (your broker app, TradingView or Yahoo Finance) and answer what you see. Ledgerline reads the signals together.</p>
        <input type="text" id="sig_sym" value="${esc(iv.sym)}" placeholder="Ticker (optional), e.g. AAPL" style="margin:8px 0 4px;width:100%" aria-label="Ticker">
        ${SIGNALS.map(([k, t, d, o]) => `<div class="sig"><div><b>${t}</b><span>${d}</span></div><div class="seg">${o.map((x, i) => `<button data-sig="${k}" data-v="${i - 1}" class="${iv.sig[k] != null && +iv.sig[k] === i - 1 ? 'on' : ''}">${x}</button>`).join('')}</div></div>`).join('')}
        ${R ? `<div class="meter"><i style="left:${((R.sc + 1) / 2 * 100).toFixed(1)}%"></i></div><div class="row tiny sub" style="justify-content:space-between"><span>Bearish</span><span>Neutral</span><span>Bullish</span></div>
          <div class="verdict ${R.cls}"><div><div class="big">${esc(iv.sym ? iv.sym.toUpperCase() + ': ' : '')}${R.label}</div>
          <p class="small" style="margin:6px 0 0">${R.pro.length ? `<b>Supporting the bulls:</b> ${R.pro.map(s => s[1]).join(', ')}. ` : ''}${R.con.length ? `<b>Supporting the bears:</b> ${R.con.map(s => s[1]).join(', ')}. ` : ''}${R.n < SIGNALS.length ? `${SIGNALS.length - R.n} signals not answered yet. ` : ''}</p>
          <p class="small" style="margin:8px 0 0">${R.sc >= 0.15 ? 'The trend evidence leans up. If you act on it, plan your exit first: a stop below recent support, and a position size from the planner.' : R.sc <= -0.15 ? 'The trend evidence leans down. Buying into a downtrend ("catching a falling knife") is one of the most common beginner losses. Waiting for the trend to turn is a valid choice.' : 'The signals disagree. Mixed pictures are where the most money gets lost to guessing; sitting out is a position too.'}</p>
          <p class="tiny" style="margin:8px 0 0;opacity:.8">Signals describe what price has done, not what it will do. Strong setups still fail often, which is why position size and a stop-loss matter more than being right.</p></div></div>
          <button class="btn ghost" data-act="sigreset" style="margin-top:8px">Clear answers</button>` : ''}</div>
      <div class="card"><div class="hd"><h2>Trade planner</h2><span class="pill">${I('target')}Position size</span></div>
        <p class="small sub" style="margin:0 0 12px">Decide your exit before you enter. This sizes the trade so being wrong costs a small, fixed amount.</p>
        ${seg('data-tpdir', tp.dir, [['long', 'Bullish (buy)'], ['short', 'Bearish (short)']])}
        <div class="form" style="margin-top:12px"><label class="field">Account size<input type="number" data-tp="acct" value="${tp.acct == null ? '' : tp.acct}" placeholder="${Math.round(P.total) || 1000}" inputmode="decimal"></label>
          <label class="field">Risk per trade: ${tp.risk}%<input type="range" data-tp="risk" min="0.5" max="5" step="0.5" value="${tp.risk}"></label>
          <label class="field">Entry price<input type="number" data-tp="entry" value="${tp.entry == null ? '' : tp.entry}" placeholder="100.00" step="0.01" inputmode="decimal"></label>
          <label class="field">Stop-loss price<input type="number" data-tp="stop" value="${tp.stop == null ? '' : tp.stop}" placeholder="${tp.dir === 'short' ? '106.00' : '94.00'}" step="0.01" inputmode="decimal"></label>
          <label class="field full">Target price<input type="number" data-tp="target" value="${tp.target == null ? '' : tp.target}" placeholder="${tp.dir === 'short' ? '88.00' : '112.00'}" step="0.01" inputmode="decimal"></label></div>
        ${T.err ? `<div class="verdict r"><div><p class="small" style="margin:0">${T.err}</p></div></div>` : T.ok ? `<div class="tout"><div><span>Buy${T.long ? '' : ' (short)'}</span><b class="num">${T.sh} shares</b></div><div><span>Position</span><b class="num">${fmt(T.cost)}</b></div><div><span>If stopped out</span><b class="num dn">−${fmt(T.loss)}</b></div><div><span>If target hits</span><b class="num up">${T.gain == null ? '—' : '+' + fmt(T.gain)}</b></div></div>
          <div class="verdict ${T.rr == null ? 'w' : T.rr >= 2 ? 'g' : T.rr >= 1.5 ? 'w' : 'r'}"><div><div class="big" style="font-size:18px">${T.rr == null ? 'Add a target to see risk/reward' : `Risk/reward ${T.rr.toFixed(1)} : 1`}</div>
          <p class="small" style="margin:6px 0 0">${T.rr == null ? '' : T.rr >= 2 ? `Solid on paper. You'd only need to be right <b>${pct(T.be)}</b> of the time to break even.` : T.rr >= 1.5 ? `Acceptable. You'd need to be right <b>${pct(T.be)}</b> of the time to break even.` : `The reward is small for the risk. You'd need to win <b>${pct(T.be)}</b> of the time just to break even; most traders look for 2:1 or better.`}
          ${T.pctAcct > 0.25 ? ` This one position is ${pct(T.pctAcct)} of your account, which is a lot riding on one idea.` : ''}${T.capped ? ' Capped at what your account can buy.' : ''}${!T.long ? ' <b>Shorting caution:</b> losses have no ceiling if the price keeps rising, and gaps can blow past your stop.' : ''}</p></div></div>` : `<p class="small sub" style="margin:12px 0 0">Enter an entry and stop-loss price to size the trade.</p>`}
        <p class="tiny mute" style="margin:12px 0 0">Educational calculator. It doesn't account for fees, taxes or price gaps.</p></div></div>
      <div class="sec-h"><h3>Learn the short-term basics</h3><button class="btn ghost" data-itab="learn">All lessons →</button></div>
      <div class="lgrid">${LESSONS.filter(l => l.cat === 'Short-term & trading').slice(0, 6).map(lessonCard).join('')}</div>`;
  } else {
    const q = (iv.lq || '').toLowerCase(), cats = ['All', ...new Set(LESSONS.map(l => l.cat))], cat = iv.lcat || 'All';
    const list = LESSONS.filter(l => (cat === 'All' || l.cat === cat) && (!q || (l.t + ' ' + l.s + ' ' + l.b).toLowerCase().includes(q)));
    body = `<div class="row mt" style="margin-bottom:14px"><input type="search" id="lq" value="${esc(iv.lq || '')}" placeholder="Search lessons: RSI, Roth, bear market…" style="flex:1;min-width:220px;max-width:380px" aria-label="Search lessons">${seg('data-lcat', cat, cats.map(c => [c, c]))}</div>
      <div class="lgrid">${list.map(lessonCard).join('') || '<p class="sub">No lessons match. Try asking the assistant instead.</p>'}</div>
      <p class="disc">Education only, not investment, tax or legal advice. Ledgerline doesn't recommend buying or selling any specific security.</p>`;
  }
  return `<div class="ph"><div><div class="eyebrow">Invest · learn, plan and check</div><h1>Grow your <em>money</em></h1></div>${seg('data-itab', tab, [['overview', 'Overview'], ['long', 'Long-term'], ['short', 'Short-term'], ['learn', 'Learn']])}</div>${hero}${body}`;
}
const lessonCard = l => `<details class="lesson"><summary><span class="li" style="background:${l.c}">${I(l.cat === 'Risk' ? 'shield' : l.cat.startsWith('Short') ? (/^bear/i.test(l.t) ? 'bear' : 'bull') : l.cat === 'Long-term' ? 'grow' : l.cat.startsWith('Tax') ? 'doc' : 'book')}</span><div><b>${l.t}</b><span>${l.s}</span></div></summary><div class="lb"><p>${l.b}</p><div class="why"><b>Why it matters:</b> ${l.w}</div>${PRO[l.t] ? `<div class="pro"><b>Going deeper:</b> ${PRO[l.t]}</div>` : ''}<button class="chip" data-q="${esc('Explain ' + l.t.toLowerCase())}" style="margin-top:10px">${I('ai')}Ask a follow-up</button></div></details>`;
function openHoldForm(id) {
  const iv = S.p.inv, h = id ? iv.hold.find(x => x.id === id) : { cls: 'US stocks (index fund)' };
  const d = document.createElement('div'); d.className = 'modal'; d.setAttribute('role', 'dialog'); d.setAttribute('aria-modal', 'true');
  const f = (k, l, ph, t = 'number') => `<label class="field">${l}<input type="${t}" data-f="${k}" value="${h[k] == null ? '' : esc(h[k])}" placeholder="${ph}" ${t === 'number' ? 'step="any" inputmode="decimal"' : ''}></label>`;
  d.innerHTML = `<div class="card fade-in"><div class="hd"><h2 style="font-size:18px">${id ? 'Edit holding' : 'Add a holding'}</h2><button class="btn ghost" data-x aria-label="Close" style="padding:0 10px">${I('x')}</button></div>
    <div class="form">${f('sym', 'Ticker', 'VTI', 'text')}${f('name', 'Name', 'Total stock market ETF', 'text')}
    <label class="field full">Type<select data-f="cls">${Object.keys(ASSETS).map(c => `<option ${c === h.cls ? 'selected' : ''}>${c}</option>`).join('')}</select></label>
    ${f('shares', 'Shares', '10')}${f('cost', 'Avg cost per share', '250.00')}${f('price', 'Current price', '300.00')}</div>
    <p class="tiny mute" style="margin:12px 0 0">Your broker app shows shares, average cost and current price for each holding.</p>
    <div class="row" style="margin-top:16px">${id ? '<button class="btn" data-del style="color:var(--neg)">Delete</button>' : ''}<span class="sp"></span><button class="btn" data-x>Cancel</button><button class="btn p" data-save>${id ? 'Save' : 'Add'}</button></div></div>`;
  document.body.appendChild(d);
  d.querySelectorAll('[data-x]').forEach(b => b.onclick = () => d.remove()); d.onclick = e => { if (e.target === d) d.remove(); };
  d.querySelector('[data-save]').onclick = () => { d.querySelectorAll('[data-f]').forEach(i => { h[i.dataset.f] = i.type === 'number' ? (i.value === '' ? null : +i.value) : i.value.trim(); });
    if (!h.sym && !h.name) { toast('Add a ticker or name'); return; } if (!id) { h.id = uid(); iv.hold.push(h); } save(); d.remove(); render(); toast(id ? 'Saved' : 'Holding added'); };
  const del = d.querySelector('[data-del]'); if (del) del.onclick = () => { iv.hold = iv.hold.filter(x => x.id !== id); save(); d.remove(); render(); };
}
function wireInvest() {
  const iv = S.p.inv, A = (sel, fn) => app.querySelectorAll(sel).forEach(fn);
  A('[data-itab]', b => { if (!b.dataset.go) b.onclick = () => { iv.tab = b.dataset.itab; save(); render(); }; });
  A('[data-quiz]', b => b.onclick = () => { iv.quiz[b.dataset.quiz] = +b.dataset.v; save(); render(); });
  A('[data-act="retake"]', b => b.onclick = () => { iv.quiz = {}; save(); render(); });
  A('[data-act="addhold"]', b => b.onclick = () => openHoldForm());
  A('[data-ehold]', b => b.onclick = () => openHoldForm(b.dataset.ehold));
  A('[data-sig]', b => b.onclick = () => { const k = b.dataset.sig, v = +b.dataset.v; iv.sig[k] = iv.sig[k] === v ? null : v; save(); render(); });
  A('[data-act="sigreset"]', b => b.onclick = () => { iv.sig = {}; save(); render(); });
  const sy = $('#sig_sym'); if (sy) sy.onchange = () => { iv.sym = sy.value.trim(); save(); render(); };
  A('[data-tpdir]', b => b.onclick = () => { iv.tp.dir = b.dataset.tpdir; save(); render(); });
  A('[data-tp]', i => { const k = i.dataset.tp; if (i.type === 'range') { i.oninput = () => { i.parentNode.firstChild.textContent = `Risk per trade: ${i.value}%`; }; i.onchange = () => { iv.tp.risk = +i.value; save(); render(); }; }
    else i.onchange = () => { iv.tp[k] = i.value === '' ? null : +i.value; save(); render(); }; });
  A('[data-lcat]', b => b.onclick = () => { iv.lcat = b.dataset.lcat; save(); render(); });
  const lq = $('#lq'); if (lq) lq.oninput = () => { iv.lq = lq.value; const p = lq.selectionStart; render(); const n = $('#lq'); n.focus(); n.setSelectionRange(p, p); };
}
function sampleHoldings() {
  return [['VTI', 'Total US stock market ETF', 'US stocks (index fund)', 7.5, 270, 310], ['VXUS', 'International stock ETF', 'International stocks (index fund)', 10, 60, 68], ['SPAXX', 'Money market fund', 'Cash / money market', 400, 1, 1], ['NVDA', 'NVIDIA', 'Single stock', 2, 120, 180], ['BTC', 'Bitcoin', 'Crypto', 0.003, 60000, 95000]]
    .map(([sym, name, cls, shares, cost, price]) => ({ id: uid(), sym, name, cls, shares, cost, price }));
}
