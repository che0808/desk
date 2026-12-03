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
  L('Risk', 'Pattern day trader rule', 'The old $25,000 rule, and what replaced it.', 'For years, FINRA\'s pattern day trader rule required $25,000 in a margin account to make four or more day trades in five business days. The SEC approved FINRA\'s change in April 2026, and from June 4, 2026 the rule was replaced with intraday margin requirements. Brokers may keep the old limits until October 2027, and the $2,000 minimum to trade on margin still applies.', 'Check your broker\'s current day-trading policy. Fewer limits doesn\'t change the odds: most frequent traders still lose money.', /pattern day|\bpdt\b/, '#64748b'),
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
  const yrs = 30, J30 = projReal(P.total, X.A.invContrib, yrs, MIXES[styleOf(iv)]), f30 = J30.mid;
  const hero = `<div class="card ihero"><div class="row" style="justify-content:space-between;align-items:flex-start"><div><div class="lbl">Your investments${isSample(sp) ? ' · sample prices' : ''}</div><div class="big num">${fmt(P.total, { dp: P.total > 0 && P.total < 10 ? 2 : 0 })}</div>
      ${P.gain != null ? `<span class="pill ${P.gain >= 0 ? 'g' : 'r'}" style="${P.gain >= 0 ? 'background:rgba(47,214,156,.2);color:#7cf0c6' : 'background:rgba(255,107,136,.2);color:#ffb0c0'}">${P.gain >= 0 ? '▲' : '▼'} ${fmt(Math.abs(P.gain), { dp: Math.abs(P.gain) < 10 ? 2 : 0 })} (${pct(Math.abs(P.gain) / (P.basis || 1), 1)}) all time</span>` : ''}</div>
      <div class="row" style="gap:26px"><div class="stat"><b>${fmt(X.A.invContrib)}/mo</b><span>you add</span></div><div class="stat"><b>${fmt(f30, { short: 1 })}</b><span title="Middle of ${J30.n} historical 30-year periods, after inflation. 1 in 10 ended below ${fmt(J30.lo, { short: 1 })}, 1 in 10 above ${fmt(J30.hi, { short: 1 })}.">in 30 yrs · today's $</span></div><div class="stat"><b>${styleOf(iv)}</b><span>your mix</span></div></div></div>
    ${stack ? `<div class="stack" style="margin-top:22px">${stack}</div><div class="legend" style="color:rgba(255,255,255,.7)">${BUCKETS.filter(b => P.by[b[0]]).map(b => `<span><i style="background:${b[2]}"></i>${b[1]} ${pct(P.share(b[0]))}</span>`).join('')}</div>` : ''}
    <div class="chips" style="justify-content:flex-start">${['Should I invest or pay off debt?', 'What does bullish mean?', 'How should I invest for a few months?'].map(chipQ).join('')}</div></div>`;
  let body = '';
  const st = styleOf(iv), W = MIXES[st];
  if (tab === 'next') body = nextDollar(X);
  else if (tab === 'overview') {
    const steps = investSteps(X), now = steps.findIndex(s => !s[2]), PL = investPlan(X), F = FUNDS[iv.broker || 'etf'];
    const split = [[F[1][0], 0.7 * W.s, '#6d5dfc'], [F[1][1], 0.3 * W.s, '#18c8b0'], [F[1][2], W.b + W.c, '#3b82f6']].filter(r => r[1] > 0);
    const B = backtest(W, P.total, PL.mo, +sp.grow.yrs || 30), coach = typeof coachP === 'function' ? coachP(X) : null;
    body = `<div class="card mt plan"><div class="hd"><h2>${I('ai')} Here's what I'd do with your money</h2><span class="pill ai">${st} mix · ${Math.round(100 * W.s)}% stocks</span></div>
      ${coach ? `<div class="verdict ${coach[0]}" style="margin:0 0 14px"><div><div class="big" style="font-size:17px">${coach[1]}</div><p class="small" style="margin:6px 0 0">${coach[2]}</p></div></div>` : ''}
      <div class="acts">${PL.out.map(([c, t, d], i) => `<div class="act ${c === 'ai' ? 'w' : c}"><span class="n">${i + 1}</span><div><b>${t}</b><p>${d}</p></div></div>`).join('')}</div>
      <div class="slider" style="margin-top:16px"><span class="small"><b>Invest each month</b></span><input type="range" min="25" max="3000" step="25" value="${PL.mo}" data-grow="mo" aria-label="Monthly investment"><b class="num">${fmt(PL.mo)}</b></div>
      <div class="row" style="justify-content:space-between;margin:18px 0 8px;gap:10px"><h3 style="margin:0;font-size:16px">Buy exactly this, every month</h3>${seg('data-broker', iv.broker || 'etf', [['etf', 'Any broker'], ['fid', 'Fidelity'], ['sch', 'Schwab']])}</div>
      <div class="buys">${split.map(([f, p, c]) => `<div class="buy"><span class="tk" style="background:${c}">${f[0]}</span><div style="min-width:0"><b>${f[1]}</b><span class="tiny sub">${Math.round(100 * p)}% of each deposit</span></div><b class="num">${fmt(PL.mo * p)}<span class="tiny sub">/mo</span></b></div>`).join('')}</div>
      <p class="small sub" style="margin:8px 0 0">${F[2]} Prefer one fund? A target-date index fund for the year you'll retire (for example Vanguard Target Retirement 2065, VLXVX) does all of this for you. All of these charge roughly 0.02–0.10% a year.</p>
      ${B ? `<div class="evid"><div><span class="lbl2">${I('book')} What history says</span><p>Investing ${fmt(PL.mo)}/mo in this mix for <b>${sp.grow.yrs} years</b>, starting in any year from ${HY0} to ${B.out[B.n - 1].s} (${B.n} different starting years), you'd have ended with between <b>${fmt(B.min.v, { short: 1 })}</b> (starting ${B.min.s}) and <b>${fmt(B.max.v, { short: 1 })}</b> (starting ${B.max.s}). The middle outcome was <b>${fmt(B.med.v, { short: 1 })}</b>, about ${fmt(B.medReal, { short: 1 })} in today's dollars. You'd put in ${fmt(B.put, { short: 1 })}. You came out ahead in <b>${pct(B.ahead)}</b> of those periods.</p></div>
        <div class="slider" style="margin:0"><span class="small">Years</span><input type="range" min="5" max="45" step="1" value="${sp.grow.yrs}" data-grow="yrs" aria-label="Years"><b class="num small">${sp.grow.yrs}</b></div></div>` : ''}
      <details class="more" style="margin-top:12px"><summary>Set it up in 15 minutes</summary><div><ol class="small" style="margin:0;padding-left:20px;line-height:1.9">
        <li>Open a <b>Roth IRA</b> at ${iv.broker === 'sch' ? 'Schwab' : iv.broker === 'fid' ? 'Fidelity' : 'Fidelity, Schwab or Vanguard (all have no account fees)'}. You'll need your Social Security number and bank login.</li>
        <li>Link your checking account and set an <b>automatic deposit</b> of ${fmt(PL.roth)} for the day after payday.</li>
        <li>Set up <b>automatic investing</b> into the funds above, in those percentages. Money sitting in the account uninvested earns almost nothing.</li>
        <li>Turn on <b>dividend reinvestment</b>.</li>
        <li>Then leave it alone. Check once a year, rebalance if a fund drifts more than 5 points from target, and raise the amount every time you get a raise.</li></ol></div></details>
      <p class="tiny mute" style="margin:12px 0 0">General guidance built from your numbers, not individualized advice from a licensed adviser. History is real (S&amp;P 500 and 10-year Treasuries, ${HY0}–${HY1}); the future won't repeat it exactly.</p></div>
    <div class="grid g21 mt top"><div class="card"><div class="hd"><h2>Your holdings</h2><button class="btn ghost" data-act="addhold">${I('plus')}Add</button></div>
        ${P.H.length ? P.H.slice().sort((a, b) => b.shares * b.price - a.shares * a.price).map(h => { const v = h.shares * h.price, g = h.cost ? v - h.shares * h.cost : null, col = (ASSETS[h.cls] || ASSETS.Other)[0];
          return `<div class="hold"><span class="tk" style="background:${col}">${esc(String(h.sym || '?').slice(0, 4).toUpperCase())}</span><div style="min-width:0"><b style="font-size:14px;display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${esc(h.name || h.sym)}</b><span class="tiny sub">${esc(h.cls)} · ${+h.shares} × ${fmt2(+h.price)}</span></div><div class="gl" style="text-align:right">${g == null ? '' : `<b class="small ${g >= 0 ? 'up' : 'dn'}">${g >= 0 ? '+' : '−'}${pct(Math.abs(g) / (h.shares * h.cost || 1), 1)}</b>`}</div><button class="btn ghost" data-ehold="${h.id}" style="padding:0 8px;min-height:34px;justify-content:flex-end"><b class="num">${fmt(v)}</b></button></div>`; }).join('')
          : `<div class="empty" style="padding:20px"><p class="small">Add what you own (funds, stocks, crypto) to see your mix and get a diversification check.</p><button class="btn p" data-act="addhold">${I('plus')}Add a holding</button></div>`}
        <p class="tiny mute" style="margin:10px 0 0">You enter prices yourself for now. Live prices are planned.</p></div>
      <div class="card"><div class="hd"><h2>Portfolio check</h2>${P.div != null ? `<span class="pill ${P.div >= 80 ? 'g' : P.div >= 60 ? 'w' : 'r'}">Diversification ${P.div}/100</span>` : ''}</div>${P.H.length ? insList(P.warn) : '<p class="sub small">Add holdings to get a check.</p>'}
        ${P.H.length ? `<div class="scroll" style="margin-top:12px"><table><tr><th>Slice</th><th class="n">You</th><th class="n">${st}</th></tr>${[['Stocks', P.share('US') + P.share('Intl'), W.s], ['Bonds', P.share('Bonds'), W.b], ['Cash', P.share('Cash'), W.c], ['Crypto & other', P.share('Other'), 0]].map(r => `<tr><td>${r[0]}</td><td class="n">${pct(r[1])}</td><td class="n">${pct(r[2])}</td></tr>`).join('')}</table></div>` : ''}</div></div>
    <div class="card mt"><div class="hd"><h2>The order that works</h2><span class="pill ai">${I('ai')}You're on step ${now + 1} of 6</span></div>${steps.map((s, i) => `<div class="step ${s[2] ? 'done' : i === now ? 'now' : ''}"><span class="ck">${s[2] ? I('check') : ''}</span><div><b>${s[0]}</b><p>${s[1]}</p></div></div>`).join('')}</div>`;
  } else if (tab === 'long') {
    const g = sp.grow, B = backtest(W, P.total, +g.mo, +g.yrs), real = iv.real !== false, stats = Object.keys(MIXES).map(k => [k, mixStats(MIXES[k])]);
    const S1 = stats.find(s => s[0] === st)[1], qi = QUIZ.findIndex(x => !iv.quiz[x[0]]);
    const crash = [[1931, 'Great Depression'], [1974, 'Oil shock and inflation'], [2002, 'Dot-com bust'], [2008, 'Financial crisis'], [2022, 'Inflation and rate hikes']].map(([y, n]) => [y, n, yrRet(hi(y), W), HIST.stocks[hi(y)] / 100]);
    body = `<div class="card mt"><div class="hd"><h2>Pick your mix</h2>${prof ? `<span class="pill ai">Your quiz says ${prof.name}</span>` : ''}</div>
        ${seg('data-style', st, Object.keys(PROFILES).map(k => [k, k]))}
        <p class="small" style="margin:12px 0 0"><b>${st}: ${Math.round(100 * W.s)}% stocks, ${Math.round(100 * W.b)}% bonds${W.c ? `, ${Math.round(100 * W.c)}% cash` : ''}.</b> ${PROFILES[st].d}</p>
        ${!prof ? `<details class="more" style="margin-top:12px" ${iv.quizOpen ? 'open' : ''}><summary>Not sure? Take the 1-minute quiz</summary><div>${qi >= 0 ? `<h3 style="margin:0;font-size:16px">${QUIZ[qi][1]}</h3><div class="qz">${QUIZ[qi][2].map((o, i) => `<button data-quiz="${QUIZ[qi][0]}" data-v="${i + 1}">${esc(o)}</button>`).join('')}</div>` : ''}</div></details>` : `<button class="btn ghost" data-act="retake" style="margin-top:8px">Retake the quiz</button>`}
        ${prof && prof.short ? `<div class="verdict w" style="margin-top:12px"><div><div class="big" style="font-size:16px">You said you need this money within 3 years</div><p class="small" style="margin:4px 0 0">History is clear on this: over 3 years, even a 60/40 mix has lost money. Keep it in savings or T-bills (see Short-term).</p></div></div>` : ''}</div>
      <div class="card mt"><div class="hd"><h2>What history says about each mix</h2><span class="sub small">${HY0}–${HY1}, every year counted</span></div>
        <div class="scroll"><table><tr><th>Mix</th><th class="n">Avg / year</th><th class="n">After inflation</th><th class="n">Worst year</th><th class="n">Best year</th><th class="n">Losing years</th><th class="n">Worst crash</th></tr>
        ${stats.map(([k, s]) => `<tr class="${k === st ? 'hl' : ''}"><td><b>${k}</b> <span class="tiny sub">${Math.round(100 * MIXES[k].s)}/${Math.round(100 * (MIXES[k].b + MIXES[k].c))}</span></td><td class="n">${pct(s.cagr, 1)}</td><td class="n">${pct(s.real, 1)}</td><td class="n dn">${pct(s.worst[1], 0)} <span class="tiny sub">${s.worst[0]}</span></td><td class="n up">+${pct(s.best[1], 0)} <span class="tiny sub">${s.best[0]}</span></td><td class="n">${pct(s.neg)}</td><td class="n">${pct(s.dd, 0)} <span class="tiny sub">${s.recY ? `back by ${s.recY}` : ''}</span></td></tr>`).join('')}</table></div>
        <p class="small" style="margin:12px 0 0"><b>Read it like this:</b> the ${st} mix grew about <b>${pct(S1.cagr, 1)} a year</b> (${pct(S1.real, 1)} after inflation), lost money in <b>${Math.round(S1.neg * S1.n)} of ${S1.n} years</b>, and its worst stretch was a <b>${pct(S1.dd, 0)}</b> fall from ${S1.ddPeakY} to ${S1.ddLowY}${S1.recY ? `, fully recovered by ${S1.recY} with dividends reinvested` : ''}. More stocks means more growth and deeper drops; the right mix is the one you won't sell in a crash.</p>
        <p class="tiny mute" style="margin:8px 0 0">Annual averages are compound (what you'd actually earn). Crashes are measured year-end to year-end, so drops within a year (like 1929–32 month to month) were deeper. Uses US stocks and 10-year Treasuries (Shiller data); international stocks are assumed to behave like US stocks here.</p></div>
      <div class="card mt"><div class="hd"><h2>Your plan, tested on every period since ${HY0}</h2>${seg('data-real', real ? 1 : 0, [[1, "Today's dollars"], [0, 'Actual dollars']])}</div>
        <div class="grid g2" style="gap:18px;margin-bottom:6px"><div class="slider" style="margin:0"><span class="small">Each month</span><input type="range" min="0" max="3000" step="25" value="${g.mo}" data-grow="mo" aria-label="Monthly investment"><b class="num small">${fmt(+g.mo)}</b></div>
          <div class="slider" style="margin:0"><span class="small">Years</span><input type="range" min="5" max="45" step="1" value="${g.yrs}" data-grow="yrs" aria-label="Years"><b class="num small">${g.yrs}</b></div></div>
        ${B ? `${histBars(B, real)}<div class="legend"><span><i style="background:#13b886"></i>2× what you put in or more</span><span><i style="background:#f59e0b"></i>Ahead, under 2×</span><span><i style="background:#ef4467"></i>Behind what you put in</span></div>
          <div class="tout" style="grid-template-columns:repeat(4,1fr)"><div><span>Worst start (${(real ? B.minReal : B.min).s})</span><b class="num">${fmt(real ? B.minReal.real : B.min.v, { short: 1 })}</b></div><div><span>Typical (median)</span><b class="num">${fmt(real ? B.medReal : B.med.v, { short: 1 })}</b></div><div><span>Best start (${B.max.s})</span><b class="num up">${fmt(real ? Math.max(...B.out.map(o => o.real)) : B.max.v, { short: 1 })}</b></div><div><span>Came out ahead</span><b class="num">${pct(real ? B.aheadReal : B.ahead)}</b></div></div>
          <p class="small" style="margin:12px 0 0">Each bar is one real starting year: ${fmt(P.total)} today plus ${fmt(+g.mo)}/mo for ${g.yrs} years, run through what markets actually did. ${(real ? B.aheadReal : B.ahead) === 1 ? `<b>Every single ${g.yrs}-year period ended ahead${real ? ' of inflation' : ''}.</b>` : `It ended behind in ${pct(1 - (real ? B.aheadReal : B.ahead))} of periods${+g.yrs < 15 ? ', which is why short timelines need more bonds' : ''}.`}</p>` : '<p class="sub">Not enough history for that many years.</p>'}</div>
      <div class="card mt"><div class="hd"><h2>How the ${st} mix did in the worst years</h2><span class="pill">${I('shield')}Real data</span></div>
        <div class="scroll"><table><tr><th>Year</th><th>What happened</th><th class="n">All stocks</th><th class="n">${st}</th></tr>${crash.map(([y, n, r, s]) => `<tr><td><b>${y}</b></td><td>${n}</td><td class="n dn">${pct(s, 0)}</td><td class="n ${r < 0 ? 'dn' : 'up'}">${r > 0 ? '+' : ''}${pct(r, 0)}</td></tr>`).join('')}</table></div>
        <p class="small" style="margin:12px 0 0"><b>The plan when it drops:</b> keep the automatic investments running. You're buying shares on sale. Investors who sold in 2008 or March 2020 locked in losses that buyers-and-holders recovered within a few years or months.</p></div>`;
  } else if (tab === 'trades') {
    body = viewTrades(X);
  } else if (tab === 'lab') {
    body = viewLab(X);
  } else if (tab === 'ports') {
    body = viewPorts(X);
  } else if (tab === 'stocks') {
    const sc = iv.sc || {}, R = stockScore(sc), cap = P.total * 0.05, capAll = P.total * 0.1;
    body = viewIdeas(X) + `<div class="grid g3 mt">${[['~9 in 10', 'professional large-cap fund managers trailed the S&amp;P 500 over 15 years', "S&amp;P Dow Jones Indices, SPIVA U.S. Scorecard"], ['4%', 'of all US stocks created all of the stock market\'s net wealth from 1926–2016', 'Bessembinder, Journal of Financial Economics, 2018'], ['58%', 'of individual stocks did worse than a T-bill over their lifetime', 'Bessembinder, 2018']].map(([n, t, s]) => `<div class="card kpi"><div class="v num">${n}</div><p class="small" style="margin:4px 0 6px">${t}</p><div class="tiny mute">${s}</div></div>`).join('')}</div>
      <div class="card mt"><div class="hd"><h2>How to pick stocks without wrecking your plan</h2><span class="pill ai">Core &amp; explore</span></div>
        <p class="small" style="margin:0">Keep about <b>90% in the index funds</b> from your plan (the "core"). Use <b>up to 10%</b> (${fmt(capAll)} of your ${fmt(P.total)}) to pick stocks you've researched, with no single stock over <b>5%</b> (${fmt(cap)}). If a pick goes to zero, your plan survives. If it soars, it matters.</p></div>
      <div class="grid g21 mt top"><div class="card"><div class="hd"><h2>Stock scorecard</h2>${R ? `<button class="btn ghost" data-act="screset">Start over</button>` : ''}</div>
        <p class="small sub" style="margin:0 0 6px">Researching a company? Answer what you find. Where to look: the company's annual report (10-K) on SEC.gov, the "Statistics" and "Financials" tabs on Yahoo Finance, or Morningstar.</p>
        <input type="text" id="sc_sym" value="${esc(iv.scSym || '')}" placeholder="Company or ticker, e.g. Costco" style="margin:8px 0 4px;width:100%" aria-label="Company">
        ${SC.map(([k, t, o]) => `<div class="sig"><div><b>${t}</b></div><div class="seg">${o.map((x, i) => `<button data-sc="${k}" data-v="${i - 1}" class="${sc[k] != null && +sc[k] === i - 1 ? 'on' : ''}">${x}</button>`).join('')}</div></div>`).join('')}</div>
        <div class="card" style="position:sticky;top:20px">${R ? `<div class="grade ${R.g[1]}"><b>${R.g[0]}</b><div><div style="font:800 20px 'Plus Jakarta Sans'">${esc(iv.scSym ? iv.scSym + ': ' : '')}${R.g[2]}</div><span class="small sub">Score ${R.s}/100 · ${R.n} of ${SC.length} answered</span></div></div>
          <div class="ubar fbar" style="margin:14px 0"><i style="width:${R.s}%;background:${R.g[1] === 'g' ? 'var(--acc)' : R.g[1] === 'w' ? 'var(--warn)' : 'var(--neg)'}"></i></div>
          ${R.good.length ? `<p class="small" style="margin:0 0 8px"><b class="up">Strengths:</b> ${R.good.map(q => q[1].toLowerCase()).join('; ')}.</p>` : ''}${R.bad.length ? `<p class="small" style="margin:0 0 8px"><b class="dn">Red flags:</b> ${R.bad.map(q => q[1].toLowerCase()).join('; ')}.</p>` : ''}
          <p class="small" style="margin:0">${R.s >= 65 ? `If you buy, cap it at <b>${fmt(cap)}</b> (5% of your portfolio), buy in 2–3 pieces over a few weeks, and write down why you bought it. Sell if that reason stops being true, not because the price dipped.` : R.s >= 50 ? 'Dig into the red flags before buying. If you can\'t explain why they\'ll improve, the index fund is the better buy.' : 'This looks like a bet, not an investment. If you still want it, keep it to money you could lose entirely.'}</p>
          ${sc.why === -1 ? '<p class="small dn" style="margin:10px 0 0"><b>Hype is the most expensive reason to buy.</b> By the time a stock is trending online, the news is usually already in the price.</p>' : ''}
          <div class="row" style="margin-top:14px;gap:8px"><button class="btn" data-go="invest" data-itab="short">${I('target')}Check the chart & size it</button></div>`
          : `<div class="empty" style="padding:10px"><div class="ic">${I('target')}</div><h2 style="font-size:20px">Grade a stock</h2><p class="small">Answer the questions on the left and you'll get a grade, its strengths and red flags, and how much you could put in.</p></div>`}</div></div>`;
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
      <p class="disc">Education only, not investment, tax or legal advice. Ledgerline doesn't recommend buying or selling any specific security. <button class="srcl" data-act="sources">Sources &amp; assumptions</button></p>`;
  }
  return `<div class="ph"><div><div class="eyebrow">Invest · learn, plan and check</div><h1>Grow your <em>money</em></h1></div>${seg('data-itab', tab, [['overview', 'My plan'], ['next', 'Next dollar'], ['trades', 'Your trades'], ['ports', 'Portfolios'], ['lab', 'Strategy Lab'], ['long', 'Long-term'], ['stocks', 'Stocks'], ['short', 'Short-term'], ['learn', 'Learn']])}</div>${hero}${body}`;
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
  wireTrades();
  A('[data-itab]', b => { if (!b.dataset.go) b.onclick = () => { iv.tab = b.dataset.itab; save(); render(); }; });
  A('[data-ifee]', r => r.oninput = () => { iv.fee = +r.value; save(); liveRender(); });
  A('[data-quiz]', b => b.onclick = () => { iv.quiz[b.dataset.quiz] = +b.dataset.v; if (profileOf(iv.quiz)) iv.style = profileOf(iv.quiz).name; save(); render(); });
  A('[data-act="retake"]', b => b.onclick = () => { iv.quiz = {}; iv.quizOpen = true; save(); render(); });
  A('[data-act="addhold"]', b => b.onclick = () => openHoldForm());
  A('[data-ehold]', b => b.onclick = () => openHoldForm(b.dataset.ehold));
  A('[data-sig]', b => b.onclick = () => { const k = b.dataset.sig, v = +b.dataset.v; iv.sig[k] = iv.sig[k] === v ? null : v; save(); render(); });
  A('[data-act="sigreset"]', b => b.onclick = () => { iv.sig = {}; save(); render(); });
  const sy = $('#sig_sym'); if (sy) sy.oninput = () => { iv.sym = sy.value.trim(); save(); liveRender(); };
  A('[data-tpdir]', b => b.onclick = () => { iv.tp.dir = b.dataset.tpdir; save(); render(); });
  A('[data-tp]', i => { const k = i.dataset.tp; i.oninput = () => { iv.tp[k] = i.value === '' ? null : +i.value; save(); liveRender(); }; });
  A('[data-style]', b => b.onclick = () => { iv.style = b.dataset.style; save(); liveRender(); });
  A('[data-broker]', b => b.onclick = () => { iv.broker = b.dataset.broker; save(); liveRender(); });
  A('[data-real]', b => b.onclick = () => { iv.real = b.dataset.real === '1'; save(); liveRender(); });
  A('[data-sc]', b => b.onclick = () => { iv.sc = iv.sc || {}; const k = b.dataset.sc, v = +b.dataset.v; iv.sc[k] = iv.sc[k] === v ? null : v; save(); liveRender(); });
  A('[data-act="screset"]', b => b.onclick = () => { iv.sc = {}; iv.scSym = ''; save(); render(); });
  const ss = $('#sc_sym'); if (ss) ss.oninput = () => { iv.scSym = ss.value.trim(); save(); liveRender(); };
  A('details.more', d => { if (d.querySelector('[data-quiz]')) d.ontoggle = () => { iv.quizOpen = d.open; save(); }; });
  A('[data-lcat]', b => b.onclick = () => { iv.lcat = b.dataset.lcat; save(); render(); });
  A('[data-port]', b => b.onclick = () => { iv.port = b.dataset.port; save(); liveRender(); });
  A('[data-ith]', b => b.onclick = () => { iv.ith = b.dataset.ith; save(); liveRender(); });
  A('[data-irk]', b => b.onclick = () => { iv.irk = +b.dataset.irk; save(); liveRender(); });
  A('[data-bsk]', b => b.onclick = () => { iv.bsk = b.dataset.bsk; save(); liveRender(); });
  A('[data-scgo]', b => b.onclick = () => { iv.scSym = b.dataset.scgo; iv.sc = {}; save(); render(); const el = $('#sc_sym'); if (el) el.scrollIntoView({ behavior: 'smooth', block: 'center' }); });
  if (typeof wireLab === 'function') wireLab();
  const lq = $('#lq'); if (lq) lq.oninput = () => { iv.lq = lq.value; liveRender(); };
}
function sampleHoldings() {
  return [['VTI', 'Total US stock market ETF', 'US stocks (index fund)', 7.5, 270, 310], ['VXUS', 'International stock ETF', 'International stocks (index fund)', 10, 60, 68], ['SPAXX', 'Money market fund', 'Cash / money market', 400, 1, 1], ['NVDA', 'NVIDIA', 'Single stock', 2, 120, 180], ['BTC', 'Bitcoin', 'Crypto', 0.003, 60000, 95000]]
    .map(([sym, name, cls, shares, cost, price]) => ({ id: uid(), sym, name, cls, shares, cost, price }));
}

/* ---------------- evidence engine: real market history (data.js) ---------------- */
const HY0 = 1928, HY1 = HIST.start + HIST.stocks.length - 1;
const hi = y => y - HIST.start;
const cashRet = i => Math.max(0, HIST.cpi[i]) + 0.4; // T-bill proxy: inflation + 0.4% (historical real T-bill return ≈ 0.3–0.5%)
const yrRet = (i, w) => (w.s * HIST.stocks[i] + w.b * HIST.bonds[i] + w.c * cashRet(i)) / 100;
const MIXES = { Conservative: { s: .4, b: .5, c: .1 }, Moderate: { s: .6, b: .35, c: .05 }, Growth: { s: .8, b: .2, c: 0 }, Aggressive: { s: .9, b: .1, c: 0 }, 'All stocks': { s: 1, b: 0, c: 0 } };
function mixStats(w, from = HY0) {
  const rs = []; for (let y = from; y <= HY1; y++) rs.push([y, yrRet(hi(y), w)]);
  let g = 1, gr = 1, peak = 1, peakY = from - 1, dd = 0, ddPeakY = 0, ddLowY = 0, curPk = from - 1;
  const path = []; for (const [y, r] of rs) { g *= 1 + r; gr *= (1 + r) / (1 + HIST.cpi[hi(y)] / 100); path.push([y, g]);
    if (g > peak) { peak = g; curPk = y; } const d = g / peak - 1; if (d < dd) { dd = d; ddPeakY = curPk; ddLowY = y; } }
  let recY = null; { const pv = path.find(p => p[0] === ddPeakY), base = pv ? pv[1] : 1; const rec = path.find(p => p[0] > ddLowY && p[1] >= base); recY = rec ? rec[0] : null; }
  const worst = rs.reduce((a, b) => b[1] < a[1] ? b : a), best = rs.reduce((a, b) => b[1] > a[1] ? b : a), n = rs.length;
  return { n, avg: sum(rs.map(r => r[1])) / n, cagr: Math.pow(g, 1 / n) - 1, real: Math.pow(gr, 1 / n) - 1, worst, best, neg: rs.filter(r => r[1] < 0).length / n, dd, ddPeakY, ddLowY, recY };
}
/* One basis for every projection in the app: the median yearly return AFTER INFLATION that this mix earned over every
   30-year stretch since 1928 (Shiller data). Growth mix ≈ 6.5%, all stocks ≈ 7.3%, conservative ≈ 4.1%. Results are in today's dollars. */
function realRate(w, yrs = 30) { w = w || MIXES.Growth; const k = [w.s, w.b, w.c, yrs].join(); if (realRate.c[k] != null) return realRate.c[k];
  const rs = []; for (let s = HY0; s + yrs - 1 <= HY1; s++) { let g = 1; for (let j = 0; j < yrs; j++) { const i = hi(s + j); g *= (1 + yrRet(i, w)) / (1 + HIST.cpi[i] / 100); } rs.push(Math.pow(g, 1 / yrs) - 1); }
  rs.sort((a, b) => a - b); return realRate.c[k] = 100 * rs[Math.floor(rs.length / 2)]; }
realRate.c = {};
const userMix = () => MIXES[styleOf(S.p.inv)] || MIXES.Growth;
/* today's-dollar projection with a range: 10th, 50th and 90th percentile of every historical start */
function projReal(bal, mo, yrs, w) { const B = backtest(w || userMix(), bal, mo, yrs); if (!B) { const v = fv(bal, mo, realRate(w), yrs); return { lo: v, mid: v, hi: v, n: 0 }; }
  const r = B.out.map(o => o.real).sort((a, b) => a - b), q = p => r[Math.min(r.length - 1, Math.floor(p * r.length))]; return { lo: q(0.1), mid: q(0.5), hi: q(0.9), n: B.n }; }
/* the steady yearly rate that lands exactly on the historical middle outcome, so rate-based tools (fees) agree with it */
function impliedRate(bal, mo, yrs, w) { const tgt = projReal(bal, mo, yrs, w).mid; let lo = -5, hi2 = 20; for (let k = 0; k < 50; k++) { const m = (lo + hi2) / 2; if (fv(bal, mo, m, yrs) < tgt) lo = m; else hi2 = m; } return (lo + hi2) / 2; }
function backtest(w, bal, mo, yrs, from = HY0) {
  const out = [];
  for (let s = from; s + yrs - 1 <= HY1; s++) { let v = +bal || 0, defl = 1;
    for (let k = 0; k < yrs; k++) { const i = hi(s + k), r = yrRet(i, w); v = v * (1 + r) + mo * 12 * Math.sqrt(1 + r); defl *= 1 + HIST.cpi[i] / 100; }
    out.push({ s, v, real: v / defl }); }
  if (!out.length) return null;
  const put = (+bal || 0) + mo * 12 * yrs, sorted = out.slice().sort((a, b) => a.v - b.v), q = p => sorted[Math.min(sorted.length - 1, Math.floor(p * sorted.length))];
  const rs = out.slice().sort((a, b) => a.real - b.real);
  return { out, put, n: out.length, min: sorted[0], max: sorted[sorted.length - 1], p10: q(0.1), med: q(0.5), p90: q(0.9), medReal: rs[Math.floor(rs.length / 2)].real, minReal: rs[0], ahead: out.filter(o => o.v > put).length / out.length, aheadReal: out.filter(o => o.real > put).length / out.length };
}
function histBars(B, real) {
  const W = 640, H = 210, pl = 50, pb = 24, pt = 10, iw = W - pl - 8, ih = H - pb - pt, vals = B.out.map(o => real ? o.real : o.v), mx = Math.max(...vals, B.put) * 1.05;
  const y = v => pt + ih - ih * v / mx, bw = iw / B.out.length, ticks = [0, mx / 3, 2 * mx / 3].map(v => `<line x1="${pl}" x2="${W - 8}" y1="${y(v).toFixed(1)}" y2="${y(v).toFixed(1)}" style="stroke:var(--line2)"/><text x="${pl - 8}" y="${(y(v) + 4).toFixed(1)}" text-anchor="end" font-size="11" style="fill:var(--mute)">${fmt(v, { short: 1 })}</text>`).join('');
  const bars = B.out.map((o, i) => { const v = vals[i], c = v < B.put ? '#ef4467' : v < 2 * B.put ? '#f59e0b' : '#13b886';
    return `<rect x="${(pl + i * bw + 0.5).toFixed(1)}" y="${y(v).toFixed(1)}" width="${Math.max(1, bw - 1.2).toFixed(1)}" height="${(pt + ih - y(v)).toFixed(1)}" rx="1.5" style="fill:${c}"><title>Started ${o.s}: ${fmt(v)}${real ? ' in today\'s dollars' : ''}</title></rect>`; }).join('');
  const lbl = B.out.map((o, i) => o.s % 10 === 0 ? `<text x="${(pl + i * bw + bw / 2).toFixed(1)}" y="${H - 6}" text-anchor="middle" font-size="11" style="fill:var(--mute)">${o.s}</text>` : '').join('');
  return `<svg viewBox="0 0 ${W} ${H}" class="chart" role="img" aria-label="Ending value for every historical start year">${ticks}${bars}<line x1="${pl}" x2="${W - 8}" y1="${y(B.put).toFixed(1)}" y2="${y(B.put).toFixed(1)}" style="stroke:var(--ink)" stroke-dasharray="5 4" stroke-width="1.5"/><text x="${W - 10}" y="${(y(B.put) - 6).toFixed(1)}" text-anchor="end" font-size="11" font-weight="700" style="fill:var(--ink)">You put in ${fmt(B.put, { short: 1 })}</text>${lbl}</svg>`;
}
const styleOf = iv => iv.style || (profileOf(iv.quiz) || {}).name || 'Growth';
const FUNDS = {
  etf: ['Any broker (ETFs)', [['VTI', 'Vanguard Total Stock Market ETF'], ['VXUS', 'Vanguard Total International Stock ETF'], ['BND', 'Vanguard Total Bond Market ETF']], 'Buyable at Fidelity, Schwab, Vanguard, Robinhood and most apps. Turn on fractional shares so every dollar gets invested.'],
  fid: ['Fidelity', [['FSKAX', 'Fidelity Total Market Index'], ['FTIHX', 'Fidelity Total International Index'], ['FXNAX', 'Fidelity U.S. Bond Index']], 'Mutual funds with $0 minimums. Set up automatic investments under "Transfers".'],
  sch: ['Schwab', [['SWTSX', 'Schwab Total Stock Market Index'], ['SWISX', 'Schwab International Index'], ['SWAGX', 'Schwab U.S. Aggregate Bond Index']], 'Schwab index mutual funds, $1 minimums. Use "Automatic Investing" to buy every month.']
};
/* IRS Notice 2025-67 (401k, IRA) and Rev. Proc. 2025-19 (HSA) */
const LIMITS = { year: 2026, ira: 7500, k401: 24500, hsa: 4400, hsaF: 8750 };
function investPlan(X) {
  const sp = S.p, iv = sp.inv, st = styleOf(iv), w = MIXES[st], mo = +sp.grow.mo, A = X.A, P = X.P, out = [];
  const cards = X.highDebt.filter(d => d.g === 'card'), spare = P ? Math.max(0, P.kept3) : 0, spend = X.spend;
  if (!sp.accts.some(a => a.type === '401(k)')) out.push(['ai', 'If your job offers a 401(k) match, take all of it first', `A typical match is 50¢–$1 per dollar on 3–6% of pay. That's a 50–100% instant return no investment can beat. Ask HR "what's the match and how do I enroll?"`]);
  if (cards.length) { const tot = sum(cards.map(c => c.bal)), top = cards.slice().sort((a, b) => b.apr - a.apr)[0], pl = payoff(cards, Math.max(0, spare), 'avalanche');
    out.push(['r', `Your best "investment" right now is ${esc(top.name)}`, `Paying off ${fmt(tot)} of card debt at up to ${top.apr}% is a guaranteed ${top.apr}% return. Stocks have averaged about 10% a year, with no guarantee. Put every spare dollar${spare ? ` (about ${fmt(spare)} a month lately)` : ''} on your cards${pl && !pl.never ? `: they're gone by <b>${futMonth(pl.months)}</b>` : ''}. Keep only your current automatic investing going until then.`]); }
  if (spend && A.cash < spend) out.push(['w', 'Build a 1-month cushion before investing more', `You have ${fmt(A.cash)} in cash, less than one month of spending (${fmt(spend)}). Park savings in a high-yield savings account first.`]);
  const roth = Math.min(mo, Math.round(LIMITS.ira / 12)), rest = Math.max(0, mo - roth);
  out.push(['g', `Then invest ${fmt(mo)} a month, automatically`, `Put ${fmt(roth)}/mo in a <b>Roth IRA</b> (${LIMITS.year} limit: ${fmt(LIMITS.ira)} a year, if you earn under $153k single or $242k married)${rest ? ` and the other ${fmt(rest)}/mo in your 401(k) or a regular brokerage account` : ''}. Schedule it for the day after payday so you never see the money.`]);
  return { out, st, w, mo, roth, rest };
}
const SC = [
  ['know', 'Do you understand how it makes money?', ['No', 'Roughly', 'Clearly'], 1.2],
  ['rev', 'Revenue over the last 3–5 years', ['Shrinking', 'Flat', 'Growing 10%+/yr'], 1.2],
  ['prof', 'Profits', ['Losing money', 'Barely profitable', 'Consistently profitable'], 1.2],
  ['marg', 'Profit margin vs competitors', ['Lower', 'Similar', 'Higher'], 0.8],
  ['debt', 'Debt', ['High or rising', 'Moderate', 'Little debt, lots of cash'], 1],
  ['val', 'P/E vs peers and its own 5-year average', ['Much higher', 'Similar', 'Lower'], 0.8],
  ['moat', 'Competitive advantage', ['None obvious', 'Some', 'Strong (brand, network, patents)'], 1],
  ['sh', 'Share count over 3 years', ['Rising (dilution)', 'Flat', 'Falling (buybacks)'], 0.6],
  ['why', 'Why are you looking at it?', ['A tip or hype online', 'The price just jumped', 'My own research on the business'], 1]
];
function stockScore(sc) {
  const ans = SC.filter(q => sc[q[0]] != null); if (!ans.length) return null;
  const s = Math.round(100 * sum(ans.map(q => (+sc[q[0]] + 1) / 2 * q[3])) / sum(ans.map(q => q[3])));
  const g = s >= 80 ? ['A', 'g', 'Strong business on paper'] : s >= 65 ? ['B', 'g', 'Solid, with a few question marks'] : s >= 50 ? ['C', 'w', 'Mixed: needs a closer look'] : s >= 35 ? ['D', 'r', 'More red flags than strengths'] : ['F', 'r', 'Speculation, not investing'];
  return { s, g, n: ans.length, good: ans.filter(q => +sc[q[0]] === 1), bad: ans.filter(q => +sc[q[0]] === -1) };
}

/* ---------------- named portfolio setups ----------------
   Real, widely used allocations. Expense ratios are approximate (check the fund page).
   History uses a proxy: our data has US stocks, US 10-yr bonds and cash only, so international,
   small-value, dividend and tech funds are counted as "stocks" and gold/commodities as cash. */
const PORTS = [
  { id: 'one', name: 'One-fund world', tag: 'Simplest', fit: ['Aggressive', 'All stocks'], w: { s: 1, b: 0, c: 0 },
    h: [['VT', 'Vanguard Total World Stock ETF', 100, 0.06]],
    who: 'You want one thing to buy, forever, and you won\'t need the money for 10+ years.',
    why: 'About 9,000 companies in 50 countries in one fund. It rebalances itself between US and international, so there is nothing to manage.',
    risk: 'All stocks: expect a year like −30% to −50% at some point. No bonds to cushion it.' },
  { id: 'tdf', name: 'Target-date, hands-off', tag: 'Best for a 401(k)', fit: ['Growth', 'Moderate'], w: { s: .9, b: .1, c: 0 },
    h: [['VSVNX', 'Vanguard Target Retirement 2070 (pick the year you turn ~65)', 100, 0.08]],
    who: 'You want it done for you. Most 401(k) plans have one of these as the default.',
    why: 'Starts ~90% stocks and slowly shifts toward bonds as your year approaches. Fidelity Freedom Index and Schwab Target Index funds are near-identical.',
    risk: 'Pick the <b>Index</b> version: active target-date funds can charge 0.5%+. Don\'t pair it with other funds or you undo its balancing.' },
  { id: 'three', name: 'Three-fund (Bogleheads)', tag: 'The classic', fit: ['Growth', 'Moderate'], w: { s: .8, b: .2, c: 0 },
    h: [['VTI', 'Total US stock market', 50, 0.03], ['VXUS', 'Total international stocks', 30, 0.05], ['BND', 'Total US bond market', 20, 0.03]],
    who: 'You want control of your stock/bond split for a few minutes of work a year.',
    why: 'Owns basically every public company and investment-grade bond. Rebalance once a year back to these percentages. The most-recommended DIY portfolio for 20+ years.',
    risk: 'You have to rebalance yourself, including buying stocks after they fall, which feels wrong in the moment.' },
  { id: 'buffett', name: 'Buffett 90/10', tag: 'S&P 500 + T-bills', fit: ['Aggressive'], w: { s: .9, b: 0, c: .1 },
    h: [['VOO', 'Vanguard S&P 500 ETF', 90, 0.03], ['SGOV', 'iShares 0–3 Month Treasury Bond ETF', 10, 0.09]],
    who: 'You believe in big US companies and want a small, boring cash buffer.',
    why: 'Straight from Warren Buffett\'s 2013 shareholder letter: what he told his trustee to do with his wife\'s inheritance. The 10% in T-bills is dry powder for crashes.',
    risk: 'All-US and large-company only. The 2000–2009 "lost decade" was rough for exactly this mix.' },
  { id: 'div', name: 'Dividend growth', tag: 'Income-focused', fit: ['Moderate'], w: { s: .85, b: .15, c: 0 },
    h: [['SCHD', 'Schwab US Dividend Equity ETF', 40, 0.06], ['VIG', 'Vanguard Dividend Appreciation ETF', 30, 0.05], ['VXUS', 'Total international stocks', 15, 0.05], ['BND', 'Total US bond market', 15, 0.03]],
    who: 'You like seeing cash payments and want steadier, more mature companies.',
    why: 'Companies that keep raising dividends tend to be profitable and disciplined. Payments arrive quarterly and can be reinvested.',
    risk: 'Dividends aren\'t free money: the share price drops by the payout, and in a taxable account you owe tax every year. Underweights tech, so it can lag in strong markets.' },
  { id: 'tilt', name: 'Growth tilt', tag: 'More tech', fit: ['All stocks', 'Aggressive'], w: { s: 1, b: 0, c: 0 },
    h: [['VTI', 'Total US stock market', 55, 0.03], ['QQQM', 'Invesco Nasdaq-100 ETF', 25, 0.15], ['VXUS', 'Total international stocks', 20, 0.05]],
    who: 'You\'re young, have a long horizon, and can sit through big swings.',
    why: 'Adds extra weight to the largest tech and growth companies, which have led the market for most of the last 15 years.',
    risk: 'You\'re doubling down on what already did well. The Nasdaq-100 fell about 83% from 2000 to 2002 and took ~15 years to recover.' },
  { id: 'scv', name: 'Small-cap value tilt', tag: 'Evidence-based factor', fit: ['Growth'], w: { s: .85, b: .15, c: 0 },
    h: [['VTI', 'Total US stock market', 45, 0.03], ['AVUV', 'Avantis US Small Cap Value ETF', 15, 0.25], ['VXUS', 'Total international stocks', 25, 0.05], ['BND', 'Total US bond market', 15, 0.03]],
    who: 'You\'ve read the research and can stick with something that may lag for a decade.',
    why: 'Fama and French (1992) found small, cheap ("value") stocks earned more over long periods. AVUV screens for profitable ones.',
    risk: 'The premium can vanish for long stretches: small value badly lagged from about 2007–2020. Only works if you hold on.' },
  { id: 'aw', name: 'All-weather style', tag: 'Smaller drops', fit: ['Conservative'], w: { s: .3, b: .55, c: .15 },
    h: [['VTI', 'Total US stock market', 30, 0.03], ['TLT', 'iShares 20+ Year Treasury Bond ETF', 40, 0.15], ['IEF', 'iShares 7–10 Year Treasury Bond ETF', 15, 0.15], ['GLDM', 'SPDR Gold MiniShares', 7.5, 0.10], ['PDBC', 'Invesco Optimum Yield Diversified Commodity', 7.5, 0.59]],
    who: 'You care more about smaller drops than maximum growth.',
    why: 'Inspired by Ray Dalio\'s idea of balancing assets that do well in different economies (growth, recession, inflation).',
    risk: 'Lower long-run returns. Long bonds are not safe either: TLT fell about 30% in 2022 when rates jumped.' },
  { id: 'cons', name: 'Steady & conservative', tag: 'Money needed in 3–7 yrs', fit: ['Conservative'], w: { s: .4, b: .5, c: .1 },
    h: [['VTI', 'Total US stock market', 30, 0.03], ['VXUS', 'Total international stocks', 10, 0.05], ['BND', 'Total US bond market', 40, 0.03], ['VTIP', 'Vanguard Short-Term Inflation-Protected', 10, 0.04], ['SGOV', '0–3 Month Treasury ETF', 10, 0.09]],
    who: 'You\'re closer to needing the money, or big drops would make you sell.',
    why: 'Mostly bonds and cash with enough stocks to beat inflation over time.',
    risk: 'Grows slowly. In a high-inflation year, even bonds can lose value.' }
];
const PCOL = ['#6d5dfc', '#18c8b0', '#3b82f6', '#f59e0b', '#ef4467', '#0ea5a4'];
const portER = p => sum(p.h.map(x => x[2] * x[3])) / 100;
function viewPorts(X) {
  const sp = S.p, iv = sp.inv, st = styleOf(iv), P = portfolio(sp), mo = +sp.grow.mo || 0, sel = PORTS.find(p => p.id === iv.port) || PORTS.find(p => p.fit.includes(st) && p.id !== 'one') || PORTS[2];
  const S0 = mixStats(sel.w), B = backtest(sel.w, P.total, mo, 30);
  const bar = p => `<div class="stack" style="height:10px">${p.h.map((x, i) => `<i style="width:${x[2]}%;background:${PCOL[i]}" title="${x[0]} ${x[2]}%"></i>`).join('')}</div>`;
  const cards = PORTS.map(p => { const s = mixStats(p.w), fit = p.fit.includes(st);
    return `<button class="port ${p.id === sel.id ? 'on' : ''}" data-port="${p.id}"><div class="row" style="justify-content:space-between;gap:6px"><b>${p.name}</b>${fit ? '<span class="pill g">Fits you</span>' : `<span class="pill">${p.tag}</span>`}</div>
      ${bar(p)}<div class="tk">${p.h.map((x, i) => `<span><i style="background:${PCOL[i]}"></i>${x[0]} ${x[2]}%</span>`).join('')}</div>
      <div class="row tiny sub" style="gap:12px"><span>~${pct(s.cagr, 1)}/yr</span><span class="dn">worst ${pct(s.worst[1], 0)}</span><span>fees ${portER(p).toFixed(2)}%</span></div></button>`; }).join('');
  const fee = portER(sel), feeCost = B ? B.med.v * fee / 100 : 0;
  return `<div class="card mt"><div class="hd"><h2>Proven portfolio setups</h2><span class="pill ai">Your style: ${st}</span></div>
    <p class="small sub" style="margin:0 0 14px">Real allocations investors actually use, with the exact funds and percentages. Tap one to see how it would have done and what to buy with your ${fmt(mo)}/month. The ones marked <b>Fits you</b> match your ${st.toLowerCase()} style.</p>
    <div class="ports">${cards}</div></div>
  <div class="grid g21 mt top"><div class="card plan"><div class="hd"><h2>${sel.name}</h2><span class="pill">${sel.tag}</span></div>
    <p class="small" style="margin:0 0 10px"><b>Who it's for:</b> ${sel.who}</p><p class="small" style="margin:0 0 10px"><b>Why it works:</b> ${sel.why}</p><p class="small" style="margin:0 0 14px"><b class="dn">The catch:</b> ${sel.risk}</p>
    <div class="lbl2">What to buy with ${fmt(mo)} a month</div><div class="buys">${sel.h.map((x, i) => `<div class="buy"><span class="tk" style="background:${PCOL[i]}">${x[0]}</span><div style="min-width:0"><b>${esc(x[1])}</b><span class="tiny sub">${x[2]}% of each deposit · ${x[3].toFixed(2)}% yearly fee</span></div><b class="num">${fmt(mo * x[2] / 100)}<span class="tiny sub">/mo</span></b></div>`).join('')}</div>
    <p class="tiny mute" style="margin:12px 0 0">Change the monthly amount on the <b>My plan</b> tab. Most brokers let you buy fractional shares, so even $5 splits cleanly.</p></div>
  <div class="card"><div class="hd"><h2>What history says</h2><span class="pill">1928–${HY1}</span></div>
    <div class="grid g2" style="gap:10px">${[['Avg. yearly growth', pct(S0.cagr, 1), 'up'], ['After inflation', pct(S0.real, 1), ''], ['Worst year', `${pct(S0.worst[1], 0)} (${S0.worst[0]})`, 'dn'], ['Down years', pct(S0.neg), ''], ['Biggest drop', pct(S0.dd, 0), 'dn'], ['Recovered by', S0.recY || '—', '']].map(([l, v, c]) => `<div><div class="tiny sub">${l}</div><b class="num ${c}" style="font-size:18px">${v}</b></div>`).join('')}</div>
    ${B ? `<p class="small" style="margin:14px 0 0">Putting in ${fmt(mo)}/mo for 30 years, starting from ${fmt(P.total)}: the middle outcome across ${B.n} historical starts was <b>${fmt(B.med.v, { short: 1 })}</b>, the worst <b>${fmt(B.min.v, { short: 1 })}</b> (starting ${B.min.s}). Fees of ${fee.toFixed(2)}% would cost about ${fmt(feeCost, { short: 1 })} of that${fee < 0.1 ? ', which is about as cheap as investing gets' : ''}.</p>` : ''}
    <p class="tiny mute" style="margin:10px 0 0">History uses US stocks, US 10-year Treasuries and T-bills as stand-ins (international, dividend, tech and small-value funds counted as stocks; gold and commodities as cash), so treat it as a rough guide, not a promise.</p></div></div>`;
}

/* ---------------- stock ideas: researched starting points, not buy calls ----------------
   Chosen by: (1) a business you can explain in a sentence, (2) a durable advantage (brand, network, patents, scale, switching costs),
   (3) profitable for years or with a clear path, (4) large and liquid. Each also gets an honest risk level. Educational, not advice. */
const STK = [
  // [ticker, name, sector, risk 1-3, tags, what, why, risk]
  ['MSFT', 'Microsoft', 'Tech', 1, ['giant', 'quality', 'ai'], 'Windows, Office 365, LinkedIn, and Azure, the #2 cloud platform; a major AI partner.', 'Subscription revenue that renews every year and some of the highest margins of any giant.', 'Enormous AI data-center spending has to pay off; a lot of growth is already in the price.'],
  ['AAPL', 'Apple', 'Tech', 1, ['giant', 'quality'], 'iPhone, Mac, and a fast-growing services business (App Store, iCloud, Apple Pay).', '1B+ active iPhones keep buying services; returns huge amounts of cash through buybacks.', 'Depends on iPhone upgrades and China; regulators keep targeting App Store fees.'],
  ['NVDA', 'NVIDIA', 'Tech', 3, ['giant', 'ai'], 'Designs the GPUs that train and run most AI models.', 'Dominant in AI chips, with software (CUDA) that keeps customers locked in.', 'Very cyclical: it has fallen 50%+ several times when demand cooled. Big customers are building their own chips.'],
  ['AMZN', 'Amazon', 'Consumer', 2, ['giant', 'ai'], 'Online retail plus AWS (the largest cloud) and a fast-growing ad business.', 'AWS and ads earn most of the profit; its delivery network is very hard to copy.', 'Low-margin retail, heavy spending, antitrust pressure.'],
  ['GOOGL', 'Alphabet', 'Tech', 2, ['giant', 'ai', 'value'], 'Google Search, YouTube, Android, Google Cloud, Waymo.', 'Search ads fund huge bets; usually cheaper than other giants on earnings.', 'AI chatbots could change how people search; US antitrust cases.'],
  ['META', 'Meta Platforms', 'Tech', 2, ['giant', 'ai'], 'Facebook, Instagram, WhatsApp; ~3B+ daily users.', 'Ad machine with very high margins and huge free cash flow.', 'Spends tens of billions on AI and VR with uncertain payoff; regulation and teen-safety lawsuits.'],
  ['AVGO', 'Broadcom', 'Tech', 2, ['ai', 'dividend'], 'Networking and custom AI chips, plus VMware software.', 'Builds custom AI chips for the biggest cloud companies; growing dividend.', 'Customer concentration and a lot of debt from the VMware deal.'],
  ['TSM', 'Taiwan Semiconductor', 'Tech', 2, ['ai', 'intl'], 'Manufactures most of the world\'s advanced chips (for Apple, NVIDIA, AMD).', 'Near-monopoly on leading-edge manufacturing; everyone\'s chips depend on it.', 'Geopolitical risk around Taiwan; very expensive factories.'],
  ['ASML', 'ASML', 'Tech', 2, ['ai', 'intl', 'quality'], 'Dutch maker of the only machines (EUV) that can print the most advanced chips.', 'A true monopoly on a critical tool.', 'Export limits to China and lumpy orders make results swing.'],
  ['AMD', 'AMD', 'Tech', 3, ['ai', 'spec'], 'CPUs and AI chips competing with Intel and NVIDIA.', 'A credible #2 in AI chips if demand keeps growing.', 'Has to win share from a dominant NVIDIA; very cyclical.'],
  ['CRWD', 'CrowdStrike', 'Tech', 3, ['growth', 'spec'], 'Cybersecurity software that protects company computers and cloud systems.', 'Fast subscription growth; security budgets rarely get cut.', 'Priced for a lot of growth; its 2024 global outage showed how much can go wrong.'],
  ['NOW', 'ServiceNow', 'Tech', 2, ['growth', 'quality'], 'Software big companies use to run IT and workflows.', 'Very sticky: once it runs a company\'s processes, switching is painful.', 'Usually expensive relative to earnings.'],
  ['KO', 'Coca-Cola', 'Consumer staples', 1, ['dividend', 'king'], 'Drinks sold in 200+ countries; bottlers do the heavy lifting.', '60+ years of dividend raises; one of the strongest brands on earth. Buffett has owned it since 1988.', 'Slow growth and health trends away from sugar.'],
  ['PG', 'Procter & Gamble', 'Consumer staples', 1, ['dividend', 'king'], 'Tide, Pampers, Gillette, Charmin, Crest.', 'People buy these in every economy; 65+ years of dividend raises.', 'Store brands and costs squeeze margins; low growth.'],
  ['JNJ', 'Johnson & Johnson', 'Healthcare', 1, ['dividend', 'king'], 'Prescription drugs and medical devices.', 'AAA-rated balance sheet and 60+ years of dividend raises.', 'Patent expirations and ongoing talc lawsuits.'],
  ['PEP', 'PepsiCo', 'Consumer staples', 1, ['dividend', 'king'], 'Pepsi plus Frito-Lay snacks (Doritos, Lay\'s) and Quaker.', 'Snacks are a steadier business than soda alone; 50+ years of dividend raises.', 'Weight-loss drugs and price pushback have slowed volume.'],
  ['COST', 'Costco', 'Consumer staples', 1, ['quality'], 'Membership warehouse stores.', 'Memberships renew ~90% of the time and fees are most of its profit.', 'Usually priced at a high multiple of earnings.'],
  ['WMT', 'Walmart', 'Consumer staples', 1, ['quality', 'dividend'], 'Largest US retailer, plus Sam\'s Club and a growing ad and delivery business.', 'Gains share when budgets get tight; 50+ years of dividend raises.', 'Thin margins; the stock got expensive after a big run.'],
  ['MCD', 'McDonald\'s', 'Consumer', 1, ['dividend', 'quality'], 'Mostly a landlord and franchisor: owners run the restaurants and pay rent and royalties.', 'Very predictable cash flow; 45+ years of dividend raises.', 'Low-income customers pulling back; menu price backlash.'],
  ['V', 'Visa', 'Financials', 1, ['quality'], 'Runs the network card payments travel on; it doesn\'t lend money.', 'A toll on global spending with ~50%+ profit margins.', 'Swipe-fee regulation and lawsuits; new payment rails.'],
  ['MA', 'Mastercard', 'Financials', 1, ['quality'], 'The #2 card network, same toll-road model as Visa.', 'Grows with every shift from cash to cards worldwide.', 'Same regulatory risks as Visa.'],
  ['JPM', 'JPMorgan Chase', 'Financials', 2, ['value', 'dividend'], 'Largest US bank: consumer banking, cards, investment banking, wealth.', 'Best-run big bank by most measures; strong through 2008 and 2023 bank scares.', 'Banks fall hard in recessions when loans go bad.'],
  ['BRK.B', 'Berkshire Hathaway', 'Financials', 1, ['quality', 'value'], 'Owns GEICO, BNSF railroad, utilities, and a big stock portfolio.', 'A diversified conglomerate in one stock with a huge cash pile.', 'Warren Buffett has stepped back as CEO; its size makes beating the market harder.'],
  ['SPGI', 'S&P Global', 'Financials', 1, ['quality'], 'Credit ratings and the S&P 500 index itself.', 'Few rivals; index funds pay it licensing fees.', 'Ratings revenue drops when companies issue less debt.'],
  ['LLY', 'Eli Lilly', 'Healthcare', 2, ['growth'], 'Drugmaker behind Mounjaro and Zepbound (GLP-1 weight-loss and diabetes drugs).', 'Weight-loss drugs may be one of the biggest drug markets ever.', 'Priced for huge success; competition and drug-price politics.'],
  ['NVO', 'Novo Nordisk', 'Healthcare', 2, ['intl', 'value'], 'Danish maker of Ozempic and Wegovy.', 'A GLP-1 leader, now far cheaper than Lilly after a big fall.', 'Losing share to Lilly; cheaper compounded copies; US price pressure.'],
  ['UNH', 'UnitedHealth', 'Healthcare', 2, ['value'], 'Largest US health insurer plus Optum (clinics, pharmacy benefits).', 'Huge scale; a turnaround story after a rough 2025.', 'Rising medical costs, government investigations, Medicare rate changes.'],
  ['CAT', 'Caterpillar', 'Industrials', 2, ['dividend', 'value'], 'Construction and mining equipment and engines, including power for data centers.', 'Global brand with a big, profitable parts-and-service business.', 'Cyclical: sales drop when construction and mining slow.'],
  ['GE', 'GE Aerospace', 'Industrials', 2, ['quality'], 'Jet engines (its own and, via CFM with Safran, the best-selling narrow-body engines) plus decades of service.', 'Each engine sold brings ~30 years of high-margin parts and service.', 'Air travel downturns; supply-chain problems.'],
  ['XOM', 'ExxonMobil', 'Energy', 2, ['dividend', 'value'], 'The largest US oil and gas company.', 'Low-cost oil fields and 40+ years of dividend raises; a hedge if oil prices spike.', 'Oil prices swing wildly; long-term shift away from fossil fuels.'],
  ['NEE', 'NextEra Energy', 'Utilities', 1, ['dividend'], 'Florida\'s biggest utility plus the largest wind and solar developer in the US.', 'Steady regulated income plus growing demand for power (data centers).', 'Rate-sensitive: falls when interest rates rise; policy changes on renewables.'],
  ['TSLA', 'Tesla', 'Consumer', 3, ['spec', 'growth'], 'EVs, batteries and energy storage, plus self-driving and robot ambitions.', 'Investors are paying for robotaxis and robots, not just cars.', 'Priced far above other carmakers; car sales and margins under pressure.'],
  ['PLTR', 'Palantir', 'Tech', 3, ['spec', 'growth', 'ai'], 'Data and AI software for governments and companies.', 'Fast growth in US commercial AI deals.', 'One of the most expensive large stocks by sales; relies heavily on government.'],
  ['SHOP', 'Shopify', 'Tech', 3, ['spec', 'growth', 'intl'], 'Runs online stores for millions of merchants.', 'Growing share of US e-commerce behind the scenes.', 'Swings hard with consumer spending; expensive.'],
  ['COIN', 'Coinbase', 'Financials', 3, ['spec'], 'Largest US crypto exchange.', 'A bet on crypto adoption without holding coins directly.', 'Revenue rises and falls with crypto prices; regulation.']
];
const STK_THEMES = [['all', 'All'], ['giant', 'Giants'], ['dividend', 'Dividend payers'], ['king', 'Dividend Kings'], ['quality', 'Quality compounders'], ['ai', 'AI & chips'], ['value', 'Value'], ['growth', 'Growth'], ['intl', 'International'], ['spec', 'Speculative']];
const BASKETS = [
  ['steady', 'Steady', 'Low risk: brands people buy in every economy, plus payment networks.', ['KO', 'PG', 'JNJ', 'COST', 'V']],
  ['balanced', 'Balanced', 'Quality across sectors: tech, payments, banks, healthcare, retail.', ['MSFT', 'GOOGL', 'V', 'JPM', 'LLY', 'COST']],
  ['ai', 'AI build-out', 'The companies selling the picks and shovels of AI. Higher risk.', ['NVDA', 'AVGO', 'TSM', 'ASML', 'MSFT']],
  ['income', 'Income', 'Dividend payers from different sectors.', ['PEP', 'JNJ', 'XOM', 'NEE', 'MCD', 'JPM']]
];
const riskLbl = r => r === 1 ? ['g', 'Lower risk'] : r === 2 ? ['w', 'Medium risk'] : ['r', 'High risk'];
function viewIdeas(X) {
  const iv = S.p.inv, P = portfolio(S.p), cap = P.total * 0.05, explore = P.total * 0.1, owned = new Set((iv.hold || []).map(h => (h.sym || '').toUpperCase())), hasIdx = ['VTI', 'VOO', 'VT', 'FSKAX', 'SWTSX', 'FXAIX', 'SPY'].some(s => owned.has(s));
  const th = STK_THEMES.some(t => t[0] === iv.ith) ? iv.ith : 'all', rk = +iv.irk || 0;
  const list = STK.filter(x => (th === 'all' || x[4].includes(th)) && (!rk || x[3] === rk));
  const bk = BASKETS.find(b => b[0] === iv.bsk) || BASKETS[1], per = bk[3].length ? Math.min(cap, explore / bk[3].length) : 0;
  return `<div class="card mt plan"><div class="hd"><h2>${I('target')} Stock ideas, picked with a method</h2><span class="pill w">Ideas to research, not buy calls</span></div>
    <div class="grid g4 crit">${[['1', 'You can explain it', 'What it sells and who pays, in one sentence.'], ['2', 'A real advantage', 'Brand, network, patents, scale or switching costs that rivals can\'t copy.'], ['3', 'It makes money', 'Profitable for years, or a clear path there (marked high risk if not).'], ['4', 'An honest risk', 'Every idea shows the main way it could go wrong.']].map(([n, t, d]) => `<div><b>${n}</b><div><strong>${t}</strong><span>${d}</span></div></div>`).join('')}</div>
    <div class="row" style="gap:10px;margin:14px 0 6px;flex-wrap:wrap">${seg('data-ith', th, STK_THEMES)}</div>
    <div class="row" style="gap:10px;margin:0 0 12px;flex-wrap:wrap"><span class="tiny sub">Risk:</span>${seg('data-irk', String(rk), [['0', 'Any'], ['1', 'Lower'], ['2', 'Medium'], ['3', 'High']])}<span class="tiny sub">${list.length} of ${STK.length} companies${hasIdx ? ' · you already own most of these through your index fund' : ''}</span></div>
    <div class="ideas">${list.map(([t, n, sec, r, tags, what, why, risk]) => { const R = riskLbl(r); return `<details class="idea"><summary><span class="tkr">${t}</span><div class="in"><b>${n}</b><span class="tiny sub">${sec}</span></div><span class="pill ${R[0]}">${R[1]}</span>${owned.has(t) ? '<span class="pill g">Owned</span>' : ''}</summary>
      <p class="small"><b>What it does:</b> ${what}</p><p class="small"><b class="up">Why investors own it:</b> ${why}</p><p class="small"><b class="dn">Main risk:</b> ${risk}</p>
      <div class="row" style="gap:6px;margin-top:auto;padding-top:6px"><button class="chip" data-scgo="${t}">${I('target')}Grade it</button><button class="chip" data-q="${esc('Should I buy ' + n + ' stock?')}">${I('ai')}Ask</button></div></details>`; }).join('') || '<p class="sub small">No companies match those filters.</p>'}</div></div>
  <div class="card mt"><div class="hd"><h2>Ready-made baskets, sized to your money</h2><span class="pill ai">Explore budget ${fmt(explore)}</span></div>
    <p class="small sub" style="margin:0 0 12px">Owning 5–6 picks across sectors beats betting on one. Sized from your ${fmt(P.total)} portfolio: up to 10% for picks (${fmt(explore)}), no single stock over 5% (${fmt(cap)}). The other 90% stays in your index funds.</p>
    ${seg('data-bsk', bk[0], BASKETS.map(b => [b[0], b[1]]))}
    <p class="small" style="margin:12px 0">${bk[2]}</p>
    <div class="buys">${bk[3].map((t, i) => { const x = STK.find(s => s[0] === t), R = riskLbl(x[3]); return `<div class="buy"><span class="tk" style="background:${PCOL[i % PCOL.length]}">${t}</span><div style="min-width:0"><b>${x[1]}</b><span class="tiny sub">${x[2]} · ${R[1].toLowerCase()}</span></div><b class="num">${fmt(per)}</b></div>`; }).join('')}</div>
    <p class="tiny mute" style="margin:12px 0 0">Buy in 2–3 pieces over a few weeks rather than all at once. Write down why you bought each one; sell when that reason stops being true, not because the price dipped. Descriptions reflect each company as of late 2026 and are educational, not advice. Check the latest 10-K on SEC.gov before buying.</p></div>`;
}

/* ---------- Next dollar: the order to put money, with time to each step; fee drag ---------- */
function nextDollar(X) {
  const { sp, A, P } = X, spend = X.spend, kept = P ? Math.max(0, P.kept3) : 0, k401 = sp.accts.filter(a => a.type === '401(k)'), roth = sp.accts.filter(a => a.type === 'Roth IRA');
  const iraIn = sum(roth.map(a => (+a.contrib || 0) * 12)), hd = X.highDebt, hdBal = sum(hd.map(d => d.bal));
  const L = [['Starter emergency fund', Math.max(0, 1000 - A.cash), '$1,000 in savings keeps small surprises off a card.'],
    ['401(k) up to the employer match', k401.some(a => +a.contrib > 0) ? 0 : null, 'Free money: a typical match is 50–100% on the first 3–6% of pay. Ask HR; it may not cost you anything extra per month.'],
    ['Pay off debt above ~8%', hdBal, hd.length ? `${hd.map(d => `${esc(d.name)} ${d.apr}%`).join(', ')}. Paying a ${hd[0].apr}% card is a guaranteed ${hd[0].apr}% return.` : 'None. Nice.'],
    ['Emergency fund: 3 months', spend ? Math.max(0, 3 * spend - Math.max(A.cash, 1000)) : null, spend ? `${fmt(3 * spend)} total, in a high-yield savings account.` : 'Import spending to size this.'],
    [`Roth IRA (${fmt(LIMITS.ira)} a year)`, Math.max(0, LIMITS.ira - iraIn), `Tax-free growth forever. You put in ${fmt(iraIn)} a year now.`],
    [`401(k) toward the ${fmt(LIMITS.k401)} limit`, null, 'Lowers taxes now. Raise it 1% with every raise.'],
    ['Taxable brokerage and other goals', null, 'Broad index funds; a home down payment; anything else.']];
  let t = 0, cur = -1; const rows = L.map(([n, gap, d], i) => { const done = gap === 0, m = gap && kept ? gap / kept : null; if (!done && cur < 0) cur = i; const start = t; if (m) t += m;
    return `<div class="ladder ${done ? 'done' : i === cur ? 'now' : ''}"><span class="lk">${done ? I('check') : i + 1}</span><div><b>${n}</b><span class="tiny sub">${d}</span></div><div class="n">${done ? '<b class="up">Done</b>' : gap ? `<b class="num">${fmt(gap)}</b><span class="tiny sub">${m ? (start < 0.5 ? '' : `from ~${futMonth(Math.round(start))} · `) + `${m < 1 ? 'under a month' : Math.ceil(m) + ' mo'}` : 'to go'}</span>` : `<span class="tiny sub">${i === 1 ? 'check with HR' : 'ongoing'}</span>`}</div></div>`; });
  const fee = sp.inv.fee == null ? 0.5 : +sp.inv.fee, bal = Math.max(0, X.A.invest), mo = Math.max(+X.A.invContrib || 0, 100), yrs = 30, rr = (bal || mo) ? impliedRate(bal, mo, yrs) : realRate(userMix()), grow = r => fv(bal, mo, rr - r, yrs), base = grow(0.03);
  return `<div class="card mt plan"><div class="hd"><h2>${I('target')} Where your next dollar should go</h2><span class="pill ai">${kept ? `${fmt(kept)}/mo to put to work` : 'add income & spending to time it'}</span></div>
    <p class="small sub" style="margin:0 0 12px">Each step only after the one before it. ${cur >= 0 ? `You're on step <b>${cur + 1}</b>: put your next dollar there.` : ''} Times assume all of what you keep each month goes to the current step.</p>${rows.join('')}</div>
    <div class="card mt"><div class="hd"><h2>What fees really cost</h2><span class="sub small">${fmt(bal)} now + ${fmt(mo)}/mo for ${yrs} years · typical historical result, today's $</span></div>
      <div class="slider"><span class="small">Your yearly fee</span><input type="range" min="0" max="2" step="0.05" value="${fee}" data-ifee="1" aria-label="Yearly fee percent"><b class="num small">${fee.toFixed(2)}%</b></div>
      <div class="grid g3" style="gap:10px;margin-top:10px">${[['With a 0.03% index fund', fmt(base, { short: 1 }), ''], [`With your ${fee.toFixed(2)}%`, fmt(grow(fee), { short: 1 }), ''], ['Fees take', fmt(base - grow(fee), { short: 1 }), 'dn']].map(([l, v, c]) => `<div class="mini"><div class="tiny sub">${l}</div><b class="num ${c}">${v}</b></div>`).join('')}</div>
      <p class="small" style="margin:10px 0 0">A fee sounds tiny but comes off every year, compounding. Typical costs: broad index ETFs 0.03–0.10%, target-date funds 0.08–0.75%, actively managed funds 0.5–1%, financial advisors often ~1% on top. Look up any fund's "expense ratio" on the provider's site.</p></div>
    <p class="disc">Education only, not investment advice. Order follows common planning guidance; your situation (taxes, job benefits, goals) may change it. <button class="srcl" data-act="sources">Sources &amp; assumptions</button></p>`;
}
