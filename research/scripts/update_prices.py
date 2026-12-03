"""Append the latest daily closes from Yahoo Finance to data/long_close_fixed.csv and data/gbtc.csv.

Run from research/: python3 scripts/update_prices.py
Closes are split-adjusted, not dividend-adjusted; dividends are added by lt_engine.py.
If a new split shows up, the stored history is rescaled so the series stays continuous.
"""
import json, time, urllib.request
import pandas as pd

UA = {"User-Agent": "Mozilla/5.0"}


def yahoo(sym, start):
    ysym = sym.replace(".", "-")
    p1 = int((start - pd.Timedelta(days=45)).timestamp())
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ysym}?period1={p1}&period2={int(time.time())}&interval=1d"
    for i in range(4):
        try:
            d = json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30))["chart"]["result"][0]
            break
        except Exception as e:
            if i == 3:
                raise
            time.sleep(2 ** i)
    idx = pd.to_datetime(d["timestamp"], unit="s").normalize()
    s = pd.Series(d["indicators"]["quote"][0]["close"], index=idx, dtype=float).dropna()
    return s[~s.index.duplicated(keep="last")]


def update(path):
    C = pd.read_csv(path, index_col=0, parse_dates=True)
    last = C.index[-1]
    new = {}
    for sym in C.columns:
        try:
            s = yahoo(sym, last)
        except Exception as e:
            print(f"  {sym}: download failed ({e}); left as is")
            continue
        old = C[sym].dropna()
        ov = s.index.intersection(old.index[-20:])
        if len(ov):
            ratio = (old[ov] / s[ov]).median()
            if abs(ratio - 1) > 0.02:  # a split happened: rescale stored history to the new basis
                print(f"  {sym}: split/adjustment detected (x{1/ratio:.3f}); rescaling history")
                C[sym] = C[sym] / ratio
        new[sym] = s[s.index > last]
    N = pd.DataFrame(new)
    if len(N):
        C = pd.concat([C, N]).sort_index()
        C = C[~C.index.duplicated(keep="last")]
    C.to_csv(path)
    print(f"{path}: now through {C.index[-1].date()} (+{len(N)} days)")


if __name__ == "__main__":
    update("data/long_close_fixed.csv")
    update("data/gbtc.csv")
