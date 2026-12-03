# Ledgerline

**All your money, finally explained.** Personal finances and a small business in one app, with an assistant that tells you what's going on and what to do next.

Live: https://che0808.github.io/desk/ledgerline/

Most money apps show numbers: "Balance $1,850, minimum $57." Ledgerline explains them:

> You're using 62% of your limit, which can pull your credit score down. That balance costs about $38.53 a month in interest. Paying only the minimum takes 4 years 7 months and $1,266 in interest. Pay $207 this month: it's your highest rate.

## v11: one basis for every projection, self-testing forecasts, sources

- **One basis for every projection.** Each future value is the middle historical outcome for your mix (every 30-year stretch since 1928, after inflation), shown in today's dollars with a 1-in-10 low and high. This applies to the Invest banner, the fees card, account details, the assistant and Checkup. They used to mix a flat 7%, nominal medians and real medians.
- **Forecasts test themselves on your data.** The 30-day personal forecast and the 13-week business forecast re-run from past dates in your own history and show how far off they were. On the sample data: personal typically off by $261 over 30 days; business by a median 4.5% of sales, inside its range 3 of 3 times.
- **Sources & assumptions screen** (Settings, or the link under each page) lists every outside fact with its value, date and source, and how each estimate is made.
- **Fix:** the Checkup retirement "typical outcome" used the wrong median.
- **Independent check:** 28 figures now recomputed separately, including a month-by-month investment simulation (within 0.3% of the app).

## v10: accuracy pass and polish

**Every number re-checked.** A separate script recomputes 25 figures straight from the raw transactions and compares them with what each page shows. All 25 match: income, spending, net worth, card use, budgets, calendar, merchant totals, safe-to-spend, sales, margin, break-even, books balancing, loan payments and pricing.

**Forecasts backtested.** We cut the data off at earlier dates, ran the forecast, then compared it with what actually happened next.
- Personal 30-day forecast (5 test dates): income within about 3%, spending within about 6% on average, low point usually within about $150.
- Business 13-week forecast (5 test dates): error of 3–10% of sales. The actual result landed inside the "likely" range every time.

**Business forecast fixes:**
- Payroll paid twice a month is now detected correctly.
- Newer businesses are no longer understated: weekly averages use the history that actually exists.
- A damped sales trend is built in.
- Bills due on the 31st still land in 30-day months.
- The Plan page shows the likely range and the trend it used, and warns when there are under 8 weeks of history.

**Facts refreshed (late 2026):**
- 2026 IRA $7,500, 401(k) $24,500, HSA $4,400 / $8,750.
- High-yield savings about 4%.
- Car-loan and mortgage rates by credit tier (Experian).
- SBA 7(a) about 9.5–13.5%.
- Pattern-day-trader rule replaced by intraday margin rules (FINRA, June 2026).
- Fidelity's savings-by-age guideline.

**Fixes and polish:**
- The business "unusual charges" card no longer flags routine payroll and rent.
- One-off vendor payments are no longer projected over a year.
- New "Everyday spending" panel.
- Section tabs on phones keep the chosen tab in view and fade at the edge when more tabs are off-screen.

## v9: deeper Spending, Plan, Checkup, Credit and Invest; less scrolling

- **Section tabs everywhere** (sticky at the top), so each page shows one focused view instead of one long scroll. Checkup areas fold open; only areas that need attention start open. Activity shows 50 rows with "Show more". Stock ideas expand on tap.
- **Spending (personal):** Overview · Budgets (one-click budget from your last 3 months, pace marker for today, left/over per category) · Trends (stacked monthly bars, biggest risers and drops, every category's trend and sparkline) · Merchants (visits, average ticket, yearly pace, frequent small spending) · Recurring (subscriptions and bills, tick the ones you'd cancel to see the yearly savings) · Calendar (daily heatmap, paydays, no-spend days, weekend and payday effects measured on everyday spending, leaving out rent and bills).
- **Spending (business):** Overview · vs. industry (each cost as a share of sales against the typical band, with a 6-month trend) · Trends · Vendors (plus supplier concentration risk) · Recurring · Calendar.
- **Plan (business):** Cash forecast · Levers & goals (profit goal → sales needed per month and per day open, four ways to close the gap) · Can I afford it? (adds payback: extra sales needed) · Pricing (margin vs. markup, price for a target margin, how much volume a price rise can lose and still win) · Borrowing (payment, interest, coverage after the loan, sales needed to carry it, typical rates by lender type).
- **Checkup (personal):** five new areas: spending habits, income (stability, side income, 3-paycheck months), subscriptions & bills (price increases, streaming overlap), next 30 days, net worth (1- and 5-year pace).
- **Credit:** Overview · Your cards (utilization per card, payment to reach 9%, points gained, the statement-date trick) · Timeline (estimated score as your debt plan pays cards down, with milestones) · What it unlocks (typical car-loan and mortgage rates by score tier and the dollar difference).
- **Invest:** Next dollar (the order to put money, how much each step needs and roughly when you'll get there) and a fee-drag calculator.

## Personal side

- **Next 30 days & safe to spend (Home):** a day-by-day projection of checking from detected paychecks, bills and your everyday spending pace, with a per-day safe-to-spend that keeps every upcoming bill covered.
- **Why this month was different (Spending):** what-you-kept bridge (income, each category, paycheck-count effects), unusual charges and real subscription price hikes.
- **Checkup (full diagnostic):** one page that grades 9 areas (cash flow, spending by category vs. typical ranges, cash & emergency fund, every card, every loan, credit, diversification & rebalancing, accounts & taxes, retirement), shows the numbers behind each, and ranks the fixes by dollars per year (e.g. pay down card debt, cancel subscriptions, 0% balance transfer, refinance a 7.9% auto loan, move idle cash to high-yield savings, fill Roth IRA room, rebalance).
- **Money score (0–100):** built from saving rate, emergency fund, credit card use, debt load and investing.
- **Accounts in one place:** checking, savings, credit cards, student, auto and other loans, 401(k), IRA, brokerage, crypto.
  Every account has a plain-English "What's going on?" explainer and a recommendation.
  Cards and loans also show **how they affect your credit score**: the points you'd gain paying a card to 30%, 10% and 1–2%, the statement-closing date to pay before, what a 30-day late payment would cost, what closing the card would do, and how loans help payment history and credit mix.
- **Debt payoff planner:**
  - avalanche or snowball, with an extra-payment slider;
  - shows the debt-free date, interest saved vs minimums, payoff order and this month's payment for each debt.
- **Spending:**
  - categories with drill-downs and a 50/30/20 check;
  - subscription detection and income sources.
- **Credit score estimate:** a FICO-style estimate (300–850) from your card balances, limits and loans plus five quick questions (late payments, account age, applications, new accounts). Shows what each factor is doing, how many points paying cards down would add, and a utilization what-if slider. Clearly labeled as an estimate: no credit pull.
- **Upcoming bills:** recurring charges plus card and loan due dates.
- **"Can I afford it?"** for a one-time purchase or a new monthly cost, judged against your cash cushion and what you actually keep each month.
- **Evidence engine:** every projection is tested against real US market history, 1872–2025 (S&P 500 total return, 10-year Treasuries and CPI, computed from Robert Shiller's data). Plans show the worst, typical and best outcome across every historical starting year, not a single assumed return.
- **Plan:** debt payoff, savings goals (monthly amount, where to keep the money, whether your goals fit what you keep), and a retirement planner (your number via the 4% rule, odds of reaching it historically, how much to invest to hit it in 3 of 4 periods, and how long withdrawals lasted).
- **Coaching:** blunt when it should be, e.g. "you keep 6% of what you earn; you need $X more a month: that's about N extra hours".
- **Your trades (Invest tab):** load a brokerage history and get a private review: realized result, win rate, average win vs. loss, profit factor, a running-total chart, results by type (index funds, single stocks, crypto, options, event contracts), an event-contract scorecard (average price paid → the win rate needed to break even vs. the actual one), holdings & mix vs. target, and a **habits coach** that flags fire sales, selling the index fund to place bets, raising bet size right after a loss, one trade dominating the result, plus your own per-trade and daily loss limits. Reads a Ledgerline snapshot (`.json`) or a Robinhood account-activity CSV (realized gains worked out first-in, first-out; options expirations included). Feeds the Checkup ("Trading habits") and the assistant.
- **Invest (its own page):**
  - **My plan:** exactly what to do with your money, in order, with specific index funds (ETFs, Fidelity or Schwab), dollars per fund per month, and setup steps.
  - **Portfolios:** 9 proven setups with exact tickers and percentages (one-fund VT, target-date, Bogleheads three-fund, Buffett 90/10, dividend growth, growth tilt, small-cap value tilt, all-weather style, conservative), who each is for, the catch, fees, dollars per fund from your monthly amount, and how a historical proxy of each did since 1928. The ones that fit your style are marked.
  - **Strategy Lab:** backtests real rules on **every trading day of the S&P 500 since 1950** (and the Nasdaq-100 1985–2024) with leveraged-fund fees, financing and trading costs: buy & hold, 10-month and 200-day trend filters, 2×/3× leverage, volatility targeting. Shows per-year return, worst drop, worst 12 months, every market era (incl. the 2000–12 lost decade), a month-by-month heatmap, every calendar year, growth with your own deposits, the rule's current signal, and exactly which funds to use. Headline finding: trend-filtered 2× beat the S&P by ~2–3%/yr with similar-size crashes; nothing reached 20%/yr without leverage and 70%+ drawdowns.
  - **Stocks:** 35 real companies across 10 themes (giants, Dividend Kings, quality compounders, AI & chips, value, growth, international, speculative) with risk levels, filters, the 4-point method used to pick them, and ready-made baskets sized to your portfolio. Earlier version: grouped as giants you already own via index funds, Dividend Kings, quality compounders, and high-risk/high-hype names. Each has what it does, why investors own it, and the main risk, with one tap to grade it on the scorecard. Plus the evidence on stock picking (SPIVA, Bessembinder), a "core & explore" cap, and a 9-question stock scorecard with a grade.
  - **Overview:** holdings with gain/loss, allocation, a diversification score and warnings (oversized single stocks, too much crypto, no international, cash drag), plus a "next dollar" checklist.
  - **Long-term:** a 5-question style quiz that sets a target mix, what to add to get back on target, a simple three-fund / target-date explainer, a growth projector, and real crash-and-recovery history.
  - **Short-term:** where to keep money needed within ~2 years, an honest look at trading odds, a bullish/bearish signal check (trend, moving averages, RSI, volume, news, valuation) and a trade planner (position size, stop-loss, risk/reward, break-even win rate).
  - **Learn:** 35 searchable plain-English lessons, with "going deeper" notes for experienced investors.
  - Stock and portfolio ideas are labeled as ideas to research, not buy calls. No live prices: they're entered by hand for now.

## Business side

- **Business Checkup (v8):** grades 10+ areas against typical ranges for your industry (café/restaurant, retail, services, trades, e-commerce, salon, solo, other): profitability and prime cost, every cost line vs. benchmark, break-even (per month, per day open, and the day of the month profit starts), cash & runway, sales patterns (trend, swings, best/worst weekday, closed days), estimated-tax set-aside and shortfall with the next due date, sustainable owner draw, debt coverage (DSCR) and borrowing capacity, vendor price creep and unusual charges, and an owner-earnings (SDE) valuation range. Actions are ranked by dollars per year.
- **Why profit changed:** a profit bridge that splits the month-over-month change into sales volume, gross margin and each cost line, and spots calendar effects like a third payroll run.
- **Profit levers (Plan):** price, volume, supplier-cost and fixed-cost sliders showing monthly profit, break-even and value impact, plus the break-even volume loss for a price rise.

- **Health score,** plus a plain-English summary of the month.
- **Profit & loss.**
- **Cash flow statement,** indirect method.
- **Balance sheet** that ties out every month.
- **Key ratios:** margins, payroll and rent to sales, months of cash, debt to equity, debt service coverage and break-even sales.
- **13-week cash forecast:**
  - recurring bills are detected automatically;
  - what-if sliders.
- **"Can I afford to hire?"** shown on the forecast.
- **One-page monthly report** that saves as PDF.

## The assistant

Ask in plain English, for example:

- "What should I pay on my cards?"
- "Why did profit drop?"
- "Can I afford a $1,200 laptop?"
- "What is APR?"
- "Is my portfolio diversified?"
- "How do I invest for a few months?"
- "How am I doing, honestly?" (a graded, blunt review of everything)

It answers from your own numbers and shows the reasoning, so you learn as you go.

**Two engines:**
- **Claude (optional, real AI).** Paste your own Anthropic API key in Settings. Questions then go to Claude (`claude-opus-5-5`, adaptive thinking, streamed) with a snapshot of your numbers computed by the app: cards, loans, spending, credit estimate, holdings, goals, retirement inputs. It's instructed to be honest and direct, tie every answer to your numbers, and give concrete next steps. Server-side fallbacks are enabled: if the request is declined, the API retries on a fallback model. The key is stored only in this browser (never in exports or the repo) and is sent only to Anthropic, via the official TypeScript SDK. Usage is billed to your Anthropic account.
- **Built-in engine (default).** Runs entirely on the device using intent matching over the app's calculations. Also used automatically if Claude can't be reached.

## Privacy

Everything runs in the browser. Data is saved only on this device, including any brokerage history you load (Settings → reset or Your trades → Remove deletes it). Installable as an app (Add to Home Screen / Install); the service worker caches only the site's own files for offline use, never your data. Nothing is uploaded, except that if you connect Claude, your question and a text summary of your numbers are sent to Anthropic's API to answer it.

## Accounting and math notes

- **Business:**
  - cash basis;
  - equipment depreciated straight-line over 5 years and added back in operating cash flow;
  - loans and owner money go to the balance sheet and financing cash flow;
  - assets − (liabilities + equity) = 0 is checked every month.
- **Forecast:**
  - a payee is treated as recurring if it appears in 3 of the last 4 months, and is scheduled on its usual day;
  - everything else uses its 12-week average;
  - one-off items are excluded.
- **Personal:**
  - credit card payments are treated as transfers, so purchases aren't counted twice;
  - debt payoff simulates monthly interest, minimums and rollover;
  - investing projections assume a constant average return.
- Explanations are educational, not financial, tax or investment advice.

## Tech

- Plain JavaScript, with no framework and no backend. Charts are hand-built SVG.
- Imports any bank or card CSV with:
  - a single amount column;
  - separate debit and credit columns;
  - parentheses for negatives;
  - running balances.

## Roadmap

- **Hosted AI:** Claude via a small backend, so no personal API key is needed.
- **Own domain and accounts:** sync across devices.
- **Automatic bank connections** through an aggregator such as Plaid.
- **Mobile app.**
