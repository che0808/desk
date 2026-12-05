# Playbook: how to run the system (plain English)

*Written 2026-12-04 after 26 research batches. Every number below is from a backtest. Backtests are not guarantees. Nothing here is personal tax or investment advice. The scripts never place trades.*

Sources: `README.md` sections "batch 12" to "batch 121", "before 2000", "audit: is it real?", "oil-filter audit (batch 18)".

---

## 1. Pick one of two setups

| | **A. Margin version** | **B. No-margin SIMPLE (recommended for most)** |
|---|---|---|
| Who it fits | Taxable margin account, bigger account, strong stomach | Small accounts, IRA/Roth (margin not allowed there), beginners |
| Split | 70% core / 30% Bitcoin trend + daily dip add-on | 60% core / 25% Bitcoin trend / 15% dip reserve |
| Core | All 31 strategies (+ extra weight on the top-5 by 12-month return), 1.5x leverage, exposure cap 2.5x, 2x funds instead of 3x | Top-5 strategies by 12-month return (10% each) + SPY 200-day trend (25%) + QQQ 200-day trend (25%), in liquid 2x funds (SSO, QLD, …), never borrowing |
| Command (from `research/`) | `python3 scripts/signals.py` | `SIMPLE=1 NOMARGIN=1 python3 scripts/signals.py` |
| Positions | 15+ | about 8 + IBIT + dip trades |

*Top-5 ranking detail (batch 134): "12-month return" means the return over the last 252 trading days of each strategy **as you would hold it** (in 2x funds, or 3x for the SPY/QQQ streams in Version C), through the latest close. `signals.py` does this for you. It is how the backtest ranked; the old live rule picked differently about a third of the time.*

**Before either command, refresh the data** (from `research/`, about 10 minutes):
```
python3 scripts/update_prices.py
python3 scripts/lt_suite.py && python3 scripts/lib_build.py
python3 scripts/ultimate.py && python3 scripts/ult2.py
```

**Rules shared by both:**
- **Oil filter.** If monthly oil (known with a 2-month lag) is more than 25% above a year earlier, the whole core goes to cash at once. Re-entry happens tranche by tranche.
- **Circuit breaker.** If the core falls more than 25% within 20 trading days, the core goes to cash until its next rebalance.
  *Check it every trading day near the close and act the same day (batch 47): acting one day late cost about 13 points in the 2020 crash.*
- **Bitcoin trend sleeve.** Hold the sleeve's share in BTC in proportion to how many of BTC's 20-, 50- and 100-day averages the price is above (0, 1/3, 2/3 or all of it). The rest sits in T-bills.
- **Dip add-on.** A rule is traded only while its off-switch says ON.
  - **A.** SPY RSI(2) below 10 and SPY above its 200-day average: buy, then sell at the first close above the 5-day average. *Confirmed abroad (batch 70): positive in 10–11 of 14 foreign markets, but about half the US size.*
  - **B.** QQQ closes in the bottom 20% of its day's range: buy, sell at the next close. *Unconfirmed (batch 42): it failed on 14 international markets and may be a US-only or data-mined effect. It is optional; skipping it costs about 1–2 points/yr in the 2021–26 backtest.*
  - **C.** Monday and SPY is down: buy, sell at Tuesday's close. *Confirmed abroad (batch 71): positive in 13 of 14 foreign markets in 2010–26.*
  - Version A (margin): SSO/QLD at half size. **Versions B and C:** when a rule fires, the whole dip reserve goes in (B: 15% of the account in SSO/QLD; C: 20% in UPRO/TQQQ). Split it equally if two rules fire. This is how the backtests size it (clarified in batch 121).
- **Optional calendar trades for Version B too** (batch 87): when no dip trade is open, put the dip reserve in **SSO** for the turn-of-month days and for the last session before each NYSE holiday. Same rules as Version C's options, with SSO instead of UPRO. Whole account 2015–26: 35.8% / DD 19% vs 34.5% / 20%, better in 2015–20 (45.4% vs 44.3%) and 2021–26 (26.8% vs 25.2%). Before 2000 (batch 87, simulated 2x S&P), these days beat the same number of random days in 1950–2009 every time, but since 2010 only in about 3 of 4 random draws, and abroad the effects have faded since 2010 (batches 71, 79). Expect about 0 to +0.5 points a year. Skip them if you want the simplest routine. Also skip them if your all-in trading cost is above about 10 bp per side (batch 88: at 20 bp the gain is gone), and use the printed dates, because entering a day late lost the gain in 2021–26. `python3 scripts/dip_signals.py` prints the dates. *Alternative (batch 97):* the calendar trades can use QLD (B) or TQQQ (C) instead of SSO/UPRO. That is about +0.5 points a year in 2015–26 with about 1 point more drawdown: the same edge with more risk, not a better one.

Optional extras, both tested and neither recommended as the default:
- **Version C, aggressive** (`NOMARGIN=1 SIMPLE=1 BOOST=1`; re-tested with current rules in batch 48). Version B with the SPY/QQQ trend legs in **3x funds (UPRO/TQQQ)** and an exposure cap of 2.5. No margin is used.
  - Core 2002–26: **19.0%/yr, worst drop 33%** (B: 16.9% / 28%). Better in both halves and in all 5 eras since 1929 (proxy: 21.4% vs 19.1%/yr long-run).
  - Whole account with the C rules (batches 49, 67; 3x dip funds, 20-day breaker, no turn-of-month): 2015–26 **38.9% / DD 23%** (B: 34.5% / 20%); 2021–26 28.5% (B: 25.2%). If BTC had faded from 2021: 2021–26 21.8% / 28% (B: 19.2% / 20%). The worst calendar year is about −14% (B: −12%).
  - **Cost:** every drop is deeper: 1929–49 proxy 72% vs 65%, a worst year of about −14%, and roughly −48% of the core on a 1987-style crash day.
  - It is for someone who accepts about 35–45% core drops to get about +2 points/yr. Planning: about 15–23%/yr in a normal decade (raised 1 point in batch 113, once the active 3x dip reserve was counted instead of T-bills + 3%).
  - **Warning (batch 54):** 3x beat 2x in 11 of 14 foreign markets over their full history, but in only 3 of 14 in 2010–26, when those markets went sideways. C is a bet that US stocks keep trending. In a flat decade it would likely trail B.
  - *Version C's breaker: the same −25% within 20 trading days as B.* A 10-day window looked better in US data (batch 64), but on 14 foreign markets it beat the 20-day window in only 4–6 of 14 (batch 67). The US gain came from 3 events, so it is not adopted. It is optional, at your own risk.
  - **Version C splits the account 55% core / 25% BTC / 20% dip reserve** (batch 114; B stays 60/25/15). Since 1950 (simulated), the bigger 3x reserve raised C's 10-year median by about 0.3 point and its worst 10 years by about 1.2 points. Real 2015–26: 42.3% vs 41.0%, better in both halves; the worst calendar year is about −15% instead of −13%. `SIMPLE=1 NOMARGIN=1 BOOST=1 signals.py` prints the new split. A 25% reserve also passed, but it was not taken: more of its gain comes from calendar trades that have faded since 2010.
  - **Dip trades in Version C use UPRO/TQQQ (3x) instead of SSO/QLD, with the same dollar amount** (batch 49). Whole account 2015–26: 38.9% vs 36.5%, better in both halves, worst drop unchanged at 23%. The RSI(2) dip edge held in 1929–59 and 1990–2026 but was zero in 1960–89. In an era like that, 3x dip trades only add noise.
  - *Optional for C* (batch 52): when no dip trade is open, put the dip reserve in UPRO from the close before the last trading day of the month until the close of the 3rd trading day of the next month. +1.5 points/yr in 2015–26 with no deeper drop. But the turn-of-month effect has faded to nothing since 2014, so expect closer to +0.5.
  - *Optional for C, with the turn-of-month trade* (batch 77): also put the idle dip reserve in UPRO for the last trading day before each NYSE holiday (buy at the close two sessions before the holiday, sell at the next close). About 9 trades a year. Together with turn-of-month: 2015–26 41.0% / DD 24% (turn-of-month alone 40.4%). The pre-holiday effect held in every period since 1928 (S&P: +44, +30, +16, +9, +12 bp a day in 1928–49, 1950–74, 1975–99, 2000–13, 2014–26, against about 0–5 bp on other days), but abroad it faded to about zero after 2010 (batch 79: positive in 12 of 14 foreign markets in 1990–2009, only 7 of 14 since 2010). Treat it like turn-of-month: a small optional extra that may be fading. Expect about 0 to +0.5 points a year. `BOOST=1 scripts/dip_signals.py` prints the dates.
- A 2% band on the BTC sleeve: halves the BTC trades.
- **Do not leverage the BTC sleeve** (batch 50). 1.5–2x looks huge on BTC's own history, but it lost money or was wiped out on 6 of 8 other coins.
- About 10% in a managed-futures ETF, taken from the core (batches 37–38). DBMF matches the tests best; KMLM and CTA behave differently. It is insurance for a stock bear market without an oil spike: a 2022-type year would hurt about 4–5 points less, and drawdowns are 1–4 points smaller. It costs about 1.5–2.5 points/yr of return.

## 2. The routine

| When | What |
|---|---|
| **Every trading day, about 3:40–3:50pm ET** | Run `python3 scripts/dip_signals.py`. If a rule fires and its off-switch is ON, send a **market-on-close** order (SSO or QLD) before 3:50pm. Also check the BTC trend score and adjust **IBIT** near the close. Check the daily-rule streams the signals list flags (SPY/QQQ 200-day trend). |
| **Once a week** | Refresh the data and run your setup's command. Rebalance **one quarter of the core** (4 tranches, one per week, rotating). |
| **Once a month** | Check the sleeves. Re-set them to 60/25/15 (Version C: 55/25/20, batch 114; Version A: 70/30) **only if one is more than 5 points off** (e.g. BTC above 30% or below 20%); that happens about twice a year (batch 30). |
| **Sunday** | The scheduled weekly report (already set up) sends signals for both versions and the paper-test result. |

Expect roughly 25–45 orders a month (README batch 19).

## 3. Execution rules (README batches 19–26)

1. **Dip trades only at the close (market-on-close).** Buying at the next morning's open loses more than half the edge.
2. **Bitcoin only through a tight spot ETF: IBIT or FBTC** (about 0.02–0.04% spread), near the US close.
   - Never use an app's crypto trading with a spread markup. At about 1% per trade the BTC edge disappears.
   - Avoid GBTC (1.5% fee).
3. **Use only liquid 2x funds:** SSO, QLD, UGL, UWM, URE, ROM, UYG, DIG, RXL, UCC.
   - Thin ones (UBT, UST, EFO, EET, UXI, UGE, UPW, UYM) are replaced by the 1x fund.
   - Use limit orders on anything that isn't SSO/QLD/IBIT.
4. **Fractional shares** are needed below about $25k (the smallest positions are about 0.2% of the account).
5. Being a day late on the core or BTC barely matters. Missing some dip trades barely matters. **High costs do matter:** at 5x the modelled costs, about 10 points/yr disappear.
6. **Taxes:** nearly all gains are short-term. In a taxable account roughly a quarter to a third of the gains go to tax. Version B in an IRA/Roth keeps all of it, but check that your broker allows leveraged and crypto ETFs there.

## 4. Honest expectations

**Backtest, before tax:**

| | 2015–20 | 2021–26 | Worst drop |
|---|---|---|---|
| A. Margin 70/30 + dip | 58.5% | 33.9% | ~23% |
| B. No-margin SIMPLE | 44.3% | 25.2% | ~20% |
| C. Aggressive no-margin (batch 67) | 50.0% | 28.5% | ~23% |
| *If BTC had faded from 2021 (safeguard on):* A / B / C | | 26.4% / 19.2% / 21.8% | ~26% / ~20% / ~28% |

*(Refreshed in batch 33 with the 12-month top-5 cores, the BTC safeguard and the 5-point sleeve band.)*

**Why you should NOT expect those numbers** (README batches 14, 16, 17, 22):
- 2015–20 was Bitcoin's one-time boom. The BTC sleeve made 181%/yr in 2015–17 and only about 23% in 2024–26, and it keeps fading.
  - The same trend rule on 8 other large coins (batch 43) worked mainly by dodging the 2018 and 2022 crypto crashes.
  - In about 2022–26 it beat holding in only half of them.
  - On gold, silver, oil and copper it did not work at all.
- The US stock market made about 13%/yr since 2009, against about 10% over the long run. Borrowing was nearly free until 2022.
- SIMPLE's edge over the full core was a 2014–26 effect (big US tech). Before 2014 the diversified version was as good or better.
- The dip rules only work since about 1990.
- **Outside the US, the same 200-day trend rule on 2x funds lost to a same-risk buy & hold in all 14 markets tested in 2010–26**, and in most of them in 1980–99. It won clearly only in 2000–09, a decade of long bear markets (batch 40).
  - Trend is mainly crash insurance, not a reliable source of extra return.
  - Picking the top-5 strategies also stopped working internationally after 2009.

**Planning numbers:**
- **A normal decade: about 12–20%/yr** (lowered in batch 39). **Plan near the low end** (batch 40).
  - The low end is roughly what an S&P 500 fund at the same risk would earn.
  - The extra on top depends on the edges continuing. They are supported by pre-2000 and random-timing tests, but after this much searching they are *not* statistically proven (README batch 39).
- **A bad decade with no BTC edge: about 10%/yr** (still above the S&P in past bad decades).
- **Odds of 20%+/yr** (batch 53, every window since 1929):
  - Core alone: about half of all 5- and 10-year stretches for B, about 60% for C.
  - Whole account: about half if the BTC sleeve earns T-bills + 20%/yr; about 1 in 5 if it earns nothing extra.
  - 20%/yr is a coin flip, not a floor.
  - Refreshed in batch 113 with the dip reserve simulated as it now runs (3x dip rules + calendar trades, windows from 1950). Version C's whole account, if the BTC sleeve earns nothing extra: 10-year median about 20%, 20%+ in about half of all 10-year stretches, but only 28% of those starting in 1990 or later. Version B: about 1 in 5.
  - Year by year (batch 129, from 1950, BTC sleeve earning nothing extra, before execution costs): Version C lost money over about 1 twelve-month stretch in 8. Its worst 12 months were −24% and its worst calendar years −20% (1973, 2002). About 1 three-year stretch in 50 lost money, and no 5-year stretch did. Version B: about 1 in 9 losing years, worst 12 months −17%. Expect several losing years in a lifetime of investing.
- **Starting from expensive markets** (batch 152): US stocks are in their most expensive fifth by Shiller CAPE (35 in the latest data, Sep 2024; above about 27 counts as "priciest" since 1950). In past 10-year stretches that began this expensive, the S&P made about 6%/yr and the system (BTC part earning nothing extra, before costs) about **12%/yr for C and 9–10%/yr for B**, ahead of the S&P every time but far below its usual 20%/17%. These come from only one or two expensive periods (1997–2001, 2017–21), so they are a warning, not a forecast. **If the next decade looks like those, expect about 10–14% (C) and 8–11% (B) before tax.**
- **Taxes** (batch 145): in a taxable account at about 29% the long-history return drops from about 20.5% to 14.8% (C) and 16.8% to 12.1% (B). Use a Roth/IRA.
- If BTC stops working, move its share into the core:
  - Version B: about 13–16%/yr.
  - Version A's core alone: about 17–18%/yr, reaching 20%+ in about 4 of 10 five-year stretches.
- **Execution:** expect 2–4 points/yr less than the backtest.
- **After tax** in a taxable account (32% bracket): Version B about 15–17%/yr in a 2021–26-like period.

**Your first year can be bad even if nothing is broken** (batch 31, every start month since 2002/2014):
- About 1 start month in 6 has a losing first year. The worst first year was about −20% (B) or −26% (A).
- No 3- or 5-year stretch lost meaningful money. Judge it over 3+ years.

**Worst cases to be ready for:**
- Core drawdowns of about 30%.
- A worst calendar year of about −14% to −17% for the core.
- A 1987-style one-day crash (−20%) at a time of high exposure would cost:
  - **Version B: about 28% of the account** (47% of the core).
  - **Version A: about 36% of the account** (52% of the core).

  The oil filter and breaker cannot react within one day.
- **Higher real-world costs** (batch 47):
  - Doubled trading costs plus trades a day late cost about 0.6 points/yr for Version B and 1.7 for Version A.
  - Version A is sensitive to the margin rate. The backtest assumes T-bills + 3%. At T-bills + 6%, Version A loses about 3 points/yr (19.0% → 15.9% in 2002–26). Check your broker's margin rate before choosing A.
- **Borrow cost for Version A** (batch 69): the margin core makes 2002–26:
  - 17.2%/yr at T-bills + 6%;
  - 19.0% at + 3% (assumed);
  - 19.9% at + 1.5%;
  - 20.5% at + 0.5%.
  A broker with a low-cost margin tier is worth about +1 point/yr over a typical retail rate. Box-spread financing is cheaper still, but not for beginners.
- **A bear market without an oil spike** (batch 35):
  - 2022 looks flat in the backtest only because the oil filter had the core in cash. Without it, the cores would have lost about **30–38% in 2022** (about 29–34% of the whole account, with BTC also falling that year; batch 130 corrected the earlier 20–25% estimate).
  - **Version C rechecked (batch 130):** with the oil filter off, C's core loses 38% in 2022 and 20% in 2008 (its worst drop rises from 26–33% to 44%). The whole C account (55/25/20) would have lost about **34% in 2022** (29% even if BTC had been flat), with a worst drop of about 40% instead of 24%. Plan for a 35–40% drop in C the next time stocks fall without an oil spike first.
  - Version B, same test: whole account about **−29% in 2022** (instead of −11.5%), worst drop about 35% instead of 19%.
  - A stock bear market with rising rates but no oil spike is the main weakness left. No tested fix helped (batches 35–36). The only real lever is less leverage: no-margin Version B, or Version A with an exposure cap of 2.0.
- The oil filter is "insurance": most of its 23 spells since 1950 cost a little, and a few (1974, 1987, 2008) saved a lot.
  - On 14 international markets (batch 41) it helped in 11 overall and beat random timing.
  - But in the 1990s it cost every market a lot, because it missed the 1991 and 1999 rallies. Expect it to lag for long stretches. **Right now (Dec 2026) it is ON**, so the core is in cash.

**What would make it fail:**
- The trend and momentum effects stop working.
- BTC's trend edge fades to zero.
- The dip rules fade (the off-switch should catch this).
- A crash in a single day.
- A stock bear market without an oil spike (a 2022-type year, but with calm oil).
- Execution costs much higher than modelled.

## 5. Kill switches and when to stop

Built in:
- Oil filter (core to cash).
- Circuit breaker (−25% in 20 days).
- Dip off-switch (3-year trailing edge must be positive).
- The BTC trend itself (it is out when below its averages).
- BTC safeguard (batch 28): if the BTC sleeve's trailing 3 years are worse than T-bills, its 25% moves into the core.

**Stop or scale down if:**
1. The **forward paper test** (starts 2026-12-07, in `data/paper_log.csv`, computed by `scripts/paper_log.py` since batch 132) trails SPY by **more than 15 points over 12 months**.
2. The core's drawdown exceeds **40%**. That is beyond anything in the backtest, so something is broken.
3. The **BTC sleeve's** trailing 3-year return falls below T-bills. Move its share into the core. *(Automatic since batches 28/30: both versions' signals print a "BTC safeguard" line; when it says OFF, run 85/0/15 (B), 80/0/20 (C) or 100/0 (A).)*
4. You find yourself skipping the routine or overriding the rules. Then a simple 2x-S&P-with-200-day-trend or plain index fund is the better choice.

Start with paper trading, or small real money, for at least a few months before scaling up.

## 6. Evidence scorecard (batches 18–44)

Each ingredient, judged on data it was tuned on, on US history before 2000, and on markets or assets it never saw.

| Ingredient | In-sample (US, 2002–26) | US before 2000 | Other markets / assets | Verdict |
|---|---|---|---|---|
| 2x index fund + 200-day trend | Strong | Beat the market 1927–99 | 14 countries: about a tie overall; lost in all 14 in 2010–26; won in 2000–09 (b40) | **Crash insurance only.** Expect same-risk-index returns with smaller drops in long bear markets |
| Top-5 strategies by 12-month return | +1–2 pts/yr vs 3-month (b31–32) | Proxy: adds 1–5 pts/yr over trend legs or equal weight in every era 1929–2013 (b45) | International pool: worked 1991–2008, not 2009–26 (b40) | **Supported in US history; unconfirmed recently abroad**. Kept (b45) |
| Oil filter | Big help (2008, 2022) | Beat 99% of random timings since 1950; cost the core in 1977–99 | 14 countries: helped 11, beat random timing; cost every market in the 1990s (b41) | **Supported, but lumpy:** can lag for a decade |
| Circuit breaker (−25% in 20 days) | Small help | — | — | Supported as damage control only (tighter versions fail, b36) |
| BTC trend sleeve | Huge 2015–20, about 23%/yr 2024–26 | n/a (BTC exists since 2010) | 8 other coins: beat holding in 7, but only 4 of 8 in about 2022–26; fails on commodities (b43) | **Crypto crash-avoider, fading** |
| BTC safeguard | Never fired on real data | n/a | — | Supported as a cheap safety rule (b28) |
| Dip rule A (RSI(2)) | Positive | Did not work before about 1990 | Weakly positive since 2000 in most countries, not significant (b42) | **Weakly supported** |
| Dip rule B (QQQ near day's low) | Positive (mined) | Negative before 2000 | Failed in most countries, every period (b42) | **Unconfirmed, optional** |
| Dip rule C (Monday-down) | Positive | Did not work before about 1990 | Small, mostly positive since 2000 (b42) | **Weakly supported** |

**Bottom line:**
- The parts with the most independent support are about **avoiding big losses**: the oil filter, the trend rules in long bear markets, and BTC trend in crypto crashes. They are not about adding return.
- **Plan near the low end of 12–20%/yr** (section 4). Judge the system over 3+ years, and against an S&P fund held at the same risk.

**"Evidence-only" Version B** (no dip rule B; b44):
- 2015–26: 32.2% vs 34.5%; 2021–26: 24.0% vs 25.2%; worst drop 21% vs 20%.
- It costs about 2.3 points/yr over 2015–26, more than the 1.5-point bar set in advance. So it is **not the default**: skipping rule B is a free choice, not a recommendation.
