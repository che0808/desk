# Desk

This repo is the owner's AI "brain": a coordinator plus specialist agents (school, investing, finance; betting and life planned). Start with `CLAUDE.md` and `brain/README.md`. Investing research is in `research/`.

## Up/Down Desk

Live odds, signals, trade plans, predictions and Kalshi arbitrage for Polymarket US crypto up/down markets.

- **App:** https://che0808.github.io/desk/ (code on the `gh-pages` branch)
- **Logger:** `logger/log.js`, run every 5 minutes by `.github/workflows/logger.yml`. It records every call and prediction the app makes and scores them against Polymarket US results and the BRTI index, 24/7.
- **Logged data:** the `data` branch (`summary.json`, `open.json`, `days/YYYY-MM-DD.json`). The app's Results tab reads it.

Public market data only. No API keys, no trading. Not financial advice.
