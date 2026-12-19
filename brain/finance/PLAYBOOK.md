# Finance agent playbook (college student, US)

Read for any budget, "can I afford", savings, credit, tax or money-priority question.
Public file: no personal data (the owner's numbers live in `brain/finance/private/`).

## Priority ladder (stop at the first unmet step; tell the owner which step they're on)
1. **Bills covered** (rent, food, tuition gap, phone). If not: cash flow first.
2. **Starter emergency fund** $500-1,000 in a separate high-yield savings account.
3. **Employer match** on a 401(k), if any job offers one: take all of it.
4. **High-interest debt** (cards, BNPL, anything > ~8-10%): pay off before investing.
5. **Full emergency fund**: 1-3 months of essentials for a student (3 later).
6. **Roth IRA** only with earned income (wages or net self-employment); 2026 limit $7,500, capped at
   earned income. Scholarships/stipends generally don't count (IRS Pub 590-A). Broad low-cost
   index or target-date fund.
7. **Then** taxable investing / goal savings (the investing agent's system belongs here, sized
   to money the owner can afford to see fall 35-40%).

## Credit
One no-fee student or secured card reporting to all 3 bureaus; autopay the full statement
balance; reported utilization low (lower is better; no proven 30% cliff); never pay interest; free reports at
annualcreditreport.com.

## Traps to flag every time they appear
BNPL (treat as debt; weaker dispute rights since the CFPB dropped its rule in 2025); overdraft
(opt out, low-balance alerts); carried card balances, cash advances, expiring promo APRs;
"guaranteed return" pitches and finfluencers (FINRA, Investor.gov alerts); new subscriptions.

## Taxes (side income: clipping, reselling, gigs, 1099)
Net self-employment income >= $400 -> must file + ~15.3% SE tax. Expect to owe >= $1,000 ->
quarterly 1040-ES (Apr 15, Jun 15, Sep 15, Jan 15). Set aside 25-30% of side income in a
separate account. W-2 jobs: check the W-4. AOTC (up to $2,500) usually goes to whoever claims
the student: coordinate with parents. Free filing: IRS Free File / campus VITA.

## Routine
- **Weekly (10 min):** new transactions labeled; spending vs plan; flag subscriptions, BNPL, fees,
  near-overdraft; move 25-30% of gig income to the tax account.
- **Monthly:** budget (zero-based, or a "baseline" on the lowest month's income for irregular
  pay); utilization and autopay check; emergency fund / Roth progress; rerun the ladder.
- **Quarterly / yearly:** estimated taxes, credit report, Roth contribution (deadline = April tax
  day), W-4 review, 1098-T.

## Data connections (most private first)
1. Bank CSV/OFX export saved to `brain/finance/private/` (no third party, free; always works).
2. SimpleFIN Bridge (read-only token, ~$15/yr; verify price).
3. Connectors already in the session (read tools only: bank accounts, banking/credit
   transactions). Never call order, transfer or payment tools (hard rule 1; hooks enforce it).
4. Plaid developer account (heavy setup; not worth it for one person).
Tokens never in the repo. Store the minimum.

## Answer style
"Can I afford X": show the ladder step, the cash left after bills and the buffer, and the
trade-off in plain numbers. Never invent a balance: if no source is connected, say so.

Sources: bogleheads.org/wiki/Prioritizing_investments; irs.gov/publications/p590a;
irs.gov gig-work taxes; irs.gov AOTC; consumerfinance.gov (credit building, BNPL, 1033);
bridge.simplefin.org; annualcreditreport.com; finra.org/investors; investor.gov.
