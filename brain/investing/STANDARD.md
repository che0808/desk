# Investing evidence standard (every strategy claim must clear this)

Public file. After 156 research batches, many rules look good by luck: **the default verdict on
any strategy is "Noise" until it clears the gates below.** Nothing is ever called "proven".

## The 10 gates
1. **Pre-registered:** rule, parameters, universe, dates and metric written down before the run.
   Any tweak after seeing results = a new trial.
2. **Trial count logged:** running count of every variant ever tried (all batches, failures
   included) in `research/README.md`; it feeds gates 3-4.
3. **Deflated Sharpe >= 0.95** (Bailey & Lopez de Prado): probability the true Sharpe > 0 after
   adjusting for trials, skew, fat tails. Never quote a raw Sharpe alone.
4. **Multiple-testing hurdle:** t-stat > 3.0 (Harvey-Liu-Zhu), or passes White's Reality Check /
   Hansen SPA; probability of backtest overfitting (CSCV) < 0.2.
5. **Truly out of sample:** tune by walk-forward only; test once on an untouched hold-out. Looked
   at it twice = burned.
6. **Costs paid:** net of half-spread each side + slippage (>= 1-2 bp/side on liquid ETFs, more on
   small caps/options), fees, taxes. Edge must survive **costs doubled**.
7. **No biases:** delisted names included; act only on data available then (next bar's open,
   never the same bar's close); splits/dividends and extended-hours timestamps checked.
8. **Enough evidence:** ~100+ independent trades across several regimes incl. a selloff; report
   minimum track record length (an annual Sharpe of 0.5 needs ~11 years to be significant).
9. **Robust:** neighboring parameters work; related assets work; survives dropping the best 5%
   of trades.
10. **Beats the boring alternative:** after costs and risk, beats buy-and-hold of a low-cost
    index over the same period. Expect live results ~1/3 smaller than published (McLean-Pontiff).

**Verdicts:** fails any of 1-6 -> **Noise**. Passes 1-7, misses 8 or 9 -> **Lead (unproven)**.
Passes all 10 plus 3-6 months of forward paper trading inside the backtest's expected range ->
**Candidate**.

## Paper trading
Freeze the rule first. Log every signal with a timestamp before the outcome; never edit the log.
Fill at the ask (buy) / bid (sell) plus slippage. Judge against the backtest's expected
distribution, not "did it make money". Kill rule set in advance (e.g. drawdown > 1.5x backtest max).

## Reporting to the owner (every time)
Lead with the verdict. Then: "Tested N variants in total; best deflated Sharpe X, PBO Y,
out-of-sample after costs Z vs W for just holding SPY." Ranges, not points; say what would prove it
wrong; show cost drag in dollars on the owner's real account size. Base rates, stated plainly:
most day traders lose (Taiwan: losers as a group, ~80% quit within 2 years; Brazil: 97% of
300+-day futures day traders lost money); the most active US households earned 11.4%/yr vs the
market's 17.9% (Barber-Odean 2000); ~90% of active funds trail their index over 10-20 years
(SPIVA). Never "guaranteed", "proven", "can't lose". Say so when the answer is "keep buying the
index fund".

Sources: papers.ssrn.com/abstract=2460551 (DSR); /abstract=2326253 (PBO); nber.org/papers/w20592
(t > 3); Econometrica 2000 White Reality Check; McLean-Pontiff JF 2016; Barber-Lee-Liu-Odean;
Chague et al. (FGV); Barber-Odean 2000; spglobal.com SPIVA. Some figures from abstracts: verify
before quoting precisely.
