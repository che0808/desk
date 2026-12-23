---
name: find-edge
description: "Hunt for, test and compare trading systems the way a careful professional does. Use for \"find a new strategy\", \"does this system work\", \"compare these systems\", \"backtest\", \"is this edge real\", or any investing claim from a video, post or person."
---

# Find an edge, then try to kill it

An edge needs a loser. Start with **who is on the other side and why they must trade anyway**; a pattern without that person is a coincidence.

**Where to look** (rotate; do not only tweak charts):
- Forced trades: index changes, month-end rebalancing, fund closures, margin calls, tax selling, option expiry, spin-offs.
- People paid to hold what others will not: insurance-like risk, dull or ugly assets, small markets too tiny for funds.
- Slow news: earnings, filings, insider purchases, knock-on effects between linked companies.
- Plumbing: closed-end fund discounts, fees, cross-market price gaps, contract rules.
- What broke: read a strategy's worst year and ask who gained.

**Steps**
1. Check `python3 brain/investing/lab.py ledger` and `research/README.md`: do not retest what already failed.
2. Write the idea in `brain/investing/ideas.py` **before** seeing results: the reason, exact rule, nearby settings, related markets, and what would prove it wrong.
3. `python3 brain/investing/lab.py run <name>`. It charges costs, delays trades, checks for peeking at the future, splits early and later years, tries the neighbours, shuffles the timing, and counts every idea ever tried.
4. Read what failed, not just the verdict. Never adjust the rule and rerun until it passes: each change is a new try and is recorded as one.
5. Survivors face data they never saw (`lab.py unseen <name>`), then paper trading with the rule frozen. Predict the paper result with `brain/forecast.py`.
6. `python3 brain/investing/lab.py compare` puts existing systems side by side: growth, worst fall, same-risk result, each era.

**Report** in this order: verdict, extra return after costs, worst fall, chance it is real after all tries, the strongest reason it is wrong, what would settle it. "Nothing found" is a good result; say it plainly.

`research/` is read-only from here. No orders. Every trade needs the owner's yes.
