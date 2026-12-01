# Research behind the app

Two years of Binance 1-minute data (Nov 2024 – Oct 2026) for BTC, ETH, SOL, XRP, plus 90 days of Polymarket trades.
Every pattern is found on year 1 and checked on year 2.

- `fetch1m.py` downloads the data (not committed: ~100 files).
- `atlas.py` (part 1): volatility by hour/weekday, autocorrelation, spikes. Output: `atlas_part1.txt` (cut short; the main results are in).
- `atlas2.py` (part 2): lead-lag, drift by hour/day, round numbers, funding times, volatility forecast. Output: `atlas_part2.txt`.
- `atlas3.py` (part 3): does the new forecast give more accurate odds? Calibration on year 2. Output: `atlas_part3.txt`.
- `atlas4.py` / `atlas5.py`: new odds vs Polymarket's own price; strict trading test (one trade per window, 20 s delay, real fills, fees). Outputs: `atlas_part4.txt`, `atlas_part5.txt`.

Headline: direction is unpredictable minute to minute; size of moves is very predictable; the market price is the best single forecast; betting against it lost money in the strict test.
