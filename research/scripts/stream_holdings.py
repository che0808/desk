"""What each core strategy stream holds right now, in 1x tickers (fraction of that stream's capital).

Mirrors the rules in lt_suite.py / lib_build.py / ultimate.py using the latest closes in data/long_close_fixed.csv.
Streams decided at month-end use the last completed month-end; daily streams use the latest close.
Used by signals.py NOMARGIN=1. Information only.
"""
import numpy as np, pandas as pd

# 2x funds that trade tightly enough (live spreads 2-15bp, 2026-12-04). Thin ones (UBT, UST, EFO, EET, UXI, UGE, UPW, UYM: 25-110bp)
# are NOT used for 1x streams: those streams stay in the 1x fund (batch 14: costs ~0.7%/yr of core return, saves the spread).
LIQ2X = {"SPY": "SSO", "QQQ": "QLD", "GLD": "UGL", "IWM": "UWM", "VNQ": "URE", "XLK": "ROM", "XLF": "UYG", "XLE": "DIG",
         "XLV": "RXL", "XLY": "UCC"}
ALL2X = {**LIQ2X, "TLT": "UBT", "IEF": "UST", "EFA": "EFO", "EEM": "EET", "XLI": "UXI", "XLP": "UGE", "XLU": "UPW", "XLB": "UYM"}
# 1x streams converted to 2x funds in the no-margin backtest (b14.py "liquid 2x only")
CONVERT = ["SPY buy&hold", "QQQ buy&hold", "SPY 1x + 200d trend", "QQQ 1x + 200d trend", "GLD + 10-month trend", "IWM + 10-month trend",
           "VNQ + 10-month trend", "XLK + 10-month trend", "GLD buy&hold", "SPY turn-of-month only", "SPY Nov-Apr only",
           "SPY RSI2 dip-buy (Connors)"]
# streams that already carry 2x/3x leverage: held through 2x funds (3x versions -> 2x fund at same capital, as in the backtest)
EMBEDDED = ["SPY3x + 10-month trend (monthly check)", "QQQ3x + 10-month trend (monthly check)", "HFEA 55/45 UPRO/TMF (sim, quarterly)",
            "SPY2x + 200d trend", "SPY3x + 200d trend", "QQQ2x + 200d trend", "QQQ3x + 200d trend", "Sector mom+filter 2x"]
DAILY = {"SPY 1x + 200d trend", "QQQ 1x + 200d trend", "SPY2x + 200d trend", "SPY3x + 200d trend", "QQQ2x + 200d trend",
         "QQQ3x + 200d trend", "SPY turn-of-month only", "SPY RSI2 dip-buy (Connors)", "QQQ vol-target 20% (max 2x)",
         "Bitcoin (GBTC) trend"}


def holdings(C, gbtc=None):
    """Return {stream: {ticker: fraction of stream capital}} in 1x tickers; 'QQQ2x' marks the vol-target's 2x part."""
    t = C.index[-1]
    nxt = pd.bdate_range(t, periods=2)[1]
    prev_months = C.index[C.index.to_period("M") < t.to_period("M")]
    tm = t if nxt.month != t.month else prev_months[-1]  # last completed month-end
    above = lambda s, n, at=t: C[s].loc[:at].iloc[-1] > C[s].loc[:at].iloc[-n:].mean()
    H = {}
    one = lambda s, on: {s: 1.0} if on else {}
    H["SPY buy&hold"] = {"SPY": 1.0}; H["QQQ buy&hold"] = {"QQQ": 1.0}
    H["60/40 SPY/IEF (monthly rebal)"] = {"SPY": 0.6, "IEF": 0.4}
    for b in ["SPY", "QQQ"]:
        on = above(b, 200)
        H[f"{b} 1x + 200d trend"] = one(b, on); H[f"{b}2x + 200d trend"] = one(b, on); H[f"{b}3x + 200d trend"] = one(b, on)
        H[f"{b}3x + 10-month trend (monthly check)"] = one(b, above(b, 210, tm))
    # GEM
    h = C.loc[:tm]; m = h.iloc[-1] / h.iloc[-253] - 1
    TB = 0.037  # approx trailing 12m T-bill
    H["Dual Momentum GEM (Antonacci)"] = ({"SPY" if m["SPY"] >= m["EFA"] else "EFA": 1.0} if m["SPY"] > TB else {"AGG": 1.0})
    # Faber GTAA5
    H["Faber GTAA5 (10-month trend)"] = {a: 0.2 for a in ["SPY", "EFA", "IEF", "VNQ", "DBC"] if above(a, 210, tm)}
    # sector momentum
    SECT = ["XLK", "XLF", "XLE", "XLV", "XLY", "XLP", "XLI", "XLU", "XLB"]
    hs = C.loc[:tm, SECT]; top = (hs.iloc[-1] / hs.iloc[-253] - 1).nlargest(3).index
    filt = C.loc[tm, "SPY"] > C["SPY"].loc[:tm].iloc[-200:].mean()
    H["Sector momentum top-3"] = {s: 1 / 3 for s in top}
    H["Sector momentum top-3 + SPY 200d filter"] = {s: 1 / 3 for s in top} if filt else {}
    H["Sector mom+filter 2x"] = dict(H["Sector momentum top-3 + SPY 200d filter"])
    H["HFEA 55/45 UPRO/TMF (sim, quarterly)"] = {"SPY": 0.55, "TLT": 0.45}
    vol = C["QQQ"].pct_change().iloc[-20:].std() * np.sqrt(252); L = min(2.0, 0.20 / vol)
    H["QQQ vol-target 20% (max 2x)"] = {k: v for k, v in {"QQQ": min(L, 1) - max(L - 1, 0), "QQQ2x": max(L - 1, 0)}.items() if v > 0.001}
    for s in ["TLT", "GLD", "EFA", "EEM", "IWM", "VNQ", "XLK"]:
        H[f"{s} + 10-month trend"] = one(s, above(s, 210, tm))
    H["TLT buy&hold"] = {"TLT": 1.0}; H["GLD buy&hold"] = {"GLD": 1.0}
    dom = (C.index.to_period("M") == t.to_period("M")).sum() - 1  # 0-based trading day of month of t
    H["SPY turn-of-month only"] = one("SPY", nxt.month != t.month or dom <= 2)  # held from the close of the last day through day 4
    H["SPY Nov-Apr only"] = one("SPY", t.month in (11, 12, 1, 2, 3, 4))
    d = C.SPY.diff(); au = d.clip(lower=0).ewm(alpha=.5, adjust=False).mean(); ad = (-d.clip(upper=0)).ewm(alpha=.5, adjust=False).mean()
    rsi = 100 - 100 / (1 + au / ad); up = C.SPY > C.SPY.rolling(200).mean(); cur = 0
    for r_, u in zip(rsi.values[-400:], up.values[-400:]):
        if cur == 0 and r_ < 10 and u: cur = 1
        elif cur == 1 and r_ > 70: cur = 0
    H["SPY RSI2 dip-buy (Connors)"] = one("SPY", cur == 1)
    if gbtc is not None:
        w = sum(float(gbtc.iloc[-1] > gbtc.iloc[-n:].mean()) for n in (20, 50, 100)) / 3
        H["Bitcoin (GBTC) trend"] = {"GBTC": w} if w > 0 else {}
    return H, t, tm


# BOOST (batch 15): SPY/QQQ 1x streams and the 3x streams held in 3x funds (UPRO, TQQQ, TMF), no-margin core cap 2.5
SPYQQQ = ["SPY buy&hold", "QQQ buy&hold", "SPY 1x + 200d trend", "QQQ 1x + 200d trend", "SPY turn-of-month only", "SPY Nov-Apr only",
          "SPY RSI2 dip-buy (Connors)"]
THREEX = ["SPY3x + 10-month trend (monthly check)", "QQQ3x + 10-month trend (monthly check)", "HFEA 55/45 UPRO/TMF (sim, quarterly)",
          "SPY3x + 200d trend", "QQQ3x + 200d trend"]
L3X = {"SPY": "UPRO", "QQQ": "TQQQ", "TLT": "TMF"}


def emb_nm(s, boost=False):
    """Leverage inside the funds a stream is held in (no-margin version), counted exactly as the backtest's cap does (batch 135):
    Version C (boost) holds only the liquid SPY/QQQ streams in 3x funds; the '3x' library streams stay in 2x funds as in every
    backtest (b48 BOOST core: D2o = 2/3 of the 3x stream + 1/3 cash). The QQQ vol-target stream counts 2 (its name has '2x')."""
    if boost and s in SPYQQQ: return 3
    if s in CONVERT or s in EMBEDDED: return 2
    return 2 if "vol-target" in s else 1


def to_tickers(H, stream_w, boost=False):
    """stream_w: {stream: fraction of account}. Returns {ticker: fraction of account} for the no-margin version."""
    out = {}
    add = lambda k, v: out.__setitem__(k, out.get(k, 0) + v)
    for s, ws in stream_w.items():
        for tk, f in H.get(s, {}).items():
            if tk == "QQQ2x": add("QLD", ws * f)
            elif boost and s in SPYQQQ: add(L3X.get(tk, LIQ2X.get(tk, tk)), ws * f)   # batch 135: not the 3x library streams (2x in the backtest)
            elif s in CONVERT or s in EMBEDDED: add(LIQ2X.get(tk, tk), ws * f)  # thin 2x funds -> 1x fund at the same capital
            else: add(tk, ws * f)
    return {k: v for k, v in sorted(out.items(), key=lambda x: -x[1]) if v > 0.0005}


def held_series(L, cs, nomargin=False, boost=False):
    """Batch 134: daily return series of each library stream AS HELD in the backtest, used to rank the top-5.
    3x streams are held in 2x funds (2/3 stream + 1/3 cash, crash_m_v7.py); in the no-margin versions the liquid 1x streams are held
    in 2x funds (3x for SPY/QQQ streams in Version C), as in b21_common.setup + lx (financing T-bill + 0.4%, fee 0.95%)."""
    emb = {c: (3 if ("3x" in c or "HFEA" in c) else 2 if "2x" in c else 1.5 if "vol-target" in c else 1) for c in L.columns}
    H = L.copy()
    for c in L.columns:
        if emb[c] == 3: H[c] = (2 / 3) * L[c] + (1 / 3) * cs
    if nomargin:
        thin = ["TLT", "EFA", "EEM", "Dual Momentum", "Faber", "60/40", "Sector momentum top-3"]
        for c in L.columns:
            if emb[c] == 1 and "Bitcoin" not in c and not any(k in c for k in thin):
                lv = 3 if (boost and c.startswith(("SPY", "QQQ"))) else 2
                H[c] = lv * L[c] - (lv - 1) * (cs + 0.004 / 252) - 0.0095 / 252
    return H


def top5_held(L, cs, nomargin=False, boost=False, end=None, lb=252):
    """Top-5 streams by return over the `lb` trading days before `end` (exclusive; default: through the latest close), ranked on held_series."""
    H = held_series(L, cs, nomargin, boost)
    H = H[H.index < end] if end is not None else H
    win = H.iloc[-lb:]
    live = [c for c in win.columns if win[c].notna().all()]
    return ((1 + win[live]).prod() - 1).nlargest(5)


def core_lvt(L, cs, boost=False, vt=0.30, end=None, legs=("SPY 1x + 200d trend", "QQQ 1x + 200d trend")):
    """Batch 135: vol-target leverage exactly as the backtest sim computes it for the SIMPLE cores (B/C): the annualised std of the last
    12 monthly returns of the core's own unlevered mix (top-5 at 10% + the two trend legs at 25%, as held, re-picked each month-end),
    Lvt = min(2, vt / std). Returns (Lvt, std). `end` (exclusive) defaults to after the latest close."""
    H = held_series(L, cs, True, boost)
    H = H[H.index < end] if end is not None else H
    me = H.index.to_series().groupby(H.index.to_period("M")).max()
    ref = (pd.Timestamp(end) if end is not None else pd.Timestamp.today()).to_period("M")
    me = me[me.index < ref]                                    # completed months only
    me = list(me.iloc[-13:])
    rets = []
    for a, b in zip(me[:-1], me[1:]):
        top = top5_held(L, cs, True, boost, end=a)
        w = pd.Series(0.0, index=H.columns); w[top.index] += 0.1
        for g in legs: w[g] += 0.25
        seg = H[(H.index > a) & (H.index <= b)]
        r = (1 + seg).prod() - 1
        rets.append(float((w * r.fillna(0)).sum() + (1 - w.sum()) * ((1 + cs[(cs.index > a) & (cs.index <= b)]).prod() - 1)))
    if len(rets) < 4: return 1.0, float("nan")
    s = float(np.std(rets) * np.sqrt(12))          # ddof=0, as numpy .std() in the backtest sim
    return (min(2.0, vt / s) if s > 0 else 1.0), s
