"""Intraday strategy battery on 5-minute bars, 2026-02-23 .. 2026-12-02.
Symbols: SPY QQQ IWM NVDA TSLA AMD META. All trades flat by the close.
Costs: 2 bps per side (4 bps round trip) - optimistic for TSLA/AMD in fast markets.
TRAIN = Feb 23 - Jul 31 (choose params), TEST = Aug 1 - Dec 2 (judge).
Each trade's return is in % of capital; portfolio = equal weight across symbols each day.
"""
import numpy as np, pandas as pd, itertools

BASE = "./data/"
SYMS = ["SPY", "QQQ", "IWM", "NVDA", "TSLA", "AMD", "META"]
COST = 0.0002 * 2
SPLIT = "2026-08-01"

d = pd.read_csv(BASE + "5minute.csv", parse_dates=["t"])
d = d[d.symbol.isin(SYMS)].copy()
d["t"] = d["t"].dt.tz_convert("America/New_York")
d["date"] = d["t"].dt.strftime("%Y-%m-%d")
d["hm"] = d["t"].dt.strftime("%H:%M")
d["tp"] = (d.h + d.l + d.c) / 3

days = {}
for (s, dt), g in d.groupby(["symbol", "date"]):
    g = g.sort_values("t")
    if len(g) < 70 or g.hm.iloc[0] != "09:30":  # skip half days / broken days
        continue
    days[(s, dt)] = g
dates = sorted({k[1] for k in days})
prev_close = {}
for s in SYMS:
    ds = [dt for dt in dates if (s, dt) in days]
    for a, b in zip(ds, ds[1:]):
        prev_close[(s, b)] = days[(s, a)].c.iloc[-1]

def bar_at(g, hm):
    x = g[g.hm == hm]
    return x.iloc[0] if len(x) else None

# ---------------- strategies: f(g, pc, **kw) -> trade return or None ----------------
def orb(g, pc, mins=15, stop="range", tgt=None, gapfilter=False):
    n = mins // 5
    o, h, l, c = g.o.values, g.h.values, g.l.values, g.c.values
    orh, orl = h[:n].max(), l[:n].min()
    gap = (o[0] / pc - 1) if pc else 0
    for i in range(n, len(g) - 1):
        side = 1 if c[i] > orh else -1 if c[i] < orl else 0
        if not side:
            continue
        if gapfilter and np.sign(gap) != side:
            return None
        e = c[i]; st = (orl if side == 1 else orh) if stop == "range" else (orh + orl) / 2
        risk = abs(e - st)
        tp = e + side * tgt * risk if tgt else None
        for j in range(i + 1, len(g)):
            if (side == 1 and l[j] <= st) or (side == -1 and h[j] >= st):
                return side * (st / e - 1)
            if tp and ((side == 1 and h[j] >= tp) or (side == -1 and l[j] <= tp)):
                return side * (tp / e - 1)
        return side * (c[-1] / e - 1)
    return None

def intraday_momentum(g, pc, sig_end="10:00", thr=0.0):
    """Return from prev close to sig_end predicts the last 30 min (15:30 -> 16:00)."""
    if not pc:
        return None
    b = bar_at(g, {"10:00": "09:55", "15:30": "15:25"}[sig_end])
    e = bar_at(g, "15:25")
    if b is None or e is None:
        return None
    r = b.c / pc - 1
    if abs(r) < thr:
        return None
    return np.sign(r) * (g.c.iloc[-1] / e.c - 1)

def gap_trade(g, pc, thr=0.005, mode="fade"):
    """fade: trade against the gap from the open, exit at gap fill (prev close) or close.
       go: trade with the gap from the open to the close."""
    if not pc:
        return None
    o = g.o.iloc[0]; gap = o / pc - 1
    if abs(gap) < thr:
        return None
    if mode == "go":
        return np.sign(gap) * (g.c.iloc[-1] / o - 1)
    side = -np.sign(gap)
    for _, b in g.iterrows():
        if (side == 1 and b.h >= pc) or (side == -1 and b.l <= pc):
            return side * (pc / o - 1)
    return side * (g.c.iloc[-1] / o - 1)

def vwap_trend(g, pc, at="10:30", mode="trend"):
    """At time `at`, go with (trend) or against (revert) price vs session VWAP; exit at close."""
    vw = (g.tp * g.v).cumsum() / g.v.cumsum()
    idx = g.index[g.hm == {"10:30": "10:25", "12:00": "11:55"}[at]]
    if not len(idx):
        return None
    i = g.index.get_loc(idx[0])
    px, v = g.c.iloc[i], vw.iloc[i]
    side = np.sign(px - v) * (1 if mode == "trend" else -1)
    return side * (g.c.iloc[-1] / px - 1)

def first_hour(g, pc, thr=0.01, mode="revert"):
    """If open->10:30 move exceeds thr, fade it (revert) or follow it (trend) to the close."""
    b = bar_at(g, "10:25")
    if b is None:
        return None
    r = b.c / g.o.iloc[0] - 1
    if abs(r) < thr:
        return None
    side = -np.sign(r) if mode == "revert" else np.sign(r)
    return side * (g.c.iloc[-1] / b.c - 1)

STRATS = {
    "Opening range breakout": (orb, {"mins": [5, 15, 30], "stop": ["range", "mid"], "tgt": [1, 2, None]}),
    "ORB, only in gap direction": (orb, {"mins": [5, 15, 30], "stop": ["range", "mid"], "tgt": [2, None], "gapfilter": [True]}),
    "Intraday momentum (last 30 min)": (intraday_momentum, {"sig_end": ["10:00", "15:30"], "thr": [0, 0.003, 0.006]}),
    "Gap fade to prior close": (gap_trade, {"thr": [0.003, 0.005, 0.01, 0.02], "mode": ["fade"]}),
    "Gap and go (open->close)": (gap_trade, {"thr": [0.003, 0.005, 0.01, 0.02], "mode": ["go"]}),
    "VWAP trend/revert to close": (vwap_trend, {"at": ["10:30", "12:00"], "mode": ["trend", "revert"]}),
    "First-hour move, fade/follow": (first_hour, {"thr": [0.005, 0.01, 0.02], "mode": ["revert", "trend"]}),
}

def run(fn, kw):
    trades = []
    for (s, dt), g in days.items():
        r = fn(g, prev_close.get((s, dt)), **kw)
        if r is not None and np.isfinite(r):
            trades.append((dt, s, r - COST))
    return pd.DataFrame(trades, columns=["date", "sym", "r"])

def summ(t):
    if len(t) < 10:
        return dict(n=len(t), win=np.nan, avg=np.nan, sh=np.nan, tot=np.nan)
    # daily portfolio: capital split across 7 symbols; idle symbols earn 0
    daily = t.groupby("date").r.sum() / len(SYMS)
    alld = pd.Series(0.0, index=[x for x in dates if x >= t.date.min() and x <= t.date.max()])
    alld.update(daily)
    sh = alld.mean() / alld.std() * np.sqrt(252) if alld.std() > 0 else 0
    return dict(n=len(t), win=(t.r > 0).mean(), avg=t.r.mean() * 1e4, sh=sh, tot=(1 + alld).prod() - 1)

print(f"Data: {dates[0]} .. {dates[-1]} ({len(dates)} days), {len(days)} symbol-days. Train < {SPLIT} <= Test\n")
print(f"{'Strategy':<34}{'best params (train)':<36}{'TRAIN avg/trade':>16}{'TRAIN Sharpe':>13}"
      f"{'TEST n':>8}{'TEST win':>9}{'TEST avg/trade':>15}{'TEST Sharpe':>12}{'TEST return':>12}")
out = []
for name, (fn, grid) in STRATS.items():
    best = None
    for combo in itertools.product(*grid.values()):
        kw = dict(zip(grid, combo))
        t = run(fn, kw)
        tr = summ(t[t.date < SPLIT])
        if best is None or (tr["sh"] > best[0]["sh"]):
            best = (tr, kw, t)
    tr, kw, t = best
    te = summ(t[t.date >= SPLIT])
    kws = ", ".join(f"{k}={v}" for k, v in kw.items() if k not in ("gapfilter",))
    print(f"{name:<34}{kws:<36}{tr['avg']:>13.1f}bps{tr['sh']:>13.2f}{te['n']:>8}{te['win']:>9.0%}"
          f"{te['avg']:>12.1f}bps{te['sh']:>12.2f}{te['tot']:>12.1%}")
    out.append((name, kw, t))

# per-symbol test breakdown for strategies whose TEST Sharpe > 0.5
print("\nPer-symbol TEST avg bps/trade for each strategy (best train params):")
print(f"{'':<34}" + "".join(f"{s:>8}" for s in SYMS))
for name, kw, t in out:
    te = t[t.date >= SPLIT]
    print(f"{name:<34}" + "".join(f"{te[te.sym == s].r.mean() * 1e4:>8.1f}" for s in SYMS))

# reference: buy & hold equal weight over test window (close to close)
ref = []
for s in SYMS:
    ds = [dt for dt in dates if (s, dt) in days and dt >= SPLIT]
    ref.append(days[(s, ds[-1])].c.iloc[-1] / prev_close[(s, ds[0])] - 1)
print(f"\nReference: buy & hold equal-weight over TEST window: {np.mean(ref):+.1%}")
