# Trading research

Backtests run in December 2026. These are research notes, not financial advice. No real trades are placed by any script here.

## How to run

Weekly signals, from this folder:

```
python3 scripts/update_prices.py   # latest closes from Yahoo Finance
python3 scripts/lt_suite.py && python3 scripts/lib_build.py
python3 scripts/ultimate.py && python3 scripts/ult2.py
python3 scripts/signals.py         # target allocation, leverage, oil filter
```


Run scripts from this folder: `python3 scripts/<name>.py`.

- **Saved results:** `data/` holds the derived results the later scripts read, such as strategy returns and cleaned ETF closes.
- **Raw downloads:** these go in `ext/` and are not committed: the Kenneth French library, FRED series and Binance klines. Re-download them with the URLs in the scripts.
- **Imports:** several scripts load others with `exec(open("x.py"))`, so keep them together.

## Current best system

The "machine" plus an oil-shock filter. The scripts are `ultimate.py`, `ult2.py`, `infl.py` and `oil_gold.py`.

1. Gather 31 strategy streams (`lib_build.py` and `lt_suite.py`). Each month, put 50% equally across all of them and 50% into the 5 with the best 3-month return.
2. Scale the whole portfolio to 30% annual volatility using the past 12 months, with a maximum of 2x leverage.
3. Run it at 1.5x. Hold cash in any month when WTI oil (monthly, with a 2-month publication lag) is more than 25% above its level a year earlier.

| | 2002–26 | 2002–13 | 2014–26 | Max DD |
|---|---|---|---|---|
| Machine | 21.4% | 22.4% | 20.5% | 38% |
| Machine 1.5x + oil filter | 30.7% | 29.0% | 32.3% | 46% |
| SPY | 9.8% | | 13.3% | 51% |

Expect less in live trading. The strategy pool was chosen with hindsight, and the leverage stacks on funds that are already leveraged.

**Superseded for actual use:** the monthly numbers above are optimistic. The setup to follow is in "Round: self-generated ideas" below. It is 70% core (1.5x, 2x funds, exposure cap 2.5x, 4 weekly tranches, oil filter with immediate exit, breaker −25% in 20 days) plus a 30% Bitcoin trend sleeve. On the realistic daily sim it made 38%/yr in 2015–26 with a worst drop of 25%.

## What held up

| Finding | Script |
|---|---|
| Trend filters cut drawdowns. Leveraged index plus a 10-month trend check makes about 17–18%/yr since 1999. | `lt_suite.py` |
| Industry momentum (top 5 of 49 industries, 9–12 month lookback) and small value beat the market in all 4 eras since 1926. | `century.py`, `century2.py` |
| Strategy momentum (top-k by 3-month return) beat equal weight in 150 of 150 random subsets. | `meta2.py` |
| An oil spike (more than 25% higher year on year) works as a risk-off signal. It helped 23 of 34 strategies, and in 1950–2001 it kept the market's return while cutting max DD from 46% to 33%. | `oil.py`, `oil_all.py` |

## What failed

- **Day trading:** opening-range breakouts and TJR-style setups.
- **Calendar effects** after 2013.
- **Pre-earnings run-ups.**
- **Hourly crypto patterns:** smaller than costs.
- **Cross-coin momentum** on a 70-coin universe that includes dead coins.
- **Economic timing:** tested on 2,006,110 signals (`mega.py`). The top picks from training lost to buy-and-hold out of sample.
- **Machine learning on all economic variables** (`macro_ml.py`).
- **Switching between strategies on economic signals:** tested on 5M systems (`mega2.py`).
- **Holding gold during oil spikes.**

## Round: news and sentiment data (2026-12-03)

**Sources:**
- Economic Policy Uncertainty (newspaper-based, 1985+)
- Equity Market Volatility news tracker
- Caldara–Iacoviello Geopolitical Risk (1900+)
- SF Fed Daily News Sentiment (1980+)
- Crypto Fear & Greed (2018+)
- Shiller CAPE (1871+)

Scripts: `news_test.py`, `epu2.py`, `fng.py`, `cape.py`.

**Results:**
- **News overlay rules:** 447 tested. 175 were positive in training, and 42% of those stayed positive in the test period, against 36% for scrambled signals. So the edge is weak overall.
- **Independent era:** 17 rules also passed the market check back to 1926 or 1985. Most of them use news uncertainty (EPU).
- **Contrarian EPU rule:** add leverage when news uncertainty is high. Combined with the oil filter it made 35.0%/yr, against 31.5% for the same average leverage, with max DD 50%. On the plain market it was inconsistent: a tie in 1988–2001, worse in 2002–13, better in 2014–26. Treated as a candidate, not adopted.
- **Crypto Fear & Greed:** no edge. "Buy extreme fear" made +110–143% in 2018–21 and +7–12% in 2022–26, versus 17.1% for plain BTC trend. Exiting on extreme greed didn't help.
- **CAPE timing:** fails as a market-timing signal. It does predict 10-year returns: 8.0%/yr from the cheapest quintile, 3.0%/yr from the priciest.

## Round: new asset classes, crypto baskets, faster oil (2026-12-03)

Scripts: `yf_get.py`, `newstreams.py`, `pool2.py`, `cryptopool.py`, `oilfast.py`. They use 70 ETFs from Yahoo, total return, some going back to 1996.

- **7 new streams:** country momentum, industry-ETF momentum, commodity trend, currency trend, credit trend, managed-futures-style trend on all 70 ETFs, and global top-5 momentum. All were weak on their own (−3% to 9%/yr).
- **Adding them to the machine made it worse.** With the oil filter, 2014–26 went from 34.1% to 31.4–31.8%. Not adopted.
- **Crypto baskets:** BTC+ETH and a 5-coin trend basket improved 2018–21 but lowered 2022–26 compared with the GBTC trend stream. Not adopted.
- **Faster oil filter** (daily WTI with no lag, instead of monthly WTI with a 2-month lag): better in 2008–13 (44–50%) but much worse in 2014–26 (25–28% vs 34%). The current lagged rule stays.

## Round: maximizing the system (2026-12-03)

Scripts: `maxit.py`, `dip2.py`. Rules are picked on 2002–13 and checked on 2014–26, always on top of the oil filter.

- **Selling after the system falls fails.** Equity-curve trend exits and drawdown cuts lose 2–30%/yr against plain 1.5x. They sell near bottoms and miss rebounds.
- **Taking profit after a big run:** small, mixed effect.
- **Seasonality, S&P trend checks, pressing winners:** no improvement out of sample.
- **Buying the dip works on the machine.** Raise leverage when the system is more than 5–15% below its high, for example 1.25x → 2x or 1.5x → 2x.
  - It beats constant leverage at the same average in both periods, by about 2–5%/yr, with similar or lower drawdowns.
  - Example: 1.5x→2x after a 10% dip makes 26.1% (DD 41%) in 2002–13 and 40.5% (DD 54%) in 2014–26. The same-average constant 1.74x makes 21.5%/46% and 37.6%/55%.
  - It does **not** help a simple market-plus-trend system in 1927–2001. So the effect may be specific to the diversified machine. Treat it as a strong candidate.

## Round: realistic daily simulation, a reality check (2026-12-03)

Scripts: `dmach.py`, `drift.py`, `grid.py`, `fragile.py`, `tax.py`.

`drift.py` simulates the real thing day by day. At each rebalance it buys actual positions, lets them drift, and carries a real margin loan. Drawdowns are measured daily.

**Findings:**
- **Hidden drawdown:** the monthly model understated max drawdown. With 1.5x on the last trading day of each month, the true worst is **65%** (2020-02-19 to 2020-03-18), not 49%.
- **Timing fragility:** results depend heavily on the rebalance day. Exact month-end gives 30.6% for 2014–26. Shifting the rebalance −10 to +10 trading days gives a median of only **17.5%**, a median DD of 85%, and a **total wipeout** at −10 days. On that date, ~9x effective exposure (1.5x × vol-target 2x × 3x ETFs) hit March 2020.
- **Robust settings across all rebalance days:**
  - 1.0x + oil: median 13.5% (2002–13) and 18.2% (2014–26), DD about 65%.
  - 0.75x + oil: 11.1% / 15.2%, DD about 50%.
- **Parameter grid** (top-k, lookback, EW share): picking on 2002–13 *hurts* 2014–26 (correlation −0.57). Keep the defaults; the grid median in test was 32.8% at month-end.
- **Dropping strategies:** no stream is reliably harmful (leave-one-out correlation −0.09). Keep all.
- **Taxes:** in a taxable account the monthly turnover makes nearly all gains short-term. 1.0x + oil: 15.9% pre-tax becomes about 11.4% after a 30% tax. Use a Roth IRA or other tax-advantaged account if possible.
- **Change made:** `signals.py` now defaults to **1.0x** when oil is calm, not 1.5x. Buy-the-dip leverage is **not** recommended, because it adds leverage exactly when crash risk is highest.
- **Fix for timing luck: 4 weekly tranches.** Split the account into 4 sleeves, each rebalanced monthly but in a different week (month-end −15, −10, −5 and 0 trading days).
  - 1.0x + oil: **15.9% (DD 33%) in 2002–13, 20.0% (DD 59%) in 2014–26**, +9% in 2026 YTD.
  - 1.5x: 21.1% / 24.2%, but DD 83%.
  - **The robust expectation is about 16–20%/yr pre-tax with a possible ~60% drawdown.** SPY was 9.8%/yr in 2002–26 with a 55% DD.

## Round: crash protection (2026-12-03)

Script: `crash.py`. Everything uses the realistic daily simulation with the oil filter. The tranche results use 4 weekly tranches; the robustness check covers all rebalance days from −10 to +10.

| Setup | 2002–13 CAGR / DD | 2014–26 CAGR / DD | Worst 2014–26 across rebalance days |
|---|---|---|---|
| Base: 1.0x, 3x funds | 15.9% / 33% | 20.0% / 59% | 15.1%, DD up to 69% |
| **3x → 2x funds, 1.0x** | 14.8% / **26%** | **20.5% / 47%** | 17.0%, DD up to 55% |
| 3x → 2x funds, 1.25x | 17.5% / 32% | 24.2% / 57% | 18.9%, DD up to 68% |
| Circuit breaker −20% in 10 days → cash | 14.2% / 33% | 21.5% / 42% | 13.3% |
| Circuit breaker −10% in 5 days | 8.4% / 26% | 18.3% / 47% | whipsaws |
| Total-exposure cap 2x (counting embedded leverage) | 11.7% / 18% | 17.3% / 33% | 15.0%, DD up to 38% |
| 2x funds + cap 2x + breaker, 1.25x | 11.4% / 22% | 17.5% / 26% | 14.9%, DD up to 32% |

- **Swap 3x funds for 2x funds:** UPRO→SSO, TQQQ→QLD, TMF→UBT. Return stays about the same and the worst drop falls by about 12 points, because 3x funds lose more to volatility decay. Adopted.
- **Circuit breakers:** cut drawdowns but whipsaw in choppy years (2002–13 returns fall). Optional, not adopted.
- **Exposure caps:** the most reliable way to cut drawdowns, at a cost of 2–4 pts/yr.
- **Caveat:** the 2x streams here are approximated as 2/3 of the 3x stream plus 1/3 cash.

## Round: autonomous search batch (2026-12-03)

Scripts: `batch1.py`, `batch2.py`, `btcsleeve.py`, `fomc.py`, `overnight.py`, `yf_more.py`.

- **2x approximation checked against real funds.** Simulated 2x tracks real SSO (12.0% vs 12.3%/yr) and QLD (18.1% vs 17.1%/yr) for 2007–26, with daily correlation 0.97–0.99. The 2/3-of-3x approximation is within 0.4%/yr of an exact 2x stream.
- **Factor ETFs** (small value IJS/IJJ, equal-weight RSP, dividend growth VIG, momentum MTUM/PDP, low-vol USMV, quality QUAL, all with a 10-month trend filter): each is 1.5–10.4%/yr on its own. Adding them to the machine helps 2002–13 (+1.2 pts) but hurts 2014–26 (−1.3 to −1.6 pts). Not adopted.
- **Bitcoin trend sleeve** (BTC-USD, 20/50/100-day MA ensemble, monthly rebalanced, beside the machine):
  - A 10% sleeve over 2015–26 lifts CAGR from 20.0% to 25.2% and cuts DD from 47% to 45%.
  - **All of the gain came from 2015–21.** In 2022–26 a 10% sleeve gave 25.0% vs 25.4% without it, with DD 25% vs 27%.
  - If BTC trend earned only 10%/yr, the sleeve would be about neutral (20.3% vs 19.9%). Daily correlation with the machine is 0.19.
  - Verdict: an optional 5–10% satellite and a bet on crypto, not a proven edge.
- **Pre-FOMC / announcement-day drift:**
  - 1994–2010: the S&P averaged 34.6 bp on announcement days vs 2.6 bp on normal days (t=3.2).
  - 2011–26: it vanished (12.9 bp, t=0.6, then 5.0 bp, t=−0.1).
  - Decayed after publication. Failed.
- **Overnight vs daytime:** almost all gains come overnight, but trading in and out daily at 2 bp/day loses to buy-and-hold for SPY and QQQ since 2010. IWM is mixed. Failed after costs.

## Round: maximum growth (2026-12-03)

**The user's goal is the highest yearly return.** Scripts: `maxcagr.py`, `maxcombo.py`. All runs use the realistic simulation, 4 tranches and the oil filter.

| Setup | 2002–26 | 2002–13 | 2014–26 | Max DD | Worst single rebalance-date run |
|---|---|---|---|---|---|
| 2x funds @ 1.0x | 17.7% | 14.8% | 20.5% | 47% | 15.7% |
| 2x funds @ 1.5x | 23.8% | 19.9% | 27.4% | 67% | 18.6% |
| **2x funds @ 1.75x** | **26.3%** | 22.1% | 30.2% | 75% | 16.1% |
| 2x funds @ 2.0x | 28.2% | 24.0% | 32.2% | 83% | **−100% (wiped out)** |
| 3x funds @ 1.5x | 22.7% | 21.1% | 24.2% | 83% | **−100%** |

- **1.75x on 2x funds is the highest leverage where no rebalance schedule hits zero.** Above that, at least one schedule is wiped out in March 2020; only the 4-tranche split keeps the average alive.
- **Adding a BTC trend sleeve, 2015–26:**
  - 1.75x + 20% BTC: 38.9%/yr, DD 67%; 2022–26: 36.2%.
  - 1.75x + 30% BTC: 43.5%/yr, DD 62%; 2022–26: 34.4%.
  - Much of the BTC benefit comes from 2015–21.
- **Max-growth setup now reported weekly:** 2x funds @ 1.75x, 4 tranches, oil filter, plus a 20% BTC trend sleeve.
- **Margin:** the total exposure is often more than 3x the account. That exceeds a standard Reg-T margin account (2x), so it needs portfolio margin or index futures (e.g. Micro E-mini).

## Round: best return-to-drawdown with at least 20%/yr (2026-12-03)

Scripts: `ratio.py`, `ratio2.py`. The search covered 50 core configurations: leverage 1.0–2.0x, total-exposure cap (counting the leverage inside funds) of none/2/2.5/3/3.5x, and with or without a circuit breaker (−20% in 10 days → cash until the next rebalance). Each was run with a 0/10/20/30% BTC trend sleeve. All runs use the realistic sim, 4 tranches, 2x funds and the oil filter.

| Pick | 2015–26 CAGR / DD | 2022–26 CAGR / DD | Core alone 2002–26 |
|---|---|---|---|
| Best ratio: cap 2.0x + breaker + 30% BTC | 35.2% / 23% (ratio 1.52) | 20.7% / 20% | 15.9% / 27% |
| **Chosen: lev 1.5x, cap 2.5x, breaker, 30% BTC trend** | **37.1% / 25%** (1.46) | **23.6% / 23%** | 18.1% / 32% |
| Core only, best ≥20%: lev 1.75x, cap 3.5x, breaker | 2002–26: 20.5% / 41% | | |

- **Why cap 2.5x was chosen:** it clears 20% in the recent 2022–26 window with margin to spare, while cap 2.0x only just does.
- **The BTC sleeve does most of the work.** Its benefit relies on crypto's 2015–21 run, so it's a real but uncertain diversifier.
- **Breaker:** whipsawed on its own, but works well combined with the exposure cap.
- **Margin:** with 2x funds and the cap, account-level borrowing is usually about 1.3–1.8x, which fits a standard margin account.
- **Yearly results, chosen family (cap 2.0 shown):** 2015 +3%, 2016 +21%, 2017 +163%, 2018 −5%, 2019 +61%, 2020 +108%, 2021 +39%, 2022 −14%, 2023 +64%, 2024 +40%, 2025 +16%, 2026 YTD +9%.

## Round: self-generated ideas (2026-12-03)

Scripts: `ideas_core.py`, `ideas_sleeve.py`, `ideas_final.py`. These were Claude's own ideas, all run on the realistic daily sim with 4 tranches and 2x funds. Core ideas were judged on 2002–13 vs 2014–26; Bitcoin-sleeve ideas on 2015–20 vs 2021–26. An idea passes only if it improves both periods.

| Core idea | 2002–13 | 2014–26 | 2002–26 (ratio) | Verdict |
|---|---|---|---|---|
| Base (1.5x, cap 2.5x, breaker −20%/10d) | 13.8% / 26% | 22.2% / 32% | 18.1% / 32% (0.57) | — |
| Oil exit: all tranches leave immediately | 14.6% / 26% | 22.8% / 32% | 18.8% / 32% (0.59) | **pass** |
| Vol target 25% / 35% | 13.7 / 13.9% | 21.4 / 22.3% | 17.6 / 18.2% | fail / no change |
| Breaker −15% in 5d / −15% in 10d | 12.8 / 12.3% | 21.9 / 19.7% | 17.4 / 16.0% | fail (whipsaw) |
| Breaker −25% in 10d | 14.2% / 23% | 23.3% / 32% | 18.8% / 32% (0.58) | pass |
| Breaker −25% in 20d | 14.2% / 23% | 22.9% / 29% | 18.6% / 29% (0.65) | **pass** |
| **Combined: oil exit now + breaker −25%/20d** | **14.9% / 24%** | **23.6% / 29%** | **19.3% / 29% (0.67)** | **adopted** |

The breaker setting was picked from 6 variants, so there is some selection risk. Both neighbouring −25% settings also passed, so a looser breaker looks genuinely better than a tight one.

| BTC-sleeve idea (on new core) | 2015–20 | 2021–26 | 2015–26 (ratio) | Verdict |
|---|---|---|---|---|
| Baseline 30% BTC trend (20/50/100-day) | 49.0% / 25% | 28.1% / 23% | 38.3% / 25% (1.55) | kept |
| Sleeve size scaled by BTC volatility | 51.8% | 26.4% | 38.7% (1.57) | fail (worse recently) |
| 30% split BTC/ETH | 36.9% | 30.4% | 33.6% / 27% | fail |
| Faster trend (10/20/50) | 48.8% | 25.4% | 36.7% | fail |
| Slower trend (50/100/200) | 48.3% | 29.3% | 38.5% (1.52) | fail (mixed, no better ratio) |
| Rebalance only when off by >10 points | 49.8% | 27.7% | 38.4% (1.54) | fail (no real change) |
| Momentum tilt 20/40% toward the recent winner | 56.0% | 26.7% | 40.7% / 26% (1.58) | fail: wins the training period, loses the test period |
| 25% BTC trend + 10% gold trend | 41.4% / 23% | 26.4% / 20% | 33.7% / 23% (1.47) | fail (lower return and ratio) |

**New chosen setup** (70% new core + 30% BTC trend): **2015–26 38.3%/yr, worst drop 25%; 2022–26 25.3%/yr, worst drop 23%**. The old setup made 37.1% and 23.6%. Core alone: 2002–26 19.3%/29%, and 2022–26 27.5%. By year: 2015 0%, 2016 +21%, 2017 +172%, 2018 −7%, 2019 +69%, 2020 +111%, 2021 +43%, 2022 −14%, 2023 +74%, 2024 +44%, 2025 +19%, 2026 YTD +18%. The +18% in 2026 (vs +10% before) comes almost entirely from leaving immediately when the oil spike signal turned on.

## Round: what profitable day traders exploit (2026-12-04)

Scripts: `dt_universe.py`, `dt_fetch.py`, `dt_test.py`, `dt_check.py`, `dt_hourly.py`, `dt_swing.py`, `dt_overlay.py`. The data was daily OHLCV since 2000 for 1,481 stocks (current S&P 500, 400 and 600 members) plus 2 years of hourly bars for 10 ETFs. Costs were 5/10/20 bp per side for large/mid/small caps, doubled on gap days. Current index lists carry survivorship bias that favours buying dips, so the failures below are, if anything, flattered.

- **Data warning:** Yahoo's pre-2014 opening prices for small caps are unreliable. They show +4% average same-day gains on gap-downs every year, which is impossible. Any open→close result before 2014 is ignored.
- **Fade gap-downs (buy at the open, sell at the close):** small caps made about 1–2% per trade gross in 2014–18. Since 2019 it is about zero (2022 +0.1%, 2025 −0.5%, 2026 +0.1%) and loses after costs. Large caps lost in the test period. **Failed: competed away.**
- **Gap-and-go (buy gap-ups at the open):** lost heavily in every group and period. **Failed.**
- **Short gap-ups at the open:** lost in the test period. **Failed.**
- **"Stocks in play" (gap above 4% after a volume spike, trade with the gap):** lost everywhere. **Failed.**
- **1-day reversal (buy the biggest losers, hold 1 day) and the overnight version:** profitable in 2000–12 but lost in 2013–26 for large and small caps. **Failed: decayed.**
- **Intraday momentum (first hour predicts last half hour; Gao et al.):** tested on 2 years of hourly bars for SPY, QQQ, IWM, DIA, 4 sectors, TLT and GLD. Nothing was significant after costs. For SPY it slightly reversed (−1 bp/day, and −4.8 bp on big-move days). **Failed: gone.**
- **Earnings-style gap drift (gap above 5% on 3x volume, hold 5/20/60 days):** gap-ups and gap-downs did about the same afterwards, so there is no directional drift. The positive averages are survivorship and volatility bias. **Failed.**
- **RSI(2) dip-buying on index ETFs** (buy at the close when RSI(2) < 10 and price is above the 200-day average; sell at the first close above the 5-day average) **held up**:
  - On its own, while holding a position, it earned the equivalent of 26%/yr (SPY 2000–12) and 43%/yr (2013–26).
  - It is only invested about 12% of the time, so on its own it makes about 4%/yr with an 11% drawdown.
  - Its rule was published in 2008 and it still works out of sample.

| RSI(2) SPY as an overlay on the chosen system | 2015–20 | 2021–26 | 2015–26 (ratio) |
|---|---|---|---|
| Chosen system, no overlay | 49.1% / 25% | 28.1% / 23% | 38.3% / 25% (1.55) |
| **+ 0.5x of account in SPY on signals** | **50.2% / 26%** | **32.0% / 23%** | **40.9% / 26% (1.55)** |
| + 1.0x | 51.2% / 28% | 36.0% / 22% | 43.5% / 28% (1.53) |
| + 1.5x | 52.0% / 32% | 40.0% / 22% | 45.9% / 32% (1.45) |
| + QQQ 0.5x | 49.9% / 26% | 31.8% / 23% | 40.6% / 26% (1.58) |
| + SPY and QQQ 1.0x each | 51.7% / 34% | 43.5% / 24% | 47.6% / 34% (1.40) |
| Shuffled-timing null for the 1.0x overlay (200 runs) | | | median 39.4%, 95th pct 43.2% |

The overlay improves both periods and beats the shuffled-timing null. At 1.0x the margin over that null is thin (43.5% vs a 95th percentile of 43.2%). **Adopted as an optional add-on at 0.5x of account in SPY.** It adds about 2.6 points a year without hurting the ratio. It needs a check near the close every trading day, which `signals.py` now prints. Bigger sizes add return but raise drawdown and margin use.

**Bottom line:** the classic retail day-trading edges have been competed away since about 2014–2019, the same pattern the academic studies of day-trader losses describe. What survives is short-term dip-buying in index ETFs during uptrends, held for days rather than minutes.

## Round: short-term dip signals, mined systematically (2026-12-04)

Scripts: `etf_fetch.py`, `mr_lib.py`, `mr_scan.py`, `mr_overlay2.py`, `mr_ibs.py`, `mr_1530.py`, `dip_signals.py`. `mr_overlay.py`, `mr_robust.py` and `mr_alloc.py` contain the bug described below and are kept for the record. The test covered 14 dip signals × 28 ETFs (387 combos), with train ≤2012 and test 2013–26:
- RSI(2);
- IBS: where the close sits in the day's range, 0 = at the low;
- 3 down closes;
- lower Bollinger band;
- 10-day low;
- VIX spike;
- down Monday;
- VIX backwardation;
- weekly drop;
- combinations of the above.

- **37 combos passed both periods (t > 1.5 each) vs about 2 expected by chance.** Short-term dip-buying in stock ETFs is real. Bond, gold and commodity ETFs mostly did not pass.
- **BUG FOUND AND FIXED:** the first basket test scaled exposure using trades that only started at that day's close (a look-ahead). It reported a 49-signal basket making about 30%/yr standalone with an 8% DD, and "78%/yr" combined. With correct scaling the basket makes about 6%/yr since 2013 and fails as an overlay: it raises DD and does not beat its null. **Those numbers are withdrawn.**
- **Single signals on SPY/QQQ (0.5x overlay on the chosen system, judged against a shuffled-timing null):** 10 of the 14 train-selected candidates beat the null's 95th percentile and improved both 2015–20 and 2021–26.
- **QQQ IBS < 0.2, hold 1 day:** works at every threshold from 0.1 to 0.3. Its in-market edge was +13 to +33 bp/day in each of 2000–08, 2009–16 and 2017–26, so it is not decaying.
- **Deciding before the close is fine.** A signal computed from the 3:30pm (hourly bars, 2 years) or 3:50pm (5-min bars) price agrees with the true close signal 87–96% of the time. QQQ's next-day edge holds (+28 bp vs +8 bp on an average day).

| Overlay on chosen system (70 core / 30 BTC) | 2015–20 | 2021–26 | 2015–26 CAGR / DD (ratio) | Null 95th |
|---|---|---|---|---|
| None | 49.1% | 28.1% | 38.3% / 25% (1.55) | |
| RSI(2) SPY 0.5x (previous add-on) | 50.7% | 31.7% | 40.9% / 26% (1.55) | 40.5% |
| QQQ IBS < 0.2, 0.5x | 58.1% | 32.0% | 44.6% / 25% (1.78) | 41.8% |
| **All 15 index combos picked on TRAINING only, 0.1x each, cap 0.5x** (fully out of sample) | 52.7% | 33.4% | **42.8% / 26% (1.65)** | 42.0% |
| **Trio: RSI(2) SPY + IBS QQQ + Monday-down SPY, 0.5x each, cap 0.5x** | 60.7% | 33.5% | **46.6% / 25% (1.88)** | 42.7% |
| Trio, cap 1.0x | 64.0% | 36.2% | 49.6% / 26% (1.90) | 43.6% |

**Adopted: the trio at cap 0.5x** (`scripts/dip_signals.py`). It is simple and every part was train-selected. Choosing these 3 out of the 10 passing signals used test-period results, so **expect something closer to the fully out-of-sample 43%**. The add-on is in the market only about 15% of days. It needs a check at ~3:45pm ET every trading day, with trades at the close.

**Margin note:** the add-on adds up to 0.5x of exposure. If the core is fully invested and the broker's margin cannot fit it, skip the add-on that day.

## Round: batch 4–5, crypto dips, hedges, liquidity, funding rates (2026-12-04)

Scripts: `b4.py`, `b4b.py`, `b5.py`–`b5d.py`. All results are overlays on the chosen system plus the trio, judged on both periods and a shuffled-timing null.

- **BTC dip-buy (RSI(2) < 10 in uptrend, 0.25x):** 40.9%/DD24% vs 38.3%/25% without, beat the null, and stacked with the trio for 49.3%/26%. Its pre-2021 t-stats were only 0.5–1.2 and every ETH version failed. **Promising, not adopted.**
- **Mega-cap stock dips (IBS basket):** 44.7%/25% and beat the null, but the 10 names were chosen with hindsight (today's giants). **Rejected for bias.**
- **Short hedges** (short SPY/QQQ when IBS > 0.8/0.9 or RSI(2) > 90 in downtrends): none beat the null. **Failed.**
- **Hold dip buys overnight only (close → open):** worse than holding to the next close. **Failed.**
- **Industry 1-week reversal (FF 49):** t = 1.7 / 0.7 / 1.0 across eras, which is less than its costs. **Failed.**
- **Fed net liquidity** (balance sheet − TGA − RRP, rising over 4/13/26 weeks, used as a core filter): cut core returns from 18.5% to 3–7% in 2003–14. **Failed badly.**
- **VIX term-structure inversion → core to cash:** 2007–14 return fell from 23.6% to 13.8% and drawdown rose. **Failed.**
- **BTC funding rates (Binance perp, 2019+):** consistent pattern. When the 30-day funding rate is above 20–30%/yr (crowded longs) BTC lagged; when it is negative (fear), BTC did much better. As sleeve rules:
  - Cash when crowded (> 30%) gave ratio 1.63 vs a null 95th of 1.60.
  - +1x BTC when funding < 0 gave 43.1% (ratio 1.80) vs a null 95th of 43.1% (1.75).
  - **Borderline**, from few episodes. **Watch list, not adopted.**

## Audit: is it real? (2026-12-04)

Scripts: `verify_trio.py`, `audit_margin.py`, `crash_m.py`, `audit_full.py`.

- **Independent rebuild of the dip trio.** New code with explicit trade lists and Wilder RSI, run on the broker's own split-adjusted history as a second data source.
  - The two data sources agree on 99–100% of trade dates (SPY RSI2 150/151, QQQ IBS 842/848, Monday 387/388).
  - Results are the same on both and positive in both halves:

| Rule (broker data) | 2008–16 | 2017–26 |
|---|---|---|
| SPY RSI(2) | 62 trades, +34 bp avg, 66% wins, t=1.5 | 89 trades, +54 bp, 75% wins, t=3.6 |
| QQQ IBS < 0.2 | 416 trades, +22 bp (vs +5 bp avg day), t=2.7 | 432 trades, +30 bp (vs +8), t=3.5 |
| SPY Monday-down | 201 trades, +23 bp (vs +3), t=2.0 | 187 trades, +27 bp (vs +5), t=2.7 |

- **Look-ahead check of the oil filter:** the decision at each month-end uses WTI from 2 months earlier, which was already published. Clean.
- **Margin rate (previously T-bill + 0.5%, optimistic for retail):**

| Margin rate | Core 2002–26 | Core + BTC 2015–26 | + dip trio (2 bp/side) | + dip trio (10 bp/side) |
|---|---|---|---|---|
| T-bill + 0.5% | 19.3% / 29% | 38.3% / 25% | 46.6% / 25% | 39.8% / 29% |
| T-bill + 1.5% (IBKR-like) | 18.7% / 29% | 37.8% / 25% | 45.8% / 25% | 39.0% / 29% |
| T-bill + 3% | 17.7% / 30% | 36.8% / 25% | 44.5% / 25% | 37.8% / 29% |
| T-bill + 5% | 16.5% / 31% | 35.7% / 25% | 42.9% / 26% | 36.3% / 29% |
| T-bill + 8% (big-broker standard) | 14.7% / 34% | 34.1% / 25% | 40.6% / 26% | 34.1% / 30% |

- **Takeaways:**
  - Margin cost matters. Use the cheapest margin available (about T-bill + 1.5%).
  - The dip trio only pays when trades are cheap. It breaks even at about 12 bp per side. Use market-on-close orders on SPY/QQQ (spread about 0, $0 commission); never wide market orders.
  - **Realistic headline** (T-bill + 3%, cheap execution): about 37%/yr base and about 44%/yr with the trio in 2015–26, worst drop about 25%. The fully out-of-sample trio estimate (pre-registered combos) is a few points lower.
- **Not modelled:**
  - Taxes: almost all gains are short-term.
  - Margin accounts are not allowed in IRAs; there, the dip trio and 2x funds would need to fit without borrowing.
  - Brokers' higher maintenance margin on leveraged ETFs.
  - Hindsight in how the core's 31-strategy pool was assembled. The pool predates the out-of-sample split, but its ingredients come from well-known research.

## Round: batch 6, dip add-on refinements (2026-12-04)

Script: `b6.py`, `b6b.py`. Everything here assumes margin at T-bill + 3%. Base (core + BTC) is 36.8%/25%; base + trio on margin is 44.5%/25% (shuffled-timing null 95th: 40.3%).

- **Trio through 2x funds (real SSO/QLD returns, half the weight, no extra margin): 45.0% / 25%.** Slightly better than margin because there is no borrowing spread. **Adopted as the preferred way to run the add-on** (`dip_signals.py` updated).
- **VIX conditioning:** the trio's in-market edge is much larger when VIX is high, in both the training and test periods. For example, QQQ IBS earned +4/+27/+37 bp/day by VIX tercile in training and +14/+11/+65 in test.
  - Sizing up 1.5x when VIX > 20 gave 50.3% but the drawdown rose to 27%. With the training-tercile cutoff (VIX > 25) it gave 46.1% / 28%, a worse ratio.
  - Sizing down or skipping trades when VIX is low cut returns (43.2–44.4%), because low-VIX dips still pay.
  - **Not adopted.** Larger size on high-VIX dips is an optional way to trade more drawdown for more return.
- **SPY vs QQQ relative-value reversion** (60-day z-score > 1.5, long the laggard): −0.4%/yr in both eras. **Failed.**
- **RSI(2) exit variants** (RSI2 > 70, close above the prior high, 10-day average): none beat the current 5-day-average exit in both periods. **Failed; keep the current exit.**

## Round: batch 7, early-era check, overlap, calendar events (2026-12-04)

Script: `b7.py`.

- **Independent early era 1993–2007** (rules fixed, never fit on these years; QQQ only exists from 1999):

| Rule | In-market edge vs average day |
|---|---|
| SPY RSI(2) | +25.3 vs +4.5 bp/day (t=3.4) |
| SPY Monday-down | +16.6 vs +4.5 (t=1.8) |
| QQQ IBS | +21.5 vs +2.5 (t=1.8) |

  **All three trio rules hold in a third, independent era.** SPY and DIA IBS were also positive; MDY IBS was flat.
- **Overlap with the core:** the add-on earned its best returns (+16%/yr-equivalent) during the core's deepest drawdowns (20% or more), so it diversifies when it matters. Daily correlation on trade days is 0.62, since both are long stocks.
- **Calendar events on SPY:**
  - Pre-holiday: t=0.5 train / 0.9 test.
  - Jobs-report Friday: t=1.5 / 0.9.
  - Day before the jobs report: t=−0.7 / −1.8.
  - **All failed.**
- **IBS on tech-heavy ETFs:** QQQ, XLK and SMH show the largest test-period edges (+17 to +27 bp/day), consistent with the QQQ rule. Robustness only, not adopted (the broad basket failed earlier).
- **BTC day-of-week:** Monday +71 bp (t=3.3) in 2015–20 faded to t=1.2 in 2021–26. **Failed (decayed).**

## Round: batch 8, put/call ratio and SEC insider trading (2026-12-04)

Scripts: `b8.py`, `sec_fetch.py`, `b8b.py`. Data: CBOE equity and total put/call ratios (2006 to Oct 2019; the free history stops there), plus 1.27M SEC Form 4 open-market buy and sell filings (2006 to 2026Q1).

- **Put/call extremes (fear) → SPY next 5 days:** the direction is the same almost everywhere. For example, total P/C 10-day average with z > 1.5 earned +85 bp vs +11 bp in train and +95 vs +26 bp in test.
  - The 5-day windows overlap, which inflates t-stats about 2x; adjusted, most are around 1–2.
  - There is no free live data after 2019.
  - It mostly overlaps with the dip signals.
  - **Not adopted.**
- **Aggregate insider buy share → next-month SPY:** the sign flips between 2006–14 and 2015–26. **Failed.**
- **Stock cluster buys** (2 or more insiders buying within 10 days, S&P 1500 names; enter at the next day's close):

| Hold | 2006–14 excess vs SPY | Same-universe baseline | 2015–26 excess | Baseline |
|---|---|---|---|---|
| 20 days | +1.72% | +0.44% | +0.31% | +0.24% |
| 60 days | +4.60% | +1.23% | +1.84% | +0.48% |

  - The edge shrank sharply after 2014.
  - Medians are near zero, so the average comes from a few big winners.
  - Survivorship bias (today's members only) particularly flatters insider buying in distressed firms.
  - **Not adopted.** A real test needs delisted-stock data.

## Round: batch 9, Bitcoin on-chain data (2026-12-04)

Scripts: `b9.py`, `b9b.py`. Data: the Coin Metrics community API (BTC price from July 2010, plus MVRV, active addresses and hash rate).

- **The BTC trend sleeve in an untouched era (2011–14):** +601%/yr with a 68% drawdown vs buy-and-hold +471% / 93%.

| Era | Trend sleeve | Buy & hold |
|---|---|---|
| 2011–14 | +601% / 68% | +471% / 93% |
| 2015–18 | +97% / 50% | +84% / 84% |
| 2019–22 | +62% / 51% | +45% / 77% |
| 2023–26 | +34% / 30% | +39% / 53% |

  **The sleeve rule is confirmed out of sample:** much smaller drawdowns in every era, and a higher return in 3 of 4.
- **MVRV filters** (thresholds from 2011–18):
  - Cash when MVRV is above its training 80th/90th percentile cut returns heavily in every era. **Failed.**
  - Extra BTC when MVRV < 1 was mixed (worse in 2015–18). **Failed.**
- **Hash ribbons** (as a filter or a buy signal): **failed**.
- **Active addresses** (half size when the 30-day average is below the 365-day average): the sleeve's ratio improved in 3 of 4 eras. Inside the full system it scored 44.3% / 25% (ratio 1.78) vs 44.9% / 25% (1.79) without it, and a shuffled null's 95th percentile was 1.79. **Failed: no gain at portfolio level.**
- Current reading (Dec 3): MVRV 1.01, trend score 0, active addresses rising, hash ribbon in "capitulation".

## Round: before 2000, is it backed by history? (2026-12-04)

Scripts: `old.py`, `old2.py`. Data:
- S&P 500 daily closes from Dec 1927, with real highs and lows only from 1962.
- Nasdaq from 1971, with real highs and lows from 1984.
- Fama-French total market returns (dividends included) from 1926.

**Core idea (leverage + trend filter) has a century of support.** The test runs 2x the stock market when it is above its 200-day average, otherwise T-bills:

| Era | 2x with trend filter | Buy & hold 1x | 2x always |
|---|---|---|---|
| 1927–49 | **14.9% / DD 60%** | 4.8% / 84% | 2.9% / 98% |
| 1950–74 | **19.9% / 24%** | 9.3% / 48% | 12.4% / 78% |
| 1975–99 | **22.7% / 33%** | 17.4% / 33% | 24.7% / 60% |
| 2000–26 | 8.4% / 58% | 8.5% / 55% | 9.6% / 88% |

On its own the simple version stopped beating the market after 2000, which is why the core diversifies across 31 strategies. Earlier rounds also showed:
- Industry momentum and small value beat the market in all 4 eras since 1926.
- The oil filter worked in 1950–2001.

**The dip rules are a modern-era effect.** In-market edge vs the average day (S&P/Nasdaq index level):
- **RSI(2):** negative or flat in the 1950s–70s (t = −3.1 in the 1960s); positive from the 1990s (t = 3.0) and since 2000 (t = 2.1).
- **Monday-down:** positive in 1928–39 and the 1980s and since 2000; negative in 1950–79.
- **IBS < 0.2:** clearly negative before 2000 (S&P 1970s t = −5.9; Nasdaq 1980s–90s t = −4.5/−5.7); positive since 2000 (t = 3.5 / 2.2).
- Part of this is a measurement effect: pre-1990s index levels used stale component prices, which creates artificial day-to-day momentum. Also, the index was not tradable before futures (1982) and SPY (1993).
- The honest reading: these edges exist in today's ETF-driven market, have held since about 1990–2000, and **could fade the way they appeared**.

**Safety rule added: an off-switch.** Trade a dip rule only while its trailing 3-year excess is positive. Tested across 1930–2026 on the S&P (excess %/yr, raw → with switch):
- RSI(2) in 1950–69: −2.7 → −0.5.
- Monday-down in 1950–69: −3.0 → −0.2.
- IBS in 1970–89: −6.5 → never switched on.
- In good decades it keeps most of the gain (e.g. IBS 2010–26: +5.3 → +4.9).

Now in `dip_signals.py`. As of 2026-12-04: RSI(2) ON (+21% trailing), QQQ IBS ON (+24%), **Monday-down OFF (−4% over the last 3 years)**.

## Round: batch 10, how much does the core depend on its hand-built pool? (2026-12-04)

Script: `b10.py`. Settings: realistic margin T-bill + 3%, chosen settings, one rebalance schedule.

| Run | 2002–13 CAGR / DD | 2014–26 CAGR / DD |
|---|---|---|
| Full 31-stream pool | 15.1% / 25% | 23.3% / 34% |
| 20 random HALF pools: median [10th–90th pct] | 15.4% [14.1–16.8] / 23% | 19.9% [16.5–23.8] / 31% |
| 20 runs with RANDOM top-5 picks instead of 3-month momentum | 11.9% [11.1–13.0] | 17.9% [16.2–19.5] |

- **Momentum selection is real:** it beat random picks in 20/20 runs in both periods, by about +3 and +5 points a year.
- **The core is not fragile:** every random half-pool still made at least about 14% (2002–13) and about 16% (2014–26, 10th percentile).
- **The full pool is optimistic for 2014–26.** It sits near the 90th percentile of random half-pools, so roughly **3 points a year of the recent core return may come from hindsight in building the pool**. A fairer expectation for the core is about 20%/yr, not 23%.
- **Overlap note:** the pool already contains a "Bitcoin (GBTC) trend" stream and an "SPY RSI2 dip-buy" stream. The BTC sleeve and the RSI(2) add-on therefore add more of things the core already holds a little of.

## Round: batch 11, a conservative realistic expectation (2026-12-04)

Scripts: `b11.py`, `b11b.py`. All runs use margin at T-bill + 3%, the dip trio via SSO/QLD with the 3-year off-switch, and (C) the core cut by 3%/yr for the hindsight found in batch 10.

| Setup | 2015–26 | 2021–26 | Worst year |
|---|---|---|---|
| A. As backtested | 45.0% / DD 25% | 32.1% / 25% | −18% |
| B. + off-switch | 44.2% / 25% | 31.7% / 25% | −18% |
| **C. B with the core haircut** | **41.2% / 26%** | **28.9% / 26%** | −19% |
| C without the BTC edge (sleeve earns T-bills) | 19.9% / 25% | | |
| SPY buy & hold | 13.1% / 34% | 13.6% / 24% | −18% |

**Monte Carlo** (10,000 five-year paths, 12-month blocks of real monthly returns; $10,000 start):

| Scenario | 10th pct | Median | 90th pct | Drop > 30% | Drop > 40% |
|---|---|---|---|---|---|
| C, resampling 2015–26 (includes BTC's 2017/2020 manias, optimistic) | $25,157 | $62,984 | $177,263 | 6% | 0% |
| **C, resampling 2021–26 only** | $17,413 | **$32,953 (~27%/yr)** | $59,667 | 10% | 1% |
| **C with no BTC edge** | $14,725 | **$26,358 (~21%/yr)** | $49,135 | 4% | 0% |
| Core alone 2002–26 incl. 2008 (haircut) | $11,736 | $20,081 (~15%/yr) | $35,822 | 10% | 2% |
| SPY 2002–26 | $10,287 | $17,107 (~11%/yr) | $24,253 | 24% | 16% |

**Honest expectation: roughly 20–30%/yr, not 44%.** The upper part of the backtest comes from Bitcoin's early manias. Even if the BTC edge disappears, the rest still makes about 20%. A losing calendar year within any 5 years is likely (56–74% of paths). Twelve-month blocks understate long drawdowns, so real drops can be bigger than shown.

## Round: batch 12, a version with NO margin (2026-12-04)

Scripts: `crash_nm.py` (MAXTOT caps account exposure; 1.0 = no borrowing, leverage only inside 2x funds), `b12.py`, `b12b.py`. This version suits cash accounts, IRAs and small accounts.

- **Core without margin:** 11.7%/yr with a 26% drawdown (2002–26), vs 17.7% / 30% with margin at T-bill + 3%. Most core streams are 1x, so leverage has to come from borrowing.
- **Whole account without margin** (monthly rebalanced). The "dip reserve" is cash that goes into SSO/QLD when a trio rule fires, with the off-switch on.

| No-margin mix | 2015–26 | 2021–26 | Worst year |
|---|---|---|---|
| 70% core / 30% BTC | 30.5% / DD 23% | 20.6% / 19% | −13% |
| **60% core / 25% BTC / 15% dip reserve** | **30.5% / 18%** | **20.9% / 18%** | −13% |
| 55 / 30 / 15 | 33.3% / 21% | 21.4% / 21% | −15% |
| 50 / 30 / 20 | 34.2% / 22% | 21.7% / 22% | −16% |
| 55 / 30 / 15, core cut 3%/yr | 31.2% / 22% | 19.4% / 22% | −16% |
| *With margin: 70 / 30 + trio (reference)* | *44.2% / 25%* | *31.7% / 25%* | *−18%* |

**For a small or beginner account, the no-margin 60/25/15 mix has the best ratio (about 30% / 18%), at about 20% a year recently.** Margin adds about 10 points a year in the backtest, at the cost of bigger drops, borrowing risk and margin calls.

## Round: batch 13, improving the no-margin version (2026-12-04)

Scripts: `b13.py`, `b13b.py`.

- **Core with 1x streams swapped for 2x funds** (SSO, QLD, UBT, UGL, EFO, EET, UWM, URE, ROM, etc.; no margin, account exposure ≤ 1.0x):

| No-margin core | 2002–13 | 2014–26 | 2002–26 |
|---|---|---|---|
| As batch 12 (1x streams) | 9.6% / DD 13% | 13.8% / 26% | 11.7% / 26% |
| Trend/allocation streams → 2x funds | 11.5% / 17% | 15.1% / 27% | 13.4% / 27% |
| **All 1x streams (except BTC) → 2x funds** | **12.2% / 20%** | **16.2% / 28%** | **14.3% / 28%** |

  Chosen on 2002–13 return, it also wins in 2014–26. Inside the whole-account mixes it raised returns in both 2015–20 and 2021–26 in all 12 weight pairings. **Adopted for the no-margin version.** Caveat: several of those 2x funds (EFO, EET, URE, UGL) trade thinly with wider spreads than modelled.
- **Weight lesson: do not optimise the BTC weight on the past.** The mix with the best 2015–20 ratio (35% BTC) ranked 23rd of 24 in 2021–26, because 2015–20 rewards BTC's manias. Keep a moderate weight.
- **Recommended no-margin mix: 60% 2x-fund core / 25% BTC trend / 15% dip reserve.**
  - 2015–20: 42.5% / DD 18.5%.
  - 2021–26: **22.7% / 18.5%**.
  - 2015–26: **32.3% / 18.5%**.
  - The 1x-core version scored 30.5% / 18% (2015–26) and 20.9% (2021–26).

## Round: batch 14, making the no-margin version usable + why recent years look so good (2026-12-04)

Scripts: `b14.py`, `b14b.py`, `b14c.py`, `liq.py`, `why_recent.py`, `check_sh.py`, `stream_holdings.py`; `signals.py` gains `NOMARGIN=1`.

**1. Why 2015–26 looks better than earlier years (a fair worry):**

| CAGR | 2015–17 | 2018–20 | 2021–23 | 2024–26 |
|---|---|---|---|---|
| SPY | 11.3% | 14.0% | 10.0% | 17.4% |
| BTC trend sleeve | **181%** | 66% | 25% | 23% |
| Core (2x funds, no margin) | 4.3% | 22.7% | 18.4% | 20.8% |
| Mix 60/25/15 | 41.2% | 43.8% | 21.9% | 23.5% |
| Same mix, BTC → T-bills | 4.2% | 24.2% | 14.3% | 17.8% |

- Most of the extra comes from **Bitcoin's one-time growth from a small asset into a large one**. That edge has shrunk every period: 181% → 66% → 25% → 23%.
- The rest comes from a **strong US stock market**: SPY made about 13%/yr since 2009, against a long-run average of about 10%.
- Rates were near zero until 2022, so leverage was cheap.
- The **dip rules only work since about 1990**; their best stretch, 2018–20, was mostly the COVID crash and rebound.
- Core minus SPY by period: +2, −7, +9, +8, +3 points. The edge is real but uneven.
- In a bad decade (2002–13, SPY about 5%/yr) the no-margin core still made about 12%/yr.
- **Planning numbers:**
  - A normal decade: about 15–22%/yr.
  - A bad decade with no BTC boom: about 10%/yr.
  - The 2015–20 figures should not be used for planning.

**2. Liquidity of the 2x funds** (Yahoo 3-month median dollar volume; live bid/ask 2026-12-04 midday):
- **Fine:** SSO (3bp, $250M/day), QLD (3bp, $417M), UGL (6bp, $121M), UWM (9bp, $18M), DIG (12bp), UYG (13bp), ROM (15bp), RXL (16bp), UCC (17bp), URE (19bp).
- **Too thin:** UBT (28bp, $1M/day), UST (25bp), EFO (**109bp**), EET (33bp), UXI (78bp), UGE (44bp), UPW (40bp), UYM (36bp).
- **Re-test with thin streams kept in the 1x fund:**
  - Core 2002–26: **13.6%/DD 28%**, against 14.3%/28% with every stream in a 2x fund. Most of that 0.7-point gap would be lost to the thin funds' spreads anyway.
  - 60/25/15 mix: 2021–26 **22.6%/DD 18%**; 2015–26 31.9%/18%.
  - **Adopted** (liquid 2x funds only).

**3. `NOMARGIN=1 python3 scripts/signals.py`** prints ticker-level holdings for 60% core / 25% BTC trend / 15% dip reserve:
- The core uses at most 100% of its sleeve.
- Each stream's current position comes from `stream_holdings.py`.
- **Check:** applying those positions to the next day's returns reproduces every stream's backtest return on 250/250 days. Mismatches equal exactly the 0.10% trade cost on entry and exit days.
- Status today: the oil filter is on (+52% y/y), so the core is in T-bills. BTC is below all three averages, so that sleeve is in T-bills too. Only the dip reserve is live (QQQ IBS fired today; off-switch ON).

**4. New idea: credit-spread risk filter. REJECTED.**
- The rule: move the core to T-bills when the Moody's Baa−10y spread (FRED BAA10Y, daily since 1986) is above its n-day average by more than k.
- No setting improved the core's return/drawdown in **training (2002–13)**; the best was 0.57, below the unfiltered 0.60.
- The setting picked on training improved the **test (2014–26)**: 16.0%/DD 23% vs 15.7%/28%. It also beat 98% of shuffled-timing nulls over 2002–26.
- But in the **independent era 1987–2001** (real S&P 500), every setting made it worse:
  - 2x S&P: 17.4%/DD 65% vs 19.0%/63% plain.
  - One setting cut 27.7% to 10.7%.
- Spreads did not warn before the 1987 crash. Not adopted.

## Round: batch 15, pushing the no-margin return higher (2026-12-04)

Scripts: `b15.py`, `b15b.py`; `signals.py` gains `BOOST=1` (with `NOMARGIN=1`).

**Lever: hold the SPY/QQQ strategy streams in 3x funds (UPRO, TQQQ; TMF for HFEA's bond leg) instead of 2x.** These funds are very liquid. No margin is used. Other streams are unchanged (liquid 2x or 1x), and the leverage-inside-funds cap is 2.5.

| No-margin core | 2002–13 | 2014–26 | 2002–26 | worst year |
|---|---|---|---|---|
| Baseline (batch 14) | 11.4% / DD 19% | 15.7% / 28% | 13.6% / 28% | −13% |
| **3x SPY/QQQ, cap 2.5** | **14.1% / 25%** | **18.5% / 29%** | **16.4% / 29%** | −16% |
| 3x SPY/QQQ, cap 2.0 | 12.3% / 22% | 17.0% / 30% | 14.7% / 30% | −14% |
| Same, breaker −20% in 20 days | 13.5% / 25% | 15.9% / 30% | 14.7% / 30% | −16% |

- **Whole account, 60% core / 25% BTC / 15% dip:**
  - 2021–26: **24.1% / DD 19%** (baseline 22.6% / 18%).
  - 2015–26: 33.8% / 20%.
  - If BTC earns only T-bills, 2021–26 is 17.3% (baseline 15.9%).
- **Bad-decade estimate** (2002–13 core, BTC and dip sleeves earning only T-bills): about 9–10%/yr, against about 8% for the baseline.
- **History (S&P since 1929, trend filter):** 3x beats 2x on return in 4 of 5 eras. The exception is 1929–49, with 5.6% vs 6.6% and a 93% vs 79% drawdown. 3x's drawdowns are always deeper.
- **The hidden cost: a one-day crash.**
  - The core's sensitivity to SPY is 0.60 on average, and about 2.4 at the 95th percentile of exposure (2x core: 0.47 / 1.9).
  - A 1987-style −20% day would cost about **48% of the core (~29% of the account)** at high exposure, against ~38% (~23%) for the 2x core.
  - The trend filter and breaker cannot act within one day.
- **Weight check:** more BTC only helps because of 2015–20. In 2021–26, 60/25/15, 70/20/10 and 75/25/0 all land within 0.5 points. Keep 60/25/15.
- **Decision:** offered as an option, `BOOST=1`, not the default. About +1.5 to +2.8 points per year, at the cost of a deeper loss in a rare overnight crash.

## Round: batch 16, bad-decade stress + looking for a BTC replacement (2026-12-04)

Scripts: `b16.py`, `b16b.py`.

**1. If Bitcoin's edge disappears** (BTC sleeve and dip reserve earn only T-bills; 2000–01 spliced with a 2x S&P trend proxy):

| No-margin mix 60/25/15, BTC = T-bills | 2000–13 | 2000–26 | rolling 5y median | rolling 5y ≥ 20%/yr | rolling 10y ≥ 20%/yr |
|---|---|---|---|---|---|
| Normal | 6.7% / DD 13% | 8.4% / 18% | 8.3% | 0% | 0% |
| BOOST | 8.1% / 16% | 10.0% / 18% | 10.6% | 1% | 0% |
| Core alone (100% core), normal | — | — | 13.1% | 22% | 4% |
| Core alone, BOOST | — | — | 16.8% | 38% | 9% |

- Honest conclusion: **without a working BTC sleeve, the no-margin version does not reach 20%/yr over long stretches.**
- If BTC stops working, move its 25% into the core rather than leave it in cash. That gives roughly 13–17%/yr typical.
- Reaching 20% long-run needs a working BTC sleeve or margin. The margin core is 17.7%/yr since 2002 at T-bill+3%.

**2. Replacement candidate: long-only momentum (top decile of US stocks by 12-2 month return, Fama-French) with a 10-month trend filter, as a 25% sleeve. REJECTED.**

| Era | 75% 2x-core proxy / 25% T-bills | 75% core / 25% momentum |
|---|---|---|
| 1927–49 | 5.6% / DD 64% | 6.3% / 71% |
| 1950–74 | 13.7% / 25% | 16.3% / 29% |
| 1975–99 | 13.1% / 46% | 15.8% / 54% |
| 2000–13 | 9.3% / 30% | 10.7% / 37% |
| 2014–26 | 13.4% / 19% | 16.0% / 26% |

- It adds return in every era, but drawdown rises in proportion. Return/drawdown is equal or worse, so it is just more stock exposure, not a diversifier.
- Paper decile returns also leave out momentum's heavy turnover costs, and the tradable ETF (MTUM) already failed in 2014–26 (batch 4).
- With commodity, currency, managed-futures, gold and factor-ETF trend also rejected earlier, **no BTC-like diversifier has been found**.

## Round: batch 17, can a margin version reach 20%/yr without Bitcoin? (2026-12-04)

Scripts: `b17.py`, `b17b.py`. Settings: margin at T-bill+3%, breaker −25% in 20 days, immediate oil exit, 4 tranches.

Core alone, 2002–26 (as if BTC's edge were gone and its 30% moved into the core):

| Setting | 2002–13 | 2014–26 | 2002–26 | worst yr | 5y median / P(≥20%) | 10y P(≥20%) | −20% day, high exposure |
|---|---|---|---|---|---|---|---|
| **Current margin core (1.5x, cap 2.5)** | 13.6% / DD 26% | **21.7% / 30%** | **17.7% / 30%** | −17% | 17.8% / 44% | 41% | −52% of core |
| + BOOST, 1.5x, cap 2.5 | 14.5% / 28% | 19.8% / 30% | 17.2% / 30% | −19% | 18.9% / 45% | 29% | −50% |
| + BOOST, 1.5x, cap 3.0 | 16.4% / 33% | 19.0% / 39% | 17.7% / 39% | −23% | 20.9% / 53% | 47% | −60% |
| + BOOST, 1.25x, cap 3.0 | 16.2% / 33% | 17.7% / 39% | 17.0% / 39% | −23% | 20.0% / 50% | 34% | −60% |

- **With margin, BOOST does not help.** The exposure cap already binds, so 3x funds only add risk unless the cap is raised. The cap-3.0 version reaches a 5y median of about 21%, but drawdown rises from 30% to 39% and the crash-day loss to about 60% of the core.
- **Bad case, 70% core / 30% BTC sleeve in T-bills:** about 13%/yr, 5y median 13–15%, ≥20% in 11–26% of 5y windows.
- **Pre-2000, S&P + 200d trend, all leverage financed at T-bill+3%:**

  | Era | 1x | 2x | 3x |
  |---|---|---|---|
  | 1929–49 | 4.8% / DD 52% | 5.0% / 80% | 2.0% / 94% |
  | 1950–74 | 10.2% / 14% | 18.3% / 26% | 26.1% / 37% |
  | 1975–99 | 12.5% / 17% | 21.9% / 33% | 30.4% / 47% |
  | 2000–13 | 3.9% / 26% | 4.7% / 47% | 4.2% / 64% |

  Leverage pays in good eras and does nothing (or hurts) in bad ones.
- **Verdict:** no setting reliably clears 20%/yr without Bitcoin and with an acceptable drawdown.
  - The best balance remains the **current margin core: about 17–18%/yr long-run, 20%+ in roughly 4 of 10 five-year windows, worst drop about 30%.**
  - Reaching 20% consistently depends on the BTC sleeve continuing to work, or on accepting about 40% drawdowns.

## Round: batch 18, oil-filter audit (2026-12-04)

Scripts: `b18.py` (S&P since 1950, monthly), `b18b.py` (inside the real margin core). Rule: cash when monthly WTI, known with a 2-month lag, is more than 25% above a year earlier.

- **23 spells since 1950; only 39% of them helped.** The value comes from a few big ones:
  - 1974–75: +9 points vs staying in.
  - 1987: +10.
  - **2007-12 to 2008-12: +58.**

  Most spells cost a little, and two cost a lot: 1979–80 (−23) and 1990–91 (−20). It behaves like insurance.
- **On the S&P alone (1950–2026):**
  - 11.5%/DD 33% vs 12.1%/DD 50% plain. A small return cost buys a much smaller worst drop.
  - Without the 2008 spell, the drawdown would be back to 50%. Without 1974 or 1999–2001 it would be about 43%.
  - With the same spells at random dates, it beats 99% of random timings on return and 100% on drawdown.
- **By decade:**
  - Helped in the 1970s, 2000s and 2010s.
  - Cost return in the 1980s (−2.0 points) and 1990s (−5.0).
  - Flat in the 2020s.
- **Inside the real margin core (2002–26):**

  | | 2002–13 | 2014–26 | 2002–26 | months out |
  |---|---|---|---|---|
  | **Oil filter (current)** | 13.6% / DD 26% | 21.7% / 30% | **17.7% / 30%** | 32% |
  | Pre-registered alternative: oil spike AND SPY below 10-month avg | 14.8% / 29% | 19.2% / 32% | 17.1% / 32% | 12% |
  | No oil filter | 14.1% / 43% | 17.8% / 41% | 16.0% / 43% | 0% |

  The alternative won 1950–99 on the S&P, but in the core it is worse in 2014–26 and overall. **Not adopted; keep the current filter.**
- **The current spell** (Sep 2026 WTI +52% y/y; the S&P is 0.9% below its 10-month average, so the alternative would also be out):
  - Past spells lasted 1–18 months, median 5.
  - It ends when lagged oil y/y falls below +25%.
  - History says most spells cost a little, and a few avoid a crash; there is no way to know which kind this is.

## Round: batch 19, is it practical for real money? Taxes, trade counts, account type (2026-12-04)

Script: `b19.py`. **Illustrative only, not tax advice.**
- US federal only; state tax ignored.
- Nearly all gains are short-term, because positions rarely last a year. Gains are taxed yearly at the ordinary rate, with losses carried forward.
- Wash-sale rules are ignored, which makes the taxable estimates slightly optimistic.

| 2015–26 CAGR | pre-tax | IRA / Roth (no margin allowed) | taxable, 24% | taxable, 32% | taxable, 32% with 30% of gains long-term |
|---|---|---|---|---|---|
| Margin: 70 core / 30 BTC + dip trio | 44.2% | n/a | 34.7% | 31.5% | 33.5% |
| No-margin 60/25/15 | 31.9% | **31.9%** | 24.9% | 22.5% | 24.0% |
| No-margin BOOST 60/25/15 | 33.8% | **33.8%** | 26.4% | 23.9% | 25.5% |
| Margin core only (BTC edge gone) | 21.8% | n/a | 16.8% | 15.2% | 16.2% |
| SPY buy & hold (15% long-term, sold at end) | 13.1% | 13.1% | 11.7% | 11.7% | 12.9% if never sold |

- **More realistic recent period (2021–26), no-margin:** 22.6% pre-tax, or about **15.5% in a taxable account at 32%**. BOOST: 24.1% → 16.5%.
- Taxes take roughly a quarter to a third of the gains. The system still beats SPY after tax, but by much less.
- **Practical takeaway: the no-margin version belongs in a tax-advantaged account (IRA/Roth), where it keeps all of its return.**
  - Margin is not allowed in IRAs.
  - Some brokers restrict leveraged ETFs or crypto ETFs in retirement accounts: check yours.
  - Annual contribution limits apply.
- **Trading load:**
  - Dip rules: about 76 round trips/yr (A 9, B 49, C 18; C is currently off), about 150 orders.
  - BTC sleeve: about 61 size changes/yr. The 1/3 steps switch often; the 0.2% cost per change is already in the backtest.
  - SPY 200-day trend: about 5 flips/yr.
  - Core weekly tranche rebalances: about 20–40 orders/month.
  - **Total: roughly 25–45 orders per month.**
- **Account size:**
  - The smallest core positions are about 0.2% of the account ($20 at $10k), so fractional shares are needed below about $25k.
  - Commissions are $0 at most brokers; spreads are already modelled.
  - Next step: check whether a simplified core with fewer, larger positions keeps the results.

## Round: batch 20, simpler to run (2026-12-04)

Scripts: `b20.py` (core variants via `crash_nm_v.py` with a pluggable weight rule), `b20b.py` (BTC sleeve), `b20c.py` (mix). Settings: no margin, liquid 2x funds, tranches, breaker, oil exit. All rules were pre-registered before seeing results.

| No-margin core | 2002–13 | 2014–26 | 2002–26 |
|---|---|---|---|
| Base (31 streams, 15+ tickers) | 11.4% / DD 19% | 15.7% / 28% | 13.6% / 28% |
| (a) drop positions < 1% of account, re-spread | 11.4% / 19% | 16.6% / 27% | 14.1% / 27% |
| **(b) SIMPLE: top-5 streams (10% each) + SPY & QQQ 200d trend (25% each)** | **12.5% / 21%** | **19.2% / 30%** | **15.9% / 30%** |
| (b') top-5 only | 12.3% / 24% | 15.9% / 33% | 14.2% / 33% |

- **SIMPLE (about 8 tickers) earns more than the full core in both periods**, with about 2 points more drawdown.
  - In the 60/25/15 mix: 2021–26 **24.9% / DD 18%** (base 22.6% / 18%); 2015–26 34.4% / 19%.
  - Core 5y median 16.2% (base 14.5%).
  - The trade-off is the same as BOOST: more US large-cap concentration. A −20% day at high exposure costs about 47% of the core (base 38%).
  - Added as **`SIMPLE=1 NOMARGIN=1 signals.py`**. Recommended for small accounts that find 15+ positions impractical. Not yet tested combined with BOOST or margin.
- **Folding all SPY-based streams into one SSO line and QQQ-based into one QLD** is pure bookkeeping: identical returns, fewer orders. The signals output already does this.
- **BTC sleeve whipsaw: a 2% band** (switch on above MA+2%, off below MA−2%):

  | BTC sleeve | 2015–20 | 2021–26 | changes/yr |
  |---|---|---|---|
  | Daily, current | 115.6% / DD 49% | 23.1% / 50% | 58–63 |
  | Band 1% | 114.4% / 55% | 28.9% / 48% | 35–37 |
  | Band 2% | 113.8% / 54% | 29.4% / 48% | 27–28 |
  | Band 3% | 113.7% / 58% | 24.7% / 49% | 22–25 |
  | Band 5% | 110.7% / 61% | 22.6% / 50% | 18–19 |
  | Weekly checks | 138.6% / 57% | 19.2% / 44% | 21–22 |

  - Bands halve the trading. They give a deeper 2015–20 drawdown and a better 2021–26 return, which fails "improve both periods".
  - **Optional convenience only (2% band): about 28 changes/yr instead of about 60, with similar results.** Weekly checks are inconsistent; rejected.

## Round: batch 21, SIMPLE robustness and combinations (2026-12-04)

Scripts: `b21a.py` (no margin), `b21b.py` (margin), `b21c.py` (mixes), `b21_common.py`, `crash_nm_v7.py`, `crash_m_v7.py`.

**Robustness of SIMPLE (no-margin core). Not a knife-edge:**

| Variant | 2002–13 | 2014–26 | 2002–26 |
|---|---|---|---|
| Top-5 at 10% + SPY/QQQ legs 25% (adopted) | 12.5% / DD 21% | 19.2% / 30% | 15.9% / 30% |
| Top-5 at 8% + legs 30% | 12.5% / 20% | 19.5% / 30% | 16.1% / 30% |
| Top-5 at 12% + legs 20% | 12.5% / 22% | 18.8% / 30% | 15.7% / 30% |
| Top-3 + legs 25% | 12.8% / 21% | 19.8% / 30% | 16.4% / 30% |
| Top-7 + legs 25% | 12.5% / 19% | 19.0% / 30% | 15.8% / 30% |

All variants fall within 15.7–16.4%/yr with the same drawdown. The base full core was 13.6% / 28%.

**Combinations:**

| Version | core 2002–13 | core 2014–26 | core 2002–26 | mix 2021–26 | core worst yr | core 5y median / P(≥20%) | −20% day, high exposure |
|---|---|---|---|---|---|---|---|
| **SIMPLE, no margin (60/25/15)** | 12.5% / 21% | 19.2% / 30% | 15.9% / 30% | **24.9% / DD 18%** | −14% | 16.2% / 38% | −47% of core |
| SIMPLE + BOOST, no margin | 15.0% / 26% | 21.1% / 36% | 18.1% / 36% | 25.7% / 23% | −18% | 19.4% / 47% | −57% |
| Margin core, current | 13.6% / 26% | 21.7% / 30% | 17.7% / 30% | — | −17% | 17.8% / 44% | −52% |
| Margin SIMPLE | 13.3% / 29% | 21.0% / 38% | 17.2% / 38% | — | — | — | — |

- **SIMPLE + BOOST:** +0.8 points/yr in the mix for +5 points of drawdown. A poor trade; not recommended.
- **SIMPLE with margin is worse than the current margin core.** Rejected; the margin version keeps the full 31-stream core.
- **Recommended no-margin setup: SIMPLE, without BOOST** (`SIMPLE=1 NOMARGIN=1 signals.py`).

## Round: batch 22, is SIMPLE backed before 2000? (2026-12-04)

Script: `b22.py`.

**Proxy construction:**
- **Pool:** 18 streams, each a hypothetical 2x daily-reset fund with its own 10-month trend filter. They are the 10 Fama-French industries, 4 size/value corners, the momentum top decile, the market (trend and buy-and-hold), and S&P and Nasdaq with 200-day trend.
- **Legs:** the S&P 500 (since 1928) and the Nasdaq Composite (since 1971) stand in for SPY and QQQ. Before 1971 both legs use the S&P.
- **Rules:** oil filter (1947+), breaker −25% in 20 days, monthly rebalance, 0.1% cost per weight change.

| Era | S&P buy & hold | FULL proxy (EW half + top-5 half) | SIMPLE proxy (top-5 + S&P/Nasdaq legs) |
|---|---|---|---|
| 1929–49 | 1.5% / DD 85% | **15.4% / 60%** | 12.1% / 66% |
| 1950–74 | 9.5% / 45% | **23.1% / 33%** | 21.8% / 31% |
| 1975–99 | 17.0% / 33% | 23.7% / 32% | 23.8% / 34% |
| 2000–13 | 5.3% / 55% | 13.2% / 24% | 12.7% / 23% |
| 2014–26 | 15.8% / 34% | 15.1% / 34% | **20.3% / 31%** |

- **Honest answer: SIMPLE's extra return over the full pool is a 2014–26 effect.** It is the decade when US large-cap tech led.
  - Before 2014, the diversified full pool did as well or better: −3.3 points in 1929–49, −1.3 in 1950–74, about even in 1975–2013.
  - In the real-ETF backtest SIMPLE also won 2002–13 (+1.1), but the proxy does not confirm that.
- **Both versions beat the S&P by a wide margin in every era.** The core idea (trend-filtered 2x streams with momentum selection, oil filter and breaker) is backed back to 1929.
- **Decision:**
  - Keep SIMPLE as the practical no-margin choice (about 8 tickers), but **plan on FULL-like returns**: about 13–16%/yr for the core, not SIMPLE's 2014–26 premium.
  - SIMPLE is more exposed to one market (US large caps) leading or lagging.

## Round: batch 23, a HYBRID core (2026-12-04). REJECTED

Scripts: `b23.py` (real no-margin simulator), `b22.py` (pre-2000 proxy, now with a hybrid column).

**HYBRID:** top-5 at 10% each + S&P 200d trend leg 25% + an equal-weight leg 25% across the 7 liquid trend streams (SPY, QQQ, GLD, IWM, VNQ, XLK, sector-momentum-filter). About 10 tickers. In the proxy, the equal-weight leg spans the whole pool.

| | 2002–13 | 2014–26 | 2002–26 |
|---|---|---|---|
| FULL (31 streams) | 11.4% / DD 19% | 15.7% / 28% | 13.6% / 28% |
| SIMPLE | 12.5% / 21% | **19.2% / 30%** | 15.9% / 30% |
| HYBRID | 12.4% / 19% | 16.2% / 27% | 14.4% / 27% |

| Proxy | 1929–49 | 1950–74 | 1975–99 | 2000–13 | 2014–26 |
|---|---|---|---|---|---|
| FULL | **15.4%** | **23.1%** | 23.7% | 13.2% | 15.1% |
| SIMPLE | 12.1% | 21.8% | 23.8% | 12.7% | 20.3% |
| HYBRID | 12.7% | 22.3% | 23.4% | 13.0% | 17.3% |

- It fails both pre-registered tests:
  - It keeps only about a third of SIMPLE's 2014–26 gain.
  - It is still below FULL in 1929–74.
- The dividing line is the S&P/Nasdaq leg. Concentration in US large caps won 2014–26 and lost 1929–74. **There is no simplification that is both simple and era-proof.**
- **The choice stays a trade-off:**
  - SIMPLE: practical, concentrated in US large caps.
  - FULL: diversified, 15+ tickers. History favours it.
  - Either way, plan on FULL-like returns.

## Round: batch 24, selling S&P puts (volatility risk premium) (2026-12-04). REJECTED

Scripts: `b24.py`, `b24b.py`. Data: CBOE PutWrite (PUT) and BuyWrite (BXM) index files; CBOE's free daily history starts in 2007, so no pre-2000 test is possible.

| | S&P total return | PUT (sell 1-month ATM puts, cash-secured) | BXM (buy-write) |
|---|---|---|---|
| 2007–13 | 5.8% / DD 56% | 5.8% / 37% | 3.6% / 40% |
| 2014–26 | 13.4% / 34% | 7.8% / 29% | 7.2% / 30% |
| 2007–26 | 10.6% / 56% | 7.1% / 37% | 5.9% / 40% |

- **Crashes:**

  | | S&P | PUT |
  |---|---|---|
  | 2008 | −55% | −35% |
  | COVID 2020 | −33% | −29% |
  | 2022 | −24% | −14% |

  PUT has a beta of 0.63 and a **correlation of 0.90 with the S&P**. It is not a diversifier.
- **Against the same exposure** (63% S&P + 37% T-bills): 7.1% vs 7.7% over 2007–26, with the same drawdown. In 2014–26 it was worse on both return and drawdown.
- **Inside the SIMPLE no-margin mix:**
  - 10% PUT in place of core: 2021–26 23.6% vs 24.9%.
  - PUT in place of the dip reserve's idle cash: 2021–26 +1.0 point, but 2015–20 drawdown rises from 19% to 22%. It also overstates the gain, because the cash is needed when dip trades fire.
  - Fails "improve both periods".
- **Practical notes for a beginner:**
  - It needs options approval (cash-secured puts are usually the lowest level).
  - The PUTW ETF closed.
  - The risk is selling crash insurance right before a crash.
  - Not adopted.

## Round: batch 25, execution stress test (2026-12-04)

Scripts: `b25core.py`, `b25s.py`, `b25m.py` (+ `crash_*_v7_lag.py`). Check: the rebuilt BTC sleeve and dip trio match the originals (correlation 1.000).

| Whole account | MARGIN 70/30 + dip trio, 2015–20 | MARGIN, 2021–26 | NO-MARGIN SIMPLE 60/25/15, 2015–20 | NO-MARGIN SIMPLE, 2021–26 |
|---|---|---|---|---|
| Baseline | 57.7% | 31.7% / DD 25% | 44.3% | 24.9% / DD 18% |
| 2x trading costs everywhere | 53.2% | 27.5% / 26% | 41.5% | 22.2% / 20% |
| 5x trading costs everywhere | 40.6% | 15.8% / 33% | 33.7% | 14.5% / 25% |
| Late execution* | 54.0% | 27.9% / 28% | 41.6% | 22.3% / 21% |
| Skip 10% of dip trades & BTC switches (median / 5th pct of 200 runs) | — | 31.4% / 29.9% | — | 24.8% / 23.8% |
| Skip 25% | — | 31.2% / 28.8% | — | 24.8% / 23.2% |

\* Core decisions use 1-day-old signals; BTC executes 1 day late; dip trades buy at the next open instead of the close.

**Pieces:**
- **Core:**
  - 2x costs: −0.4 to −1.1 points/yr.
  - 5x costs: −2.5 to −4.2.
  - 1-day-stale signals: about no effect.
- **BTC sleeve** (2021–26):
  - Cost per switch 0.2% (baseline): 24.0%/yr.
  - 0.4%: 17.9%.
  - 1.0%: **1.3%**.
  - A day late: no effect.
- **Dip trio** (excess per unit):
  - 2015–20: 7.2% baseline → 4.0% if bought at the next open.
  - 2021–26: 4.4% → 1.4%.
  - Costs ×5: about zero.

**Practical rules that follow:**
1. **Buy BTC through a tight-spread spot bitcoin ETF** (about 1–2bp spreads), not an app's crypto trading with a built-in spread or markup. The BTC edge dies at about 1% per switch. The optional 2% band (batch 20) halves the number of switches.
2. **Dip trades must use market-on-close orders.** Next-open entry loses more than half the edge.
3. Missing some trades barely matters. Being a day late on the core or BTC is fine.
4. Expect roughly 2–4 points/yr less than the backtest if execution is merely decent (2x costs or slightly late).

## Round: batch 26, the BTC execution vehicle (2026-12-04)

Script: `b26.py`.

**Live spreads** (2026-12-04 midday):
- IBIT 3.5bp, FBTC 2.3bp, GBTC 2.6bp, BITB 3.6bp, BTC (Grayscale mini) 4.5bp.
- **Median dollar volume:** IBIT about $1.8B/day, FBTC $230M, GBTC $94M.
- **Tracking vs BTC-USD since launch:** IBIT −1.07%/yr, FBTC −1.03%, GBTC −1.96% (fee 1.5%; avoid). This includes fees and close-time mismatch.
- A realistic cost per switch through IBIT/FBTC is about **0.05%**, below the backtest's 0.2%.

| BTC trend sleeve (alone) | 2017–20 | 2021–26 | switches/yr |
|---|---|---|---|
| 24/7, 0.20% per switch (backtest baseline) | 154.6% / DD 49% | 23.1% / 50% | 60 |
| 24/7, 0.05% | 162.6% / 47% | 27.8% / 48% | 60 |
| **Weekday-only execution (ETF), 0.05%** | 165.7% / 55% | **24.3% / 60%** | 52 |
| Weekday-only + 2% band, 0.05% | 170.5% / 56% | 21.0% / 59% | 26 |
| Weekday-only, 0.20% | 158.6% / 56% | 20.3% / 61% | 52 |
| 24/7, 1.0% (app crypto spread) | 115.7% / 58% | **0.6% / 65%** | 60 |

- **Real ETF check:** since IBIT's launch, the signal from BTC-USD executed at IBIT weekday closes made **21.1%/yr**. The 24/7 version made 19.0% and buy-and-hold 2.6–3.1%.
- **Weekday-only execution costs little return.** It does deepen the sleeve's own drawdown (about 60% vs 48–50%), because weekend crashes can't be exited until Monday. At a 25% sleeve weight that is roughly 3 points more account drawdown in a bad BTC weekend.
- **Recommended vehicle and order:**
  - **IBIT** (or FBTC), traded near the US close: market-on-close, or a limit order at the bid/ask in the last minutes.
  - Use the BTC-USD-based signal from `signals.py` (prior day).
  - Never use an app's crypto trading with a spread markup.
  - The optional 2% band halves trades but lowered 2021–26 here; keep daily as the default.

## Round: batch 28, automatic BTC safeguard (2026-12-04). ADOPTED

Question: PLAYBOOK stop rule #3 says "if the BTC sleeve's trailing 3-year return falls below T-bills, move its share into the core". Should this be automatic, and what does it cost while BTC works? (Script: `scripts/b28.py`.)

Rule tested: at each month-end, if the BTC trend sleeve's trailing 3-year return is below T-bills, the no-margin split goes from 60/25/15 to 85/0/15; it switches back when the sleeve recovers. Because BTC's own history is short (no pre-2000 test is possible), I also ran it on made-up "BTC fades" futures.

| Scenario (SIMPLE core) | Fixed 60/25/15, 2021–26 | With safeguard, 2021–26 | 2015–26 fixed → safeguard | Months switched |
|---|---|---|---|---|
| Actual BTC | 24.9% / DD 18% | 24.9% / DD 18% | 34.3% → 34.3% | 0% |
| BTC earns only T-bills from 2021 | 18.1% / 16% | 19.9% / 21% | 30.7% → 31.6% | 10% |
| BTC trend sleeve loses 20%/yr from 2021 | 12.5% / 16% | 18.2% / 21% | 27.5% → 30.7% | 23% |
| Loses 40%/yr from 2021 | 7.1% / 19% | 16.8% / 21% | 24.5% → 29.9% | 27% |
| Loses 20%/yr from 2019 | 12.5% / 16% | 23.1% / 21% | 21.0% → 26.9% | 47% |

Result: it costs nothing while BTC works (it never fired on real data) and protects 2–10 points/yr if BTC's edge fades. The price is a slightly deeper drawdown (~21% instead of 16–19%) once the money is in the stock core. **Adopted**: `signals.py` NOMARGIN now prints a "BTC safeguard" line and moves the 25% into the core automatically. Today: trailing 3-yr +86% vs T-bills +12%, so the safeguard is ON (BTC sleeve kept).

Also considered: dip rules on IWM. Skipped, because the earlier 14-signal × 28-ETF search already covered it.

## Round: batch 29, oil re-entry speed and the idle dip reserve (2026-12-04). BOTH REJECTED

**1. Should the oil filter get back into stocks faster or slower?** (`scripts/b29a.py`; S&P with the 2-month-lagged WTI rule, monthly, 1950–2026; pre-registered list.)

| Re-entry rule | 1950–99 | 2000–26 | 1950–2026 | Months out |
|---|---|---|---|---|
| **Current: back in once y/y ≤ 25%** | 12.1% / DD 29% | 10.5% / 32% | 11.5% / 33% | 17% |
| Slower: stay out until y/y < 10% | 11.3% / 29% | 10.7% / 32% | 11.1% / 33% | 21% |
| Slower: until y/y < 0% | 11.4% / 29% | 8.3% / 32% | 10.3% / 34% | 24% |
| Stay out at least 3 months | 11.3% / 29% | 10.3% / 32% | 10.9% / 34% | 22% |
| Faster: back in once y/y fell 2 months running | 12.6% / 29% | 11.1% / 36% | 12.1% / 38% | 15% |
| Faster: back in if S&P is above its 10-month average | 12.8% / 29% | 11.2% / 34% | 12.2% / 34% | 7% |
| S&P plain | 13.2% / 43% | 9.9% / 50% | 12.1% / 50% | 0% |

Every variant beats ≥95% of shuffled-timing nulls, so the oil signal itself is robust to the exact rule. Slower re-entry only costs return. The "falling 2 months" shortcut deepens the worst drawdown (38% vs 33%). The "S&P above trend" shortcut is the same as batch 18's "oil AND below-trend" alternative, which was already rejected: +0.7 points/yr, but a deeper drawdown, and it keeps the core invested through most spells, which is where the filter's protection comes from. **Keep the current rule.**

**2. What should the dip reserve hold while idle?** (`scripts/b29b.py`; whole no-margin SIMPLE account 60/25/15, 2014–2026; this harness starts in 2014, see batch 31.) The reserve is deployed on only 26% of days.

| Idle reserve held in | 2014 | 2015–20 | 2021–26 | 2014–26 | Worst year |
|---|---|---|---|---|---|
| **T-bills (current)** | 11.1% / DD 11% | 44.3% / 19% | 24.9% / 18% | 32.4% / 19% | −13% |
| SPY 1x + 200-day trend | 12.0% / 11% | 43.9% / 21% | 24.3% / 19% | 32.0% / 21% | −15% |
| SPY buy & hold | 12.3% / 11% | 42.4% / 23% | 24.4% / 20% | 31.4% / 23% | −15% |
| IEF (7–10y Treasuries) | 11.7% / 11% | 44.6% / 19% | 23.6% / 19% | 32.0% / 19% | −14% |
| (ref) 75/25 core/BTC, no dip reserve | 13.8% / 11% | 40.2% / 25% | 25.1% / 19% | 30.9% / 25% | −11% |

Putting the idle reserve in stocks lowers return and deepens drawdowns. The reserve is dry powder for buying after drops, so stock holdings shrink it exactly when the dip rules want to spend it. Bonds don't help either. **Keep it in T-bills.** The dip reserve (vs folding it into the core) is confirmed again: +1.5 points/yr and a smaller drawdown over 2014–26.

## Round: batch 30, sleeve re-set rule and the margin BTC safeguard (2026-12-04)

**1. How often to re-set the 60/25/15 sleeves?** (`scripts/b30.py`; whole no-margin SIMPLE account 2014–2026, 0.05% cost on money moved.)

| Re-set rule | 2014 | 2015–20 | 2021–26 | 2014–26 | Re-sets/yr |
|---|---|---|---|---|---|
| Every month (old default) | 11.1% / DD 11% | 44.3% / 19% | 24.9% / 18% | 32.3% / 19% | 12 |
| Quarterly | 11.0% / 11% | 50.1% / 22% | 25.6% / 18% | 35.1% / 22% | 4 |
| Yearly | 11.2% / 11% | 51.9% / 25% | 24.1% / 18% | 35.2% / 25% | 1 |
| **Monthly check, re-set only if a sleeve is >5 points off** | 11.3% / 11% | 43.8% / 19% | 25.1% / 18% | 32.3% / 19% | 2 |
| Monthly check, >10 points off | 11.2% / 11% | 43.8% / 20% | 25.0% / 17% | 32.2% / 20% | 1 |
| Daily check, >5 points off | 11.3% / 11% | 42.8% / 19% | 25.4% / 17% | 32.0% / 19% | 3 |

If BTC fades (T-bills −20%/yr from 2021), 2021–26 is: monthly 12.5%, 5-point band 13.0%, 10-point band 14.0%, yearly 13.3%.

- Quarterly and yearly look better only in 2015–20, because they let BTC run during its one-time boom. They do nothing in 2014 or 2021–26 and deepen drawdowns (22–25%). **Rejected.**
- The **5-point band** matches monthly in every period with one-sixth of the sleeve moves (about 2 a year), and is a little better if BTC fades. **Adopted as the default for convenience**; monthly is still fine.
- There is no pre-2000 test: BTC didn't exist, and this is a bookkeeping rule rather than a market edge.

**2. Version A (margin) with the batch-28 BTC safeguard** (if the BTC sleeve's trailing 3 years trail T-bills, 70/30 → 100/0):

| Scenario | 2021–26 fixed | 2021–26 safeguard | 2015–26 fixed → safeguard | Months switched |
|---|---|---|---|---|
| Actual BTC | 31.6% / DD 25% | 31.6% / 25% | 44.2% → 44.2% | 0% |
| BTC = T-bills from 2021 | 23.7% / 21% | 25.7% / 26% | 39.8% → 40.9% | 10% |
| Loses 20%/yr from 2021 | 16.6% / 21% | 23.5% / 27% | 35.8% → 39.7% | 23% |
| Loses 40%/yr from 2021 | 10.0% / 23% | 21.6% / 27% | 31.9% → 38.6% | 27% |
| Loses 20%/yr from 2019 | 16.6% / 21% | 30.1% / 27% | 27.9% → 35.5% | 47% |

Same picture as Version B: free while BTC works, +2 to +13 points/yr if it fades, at a drawdown of about 27% instead of 21–23%. **Adopted.** `signals.py` (margin) now prints a "Version A sleeves: BTC safeguard" line with the 70/30 (or 100/0) split and the IBIT/FBTC amount.

## Round: batch 31, top-5 lookback and the start-date stress test (2026-12-04)

**Correction to batches 29–30:** the account-level harness (`b12b.py`) starts in **2014**, not 2008. The columns labelled "2008–14" and "2008–26" there were really 2014 and 2014–26. They have been relabelled; the conclusions don't change.

**1. Should SIMPLE pick its top-5 strategies by 1, 3, 6 or 12 months of return?** (`scripts/b31a.py`, pre-registered list.)

Real core (2x funds, no margin, as in batch 21):

| Lookback | 2002–13 | 2014–26 | 2002–26 |
|---|---|---|---|
| 1 month | 10.7% / DD 22% | 20.0% / 27% | 15.4% / 27% |
| 3 months (old) | 12.5% / 21% | 19.2% / 30% | 15.9% / 30% |
| 6 months | 11.7% / 23% | 19.0% / 27% | 15.4% / 27% |
| **12 months** | **12.8% / 21%** | **20.8% / 28%** | **16.9% / 28%** |

Pre-2000 proxy (batch 22's pool):

| Lookback | 1929–49 | 1950–74 | 1975–99 | 2000–13 | 2014–26 |
|---|---|---|---|---|---|
| 1 month | 10.3% / 65% | 21.3% / 27% | 23.5% / 33% | 12.7% / 24% | 19.8% / 29% |
| 3 months | 12.1% / 66% | 21.8% / 31% | 23.8% / 34% | 12.7% / 23% | 20.3% / 31% |
| 6 months | 11.8% / 66% | 21.5% / 31% | 22.5% / 35% | 12.5% / 27% | 21.2% / 31% |
| 12 months | 12.5% / 65% | 21.8% / 27% | 24.6% / 32% | 12.6% / 26% | 20.5% / 29% |

- 12 months is equal or better in every real and proxy period (2000–13 proxy: a 0.1-point tie), with a smaller drawdown in most.
- Caveats: it is the best of four, and 6 months doing worse than both 3 and 12 says much of the difference is noise. But 12 months is also the standard lookback in academic momentum research, chosen long before this data.
- Whole account (60/25/15, 5-point band, `b31d.py`), 3m → 12m:
  - actual BTC: 2014–20 38.6% → 40.0%, 2021–26 25.1% → 25.2%, drawdown 19% → 20%;
  - BTC fades: 2021–26 13.0% → 13.8%.
- **Adopted for SIMPLE (Version B).** `signals.py` now prints "SIMPLE top-5 strategies by 12-month return". The margin version keeps its tested 3-month rule.

**2. Start-date stress test: how bad can the first 1, 3 or 5 years be?**

Whole account, every start month 2014–2025 (`b31b.py`; versions with the safeguard and 5-point band):

| Version | 1 yr worst | 1 yr 10th pct | 1 yr median | % of 1-yr losing | 3 yr worst (per yr) | 3 yr median | % 3-yr windows behind SPY |
|---|---|---|---|---|---|---|---|
| B, actual BTC | −13% | −4% | 32% | 15% | +11% | 39% | 1% |
| B, BTC with no edge | −15% | −4% | 14% | 17% | +1% | 18% | 29% |
| A, actual BTC | −18% | −5% | 40% | 16% | +12% | 51% | 0% |
| A, BTC with no edge | −21% | −5% | 21% | 17% | 0% | 26% | 20% |
| SPY buy & hold | −18% | −1% | 15% | 12% | +5% | 12% | — |

Core only, 2002–2026 (2008 included; BTC with no edge, safeguard on; `b31c.py`):

| Version | 1 yr worst | 1 yr median | % 1-yr losing | 3 yr worst (per yr) | 5 yr worst (per yr) | 5 yr median |
|---|---|---|---|---|---|---|
| B-like: 85% SIMPLE core / 15% T-bills | −20% | 14% | 13% | +1% | +3% | 14% |
| A-like: 100% margin core | −26% | 17% | 15% | −1% | +1% | 18% |
| US stock market | −42% | 14% | 17% | −15% | −6% | 12% |

- About **1 start month in 6 has a losing first year**. The worst first year is about −20% (B) or −26% (A). Both of those started in early 2015, when trend rules got chopped up, not in 2008, where the oil filter and trend legs avoided most of the crash.
- No 3- or 5-year stretch lost meaningful money, against −15%/yr for the stock market over its worst 3 years.
- **Lesson: judge the system over 3+ years.** A bad first year is normal and not a reason to quit. The stop rules in the PLAYBOOK (trailing SPY by >15 points over 12 months; drawdown >40%) are set beyond these normal bad years.

## Round: batch 32, 12-month lookback for the margin core; 12-minus-1 momentum (2026-12-04)

Script: `scripts/b32.py` (`margin` / `simple` in the sim folder, `proxy` from `research/`).

**Margin version, full core** (1.5x, cap 2.5, breaker, oil filter; top-5 boost by lookback):

| Lookback | 2002–13 | 2014–26 | 2002–26 |
|---|---|---|---|
| 3 months (old) | 13.6% / DD 26% | 21.7% / 30% | 17.7% / 30% |
| 6 months | 14.1% / 25% | 21.3% / 29% | 17.8% / 29% |
| **12 months** | **13.8% / 25%** | **24.0% / 27%** | **19.0% / 27%** |
| 12−1 months (skip the latest month) | 13.3% / 22% | 23.1% / 30% | 18.2% / 30% |

**SIMPLE** (12 months adopted in batch 31): 12−1 months 13.3% / 21% · 20.6% / 29% · 17.0% / 29%, vs 12 months 12.8% / 21% · 20.8% / 28% · 16.9% / 28%. No consistent gain.

Pre-2000 proxy (batch 22 pool):

| Version, lookback | 1929–49 | 1950–74 | 1975–99 | 2000–13 | 2014–26 |
|---|---|---|---|---|---|
| Full 3m | 15.4% / 60% | 23.1% / 33% | 23.7% / 32% | 13.2% / 24% | 15.1% / 34% |
| Full 12m | 14.7% / 66% | 23.4% / 26% | 24.4% / 31% | 13.2% / 27% | 16.6% / 30% |
| Full 12−1m | 13.4% / 72% | 22.2% / 25% | 23.2% / 31% | 12.9% / 26% | 15.6% / 31% |
| SIMPLE 12m | 12.5% / 65% | 21.8% / 27% | 24.6% / 32% | 12.6% / 26% | 20.5% / 29% |
| SIMPLE 12−1m | 11.1% / 71% | 20.9% / 29% | 23.4% / 32% | 12.3% / 25% | 20.1% / 31% |

- **12 months for the margin core: adopted.** It improves both real halves, with a lower drawdown (27% vs 30%). In the proxy it is better or equal in 1950–2026, but worse in 1929–49 (the Depression: 14.7% vs 15.4%, drawdown 66% vs 60%). That is the one exception, and it is recorded here.
- **12−1 months: rejected.** It is worse than plain 12 months in every proxy era for both versions, and mixed in real data.
- `signals.py` now ranks the top-5 by 12-month return in both versions. The vol-target estimate still uses the old machine series; it only sets the size.
- Two batches in a row picked "12 months", so be wary of the combined selection effect. Budget the margin core at about 18%/yr, not 19%.

## Round: batch 33, rank-weighted top-5 (REJECTED) and refreshed whole-account numbers (2026-12-04)

Script: `scripts/b33.py`.

**1. Rank-weight the top-5 boost (15 / 12.5 / 10 / 7.5 / 5%) instead of an equal 10% each?**

| Core | 2002–13 | 2014–26 | 2002–26 |
|---|---|---|---|
| Margin, 12m equal (current) | 13.8% / DD 25% | 24.0% / 27% | 19.0% / 27% |
| Margin, 12m rank-weighted | 13.6% / 27% | 23.4% / 28% | 18.6% / 28% |
| SIMPLE, 12m equal (current) | 12.8% / 21% | 20.8% / 28% | 16.9% / 28% |
| SIMPLE, 12m rank-weighted | 12.5% / 21% | 21.1% / 28% | 16.9% / 28% |

Worse in both halves for the margin core, and a wash for SIMPLE. **Rejected; keep equal weights.**

**2. Whole account with the current rules** (12-month top-5 cores, BTC safeguard, B with the 5-point sleeve band; the harness starts in 2014):

| Version | 2015–20 | 2021–26 | 2015–26 | Worst calendar year |
|---|---|---|---|---|
| A, old 3m core, actual BTC | 57.7% / DD 23% | 31.6% / 25% | 44.2% / 25% | −18% |
| **A, 12m core, actual BTC** | **58.5% / 22%** | **33.9% / 23%** | **45.8% / 23%** | −17% |
| A, 12m core, BTC fades from 2021 | 58.5% / 22% | 26.4% / 26% | 41.7% / 26% | −9% |
| B, old 3m core, actual BTC | 43.8% / 19% | 25.1% / 18% | 34.2% / 19% | −12% |
| **B, 12m core, actual BTC** | **44.3% / 20%** | **25.2% / 17%** | **34.5% / 20%** | −12% |
| B, 12m core, BTC fades from 2021 | 45.1% / 20% | 19.2% / 20% | 31.6% / 20% | −6% |

The 12-month change adds about +2 points/yr to A in 2021–26 and very little to B. The PLAYBOOK table was updated. Its *planning* numbers (15–22%/yr in a normal decade, about 10% in a bad one) stay as they were, because 2014–26 was a strong period (batch 14/22 findings).

## Round: batch 34, margin leverage and exposure cap re-check with the 12-month core (2026-12-04). NO CHANGE

Script: `scripts/b34.py`. Margin full core, breaker −25%/20 days, oil filter, top-5 by 12 months. "−20% day" is the loss on a 1987-style day at the core's 95th-percentile exposure (from its 60-day beta to the US market).

| Leverage, cap | 2002–13 | 2014–26 | 2002–26 | Return / DD | 2022 | Worst year | −20% day |
|---|---|---|---|---|---|---|---|
| 1.25x, cap 2.5 | 13.5% / DD 25% | 23.5% / 27% | 18.6% / 27% | 0.68 | −0% | −12% | −51% |
| **1.5x, cap 2.5 (current)** | **13.8% / 25%** | **24.0% / 27%** | **19.0% / 27%** | **0.69** | −0% | −12% | −51% |
| 1.75x, cap 2.5 | 13.8% / 25% | 24.4% / 28% | 19.2% / 28% | 0.70 | −0% | −12% | −52% |
| 1.5x, cap 2.0 | 11.9% / 20% | 19.9% / 29% | 16.0% / 29% | 0.55 | +0% | −9% | −42% |
| 1.5x, cap 3.0 | 14.5% / 33% | 22.6% / 36% | 18.6% / 36% | 0.51 | −1% | −15% | −61% |
| 1.75x, cap 3.0 | 14.8% / 33% | 22.3% / 36% | 18.6% / 36% | 0.52 | −1% | −15% | −61% |

- **The 2.5x exposure cap is what binds.** Leverage settings of 1.25–1.75x give nearly the same results under it.
  - 1.75x adds +0.4 points in 2014–26 only, with a point more drawdown. That fails "improves both halves".
  - A 3.0x cap raises drawdowns to 36% and *lowers* 2014–26 returns.
  - A 2.0x cap is safer in a one-day crash (−42% vs −51% of the core) but costs about 2–4 points/yr.
- **2022 (stocks and bonds down together):** about flat for every setting. The oil filter had the core in cash for most of 2022 (WTI was up >25% y/y), so that year is a lucky save, not proof the core handles rate shocks.
- **Keep 1.5x with cap 2.5.** A more cautious option for someone worried about a one-day crash is cap 2.0: about 16%/yr instead of 19%, and a one-day crash costs about 42% of the core instead of 51%.

## Round: batch 35, rate shocks and what the oil filter is hiding (2026-12-04)

Scripts: `b35.py` (cores with/without the oil filter), `b35b.py` (rate-rise filter, proxy), `b35c.py` (oil filter vs random timing on the core), `b35d.py` (bond fix on the real cores).

**1. The real cores with and without the oil filter** (12-month top-5, 2002–26; oil filter on 32% of months):

| Core | 2002–13 | 2014–26 | 2008 | 2021 | **2022** | 2023 |
|---|---|---|---|---|---|---|
| Margin, with oil filter | 13.8% / DD 25% | 24.0% / 27% | +1% | +24% | **−0%** | +64% |
| Margin, NO oil filter | 11.6% / 47% | 19.9% / 39% | −24% | +58% | **−35%** | +63% |
| SIMPLE, with oil filter | 12.8% / 21% | 20.8% / 28% | +1% | +18% | **+1%** | +47% |
| SIMPLE, NO oil filter | 11.2% / 35% | 17.1% / 35% | −15% | +48% | **−30%** | +47% |

**Finding: the oil filter, not the strategies, saved 2022.** In a 2022-type bear market (rates up, stocks down) *without* an oil spike, the cores would have lost about 30–35% in the year. The trend legs and the −25%/20-day breaker limit that, but don't prevent it.

**2. Pre-2000 proxy, rate-shock years** (equity-only pool; annualised return / worst drop):

| | 1973–74 | 1977–81 | 1994 | 2022 | 1929–99 | 2000–26 |
|---|---|---|---|---|---|---|
| Full + oil | −9.3% / 26% | +13.0% / 31% | −6.3% / 17% | −3.8% / 7% | +20.8% / 66% | +14.8% / 30% |
| Full, NO oil | −11.4% / 26% | +21.1% / 31% | −6.3% / 17% | −11.5% / 18% | +21.8% / 66% | +13.6% / 54% |
| SIMPLE, NO oil | −9.3% / 25% | +20.1% / 31% | −8.8% / 18% | −14.4% / 19% | +21.0% / 65% | +14.9% / 57% |
| S&P 500 | −21.0% / 45% | +6.3% / 17% | +2.0% / 8% | −16.6% / 23% | +9.2% / 85% | +10.2% / 55% |

- Rate-shock years cost the core roughly 6–15% at worst, less than the S&P except in 1994.
- Before 2000 the oil filter cost the core return (e.g. 1977–81). After 2000 it halved the worst drop (54% → 30%).
- **Is the oil filter's timing real for the core?** On 40 random time shifts of the same out-of-market spells (`b35c.py`), the real filter beats 98% of shifts on return in 1950–99 and 95% in 2000–26, and 100% on return/drawdown over 1950–2026. Being out of the market costs something, but the oil filter picks the right times to be out. **Keep it.**

**3. Two pre-registered fixes, both REJECTED:**
- **Rate-rise filter** (cash when the 1-year Treasury yield is >1.5 points above a year earlier), proxy core:
  - helped 1954–76 (full 24.4% → 26.5%);
  - cost 1977–99 (23.9% → 20.1%, drawdown 38%);
  - cost 2014–26 (16.6% → 15.8%).
  - Combined with the oil filter it is worse still in 1977–99.
- **Bond fix** (drop TLT / 60-40 / HFEA / GEM / GTAA streams when the 2-year yield is >1.5 points above a year earlier), real cores: practically no effect. Without the oil filter, 2022 was still −34% (margin) and −30% (SIMPLE). The 2022 loss came from leveraged stock trend streams whipsawing, not from bonds.

**Takeaway for the plan:** the main remaining weakness is a **stock bear market without an oil spike**. That could cost the core about 30–35% in one year (about 20–25% of the whole account). No pre-registered fix for it has passed, so it is listed in the PLAYBOOK's worst cases.

## Round: batch 36, drawdown limiters for a no-oil bear market (2026-12-04). ALL REJECTED

Script: `scripts/b36.py`. This tries to fix batch 35's weakness: a 30–35% core loss in a 2022-type year without an oil spike. Pre-registered:
- (a) after the breaker trips, stay out until the core's last 3 monthly returns compound positive;
- (b) a 10% vol target instead of 30%;
- (c) a −15%/20-day breaker instead of −25%.

Each was tested with and without the oil filter. Adoption required the with-oil system to improve in both halves *and* the no-oil 2008/2022 to improve.

| Core, setting | With oil: 2002–13 | With oil: 2014–26 | No oil: 2002–13 | No oil: 2014–26 | No oil: 2008 | No oil: 2022 |
|---|---|---|---|---|---|---|
| Margin, base | 13.8% / DD 25% | 24.0% / 27% | 11.6% / 47% | 19.9% / 39% | −24% | −35% |
| Margin, a. slow re-entry | 13.8% / 25% | 23.1% / 28% | 10.8% / 47% | 18.9% / 39% | −24% | −35% |
| Margin, b. vol target 10% | 10.1% / 21% | 15.6% / 27% | 11.1% / 31% | 14.2% / 27% | −8% | −18% |
| Margin, c. breaker −15% | 10.3% / 28% | 17.8% / 30% | 8.0% / 50% | 15.3% / 36% | −25% | −32% |
| SIMPLE, base | 12.8% / 21% | 20.8% / 28% | 11.2% / 35% | 17.1% / 35% | −15% | −30% |
| SIMPLE, a. slow re-entry | 12.8% / 21% | 19.5% / 29% | 11.2% / 35% | 15.9% / 35% | −15% | −30% |
| SIMPLE, b. vol target 10% | 10.1% / 18% | 14.3% / 27% | 10.0% / 29% | 12.5% / 27% | −11% | −20% |
| SIMPLE, c. breaker −15% | 11.8% / 22% | 17.0% / 29% | 9.5% / 36% | 15.1% / 31% | −15% | −26% |

Pre-2000 proxy, no oil filter (only (a) and (c) apply):
- full core 1929–49: 14.0% → 11.5% (a) / 12.9% (c);
- 1975–99: 28.6% → 27.6% / 30.0%;
- 2000–13: 11.0% → 11.3% / 10.2%;
- 2014–26: 16.5% → 15.4% / 16.0%.

SIMPLE is similar. Lower returns in most eras, with mixed drawdowns.

- **(a) Slow re-entry:** misses the rebound and does not reduce 2022. Rejected.
- **(c) Tighter breaker:** trips on normal noise and costs 3–7 points/yr. Rejected.
- **(b) 10% vol target:** the only one that limits a no-oil 2022 (−35% → −18%). But it costs 4–8 points/yr every year with the oil filter on, at about the same drawdown. Expensive insurance against one scenario. Rejected.
- Conclusion: the core's weakness to a no-oil bear market is the price of its leverage. Nothing cheap removes it. The honest options are to accept it (the PLAYBOOK worst case, batch 35), or to run less leverage: margin cap 2.0 (batch 34), or the no-margin version.

## Round: batch 37, diversifier sleeves for a no-oil bear market (2026-12-04). NOT ADOPTED (one optional extra)

Script: `scripts/b37.py`. Instead of limiting the core (batch 36), add a small sleeve that gains in stock bear markets. Sleeves are mixed at 10% or 20% of the core, rebalanced monthly. Pre-registered:
- **MF long/short:** managed-futures-style trend on 9 ETFs (SPY, QQQ, IWM, EFA, EEM, TLT, IEF, GLD, DBC). Long if the 12-month return beats T-bills, otherwise short. Each position sized to 10% vol; gross ≤ 3. Batch 13's managed-futures stream was judged alone and found weak; here the question is whether it hedges.
- **MF long-only:** the same, but flat instead of short.
- **TLT when SPY < 200-day average**, otherwise T-bills.

Sleeves alone:

| Sleeve | 2002–13 | 2014–26 | 2008 | 2022 | Correlation with SPY |
|---|---|---|---|---|---|
| MF long/short | 6.6% | 7.4% | +23% | +15% | +0.05 |
| MF long-only | 11.0% | 9.5% | +3% | −5% | +0.52 |
| TLT when SPY < 200d | 2.8% | 0.3% | +31% | **−29%** | −0.30 |

TLT fails exactly the scenario it was meant for: in 2022 bonds fell with stocks. **Rejected.**

Adding MF long/short:

| Core | Sleeve | With oil: 2002–13 | With oil: 2014–26 | No oil: 2008 | No oil: 2022 |
|---|---|---|---|---|---|
| Margin | none | 13.8% / DD 25% | 24.0% / 27% | −24% | −35% |
| Margin | 10% MF | 13.2% / 22% | 22.6% / 25% | −20% | −31% |
| Margin | 20% MF | 12.6% / 20% | 21.1% / 24% | −16% | −26% |
| SIMPLE | none | 12.8% / 21% | 20.8% / 28% | −15% | −30% |
| SIMPLE | 10% MF | 12.3% / 20% | 19.6% / 25% | −11% | −26% |
| SIMPLE | 20% MF | 11.7% / 19% | 18.4% / 24% | −8% | −22% |

MF long-only helps less: no-oil 2022 is −32% / −29% for margin at 10% / 20%.

- MF long/short is a real diversifier: about zero correlation, and it gains in both 2008 and 2022. Each 10% of it cuts the no-oil bad years by about 4 points and drawdowns by 2–4 points.
- But it costs about 0.5–1.5 points/yr of return in both halves. That fails the "improve both halves" rule, and real managed-futures ETFs charge about 0.85–0.95%/yr more than this simulation.
- **Not adopted as the default. Listed in the PLAYBOOK as an optional insurance extra:** about 10% in a managed-futures ETF (e.g. DBMF or KMLM). Expect about 1–2 points/yr less return in exchange for smaller drops in a no-oil bear market.

## Round: batch 38, checking the managed-futures sleeve against real ETFs (2026-12-04)

Script: `scripts/b38.py`. The quality / low-volatility factor ETF idea was skipped: factor ETFs were already tested as core streams (round 17, "no help out of sample").

**Batch 37's simulated MF sleeve vs real managed-futures ETFs:**

| ETF | Period | Real ETF | My sim, same period | Daily / monthly correlation | ETF 2022 | Sim 2022 |
|---|---|---|---|---|---|---|
| DBMF | 2019-05 → 2026-11 | 9.3% / DD 20% | 11.5% / 23% | 0.49 / 0.55 | +22% | +15% |
| KMLM | 2020-12 → 2026-11 | 6.0% / 31% | 13.0% / 23% | 0.35 / 0.42 | +24% | +15% |
| CTA | 2022-03 → 2026-11 | 6.0% / 22% | 12.7% / 23% | 0.12 / 0.29 | +10% | +9% |

- The real funds gained *more* in 2022 than my simulation, but made 2–7 points/yr less overall. That reflects fees and different markets; KMLM and CTA are commodity/currency-heavy.
- They only partly track my sleeve (correlation 0.3–0.55), so "managed futures" is not one thing.

**Whole account effect with the real DBMF** (cores + 10% sleeve, 2019-06 → 2026-11):

| Core | Filter | No sleeve | + 10% real DBMF | + 10% sim MF |
|---|---|---|---|---|
| Margin | with oil | 34.1% / DD 27% | 31.8% / 26% | 32.1% / 25% |
| Margin | no oil (2022) | 27.6% / 39% (−35%) | 26.2% / 35% (−30%) | 26.4% / 35% (−31%) |
| SIMPLE | with oil | 29.3% / 28% | 27.5% / 26% | 27.7% / 25% |
| SIMPLE | no oil (2022) | 23.8% / 35% (−30%) | 22.7% / 31% (−26%) | 22.9% / 31% (−26%) |

- The real DBMF gives almost the same portfolio effect as the simulation, so the batch-37 numbers hold.
- Cost: about **1.5–2.5 points/yr** in this strong period, for 1–4 points less drawdown and 4–5 points less loss in a no-oil 2022.
- The PLAYBOOK's optional-insurance line now says "about 1.5–2.5 points/yr" and names DBMF as the fund that matches the tests best.

## Round: batch 39, honesty audit: how much could be luck from searching? (2026-12-04)

Script: `scripts/b39.py`. It applies the **deflated Sharpe ratio** (Bailey & López de Prado 2014): if you try N strategies with no skill, the best one's Sharpe will look good by luck alone. The DSR asks how likely the result is to be real after N tries.

How many tries have there been? This research ran several mega-searches (1.4M rules, 2M signals, 6M systems, 7,110 overlays), about 40 batches of variants, and saved 168 core variants. The tries are highly correlated, so the *effective independent* count is far smaller. A fair range is **N ≈ 100–1,000**.

**Test 1: is the Sharpe above zero?** (Weak test.) Probability real at N = 1,000:
- margin core 85%;
- SIMPLE core 85%;
- A and B whole account 2015–26: 98%;
- A and B 2021–26 alone: 38–39%, because the window is short.

This test is too easy: any leveraged stock portfolio earns the equity premium without skill.

**Test 2: skill over the S&P 500 at the same risk.** (The honest test.) The benchmark is SPY, levered or de-levered to each series' volatility and financed at T-bills.

| Series | Return | Same-risk S&P | Extra/yr | Info ratio | Real? N=10 | N=100 | N=1,000 |
|---|---|---|---|---|---|---|---|
| Margin core 2002–26 | 19.0% | 11.0% | +8.0% | 0.31 | 48% | 16% | 4% |
| SIMPLE core 2002–26 | 16.9% | 10.2% | +6.7% | 0.29 | 44% | 14% | 3% |
| A whole account 2015–26 | 45.8% | 18.2% | +27.5% | 0.81 | 89% | 60% | 32% |
| B whole account 2015–26 | 34.5% | 15.0% | +19.5% | 0.78 | 87% | 56% | 28% |
| A whole account 2021–26 | 33.9% | 19.5% | +14.4% | 0.48 | 34% | 9% | 2% |
| B whole account 2021–26 | 25.2% | 15.8% | +9.4% | 0.43 | 30% | 7% | 1% |

What this means:
- **After this much searching, the extra return over a same-risk S&P is NOT statistically proven.** At 100 effective tries, the chance that the cores' +7–8%/yr is real skill is only about 15%. For the whole account 2015–26 it is about 55–60%, mostly from BTC's one-time boom.
- What the DSR does **not** count, and which argues for the edges:
  - Evidence from *outside* the searched data: trend beats the market in every era 1927–2000 (batch 22 etc.), and the oil filter beats 95–100% of random timings before and after 2000 (batch 35).
  - The cores' main benefit is **smaller crashes**. A same-volatility levered S&P would have fallen about 55–60% in 2008, while the cores fell about 27–30%. The Sharpe test only measures average return.
- **What you can count on:** roughly the same-risk S&P return, about **10–15%/yr** over long periods. The extra 5–10 points is plausible but unproven.

**PLAYBOOK change:** the planning numbers are lowered and explained. A normal decade is now **about 12–20%/yr** (was 15–22%), with the low end equal to a same-risk S&P. The bad-decade number (about 10%) is unchanged.

## Round: batch 40, independent test on 14 international markets (2026-12-04). SOBERING

Script: `scripts/b40.py`. Batch 39 said the edges need evidence from data that was never searched. Here the **same fixed rules (no tuning)** run on 14 international stock indices (Yahoo daily price indices + 2.5%/yr dividend approximation; cash and borrowing at US T-bills).

**1. 2x index fund + 200-day trend vs buy & hold levered to the same volatility.** Each market runs from its own start date. "Own 1st/2nd half" is the extra return per year in the first and second half of that market's own history.

| Market | Start | B&H | 2x + trend | Same-risk B&H | Own 1st half | Own 2nd half | Smaller drawdown? |
|---|---|---|---|---|---|---|---|
| Japan | 1971 | 9.0% / DD 73% | 11.1% / 54% | 9.5% / 85% | +3.9% | −0.5% | yes |
| UK | 1985 | 7.9% / 49% | 3.6% / 70% | 8.7% / 59% | −1.2% | −8.6% | no |
| Germany | 1989 | 10.8% / 71% | 13.9% / 60% | 12.3% / 82% | +5.0% | −1.7% | yes |
| Hong Kong | 1988 | 8.7% / 64% | 10.2% / 61% | 9.2% / 75% | +4.6% | −2.1% | yes |
| Canada | 1980 | 8.9% / 49% | 12.9% / 45% | 9.9% / 59% | +7.7% | −1.7% | yes |
| France | 1991 | 6.9% / 63% | 7.1% / 49% | 7.2% / 72% | +6.1% | −6.5% | yes |
| Switzerland | 1991 | 9.0% / 53% | 10.4% / 66% | 10.2% / 63% | +7.2% | −6.4% | no |
| Netherlands | 1993 | 8.5% / 67% | 10.3% / 60% | 9.3% / 76% | +8.4% | −6.2% | yes |
| Euro Stoxx 50 | 2008 | 5.1% / 52% | 3.4% / 55% | 5.3% / 57% | −1.0% | −2.8% | yes |
| Australia | 1993 | 7.2% / 52% | 4.6% / 45% | 8.1% / 63% | +0.4% | −7.3% | yes |
| Korea | 1997 | 12.6% / 54% | 14.5% / 71% | 14.5% / 68% | +8.7% | −7.7% | no |
| Taiwan | 1998 | 8.7% / 65% | 12.4% / 60% | 9.8% / 78% | +2.5% | +2.6% | yes |
| Brazil | 1994 | 16.9% / 64% | 19.1% / 71% | 19.8% / 78% | +8.8% | −8.2% | yes |
| Mexico | 1992 | 14.5% / 48% | 16.1% / 65% | 18.1% / 62% | +2.4% | −5.5% | no |

By calendar period, extra return of 2x+trend over same-risk buy & hold:

| Period | Markets | Trend wins in | Median extra/yr | Median drawdown difference |
|---|---|---|---|---|
| 1980–99 | 11 | 36% | −4.6% | −7 points (smaller) |
| 2000–09 | 13 | 92% | +7.6% | −13 points (smaller) |
| **2010–26** | 14 | **0%** | **−6.5%** | +5 points (larger) |

**2. Picking the top-5 strategies** on the international pool (each market's B&H, 1x+trend, 2x+trend; from 1991):
- 1991–2008: equal weight 13.5% / DD 24%; top-5 by 12m 20.2% / 41%; by 3m 18.3% / 40%.
- 2009–26: equal weight 7.7% / 16%; top-5 by 12m 7.2% / 41%; by 3m 8.7% / 36%.

Strategy momentum worked before 2009 and did not afterwards, with much deeper drawdowns.

**What this means (independent evidence, so it carries more weight than in-sample results):**
- **The 200-day trend on 2x funds is mainly crash insurance, not a return engine.**
  - It wins big in decades with long bear markets (2000–09).
  - It loses about 4–7 points/yr to a same-risk buy & hold in normal or V-shaped markets. It lost in every one of 14 markets in 2010–26.
  - The US core's good 2010–26 result rests on the US/tech boom and the oil filter, not on trend.
- Over full histories it roughly ties a same-risk buy & hold (median +0.1%/yr), with smaller drawdowns in 10 of 14 markets.
- Combined with batch 39, the honest conclusion is: **expect roughly same-risk-index returns with smaller crashes in long bear markets. Do not expect a reliable extra return.**
- Caveats: price indices plus an assumed dividend; US T-bill financing (local rates differ, e.g. Japan ~0%, Brazil much higher); a few data gaps (Taiwan).

**PLAYBOOK change:** "Why you should NOT expect those numbers" now says this. The planning guidance says to plan near the **low end** of 12–20%/yr.

## Round: batch 41, the oil filter on 14 international markets (2026-12-04)

Script: `scripts/b41.py` (same data as batch 40; fixed rule: cash when monthly WTI, 2-month lag, is >25% above a year earlier). Oil spikes hit every market at the same time, so this tests *other markets over the same ~25 spells*, not new spells.

**Whole history per market:**

| Market | Start | Months out | 1x no filter | 1x + oil | 2x no filter | 2x + oil | Beats random timing (2x) |
|---|---|---|---|---|---|---|---|
| Japan | 1970 | 23% | 8.7% / DD 73% | 10.5% / 63% | 6.7% / 99% | 12.2% / 96% | 98% |
| UK | 1984 | 25% | 8.3% / 49% | 9.0% / 39% | 8.9% / 82% | 11.7% / 69% | 99% |
| Germany | 1988 | 27% | 11.4% / 71% | 10.5% / 57% | 13.4% / 95% | 13.7% / 90% | 83% |
| Hong Kong | 1987 | 27% | 9.5% / 64% | 10.1% / 59% | 7.9% / 90% | 11.5% / 88% | 89% |
| Canada | 1979 | 26% | 9.4% / 49% | 9.6% / 42% | 10.8% / 78% | 12.8% / 72% | 94% |
| France | 1990 | 27% | 6.7% / 63% | 7.4% / 52% | 4.7% / 92% | 8.0% / 81% | 94% |
| Switzerland | 1990 | 27% | 9.5% / 53% | 8.7% / 42% | 11.9% / 86% | 11.7% / 79% | 80% |
| Netherlands | 1992 | 28% | 9.1% / 67% | 10.3% / 51% | 10.0% / 95% | 14.4% / 82% | 99% |
| Euro Stoxx 50 | 2007 | 25% | 4.5% / 59% | 10.0% / 38% | 1.2% / 87% | 14.6% / 64% | 100% |
| Australia | 1992 | 27% | 8.1% / 52% | 8.8% / 36% | 10.0% / 81% | 12.6% / 61% | 98% |
| Korea | 1996 | 31% | 9.8% / 64% | 12.2% / 64% | 7.7% / 91% | 16.0% / 91% | 96% |
| Taiwan | 1997 | 30% | 8.0% / 65% | 11.1% / 48% | 7.2% / 92% | 15.9% / 83% | 98% |
| Brazil* | 1993 | 28% | 32.1% / 64% | 27.6% / 64% | 50.8% / 92% | 44.8% / 94% | 80% |
| Mexico | 1991 | 27% | 14.8% / 48% | 12.2% / 48% | 20.8% / 78% | 17.6% / 78% | 70% |

*Brazil's index is in nominal currency through the 1990s inflation.

Summary (2x):
- The filter raises return in 11 of 14 markets (median +3.0%/yr) and lowers the worst drop in 11 of 14.
- The median market beats 95% of random timings with the same spells.

**But by period (2x funds, oil filter minus no filter):**

| Period | Markets | Filter adds return in | Median effect/yr | Median drawdown change |
|---|---|---|---|---|
| 1980–99 | 11 | **0%** | **−13.3%** | 0 points |
| 2000–09 | 13 | 100% | +9.5% | −21 points |
| 2010–26 | 14 | 93% | +4.0% | −1 point |

- **The oil filter's timing is real on independent markets**, unlike the trend rule in batch 40: it is better than random in most markets, and helpful in 2000–09 and 2010–26.
- **But it can cost a lot for a whole decade.** In the 1990s it kept 2x portfolios out of the 1991 and 1999 rallies in every market, about −13%/yr. That matches the US pre-2000 proxy (batch 35: the filter cost the core in 1977–99).
- Because every market shares the same ~25 spells, this is not 14 independent confirmations. The 2000s are carrying the result.
- **No rule change.** The PLAYBOOK now warns that the oil filter can lag for a decade, as in the 1990s.

## Round: batch 42, the dip rules on 14 international markets (2026-12-04)

Scripts: `scripts/b42.py` (international), `scripts/b42b.py` (US account without rule B). Fixed rules, no tuning, price indices with local trading dates.

The measure is excess return per held day vs the market's average day, in basis points after 5bp per side. "Beats random timing" is the median market's percentile against 200 random shifts of the same trades.

| Rule | Period | Markets | Positive in | Median bp/day | t > 2 in | Beats random timing |
|---|---|---|---|---|---|---|
| A. RSI(2) dip | 1970–99 | 13 | 31% | −1.7 | 0% | 38% |
| A. RSI(2) dip | 2000–09 | 13 | 69% | +5.4 | 0% | 76% |
| A. RSI(2) dip | 2010–26 | 14 | 79% | +3.7 | 0% | 76% |
| **B. IBS < 0.2** | 1970–99 | 12 | **0%** | **−21.7** | 0% | 0% |
| **B. IBS < 0.2** | 2000–09 | 14 | 21% | −2.5 | 0% | 30% |
| **B. IBS < 0.2** | 2010–26 | 14 | 36% | −4.4 | 7% | 7% |
| C. Monday-down | 1970–99 | 13 | 46% | −3.0 | 0% | 22% |
| C. Monday-down | 2000–09 | 14 | 64% | +2.8 | 0% | 57% |
| C. Monday-down | 2010–26 | 14 | 71% | +1.5 | 0% | 62% |

- **Rule A (RSI2 dip):** weakly confirmed since 2000. It is positive in most markets, but significant in none. Like the US, it did not work before 2000.
- **Rule C (Monday-down):** weak, small, mostly positive since 2000.
- **Rule B (QQQ closes in the bottom 20% of its range) fails the independent test.** It is negative in most markets in every period, and worse than random timing. It came out of the 14-signal × 28-ETF mining (batches 22–24), so this is a classic sign of a mined or US-specific result.
- US effect of dropping rule B (whole account, current rules):
  - Version A 2021–26: 33.9% → 31.7% (2015–20: 58.5% → 52.2%).
  - Version B 2021–26: 25.2% → 24.0%, drawdown 17% → 15%.
  - With no dip rules at all: A 28.8%, B 23.7%.
- **Decision:** rule B stays, but only behind its off-switch (which already stops it if its US 3-year edge turns negative). It is now labelled *unconfirmed*, and the planning numbers should not count on it. Anyone who wants only independently supported rules can skip B.

## Round: batch 43, the BTC trend rule on assets it was never tuned on (2026-12-04)

Script: `scripts/b43.py`.
- Rule: exposure = average of [price > 20/50/100-day average], applied the next day, 0.1% per unit switched.
- Benchmark: buy & hold scaled to the same volatility (rest in T-bills).
- Null: the same exposure series shifted to random times.
- Crypto list: the large coins of early 2018, including ones that later faded, to limit survivorship.

| Asset | Start | Buy & hold | Trend rule | Same-risk B&H | Extra/yr | Own 1st half | Own 2nd half | Beats random timing |
|---|---|---|---|---|---|---|---|---|
| Gold ETF | 2005 | 10.1% / DD 46% | 5.0% / 41% | 8.0% / 34% | −3.0% | −4.1% | −1.9% | 20% |
| Silver ETF | 2006 | 6.6% / 76% | 6.0% / 53% | 6.3% / 59% | −0.3% | +2.1% | −2.8% | 72% |
| Oil ETF | 2006 | −6.3% / 98% | 0.8% / 67% | −1.2% / 86% | +2.0% | +6.4% | −2.7% | 86% |
| Nat gas ETF | 2007 | −27.5% / 100% | −14.3% / 96% | −14.2% / 97% | −0.1% | +2.5% | −2.9% | 11% |
| Copper ETF | 2012 | −0.8% / 67% | −5.3% / 59% | 0.8% / 50% | −6.1% | −4.6% | −7.8% | 1% |
| Gold futures | 2001 | 10.7% / 44% | 3.9% / 41% | 8.5% / 33% | −4.6% | −5.7% | −3.4% | 0% |
| Silver futures | 2001 | 10.5% / 76% | 5.6% / 68% | 9.0% / 58% | −3.4% | −2.7% | −4.1% | 38% |
| Copper futures | 2001 | 7.6% / 69% | 1.9% / 62% | 6.5% / 54% | −4.7% | −1.6% | −7.6% | 6% |
| Hong Kong | 1987 | 6.5% / 65% | 7.8% / 45% | 5.8% / 43% | +2.0% | +5.4% | −1.2% | 92% |
| Korea | 1997 | 7.4% / 65% | 9.8% / 37% | 6.2% / 43% | +3.6% | +6.8% | +0.6% | 96% |
| Brazil | 1993 | 23.7% / 65% | 22.1% / 39% | 16.9% / 46% | +5.2% | +15.7% | −2.7% | 99% |
| ETH | 2018 | 6.3% / 91% | 44.5% / 56% | 13.6% / 76% | +30.9% | +58.8% | +7.9% | 100% |
| XRP | 2018 | −8.6% / 88% | 6.2% / 83% | 5.0% / 69% | +1.2% | +16.2% | −14.2% | 74% |
| LTC | 2014 | 20.7% / 94% | 30.4% / 88% | 26.3% / 85% | +4.1% | +28.0% | −9.4% | 86% |
| BCH | 2018 | −20.2% / 96% | 12.4% / 76% | −3.6% / 87% | +16.0% | +49.9% | −20.6% | 88% |
| ADA | 2018 | −16.5% / 97% | 51.6% / 74% | 0.0% / 85% | +51.6% | +117.9% | +12.9% | 100% |
| XLM | 2018 | −23.8% / 94% | 6.0% / 81% | −8.7% / 81% | +14.7% | +28.0% | +1.0% | 83% |
| EOS | 2018 | −43.9% / 100% | −12.0% / 90% | −21.8% / 95% | +9.8% | +3.3% | +16.2% | 66% |
| TRX | 2018 | 12.2% / 91% | 10.5% / 66% | 17.6% / 75% | −7.1% | +2.8% | −15.7% | 54% |

By group:

| Group | Beats same-risk B&H | Both halves | Median extra/yr | Median random-timing percentile |
|---|---|---|---|---|
| Commodities (ETFs, 5) | 20% | 0% | −0.3% | 20% |
| Commodities (futures, 3) | 0% | 0% | −4.6% | 6% |
| Stock indices (3) | 100% | 33% | +3.6% | 96% |
| Crypto other than BTC (8) | 88% | 50% | +12.2% | 85% |

- **The rule is a crypto-specific crash-avoider, not a universal trend edge.**
  - It fails on commodities.
  - On stock indices it is good early and weak recently (same as batch 40).
  - On crypto it beats holding in 7 of 8 coins, mostly by stepping aside in the 2018 and 2022 crypto crashes.
- **Recent decay is visible across coins too.** In the second half of each coin's history (about 2022–26) it beat same-risk holding in only 4 of 8 coins. That matches the BTC sleeve's fade (181%/yr in 2015–17, about 23% in 2024–26).
- No rule change. This supports keeping the **BTC safeguard** (batch 28) and not counting on BTC's past returns. The PLAYBOOK notes it.

## Round: batch 44, evidence scorecard and an "evidence-only" Version B (2026-12-04)

Script: `scripts/b44.py`. PLAYBOOK.md section 6 now has the **evidence scorecard**: every ingredient judged in-sample, on US history before 2000, and on markets or assets it never saw (batches 40–43).

Pre-registered test: drop the one ingredient that failed independently (dip rule B, IBS) from Version B. The bar was to adopt it only if it costs < ~1.5 points/yr.

| Version | 2015–20 | 2021–26 | 2015–26 | Return / DD |
|---|---|---|---|---|
| A, current (dip A+B+C) | 58.5% / DD 22% | 33.9% / 23% | 45.8% / 23% | 2.00 |
| A, dip A+C | 52.2% / 23% | 31.7% / 22% | 41.7% / 23% | 1.79 |
| A, no dip rules | 48.3% / 24% | 28.8% / 21% | 38.3% / 24% | 1.56 |
| **B, current (dip A+B+C)** | **44.3% / 20%** | **25.2% / 17%** | **34.5% / 20%** | **1.77** |
| B, evidence-only (dip A+C) | 40.8% / 21% | 24.0% / 15% | 32.2% / 21% | 1.54 |
| B, no dip rules | 38.9% / 22% | 23.7% / 15% | 31.1% / 22% | 1.43 |

- The evidence-only B costs 1.2 points/yr in 2021–26 but 2.3 points/yr over 2015–26. That fails the pre-set bar, so **it is not the default.** Rule B stays optional, behind its off-switch, and plans should not count on it.
- The dip rules add 3–7 points/yr in the US backtest. Independent evidence supports only small parts of that (rules A and C weakly).

## Round: batch 45, SIMPLE core without the top-5 picks (2026-12-04). TOP-5 STAYS

Script: `scripts/b45.py`. The batch-44 scorecard marked the top-5 picks "unconfirmed recently", so I tested replacing them (pre-registered):
- (a) SPY/QQQ 200-day legs only (50/50);
- (b) 50% equal weight over all live streams, plus the legs at 25/25.

| SIMPLE core | 2002–13 | 2014–26 | 2002–26 |
|---|---|---|---|
| **Current (top-5 by 12m + legs)** | **12.8% / DD 21%** | **20.8% / 28%** | **16.9% / 28%** |
| (a) legs only | 12.4% / 21% | 21.4% / 30% | 17.0% / 30% |
| (b) equal weight all + legs | 11.5% / 16% | 17.9% / 27% | 14.8% / 27% |

Pre-2000 proxy (oil filter on):

| | 1929–49 | 1950–74 | 1975–99 | 2000–13 | 2014–26 |
|---|---|---|---|---|---|
| Current | 12.5% / 65% | 21.8% / 27% | 24.6% / 32% | 12.6% / 26% | 20.5% / 29% |
| (a) legs only | 7.7% / 62% | 18.7% / 29% | 22.2% / 30% | 11.8% / 25% | 23.8% / 29% |
| (b) EW all + legs | 11.7% / 57% | 20.2% / 23% | 21.9% / 30% | 12.5% / 23% | 19.8% / 27% |

Whole account B (60/25/15, 5-point band):
- current: 2015–26 34.5% / DD 20%; 2021–26 25.2%;
- (a): 35.7% / 19%; 25.7%;
- (b): 33.5% / 19%; 23.1%.

- **(a) Legs only** wins in 2014–26 thanks to US big tech, but is worse in 2002–13 and in every pre-2000 era (by 2–5 points/yr). Rejected.
- **(b) Equal weight** gives slightly smaller drawdowns but 1–3 points/yr less return almost everywhere. Rejected.
- **The top-5 picks stay.** In US history they add 1–5 points/yr over the alternatives. That they stopped working in the international pool after 2009 (batch 40) remains a warning, not a reason to drop them. The scorecard notes this.

## Round: batch 46, timing luck. Does the rebalance day matter? (2026-12-04). NO CHANGE

Script: `scripts/b46.py`. I re-ran both current cores 21 times, each time rebalancing on only ONE day: 0 to 20 trading days before month end. That shows how much the backtest depends on the day the rebalance lands. I also compared the current 4 staggered tranches with 2 and 8.

| | single day: worst | median | best | 4 tranches (current) | 8 tranches | 2 tranches |
|---|---|---|---|---|---|---|
| SIMPLE 2002–13 | 11.1% | 12.9% | 13.5% | 12.8% | 12.7% | 13.2% |
| SIMPLE 2014–26 | 18.5% | 21.0% | 22.3% | 20.8% | 20.8% | 20.6% |
| SIMPLE 2002–26 | 15.1% | 16.9% | 17.9% | 16.9% / DD 28% | 16.9% / 28% | 17.0% / 28% |
| SIMPLE max drawdown 2002–26 | 34% | 28% | 26% | 28% | 28% | 28% |
| Margin 2002–13 | 12.6% | 14.0% | 15.2% | 13.8% | 13.9% | 13.7% |
| Margin 2014–26 | 21.5% | 23.0% | 25.7% | 24.0% | 23.5% | 23.7% |
| Margin 2002–26 | 17.6% | 18.7% | 20.0% | 19.0% / DD 27% | 18.7% / 28% | 18.7% / 27% |
| Margin max drawdown 2002–26 | 34% | 29% | 26% | 27% | 28% | 27% |

- **Luck of the day is real but modest.** Someone using a single rebalance day could end up anywhere from about 1.5 points/yr worse to 1 point/yr better than the median. Their drawdown could also be up to 6 points deeper, purely by chance of the calendar.
- **The 4 tranches land on the median.** The published numbers are not a lucky day pick. Splitting the core into 4 rebalance dates also removes the worst-case drawdown (34% → 27–28%).
- **8 tranches adds nothing; 2 is about the same.** I keep 4 as the simplest version that clearly cuts the timing risk.

## Round: batch 47, worse-than-assumed execution (2026-12-04). EXPECTATIONS HOLD; TWO WARNINGS ADDED

Script: `scripts/b47.py`. Both current cores (4 tranches) were re-run with:
- 2x and 3x trading costs. That covers the 0.1% per trade, the 0.05% on oil and breaker exits, and the margin borrow spread over T-bills: 3% → 4.5% → 6%.
- A 1-day execution delay: the ranking, the oil filter, the oil exit and the breaker all act one trading day later.

| Core | as assumed | 2x costs | 3x costs | 1-day delay | 2x + delay | 3x + delay |
|---|---|---|---|---|---|---|
| SIMPLE 2002–13 | 12.8% | 12.5% | 12.2% | 12.7% | 12.4% | 12.0% |
| SIMPLE 2014–26 | 20.8% | 20.4% | 20.0% | 20.5% | 20.1% | 19.7% |
| SIMPLE 2002–26 | **16.9% / DD 28%** | 16.5% / 28% | 16.2% / 28% | 16.7% / **35%** | **16.3% / 35%** | 16.0% / 35% |
| Margin 2002–13 | 13.8% | 12.4% | 11.0% | 13.7% | 12.3% | 10.9% |
| Margin 2014–26 | 24.0% | 22.4% | 20.7% | 23.8% | 22.1% | 20.5% |
| Margin 2002–26 | **19.0% / DD 27%** | 17.5% / 28% | 15.9% / 30% | 18.8% / 30% | **17.3% / 30%** | 15.8% / 30% |

- **The no-margin version is robust to costs.** The "realistic-bad" case (2x costs, one day late) loses only 0.6 points/yr. This is below the pre-registered 2-point threshold, so the expectation numbers stay.
- **The margin version mostly pays for the borrow rate.** Each extra 1.5% of borrow spread costs about 1.5 points/yr. The realistic-bad case loses 1.7 points/yr, still below the threshold. At T-bills + 6%, which is typical of retail brokers without a cheap margin tier, it loses about 3 points/yr. That would be a material drop, so the PLAYBOOK now says to check your margin rate before choosing Version A.
- **Acting late in a fast crash is the real danger.** On average a day's delay costs only 0.1–0.2 points/yr. But in the 2020 COVID crash, a breaker that fires one day late cost SIMPLE 13 points that year (drawdown 28% → 35%). The PLAYBOOK now says to check the breaker every day near the close and act the same day.
- Limitation: the delay applies only to my outer layer. The trend signals inside each strategy stream keep the timing their backtests assume.

## Round: batch 48, pushing above 20%/yr (2026-12-04). VOL-MANAGED LEVERAGE REJECTED; AGGRESSIVE VERSION C ADDED

Scripts: `scripts/b48.py` (pre-2000 proxy) and `scripts/b48b.py` (real data). The user asked for more than 20%/yr.

**1. Volatility-managed leverage on the S&P/Nasdaq trend legs. REJECTED.** Exposure = 25%/20-day realized volatility, up to 3x, only above the 200-day average, re-sized weekly.
- In the SIMPLE proxy it gave *less* return than the fixed 2x legs in almost every era. Over 1929–2026: 18.3% vs 19.1%/yr; with a 30% vol target, 18.8%.
- It only trimmed the worst drawdown (1929–49: 55% vs 65%).
- Calm markets get the most leverage right before vol spikes, and the 200-day filter already avoids most turbulent periods.

| SIMPLE proxy (oil on) | 1929–49 | 1950–74 | 1975–99 | 2000–13 | 2014–26 | 1929–2026 | 5y windows ≥ 20%/yr |
|---|---|---|---|---|---|---|---|
| Fixed 2x legs (current) | 13.6% / 65% | 22.1% / 27% | 24.7% / 32% | 12.7% / 26% | 20.6% / 29% | 19.1% / 65% | 52% |
| **Fixed 3x legs** | 13.7% / 72% | 26.0% / 33% | 28.0% / 38% | 14.8% / 31% | 22.8% / 39% | **21.4% / 72%** | 59% |
| Vol-managed 25%, max 3x | 10.6% / 55% | 23.7% / 28% | 24.7% / 34% | 12.5% / 22% | 17.7% / 28% | 18.3% / 55% | 48% |
| Vol-managed 30%, max 3x | 9.4% / 67% | 24.6% / 31% | 25.7% / 36% | 13.2% / 23% | 19.2% / 29% | 18.8% / 67% | 51% |

**2. Fixed 3x legs (BOOST) re-tested with today's rules on real data:**

| No-margin SIMPLE core | 2002–13 | 2014–26 | 2002–26 | worst yr | 5y windows ≥ 20% |
|---|---|---|---|---|---|
| Current (2x legs, cap 2.0) | 12.8% / 21% | 20.8% / 28% | 16.9% / 28% | −9% | 40% |
| 3x legs, cap 2.0 | 12.8% / 23% | 21.0% / 28% | 17.0% / 28% | −11% | 41% |
| **3x legs, cap 2.5 (Version C)** | **15.3% / 26%** | **22.6% / 33%** | **19.0% / 33%** | −14% | 47% |
| 3x legs, cap 3.0 | 15.9% / 27% | 22.5% / 38% | 19.3% / 38% | −14% | 49% |

Whole account (60/25/15, band 5), 2015–26:
- Current B: 34.5% / DD 20%.
- C: **36.5% / 23%**.
- With BTC fading from 2021 and the safeguard on (2021–26): B 19.2% / 20%, C 20.5% / 28%.

- **Version C is offered as an aggressive option, not the default.**
  - It gains about +2 points/yr, and it is better in both real halves and in every pre-2000 era.
  - That gain comes from more leverage, not a new edge: drawdowns are deeper in every era, and a 1987-type crash day would cost about half the core.
  - Cap 3.0 adds almost nothing over 2.5 but makes drawdowns deeper.
- **Honest bottom line on "more than 20%":**
  - No tested rule raises return without raising the size of the crashes. Every extra point found in 48 batches came from leverage or from Bitcoin.
  - The core alone reaches about 19–21%/yr long-run only with 3x legs and 33–45% drops.
  - The whole-account backtests above 30% rely on Bitcoin's 2015–20 boom.

## Round: batch 49, putting the dip reserve to work (2026-12-04). 3x DIP FUNDS ADDED TO VERSION C ONLY

Script: `scripts/b49.py`. The 15% dip reserve is in a trade on only **26% of days**, and the rest earns T-bills.

| Whole account (band 5) | B 2015–20 | B 2021–26 | B 2015–26 | C 2015–20 | C 2021–26 | C 2015–26 |
|---|---|---|---|---|---|---|
| Current (2x dip funds, idle in T-bills) | 44.3% / 20% | 25.2% / 17% | 34.5% / 20% | 46.1% / 22% | 27.5% / 23% | 36.5% / 23% |
| **(b) dip trades in 3x funds (UPRO/TQQQ)** | **48.5% / 19%** | **26.6% / 20%** | **37.2% / 20%** | **50.0% / 23%** | **28.5% / 23%** | **38.9% / 23%** |
| (c) idle reserve parked in the core | 43.8% / 23% | 24.2% / 19% | 33.8% / 23% | 45.9% / 25% | 26.1% / 27% | 35.7% / 27% |
| (a) "full size": 30% reserve, idle parked | 48.1% / 23% | 23.9% / 23% | 35.6% / 23% | 50.2% / 25% | 25.1% / 26% | 37.2% / 26% |
| (b)+(c) | 47.3% / 23% | 26.5% / 21% | 36.6% / 23% | 50.2% / 25% | 27.8% / 27% | 38.7% / 27% |
| No dip sleeve, 75/25 | 40.6% / 26% | 26.2% / 18% | 33.3% / 26% | 42.5% / 26% | 27.7% / 28% | 34.9% / 28% |

Pre-2000 check of the RSI(2) rule on the S&P 500 (price only):
- 1929–59: +7.6 bp per day in a trade vs +2.3 bp on all days (an edge).
- 1960–89: −0.4 vs +2.7 bp (no edge).
- 1990–2026: +15.7 vs +3.9 bp.

Findings:
- **(b) 3x dip funds** adds 1–4 points/yr in both halves with no deeper whole-account drop.
- The pre-registered pre-2000 check is mixed: an edge in 1929–59, none in 1960–89. When the edge is absent, 3x only magnifies the noise.
- **Decision:** adopted for the aggressive **Version C only**, where extra leverage is the whole point. B keeps SSO/QLD.
- **(c) Parking idle reserve in the core** is worse: it deepens drops and returns less, because dips happen exactly when the core is falling. Rejected. (a) is mixed. Rejected.
- Dropping the dip sleeve entirely (75/25) costs 1–2 points/yr and deepens the worst drop, so the sleeve earns its place.

## Round: batch 50, a leveraged Bitcoin sleeve (2026-12-04). REJECTED: FAILS ON OTHER COINS

Script: `scripts/b50.py`. The BTC trend exposure is multiplied by 1.5x or 2x. The part above 1x is held in a 2x daily-reset BTC fund (BITX-like: 1.85%/yr fee + financing).

| BTC sleeve | Sleeve 2015–20 | Sleeve 2021–26 | Account B 2015–26 | B 2021–26 | Account C 2015–26 | C 2021–26 |
|---|---|---|---|---|---|---|
| 1x (current) | 116% / DD 47% | 24.0% / 50% | 34.5% / 20% | 25.2% / 17% | 36.5% / 23% | 27.5% / 23% |
| 1.5x always | 189% / 64% | 30.1% / 66% | 45.6% / 25% | 29.0% / 25% | 46.8% / 26% | 31.1% / 24% |
| 2x always | 262% / 77% | 32.0% / 78% | 55.4% / 32% | 32.0% / 31% | 57.0% / 33% | 33.2% / 31% |
| 2x only when all 3 MAs up | 251% / 75% | 38.3% / 68% | 53.6% / 29% | 31.5% / 25% | 55.4% / 31% | 34.0% / 26% |

Independent check: the same sleeve on 8 other large coins, 2018–26 (sleeve return / max drawdown):

| Coin | 1x | 1.5x | 2x | 2x when all up |
|---|---|---|---|---|
| ETH | +47% / 56% | +59% / 76% | +60% / 88% | +66% / 82% |
| XRP | +10% / 80% | −2% / 95% | −22% / 99% | −14% / 99% |
| LTC | +7% / 88% | −4% / 98% | −21% / 100% | −15% / 100% |
| BCH | +14% / 76% | +2% / 90% | −18% / 98% | −1% / 93% |
| ADA | +59% / 66% | +71% / 83% | +68% / 93% | +80% / 90% |
| XLM | +21% / 72% | +12% / 90% | −7% / 98% | −9% / 99% |
| EOS | −9% / 89% | −29% / 99% | −51% / 100% | −45% / 100% |
| TRX | +23% / 66% | +18% / 85% | +4% / 94% | +4% / 95% |

- On BTC itself the backtest is spectacular: 45–57%/yr whole-account. Even in 2021–26, +4 to +7 points/yr.
- **But leverage made the trend sleeve worse on 6 of 8 other coins, with drawdowns of 90–100%.** Several were wiped out.
  - It worked only where the coin kept trending strongly (ETH, ADA, and BTC itself).
  - So this is a bet that BTC keeps behaving like 2015–2026, not a tested edge. Crypto's daily swings make 2x daily-reset funds bleed in choppy years.
- **Not adopted, even for Version C.** It is the single biggest backtest lever found so far, which is exactly why it is the most dangerous to trust.

## Round: batch 51, "Halloween" leverage tilt (2026-12-04). REJECTED

Script: `scripts/b51.py`. The trend legs use 3x funds Nov–Apr and 2x (or 1x) May–Oct.

| SIMPLE proxy (oil on) | 1929–49 | 1950–74 | 1975–99 | 2000–13 | 2014–26 | 1929–2026 |
|---|---|---|---|---|---|---|
| 2x all year (B) | 13.6% / 65% | 22.1% / 27% | 24.7% / 32% | 12.7% / 26% | 20.6% / 29% | 19.1% / 65% |
| 3x all year (C) | 13.7% / 72% | 26.0% / 33% | 28.0% / 38% | 14.8% / 31% | 22.8% / 39% | 21.4% / 72% |
| 3x Nov–Apr / 2x May–Oct | 13.2% / 67% | 25.7% / 30% | 28.2% / 32% | 13.5% / 30% | 23.2% / 33% | 21.1% / 67% |
| 3x Nov–Apr / 1x May–Oct | 8.5% / 67% | 25.5% / 29% | 27.7% / 30% | 12.1% / 30% | 20.3% / 33% | 19.2% / 67% |

S&P 500 average return, Nov–Apr vs May–Oct (annualised):
- 1929–49: 0% vs +9%.
- 1950–74: +15% vs +5%.
- 1975–99: +24% vs +11%.
- 2000–13: +13% vs +2%.
- **2014–26: +16% vs +16%.**

Real data, no-margin core (2002–26):
- B: 16.9% / DD 28%.
- C: 19.0% / 33%.
- **3x Nov–Apr / 2x May–Oct: 17.7% / 30%.**
- 3x / 1x: 15.3% / 30%.

- In the proxy the tilt kept almost all of C's return with smaller drawdowns.
- On real data it is just a point between B and C, with the same return per unit of drawdown. The seasonal gap vanished in 2014–26 and was reversed in 1929–49.
- Rejected: the effect is too unstable to bet leverage on.

## Round: batch 52, turn-of-month trades with the idle dip reserve (2026-12-04). OPTIONAL EXTRA FOR VERSION C

Script: `scripts/b52.py`. When no dip trade is using it, the reserve buys a 2x (B) or 3x (C) S&P fund for the 4 "turn-of-month" trading days: the last day of the month plus the first 3 days of the next.

S&P 500 average daily return, turn-of-month days vs other days:

| Era | Turn-of-month | Other days |
|---|---|---|
| 1928–49 | +18.0 bp | −2.6 bp |
| 1950–74 | +14.4 bp | −0.3 bp |
| 1975–99 | +13.5 bp | +3.4 bp |
| 2000–13 | +6.4 bp | +0.4 bp |
| **2014–26** | **+5.1 bp** | **+4.8 bp** |

| Whole account (band 5) | 2015–20 | 2021–26 | 2015–26 |
|---|---|---|---|
| B current | 44.3% / 20% | 25.2% / 17% | 34.5% / 20% |
| B + turn-of-month trades (SSO) | 45.2% / 19% | 26.4% / 18% | 35.6% / 19% |
| C current (incl. batch 49) | 50.0% / 23% | 28.5% / 23% | 38.9% / 23% |
| **C + turn-of-month trades (UPRO)** | **52.1% / 23%** | **29.5% / 24%** | **40.4% / 24%** |
| Only when above the 200-day average | worse than unfiltered in both versions | | |

- One of the strongest calendar effects in history: from 1928 to 1999 almost all of the S&P's gain came on these 4 days a month.
- **But it has faded since publication and is gone in 2014–26** (5.1 vs 4.8 bp). The +1–1.5 points/yr in 2015–26 mostly comes from being invested in a rising market, not from timing.
- It barely changes drawdowns, because the exposure is short and uses only cash that is idle anyway.
- **Decision:** an optional extra for Version C, with an honest expectation of about +0.5 point/yr if the effect stays dead and more if it returns. Not added to B.

## Round: batch 53, what are the odds of 20%+ a year? (2026-12-04)

Script: `scripts/b53.py`. Every rolling 5- and 10-year window from 1929 to 2026 of the SIMPLE proxy core, and of a whole account (60 core / 25 BTC-like sleeve / 15 reserve). The sleeve earns T-bills + X, and the reserve earns T-bills + 3%. The proxy tracks the real core closely where they overlap (2000–13: 12.7% vs 12.8%; 2014–26: 20.6% vs 20.8%).

| | 5y median | 5y ≥ 20% | 5y < 0 | worst 5y | 10y median | 10y ≥ 20% | worst 10y |
|---|---|---|---|---|---|---|---|
| **B core alone** (2x legs) | 20.5% | 52% | 4% | −13.3%/yr | 20.5% | 53% | +0.8%/yr |
| B account, sleeve = T-bills (BTC edge gone) | 14.6% | 17% | 4% | −7.3% | 14.1% | 4% | +1.6% |
| B account, sleeve T-bills + 10% | 17.5% | 33% | 3% | −4.9% | 16.9% | 23% | +4.2% |
| B account, sleeve T-bills + 20% | 20.4% | 53% | 1% | −2.4% | 19.9% | 49% | +6.8% |
| B account, sleeve T-bills + 30% | 23.5% | 67% | 0% | +0.1% | 22.9% | 75% | +9.6% |
| **C core alone** (3x legs) | 23.3% | 59% | 5% | −19.8% | 23.5% | 63% | −2.8% |
| C account, sleeve = T-bills | 16.5% | 30% | 4% | −11.2% | 16.4% | 21% | −0.3% |
| C account, sleeve T-bills + 10% | 19.4% | 47% | 3% | −8.9% | 19.3% | 44% | +2.3% |
| C account, sleeve T-bills + 20% | 22.4% | 61% | 3% | −6.5% | 22.3% | 63% | +4.9% |
| C account, sleeve T-bills + 30% | 25.5% | 73% | 1% | −4.1% | 25.4% | 82% | +7.6% |

- **Even with history's help, 20%+ is roughly a coin flip, not a floor.**
  - The B core alone beat 20%/yr in about half of all 5- and 10-year stretches since 1929. C did so in about 60%.
  - Some 5-year stretches lost money: the 1930s, and 2000–13-type decades.
- **The whole account only gets above 20% reliably if the BTC sleeve keeps earning roughly T-bills + 20%/yr or more.** Over the last 3 years it earned about +25%/yr; in 2015–17 it earned 181%/yr. If crypto trend-following stops paying, the account is a 14–17%/yr strategy.
- These are backtest numbers. Subtract about 2–4 points for execution, taxes and edge decay (batches 39, 47).
- **Planning ranges stay at 12–20%/yr for B and 14–22%/yr for C.** A target of "20% minimum every year" cannot be promised by any tested rule set. Every year above 20% in the backtest came with years far below it.

## Round: batch 54, is Version C's 3x leg US-specific? (2026-12-04). WARNING ADDED

Script: `scripts/b54.py`. The 200-day trend rule in 1x, 2x and 3x funds was run on the 14 international indices from batch 40, with the same costs.

| | 3x beat 2x | median 1x | median 2x | median 3x | median worst drop 2x / 3x |
|---|---|---|---|---|---|
| Full history (1971–98 start → 2026) | 11 of 14 | +8.2% | +10.8% | +12.8% | 60% / 77% |
| 1990–2009 | 10 of 13 | +11.1% | +16.8% | +21.4% | 60% / 77% |
| **2010–26** | **3 of 14** | +2.9% | +3.1% | **+2.5%** | 52% / 68% |

- **3x only pays where the market itself trends strongly.** It did in 1990–2009 abroad and in the US through 2026. Where markets go sideways (most of the world in 2010–26), 3x funds bleed: worse return and about 16 points deeper drops.
- Version C is therefore a bet that **US stocks keep trending like they have**. It stays an option, now with this warning in the PLAYBOOK. If US stocks enter a flat decade like Europe's 2010s, C would likely do worse than B.

## Round: batch 55, use 3x only when the trend is strong (2026-12-04). REJECTED

Script: `scripts/b55.py`. Two pre-registered switches, neither tuned. Each holds 3x when the trend is "strong" and 2x otherwise (cash below the 200-day average either way):
- **S1:** the 200-day average is rising over 20 days.
- **S2:** the 12-month return is above +10%.

| Median of 14 foreign markets | 2x | 3x | S1 | S2 |
|---|---|---|---|---|
| Full history | +11.0% / DD 60% | +12.8% / 77% | +13.6% / 76% | +11.6% / 75% |
| 1990–2009 | +17.0% / 59% | +21.4% / 77% | +21.0% / 76% | +19.2% / 74% |
| **2010–26 (sideways)** | **+3.4% / 51%** | +2.5% / 68% | +2.4% / 65% | +2.5% / 62% |

US SIMPLE proxy 1929–2026:
- 2x: 19.1% / 65%.
- 3x: 21.4% / 72%.
- S1: 21.4% / 70%.
- S2: 20.6% / 75%.

- Neither switch saves 3x in sideways markets. The trend looks "strong" right up until it isn't, and the leveraged fund's decay happens in the choppy stretches the switch cannot see coming.
- S1 is about as good as plain 3x everywhere, so it adds complexity for nothing.
- Rejected. **The batch-54 warning stands:** C wins only if US stocks keep trending.

## Round: batch 56, adding Ethereum to the crypto sleeve (2026-12-04). REJECTED

Script: `scripts/b56.py`. The same 20/50/100-day trend rule on BTC only (current) vs 70/30 and 50/50 BTC/ETH. ETH spot ETFs exist since mid-2024. The daily sleeve correlation between BTC and ETH is 0.64.

| Crypto sleeve | Sleeve 2018–21 | Sleeve 2022–26 | Account B 2018–21 | B 2022–26 | Account C 2018–21 | C 2022–26 |
|---|---|---|---|---|---|---|
| BTC only (current) | 67.0% / 41% | 16.4% / 40% | 42.8% / 20% | 23.8% / 16% | 45.0% / 22% | 25.5% / 23% |
| 70% BTC / 30% ETH | 79.0% / 37% | 16.1% / 37% | 45.4% / 20% | 23.8% / 16% | 48.9% / 22% | 25.1% / 23% |
| 50% BTC / 50% ETH | 85.0% / 37% | 15.5% / 36% | 47.8% / 21% | 23.6% / 16% | 50.0% / 22% | 24.6% / 23% |

- All of ETH's extra return came from its 2018–21 boom. In 2022–26 it is equal or slightly worse, and drawdowns are unchanged. The two coins move together too much (correlation 0.64) for ETH to diversify.
- Fails the "better in both halves" rule. The sleeve stays BTC only.

## Round: batch 57, Version C with every stream in 3x funds (2026-12-04). REJECTED

Script: `scripts/b57.py`. The top-5 picks also go into 3x funds, not just the SPY/QQQ legs.

| No-margin core | 2002–13 | 2014–26 | 2002–26 | worst yr |
|---|---|---|---|---|
| C (SPY/QQQ legs 3x, cap 2.5) | 15.3% / 26% | 22.6% / 33% | 19.0% / 33% | −14% |
| All liquid streams 3x, cap 2.5 | 15.7% / 25% | 22.0% / 33% | 18.9% / 33% | −14% |
| All liquid streams 3x, cap 3.0 | 17.1% / 30% | 21.9% / 40% | 19.6% / 40% | −14% |

- With cap 2.5 the exposure cap already binds, so it changes nothing.
- Raising the cap to 3.0 adds 0.6 points/yr for 7 points more drawdown, and it is worse in 2014–26. Rejected.

## Round: batch 58, a short-volatility sleeve (SVXY with a VIX term-structure filter) (2026-12-04). REJECTED

Script: `scripts/b58.py`. SVXY is held only when VIX < VIX3M (contango) at the previous close, else T-bills. SVXY was −1x VIX futures until Feb 2018 and −0.5x since.

| | 2011–17 (−1x) | 2018–26 (−0.5x) | worst day | worst year | corr. with SPY |
|---|---|---|---|---|---|
| SVXY buy & hold | +66.9% / DD 68% | +9.1% / 62% | −83% | −92% | 0.65 |
| **Filtered (VIX < VIX3M)** | +57.4% / 50% | **+11.0% / 35%** | −26% | −30% | 0.59 |
| Filtered + VIX < 20 | +30.4% / 60% | −7.7% / 55% | −26% | −28% | 0.44 |

- The filter works as crash protection: it was out of the market on Feb 5 2018 (buy & hold −83% that day), and lost 14% vs 54% in the Feb–Mar 2020 crash.
- But since SVXY was halved to −0.5x in 2018, it earns only about 11%/yr with stock-like correlation (0.59) and a −26% worst day.
- Whole account, 10% filtered SVXY taken from the core (50/25/15/10):
  - B: 2015–26 35.4% vs 34.5%; 2021–26 25.4% vs 25.2%.
  - C: 37.5% vs 36.5% overall, but **26.7% vs 27.5% in 2021–26**.
  - Taking the 10% from BTC instead is clearly worse.
- Not better in both halves for C, only marginally better for B, and it adds an instrument with a history of overnight wipe-outs. Rejected.

## Round: batch 59, a 4th dip rule: Nasdaq RSI(2) (2026-12-04). REJECTED

Script: `scripts/b59.py`. QQQ RSI(2) < 10 and above its 200-day average; exit at the first close above the 5-day average. Traded via QLD (B) or TQQQ (C) with the dip reserve.

Independent history of the same rule (average day in a trade vs all days):
- Nasdaq Composite 1971–85: **−13.8 bp** vs +3.4 bp.
- Nasdaq Composite 1986–99: **−4.8 bp** vs +7.7 bp.
- Nasdaq Composite 2000–26: +18.8 bp vs +3.9 bp.
- S&P 500: 1929–59 +7.6 vs +2.3; 1960–89 −0.4 vs +2.7; 1990–2026 +15.7 vs +3.9.

Whole account:
- B: 2015–20 42.7% vs 44.3%; 2021–26 25.0% vs 25.2%.
- C: 46.1% vs 50.0%; 27.6% vs 28.5%.

- Worse in both halves: it mostly competes with the existing rules for the same reserve.
- Before 2000 buying Nasdaq dips *lost* money. Short-term dip-buying in US indices is mainly a post-1990 phenomenon, so the existing dip rules are the most fragile part of the system. That matches the batch-42 finding on international markets.
- Rejected.

## Round: batch 60, hold energy stocks while the oil filter has the core in cash (2026-12-04). REJECTED (close call)

Script: `scripts/b60.py`. During oil spikes the core holds energy (with its own 200-day trend filter) instead of T-bills. The oil filter is ON right now, so this matters today.

Energy vs the market during oil-spike periods (annualised):

| Era | Energy | Market | T-bills | Share of days in a spike |
|---|---|---|---|---|
| 1950–74 | −19.9% | −38.3% | +7.8% | 3% |
| 1975–99 | +21.8% | +22.0% | +7.4% | 16% |
| 2000–13 | +10.0% | −2.8% | +2.7% | 40% |
| 2014–26 | +23.5% | +0.6% | +1.2% | 22% |

| SIMPLE proxy | 1950–74 | 1975–99 | 2000–13 | 2014–26 | 1950–2026 |
|---|---|---|---|---|---|
| Cash during spikes (current) | 21.8% / 27% | 24.6% / 32% | 12.6% / 26% | 20.5% / 29% | 20.8% / **32%** |
| Energy 1x + trend | 21.8% / 27% | 26.1% / 32% | 12.3% / 31% | 25.2% / 33% | 22.0% / **46%** |
| Energy 2x + trend | 21.8% / 27% | 26.7% / 38% | 9.7% / 46% | 30.4% / 40% | 22.4% / 60% |

| Real whole account | 2015–20 | 2021–26 | 2015–26 |
|---|---|---|---|
| B current | 44.3% / 20% | 25.2% / 17% | 34.5% / 20% |
| B + XLE 1x + trend during spikes | 43.0% / 20% | 31.8% / 21% | 37.4% / 21% |
| B + 2x XLE (DIG) + trend | 41.4% / 20% | 38.0% / 34% | 39.7% / 34% |
| C current | 46.1% / 22% | 27.5% / 23% | 36.5% / 23% |
| C + XLE 1x + trend | 44.0% / 22% | 34.1% / 23% | 39.0% / 23% |

- The best of the new ideas so far: energy did earn well during most oil spikes, and 1x energy with a trend filter adds about +1.2 points/yr over 1950–2026.
- **But it fails the pre-registered rules:**
  - It is worse in real 2015–20, when the 2016–18 oil spikes came with weak energy stocks.
  - It is slightly worse in 2000–13.
  - Its long-run worst drawdown jumps from 32% to 46%: in 2000–01 the core was holding energy into a falling market.
  - Its 2021–26 gain is mostly one episode (the 2021–22 energy boom).
- The oil filter's strength is that it steps *out* of risk. Swapping cash for one concentrated sector undoes part of that. Rejected. 2x energy is clearly too risky.

## Round: batch 61, leveraged low-volatility stocks (2026-12-04). REJECTED

Script: `scripts/b61.py`. Each month, hold the 10 least-volatile of the Fama-French 49 industries (trailing 1-year volatility), equal weight. Tested on its own, as an extra stream in the top-5 pool, and in place of the QQQ leg.

| | 1929–49 | 1950–74 | 1975–99 | 2000–13 | 2014–26 | 1929–2026 |
|---|---|---|---|---|---|---|
| Market 2x + trend | 10.7% / 67% | 20.1% / 24% | 23.8% / 30% | 3.1% / 52% | 15.3% / 37% | 15.6% / 67% |
| Low-vol 2x + trend | 12.1% / 61% | 18.2% / 20% | 22.8% / 28% | 8.6% / 47% | **0.2% / 53%** | 14.1% / 61% |
| SIMPLE proxy, current | 12.5% / 65% | 21.8% / 27% | 24.6% / 32% | 12.6% / 26% | 20.5% / 29% | 18.7% / 65% |
| + low-vol stream in pool | 12.3% / 66% | 21.7% / 27% | 24.5% / 32% | 12.8% / 25% | 20.3% / 29% | 18.6% / 66% |
| Low-vol replaces QQQ leg | 14.0% / 53% | 21.9% / 27% | 24.4% / 32% | 13.2% / 28% | **14.3% / 29%** | 18.4% / 53% |

- Low-vol helped in the bear-market eras (1929–49, 2000–13) but collapsed in 2014–26 (+0.2%/yr leveraged): rate-sensitive utilities and staples whipsawed under the trend filter, and borrowing costs rose.
- As a pool stream it is never picked enough to matter. Replacing the QQQ leg costs 6 points/yr in 2014–26.
- Fails the pre-registered rule. Rejected, so no real-data SPLV test was needed.

## Round: batch 62, multi-speed trend (50/100/200-day) on the stock legs (2026-12-04). REJECTED

Script: `scripts/b62.py`. Exposure steps in thirds based on how many of the 50-, 100- and 200-day averages the index is above (the BTC sleeve's style), instead of one 200-day switch.

| US SIMPLE proxy | 1929–49 | 1950–74 | 1975–99 | 2000–13 | 2014–26 | 1929–2026 |
|---|---|---|---|---|---|---|
| 2x legs, 200-day (current B) | 13.5% / 65% | 22.0% / 27% | 24.6% / 32% | 12.6% / 26% | 20.5% / 29% | 19.0% / 65% |
| 2x legs, multi-speed | 11.0% / 66% | 23.2% / 24% | 24.2% / 30% | 11.3% / 31% | 17.5% / 31% | 18.0% / 66% |
| 3x legs, 200-day (current C) | 13.7% / 72% | 26.0% / 33% | 28.0% / 38% | 14.8% / 31% | 22.8% / 39% | 21.4% / 72% |
| 3x legs, multi-speed | 12.0% / 72% | 28.1% / 28% | 28.2% / 32% | 13.0% / 38% | 20.0% / 36% | 20.9% / 72% |

14 foreign markets (2x), multi-speed vs 200-day:
- Better return/drawdown in 8 of 14 over full history.
- 10 of 13 in 1990–2009.
- **Only 6 of 14 in 2010–26.**

- It smooths some eras (1950–99) but costs 1–3 points/yr in both recent US periods, and it does not help abroad recently. Faster signals mean more whipsaw in choppy markets. Rejected. The single 200-day switch stays.

## Round: batch 63, are the simulated leveraged funds accurate? (2026-12-04). SMALL OVERSTATEMENT, NO CHANGE

Script: `scripts/b63.py`. The backtests model a leveraged fund as L × index − (L−1) × (T-bill + 0.4%) − 0.95%/yr. Here that is compared with the real funds' total returns.

| Fund | Full history | Gap (real − sim) | 2015–26 gap | 2021–26 gap | daily corr. |
|---|---|---|---|---|---|
| SSO (2x S&P) | 2006–26: sim 15.9%, real 15.2% | −0.71%/yr | −0.25% | −0.31% | 0.996–0.999 |
| QLD (2x Nasdaq) | 2006–26: 25.5% vs 24.7% | −0.77% | −0.15% | −0.31% | 0.996–1.000 |
| UPRO (3x S&P) | 2009–26: 30.4% vs 29.8% | −0.55% | −0.77% | −0.82% | 0.999 |
| TQQQ (3x Nasdaq) | 2010–26: 37.5% vs 37.1% | −0.38% | −0.64% | −1.03% | 0.999 |

- The model tracks the real funds almost perfectly day to day, but overstates them slightly: about 0.3%/yr for 2x funds and 0.6–1.0%/yr for 3x funds recently, from swap financing costs above the assumed spread.
- Effect on results: the legs are half the core and the core is 60% of the account. Backtests are overstated by about 0.1–0.2 points/yr for B and 0.2–0.3 for C at whole-account level. That makes **C's edge over B about 0.1–0.2 points/yr smaller** than shown.
- This is well inside the 2–4 point execution haircut already in the planning numbers, so nothing changes.

## Round: batch 64, circuit breaker for Version C (2026-12-04). ~~ADOPTED~~ WITHDRAWN IN BATCH 67 (failed abroad)

Scripts: `scripts/b64.py` (real, scratchpad) and `scripts/b64p.py` (proxy). Pre-registered: keep −25%/20 days unless another setting is no worse anywhere and better overall.

| Real C core | 2002–13 | 2014–26 | 2002–26 |
|---|---|---|---|
| −25% / 20 days (current) | 15.3% / 26% | 22.6% / 33% | 19.0% / 33% |
| −20% / 20 days | 14.3% / 29% | 23.4% / 35% | 18.9% / 35% |
| −30% / 20 days | 15.3% / 26% | 24.8% / 33% | 20.1% / 33% |
| **−25% / 10 days** | **15.3% / 26%** | **25.3% / 33%** | **20.4% / 33%** |
| No breaker | 15.3% / 26% | 22.8% / **48%** | 19.1% / 48% |

The settings differ only in 2018, 2020 and 2024 (core return, current / 10-day / none):
- 2018: 6.0 / 9.9 / 9.9.
- 2020: 54.4 / **68.9** / 29.7.
- 2024: 27.6 / **49.8** / 49.7.

| Proxy 1929–2026 | 1929–49 | 1950–74 | 1975–99 | 2000–13 | 2014–26 | all |
|---|---|---|---|---|---|---|
| 3x legs, −25%/20d | 13.7% / 72% | 26.0% / 33% | 28.0% / 38% | 14.8% / 31% | 22.8% / 39% | 21.4% / 72% |
| **3x legs, −25%/10d** | **15.3% / 70%** | **26.4% / 33%** | **28.5% / 38%** | 14.8% / 31% | **26.0% / 34%** | **22.4% / 70%** |
| 3x legs, no breaker | 10.8% / 80% | 26.4% / 33% | 28.1% / 40% | 14.8% / 31% | 23.9% / 44% | 20.9% / 80% |
| 2x legs, −25%/20d (B) | 13.5% / 65% | 22.0% / 27% | 24.6% / 32% | 12.6% / 26% | 20.5% / 29% | 19.0% / 65% |
| 2x legs, −25%/10d | 12.0% / 66% | 22.3% / 27% | 24.5% / 33% | 12.6% / 26% | 20.5% / 29% | 18.7% / 66% |

- **Why it makes sense:**
  - A 3x core moves about 1.5x as fast as a 2x core. A −25%-in-20-days rule then fires in ordinary sharp corrections (Feb 2018, Aug 2024), sells near the low and misses the rebound.
  - A 10-day window fires only in true crashes (1929–32, 2020). In 2020 it fired *and* re-entered better.
  - The breaker itself is essential: without it, C's worst drop is 48–80%.
- For 3x legs the 10-day window is equal or better in every era since 1929. For the 2x legs (B) the current 20-day window remains best.
- **Adopted for Version C.** Caveat: the real-data gain comes from 3 events, and the proxy confirms the direction but not the size.
- Updated Version C core, real 2002–26: **about 20.4%/yr, worst drop 33%**.

## Round: batch 65, Version C with all its rules (2026-12-04). SUPERSEDED BY BATCH 67 (20-day breaker)

Script: `scripts/b65.py`. The C core with 3x SPY/QQQ legs, cap 2.5 and the 10-day breaker, plus dip trades in UPRO/TQQQ. Mix 60/25/15 with the 5-point band. No turn-of-month extra.

- Core: 2002–13 15.3% / DD 26%; 2014–26 25.3% / 33%; **2002–26 20.4% / 33%**.

| Whole account | 2015–20 | 2021–26 | 2015–26 | worst yr |
|---|---|---|---|---|
| B | 44.3% / 20% | 25.2% / 17% | 34.5% / 20% | −12% |
| **C** | **51.4% / 23%** | **30.5% / 20%** | **40.6% / 23%** | −14% |
| B, BTC fades from 2021 (safeguard) | | 19.2% / 20% | 31.6% / 20% | |
| **C, BTC fades from 2021 (safeguard)** | | **24.6% / 25%** | 37.7% / 25% | |

- With every C rule, C is the only version whose "BTC fades" case still clears 20% in 2021–26. That relies on 2021–26 US stocks trending well (batch 54 warning).
- PLAYBOOK expectations table updated.

## Round: batch 66, breaker window for Version A (2026-12-04). NO CHANGE

Script: `scripts/b66.py`. Margin core, 2002–26:
- −25%/20 days (current): 19.0% / DD 27%.
- −25%/10 days: 19.2% / **32%**.
- −30%/20 days: 18.4% / 36%.

The only difference is 2020. The current rule stays.

## Round: batch 67, independent check of the 10-day breaker on 14 foreign markets (2026-12-04). BATCH 64 WITHDRAWN

Script: `scripts/b67.py`. A 200-day trend leg in 2x or 3x funds per index, with a −25% breaker over 20 vs 10 trading days (cash until month end), vs no breaker.

| 3x legs | median CAGR 20d / 10d / none | median worst drop 20d / 10d / none | 10d beats 20d |
|---|---|---|---|
| Full history | 12.8% / 13.4% / 12.8% | 73% / 72% / 77% | **4 of 14** |
| 1990–2009 | 18.0% / 20.3% / 21.4% | 67% / 69% / 77% | **4 of 13** |
| 2010–26 | 2.3% / 2.6% / 2.5% | 64% / 67% / 68% | **6 of 14** |

For 2x legs, 10 days beats 20 days in only 3 of 14 markets.

- The median moves a little, but **the 20-day window wins in most individual markets.** The batch-64 US gain came from 3 events (2018, 2020, 2024), which is exactly the kind of result that does not repeat.
- **Batch 64 is withdrawn:**
  - Version C goes back to the −25%/20-day breaker shared with A and B. `signals.py` is reverted.
  - The 10-day window is listed as unconfirmed.
  - The breaker itself is confirmed: without one, drops are deeper in most markets.
- Corrected Version C numbers (3x legs, 3x dip funds, 20-day breaker):
  - Core 2002–26: **19.0% / 33%**.
  - Whole account 2015–20: 50.0% / 23%. 2021–26: **28.5% / 23%**. 2015–26: **38.9% / 23%**.
  - If BTC had faded from 2021: 2021–26 21.8% / 28%.
- PLAYBOOK and the weekly task were corrected.

## Round: batch 68, faster re-entry after the circuit breaker (2026-12-04). REJECTED

Script: `scripts/b68.py`. After the breaker fires, get back in as soon as the index's 10-day volatility is below its 60-day average, instead of waiting for the next rebalance.
- 14 foreign markets, 2x: median 10.5% either way. Better in 4, worse in 3, the same in 7.
- 3x: 13.3% vs 13.4%. Better in 8, worse in 6.
- US proxy 1929–2026: 19.1% vs 19.0% (2x), 21.6% vs 21.4% (3x). Every era is within ±0.6 points.

No meaningful effect anywhere, so the real-data test was skipped. Rejected.

## Round: batch 69, what cheaper borrowing is worth for Version A (2026-12-04). PLAYBOOK NOTE

Script: `scripts/b69.py`. Margin core at different borrow costs over T-bills:

| Borrow rate | 2002–13 | 2014–26 | 2002–26 |
|---|---|---|---|
| T-bills + 0.5% (box-spread financing) | 15.1% / 24% | 25.7% / 27% | **20.5% / 27%** |
| T-bills + 1.5% (low-cost broker tier) | 14.6% / 24% | 25.0% / 27% | 19.9% / 27% |
| T-bills + 3% (assumed in all backtests) | 13.8% / 25% | 24.0% / 27% | 19.0% / 27% |
| T-bills + 6% (typical retail) | 12.2% / 26% | 22.0% / 28% | 17.2% / 28% |

- Each 1 point of borrow cost is worth about 0.5–0.6 points/yr of core return, and about 0.4 at whole-account level (70% core). This is a cost saving, not an edge, so it is certain if you can get the rate.
- Box spreads (borrowing through an SPX options combination) get close to T-bills + 0.3–0.5%, but they need options approval and care. **Not for a beginner.** A broker with a low-cost margin tier is the practical step.

## Round: batch 70, does dip rule A (RSI(2)) work abroad? (2026-12-04). SUPPORTED, BUT SMALLER

Script: `scripts/b70.py`. Rule A (RSI(2) < 10 above the 200-day average, exit above the 5-day average) on 14 foreign indices. The edge is the average return per day in a trade minus the average of all days.

| | Edge positive in | Median edge per day in trade |
|---|---|---|
| 1990–2009 | 10 of 14 markets | +2.8 bp |
| 2010–26 | 11 of 14 markets | +5.1 bp |
| US (SPY, 1990–2026, for reference) | — | about +11.8 bp |

- Unlike rule B (IBS, which failed abroad in batch 42), **rule A is a real, widespread effect**: positive in most markets in both periods.
- It is about half as strong abroad as in the US. Expect the US backtest gain from the dip sleeve to be optimistic by roughly half.
- This supports keeping rule A, and C's choice to trade it with 3x funds. With a smaller edge, the 3x version earns less but stays positive.

## Round: batch 71, Monday rule and turn-of-month effect abroad (2026-12-04)

Script: `scripts/b71.py`. Edge = average return on the days held minus the average of all days, across 14 foreign indices.

| | 1990–2009 | 2010–26 |
|---|---|---|
| Dip rule C (Monday down → hold Tuesday) | positive in 10 of 14, median +4.9 bp | **positive in 13 of 14, +6.5 bp** |
| Turn-of-month (last day + first 3) | positive in **14 of 14**, +12.1 bp | positive in 8 of 14, **+0.7 bp** |

- **Rule C is a broad effect abroad**, and stronger recently. Its US off-switch is currently OFF (the trailing 3-year excess is −4%). The off-switch stays in charge, but this supports keeping the rule in the system.
- **The turn-of-month effect has faded worldwide since 2010**, not just in the US. This confirms batch 52: it stays only an optional extra for Version C, with low expectations.

## Round: batch 72, foreign-ETF dip trades with the idle dip reserve (2026-12-04). REJECTED

Script: `scripts/b72.py`. When no US dip trade is open, the idle reserve trades rules A (RSI2) and C (Monday) on US-listed EFA, EWJ, EWG, EWU, EWC and EWZ at 1x. The same off-switch applies, with 0.1% per trade.
- Whole account:
  - B: 2015–20 44.1% vs 44.3%; 2021–26 24.4% vs 25.2%.
  - C: 50.6% vs 50.0%; 27.7% vs 28.5%.
- The foreign add-on on its own lost money in most years (median −6%/yr on the reserve, 2008–26).
- The local-index edges in batches 70–71 do not carry over to **US-listed** foreign ETFs. These trade while their home markets are closed, so their US-hours prices partly reflect the next day's foreign moves, and the short-term reversal pattern is lost. Costs on the smaller funds add to it.
- Rejected.

## Round: batch 73, RSI(2) dip rule on US small caps (2026-12-04). REJECTED

Script: `scripts/b73.py`. Rule A on IWM, traded via UWM (B) or TNA (C) with the dip reserve, as a 4th rule.

Edge per day in a trade vs all days, Fama-French size portfolios:

| Portfolio | 1929–59 | 1960–89 | 1990–2026 |
|---|---|---|---|
| Small 30% | −6.6 bp | −27.3 bp | −6.7 bp |
| Middle 40% | −8.9 bp | −21.5 bp | −0.8 bp |
| Large 30% | −5.3 bp | −6.8 bp | +12.8 bp |

IWM: 2001–13 +12.2 bp; 2014–26 +3.1 bp.

Whole account:
- B: 2015–20 43.8% vs 44.3%; 2021–26 24.3% vs 25.2%.
- C: 49.2% vs 50.0%; 28.0% vs 28.5%.

- Worse in both halves. Before 1990, buying short-term dips *lost* money in every size group: daily returns then trended rather than reverted, especially in small caps.
- The dip edge is a large-cap, post-1990 phenomenon, consistent with batches 49 and 59. Rejected.

## Round: batch 74, Version A with dip trades in 3x funds (2026-12-04). REJECTED BY THE PRE-REGISTERED RULE

Script: `scripts/b74.py`. Version A's dip trades go into UPRO/TQQQ at the same dollars, instead of SSO/QLD.

| Version A | 2015–20 | 2021–26 | 2015–26 | worst yr |
|---|---|---|---|---|
| Dip in SSO/QLD (current) | 58.5% / 22% | 33.9% / 23% | 45.8% / 23% | −17% |
| Dip in UPRO/TQQQ | 63.7% / 24% | 36.4% / 26% | 49.5% / 26% | −20% |
| Current, BTC fades from 2021 | | 26.4% / 26% | | −9% |
| UPRO/TQQQ, BTC fades from 2021 | | 28.7% / 27% | | −12% |

- More return in both halves (+2.5 to +5 points/yr), but **the drawdown and worst year get worse by 2–3 points.** In C the dip trades come out of a cash reserve; in A they sit on top of an already margined account, so 3x stacks leverage on leverage.
- Fails the pre-registered "no deeper drawdown" condition. Not added to A. Anyone wanting this risk level should use Version C.

## Round: batch 75, let the oil-filter cash trade the dip rules (2026-12-04). REJECTED, AND DANGEROUS

Script: `scripts/b75.py`. While the oil filter holds the core in cash, that cash would also run the dip trades, the same way the dip reserve does.

S&P RSI(2) edge per day in a trade:
- During oil spikes: 1950–99 +5.9 bp; 2000–26 +4.6 bp.
- Outside oil spikes: +0.1 bp; +11.9 bp.

| Whole account | 2015–20 | 2021–26 | 2015–26 |
|---|---|---|---|
| B current | 44.3% / 20% | 25.2% / 17% | 34.5% / 20% |
| B + oil-cash dip trades | 49.3% / 20% | 24.8% / **34%** | 36.6% / 34% |
| C current | 50.0% / 23% | 28.5% / 23% | 38.9% / 23% |
| C + oil-cash dip trades | 56.8% / 23% | 26.7% / **46%** | 41.0% / 46% |

- Oil spikes often coincide with bear markets (2008, 2022). Leveraged dip-buying with 4x the usual money in the 2022 bear market would have pushed drawdowns from 17–23% to 34–46%.
- The oil filter's cash is protection and must stay cash. Rejected.

## Batch 76: idle cash in short Treasuries (SHY) instead of T-bills — rejected

Much of the account sits in cash (the dip reserve on about three days in four, the BTC sleeve's cash part, the whole core during oil-filter months). Idea: hold it in SHY (1–3 year Treasuries), which usually pays a little more than T-bills. Pre-registered: adopt only if better in both halves and never more than 1 point worse in any calendar year. Script: `scripts/b76.py`.

| Whole account (60/25/15) | 2015–20 | 2021–26 | 2015–26 | worst year vs current |
|---|---|---|---|---|
| B, T-bills (current) | 44.3% / DD 20% | 25.2% / DD 17% | 34.5% / DD 20% | — |
| B, SHY in dip reserve | 44.5% / 19% | 24.8% / 18% | 34.4% / 19% | −0.6 pts |
| B, SHY reserve + BTC cash | 44.7% / 19% | 24.9% / 19% | 34.5% / 19% | −1.6 pts |
| B, SHY for all idle cash | 44.8% / 19% | 23.7% / 23% | 33.9% / 23% | −4.6 pts |
| C, T-bills (current) | 50.0% / 23% | 28.5% / 23% | 38.9% / 23% | — |
| C, SHY in dip reserve | 50.2% / 23% | 28.1% / 23% | 38.8% / 23% | −0.6 pts |
| C, SHY reserve + BTC cash | 50.4% / 23% | 28.0% / 22% | 38.9% / 23% | −1.1 pts |
| C, SHY for all idle cash | 50.5% / 23% | 26.9% / 25% | 38.3% / 25% | −4.5 pts |

SHY minus T-bills by year: +0.4% to +2.6% in 2015–20, but −5.9% in 2022 and negative in 2021, 2023, 2024 and 2026.

Pre-2000 check (2-year Treasury total return minus T-bills, from FRED DGS2/DTB3): +1.2%/yr in 1976–99 and +0.5%/yr in 2000–26, but negative in 9 of the 24 years from 1976 to 1999 (1977–80, 1994: −2% to −5%). During oil-spike months it **lost** 0.8%/yr before 2000. That is exactly when the core sits in cash: oil spikes come with rising rates, and short bonds fall when rates rise.

**Verdict: rejected.** Every variant is worse in 2021–26 and fails the worst-year test. Keep idle cash in T-bills or a money-market fund. The small gain in calm years is paid back, with interest, in the years when it matters (2022, 1979–80).

## Batch 77: pre-holiday trades with the idle dip reserve — adopted as an option for C

The day before a market holiday has been one of the best-documented calendar effects since the 1980s (Lakonishok–Smidt 1988, Ariel 1990). Idea: like the turn-of-month trade (batch 52), use the idle dip reserve to hold UPRO (C) or SSO (B) for the last session before each NYSE holiday. Script: `scripts/b77.py`. Pre-registered: the effect must hold in every era before 2000 and after, and the trade must help in both halves of 2015–26 on top of the current setup.

S&P 500 average daily return (bp):

| Period | Pre-holiday days | Other non-turn-of-month days |
|---|---|---|
| 1928–49 | +43.5 (n=236, 63% up) | −3.4 |
| 1950–74 | +29.8 (n=255, 71% up) | −1.1 |
| 1975–99 | +15.6 (n=203, 60% up) | +3.1 |
| 2000–13 | +8.6 (n=127, 56% up) | −0.1 |
| 2014–26 | +11.8 (n=121, 64% up) | +4.5 |

It has shrunk since it became known, but it never went away. That is better support than turn-of-month, which has faded to nothing since 2014.

| Whole account (60/25/15) | 2015–20 | 2021–26 | 2015–26 |
|---|---|---|---|
| B, current | 44.3% / DD 20% | 25.2% / 17% | 34.5% / 20% |
| B + pre-holiday | 44.4% / 19% | 25.7% / 17% | 34.8% / 19% |
| B + turn-of-month + pre-holiday | 45.4% / 19% | 26.8% / 17% | 35.8% / 19% |
| C, current | 50.0% / 23% | 28.5% / 23% | 38.9% / 23% |
| C + pre-holiday | 49.7% / 22% | 29.2% / 23% | 39.1% / 23% |
| C + turn-of-month (batch 52 option) | 52.1% / 23% | 29.5% / 24% | 40.4% / 24% |
| C + turn-of-month + pre-holiday | 52.4% / 23% | 30.3% / 24% | 41.0% / 24% |

**Verdict: adopted as part of C's optional calendar trades.** On top of turn-of-month it adds 0.3 points in 2015–20 and 0.8 in 2021–26 with no deeper drop. On its own it was slightly worse in 2015–20, so the gain is small and partly luck. Expect about +0.3 to +0.6 points a year. `BOOST=1 python3 scripts/dip_signals.py` now prints the next holiday's buy and sell dates (the NYSE holiday list in the script runs through 2027 and needs extending each year).

## Batch 78: pre-FOMC drift with the idle dip reserve — rejected (faded)

Lucca and Moench (2015) found that stocks rose about 0.5% in the day before scheduled Fed (FOMC) announcements. Idea: hold UPRO/SSO with the idle dip reserve from the close before each announcement day to its close. Dates: 247 scheduled meetings from 1996 to 2026, taken from the minutes links on federalreserve.gov (`data/fomc_dates.txt`). Script: `scripts/b78.py`.

| S&P 500, bp/day | FOMC day | day before | other days |
|---|---|---|---|
| 1996–2003 | +18.8 (58% up) | +35.3 | +2.1 |
| 2004–10 | +52.4 (62% up) | +15.7 | −0.6 |
| 2011–18 | +9.7 (48% up) | +2.5 | +3.6 |
| 2019–26 | +10.0 (47% up) | +5.9 | +6.0 |

On 14 foreign indices (which close before the 2pm ET announcement), FOMC days beat other days by 38 bp in 1996–2010 (14 of 14 markets) and by 11 bp since 2011 (12 of 14). The effect was real, but most of it went away after it was published.

| Whole account | 2015–20 | 2021–26 | 2015–26 |
|---|---|---|---|
| C, current | 50.0% / DD 23% | 28.5% / 23% | 38.9% / 23% |
| C + FOMC day | 49.9% / 23% | 28.5% / 21% | 38.9% / 23% |
| C + turn-of-month + pre-holiday (batch 77) | 52.4% / 23% | 30.3% / 24% | 41.0% / 24% |
| C + turn-of-month + pre-holiday + FOMC | 52.6% / 23% | 29.7% / 24% | 40.8% / 24% |
| B + turn-of-month + pre-holiday | 45.4% / 19% | 26.8% / 17% | 35.8% / 19% |
| B + turn-of-month + pre-holiday + FOMC | 45.7% / 19% | 26.4% / 17% | 35.8% / 19% |

**Verdict: rejected.** It adds nothing in 2015–26 and is worse in 2021–26 on top of the batch 77 calendar trades. The contrast with the pre-holiday effect (batch 77), which held through 2026, is a useful reminder: a published edge often fades.

## Batch 79: the pre-holiday effect abroad — faded since 2010 (batch 77 kept as optional, expectations lowered)

The batch 67 lesson says every adoption needs a check abroad as well as before 2000. Script: `scripts/b79.py`. For each of 14 foreign indices, a pre-holiday day is a session followed by a weekday with no trading, using that market's own calendar. Edge = average return on pre-holiday days minus all other days.

| | 1990–2009 | 2010–26 |
|---|---|---|
| Markets with a positive edge | **12 of 14** | 7 of 14 |
| Median edge | **+14.2 bp** | +0.5 bp |
| Mean edge | +13.7 bp | +2.2 bp |

Caveat: Yahoo's foreign data has missing days that this method counts as holidays (for example, Australia shows about 450 "holidays"), which dilutes the edge somewhat. Even so, the picture matches turn-of-month (batch 71): strong abroad until about 2010, close to zero since. In the US it is still present (+11.8 bp against +4.5 bp on other days in 2014–26), but a US-only survival is weaker evidence.

**Verdict:** the batch 77 pre-holiday trade stays an *optional* extra for Version C, like turn-of-month, with the expected gain cut to about 0 to +0.5 points a year. Nothing else changes. The batch 67 rule did its job: it stops us from over-trusting a 2015–26 backtest.

## Batch 80: overnight drift with the idle dip reserve — rejected

Since the 1990s, most US stock gains have come overnight (close to next open), not during the trading day. Idea: when no dip trade is open, hold UPRO (C) or SSO (B) with the reserve from each close to the next open. Script: `scripts/b80.py`.

The effect is real and broad. Average overnight vs intraday return, 1x ETFs, bp/day:

| | 1994–2009 overnight | intraday | 2010–26 overnight | intraday |
|---|---|---|---|---|
| SPY | +4.4 | −0.7 | +3.7 | +2.0 |
| QQQ | +6.2 | −4.1 | +5.1 | +2.3 |
| IWM | +5.5 | −2.2 | +5.3 | −0.3 |

Overnight beat intraday in 14 of 14 US stock ETFs in 1994–2009, and in 12 of 14 in 2010–26. UPRO's overnight return, compounded: +57% in 2021 and +71% in 2024, but −42% in 2022.

| Whole account | 2015–20 | 2021–26 | 2015–26 |
|---|---|---|---|
| C, current | 50.0% / DD 23% | 28.5% / 23% | 38.9% / 23% |
| C + overnight, 2 bp per side | 50.9% / 26% | 25.3% / 28% | 37.6% / 28% |
| C + overnight, 4 bp per side | 49.2% / 26% | 24.3% / 29% | 36.3% / 29% |
| B, current | 44.3% / 20% | 25.2% / 17% | 34.5% / 20% |
| B + overnight, 2 bp per side | 44.8% / 23% | 22.8% / 24% | 33.4% / 24% |

**Verdict: rejected.** The trade is in the market almost every night (the reserve is idle about 3 days in 4). That makes it a near-permanent extra stock position, and it deepens the worst drop by 3–5 points. Trading twice a day costs about 10%/yr of the reserve even at 2 bp per side. On top of that, the reserve gives up T-bill interest for the whole day to earn only the overnight part. The calendar trades (batches 52 and 77) work better because they are in the market only on a few chosen days.

## Batch 81: invest the BTC sleeve's idle cash in stocks — rejected

The BTC trend sleeve is out of bitcoin entirely on 31% of days and holds 47% cash on average. Idea: put that cash in the core, or in SPY with a 200-day trend filter, instead of T-bills. Script: `scripts/b81.py`. Pre-registered: better in both halves, with a worst drop no more than 1 point deeper. "BTC fade" = bitcoin earns T-bills −20%/yr from 2021 while the trend rule still runs.

| Whole account | 2015–20 | 2021–26 | 2015–26 | BTC fade 2021–26 |
|---|---|---|---|---|
| B, current | 44.3% / DD 20% | 25.2% / 17% | 34.5% / 20% | 16.0% / 16% |
| B, idle BTC cash in the core | 45.0% / 23% | 27.7% / 18% | 36.2% / 23% | 18.4% / 17% |
| B, idle BTC cash in SPY 200-day trend | 45.3% / 22% | 25.5% / 19% | 35.1% / 22% | 16.4% / 17% |
| C, current | 50.0% / 23% | 28.5% / 23% | 38.9% / 23% | 18.3% / 22% |
| C, idle BTC cash in the core | 48.2% / 28% | 29.6% / 26% | 38.7% / 28% | 20.0% / 25% |
| C, idle BTC cash in SPY 200-day trend | 50.5% / 23% | 28.5% / 22% | 39.2% / 23% | 18.4% / 21% |

**Verdict: rejected.** This is not a new edge, just more stock exposure. B gains 1–2 points but its worst drop deepens by 2–3 points. C gains nothing in 2021–26, and with its 3x core the drop deepens by 5 points. Bitcoin's downtrends (2018, 2022) overlap with stock sell-offs, so the cash is most useful exactly when bitcoin is out.

## Batch 82: a dip-buy rule on bitcoin — rejected (fails on other coins)

Idea: let the idle dip reserve buy bitcoin on short-term dips, using the S&P rule A (RSI(2) below 10 while above the 200-day average; sell on a close above the 5-day average). Pre-registered: before any whole-account test, the edge must be positive on most of 8 other coins in **both** 2014–19 and 2020–26. Script: `scripts/b82.py`. Edge = average daily return while in a trade minus the average of all days.

| Rule | 2014–19 | 2020–26 |
|---|---|---|
| RSI(2)<10 and above 200-day (rule A) | positive in 2 of 8 coins, median −30 bp (BTC +13) | positive in 8 of 9, median +13 bp (BTC +31) |
| RSI(2)<10 in any trend | 0 of 9, median −47 bp | 5 of 9, median +5 bp |

**Verdict: rejected.** Coins swung from no edge or a negative one to a positive one, which looks like a regime, not a stable effect. Crypto moves 3–5% a day, so edges of 10–30 bp over a few hundred days are within noise. Crypto has mostly shown short-term *momentum*, which is what the existing trend sleeve already uses (batch 43). No whole-account test was run.

## Batch 83: unemployment-trend filter on top of the oil filter — rejected for the cores

"Growth-trend timing": move out of stocks when the unemployment rate (published with a one-month lag) is above its 12-month average **and** the market is below its 10-month average. The aim was to cover a bear market with no oil spike (batch 35's weak spot). Script: `scripts/b83.py`. Pre-registered: the real cores must improve in both 2000–13 and 2014–26.

US market with dividends (Fama-French), monthly:

| | 1950–74 | 1975–99 | 2000–26 | Time out |
|---|---|---|---|---|
| Buy & hold | 9.4% / DD 46% | 17.4% / 30% | 8.5% / 50% | 0% |
| Oil filter (current) | 11.0% / 33% | 14.9% / 17% | 10.7% / 32% | 17% |
| Oil + unemployment-trend | 11.2% / **23%** | 15.3% / 17% | 10.5% / **20%** | 25% |
| Oil + 10-month trend alone | 10.1% / 16% | 12.8% / 17% | 9.0% / 9% | 35% |

On the plain market it works as advertised: about the same return, and a much smaller worst drop in 1950–74 and 2000–26 (it got out in 2001–02).

The real cores, daily:

| | 2000–13 | 2014–26 | 2000–26 | 2020 |
|---|---|---|---|---|
| B core, current | 10.7% / 21% | 20.8% / 28% | 15.4% / 28% | +50% |
| B core + unemployment-trend | 12.2% / 21% | 18.5% / 28% | 15.1% / 28% | +42% |
| C core, current | 12.5% / 29% | 22.6% / 33% | 17.2% / 33% | +54% |
| C core + unemployment-trend | 14.4% / 24% | 19.7% / 33% | 16.9% / 33% | +45% |

**Verdict: rejected for the cores.** It helps in 2000–13 (2001–02) but costs 2–3 points a year in 2014–26. It sold after the 2020 crash and gave false alarms in 2019, 2023 and 2025, and it did nothing in 2022, which had no unemployment rise. The cores already hold SPY/QQQ with 200-day trend filters, so most of its protection is already there. A useful finding for a plain index investor, but not for this system.

## Batch 84: gold instead of T-bills while the oil filter has the core in cash — rejected

Oil spikes are inflation scares, and gold is the classic inflation hedge. Idea: during oil-filter months, hold gold (GLD) instead of T-bills, either always or only when gold is above its 10-month average. Script: `scripts/b84.py`. Pre-2000 data: monthly London gold price from the public `datasets/gold-prices` file, 1971–2026. Pre-registered: gold must beat T-bills during spikes before and after 2000, and the real cores must improve in both 2005–13 and 2014–26.

Gold minus T-bills during oil-filter months, per year: 1971–85 **+26%**, 1986–99 −7%, 2000–12 +9%, 2013–26 −5%. By episode, one stands out, 1979–80 at +63%. Most others were between −11% and +3%; 2021–22 was −8%.

| Core | 2005–13 | 2014–26 | 2005–26 |
|---|---|---|---|
| B, current (T-bills in spikes) | 15.4% / DD 20% | 20.8% / 28% | 18.6% / 28% |
| B, gold in spikes | 22.0% / 30% | 19.1% / 28% | 20.3% / 30% |
| B, gold in spikes if above 10-month average | 20.7% / 27% | 20.1% / 28% | 20.3% / 28% |
| C, current | 18.6% / 26% | 22.6% / 33% | 20.9% / 33% |
| C, gold in spikes | 25.4% / 30% | 20.9% / 33% | 22.7% / 33% |
| C, gold in spikes if above 10-month average | 24.1% / 29% | 21.9% / 33% | 22.8% / 33% |

**Verdict: rejected.** The whole gain comes from the 2005–12 gold bull market, plus 1979–80 before 2000. Since 2013 it costs 1–2 points a year, and in 2005–13 it deepened the worst drop. Gold is not a reliable oil-spike hedge outside the 1970s. The oil filter's cash is meant to be safe, and it should stay safe.

## Batch 85: option-expiration week with the idle dip reserve — rejected

Traders often say stocks drift up in the week of monthly option expiration (the week that ends on the 3rd Friday). Idea: hold UPRO/SSO with the idle dip reserve during that week. Script: `scripts/b85.py`. Pre-registered: the S&P edge must be positive in 1983–99, 2000–13 and 2014–26; 1950–82, before index options, serves as a placebo.

| S&P 500, bp/day | Opex week | Week after | Other days |
|---|---|---|---|
| 1950–82 (placebo) | +1.9 | −2.1 | +5.5 |
| 1983–99 | +9.8 | −2.0 | +7.8 |
| 2000–13 | +2.2 | −0.1 | +1.9 |
| 2014–26 | **+0.4** | +7.8 | +5.5 |

| Whole account | 2015–20 | 2021–26 | 2015–26 |
|---|---|---|---|
| C, current | 50.0% / DD 23% | 28.5% / 23% | 38.9% / 23% |
| C + opex week | 45.8% / 24% | 26.7% / 25% | 36.0% / 25% |
| C + turn-of-month + pre-holiday (batch 77) | 52.4% / 23% | 30.3% / 24% | 41.0% / 24% |
| C + turn-of-month + pre-holiday + opex week | 46.8% / 24% | 28.0% / 24% | 37.2% / 24% |

**Verdict: rejected.** There is no opex-week edge in any period; the days are about average or worse. Holding 3x funds for a whole week also ties up the reserve when a real dip signal might come, and since 2014 it cost about 3 points a year.

## Batch 86: Version C's dip reserve before 2000 (3x S&P, dip rules + calendar trades) — supports keeping the options

A pre-2000 check of the whole dip reserve as Version C runs it. The 3x S&P fund is simulated from the Fama-French total market (daily, with T-bill financing and a 0.95% fee). It trades dip rules A (RSI(2)) and C (Monday down) with the 3-year off-switch, plus the optional calendar trades (turn-of-month and pre-holiday) on idle days. Rule B (QQQ) has no pre-1985 data, so it is left out. Script: `scripts/b86.py`. This shows the reserve on its own, which is 15% of the account.

| Reserve held in | 1950–69 | 1970–89 | 1990–2009 | 2010–26 |
|---|---|---|---|---|
| T-bills | 2.8% | 7.5% | 3.8% | 1.5% |
| Dip rules A+C (3x) | 0.8% / DD 38% | 7.1% / 31% | 18.1% / 51% | 16.4% / 45% |
| Dip rules + calendar trades (3x) | **27.9% / 21%** | **27.4% / 44%** | **26.3% / 51%** | **25.0% / 46%** |
| Calendar trades only (3x) | 34.0% / 20% | 31.1% / 41% | 16.0% / 50% | 11.7% / 38% |

Same-exposure check: the calendar trades only vs the same number of **random** days each year, also in 3x (200 draws):

| | 1950–69 | 1970–89 | 1990–2009 | 2010–26 |
|---|---|---|---|---|
| Calendar trades | 34.0% | 31.1% | 16.0% | 11.7% |
| Random days (median) | 8.3% | 7.9% | 4.2% | 7.2% |
| Share of random draws beaten | 100% | 100% | 100% | 77% |

Findings:
- **The dip rules alone added nothing before 1990** (matching batches 25–30 and 49). The off-switch keeps the damage small, but they are a post-1990 effect.
- **The calendar trades carried the reserve in every era.** They beat random days by a wide margin through 2009. Since 2010 the edge over random days is small (11.7% vs 7.2%, better than 77% of draws), which matches batches 77 and 79: real, but fading.
- **The combination beat T-bills by 20+ points a year on the reserve in all four eras** (about +3 points a year on the whole account). Its drops are large (the reserve on its own falls 44–51%), but it is only 15% of the account.

**Verdict:** no change to the rules. This is the strongest pre-2000 support so far for keeping the reserve active in Version C, and it supports the calendar trades staying as options. The planning numbers stay as in batch 79, because most of the edge since 2010 is just being in the market more often.

## Batch 87: calendar trades offered to Version B as an option (SSO)

Batches 52 and 77 offered the calendar trades (turn-of-month and pre-holiday) only to Version C, and B was left out to keep it simple. The evidence for B is the same. In the 2015–26 whole-account test (batch 77), B with both trades made 45.4% / DD 19% in 2015–20 (vs 44.3% / 20%), 26.8% / 17% in 2021–26 (vs 25.2% / 17%) and 35.8% / 19% overall (vs 34.5% / 20%). Script: `scripts/b87.py` (batch 86 with a simulated 2x fund).

| Reserve on its own (2x S&P) | 1950–69 | 1970–89 | 1990–2009 | 2010–26 |
|---|---|---|---|---|
| T-bills | 2.8% | 7.5% | 3.8% | 1.5% |
| Dip rules A+C | 1.4% / DD 25% | 7.0% / 21% | 13.1% / 36% | 11.2% / 32% |
| Dip rules + calendar trades | 18.5% / 14% | 20.1% / 28% | 18.6% / 37% | 16.8% / 33% |
| Calendar trades only | 22.9% / 13% | 23.1% / 25% | 12.5% / 36% | 8.8% / 27% |
| Same number of random days (median) | 6.6% | 8.2% | 4.8% | 5.8% |
| Share of random draws beaten | 100% | 100% | 100% | 76% |

**Decision:** an optional extra for Version B as well, with SSO. The expectation is the same as for C: about 0 to +0.5 points a year, because the effects have faded since 2010 (batches 71, 79). `python3 scripts/dip_signals.py` now prints the calendar dates for every version (SSO by default, UPRO with `BOOST=1`).

## Batch 88: cost and timing stress for the calendar trades — options stay, with a cost limit

The calendar trades (turn-of-month + pre-holiday, batches 52, 77, 87) mean about 17 round trips a year. Script: `scripts/b88.py`. Pre-registered: they stay as options only if they still beat "no calendar trades" in both halves at 10 bp per side.

| Whole account | 2015–20 | 2021–26 | 2015–26 |
|---|---|---|---|
| B, no calendar trades | 44.3% / DD 20% | 25.2% / 17% | 34.5% / 20% |
| B, 4 bp per side (baseline) | 45.4% / 19% | 26.8% / 17% | 35.8% / 19% |
| B, 10 bp | 44.9% / 19% | 26.3% / 18% | 35.3% / 19% |
| B, 20 bp | 44.1% / 19% | 25.5% / 18% | 34.6% / 19% |
| B, entered one day late | 46.1% / 20% | 25.7% / 17% | 35.6% / 20% |
| C, no calendar trades | 50.0% / 23% | 28.5% / 23% | 38.9% / 23% |
| C, 4 bp per side (baseline) | 52.4% / 23% | 30.3% / 24% | 41.0% / 24% |
| C, 10 bp | 51.8% / 23% | 29.8% / 24% | 40.5% / 24% |
| C, 20 bp | 50.7% / 23% | 28.8% / 25% | 39.4% / 25% |
| C, entered one day late | 53.3% / 22% | 28.1% / 25% | 40.3% / 25% |

**Verdict:** the options stay. They pass at 10 bp per side in both versions. At 20 bp the gain is nearly gone (B is below "none" in 2015–20). UPRO and SSO normally cost 1–3 bp per side with market-on-close or limit orders, so this is only a problem with a wide-spread broker or market orders at the open. Entering a day late mostly keeps the gain overall but lost in 2021–26 for C, so stick to the printed dates. PLAYBOOK note: skip the calendar trades if your all-in cost is above about 10 bp per side.

## Batch 89: a bigger dip reserve (20–30%) now that it runs calendar trades — rejected

With the calendar trades, the reserve is busy more often, so maybe it deserves more than 15%. Pre-registered: a bigger reserve must raise return in every era of the long proxy without a deeper worst drop. Script: `scripts/b89.py`. Pre-2000 proxy: B core (batch 35 "simple + oil") plus the batch 87 2x reserve (dip rules + calendar trades), no BTC, monthly rebalance.

| Reserve share | 1950–69 | 1970–89 | 1990–2009 | 2010–26 |
|---|---|---|---|---|
| **15% (current)** | 24.0% / DD 24% | 21.2% / 28% | 16.5% / 32% | 21.7% / 27% |
| 20% | 23.8% / 23% | 21.2% / 28% | 16.7% / 33% | 21.5% / 26% |
| 25% | 23.5% / 23% | 21.2% / 28% | 17.0% / 33% | 21.4% / 26% |
| 30% | 23.3% / 22% | 21.2% / 27% | 17.2% / 33% | 21.2% / 25% |

**Verdict: rejected; keep 15%.** The reserve and the core earn about the same over the long run, so changing the split hardly moves the return. A bigger reserve only shaves 1–2 points off the worst drop in some eras and costs a little in others. The real 2015–26 test was not needed under the pre-registered rule.

## Batch 90: a band around the 200-day average for the trend legs — rejected (US-recent only)

Idea: cut false switches by going in only when the price is b% above the 200-day average and out only when it is b% below. Script: `scripts/b90.py`. Pre-registered: a band must beat no band in every US era since 1950, and in most of 14 foreign markets in both 1990–2009 and 2010–26.

| US total market 3x, S&P 200-day signal | 1950–69 | 1970–89 | 1990–2009 | 2010–26 | Switches/yr |
|---|---|---|---|---|---|
| **No band (current)** | 34.3% / DD 34% | 22.8% / 42% | 14.6% / 65% | 17.8% / 53% | 5.9 |
| 1% band | 30.6% / 37% | 22.4% / 47% | 15.1% / 54% | 19.8% / 59% | 2.5 |
| 2% band | 24.8% / 48% | 20.6% / 57% | 14.8% / 55% | 21.7% / 57% | 1.7 |
| 3% band | 25.3% / 41% | 20.9% / 54% | 19.0% / 51% | 23.1% / 57% | 1.1 |

The 2x version shows the same pattern. Abroad (2x), every band was worse than no band in most markets: in 2010–26 a band won in only 2–5 of 14 markets (median −0.8 to −1.3 points), and in 1990–2009 in 5–6 of 13.

**Verdict: rejected.** A band looks great in the US since 1990 (up to +5 points a year at 3x since 2010), but it costs 4–9 points a year in 1950–69, loses in 1970–89 and loses abroad. That is the batch 67 trap again: a recent-US-only improvement. The plain 200-day switch stays.

## Batch 91: trend-leg variants (150/250-day, month-end checks, 1x when below) — all rejected

Script: `scripts/b91.py`. Pre-registered: adopt only if better in every US era since 1950 and in most of 14 foreign markets in both 1990–2009 and 2010–26.

| US total market 3x | 1950–69 | 1970–89 | 1990–2009 | 2010–26 |
|---|---|---|---|---|
| **Current: 200-day, checked daily, cash below** | 34.3% / DD 34% | 22.8% / 42% | 14.6% / 65% | 17.8% / 53% |
| 150-day | 35.4% / 28% | 26.2% / 43% | 12.8% / 76% | 12.6% / 66% |
| 250-day | 30.0% / 37% | 23.9% / 48% | 17.0% / 60% | 17.3% / 55% |
| 200-day, month-end checks only | 27.1% / 46% | 16.2% / **76%** | 18.4% / 56% | 20.5% / 64% |
| 200-day, hold 1x (not cash) when below | 33.3% / 38% | 19.8% / 63% | 13.6% / 74% | 23.3% / 56% |

The 2x results rank the same way. Abroad (2x, variant minus current):
- 150-day: better in 9 of 13 in 1990–2009 but only 5 of 14 since 2010.
- 250-day: better in 5 of 13 and 5 of 14, with deeper drops.
- Month-end checks: 7 of 13 and 9 of 14, but the drop was 10 points deeper in 1990–2009.
- 1x when below: better in all 14 markets since 2010 (+4.2 points), but in only 4 of 13 in 1990–2009 (−2.3 points, drop 16 points deeper).

**Verdict: all rejected.** Each variant wins in some eras and loses badly in others:
- Month-end checks would have sat through the 1987 crash at 3x (a 76% drop).
- "1x when below" is a bet that dips always recover, which was true after 2010 and false before.

The daily 200-day switch to cash is the robust middle, and it stays. This also replaces an earlier memory-note finding that monthly checks were more robust for 3x: that came from a 1999–2026 test only, and it does not hold over 1970–89.

## Batch 92: absolute-momentum check on the top-5 picks — rejected

Idea: if a top-5 strategy's own 12-month return is negative, hold cash in its slot instead (top-5 is relative strength, and this adds an absolute check). Script: `scripts/b92.py`. Pre-registered: it must help in every era of the long SIMPLE proxy before the real test is run.

| SIMPLE proxy (oil filter on) | 1929–49 | 1950–74 | 1975–99 | 2000–13 | 2014–26 |
|---|---|---|---|---|---|
| Current top-5 | 12.5% / DD 65% | 21.8% / 27% | 24.6% / 32% | 12.6% / 26% | 20.5% / 29% |
| Top-5, cash if its 12-month return < 0 | 12.0% / 63% | 21.8% / 28% | 25.1% / 32% | 12.6% / 24% | 19.9% / 29% |

**Verdict: rejected.** Within ±0.6 points in every era, and worse in 1929–49 and 2014–26. The top-5 picks are rarely negative over 12 months, and the trend legs and the oil filter already handle bear markets. The real test was not run.

## Batch 93: re-pick the core less often (every 2 months, quarterly) — rejected, monthly stays

Fewer re-picks would mean fewer trades. Pre-registered: switch only if a slower schedule costs no more than 0.3 points a year in every era. Script: `scripts/b93.py` (SIMPLE proxy, 12-month lookback, oil filter). In the proxy, a breaker trip also lasts until the next re-pick, so slower schedules stay in cash longer after one.

| SIMPLE proxy | 1929–49 | 1950–74 | 1975–99 | 2000–13 | 2014–26 |
|---|---|---|---|---|---|
| **Monthly (current)** | 12.5% / DD 65% | 21.8% / 27% | 24.6% / 32% | 12.6% / 26% | 20.5% / 29% |
| Every 2 months | 11.3% / 60% | 20.9% / 26% | 24.3% / 32% | 12.2% / 28% | 21.1% / 31% |
| Quarterly | 10.4% / 62% | 20.5% / 28% | 24.1% / 34% | 11.7% / 29% | 18.5% / 33% |

**Verdict: rejected.** Slower schedules lose 0.3–2 points a year in 4 of 5 eras. Monthly re-picks (spread over 4 weekly tranches) stay.

## Batch 94: how big should the BTC sleeve be? (15–35%) — keep 25%

The quickest way to a higher backtest number is more bitcoin, so this measures the trade-off directly. Script: `scripts/b94.py`. The dip reserve stays at 15% with the calendar trades, and the core takes the rest. "BTC fades" = T-bills −20%/yr from 2021. The BTC safeguard is not modelled here, so the fade figures are lower than the PLAYBOOK's; compare rows, not levels.

| Version, BTC share | 2015–20 | 2021–26 | BTC fades, 2021–26 | Worst year |
|---|---|---|---|---|
| B, 15% | 35.8% / DD 21% | 25.6% / 19% | 18.8% / 18% | −7% |
| B, 20% | 41.2% / 20% | 26.7% / 18% | 16.5% / 17% | −10% |
| **B, 25% (current)** | 45.4% / 19% | 26.8% / 17% | 14.6% / 17% | −12% |
| B, 30% | 50.8% / 20% | 27.2% / 20% | 12.4% / 16% | −13% |
| B, 35% | 56.6% / 21% | 27.1% / 23% | 10.1% / 14% | −16% |
| C, 15% | 42.3% / 25% | 29.5% / 27% | 21.3% / 27% | −10% |
| C, 20% | 47.3% / 24% | 28.9% / 25% | 19.7% / 25% | −13% |
| **C, 25% (current)** | 52.4% / 23% | 30.3% / 24% | 17.3% / 23% | −13% |
| C, 30% | 57.7% / 23% | 30.4% / 23% | 15.3% / 23% | −15% |
| C, 35% | 63.1% / 24% | 29.5% / 25% | 12.9% / 21% | −17% |

Findings:
- Almost all of the gain from a bigger sleeve comes from bitcoin's 2015–20 boom. In 2021–26, going from 25% to 30–35% added only 0–0.4 points (B) or lost up to 0.8 (C), with a worse worst year.
- If bitcoin fades, every extra 5 points of BTC costs about 2 points a year.
- With only one asset's 16-year history and no pre-2000 or foreign check possible, there is no basis to change the weight.

**Verdict: keep 25%.** Someone who wants more upside should know that a bigger BTC sleeve is a pure bet on bitcoin, not an edge. 30% buys about +0.4 points in a 2021–26-like period and costs about 2 points a year if bitcoin fades.

## Batch 95: market breadth (49 industries above their 10-month average) for the trend legs — rejected

Breadth = the share of the 49 Fama-French industries trading above their own 10-month average, measured at month end and used the next month. Script: `scripts/b95.py`. Pre-registered: better in all five eras since 1930 without a deeper drop. Latest breadth: 78%.

| US total market 3x | 1930–49 | 1950–69 | 1970–89 | 1990–2009 | 2010–26 |
|---|---|---|---|---|---|
| **Current: 200-day** | 3.1% / DD 87% | 34.3% / 34% | 22.8% / 42% | 14.6% / 65% | 17.8% / 53% |
| 200-day AND breadth ≥ 40% | 2.8% / 86% | 32.3% / 34% | 18.0% / 42% | 13.2% / 62% | 19.6% / 53% |
| 200-day AND breadth ≥ 50% | 2.4% / 86% | 30.9% / 34% | 18.4% / 43% | 12.4% / 56% | 20.1% / 45% |
| 200-day OR breadth ≥ 60% | −1.1% / 89% | 31.7% / 37% | 16.3% / 76% | 10.5% / 91% | 19.6% / 57% |
| 200-day, sized by breadth/60% | 3.1% / 86% | 32.8% / 33% | 20.6% / 43% | 14.6% / 58% | 18.9% / 51% |
| Breadth ≥ 50% alone | −4.5% / 92% | 26.6% / 41% | 11.0% / 76% | 3.9% / 95% | 20.3% / 57% |

The 2x results rank the same way.

**Verdict: rejected.** Every breadth version beats the plain 200-day rule only in 2010–26 and loses 1–5 points a year in 1950–2009. This is the same recent-US-only pattern as batches 64, 90 and 91.

A VIX term-structure crash filter was also considered. It was not run, because VIX3M data starts in 2006 and has no foreign or pre-2000 equivalent, so it could not pass the batch 67 rule. A VIX-inversion filter already failed in round 22–24.

## Batch 96: Fama-French 49-industry momentum in the core — rejected

The last idea with century-long data: hold the 5 industries (of 49) with the best 12-month return, re-picked monthly. It passed all eras on its own in round 6. The SIMPLE proxy pool had only 10 broad industries, so this adds something new. Script: `scripts/b96.py`. Pre-registered: better in all five proxy eras without a deeper drop.

| | 1929–49 | 1950–74 | 1975–99 | 2000–13 | 2014–26 |
|---|---|---|---|---|---|
| Industry momentum alone, 1x | 8.6% / DD 74% | 17.5% / 37% | 24.3% / 38% | 14.6% / 56% | 14.6% / 33% |
| … as a 2x + 200-day trend stream | 13.9% / 75% | 29.8% / 41% | 37.5% / 57% | 15.0% / 56% | **4.0% / 60%** |
| **SIMPLE proxy (current)** | 12.5% / 65% | 21.8% / 27% | 24.6% / 32% | 12.6% / 26% | 20.5% / 29% |
| (a) industry momentum added to the pool | 11.2% / 65% | 22.9% / 27% | 24.8% / 32% | 12.4% / 25% | 21.2% / 29% |
| (b) industry momentum replaces the QQQ leg | 15.6% / 59% | 24.8% / 31% | 26.1% / 35% | 14.4% / 24% | 16.1% / 28% |

**Verdict: rejected.**
- (a) is worse in 1929–49 and 2000–13.
- (b) is better in four eras but costs 4.4 points a year in 2014–26 and deepens the drop in 1950–99.
- Leveraged industry momentum whipsawed badly since 2014 (4%/yr at 2x).
- It would also need about 49 industry funds to trade, which is not practical. The 11 sector ETFs were already in the real pool (batch 13).

This was the last pre-registered candidate on the list. The back-to-back research loop stops here. The weekly scheduled task (Sundays) keeps running the signals, the paper test and 1–3 new ideas a week.

## Batch 97: calendar trades in Nasdaq funds (TQQQ/QLD) instead of S&P funds — passes, but it is mostly extra risk

Script: `scripts/b97.py`. Pre-registered: switch only if the Nasdaq calendar-day edge (over its own other days) beats the S&P's in every era since 1972, and the whole account improves in both halves.

| Calendar-day edge over other days, bp/day | 1972–89 | 1990–2009 | 2010–26 |
|---|---|---|---|
| S&P 500 | +12.7 | +6.2 | +3.3 |
| Nasdaq Composite | +14.3 | +11.7 | +4.7 |

| Whole account | 2015–20 | 2021–26 | 2015–26 |
|---|---|---|---|
| B, calendar trades in SSO | 45.4% / DD 19% | 26.8% / 17% | 35.8% / 19% |
| B, in QLD | 45.7% / 19% | 27.3% / 17% | 36.3% / 19% |
| C, in UPRO | 52.4% / 23% | 30.3% / 24% | 41.0% / 24% |
| C, in TQQQ | 52.8% / 23% | 30.8% / 25% | 41.5% / 25% |

**Verdict: it passes the pre-registered test, but the gain is small (+0.3 to +0.5 points) and comes mostly from risk.** The Nasdaq moves about 1.4 times as much as the S&P, so per unit of risk its edge is about the same or smaller. It is allowed as an alternative, not a change: use QLD (B) or TQQQ (C) for the calendar trades if you accept slightly bigger swings. The PLAYBOOK has a one-line note.

## Batch 98: a mid/small-cap trend leg beside the S&P and Nasdaq legs — rejected

Script: `scripts/b98.py`. The Fama-French size portfolios (2x with the 200-day filter) were added to, or used in place of, the QQQ leg in the SIMPLE proxy. Pre-registered: better in all five eras without a deeper drop. Before 1971 the QQQ leg is the S&P leg, so gains there are partly just diversification.

| SIMPLE proxy | 1929–49 | 1950–74 | 1975–99 | 2000–13 | 2014–26 |
|---|---|---|---|---|---|
| **Current (S&P + Nasdaq legs)** | 12.5% / DD 65% | 21.8% / 27% | 24.6% / 32% | 12.6% / 26% | 20.5% / 29% |
| QQQ leg = 50% Nasdaq + 50% mid-cap | 13.8% / 65% | 22.7% / 26% | 24.9% / 31% | 12.4% / 28% | 18.0% / 29% |
| QQQ leg = mid-cap | 15.9% / 64% | 23.4% / 25% | 25.0% / 31% | 12.2% / 32% | 15.2% / 29% |
| (reference) 50% Nasdaq + 50% small-cap | 14.8% / 65% | 23.0% / 27% | 25.2% / 31% | 13.1% / 25% | 18.6% / 29% |

The small-cap row is reference only: old small-cap index data has stale prices that flatter trend rules.

**Verdict: rejected.** It helps before 2000 but loses in 2000–13 and costs 2–5 points a year in 2014–26. The US small and mid caps lagged badly after 2010, and nothing in the data says that will reverse.

## Batch 99: use the BTC sleeve's idle cash for the calendar trades too — rejected

The BTC sleeve holds cash about half the time. Idea: on calendar days (turn-of-month and pre-holiday), that cash also goes into UPRO (C) or SSO (B), on top of the dip reserve's calendar trades. Script: `scripts/b99.py`. Pre-registered: better in both halves, with the worst drop and worst year no more than 1 point worse.

| Whole account | 2015–20 | 2021–26 | 2015–26 | Worst year |
|---|---|---|---|---|
| B, calendar trades in the dip reserve (option) | 45.4% / DD 19% | 26.8% / 17% | 35.8% / 19% | −11.5% |
| B, + BTC idle cash on calendar days | 45.0% / 22% | 26.7% / 19% | 35.6% / 22% | −10.4% |
| C, calendar trades in the dip reserve (option) | 52.4% / 23% | 30.3% / 24% | 41.0% / 24% | −13.4% |
| C, + BTC idle cash on calendar days | 49.9% / 28% | 29.6% / 28% | 39.5% / 28% | −12.1% |

**Verdict: rejected.** It is worse in both halves, with drawdowns 2–5 points deeper. The BTC sleeve is in cash mostly when bitcoin is falling, and those spells overlap stock sell-offs (2018, 2022). Calendar trades placed then lose more often. It is the same lesson as batch 81: the BTC sleeve's cash protects the account.

## Batch 100: a time stop for dip rule A — rejected

Rule A sells at the first close above the 5-day average, which can take a while in a falling market. Idea: also sell after N days. Script: `scripts/b100.py`. Measure: excess return over T-bills per year at 1x while in a trade (S&P price only). Pre-registered: better in every US era since 1950 and in most of 14 foreign markets in both periods.

| S&P, excess per year (bp per day held) | 1950–69 | 1970–89 | 1990–2009 | 2010–26 |
|---|---|---|---|---|
| **Current (no time stop)** | −1.70% (−4.4) | +0.38% (+1.1) | **+5.10%** (+17.7) | **+3.26%** (+10.9) |
| Stop after 3 days | −0.32% | +0.04% | +3.39% | +2.36% |
| Stop after 5 days | −0.78% | +0.52% | +4.53% | +2.89% |
| Stop after 10 days | −1.07% | +0.34% | +4.99% | +2.89% |

Abroad, a time stop was worse than no stop in most markets in both periods. The best case, 5 days in 1990–2009, was better in 7 of 13 markets, and every stop was worse in 9–12 of 14 since 2010.

**Verdict: rejected.** The trades that take longest to recover are often the ones that bounce hardest, so cutting them early loses money in the eras when the rule works (1990–2026). Before 1990 the rule had no edge either way, and its 3-year off-switch handles that. Rule A stays as it is.

## Batch 101: presidential-cycle leverage tilt (3x legs only in pre-election years) — rejected

The third year of a US presidential term has been the strongest on average. Script: `scripts/b101.py`. S&P average return by year of the term:

| Period | Year 1 | Year 2 | Year 3 (pre-election) | Year 4 |
|---|---|---|---|---|
| 1929–75 | +3.5% | +7.2% | **+15.7%** | +9.1% |
| 1976–2026 | +17.6% | +7.4% | **+20.3%** | +12.0% |

Idea: the trend legs use 3x funds only in pre-election years and 2x otherwise. Pre-registered: beat always-2x in every era, and get close to always-3x's return with a smaller drop.

| SIMPLE proxy | 1929–49 | 1950–74 | 1975–99 | 2000–13 | 2014–26 |
|---|---|---|---|---|---|
| Legs always 2x (B) | 13.6% / DD 65% | 22.1% / 27% | 24.7% / 32% | 12.7% / 26% | 20.6% / 29% |
| Legs always 3x (C) | 13.7% / 72% | 26.0% / 33% | 28.0% / 38% | 14.8% / 31% | 22.8% / 39% |
| 3x only in pre-election years | 13.3% / 65% | 23.6% / 27% | 25.7% / 35% | 12.9% / 29% | 21.7% / 31% |

**Verdict: rejected.**
- The tilt loses to always-2x in 1929–49 and deepens drops by 2–3 points since 1975.
- It captures only about a quarter of 3x's extra return, about what using 3x a quarter of the time at random would give.
- Year 3 is strong, but the other years are positive too, so being more levered only then adds little.
- With only 24 presidential cycles, the pattern is too thin to trade on.

## Batch 102: is dip rule A's RSI(2) < 10 threshold a knife-edge? — no, the effect is smooth (no change)

A robustness check, not a tweak. Script: `scripts/b102.py`. Entry at RSI(2) below 5, 10, 15 or 20 (above the 200-day average); exit on a close above the 5-day average.

| S&P, excess per year at 1x (bp per day held) | < 5 | **< 10 (current)** | < 15 | < 20 |
|---|---|---|---|---|
| 1950–69 | −1.5% (−6.4) | −1.7% (−4.4) | −2.0% (−4.3) | −2.9% (−5.3) |
| 1970–89 | +0.6% (+3.4) | +0.4% (+1.1) | −1.5% (−3.5) | −3.2% (−6.4) |
| 1990–2009 | +3.6% (+24.9) | +5.1% (+17.7) | +4.7% (+11.2) | +5.1% (+10.3) |
| 2010–26 | +2.7% (+17.5) | +3.3% (+10.9) | +4.2% (+9.8) | +4.3% (+8.1) |

Abroad (median bp per day held; markets positive):
- **< 5:** +10.1, 12 of 13 (1990–2009); +8.6, 13 of 14 (2010–26).
- **< 10:** +5.6, 9 of 13; +7.0, 12 of 14.
- **< 15 and < 20:** +3 to +6, 9 of 13 and 12 of 14.

**Findings:**
- The deeper the dip, the bigger the bounce per day held, in the US since 1990 and in nearly every foreign market. It is a smooth effect, not a lucky number.
- A stricter threshold trades less, while a looser one trades more for a weaker edge per day. Per year, 10 sits in the middle.
- Before 1970 there was no edge at any threshold (the off-switch handles that).

**No change.** This is reassuring evidence that rule A is real and not curve-fit to 10.

## Batch 103: should the S&P and Nasdaq trend legs switch together? — no change

Script: `scripts/b103.py`. SIMPLE proxy, 1975–2026; before 1971 the two legs are the same. Pre-registered: change only if better in all three eras without a deeper drop.

| SIMPLE proxy | 1975–99 | 2000–13 | 2014–26 |
|---|---|---|---|
| 2x, each leg on its own 200-day (current) | 24.6% / DD 32% | 12.6% / 26% | 20.5% / 29% |
| 2x, both on while EITHER index is above | 25.3% / 32% | 12.0% / 31% | 20.5% / 33% |
| 2x, both on only while BOTH are above | 23.5% / 32% | 13.4% / 23% | 20.3% / 28% |
| 3x, each leg on its own (current) | 28.0% / 38% | 14.8% / 31% | 22.8% / 39% |
| 3x, either above | 29.1% / 38% | 13.1% / 38% | 23.7% / 39% |
| 3x, both above | 26.4% / 38% | 16.0% / 29% | 22.5% / 38% |

**Verdict: no change.** "Either" helps in strong bull eras but deepens drops in 2000–13 (the 2000–02 tech crash). "Both" helps in 2000–13 but costs in 1975–99. Each leg following its own index is the balanced middle.

## Batch 104: robustness of dip rule C (Monday down → hold Tuesday) — real and specific; no change

Script: `scripts/b104.py`. Edge = average next-day return after the signal minus the average of all days (bp).

| S&P, bp | 1950–69 | 1970–89 | 1990–2009 | 2010–26 |
|---|---|---|---|---|
| **Monday down (current)** | −10.8 | +3.9 | +15.9 | +13.4 |
| Monday down > 0.5% | −7.2 | +0.2 | +22.9 | +38.3 |
| Monday down > 1% | +12.9 | −2.3 | +51.4 | +56.1 |
| Any day down → next day | −12.1 | −12.1 | +3.4 | +2.8 |
| Tuesday down → Wednesday | −1.4 | −1.9 | +4.0 | +3.6 |
| Friday down → Monday | −44.6 | −37.9 | +2.0 | −0.3 |

Abroad (median, markets positive):
- **Monday down:** +2.6 (9/13) in 1990–2009; +6.6 (13/14) in 2010–26.
- **Monday down > 0.5%:** +9.6 (11/13); +11.1 (14/14).
- **Monday down > 1%:** +17.0 (11/13); +23.0 (14/14).
- **Placebos:** any day down, and Friday down → Monday, are negative in most markets.

**Findings:**
- The effect is specific to Mondays, which supports it being real and not a general bounce-back pattern. It did not exist before 1990.
- Bigger Monday drops bounce more per trade. Per year, though, the current rule and the "> 0.5%" version are about even:
  - US 1990–2009: 347 vs 248 bp/yr.
  - US 2010–26: 279 vs 344 bp/yr.
  - Abroad: "> 0.5%" was better in 10 of 13 markets in 1990–2009 but only 5 of 14 since 2010.
- Pre-registered follow-up: switch to "> 0.5%" only if better per year in both US periods and in most foreign markets in both. It failed.

**No change.** Rule C keeps its 3-year off-switch, which is currently OFF.

## Batch 105: run dip rule B (QQQ IBS, US-only evidence) in 2x QLD instead of 3x TQQQ in Version C — rejected

Rule B is the one dip rule whose edge we only have US evidence for, so I tested trading it at 2x as a risk control, keeping everything else in Version C the same (rules A and C in UPRO, calendar trades on).
Pre-registered: adopt only if the worst drop and the worst year both improve by at least 1 point while 2015–26 growth falls by less than 0.5 point.

| Version C | 2015–20 | 2021–26 | 2015–26 | Worst drop | Worst year |
|---|---|---|---|---|---|
| current (all dip trades 3x) | 52.4% | 30.3% | 41.0% | 24.2% | −13.4% |
| rule B in 2x QLD | 49.9% | 29.7% | 39.5% | 23.8% | −11.7% |

The worst year improves (1.8 points), but the worst drop barely moves (0.4 point) while growth falls 1.5 points a year. The account's big drops come from the trend legs and BTC, not from one-day rule B trades, so cutting rule B's size mostly cuts return. **No change.** Anyone who wants less risk should use Version B rather than trim one rule. Script: `scripts/b105.py`.

## Batch 106: can the BTC sleeve really be run through IBIT, which only trades on stock-market days? — yes, no change

The backtested BTC sleeve can switch on any of the 7 days a week, but IBIT/FBTC only trade on NYSE days. I rebuilt the sleeve so its exposure can only change at a NYSE close, with weekend and holiday moves riding on whatever was held on Friday. Same trading cost as the original sleeve (0.1% per switch).
Pre-registered: this is an honesty check, not a candidate. If the realistic version costs more than 1 point a year in the whole account, the PLAYBOOK's expected returns get corrected.
(These rows use the older dip-reserve model, so C reads about 36–37% rather than 41%. Only the differences between rows matter.)

| BTC sleeve execution | Sleeve 2015–20 | Sleeve 2021–26 | B 2015–26 | C 2015–26 | C worst drop |
|---|---|---|---|---|---|
| as backtested (switch any day) | 116.3% | 24.0% | 34.5% / DD 20% | 36.5% | 23% |
| NYSE days only, averages on 7-day BTC prices | 119.9% | 23.9% | 35.1% / DD 19% | 36.3% | 23% |
| NYSE days only, averages counted in NYSE days | 121.4% | 21.9% | 34.6% / DD 21% | 36.7% | 24% |

Trading only on stock-market days costs nothing measurable: every whole-account difference is under 0.6 point. Since 2015, BTC's weekend moves are about 30% smaller than weekday moves (1.7% vs 2.5% average size), so waiting until Monday rarely hurts.
**No change.** Keep computing the 20/50/100-day averages on BTC's 7-day price history, as `signals.py` does now. Counting the averages in NYSE days gives the sleeve a deeper drawdown (57% vs 46% in 2015–20) for no gain. The PLAYBOOK's IBIT instruction stands. Script: `scripts/b106.py`.

## Batch 107: a wider turn-of-month window (start a day earlier, or hold to day 5 or day 8) — rejected

The turn-of-month trade holds the S&P fund over the last trading day of the month and the first 3 of the next (days −1..+3). Three wider windows were tested: add day −2; extend to day +5; extend to day +8 (the "first half of the month" effect).
Pre-registered: an extension is adopted only if (1) its extra days beat the average day in every S&P era since 1928, (2) they are positive in at least 9 of 14 foreign markets in 2010–26, and (3) the real 2015–26 whole account improves in both halves for C and B.

Extra days vs the average day (bp per day):

| S&P era | Current −1..+3 | Add day −2 | Add days +4..+5 | Add days +4..+8 |
|---|---|---|---|---|
| 1928–49 | +16.6 | +14.3 | +2.1 | +3.8 |
| 1950–74 | +11.9 | +3.8 | +2.7 | −1.4 |
| 1975–99 | +8.2 | +0.4 | −7.4 | −3.7 |
| 2000–13 | +4.9 | +4.4 | −7.8 | −7.5 |
| 2014–26 | +0.2 | +13.0 | +1.4 | +0.6 |
| Abroad 1990–2009 (positive markets) | 13/13 | 9/13 | 3/13 | 2/13 |
| Abroad 2010–26 (positive markets) | 8/14 | 10/14 | 2/14 | 2/14 |

- **Days +4 and later fail at once:** they are negative in most eras and in nearly every foreign market. The effect ends by day +3, as the current trade assumes.
- **Day −2 passes the two history checks** (positive in all five US eras and in 10/14 markets since 2010) **but fails the real-account check:**

| Whole account (with pre-holiday trades) | 2015–20 | 2021–26 | 2015–26 | Worst drop | Worst year |
|---|---|---|---|---|---|
| C, current −1..+3 | 52.4% | 30.3% | 41.0% | 24.2% | −13.4% |
| C, −2..+3 | 51.5% | 30.4% | 40.6% | 24.4% | −12.4% |
| B, current −1..+3 | 45.4% | 26.8% | 35.8% | 19.2% | −11.5% |
| B, −2..+3 | 44.7% | 26.7% | 35.5% | 20.4% | −10.8% |

An extra day in a 2x/3x fund adds risk and costs, and it competes with month-end dip trades for the reserve. The small per-day edge does not cover that. **No change.**
Also worth knowing: the current window's own edge over an average US day is near zero in 2014–26 (+0.2 bp) and abroad since 2010 (median +1.1 bp, 8 of 14 markets positive). It keeps its long pre-2000 record, but the expectation for the turn-of-month trade should be modest, like the pre-holiday trade (batch 79). Scripts: `scripts/b107.py`, `scripts/b107b.py`.

## Batch 108: should the core's top-5 picks avoid S&P/Nasdaq streams the trend legs already hold? — no

The core holds the SPY and QQQ 200-day trend legs at 25% each, plus the top 5 strategy streams by 12-month return at 10% each. Those picks are often S&P/Nasdaq-based too: in 86% of months for B and 90% for C. A trend leg itself is among the picks in 17% (B) and 47% (C) of months, which effectively doubles it. Two variants were tested on the 2002–26 core simulation: skip the two trend legs when picking, or skip every SPY/QQQ-based stream (14 of the pool).
Pre-registered: adopt only if better in both 2002–13 and 2014–26 for both the B and C cores, with no deeper drawdown. A pre-2000 check would come next.

| Core | 2002–13 | 2014–26 | 2002–26 | Worst year |
|---|---|---|---|---|
| B current | 12.8% / DD 21% | 20.8% / DD 28% | 16.9% | −9% |
| B, skip the two trend legs | 12.8% / 21% | 20.4% / 28% | 16.7% | −10% |
| B, skip all SPY/QQQ streams | 11.3% / 15% | 15.7% / 26% | 13.5% | −8% |
| C current | 15.3% / DD 26% | 22.6% / DD 33% | 19.0% | −14% |
| C, skip the two trend legs | 15.1% / 26% | 22.8% / 33% | 19.1% | −14% |
| C, skip all SPY/QQQ streams | 13.8% / 20% | 20.3% / 28% | 17.1% | −11% |

- Skipping only the trend legs changes almost nothing; the next pick is usually a similar stream.
- Skipping all SPY/QQQ streams lowers drawdowns by 5–6 points but costs 2–3.4 points a year. Return per unit of drawdown is also worse, because the non-US-index streams are weaker.
- **No change.** The overlap is real concentration risk, but in this pool the US index streams have simply been the best performers, and the 12-month ranking is right to pick them. Script: `scripts/b108.py`.

## Batch 109: skip the calendar trades after a big up day? — no

Idea: when the market has just jumped more than 1% on the entry day, the turn-of-month or pre-holiday bounce might already be used up.
Pre-registered: skip those trades only if their edge after a >+1% entry day is negative in at least 4 of 5 S&P eras since 1928 and in most foreign markets in both 1990–2009 and 2010–26.

Edge of the trade's days over the average day, bp per day (S&P; trade count in brackets):

| S&P era | TOM, all | TOM after >+1% day | TOM after a down day | Pre-holiday, all | Pre-holiday after >+1% day |
|---|---|---|---|---|---|
| 1928–49 | +16.7 | +13.3 (62) | +21.6 | +42.0 | +26.5 (59) |
| 1950–74 | +11.8 | +19.4 (22) | +6.4 | +26.6 | +40.0 (18) |
| 1975–99 | +8.0 | +11.2 (32) | +12.5 | +10.3 | +16.5 (26) |
| 2000–13 | +5.6 | +6.9 (31) | +11.7 | +6.8 | +15.1 (19) |
| 2014–26 | +0.4 | +4.0 (24) | −4.0 | +7.0 | −15.8 (19) |

Abroad (turn-of-month only): after a >+1% entry day the median edge is +12.7 bp in 1990–2009 (12 of 13 markets positive) and −0.4 bp in 2010–26 (6 of 14).
- After a big up day, turn-of-month trades did as well as or better than average in every US era. Pre-holiday trades were negative only in 2014–26, on just 19 trades.
- No entry-day condition stands out consistently. Results from "down day" and "big up day" swap places between eras, which is what noise looks like.
- **No change: take the calendar trades whatever the entry day did.** Script: `scripts/b109.py`.

## Batch 110: hold only one of Version C's trend legs in 3x? — no, keep both

Version C holds both the S&P and the Nasdaq trend legs in 3x funds. The Nasdaq is more volatile, so 3x might hurt it more than it helps. I tested holding only one leg at 3x and the other at 2x.
Pre-registered: a split is adopted only if (1) 2x beat 3x on that leg's own index in at least 2 of 3 eras since 1972, and (2) the C core is no more than 0.5 point a year worse in both 2002–13 and 2014–26, with a worst drop at least 2 points smaller.

Part 1: the 200-day trend rule on the index itself (CAGR / worst drop; simulated funds with fees and financing):

| Index, era | 1x | 2x | 3x |
|---|---|---|---|
| Nasdaq 1972–89 | 13.2% / 18% | 19.1% / 41% | 24.5% / 58% |
| Nasdaq 1990–2009 | 11.5% / 45% | 18.0% / 75% | 21.9% / **90%** |
| Nasdaq 2010–26 | 10.7% / 24% | 19.4% / 42% | 25.8% / 57% |
| S&P 1972–89 | 12.9% / 14% | 18.3% / 29% | 22.8% / 42% |
| S&P 1990–2009 | 7.8% / 23% | 11.9% / 46% | 14.6% / 65% |
| S&P 2010–26 | 7.5% / 21% | 13.3% / 39% | 17.8% / 53% |

Part 2: the 2002–26 C core:

| C core | 2002–13 | 2014–26 | 2002–26 | Worst year |
|---|---|---|---|---|
| both legs 3x (current) | 15.3% / DD 26% | 22.6% / DD 33% | 19.0% | −14% |
| S&P 3x, Nasdaq 2x | 14.5% / 23% | 21.7% / 30% | 18.2% | −13% |
| S&P 2x, Nasdaq 3x | 14.4% / 26% | 23.4% / 34% | 19.0% | −12% |

- In US index history, 3x beat 2x on both indices in every era, including the Nasdaq's 2000–02 crash. The trend rule got out early enough to keep the decay from 3x leverage manageable. Part 1 therefore fails for both splits.
- In the core, Nasdaq at 2x costs about 0.8 point a year for a 3-point smaller drop. S&P at 2x keeps the full-period return but loses 0.9 point in 2002–13.
- **No change: keep both legs at 3x in Version C.** The real caveat is the one batch 54 found: 3x pays only in strongly trending markets, and most foreign markets have not trended that way since 2010. Note the Nasdaq 3x worst drop of 90% in 1990–2009, even with the trend rule. Script: `scripts/b110.py`.

## Batch 111: dip rule A's trend filter (none / 100-day / 200-day / 300-day) — keep the 200-day

Rule A buys when RSI(2) < 10 only while the market is above its 200-day average. I compared this with no filter and with 100-day and 300-day filters, using the same entry and exit. The measure is edge per year: the return on held days above the average day, summed over a year, in bp.
Pre-registered: a variant replaces the 200-day filter only if it beats it in S&P 1990–2009 and 2010–26, is not worse over 1950–89, and beats it in most foreign markets in both 1990–2009 and 2010–26.

| S&P, bp/yr (days held/yr) | No filter | 100-day | **200-day (current)** | 300-day |
|---|---|---|---|---|
| 1950–89 | −390 (60) | −179 (33) | **−119 (36)** | −168 (37) |
| 1990–2009 | +630 (49) | +377 (25) | **+471 (29)** | +483 (32) |
| 2010–26 | +301 (41) | +213 (25) | **+196 (30)** | +255 (33) |
| Abroad 1990–2009: median; markets beating 200-day | +169; 6 of 13 | +115; 6 of 13 | +71 | +67; 5 of 13 |
| Abroad 2010–26: median; markets beating 200-day | +154; 8 of 14 | +97; 6 of 14 | +138 | +105; 4 of 14 |

- **No filter** earns the most since 1990 in the US, but it was by far the worst before 1990. It beats the 200-day filter in only about half the foreign markets. It also buys dips inside bear markets, which with 3x funds is exactly where a dip trade can lose badly. It fails the pre-registered test.
- **300-day** is slightly better in the US since 1990 but worse before 1990 and in most foreign markets. **100-day** is worse almost everywhere.
- **No change.** As batch 102 found for the RSI threshold, the 200-day setting sits in a smooth region, not on a knife-edge. Script: `scripts/b111.py`.

## Batch 112: the dip rules' off-switch window (none / 1 / 2 / 3 / 5 years) — keep 3 years

A dip rule trades only while its trailing 3-year excess is positive (added in the pre-2000 round). This batch tests other windows, and no switch at all, on rules A and C. Rule B cannot be checked abroad because there is no daily high/low data there. The measure is edge per year above the average day, in bp.
Pre-registered: replace 3 years only if a window beats it for both rules in S&P 1950–89 and 1990–2026, and in most foreign markets for both rules in both periods.

| S&P, bp/yr | No switch | 1y | 2y | **3y (current)** | 5y |
|---|---|---|---|---|---|
| Rule A, 1950–89 | −119 | +2 | +15 | **−14** | −28 |
| Rule A, 1990–2026 | +346 | +286 | +311 | **+313** | +316 |
| Rule C, 1950–89 | −99 | +15 | +50 | **+43** | +106 |
| Rule C, 1990–2026 | +315 | +294 | +240 | **+276** | +253 |
| Abroad, rule A: markets beating 3y (1990–2009 / 2010–26) | 8/13, 10/14 | 5/13, 6/14 | 6/13, 5/14 | — | 6/13, 10/14 |
| Abroad, rule C: markets beating 3y | 9/13, 11/14 | 6/13, 3/14 | 6/13, 6/14 | — | 6/13, 9/14 |

- **No other window passes.** 2 years helps rule A before 1990 but hurts rule C after 1990. 5 years helps rule C before 1990 but hurts rule A then.
- **The off-switch is insurance, not a return booster.** Since 1990, running the rules with no switch at all would have earned more in the US and in most foreign markets. The switch pays only in a pre-1990-style regime, when these short-term bounces stopped working (1950–89: no switch −119 and −99 bp/yr vs about −14 and +43 with it).
- That is why rule C is currently OFF in the US (its trailing 3 years are negative): the switch is doing what it was built for. Over 1990–2026 it would have cost rule C about 0.4 point a year of index-level edge, which shrinks further at the reserve's 15% share.
- **No change.** Script: `scripts/b112.py`.

## Batch 113: refreshed odds of 20%+ a year, with the dip reserve as it now runs — Version C's planning range raised 1 point

Batch 53 gave the 15% dip reserve a flat T-bills + 3%. It now trades dip rules A and C with the off-switch, plus the calendar trades, in 2x (B) or 3x (C) funds. This batch simulates that reserve as batch 86 did (Fama-French total market, T-bill financing, 0.95% fee, 4bp per side; rule B left out, as it failed before 2000). It is combined with the 1929+ core proxy and a BTC-like sleeve earning T-bills + X. Windows start in 1950, after the reserve's warm-up period.
Not a candidate; this refreshes expectations. Pre-registered: a version's planning range changes only if its 10-year median moves more than 2 points vs batch 53.
The reserve alone made 18.6%/yr at 2x and 26.7%/yr at 3x over 1950–2026.

| Whole account (windows from 1950) | 5y median | 5y ≥ 20% | worst 5y | 10y median | 10y ≥ 20% | worst 10y |
|---|---|---|---|---|---|---|
| B, BTC sleeve = T-bills, reserve T-bills + 3% (b53) | 15.1% | 17% | +2.4% | 14.8% | 5% | +3.2% |
| B, BTC sleeve = T-bills, reserve simulated | 17.0% | 29% | +2.4% | 16.6% | 20% | +4.9% |
| B, BTC sleeve T-bills + 10%, reserve simulated | 20.0% | 50% | +5.0% | 19.5% | 46% | +7.5% |
| C, BTC sleeve = T-bills, reserve T-bills + 3% (b53) | 17.3% | 32% | +1.0% | 16.9% | 24% | +2.2% |
| **C, BTC sleeve = T-bills, reserve simulated** | **20.6%** | **53%** | +0.9% | **20.1%** | **51%** | +4.9% |
| C, BTC sleeve T-bills + 10%, reserve simulated | 23.6% | 65% | +3.4% | 23.1% | 69% | +7.6% |
| C, BTC sleeve T-bills + 20%, reserve simulated | 26.7% | 76% | +6.1% | 26.3% | 86% | +10.3% |

Where the lift comes from (10-year medians, BTC sleeve = T-bills; all windows → windows starting 1990 or later):

| | B | C |
|---|---|---|
| reserve T-bills + 3% | 14.8% → 12.4% | 16.9% → 14.7% |
| reserve with dip rules only | 15.0% → 13.5% | 17.6% → 16.4% |
| reserve with dip rules + calendar trades | 16.6% → 14.4% | 20.1% → 17.6% (20%+ in 28% of those windows) |

- **Version C's 10-year median rises 3.2 points (16.9% → 20.1%), past the pre-registered 2-point bar.** About half of that comes from the calendar trades. Their edge was large before 2010 but small since (batches 79, 86, 107), so the planning range is raised by only 1 point: **14–22% → 15–23%/yr**. Version B moves 1.8 points, under the bar, so it stays at 12–20%.
- Windows starting in 1990 or later are weaker (the core struggled in 2000–13). Even with every current extra and no BTC edge, C reached 20%+ in only 28% of those 10-year stretches.
- **20%+ a year still depends on the BTC sleeve earning something.** With the BTC sleeve at T-bills + 10%, C is above 20% in about two thirds of 10-year stretches. With no BTC edge, it is about a coin flip (about 1 in 4 since 1990).
- These remain backtest numbers: subtract about 2–4 points for execution, taxes and edge decay (batches 39, 47). PLAYBOOK planning lines updated. Scripts: `scripts/b113.py` (main table); `scripts/b113b.py` (the split).

## Batch 114: a bigger dip reserve for Version C (55/25/20) — ADOPTED for C only

Batch 89 rejected a bigger reserve for Version B (2x funds). Batch 113 showed that Version C's 3x reserve, which now runs dip rules plus calendar trades, earns more than C's core over the long run. So this batch re-asked the question for each version, with the BTC sleeve fixed at 25%.
Pre-registered: a split is adopted only if, for C with the BTC sleeve at T-bills + 0% and + 10%, both the 10-year median and the worst 10 years improve (windows from 1950, b113 model), and the real 2015–26 whole account falls by no more than 0.5 point.

Long history (windows from 1950; BTC sleeve = T-bills + X):

| Split core/BTC/reserve | C, X=0: 10y median / worst 10y | C, X=10%: 10y median / worst 10y | C worst drop | B, X=0: 10y median / worst 10y |
|---|---|---|---|---|
| 65/25/10 | 19.9% / +3.7% | 22.9% / +6.4% | 31% | 16.7% / +4.1% |
| **60/25/15 (old)** | 20.1% / +4.9% | 23.1% / +7.6% | 31% | 16.6% / +4.9% |
| **55/25/20 (new for C)** | **20.4% / +6.1%** | **23.4% / +8.8%** | 32% | 16.5% / +5.6% |
| 50/25/25 | 20.5% / +7.1% | 23.6% / +9.8% | 33% | 16.4% / +6.3% |

Real 2015–26 whole account, Version C with calendar trades (`scripts/b114b.py`):

| Split | 2015–20 | 2021–26 | 2015–26 | Worst year | If BTC had faded from 2021: 2021–26 / worst year |
|---|---|---|---|---|---|
| 60/25/15 (old) | 52.4% / DD 23% | 30.3% / 24% | 41.0% / 24.2% | −13.4% | 17.3% / −7.3% |
| **55/25/20** | **55.1% / 23%** | **30.4% / 24%** | **42.3% / 23.9%** | −14.8% | 17.8% / −8.8% |
| 50/25/25 | 57.8% / 24% | 30.5% / 23% | 43.6% / 23.7% | −15.0% | 18.1% / −10.9% |

- **For C, both bigger reserves pass every pre-registered check.** The 10-year median rises slightly, the worst 10 years improve clearly, and the real 2015–26 account improves in both halves.
- **I adopted the smaller step, 55/25/20.** Much of the reserve's long-run edge comes from calendar trades that have faded since 2010 (batches 79, 86, 107). The worst calendar year also gets worse as the reserve grows (−13.4% → −14.8% → −15.0%). The 25% reserve passed too, but I did not take it.
- **For B, nothing changes.** Its 2x reserve lowers the 10-year median as it grows, so 60/25/15 stays, matching batch 89.
- What actually happens: the reserve is in UPRO/TQQQ on dip and calendar days (about a third of days), so a bigger reserve means a bit more 3x exposure on those days and a bit less core.
- `signals.py` now prints 55/25/20 for Version C (`SIMPLE=1 NOMARGIN=1 BOOST=1`), with the dip reserve at 20% of the account. Its exposure line now uses the real fund multiple (20% × 3 = 60%). The old text always printed 30%, a 2x figure. The BTC-safeguard fallback for C is now 80/0/20. PLAYBOOK and the weekly scheduled task updated. Scripts: `scripts/b114.py`, `scripts/b114b.py`.

## Batch 115: is batch 114's gain just more stock exposure? — no, the reserve's timing is doing the work

The 20% reserve in Version C (batch 114) holds 3x funds on about 30% of days, an average exposure of about 0.9x. So a bigger reserve could look better just because it holds more stock. This batch compares the extra 5% of the account held four ways, using the same model as batches 113 and 114 (windows from 1950).
Pre-registered reading: if a same-exposure benchmark matches the real reserve on both the 10-year median and the worst 10 years, the batch 114 gain is "just exposure", and that is stated. Rollback only if the real reserve does worse than T-bills.

| The extra 5% of the account held as | 10y median (BTC sleeve = T-bills) | worst 10y | 10y median (BTC = T-bills + 10%) | worst 10y |
|---|---|---|---|---|
| 60/25/15, old (no extra 5%) | 20.13% | +4.92% | 23.14% | +7.58% |
| **the real reserve (adopted 55/25/20)** | **20.39%** | **+6.10%** | **23.41%** | **+8.78%** |
| 3x fund on the same number of days per year, random dates (20 draws, median) | 19.18% (best draw 19.53%) | +4.91% (best +6.27%) | 22.20% (best 22.56%) | +7.36% (best +8.52%) |
| 1x market held all the time | 19.52% | +4.84% | 22.53% | +7.50% |
| T-bills | 19.11% | +5.07% | 22.10% | +7.73% |

- **The real reserve beats every same-exposure alternative.** Its 10-year median is about 1.2 points above random-day 3x trading and 0.9 point above holding the market. It does better than every one of the 20 random draws on the median, and on the worst 10 years it is beaten by only 1 draw out of 20 (with no BTC edge). The gain from the bigger reserve comes from *when* it is in the market (dip and calendar days), not from simply holding more stock.
- **Caveat:** this is long-history evidence, and the calendar part of that timing was much stronger before 2010. Since 2010 the calendar trades beat random days by less (batch 86: 77% of draws). The real 2015–26 account also improved (batch 114), so the adoption stands, with the planning numbers already discounted for it (batch 113).
- **No change; batch 114 confirmed.** Script: `scripts/b115.py`.

## Batch 116: start-date table for the current versions (real 2015–26 account)

What would you have earned depending on the month you started? This uses Version C as now adopted (55/25/20, 3x legs and dip funds, calendar trades) and Version B (60/25/15 with calendar trades), on the real 2015–26 data. Returns are annualised, for every month-start with enough data after it.

| | 1 year: median | 1 year: worst | 1 year: chance of a loss | 3 years: median | 3 years: worst | 5 years: median | 5 years: worst |
|---|---|---|---|---|---|---|---|
| **C**, actual BTC | 42.6% | −16.7% | 12% | 48.8% | +20.9%/yr | 52.4% | +23.6%/yr |
| C, BTC fades from 2021 | 34.9% | −12.1% | 15% | 46.3% | +12.7%/yr | 43.3% | +15.3%/yr |
| **B**, actual BTC | 36.1% | −12.8% | 12% | 43.0% | +20.3%/yr | 42.2% | +21.7%/yr |
| B, BTC fades from 2021 | 28.5% | −9.2% | 14% | 39.8% | +10.6%/yr | 33.4% | +13.5%/yr |

- **The first year is a gamble; three years is not, in this period.** About 1 start in 8 lost money over its first year (worst −17% for C, −13% for B); for C, 1 start in 10 lost 3% or more. No 3- or 5-year stretch lost money.
- **These medians are not a forecast.** They include Bitcoin's 2015–17 boom, when the BTC sleeve made about 181% a year, and an unusually strong US market. Batch 113's 1950–2026 numbers and the planning ranges (B 12–20%, C 15–23% a year in a normal decade) are the honest guide. They are much lower because they assume no BTC boom and include flat and bad decades.
- Even with BTC fading from 2021, every 3-year start in this period beat +10% a year. 20%+ a year held in 81–87% of 3- and 5-year starts.
- Not a candidate; nothing changes. Script: `scripts/b116.py`.

## Batch 117: Version B with its dip reserve in 3x funds — rejected (B's risk limit)

Batch 49 kept B's dip trades in 2x funds as a conservative choice. Since then the reserve also runs calendar trades, and batches 113–115 showed the 3x reserve earns its keep over the long run. So I re-asked the question for B (core unchanged, 60/25/15, calendar trades on).
Pre-registered: adopt for B only if (1) the 10-year median and worst 10 years improve (BTC sleeve at T-bills + 0% and + 10%), (2) the real 2015–26 account improves in both halves, and (3) B's worst drop and worst calendar year are no more than 1 point worse, both over the long history and in 2015–26. B is the lower-risk version, so its risk limit is part of the test.

| Version B | 10y median (X=0) | worst 10y | 10y median (X=10%) | worst 10y | 1950–2026 worst drop | worst year (X=0) |
|---|---|---|---|---|---|---|
| reserve 2x (current) | 16.6% | +4.9% | 19.5% | +7.5% | 24.9% | −14.7% |
| reserve 3x | 18.0% | +6.0% | 21.0% | +8.7% | 27.4% | −16.5% |

| Real 2015–26 | 2015–20 | 2021–26 | 2015–26 | Worst year |
|---|---|---|---|---|
| B, reserve 2x (current) | 45.4% / DD 19.2% | 26.8% / 17.2% | 35.8% / 19.2% | −11.5% |
| B, reserve 3x | 50.5% / 19.7% | 28.0% / 20.1% | 38.9% / 20.1% | −13.4% |

- Return passes everywhere (+1.4 to +3 points a year), but the risk test fails. The long-history worst drop is 2.5 points deeper and the worst year about 2 points worse, both over the long history and in 2015–26.
- **No change to B.** This is the same trade-off that separates B from C. Anyone who wants a middle path can run B with UPRO/TQQQ dip and calendar trades, at their own risk. Version C (3x legs and a 20% 3x reserve) remains the higher-return choice. Scripts: `scripts/b117.py`, `scripts/b117b.py`.

## Batch 118: breaker window for the 3x legs (15 / 20 / 30 days) — keep 20 days

Version C's breaker moves the core to cash when it falls 25% within 20 trading days (batch 67 withdrew a 10-day window). This batch tests 15 and 30 days on 3x 200-day trend legs: 14 foreign indices (batch 67 method), and the US total market at 3x on the S&P's 200-day signal since 1950.
Pre-registered: replace 20 days only if a window beats it in most foreign markets in each of full history, 1990–2009 and 2010–26, and in at least 3 of 4 US eras.

| 3x legs abroad | median CAGR 15d / 20d / 30d / none | median worst drop 15d / 20d / 30d / none | 15d beats 20d | 30d beats 20d |
|---|---|---|---|---|
| Full history | 13.3% / 12.8% / 13.3% / 12.8% | 74% / 73% / 75% / 77% | 5 of 14 | 4 of 14 |
| 1990–2009 | 20.6% / 18.0% / 18.1% / 21.4% | 64% / 67% / 65% / 77% | 6 of 13 | 9 of 13 |
| 2010–26 | 2.1% / 2.3% / 2.9% / 2.5% | 65% / 64% / 69% / 68% | 4 of 14 | 4 of 14 |

| US 3x, CAGR / worst drop | 15 days | 20 days (current) | 30 days | no breaker |
|---|---|---|---|---|
| 1950–69 | 34.2% / 28% | 34.2% / 28% | 32.8% / 34% | 34.3% / 34% |
| 1970–89 | 21.9% / 42% | 21.3% / 42% | 22.2% / 42% | 22.8% / 42% |
| 1990–2009 | 15.0% / 62% | 16.3% / 53% | 16.8% / 49% | 14.6% / 65% |
| 2010–26 | 16.1% / 54% | 17.0% / 53% | 16.8% / 49% | 17.8% / 53% |

- **Neither alternative passes.** 15 days loses to 20 in most foreign markets in every period. 30 days wins abroad only in 1990–2009 (9 of 13) and loses in most markets otherwise.
- **The breaker itself is about crash depth, not return.** With no breaker, CAGR is about the same or higher in most periods. In the worst periods, though, the breaker cuts the drop by about 10 points or more (US 1990–2009: 53% vs 65%; abroad 1990–2009 median: 67% vs 77%).
- **No change; keep −25% within 20 days.** Script: `scripts/b118.py`.

## Batch 119: size the dip rules by evidence (Monday rule at half size) — rejected

Rule C (Monday down → hold Tuesday) has weaker evidence than rule A, so this batch tests trading it with only half of Version C's 20% reserve. Rule A keeps the whole reserve.
Pre-registered: adopt only if the 1950+ 10-year median and worst 10 years improve (BTC sleeve at T-bills + 0% and + 10%) and the real 2015–26 account improves in both halves.

| Version C 55/25/20 | 10y median / worst 10y (X=0) | (X=10%) | Real 2015–20 | 2021–26 | 2015–26 | Worst year |
|---|---|---|---|---|---|---|
| rule C full size (current) | 20.4% / +6.1% | 23.4% / +8.8% | 55.1% | 30.4% | 42.3% | −14.8% |
| rule C half size | 19.8% / +5.2% | 22.8% / +7.8% | 53.3% | 30.6% | 41.6% | −14.8% |

- Half size is worse everywhere except a 0.2-point gain in 2021–26, and the worst year is unchanged. The Monday trade earns more than T-bills on the days it is on (batch 104), and its 3-year off-switch already handles the "weaker evidence" risk (batch 112). Cutting its size only gives up return.
- **No change.** Scripts: `scripts/b119.py`, `scripts/b119b.py`.

## Batch 120: refreshed "maximum return" table on the adopted Version C (for information)

The user asked earlier for the maximum-return version. This redoes that table on the current Version C base (3x legs, 3x dip reserve, calendar trades), changing the BTC and reserve shares. Real 2015–26 account. "BTC fades" assumes the BTC sleeve earned T-bills − 20%/yr from 2021, with the safeguard not modelled. For information only; no adoption.

| Core / BTC / reserve | 2015–20 | 2021–26 | 2015–26 | $10k → (2015–Nov 2026) | Worst drop | Worst year | BTC fades: 2021–26 / worst year |
|---|---|---|---|---|---|---|---|
| **55/25/20 (Version C, adopted)** | 55.1% | 30.4% | **42.3%** | $664k | 23.9% | −14.8% | 17.8% / −8.8% |
| 50/25/25 | 57.8% | 30.5% | 43.6% | $737k | 23.7% | −15.0% | 18.1% / −10.9% |
| 50/30/20 | 61.4% | 30.2% | 45.1% | $833k | 24.9% | −16.8% | 15.3% / −10.4% |
| 50/35/15 (previous "max") | 63.1% | 29.5% | 45.5% | $863k | 25.2% | −17.5% | 12.9% / −7.7% |
| 45/30/25 | 64.7% | 31.0% | 47.0% | $978k | 24.9% | −16.9% | 15.5% / −12.4% |
| 45/35/20 | 67.0% | 30.3% | 47.7% | $1.03M | 27.4% | −18.9% | 13.0% / −11.3% |
| **40/35/25 (new "max")** | 70.0% | 31.3% | **49.6%** | $1.20M | 27.4% | −18.9% | 13.4% / −13.3% |

- **Almost all of the extra return in the max rows comes from 2015–20**, Bitcoin's boom years. In 2021–26 every row earns about 30%, and if BTC had faded, the higher-BTC rows do *worse* (13% vs 18% a year).
- The bigger reserve (25%) adds a little in both periods. The bigger BTC share adds only in the boom. This matches batch 94: above 25%, BTC is a bet on Bitcoin repeating 2015–17.
- **The new max (40/35/25) is about 7 points a year above C on 2015–26**, with a 3.5-point deeper worst drop and a 4-point worse worst year. Its long-history support is no better than C's, so **C stays the recommended aggressive version**. The max rows are listed for anyone who knowingly wants a bigger bet on Bitcoin. Script: `scripts/b120.py`.

## Batch 121: dry run of the weekly pipeline before the forward paper test (starts 2026-12-07) — runs clean; one instruction fixed

Every step the weekly scheduled task runs was executed today: `update_prices.py` (data through 2026-12-04), `lt_suite.py`, `lib_build.py`, `ultimate.py`, `ult2.py`, `signals.py` for A / B / C / full no-margin, and `dip_signals.py` with and without `BOOST=1`. All exit cleanly. Current state:
- **Oil filter: SPIKE** (WTI Sep 2026 +52% y/y), so every version's core is in T-bills. Version C prints its new 55/25/20 split.
- **BTC:** below all three averages, so the sleeve is in T-bills. Safeguard ON (trailing 3 years +87% vs T-bills +12%).
- **Dip rules:** off-switches A ON, B ON, C OFF (−4.0%). SPY is below its 200-day average, so rule A cannot fire.
- **Calendar dates:** pre-holiday buy 2026-12-23, sell 12-24; turn-of-month buy 12-30, sell at the close of the 3rd trading day of January.

**Fixed:** the dip-check sizing text was written for the margin version ("0.5x of account… half size"). Its Version C line said "same dollar amount as the 2x trade", which no longer matched the 20% reserve. The backtests (batches 12–120) put the **whole dip reserve** into the fund when a rule fires and split it if two fire. `dip_signals.py` now prints exactly that: B, 15% of the account in SSO/QLD; C, 20% in UPRO/TQQQ; A keeps its margin sizing. The PLAYBOOK line is clarified the same way. No rule changed; only the wording now matches what was tested.

## Batch 122: let the core's oil-filter cash take the calendar trades — rejected

The oil filter puts the whole core in T-bills during oil spikes, as it does right now. Idea: on turn-of-month and pre-holiday days only, that cash holds the market at 1x or 3x. Dip rules are excluded because batch 75 found them dangerous on oil cash. Tested on the SIMPLE proxy (2x legs) since 1950 through batch 60's hook.
Pre-registered: adopt only if better in all 4 eras with no deeper worst drop in any era; a real 2015–26 check would follow.

Market during oil spikes, calendar days vs other spike days (bp/day): 1950–74 +1.5 vs −19.6 · 1975–99 +25.6 vs +4.2 · 2000–13 +5.6 vs −2.9 · 2014–26 +5.8 vs −1.2. Spikes cover 17% of days since 1950.

| SIMPLE proxy | 1950–74 | 1975–99 | 2000–13 | 2014–26 | 1950–2026 |
|---|---|---|---|---|---|
| cash during spikes (current) | 21.8% / DD 27% | 24.6% / 32% | 12.6% / 26% | 20.5% / 29% | 20.8% / 32% |
| calendar trades 1x in spikes | 21.7% / 27% | 26.8% / 32% | 12.8% / **31%** | 20.8% / 29% | 21.5% / 32% |
| calendar trades 3x in spikes | 21.5% / 33% | 31.3% / 32% | 11.1% / **56%** | 21.5% / 31% | 22.6% / 56% |

- Calendar days do beat other spike days in every era, but spikes are often bear markets. A few bad calendar days inside them deepen the worst drop. The 1x version adds about 0.7 point a year overall, but its 2000–13 drop goes from 26% to 31%, and 1950–74 is slightly worse. 3x is plainly dangerous (56% drop).
- **No change: the core's oil-filter cash stays in T-bills.** The calendar trades remain a dip-reserve option only. Script: `scripts/b122.py`.

## Batch 123: Version C's exposure cap with the new 20% reserve (2.0 / 2.5 / 3.0) — keep 2.5

Batch 48 chose the 2.5 cap on the core alone, with the old 15% reserve. This rechecks it in the whole account as now adopted: 55/25/20, 3x dip reserve, calendar trades. Weekly BTC checks, the other listed idea, were already rejected in batch 20, so they were skipped.
Pre-registered: change the cap only if the whole account is better in both 2015–20 and 2021–26, with no deeper worst drop and no worse worst year.

| C whole account | 2015–20 | 2021–26 | 2015–26 | Worst drop | Worst year | Core alone 2002–13 / 2014–26 |
|---|---|---|---|---|---|---|
| cap 2.0 | 54.3% | 29.2% | 41.3% | 22.3% | −14.8% | 12.8% / 21.0% |
| **cap 2.5 (current)** | **55.1%** | **30.4%** | **42.3%** | 23.9% | −14.8% | 15.3% / 22.6% |
| cap 3.0 | 54.4% | 30.9% | 42.3% | **30.2%** | −14.9% | 15.9% / 22.5% |

- 2.0 is lower in both halves. 3.0 earns the same over 2015–26 but its worst drop goes from 24% to 30%. Its core alone also drops 38% vs 33% in 2014–26.
- **No change; the 2.5 cap is still the sweet spot** with the bigger reserve. Script: `scripts/b123.py`.

## Batch 124: the oil filter's threshold for 3x legs (+15% / +25% / +35% / none) — keep +25%

The oil filter (core to cash when 2-month-lagged WTI is more than 25% above a year earlier) was chosen on the original margin machine. This checks whether the threshold still fits Version C's 3x legs, using the SIMPLE proxy since 1950. Batch 29 already covered re-entry hysteresis, so only the threshold is tested here.
Pre-registered: change C's threshold only if it beats +25% in every era since 1950, with no deeper worst drop in any era.

| SIMPLE proxy | 1950–74 | 1975–99 | 2000–13 | 2014–26 | 1950–2026 | Time in cash |
|---|---|---|---|---|---|---|
| C (3x legs), +15% | 26.5% / DD 33% | 24.5% / 38% | 11.7% / 31% | 23.4% / 39% | 22.5% / 39% | 23% |
| **C, +25% (current)** | 26.0% / 33% | **28.0%** / 38% | **14.8%** / 31% | 22.8% / 39% | **24.0%** / 41% | 17% |
| C, +35% | 26.0% / 33% | 26.9% / 38% | 11.8% / 35% | 23.5% / 39% | 23.2% / 46% | 13% |
| C, no filter | 25.9% / 33% | 34.0% / 38% | 11.0% / **63%** | 23.0% / 39% | 25.1% / **63%** | 0% |
| B (2x legs), +15% / +25% / +35% / none, 1950–2026 | | | | | 19.6% / 20.9% / 20.4% / 22.0% | |

- Neither +15% nor +35% beats +25% in every era. Both lose clearly in 1975–99 and 2000–13, so **+25% stays for both versions.**
- **What the filter really does:** over 1950–2026 the unfiltered core actually earns a little more (C 25.1% vs 24.0%). The difference is 2000–13: without the filter, C's proxy core fell 63% (vs 31% with it). The filter is crash insurance for oil-shock bear markets (in this proxy the gap shows up in 2000–13; batch 35 found the same for 2022), and in 1975–99 that insurance cost about 6 points a year. This matches batches 18 and 35, which found the filter's value is concentrated in a few episodes. Script: `scripts/b124.py`.

## Batch 156: the boom catcher with crypto and commodities added — passes only with cheap altcoin trading; not adopted

Script: `scripts/b156.py` (sensitivity runs: `CCOST=0.01`, `CCOST=0.02`, `COINS=btc,eth`). Batch 155's boom catcher missed 2014–26 because that decade's booms were in crypto and commodities, which were not in its universe. Here the universe adds gold, silver and copper futures (2000+), USO (2006+), UNG (2007+), and 16 cryptocurrencies from Coin Metrics (BTC from 2010; LTC, XRP, DOGE, ETH, XLM, XMR, DASH, ETC, NEO, ZEC, BCH, ADA, EOS, TRX, LUNA — including coins that later collapsed), each eligible after a year of history. Top-3 by 12-month return, BTC-sleeve trend rule, 0.1% per unit traded (0.5% for crypto). Compared with the current plan's sleeve (T-bills until 2011, then the BTC trend sleeve). Pre-registered: the expanded boom catcher or a 50/50 mix replaces the BTC sleeve only if C's whole account 2014–26 is within 1 point of the current plan or better, the worst drop since 2014 is no more than 2 points deeper, and 1950–2013 keeps batch 155's record.

Sleeve alone (CAGR / worst drop): top-3 earned 53.2% / 77% in 2014–26 (current BTC sleeve 65.1% / 52%). It caught DASH and XMR (2016), ETH (2017), ADA and LUNA (2021), coal and natural gas (2022), BTC and DOGE (2024), XRP and XLM (2025), silver (2026), without being told which assets would boom.

C whole account (long-history model), CAGR / worst drop:

| Sleeve | 1950–2013 | 2014–26 | 1950–2026 |
|---|---|---|---|
| Current (T-bills, BTC trend from 2011) | 26.2% / 42% | **38.2% / 25%** | 28.1% / 42% |
| Boom catcher top-3 | 24.9% / 35% | 37.0% / 29% | 26.8% / 35% |
| **50/50 current + boom catcher** | 25.4% / 33% | **37.7% / 27%** | 27.3% / 33% |
| 50/50, crypto cost 1% per trade | 25.4% / 33% | 36.6% / 27% | 27.2% / 33% |
| 50/50, crypto cost 2% per trade | 25.3% / 33% | 34.4% / 27% | 26.8% / 33% |
| 50/50, only BTC and ETH allowed | 25.4% / 33% | 33.9% / 26% | 26.7% / 33% |

(B shows the same pattern: 50/50 33.6% vs 34.1% in 2014–26.) The 1950–2013 figures include BTC's 2011–13 boom, which also explains the 42% drop in the current row.

- **The 50/50 mix passes the pre-registered rule at 0.5% crypto cost** (−0.5 point, 2 points deeper drop), and it spreads the sleeve's bet over any booming asset, with 60+ years of evidence for the method.
- **But the pass is fragile:** at 1% crypto cost (typical broker-app spread) it fails (−1.6), at 2% it loses 3.8 points, and limited to the coins with US spot ETFs (BTC, ETH; the only ones an IRA can usually hold) it loses 4.3 points. Most of its 2014–26 return came from altcoin booms, which need a low-cost crypto exchange, and the coin list is "coins that became major", which still carries some hindsight (coins that died early are missing).
- **Not adopted for this plan** (Roth/IRA, ETF-based). Documented as an option only for someone with a low-cost crypto exchange account in a taxable account, where taxes then cost more (batch 145). Its picks at the end of November 2026: ZEC, silver, Korea, gold.

## Batch 155 (user's idea): a "boom catcher" that rides whatever is booming — not adopted, but the idea has real history behind it

The user's point: Bitcoin's boom won't repeat, but booms like it happen in other fields. Can a rule catch the *next* one without knowing in advance where it will be? Script: `scripts/b155.py` (and `b155k.py` for other K). Each month-end, take the top-K assets by 12-month return from everything that existed at the time: 49 US industries (since 1926) and 12 foreign stock indices (since 1970–97, local currency + 2.5%/yr dividends; Brazil and Mexico left out because of hyperinflation). Hold each at 1/K with the BTC sleeve's own trend rule (share of 20/50/100-day averages above, daily); rest in T-bills; 0.1% per unit traded. Pre-registered: adopt only if it beats the same daily exposure to the US market in at least 4 of 5 eras AND, as C's 25% sleeve, raises the 1950–2026 10-year median with the worst drop no more than 2 points deeper.

Sleeve on its own, CAGR (vs the same exposure in the US market):

| | 1929–49 | 1950–74 | 1975–99 | 2000–13 | 2014–26 | 1950–2026 |
|---|---|---|---|---|---|---|
| Top-1 | 5.5% (8.4%) | 21.5% (12.2%) | 19.4% (16.5%) | 0.1% (0.0%) | 0.2% (7.3%) | 12.9% (10.4%), DD 71% |
| Top-2 | 5.0% (8.3%) | 22.9% (12.5%) | 23.2% (16.7%) | 7.3% (1.9%) | 2.6% (7.3%) | 16.5% (11.0%) |
| **Top-3** | 6.6% (8.2%) | 20.9% (12.2%) | 21.1% (16.4%) | 7.5% (2.0%) | 2.5% (7.2%) | **15.2% (10.7%), DD 41%** |
| Top-5 | 7.3% (8.5%) | 19.8% (12.2%) | 22.5% (16.8%) | 6.7% (2.4%) | 4.4% (8.1%) | 15.5% (11.1%) |

What it caught, without hindsight (most-held asset by 5-year block): real estate and aerospace in the early 1950s, coal, gold and Japan in the 1970s, gold and software in the early 1980s, Hong Kong and chips in the early 1990s, coal, mines and gold in the 2000s commodity boom, coal again in 2020–24.

As the 25% sleeve of the whole account, 1950–2026 (CAGR / worst drop / 10-year median / worst 10 years):

| | C | B |
|---|---|---|
| Sleeve in T-bills | 20.5% / 32% / 20.4% / +6.1% | 16.8% / 25% / 16.6% / +4.9% |
| Sleeve at T-bills + 10% (the BTC assumption) | 23.5% / 32% / 23.4% / +8.8% | 19.7% / 24% / 19.5% / +7.5% |
| Boom catcher, top-3 | 23.4% / 35% / 23.3% / +7.0% | 19.7% / 28% / 19.6% / +5.8% |

- **The idea is real over 1950–2013:** about 15%/yr, roughly T-bills + 11, which is the same as what the plan assumes from the BTC sleeve, and well above the same exposure to the market (+4 to +9 points/yr in each of those eras). The result does not depend on K.
- **But it failed in 1929–49 and, importantly, since 2014** (2.5% vs 7.2%). Recent booms were concentrated in a few giant companies and in Bitcoin, not in whole industries or countries, so an industry/country boom catcher missed them. That is the same "worked until about 2013" pattern as several other effects in this research.
- **Pre-registered result: not adopted** (3 of 5 eras, not 4; C's worst drop 3 points deeper, not 2).
- Worth watching: if the BTC safeguard ever switches the BTC sleeve off, this is the best-documented alternative for that 25%, with the warning that its last decade was poor.

## Batch 154: do the dip rules still work while the oil filter is on? Yes — keep trading them

Script: `scripts/b154.py`. The simulated dip reserve (batch 113 model: rules A and C with the 3-year off-switch plus calendar trades, Fama-French market) excess return over T-bills, inside vs outside oil spikes. Pre-registered: a "pause dip trades during spikes" rule is only worth testing if the in-spike excess is negative in at least 3 of 4 eras.

| 3x dip reserve, excess over T-bills | 1950–74 | 1975–99 | 2000–13 | 2014–26 |
|---|---|---|---|---|
| During oil spikes (share of days) | −1.7% (3%) | +32.9% (16%) | +15.6% (40%) | +22.5% (22%) |
| Outside spikes | +21.5% | +21.6% | +27.7% | +29.0% |

(2x reserve: −1.7%, +21.1%, +9.5%, +14.0% during spikes.) Positive in 3 of 4 eras; the one negative era had spikes on only 3% of days. **No pause.** The reserve keeps trading during spikes, as now (batch 75's warning was about putting the *core's* oil-filter cash into dip trades, which stays rejected).

## Batch 153 (new direction): cap how long the oil filter can keep the core out — rejected

Script: `scripts/b153.py` (proxy 1929–2026). Since 1946 there were 25 oil spells (median 6 months, longest 18; 10 lasted over 6 months, 4 over 12). Idea: after N months in a spell, go back in until oil drops below the threshold. Pre-registered: B and C must improve 1929–2026 and in 4 of 5 eras with no deeper worst drop.

| | 1975–99 | 2000–13 | 2014–26 | 1929–2026 |
|---|---|---|---|---|
| B current | 24.7% / 32% | 12.6% / 26% | 20.6% / 29% | **19.0%** / 65% |
| B cap 6 months | 26.6% / 32% | 9.0% / **54%** | 19.1% / 29% | 18.7% / 65% |
| B cap 12 months | 25.6% / 32% | 11.5% / 33% | 20.1% / 29% | 19.0% / 65% |
| C current | 28.0% / 38% | 14.8% / 31% | 22.8% / 39% | **21.4%** / 72% |
| C cap 6 months | 30.8% / 38% | 11.0% / **59%** | 20.7% / 39% | 21.1% / 72% |
| C cap 12 months | 29.1% / 38% | 13.3% / 40% | 22.3% / 39% | 21.4% / 72% |

The long spells are the valuable ones: a 6-month cap would have put the core back in during 2008 (C's worst drop 31% → 59%). **Rejected; the filter stays on for as long as oil stays high.** (Current spell: the lagged rule turned on again with the October 2026 reading, WTI +68% y/y; November was still +49%.)

## Batch 152: expected returns from today's expensive starting point (Shiller CAPE)

Script: `scripts/b152.py`. Every 5- and 10-year window of the long-history account model (1950–2026; BTC-like sleeve at T-bills; no haircut), grouped by the S&P's Shiller CAPE at the start (quintiles since 1950; "priciest" = CAPE above about 26.7; the latest CAPE in the data file is 35.2, Sep 2024).

| 10-year windows (median CAGR) | cheapest | 2 | 3 | 4 | **priciest** |
|---|---|---|---|---|---|
| S&P 500 (with dividends) | 15.1% | 12.7% | 10.8% | 9.6% | **5.7%** |
| C (worst window) | 24.8% (+20.1%) | 22.0% (+10.8%) | 19.7% (+11.1%) | 16.9% (+12.1%) | **12.4% (+6.4%)** |
| B (worst window) | 20.6% (+16.5%) | 18.2% (+10.0%) | 16.2% (+10.2%) | 13.4% (+9.7%) | **9.5% (+5.1%)** |

5-year windows from the priciest quintile: C 13.6%, B 11.2%, S&P 8.6% (median); C beat the S&P in 97% of them, B in 91%.

- **The system's return falls with valuations, roughly point for point with the S&P's.** The trend rules beat the market from every starting point, but they do not turn an expensive market into a cheap one.
- The priciest 10-year windows (n = 87 overlapping months) come almost entirely from 1997–2001 starts, i.e. essentially one episode. Treat the numbers as a warning, not a forecast.
- **Planning change (honesty fix, PLAYBOOK):** if the next decade resembles past expensive starts, expect about 10–14%/yr for C and 8–11% for B before tax (vs about 16–20% and 13–17% unconditionally after the 2-point haircut, batch 139). The 20%/yr goal then needs the BTC sleeve to keep working or more leverage than C uses.

## Batch 151 (new direction): 3x only when the market has not been choppy — rejected

Script: `scripts/b151.py` (built on batch 55's harness: 14 foreign indices and the US proxy). Batch 54 found 3x funds bleed in sideways markets, and batch 55's trend-*strength* switches could not see that coming. This tries choppiness *memory*: count the 200-day crossings over the last 2 years; hold 3x only if there were at most 4 (CH4) or 8 (CH8), otherwise 2x. Pre-registered: the foreign median must beat plain 3x in the full history and in 2010–26, and the US proxy must be within 0.2 point of 3x.

| | 2x | 3x | CH4 | CH8 |
|---|---|---|---|---|
| 14 foreign markets, median, full history | 11.0% / 60% | **12.8%** / 77% | 11.2% / 61% | 11.5% / 67% |
| … 1990–2009 | 17.0% / 59% | **21.4%** / 77% | 16.7% / 61% | 17.0% / 69% |
| … 2010–26 (sideways) | 3.4% / 51% | 2.5% / 68% | **3.9%** / 51% | 3.5% / 54% |
| US proxy 1929–2026 | 19.1% / 65% | **21.4%** / 72% | 19.7% / 67% | 19.6% / 72% |

It does help in the sideways 2010s, but it gives up too much of 3x's gain everywhere else; it behaves almost like 2x. **Rejected.** The batch-54 warning stands: if US stocks go sideways for a decade, B is the better version.

## Batch 150: a one-day crash like October 1987, with the oil filter not helping

Script: `scripts/b150.py` (long-history model, account and core day by day). In the proxy, the oil filter happened to have the core in cash in October 1987 (oil had recovered from its 1986 collapse). With the oil filter switched **off**:

| C, oil filter off | Oct 14 | Oct 15 | Oct 16 | **Oct 19 (S&P −20.5%)** | Aug 1987 → Dec 1988 |
|---|---|---|---|---|---|
| S&P | −2.9% | −2.3% | −5.1% | −20.5% | |
| C core | −6.4% | −5.3% | −6.9% | **0.0% (already in cash)** | |
| C whole account | −3.4% | −2.7% | −3.5% | 0.0% | worst drop 9%, −9% overall |

- The 1987 crash came after a week of falls that took the S&P below its 200-day average, so the legs and the trend-filtered streams were out by the Friday close. B was the same (account −8% worst drop).
- **A crash with no warning is the real risk.** From the core's measured sensitivity (about 2.2x the S&P on Oct 14), a −20% day while fully invested would cost C about **25–35% of the account in one day** (more if a dip trade is open in 3x funds) and B about 20–27%. No daily rule can avoid that; it is part of the 35–40% planning figure.
- The worst actual single days of the oil-off account since 1950 were −10% (C) and −9% (B) (26 Sep 1955).

## Batch 149: joint parameter shake — the adopted settings sit on a plateau, not a peak

Script: `scripts/b149.py` (proxy 1929–2026; results saved locally to `ext/b149_draws.csv`, not committed). 40 random draws moving every key setting at once: legs' average 180–220 days, pool trend 190–230, oil threshold +20% to +30%, oil lag 1–3 months, breaker −20% to −30% within 15–25 days, top-N 4–6, lookback 10–14 months.

| 1929–2026 CAGR | Adopted | Neighbours 10th pct | Median | 90th pct | Adopted beats |
|---|---|---|---|---|---|
| B | 19.0% | 17.4% | 18.2% | 19.0% | 90% |
| C | 21.4% | 20.0% | 21.2% | 21.8% | 60% |

- No cliff: every neighbour lands within about 1.5–2 points. That is the sign of a robust rule set, not a tuned one.
- In 2014–26 (the data most rules were designed on), C's adopted set beats only 20% of its neighbours (22.8% vs median 24.3%). Overfitting would show the opposite.
- B's adopted set is near the top of its cloud, mostly from 1975–99. A fair "lucky settings" allowance is **about 0.8 point for B and 0.2 for C**, inside the 2-point haircut already in the projections.
- No setting dominates (correlations with the 1929–2026 result all within ±0.5 across 40 draws). Shorter lookbacks looked slightly better, but the real 2002–26 test of 6/9-month ranking (batch 137) was worse, so nothing changes.

## Batch 148 (planning aid): what history says about living through a 20% drop

Script: `scripts/b147.py` (second half). Every time the long-history account model (1950–2026, BTC-like sleeve at T-bills) fell 20% or more from a peak:

| | C (3x legs) | B (2x legs) |
|---|---|---|
| Drops of 20%+ since 1950 | 10 | 3 |
| Deepest | −32% (1998) | −25% (1998) |
| Peak-to-recovery | 0.4–4.2 years (median about 1 year) | 0.5–0.7 years |
| Next 12 months after first hitting −20% | +1% to +54% (median about +25%); never negative | +28% to +39% |

- C's long one was 1999–2002 (4.2 years to recover). Its worst follow-up year was 1973–74 (+1%).
- Selling after the system falls was tested early on (equity-curve exits and drawdown cuts; section 'Round: maximizing the system') and lost 2-30%/yr. **These numbers are for staying the course, not a new rule.** For C, a fall of 20–25% is a normal event, not a sign that the system broke. The 35–40% planning figure (batch 130) still stands for a crash that the oil filter does not catch.

## Batch 147 (planning aid): projections with monthly contributions

Script: `scripts/b147.py` (first half). $10,000 to start plus $500 a month (about a Roth IRA's yearly limit). Same 1-year block bootstrap as batch 139, 2 points/yr haircut, BTC-like sleeve at T-bills, compared with the same contributions into the S&P 500 (dividends included, no haircut):

| | You put in | C: 10th / median / 90th pct | B: 10th / median / 90th pct | S&P 500 median | C beats S&P | B beats S&P |
|---|---|---|---|---|---|---|
| 5 years | $40,000 | $50k / **$69k** / $101k | $47k / **$62k** / $85k | $59k | 83% | 66% |
| 10 years | $70,000 | $126k / **$203k** / $353k | $111k / **$164k** / $255k | $144k | 92% | 72% |
| 20 years | $130,000 | $574k / **$1.22M** / $2.75M | $416k / **$761k** / $1.49M | $577k | 98% | 81% |

Before tax (in a Roth these are the final numbers). With the same caveats as batch 139: independent yearly blocks understate long bad stretches, and 1929–49 is not in the sample.

## Batch 146: rank the top-5 on return ÷ volatility (risk-adjusted momentum) — rejected

Scripts: `scripts/b146.py` (real cores, scratchpad harness) and `scripts/b146p.py` (proxy 1929–2026). Same pre-registered rule as batch 137.

| | Real 2002–13 | Real 2014–26 | Real 2002–26 | Proxy 1929–2026 |
|---|---|---|---|---|
| B 12-month (current) | 12.8% / 21% | 20.8% / 28% | **16.9%** / 28% | **19.0%** / 65% |
| B return ÷ volatility | 11.7% / 19% | 17.3% / 30% | 14.6% / 30% | 18.8% / 70% |
| C 12-month (current) | 15.3% / 26% | 22.6% / 33% | **19.0%** / 33% | **21.4%** / 72% |
| C return ÷ volatility | 14.3% / 25% | 22.6% / 32% | 18.5% / 32% | 21.2% / 74% |

Worse on both tests. Ranking on calmer streams steers the core away from the leveraged trend streams that earn the most. **Rejected.**

## Batch 145: after-tax returns — the account type matters more than any rule

Script: `scripts/b145.py`. Long-history account model (1950–2026); each year's net gain taxed (losses carried forward), as nearly all gains are short-term. Short-term 29% (24% federal + 5% state), long-term 20%. "Futures legs" = batch 144's cost saving plus 60/40 tax treatment on the legs' share of gains (about 26–27% of account gains).

| 1950–2026 CAGR | Roth / IRA | Taxable, leveraged funds | Taxable, futures legs |
|---|---|---|---|
| C | **20.5%** | 14.8% | 15.4% |
| B | **16.8%** | 12.1% | 12.6% |

- Tax costs about 5–6 points a year in a taxable account. Nothing found in 148 batches comes close to that size. **Use a Roth IRA (or traditional IRA / 401k brokerage window) for this system.**
- Futures recover only about 0.5–0.6 points of it in a taxable account (batch 144's limits apply).
- Rates differ by person and state; this is an illustration, not tax advice.

## Batch 144 (implementation): index futures instead of leveraged funds for the 200-day legs — optional, large accounts only

Script: `scripts/b144.py` (proxy 1950–2026, oil filter on). Leveraged funds cost a 0.90–0.95% fee plus financing (and real 3x funds lag the model by another 0.6–1.0%/yr, batch 65). Index futures (e.g. Micro E-mini S&P MES, Micro Nasdaq MNQ) cost about 0.03%/yr to trade and roll, with financing about T-bills + 0.25%.

| Core CAGR / worst drop | 1950–74 | 1975–99 | 2000–13 | 2014–26 | 1950–2026 |
|---|---|---|---|---|---|
| B, leveraged funds (model) | 22.0% / 27% | 24.7% / 32% | 12.6% / 26% | 20.6% / 29% | 20.9% / 32% |
| B, funds with real-fund drag | 21.9% / 27% | 24.5% / 32% | 12.6% / 26% | 20.4% / 29% | 20.8% / 32% |
| B, futures | 22.5% / 26% | 25.1% / 32% | 12.9% / 26% | 21.0% / 29% | **21.3%** / 32% |
| C, leveraged funds (model) | 26.0% / 33% | 28.0% / 38% | 14.8% / 31% | 22.8% / 39% | 24.0% / 41% |
| C, funds with real-fund drag | 25.6% / 33% | 27.7% / 38% | 14.6% / 31% | 22.5% / 39% | 23.7% / 41% |
| C, futures | 26.6% / 33% | 28.6% / 38% | 15.1% / 31% | 23.3% / 38% | **24.5%** / 41% |

- Futures add about 0.5 points/yr to B's core and 0.8 to C's, i.e. **about +0.3 (B) and +0.45 (C) points/yr for the whole account**, in every era.
- **In a taxable account the bigger gain is tax:** US index futures are taxed 60% long-term / 40% short-term whatever the holding period (Section 1256), versus nearly all short-term for the funds (see batch 145).
- Practical limits: one MES contract is about $34,000 of S&P exposure and one MNQ about $50,000 of Nasdaq, so the legs size sensibly only from roughly $250,000 of account; futures need a futures-approved account and can bring margin calls; most IRAs do not allow them. The proxy holds constant leverage daily, while futures drift between re-sizes (re-size weekly).
- **Verdict: optional for large taxable accounts; the leveraged funds stay the default.**

## Batch 143 (new direction): trend ensemble on the S&P/Nasdaq legs — rejected

Script: `scripts/b143.py` (proxy 1929–2026, oil filter on). The BTC sleeve uses three averages (fraction above 20/50/100 days). Here the legs do the same: exposure = L × the share of three moving averages the price is above. Pre-registered: B and C must both improve 1929–2026 and in at least 4 of 5 eras, with no deeper worst drop.

| 1929–2026 CAGR / worst drop | B (2x legs) | C (3x legs) |
|---|---|---|
| 200-day only (current) | **19.0%** / 65% | **21.4%** / 72% |
| 150/200/250 | 19.0% / 66% | 21.4% / 72% |
| 100/200/300 | 18.8% / 69% | 21.1% / 75% |
| 50/100/200 | 18.1% / 66% | 20.9% / 72% |

The faster mixes help in 1950–99 but lose clearly in 1929–49 and since 2000; none beats the single 200-day overall. **Rejected.** (A foreign-index third leg was not tested: there are no liquid leveraged foreign funds, and foreign trend streams were already weak in batches 13, 40 and 72.)

## Batch 142 (new direction): monthly tail-hedge puts on the C core — rejected

Script: `scripts/b142.py` (real C core 2002–26 with the oil filter on and off; scratchpad harness). Each month-end, buy 1-month S&P puts 5% or 10% out of the money, sized to the core's trailing 63-day beta (none when the core is in cash); Black-Scholes at VIX plus skew (5 / 8 points), plus 5% of premium for the spread; settled at the next month-end. Re-run with puts priced at VIX with no skew (cheaper than real).

| C core 2002–26 | oil filter on | oil filter off |
|---|---|---|
| No hedge | **19.0% / 33%** | **15.4% / 44%** |
| 10% OTM puts, realistic price | 14.3% / 36% | 9.1% / 49% |
| 10% OTM puts, priced at VIX (too cheap) | 18.1% / 34% | 14.0% / 46% |
| 5% OTM puts, realistic price | 6.4% / 41% | 0.0% / 67% |

- Premiums cost 4–17%/yr of the core; payoffs returned 0.3–3%/yr. The hedges made even the worst drop *deeper*, because the core's big drops are slow slides and whipsaws that the 200-day rule and breaker already handle, not one-month crashes. Re-levering to the same drop was never possible.
- **Rejected,** even at prices below the real market.

## Batch 141 (new direction): momentum-crash guard — rejected

Script: `scripts/b141.py` (proxy 1929–2026). Momentum strategies tend to crash in sharp rebounds after bear markets (Daniel & Moskowitz 2016: 1932, 2009). Guard: when the market's 24-month return is negative at a month-end (5–37% of month-ends depending on era), spread the 50% top-5 slot over all live streams instead of the 5 leaders. Pre-registered: proxy improves 1929–2026 and in 4 of 5 eras for B and C.

| 1929–2026 CAGR / worst drop | 1929–49 | 2000–13 | 2014–26 | 1929–2026 |
|---|---|---|---|---|
| B current | 13.6% / 65% | 12.7% / 26% | 20.6% / 29% | **19.1%** / 65% |
| B with guard | 13.4% / 60% | 13.0% / 23% | 20.2% / 29% | 19.1% / 60% |
| C current | 13.7% / 72% | 14.8% / 31% | 22.8% / 39% | **21.4%** / 72% |
| C with guard | 12.9% / 71% | 15.1% / 30% | 22.4% / 39% | 21.2% / 71% |

It trims some drops (B 1929–49 65%→60%, 2000–13 26%→23%) but adds no return and improves only 2 of 5 eras. Our top-5 are long-only streams that each have their own trend filter, so the classic short-side momentum crash mostly does not apply. **Rejected.**

## Batch 140 (new direction): cut leverage when T-bill rates are high — rejected

Script: `scripts/b140.py` (1929–2026 proxy, oil filter on). The idea: leveraged funds cost more to finance when rates are high, so drop the 200-day legs one notch (C 3x→2x, B 2x→1x) while T-bills are above a threshold. Since a leveraged fund returns about rf + L×(stock return − rf), this is really a bet that stocks beat T-bills by less when rates are high. Pre-registered: adopt only if B and C both improve 1929–2026 and in 4 of 5 eras, with no deeper worst drop, and neighbouring thresholds agree.

| CAGR / worst drop | 1929–49 | 1950–74 | 1975–99 | 2000–13 | 2014–26 | 1929–2026 |
|---|---|---|---|---|---|---|
| B 2x always (current) | 13.6% / 65% | 22.1% / 27% | 24.7% / 32% | 12.7% / 26% | 20.6% / 29% | **19.1%** / 65% |
| B 1x when T-bills > 5% | 13.3% / 65% | 22.6% / 27% | 21.3% / 28% | 12.7% / 26% | 18.9% / 28% | 18.1% / 65% |
| C 3x always (current) | 13.7% / 72% | 26.0% / 33% | 28.0% / 38% | 14.8% / 31% | 22.8% / 39% | **21.4%** / 72% |
| C 2x when T-bills > 5% | 13.2% / 72% | 26.5% / 33% | 25.1% / 32% | 14.9% / 30% | 23.1% / 33% | 20.7% / 72% |

- Both lose about 1 point a year over the whole history. Most of the loss is in 1975–99, when T-bills were above 5% on 90% of days but stocks still did very well (the 1980s–90s bull market).
- It does trim some drops (C 1975–99 38%→32%, 2014–26 39%→33%), but that is just less leverage, and the pre-registered rule asks for return.
- The daily T-bill series in this data is rounded to 0.01% a day (steps of about 2.6%/yr), so the 4% and 5% thresholds behave identically. That does not change the result.
- **Rejected.** High rates alone are not a reason to cut leverage.

## Batch 139: projections for the report (block bootstrap, 1950–2026)

Script: `scripts/b139.py`. The long-history account model from batch 129 (B and C, no margin, oil filter, active dip reserve, BTC-like sleeve at T-bills + 0% or + 10%), resampled in random 1-year blocks (20,000 paths). Starting from $10,000, with 0, 2 or 4 points a year taken off for real-world slippage, fund tracking error and edge decay. Not a candidate: expectations only.

10-year outcomes from $10,000 (10th percentile / median / 90th percentile; median CAGR; chance of averaging 20%+/yr):

| Version, BTC sleeve | haircut 0 | haircut 2 pts | haircut 4 pts |
|---|---|---|---|
| C, sleeve = T-bills | $32k / **$62k** / $126k; 20.1%; 51% | $26k / **$52k** / $105k; 17.8%; 37% | $22k / **$42k** / $86k; 15.5%; 24% |
| C, sleeve = T-bills + 10% | — | $34k / **$65k** / $134k; 20.6%; 54% | $28k / **$54k** / $109k; 18.3%; 39% |
| B, sleeve = T-bills | $27k / **$46k** / $83k; 16.5%; 26% | $22k / **$38k** / $68k; 14.2%; 14% | $18k / **$31k** / $56k; 12.0%; 7% |
| B, sleeve = T-bills + 10% | $34k / **$59k** / $107k; 19.4%; 46% | $28k / **$49k** / $88k; 17.2%; 30% | $23k / **$39k** / $71k; 14.7%; 16% |

- 1 year ahead (C, sleeve = T-bills, haircut 2): median +16%, 10th percentile −3%, a 15% chance of a losing year. B: median +13%, a 16% chance of a loss.
- The bootstrap treats years as independent, so it understates long losing stretches. The real 1950–2026 rolling windows (batch 129) never showed a 5-year loss, but 1929–49 (not in this sample) had a 65–72% worst drop.
- **Honest central case for planning: C about 16–20%/yr, B about 13–17%/yr, before tax.** The 2015–26 backtests (C 42%, B 36%) include Bitcoin's best decade and are not a forecast.

## Batch 138: inverse-volatility weights for the top-5 — rejected (near miss)

Script: `scripts/b138.py` (real B/C cores 2002–26, scratchpad harness). The top-5 get weights proportional to 1/volatility (still 50% in total, max 20% each) instead of 10% each. Pre-registered: B and C must both improve in 2002–13 and 2014–26 with the worst drop at most 1 point deeper, then pass the long proxy.

| | 2002–13 | 2014–26 | 2002–26 | worst year |
|---|---|---|---|---|
| B equal 10% (current) | 12.8% / 21% | 20.8% / 28% | 16.9% / 28% | −9% |
| B inverse vol, 63 days | 12.9% / 21% | 20.4% / 28% | 16.8% / 28% | −9% |
| B inverse vol, 252 days | 13.6% / 21% | 20.7% / 28% | 17.2% / 28% | −9% |
| C equal 10% (current) | 15.3% / 26% | 22.6% / 33% | 19.0% / 33% | −14% |
| C inverse vol, 63 days | 15.4% / 26% | 22.9% / 33% | 19.2% / 33% | −13% |
| C inverse vol, 252 days | 16.1% / 26% | 23.4% / 33% | 19.8% / 33% | −13% |

- The 252-day version helps C in both periods (+0.8 points each) and B in 2002–13, but B is 0.1 point worse in 2014–26, so it fails the rule as written. Two variants were tried, which also raises the bar.
- **Rejected; equal weights stay.** Recorded as a near miss. It is not re-tested with a looser rule.

## Batch 137: rank the top-5 on 6/9/12-month returns together — rejected

Script: `scripts/b137.py`. The top-5 are ranked on the average rank of 6-, 9- and 12-month returns instead of 12 months alone (a common way to make momentum less sensitive to one lookback). Same pre-registered rule as batch 138.

| | 2002–13 | 2014–26 | 2002–26 | worst year |
|---|---|---|---|---|
| B 12-month (current) | 12.8% / 21% | 20.8% / 28% | 16.9% / 28% | −9% |
| B 6/9/12 ensemble | 12.6% / 21% | 20.5% / 29% | 16.6% / 29% | −10% |
| C 12-month (current) | 15.3% / 26% | 22.6% / 33% | 19.0% / 33% | −14% |
| C 6/9/12 ensemble | 14.7% / 28% | 22.1% / 33% | 18.5% / 33% | −15% |

Worse for both versions in both periods. **Rejected** without the long-proxy check.

## Batch 136: calendar-trade dates around holidays, and the audit wrap-up

**Calendar dates.** The backtest holds the turn-of-month trade over the last trading day of the month and the first 3 trading days of the next (buy at the close before, sell at the close of the 3rd trading day). The pre-holiday trade is held over the last session before an NYSE holiday. `dip_signals.py` worked out the turn-of-month buy date with plain weekdays, ignoring holidays. Over 2026–27 that gives a wrong date once: **May 2027**, when Memorial Day (May 31) falls on the month's last weekday. The script would have said buy at the close of May 28 instead of May 27, missing the held day. **Fixed:** the script now uses NYSE trading days (weekdays minus the holiday list, which runs through 2027) and prints the exact sell date as well (for example, buy 2026-12-30, sell 2027-01-06). The pre-holiday dates already skipped holidays and were correct.

**Paper script re-check.** After batches 134–135, `paper_log.py` ran cleanly on the backdated test folder, and the three `TARGETS_OUT` runs (B, C, FULL) wrote valid files. Re-running with the same data date added no duplicate rows.

**Audit wrap-up (batches 133–136).** Every live component of the recommended versions has been checked against the backtest code: top-5 ranking, the stream-to-fund mapping, the exposure cap, vol-target sizing, oil timing, the breaker, the BTC sleeve, the dip rules and off-switches (batches 22–24 and 132), and the calendar dates. Five mismatches were found and fixed, and none changes a backtest number. From 2026-12-07 the forward paper test follows exactly what was tested.

## Batch 135: the rest of the live-vs-backtest audit (two more fixes, three components confirmed)

I continued batch 134's audit through the remaining live components of Versions B and C, using the backtest code as the reference.

**Fix 1: how C holds the "3x" library strategies.** Five library strategies are already 3x (SPY3x/QQQ3x + 10-month trend, SPY3x/QQQ3x + 200-day trend, HFEA). In every backtest, C included, they are held in **2x funds** at the same capital (2/3 of the strategy plus 1/3 cash). Live Version C mapped them into 3x funds (UPRO/TQQQ/TMF) and counted them as 3 toward the exposure cap, so the cap then scaled the rest of the core down. In the backtest, C's top-5 held at least one of them in **52% of months** (B: 73%, mapped correctly). The QQQ vol-target strategy also counted 1.5 toward the cap live but 2 in the backtest. **Fixed** in `stream_holdings.emb_nm` / `to_tickers`: only the liquid SPY/QQQ strategies go into 3x funds in C. A programmatic check now finds zero differences in exposure for all 31 strategies in both versions.

**Fix 2: the core's vol-target sizing.** The backtest sizes the core with min(vol target × 1.5, exposure cap, 100%). The vol target there comes from the core's **own** unlevered mix over its last 12 months. Live used the vol of a different series (the full 31-strategy machine), which in practice never binds. In the backtest it binds only after violent years: C 3.6% of rebalances (2010, and March 2020 to February 2021), B 0.4%. Dropping it entirely costs B nothing and C 0.06 points a year, but deepens C's worst drop from 33% to 35% (`scripts/b135.py`). **Fixed:** new `stream_holdings.core_lvt` replays the past 12 month-ends' picks and computes the same number. Against the backtest at all 275 month-ends since 2004 (`scripts/b135d.py`), the median difference is 0.000 and the limit binds in the same months (12 of the backtest's 13 for C). It needed numpy's population std, as the sim uses. `signals.py` now prints the sizing line for B and C. Today C's own-core vol is 40%, so its vol target allows 1.14x; the exposure cap allows 1.09x; the oil spike makes it 0 anyway. The full no-margin reference version keeps the old formula.

**Confirmed, no change:**
- **Oil filter timing:** both use the monthly WTI average from 2 months earlier for the coming month (December 2026 uses September). The backtest applies it from the month-end close, live from the weekly run, and the oil exit is immediate in both.
- **BTC sleeve:** both use BTC-USD daily closes on calendar days with 20/50/100-day averages, re-checked daily. Batch 106 showed checking only on NYSE days costs nothing.
- **Breaker:** the backtest compares today's core value with the peak of the last 21 values (today and the 20 trading days before), which is the live wording ("more than 25% within 20 trading days"). Re-entry at the next rebalance in both.

**Lesson (batches 133–135):** four real mismatches between the live script and the tested code, none visible from the README descriptions. Every backtest number stands. The live instructions and the forward paper test now follow the tested rules.

## Batch 134: live top-5 picks now match the backtest (consistency fix)

After batch 133 found a mismatch in Version A's printout, I checked the core's top-5 rule for B and C. The live script (`signals.py`) ranked strategies by their plain monthly returns over the last 12 completed months. The backtest ranks each strategy over the last 252 trading days **as it is held**: liquid 1x strategies in 2x funds, SPY/QQQ strategies in 3x funds for C, and 3x strategies in 2x funds. Leverage changes the order: in C, the 3x SPY/QQQ streams rank higher.

**How often did they agree?** I replayed both rules at every backtest rebalance date, 2004–2026 (`scripts/b134a.py` picks, `scripts/b134b.py` comparison):

| | same 5 picks | average overlap |
|---|---|---|
| B, month-end book | 13–22% | 3.3–3.5 of 5 |
| B, mid-month books | 5–17% | 3.0–3.4 of 5 |
| C, month-end book | 8–16% | 2.5–2.8 of 5 |
| C, mid-month books | 3–12% | 2.2–2.7 of 5 |

That is a large gap: the live script was not running the tested rule.

**Which rule is better?** The core sims re-run with ranking on the plain streams, which is what the live script did (`scripts/b134c.py`):

| core 2002–26 | 2002–13 | 2014–26 | all | worst drop |
|---|---|---|---|---|
| B, rank as held (backtest) | 12.8% | 20.8% | **16.9%** | 28% |
| B, rank on plain streams (old live) | 12.2% | 20.5% | 16.4% | 32% |
| C, rank as held (backtest) | 15.3% | 22.6% | **19.0%** | 33% |
| C, rank on plain streams (old live) | 14.7% | 23.1% | 19.0% | 34% |

The old live rule was no better: B lost 0.5 points a year with a 4-point deeper drop, and C was mixed. **The backtest is the reference**, since every reported result used it.

**Fix:** new `held_series` and `top5_held` functions in `scripts/stream_holdings.py`. They rebuild the held series exactly as the backtest does, and `signals.py` now ranks with them through the latest close. Since each weekly tranche re-picks with the current ranking, this also matches the backtest's mid-month books.

**Checks:**
- **Agreement with the backtest's picks** (`scripts/b134d.py`): 99% identical for B and C at month-ends, 98–100% at mid-month. The remaining 1–2% are near-ties.
- **Scripts run cleanly:** A, B and C all print. Today's top-5 for B is Sector momentum top-3, Sector momentum 2x + filter, Sector momentum + SPY filter, EEM trend and IWM trend. C has SPY RSI2 dip-buy instead of IWM trend, because it ranks the SPY streams at 3x. The core is in cash anyway while the oil filter is on.
- **No backtest number changes:** the backtests already used this rule. The forward paper test will now follow it from the first week.
- **PLAYBOOK:** one clarifying line under the version table.

## Batch 133: two fixes to Version A's printed targets (live output now matches the backtest)

While looking at whether Version A (margin) could be added to the paper-test script, I found two gaps between what `scripts/signals.py` prints for A and what A's backtest does.

1. **The 2.5x exposure cap was missing from the printout.** The backtest (tr4, `effcap=2.5`) caps the core's total exposure, counting the leverage inside the funds: 3x streams are held in 2x funds and count 2, 2x streams count 2, the QQQ vol-target stream counts 1.5, the rest count 1. The printout only multiplied the weights by vol-target leverage × 1.5. On the 2026-11-30 data this would have meant 2.31x of the core sleeve instead of the capped 2.01x, about 15% more exposure than was tested. It shows 0 today only because the oil filter has the core in cash. **Fixed:** the cap is now applied exactly as in the backtest, and the printout shows vol-target leverage, the cap's limit and the invested amount.
2. **The A table was labelled "% of account" but is % of the core sleeve.** In Version A the core is 70% of the account (100% if the BTC safeguard is off). Read literally, the old label meant 30% too much in the core. **Fixed:** the label now says "% of the core sleeve" and tells you to multiply by 0.7.

Neither fix changes a rule or a backtest number. They make the live instructions match what was tested. Versions B and C were not affected: their printout already applied the cap and the sleeve weights.

**Version A is still not in `scripts/paper_log.py`.** Its streams are printed as strategy names, not tickers, and the margin financing would have to be modelled too. The weekly task may track A by hand in a separate file; B, C and FULL are scripted.

## Batch 132: a script for the forward paper test

The forward paper test (hypothetical $10,000 per version from 2026-12-07) is the only check that is truly out of sample. Until now the weekly task would have worked out the hypothetical accounts by hand each week. That is error-prone, and different runs could use slightly different assumptions. Two changes fix it:

- `scripts/signals.py`: with `TARGETS_OUT=<file>`, the no-margin versions (B, C, FULL) also write their targets as JSON: tickers as a share of the account, plus sleeve weights, oil and safeguard status. The printed output is unchanged.
- **New `scripts/paper_log.py`.** It appends each week's targets to `data/paper_targets.jsonl`, then recomputes every version day by day from the start using real closing prices, and appends one row per version to `data/paper_log.csv`. Both files are append-only. The model follows the backtest rules:
  - New targets take effect at Monday's close (the first trading day after the data date).
  - The core holds the target tickers and lets them drift until the next week. The whole core is re-set each week, since batch 128 found the 4 tranches make little difference.
  - The BTC sleeve is re-set at each NYSE close to the 20/50/100-day score, invested through IBIT.
  - Dip rules A/B/C, each with its 3-year off-switch, use the whole reserve (SSO/QLD for B and FULL, UPRO/TQQQ for C).
  - Sleeves are re-set at month-end only when one is more than 5 points off.
  - Idle cash earns the 13-week T-bill; trades cost 2bp per side. SPY buy-and-hold is tracked from the same first close.
- **Not modelled:** the optional calendar trades, the daily breaker, intraday fills, taxes, and Version A (margin).

**Checks run** (in a test folder, not the real log):
- **Backdated run from 2026-06-01** with made-up targets (60% SSO/QLD for B, 55% UPRO/TQQQ for C; then an empty core from September): no errors. B −6.4% vs SPY −3.5% (SSO −10.9% and QLD −27.2% over the same period).
- **Hand check:** the drifting core, the BTC sleeve on its own (+14.0%) and the dip reserve on its own (+16.0%) add up to −5.5% before costs and month-end re-sets. That is within about 1 point of the script's −6.4%.
- **Off-switch match:** rule C's off-switch reads −4.0% (OFF), the same as `dip_signals.py`.
- **Re-runs:** running twice does not duplicate rows.
- **Live start:** with today's real targets (oil spike, so the core is in cash), every version correctly reports "not started yet", because the first targets take effect at the close on 2026-12-07.

The weekly task now runs this script and reports its numbers.

## Batch 131: managed-futures insurance against the no-oil crash, re-checked for Version C (stays optional)

Batch 130 showed that C's whole account could fall about 40% in a bear market without an oil spike. The PLAYBOOK already lists about 10% of the core in a managed-futures ETF (DBMF) as optional insurance (batches 37–38). Is it worth recommending more strongly for C?

Test (`scripts/b131.py`, run from the scratchpad): the real 2015–26 C account (55/25/20, calendar trades), with the core run both with and without the oil filter (batch 130). 10% or 20% of the core goes into managed futures: batch 37's simulated long/short trend sleeve with a 0.9% fee, or real DBMF from June 2019 (simulated before that).
Pre-registered: recommend it more strongly for C only if it cuts the no-oil worst drop by at least 5 points **and** costs no more than 1.5 points a year in the normal (oil filter on) account.

| C account 2015–26 | oil filter on: per year / worst drop | oil filter off: per year / worst drop | 2022 (filter off) |
|---|---|---|---|
| no managed futures | 42.3% / 24% | 39.4% / 40% | −34.0% |
| 10% of core, simulated | 41.4% / 23% | 38.6% / 38% | −31.6% |
| 10% of core, real DBMF from 2019 | 41.5% / 23% | 38.7% / 38% | −31.3% |
| 20% of core, simulated | 40.8% / 22% | 38.6% / 36% | −29.1% |
| 20% of core, real DBMF from 2019 | 40.4% / 22% | 38.1% / 35% | −28.4% |

- **It fails the bar.** 10% of the core cuts the no-oil worst drop by only 2–3 points, for about 0.9 points a year. 20% cuts 4.5–5.3 points but costs 1.6–2.0 points a year. Managed futures did well in 2022 (DBMF about +22%), but 5–11% of the account can only offset a few points of a 34% loss.
- **It stays an optional extra, unchanged.** It is a reasonable choice for someone who would rather give up about 1 point a year to shave 2–3 points off the next no-oil crash. It is not a fix: the realistic bad case for C stays about 35–40%.
- No pre-2000 check was needed, since nothing is adopted. The only lever that really shrinks the no-oil crash is less leverage, i.e. Version B (batches 35–36, 130).

## Batch 130: stress test, a crash without an oil spike (honesty check, no change)

Batch 129 noted that 2008 and 2022 look mild in the backtests because oil spiked first and the oil filter moved the core to cash. What if the next bear market comes with calm oil? I reran Version C's real 2002–26 core with the oil filter switched off. Every other rule stays on: 3x 200-day legs, 2.5 exposure cap, −25%/20-day breaker. Scripts: `scripts/b130.py` (core) and `scripts/b130b.py` (whole account), run from the scratchpad.

| Version C core | 2002–13 | 2014–26 | 2008 | 2020 | 2022 | worst drop |
|---|---|---|---|---|---|---|
| oil filter on (as adopted) | 15.3% | 22.6% | +1% | +54% | +1% | 33% |
| oil filter off | 12.4% | 18.3% | **−20%** | +53% | **−38%** | **44%** |

Worst drop within each crash: 2007–09: 26% with the filter, 44% without. 2020: 30% either way (no oil spike, so the filter did nothing). 2021–23: 13% with, 44% without.

| Whole C account (55/25/20, calendar trades), 2015–26 | per year | worst drop | 2022 |
|---|---|---|---|
| core with oil filter, actual BTC | 42.3% | 24% | −14.8% |
| core without oil filter, actual BTC | 39.4% | **40%** | **−34.0%** |
| core without oil filter, BTC fades from 2021 | 32.9% | 34% | −29.0% |

- **The realistic bad case for C is a 35–40% fall, not 24%.** The 24% worst drop in the 2015–26 backtest depends on the oil filter happening to fire before 2022. The long proxy says the same: without the filter, C's 2000–13 drop goes from 31% to 63% (batch 124).
- **The breaker does not help in slow bear markets.** It fires on a 25% fall within 20 days, not on a grind lower like 2022.
- **Nothing is adopted.** Batches 35–36 already tested fixes for this case and none helped except less leverage. This changes expectations only: the PLAYBOOK now says to plan for a 35–40% drop in C.
- **Version B, same test** (`scripts/b130c.py`): without the oil filter, B's core loses 15% in 2008 and 30% in 2022 (worst drop 35% vs 28%). The whole B account loses 29.1% in 2022 instead of 11.5%, with a worst drop of 34.5% instead of 19%. The no-margin version is not immune; it is somewhat milder.

## Batch 129: what to expect year by year, long history (no change)

Batch 113 gave 5- and 10-year odds from 1950, and batch 116 gave 1-, 3- and 5-year odds for 2015–26 only. This fills the gap: 1-, 3-, 5- and 10-year return ranges for the adopted versions over the long history (`scripts/b129.py`, the batch 113/114 model, windows from 1950). The BTC sleeve is modelled as T-bills + 0% (no edge) or + 10%. These are backtest numbers before the 2–4 points for execution and decay.

**Version C** (55/25/20), BTC sleeve with no edge:

| holding period | worst 5% of starts | worst 10% | median | best 10% | chance of a loss | chance of 20%+/yr | worst ever |
|---|---|---|---|---|---|---|---|
| 1 year | −5.8% | −1.3% | **18.3%** | 49.1% | 12% | 47% | −23.6% |
| 3 years (per yr) | +5.0% | +8.6% | **20.7%** | 33.2% | 2% | 53% | −7.5% |
| 5 years (per yr) | +8.7% | +10.6% | **20.8%** | 30.0% | 0% | 54% | +1.1% |
| 10 years (per yr) | +11.1% | +13.6% | **20.4%** | 26.0% | 0% | 53% | +6.1% |

Worst drop 32% (since 1950). Worst calendar years: 2002 −20%, 1973 −20%, 1994 −9%, 1966 −7%, 1953 −6%. 14% of calendar years lost money.

With the BTC sleeve at T-bills + 10%: 1-year median 21.3% (8% chance of a loss), 10-year median 23.4% (70% chance of 20%+, worst +8.8%).

**Version B** (60/25/15), BTC sleeve with no edge: 1-year median 14.8% (11% chance of a loss, worst −17.4%), 3-year 16.8% (2% chance of a loss), 10-year 16.6% (20% chance of 20%+, worst +4.9%). Worst drop 25%. Worst calendar years: 1973 and 2002 at −15%.

- **A single year is a wide bet.** For C, 1 year in 8 loses money and 1 in 10 gains over 49%. The 10-year spread is much narrower (13.6% to 26.0% for the middle 80%). This is why the PLAYBOOK asks for a 3-year minimum.
- **2008 is not among the worst years in this model** because the oil filter had the core in cash from December 2007 to December 2008 (oil spiked first; the model account made +4% that year). Batch 35 showed the same luck covering 2022. A crash without an oil spike would hit harder. 1973–74 and 2000–02 are the examples here.
- **These windows start in 1950.** The 1929–49 stretch (the core proxy fell about 80% with 3x legs; batch 128) is left out because the dip reserve needs post-1945 data. A 1930s-type depression would be far worse than anything in this table.
- PLAYBOOK: one line added under the odds bullets (an honesty addition, no rule change).

## Batch 128: rebalance day and tranches for the C core (keep 4 tranches)

Batch 15 found the old leveraged machine depended a lot on which day it rebalanced, and adopted 4 weekly tranches. The C core is different: half of it is the two 3x trend legs, which switch daily, and only the top-5 picks are re-picked. Is the rebalance day still a risk, and do the 4 tranches still matter?

Test (`scripts/b128.py`): long proxy 1929–2026 (12-month top-5 of the trend pool + S&P/Nasdaq 3x 200-day legs, oil filter, breaker), re-picked every 21 trading days from 11 different start days. Compared 1 tranche (the whole top-5 book at once) with 4 tranches (a quarter every ~5 days). Pre-registered: switch to the simpler single monthly re-pick only if its median beats 4 tranches in every era, with a worst-case drawdown no more than 2 points deeper.

| era | 1 tranche: median (range over start days) | 4 tranches: median (range) | worst drop 1 / 4 |
|---|---|---|---|
| 1929–49 | 13.3% (10.9–14.8) | 13.3% (10.7–14.5) | 80% / 80% |
| 1950–74 | 26.3% (24.5–26.7) | 25.8% (24.4–26.4) | 45% / 44% |
| 1975–99 | 27.2% (26.6–28.1) | 26.9% (26.3–27.7) | 40% / 39% |
| 2000–13 | 15.1% (14.8–15.4) | 15.1% (15.0–15.2) | 32% / 31% |
| 2014–26 | 23.6% (23.0–25.0) | **24.0%** (22.3–25.5) | 42% / 42% |
| 1929–2026 | 21.2% (20.6–21.7) | 21.3% (20.2–21.8) | 80% / 80% |

- **The rebalance day barely matters for this core.** The spread across start days is about 1 point (2–4 in 1929–49), whereas batch 15's leveraged machine made 30.6% with exact month-end rebalancing but a median of 17.5% across nearby days. The daily-switching trend legs and the breaker carry the risk control, so the re-pick timing is a minor detail.
- **Tranches make almost no difference either way.** One tranche is 0.3–0.5 points higher in 1950–99 but 0.4 lower in 2014–26, so it fails the "every era" rule. **Keep the 4 weekly tranches.** If the weekly routine ever feels like too much, one monthly re-pick would cost little; that is a convenience, not a rule change.
- The 1929–49 drop of about 80% is the 1930s with 3x legs (proxy, no cap). It is a reminder that 3x legs can fall very far in a long bear market. That is the case for the breaker, the 2.5x exposure cap in the real core, and the PLAYBOOK warning that C is for money you can watch fall a lot.

## Batch 127: the BTC safeguard's lookback window (keep 3 years)

The safeguard moves the BTC sleeve's 25% into the core whenever the sleeve's trailing 3-year return is below T-bills. Would 2 or 4 years be better?

Pre-registered rule: change the window only if it beats 3 years in **both** of these tests.
1. Every BTC scenario in the real 2015–26 account by at least 0.5 points with no worse drawdown.
2. On real boom-and-fade assets, in at least 60% of assets both before and after 2000, with a median gain of at least 0.2 points.

**Part 1: real 2015–26 Version C account with made-up BTC paths** (`scripts/b127.py`, from the scratchpad). With actual BTC the safeguard never triggers at 3 or 4 years, so all windows give 42.3%. When BTC is made to fade in a straight line (T-bills, −20%/yr or −40%/yr from 2019, 2021 or 2023), 2 years beats 3 years by 1.4–3 points in 2021–26. But a smooth straight-line decline is exactly where a fast switch wins by construction.

**Part 2: real assets** (`scripts/b127b.py`). The same sleeve design (2x, trend ensemble on 20/50/100-day averages) on 10 US industries from 1950 and 14 foreign stock indices from 1975, each as 25% of an account next to the US market. These assets really did boom and fade: Japan after 1989, tech after 2000, Europe after 2007, energy, Brazil.

| window vs 3 years | before 2000: beats in | median | 2000–26: beats in | median |
|---|---|---|---|---|
| no safeguard | 59% of 17 | +0.06 pt | 33% of 24 | −0.44 pt |
| 2 years | **24%** | **−0.17 pt** | **46%** | **−0.22 pt** |
| 4 years | 59% | +0.05 pt | 54% | +0.04 pt |

- **The 2-year window fails on real data.** Real prices are choppy, so a 2-year look switches the sleeve off after ordinary bad stretches and misses the recovery. The smooth made-up fades in part 1 hid this.
- **4 years is a tie with 3**, well under the bar. No reason to change.
- **The safeguard itself earns its place since 2000** (no safeguard is 0.44 points worse at the median) and costs almost nothing before 2000. It is cheap insurance, like the dip rules' 3-year off-switch (batch 112).
- **Decision: keep 3 years.** No change to PLAYBOOK or the weekly task.

## Batch 126: how much trading cost the dip reserve can take (no change)

Robustness check, nothing to adopt. The model charges 0.04% per side on each dip and calendar trade. I re-ran the real 2015–26 account with 0.10%, 0.15%, 0.20% and 0.30% per side (`scripts/b126.py`, run from the scratchpad).

| 2015–26 whole account | 0.04% | 0.10% | 0.15% | 0.20% | 0.30% |
|---|---|---|---|---|---|
| C, dip rules only | 40.4% | 38.2% | 36.1% | 34.5% | 32.1% |
| C, dip + calendar | **42.3%** | 39.9% | 37.8% | 35.6% | 31.9% |
| B, dip rules only | 34.5% | 33.6% | 32.8% | 31.8% | 29.9% |
| B, dip + calendar | **35.8%** | 33.9% | 32.5% | 31.0% | 29.1% |

With the reserve left in T-bills: C 31.4%, B 31.1%.

- **The dip rules survive realistic costs.** Even at 0.30% per side, C's reserve still adds about 0.7 points over T-bills (32.1% vs 31.4%). But each 0.05% of extra cost removes roughly 1.5–2 points from C. Trading costs matter more than any rule tweak tested since batch 96.
- **Calendar trades are the cost-sensitive part.** In C they add about 1.7 points up to 0.15%, 1.1 at 0.20%, and nothing at 0.30%. In B they add 1.3 at 0.04%, 0.3 at 0.10%, and lose money from 0.15%. This matches batch 88, so the PLAYBOOK rule stays: skip calendar trades if your all-in cost is above about 0.10% per side.
- **Practical point:** UPRO, TQQQ, SSO and QLD have spreads of about 0.01–0.03% and market-on-close orders cross no spread. So 0.04% is realistic for a commission-free broker. Paying a spread on market orders during the day, or a per-trade fee on a small account (for example $1 on a $2,000 order is 0.05%), is what would push costs into the range where the edge shrinks.

## State of the research after 125 batches (2026-12-05)

This updates the 95-batch summary below; the earlier one is kept for the record.

**What the system is now (see PLAYBOOK.md):**
- **Version B** (recommended, no margin): unchanged. 60% core (top-5 + SPY/QQQ 200-day legs in 2x funds, oil filter, −25%/20-day breaker) / 25% BTC trend / 15% dip reserve in 2x funds. 2015–26: 34.5%, or 35.8% with the optional calendar trades.
- **Version C** (aggressive): changed in batch 114 to **55% core / 25% BTC / 20% dip reserve**, with 3x legs and 3x dip and calendar trades. 2015–26: **42.3%**; 2021–26: about 30%; worst drop about 24%; worst year about −15%.
- **Planning ranges** (batch 113, after the active reserve was counted properly): **B 12–20%/yr, C 15–23%/yr** in a normal decade. 20%+ is still roughly a coin flip without a continuing Bitcoin edge.
- Execution wording fixed (batch 121): in B and C a firing dip rule takes the whole reserve. The full weekly pipeline was dry-run, ready for the forward paper test from 2026-12-07.

**What batches 96–124 found:**
- **Changes:** C's 20% reserve (b114). It passed every pre-registered check, and a same-exposure test (b115) confirmed the gain comes from timing, not just from more stock. Also optional QLD/TQQQ for the calendar trades (b97), and the C planning range raised by 1 point (b113).
- **Robustness confirmed (no change):** RSI(2) threshold (b102), Monday rule (b104), rule A's 200-day filter (b111), 3-year off-switch (b112; it is insurance, not return), breaker window (b118), C's 2.5 cap (b123), oil threshold +25% (b124), BTC via IBIT on NYSE days (b106), both C trend legs at 3x (b110).
- **Rejected:** Nasdaq 3x-only or S&P 3x-only legs, rule B in 2x within C, wider turn-of-month window, big-up-day filter, core picks without SPY/QQQ overlap, presidential-cycle tilt, rule A time stop, joint leg switching, mid/small-cap leg, BTC idle cash in calendar trades, 3x reserve for B (fails B's risk limit), half-size Monday rule, calendar trades with oil-filter cash.
- The same pattern as before: the only real gains came from **using the dip reserve more fully with leverage** (a structural change, checked back to 1950), never from a new signal.

**The maximum-return mix** (batch 120: 40/35/25, 49.6%/yr 2015–26) is documented but not recommended. Its extra return is almost entirely Bitcoin's 2015–20 boom; if BTC had faded from 2021, it would have done worse than C.

**What matters most from here** is unchanged: the forward paper test, running the rules exactly (daily breaker check, market-on-close dip trades), low costs, and a tax-sheltered account.

## State of the research after 95 batches (2026-12-05)

**What the system is now (see PLAYBOOK.md):**
- **Version B** (recommended, no margin): 60% core (top-5 strategies + SPY/QQQ 200-day trend legs in 2x funds, oil filter, 20-day −25% breaker) / 25% BTC trend sleeve / 15% dip reserve. Whole account 2015–26: 34.5% (35.8% with the optional calendar trades); 2021–26: 25.2%.
- **Version C** (aggressive): B with 3x SPY/QQQ legs and 3x dip trades. 38.9% (41.0% with calendar trades); 2021–26: 28.5%.
- **Version A** (margin): 70% full core at 1.5x / 30% BTC.
- **Honest planning:** about 12–20%/yr for B and 14–22%/yr for C in a normal decade, about 10% in a bad one.

**What the last 20 batches (76–95) found:**
- Adopted: only the small optional calendar trades (turn-of-month and pre-holiday with the idle dip reserve), worth about 0 to +0.5 points a year going forward.
- Rejected (18 ideas): short bonds or gold for idle cash; pre-FOMC drift; overnight holding; BTC idle cash in stocks; a BTC dip rule; an unemployment filter; option-expiration week; a bigger dip reserve; a 200-day band; 150/250-day or month-end trend checks; "1x when below"; absolute momentum on the picks; slower re-picks; market breadth. Batch 94 also kept the BTC sleeve at 25%.
- **The recurring pattern:** many ideas look clearly better in US data since 2010 and then lose in 1950–2009 or in foreign markets (batches 64/67, 90, 91, 95). The batch 67 rule, which requires an independent era or market check before adopting anything, has caught every one of them.

**Where more return could still come from, honestly:**
- **More leverage** (C over B; 3x everywhere was rejected in batch 57) or **more bitcoin** (batch 94). Both are bets, not edges: they pay only if US stocks keep trending or bitcoin keeps booming, and they hurt if not.
- No tested timing signal (economic, sentiment, breadth, volatility, calendar beyond the two small ones, crypto patterns) has added return across eras and markets.
- The search is now well past the point of diminishing returns. Further batches mostly re-confirm what is known, and with each one the chance of a lucky false positive grows (batch 39).

**What matters most from here:**
1. **The forward paper test**, starting 2026-12-07. It is the only evidence that cannot be overfit.
2. **Running the rules exactly**: the daily breaker check, market-on-close dip trades, and the oil filter. Batch 47 showed that execution slips cost more than any idea since has added.
3. Keeping costs low (batch 88) and holding the no-margin versions in a tax-sheltered account.

## Live test: are analysts' bullish and bearish calls right? (started 2026-12-03)

The broker's analyst tool only returns *current* ratings, so there is no history to backtest. Instead, `data/analyst_snapshot_2026-12-03.csv` records Buy/Hold/Sell counts, mean price targets and prices for 75 large US stocks. The weekly task tracks forward returns:

- **Most loved:** the top 10 by % Buy (SPGI, MSFT, AVGO, MU, AMZN, META, AMD, NOW, AMAT, SNOW).
- **Least loved:** the bottom 10 (QCOM, CMCSA, PEP, PFE, XOM, NKE, ADBE, PYPL, MRNA, BRK.B).
- **Benchmark:** SPY.

At the snapshot, targets implied +23% on average and 89% of the stocks had targets above their price. That matches the long-documented optimism bias in analyst targets.
