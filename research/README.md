# Research behind the app

Two years of Binance 1-minute data (Nov 2024 – Oct 2026) for BTC, ETH, SOL, XRP, plus 90 days of Polymarket trades.
Every pattern is found on year 1 and checked on year 2.

- `fetch1m.py` downloads the data (not committed: ~100 files).
- `atlas.py` (part 1): volatility by hour/weekday, autocorrelation, spikes. Output: `atlas_part1.txt` (cut short; the main results are in).
- `atlas2.py` (part 2): lead-lag, drift by hour/day, round numbers, funding times, volatility forecast. Output: `atlas_part2.txt`.
- `atlas3.py` (part 3): does the new forecast give more accurate odds? Calibration on year 2. Output: `atlas_part3.txt`.
- `atlas4.py` / `atlas5.py`: new odds vs Polymarket's own price; strict trading test (one trade per window, 20 s delay, real fills, fees). Outputs: `atlas_part4.txt`, `atlas_part5.txt`.

Headline: direction is unpredictable minute to minute; size of moves is very predictable; the market price is the best single forecast; betting against it lost money in the strict test.

## Round 2 (new information sources)
- `whale.py` → `whale_out.txt`: Polymarket trade flow / whales vs outcomes. Nothing beyond price; following whales lost 1–3.5¢.
- `ptb.py`, `lag.py`, `lag2.py`: Polymarket's official price = average of the last 60 s (within 2 bp 97% of the time), ~9 bp under Binance (USD vs USDT).
- `lastmin.py` → `lastmin_out.txt`: last-minute bets using the 60 s average rule lost 4–10¢, even with a 2 s delay.
- `fetchfut.py`, `futures.py`, `futcheck.py`, `futures_fixed.py` → `futures_fixed_out.txt`: Binance futures metrics. Binance's files changed timestamping in Aug 2025 (look-ahead); after fixing, all futures signals together are right 52% on 15 min.
- `revert.py` → `revert_out.txt`: 15–60 min reversal after big moves is real in raw data (54–55%) but already priced on Polymarket.
- `kxpm.py`: Kalshi vs Polymarket on the same 15-min BTC windows: same winner 98.7%; buying opposite sides when the pair cost < 98¢ made +3.6¢ a pair, losing 1.1% of the time; positive every month. Uses polymarket.com prices; Polymarket US unverified.
