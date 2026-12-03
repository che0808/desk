"""Regime study on 19 years of daily data.
Every regime label uses ONLY information available at the prior close (no look-ahead).
  Trend:  close > 200-day MA  -> UP, else DOWN
  Vol:    20-day realized vol > its own trailing 1-year median -> HIGH, else LOW
Part 1: what happens the NEXT day, per regime, after different setups (pooled across ETFs).
Part 2: regime-switching / volatility-targeting strategies on SPY & QQQ, train 2008-2018, test 2019-2026.
"""
import numpy as np, pandas as pd
BASE = "./data/"
df = pd.read_csv(BASE + "day.csv", parse_dates=["t"]); df["t"] = df.t.dt.tz_localize(None)
C = df.pivot(index="t", columns="symbol", values="c")
ETFS = ["SPY", "QQQ", "IWM", "DIA", "XLK", "XLF", "XLE", "XLV", "XLY", "XLP", "XLI", "XLU", "XLB"]
SPLIT = "2019-01-01"

def rsi(c, n=2):
    d = c.diff(); au = d.clip(lower=0).ewm(alpha=1/n, adjust=False).mean(); ad = (-d.clip(upper=0)).ewm(alpha=1/n, adjust=False).mean()
    return 100 - 100 / (1 + au / ad)

rows = []
for s in ETFS:
    c = C[s]; r = c.pct_change()
    vol = r.rolling(20).std() * np.sqrt(252)
    f = pd.DataFrame({
        "sym": s, "next": r.shift(-1),
        "next5": c.shift(-5) / c - 1,
        "trend": np.where(c > c.rolling(200).mean(), "UP", "DOWN"),
        "vol": np.where(vol > vol.rolling(252).median(), "HIGH", "LOW"),
        "rsi_lo": rsi(c) < 10, "rsi_hi": rsi(c) > 90,
        "high20": c >= c.rolling(20).max(), "low20": c <= c.rolling(20).min(),
        "bigdown": r < -1.5 * r.rolling(20).std(), "bigup": r > 1.5 * r.rolling(20).std(),
    })
    rows.append(f.iloc[252:-5])
F = pd.concat(rows)
F["regime"] = F.trend + "/" + F.vol

setups = {"Any day (just holding)": None, "Oversold (RSI2<10)": "rsi_lo", "Overbought (RSI2>90)": "rsi_hi",
          "Big down day": "bigdown", "Big up day": "bigup", "New 20-day high": "high20", "New 20-day low": "low20"}
regs = ["UP/LOW", "UP/HIGH", "DOWN/LOW", "DOWN/HIGH"]
print("PART 1: average NEXT-DAY return in basis points (1 bp = 0.01%), pooled over 13 ETFs")
print("        format: train(2008-18) | test(2019-26)    -> consistent sign in both = candidate edge\n")
print(f"{'Setup':<26}" + "".join(f"{r:>22}" for r in regs))
for name, col in setups.items():
    line = f"{name:<26}"
    for rg in regs:
        x = F[F.regime == rg]
        if col: x = x[x[col]]
        a = x[x.index < SPLIT].next.mean() * 1e4; b = x[x.index >= SPLIT].next.mean() * 1e4
        mark = " *" if np.sign(a) == np.sign(b) and abs(a) > 3 and abs(b) > 3 else "  "
        line += f"{a:>9.1f} |{b:>7.1f}{mark}{'':>2}"
    print(line)
print("\nShare of all days in each regime: " + ", ".join(f"{rg} {(F.regime == rg).mean():.0%}" for rg in regs))

# Annualized vol of next-day returns per regime (risk side)
print("Annualized volatility per regime: " + ", ".join(f"{rg} {F[F.regime == rg].next.std() * np.sqrt(252):.0%}" for rg in regs))

# ---------------------------------------------------------------------------------------
def metrics(r):
    r = r.dropna(); eq = (1 + r).cumprod(); y = len(r) / 252
    return eq.iloc[-1] ** (1 / y) - 1, (1 - eq / eq.cummax()).max(), r.mean() / r.std() * np.sqrt(252)

def backtest(sym, weight, cost=0.0005, fin=0.03):
    """weight: series set at close t, earns t+1. Leverage above 1 pays financing + 0.95% fee proxy."""
    r = C[sym].pct_change(); w = weight.clip(lower=0)
    lev_cost = (w - 1).clip(lower=0) * (fin + 0.0095) / 252
    return w.shift(1) * r - lev_cost.shift(1).fillna(0) - w.diff().abs().fillna(0) * cost

print("\n\nPART 2: strategies that adapt to the regime (train 2008-18 | test 2019-26)")
print(f"{'':<52}{'CAGR':>8}{'MaxDD':>8}{'Sharpe':>8}  |{'CAGR':>8}{'MaxDD':>8}{'Sharpe':>8}{'$10k->':>10}")
for sym in ["SPY", "QQQ"]:
    c = C[sym]; r = c.pct_change()
    vol = r.rolling(20).std() * np.sqrt(252)
    up = c > c.rolling(200).mean()
    hv = vol > vol.rolling(252).median()
    oversold = rsi(c) < 10
    strategies = {
        "Buy & hold": pd.Series(1.0, index=c.index),
        "Trend filter (200MA)": up.astype(float),
        "Vol target 15%, max 1x": (0.15 / vol).clip(upper=1.0),
        "Vol target 20%, max 2x": (0.20 / vol).clip(upper=2.0),
        "Vol target 20%, max 2x + trend filter": (0.20 / vol).clip(upper=2.0) * up,
        "Regime: 2x UP/LOW, 1x UP/HIGH, dip-buy DOWN, else cash":
            pd.Series(np.select([up & ~hv, up & hv, ~up & oversold], [2.0, 1.0, 1.0], 0.0), index=c.index),
        "Regime: 3x UP/LOW, 1x UP/HIGH, cash DOWN":
            pd.Series(np.select([up & ~hv, up & hv], [3.0, 1.0], 0.0), index=c.index),
    }
    for name, w in strategies.items():
        x = backtest(sym, w.fillna(0))
        a = metrics(x[:SPLIT]); b = metrics(x[SPLIT:])
        print(f"{sym + ' ' + name:<52}{a[0]:>8.1%}{a[1]:>8.1%}{a[2]:>8.2f}  |{b[0]:>8.1%}{b[1]:>8.1%}{b[2]:>8.2f}{10000 * (1 + x[SPLIT:]).prod():>10,.0f}")
    print()
