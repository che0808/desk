# Ledgerline

**All your money, finally explained.** Personal finances and a small business in one app, with an assistant that tells you what's going on and what to do next.

Live: https://che0808.github.io/desk/ledgerline/

Most money apps show numbers: "Balance $1,850, minimum $57." Ledgerline explains them:

> You're using 62% of your limit, which can pull your credit score down. That balance costs about $38.53 a month in interest. Paying only the minimum takes 4 years 7 months and $1,266 in interest. Pay $207 this month: it's your highest rate.

## Personal side

- **Money score (0–100):** built from saving rate, emergency fund, credit card use, debt load and investing.
- **Accounts in one place:** checking, savings, credit cards, student, auto and other loans, 401(k), IRA, brokerage, crypto.
  Every account has a plain-English "What's going on?" explainer and a recommendation.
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
- **Invest (its own page):**
  - **My plan:** exactly what to do with your money, in order, with specific index funds (ETFs, Fidelity or Schwab), dollars per fund per month, and setup steps.
  - **Stocks:** the evidence on stock picking (SPIVA, Bessembinder), a "core & explore" cap, and a 9-question stock scorecard with a grade.
  - **Overview:** holdings with gain/loss, allocation, a diversification score and warnings (oversized single stocks, too much crypto, no international, cash drag), plus a "next dollar" checklist.
  - **Long-term:** a 5-question style quiz that sets a target mix, what to add to get back on target, a simple three-fund / target-date explainer, a growth projector, and real crash-and-recovery history.
  - **Short-term:** where to keep money needed within ~2 years, an honest look at trading odds, a bullish/bearish signal check (trend, moving averages, RSI, volume, news, valuation) and a trade planner (position size, stop-loss, risk/reward, break-even win rate).
  - **Learn:** 35 searchable plain-English lessons, with "going deeper" notes for experienced investors.
  - It never says "buy this stock". It teaches the frameworks and does the math. Prices are entered by hand for now.

## Business side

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

It answers from your own numbers and shows the reasoning, so you learn as you go.

Today it runs entirely on the device, using intent matching over the app's calculations. The plan is to route questions to a hosted Claude model through a small backend once the app has its own domain. The calculations stay the source of truth.

## Privacy

Everything runs in the browser. Data is saved only on this device. Nothing is uploaded.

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

- **Hosted AI:** Claude via a small backend.
- **Own domain and accounts:** sync across devices.
- **Automatic bank connections** through an aggregator such as Plaid.
- **Mobile app.**
