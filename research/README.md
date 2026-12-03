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
