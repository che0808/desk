# Ledgerline

**Turn a bank export into real financial statements in seconds.**
Live: https://che0808.github.io/desk/ledgerline/

Most small businesses run on a bank account and a gut feeling. Ledgerline reads a bank CSV and produces:

- **Income statement** (monthly P&L): revenue, COGS, gross margin, operating expenses, EBITDA, depreciation, interest, tax, net income.
- **Cash flow statement**, indirect method: operating, investing and financing activities.
- **Balance sheet**: cash, equipment net of depreciation, loans, owner's equity and retained earnings.
  It includes a monthly check that assets equal liabilities plus equity.
- **KPIs**: cash, runway, 3-month revenue growth, gross margin, net margin and burn.
- **13-week cash forecast** with scenario sliders for sales, costs and minimum cash.
  It detects recurring bills like rent, payroll and utilities.
- **Plain-English insights**, for example "Rent is 14% of revenue; under 10% is a common target".
- **A one-page monthly report** that saves as PDF.

All processing happens in the browser. Bank data is never uploaded.

## Accounting approach

- **Basis:** cash basis, built from bank transactions.
- **Categorization:** each transaction maps to a chart of accounts through keyword rules.
  Corrections are learned: change one payee's category and every past and future transaction from that payee follows.
- **Equipment purchases** are capitalized and depreciated straight-line over 5 years.
  Depreciation is added back in operating cash flow.
- **Loan proceeds and principal** go to liabilities and financing cash flow. Interest goes to the P&L.
- **Owner contributions and draws** go to equity and financing cash flow, not the P&L.
- **Internal transfers** are excluded.
- **The statements tie out by construction:**
  net income + depreciation − capex ± financing = change in cash,
  and assets − (liabilities + equity) = 0 every month.

## Forecast method

1. **Recurring items:** a payee is treated as recurring if it appears in at least 3 of the last 4 months.
   Recurring items are scheduled on their usual day of the month.
2. **Everything else** uses its weekly average over the trailing 12 weeks.
3. **One-off items are left out:** capex, new loans, owner contributions and estimated taxes.
4. **Scenarios** scale inflows and outflows to stress-test the low point against a minimum cash buffer.

## Tech

Plain JavaScript, with no framework and no backend. Charts are hand-built SVG.
It handles the main CSV layouts:

- a single Amount column (Chase, Mercury);
- separate Debit and Credit columns (Bank of America, many credit unions);
- parentheses for negatives;
- a running-balance column, which is used to infer the opening cash.
