"""Mass strategy search: every 1-, 2- and 3-condition combination of ~110 daily conditions,
x 5 holding horizons x long/short  ->  ~2.2 million strategies.

All conditions are known at day t's close. Entry at t close (market-on-close).
Horizons: ON  = overnight (t close -> t+1 open)
          ID  = next day intraday (t+1 open -> t+1 close)
          D1  = 1 day, D5 = 5 days, D20 = 20 days (close -> close)
Costs: 0.10% round trip for D1/D5/D20, 0.04% for ON/ID (two cheap legs on liquid names).
Search on TRAIN (2008-2018). Judge on TEST (2019-2026), which the search never sees.
Luck control: the identical search on TRAIN with forward returns circularly shifted in time
(destroys any real relationship, keeps everything else) -> distribution of best t-stats from luck.
Pooled across 25 symbols (sum over symbol-days). t-stats for multi-day horizons are divided by
sqrt(horizon) to correct for overlapping trades.
"""
import numpy as np, pandas as pd, itertools, time, sys

BASE = "./"
df = pd.read_csv(BASE + "data/day.csv", parse_dates=["t"]); df["t"] = df.t.dt.tz_localize(None)
P = {k: df.pivot(index="t", columns="symbol", values=k) for k in "ohlcv"}
SYMS = list(P["c"].columns)
SPLIT = pd.Timestamp("2019-01-01")
HOR = ["ON", "ID", "D1", "D5", "D20"]
HLEN = {"ON": 1, "ID": 1, "D1": 1, "D5": 5, "D20": 20}
COST = {"ON": 0.0004, "ID": 0.0004, "D1": 0.001, "D5": 0.001, "D20": 0.001}

def rsi(c, n):
    d = c.diff(); au = d.clip(lower=0).ewm(alpha=1/n, adjust=False).mean(); ad = (-d.clip(upper=0)).ewm(alpha=1/n, adjust=False).mean()
    return 100 - 100 / (1 + au / ad)

spy = P["c"]["SPY"]
spy_r = spy.pct_change()
spy_vol = spy_r.rolling(20).std()
MKT = {
    "SPY>200MA": spy > spy.rolling(200).mean(),
    "SPY<200MA": spy < spy.rolling(200).mean(),
    "SPY RSI2<10": rsi(spy, 2) < 10,
    "SPY RSI2>90": rsi(spy, 2) > 90,
    "SPY vol high": spy_vol > spy_vol.rolling(252).median(),
    "SPY vol low": spy_vol <= spy_vol.rolling(252).median(),
    "SPY down >1%": spy_r < -0.01,
    "SPY up >1%": spy_r > 0.01,
}

def conditions(s):
    o, h, l, c, v = (P[k][s] for k in "ohlcv")
    r = c.pct_change(); sd = r.rolling(20).std()
    z1 = r / sd; r5 = c / c.shift(5) - 1; z5 = r5 / (sd * np.sqrt(5)); r20 = c / c.shift(20) - 1; z20 = r20 / (sd * np.sqrt(20))
    gap = o / c.shift(1) - 1; intr = c / o - 1
    rng = (h - l) / c; arng = rng.rolling(20).mean()
    ibs = (c - l) / (h - l).replace(0, np.nan)
    vol20 = sd; vol60 = r.rolling(60).std()
    up = (r > 0).astype(int); dn = (r < 0).astype(int)
    upstreak = up.groupby((up == 0).cumsum()).cumsum(); dnstreak = dn.groupby((dn == 0).cumsum()).cumsum()
    idx = c.index.to_series()
    m = idx.dt.to_period("M")
    rank_end = idx.groupby(m).rank(ascending=False); rank_start = idx.groupby(m).rank()
    C = {}
    for lo, hi, nm in [(-99, -2, "<-2"), (-2, -1, "-2..-1"), (-1, -0.25, "-1..-.25"), (-0.25, 0.25, "flat"), (0.25, 1, ".25..1"), (1, 2, "1..2"), (2, 99, ">2")]:
        C[f"1d move z {nm}"] = (z1 > lo) & (z1 <= hi)
    for lo, hi, nm in [(-99, -1.5, "<-1.5"), (-1.5, -0.5, "-1.5..-.5"), (-0.5, 0.5, "flat"), (0.5, 1.5, ".5..1.5"), (1.5, 99, ">1.5")]:
        C[f"5d move z {nm}"] = (z5 > lo) & (z5 <= hi)
        C[f"20d move z {nm}"] = (z20 > lo) & (z20 <= hi)
    r2 = rsi(c, 2); r14 = rsi(c, 14)
    for t in [5, 10, 20]: C[f"RSI2<{t}"] = r2 < t
    for t in [80, 90, 95]: C[f"RSI2>{t}"] = r2 > t
    C["RSI14<30"] = r14 < 30; C["RSI14>70"] = r14 > 70
    for n in [10, 20, 50, 100, 200]:
        ma = c.rolling(n).mean(); C[f">{n}MA"] = c > ma; C[f"<{n}MA"] = c < ma
    for n in [50, 200]:
        ma = c.rolling(n).mean(); C[f"{n}MA rising"] = ma > ma.shift(10); C[f"{n}MA falling"] = ma < ma.shift(10)
    ma200 = c.rolling(200).mean()
    C[">10% above 200MA"] = c > ma200 * 1.1; C[">10% below 200MA"] = c < ma200 * 0.9
    for n in [5, 20, 60, 252]:
        C[f"{n}d high"] = c >= c.rolling(n).max(); C[f"{n}d low"] = c <= c.rolling(n).min()
    C["3+ up days"] = upstreak >= 3; C["3+ down days"] = dnstreak >= 3; C["5+ down days"] = dnstreak >= 5
    C["vol>1y median"] = vol20 > vol20.rolling(252).median(); C["vol<1y median"] = vol20 <= vol20.rolling(252).median()
    C["vol rising"] = vol20 > vol60; C["vol falling"] = vol20 < vol60
    C["IBS<0.2"] = ibs < 0.2; C["IBS>0.8"] = ibs > 0.8
    C["gap up>0.5%"] = gap > 0.005; C["gap down>0.5%"] = gap < -0.005
    C["gap up>1.5%"] = gap > 0.015; C["gap down>1.5%"] = gap < -0.015
    C["intraday up strong"] = intr > sd; C["intraday down strong"] = intr < -sd
    C["gap up, closed red"] = (gap > 0.003) & (intr < 0); C["gap down, closed green"] = (gap < -0.003) & (intr > 0)
    C["wide range day"] = rng > 2 * arng; C["NR7"] = rng <= rng.rolling(7).min()
    C["volume>2x"] = v > 2 * v.rolling(20).mean(); C["volume<0.5x"] = v < 0.5 * v.rolling(20).mean()
    C["inside day"] = (h < h.shift(1)) & (l > l.shift(1)); C["outside day"] = (h > h.shift(1)) & (l < l.shift(1))
    for i, d in enumerate(["Mon", "Tue", "Wed", "Thu", "Fri"]): C[d] = idx.dt.dayofweek == i
    C["last 2 days of month"] = rank_end <= 2; C["first 3 days of month"] = rank_start <= 3
    C["mid-month (day 9-18)"] = (idx.dt.day >= 9) & (idx.dt.day <= 18)
    for mo, nm in [(1, "Jan"), (9, "Sep"), (10, "Oct"), (11, "Nov"), (12, "Dec")]: C[nm] = idx.dt.month == mo
    rs = r20 - (spy / spy.shift(20) - 1)
    C["outperf SPY 20d"] = rs > 0; C["underperf SPY 20d"] = rs < 0
    for k, x in MKT.items(): C[k] = x
    fwd = {"ON": o.shift(-1) / c - 1, "ID": c.shift(-1) / o.shift(-1) - 1, "D1": c.shift(-1) / c - 1,
           "D5": c.shift(-5) / c - 1, "D20": c.shift(-20) / c - 1}
    valid = c.notna() & ma200.notna() & vol20.rolling(252).median().notna() & fwd["D20"].notna()
    return pd.DataFrame({k: v.reindex(c.index).fillna(False).astype(bool) for k, v in C.items()})[valid], pd.DataFrame(fwd)[valid]

t0 = time.time()
Cs, Fs, Ds, Ss = [], [], [], []
for s in SYMS:
    cd, fw = conditions(s)
    Cs.append(cd); Fs.append(fw); Ds.append(cd.index.values); Ss += [s] * len(cd)
COND = pd.concat(Cs); FWD = pd.concat(Fs); DATES = np.concatenate(Ds)
names = list(COND.columns); K = len(names)
A = COND.values.astype(np.float32)
R = FWD.values.astype(np.float32)
R = np.clip(R, -0.5, 0.5)  # guard against any residual bad prints
print(f"{len(A):,} symbol-days, {K} conditions, built in {time.time() - t0:.0f}s")
ncombo = K + K * (K - 1) // 2 + K * (K - 1) * (K - 2) // 6
print(f"Combinations: {ncombo:,} x {len(HOR)} horizons x 2 directions = {ncombo * len(HOR) * 2:,} strategies\n")

def stats_cube(mask_rows, Rm):
    """Return count[a,b,c], sum[h,a,b,c], sumsq[h,a,b,c] for all triples (a<=b<=c, with duplicates = lower order)."""
    X = A[mask_rows]; Y = Rm[mask_rows]
    n = X.shape[0]
    Ystack = np.concatenate([np.ones((n, 1), np.float32), Y, Y * Y], axis=1)  # 1 + 10 + 10 = 21
    out = np.zeros((K, K, K, Ystack.shape[1]), np.float32)
    for c in range(K):
        sel = X[:, c] > 0
        Xc = X[sel]; Yc = Ystack[sel]
        W = (Xc[:, :, None] * Yc[:, None, :]).reshape(len(Xc), -1)  # n_c x (K*11)
        out[c] = (Xc.T @ W).reshape(K, K, -1)
    return out  # out[c,a,b,k]: rows where a & b & c

def evaluate(cube, nmin):
    cnt = cube[..., 0]
    s = np.moveaxis(cube[..., 1:11], -1, 0); ss = np.moveaxis(cube[..., 11:21], -1, 0)
    with np.errstate(invalid="ignore", divide="ignore"):
        mean = s / cnt; var = ss / cnt - mean ** 2; sd = np.sqrt(np.maximum(var, 1e-12))
    res = {}
    for hi, h in enumerate(HOR):
        for d in (1, -1):
            j = hi if d == 1 else hi + 5   # long: excess-return columns, short: raw columns
            net = d * mean[j] - COST[h]
            t = net / sd[j] * np.sqrt(cnt) / np.sqrt(HLEN[h])
            t[cnt < nmin] = np.nan
            res[(h, d)] = (net, t)
    return cnt, res

# unique combo index set (c<=a<=b covers singles a=b=c, pairs, triples)
ii, jj, kk = np.meshgrid(np.arange(K), np.arange(K), np.arange(K), indexing="ij")
uniq = (ii <= jj) & (jj <= kk)

train = DATES < np.datetime64(SPLIT); test = ~train
RAW = R.copy()
BASE_TR = R[train].mean(0); BASE_TE = R[test].mean(0)
print("Buy & hold avg return per horizon (bps)  train:", dict(zip(HOR, (BASE_TR*1e4).round(1))), " test:", dict(zip(HOR, (BASE_TE*1e4).round(1))))
RX = R.copy(); RX[train] -= BASE_TR; RX[test] -= BASE_TE
t0 = time.time()
RR = np.concatenate([RX, RAW], 1)
cube_tr = stats_cube(train, RR); print(f"train search done in {time.time() - t0:.0f}s")
cube_te = stats_cube(test, RR); print(f"test evaluation done in {time.time() - t0:.0f}s")
# luck control: shift forward returns in time by ~3 years within the train window (same shift for all)
SS = np.array(Ss)
tr_idx = np.where(train)[0]
ud = np.unique(DATES[train]); shift_map = {d: ud[(i + 750) % len(ud)] for i, d in enumerate(ud)}
lut = {(d, s): i for i, d, s in zip(tr_idx, DATES[train], SS[train])}
src = np.array([lut.get((shift_map[d], s), -1) for d, s in zip(DATES[train], SS[train])])
Rnull = np.zeros_like(RR); ok = np.zeros(len(R), bool)
Rnull[tr_idx[src >= 0]] = RR[src[src >= 0]]; ok[tr_idx[src >= 0]] = True
cube_null = stats_cube(ok, Rnull)
print(f"luck-control search done in {time.time() - t0:.0f}s\n")

NMIN_TR, NMIN_TE = 300, 100
cnt_tr, res_tr = evaluate(cube_tr, NMIN_TR)
cnt_te, res_te = evaluate(cube_te, NMIN_TE)
cnt_nu, res_nu = evaluate(cube_null, NMIN_TR)

rows = []
for (h, d) in res_tr:
    net_tr, t_tr = res_tr[(h, d)]; net_te, t_te = res_te[(h, d)]; t_nu = res_nu[(h, d)][1]
    m = uniq & np.isfinite(t_tr)
    rows.append(dict(h=h, d=d, n=int(m.sum()), best_real=np.nanmax(t_tr[m]), best_null=np.nanmax(t_nu[uniq & np.isfinite(t_nu)]),
                     real_gt4=int((t_tr[m] > 4).sum()), null_gt4=int((t_nu[uniq & np.isfinite(t_nu)] > 4).sum())))
summary = pd.DataFrame(rows)
total = summary.n.sum()
print(f"Strategies with enough trades to judge (>= {NMIN_TR} train trades): {total:,}")
print("\nHow good does 'best' look by pure luck?  (t-stat: 2 = weak, 3 = decent, 5+ = strong)")
print(f"{'Horizon':<8}{'Dir':<6}{'tested':>9}{'best REAL t':>13}{'best LUCK t':>13}{'#REAL t>4':>11}{'#LUCK t>4':>11}")
for _, r in summary.iterrows():
    print(f"{r.h:<8}{'long' if r.d == 1 else 'short':<6}{r.n:>9,}{r.best_real:>13.1f}{r.best_null:>13.1f}{r.real_gt4:>11,}{r.null_gt4:>11,}")

# persistence: top strategies on TRAIN -> how do they do on TEST?
allc = []
for (h, d) in res_tr:
    net_tr, t_tr = res_tr[(h, d)]; net_te, t_te = res_te[(h, d)]
    m = uniq & np.isfinite(t_tr) & (cnt_te >= NMIN_TE)
    for a, b, c in zip(*np.where(m)):
        if t_tr[a, b, c] > 3:
            allc.append((h, d, a, b, c, t_tr[a, b, c], net_tr[a, b, c], cnt_tr[a, b, c], t_te[a, b, c], net_te[a, b, c], cnt_te[a, b, c]))
C = pd.DataFrame(allc, columns=["h", "d", "a", "b", "c", "t_tr", "net_tr", "n_tr", "t_te", "net_te", "n_te"])
null_cut = summary.best_null.max()
print(f"\nLuck bar (highest t-stat any scrambled strategy reached): {null_cut:.1f}")
for lo, hi in [(3, 4), (4, 5), (5, 6), (6, 99)]:
    x = C[(C.t_tr > lo) & (C.t_tr <= hi)]
    if len(x):
        print(f"  train t {lo}-{hi if hi < 99 else '+'}: {len(x):>7,} strategies -> profitable in TEST: {(x.net_te > 0).mean():.0%}, "
              f"TEST t>2: {(x.t_te > 2).mean():.0%}, median TEST return/trade {x.net_te.median() * 1e4:+.1f}bps")

surv = C[(C.t_tr > null_cut) & (C.t_te > 2)].copy()
def label(r):
    ks = sorted({r.a, r.b, r.c}); return " AND ".join(names[k] for k in ks)
surv["rule"] = surv.apply(label, axis=1)
surv = surv.drop_duplicates(["h", "d", "rule"]).sort_values("t_te", ascending=False)
print(f"\nSURVIVORS (beat the luck bar on TRAIN *and* t>2 on unseen TEST): {len(surv):,}")
pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 90)
show = surv.head(40).copy()
show["dir"] = show.d.map({1: "long", -1: "short"})
show["train bps/trade"] = (show.net_tr * 1e4).round(1); show["test bps/trade"] = (show.net_te * 1e4).round(1)
print(show[["h", "dir", "rule", "n_tr", "t_tr", "train bps/trade", "n_te", "t_te", "test bps/trade"]].round(1).to_string(index=False))
surv.to_csv(BASE + "survivors.csv", index=False)
C.to_csv(BASE + "train_top.csv", index=False)

# ---------------- honest re-check of every survivor and the top train candidates ----------------
# Collapse to ONE observation per date (average across symbols that triggered), so a market-wide day
# counts once. Report date-clustered t-stats, distinct dates, and how many test YEARS were positive.
print("\n\nHONEST RE-CHECK (one vote per date, long rules measured vs buy & hold):")
cand = C.sort_values("t_tr", ascending=False).drop_duplicates(["h", "d", "a", "b", "c"])
cand = pd.concat([surv[cand.columns], cand.head(3000)]).drop_duplicates(["h", "d", "a", "b", "c"])
hidx = {h: i for i, h in enumerate(HOR)}
DS = pd.Series(DATES)
def clustered(mask, h, d, rows):
    j = hidx[h]
    x = (RX[:, j] if d == 1 else RAW[:, j]) * d - COST[h]
    sel = mask & rows
    if sel.sum() == 0: return np.nan, 0, np.nan, None
    per_date = pd.Series(x[sel]).groupby(DS[sel].values).mean()
    per_date = per_date.iloc[::HLEN[h]] if HLEN[h] > 1 else per_date  # non-overlapping sample
    t = per_date.mean() / per_date.std() * np.sqrt(len(per_date)) if len(per_date) > 2 else np.nan
    return t, len(per_date), per_date.mean(), per_date
out = []
for _, r in cand.iterrows():
    mask = (A[:, r.a] > 0) & (A[:, r.b] > 0) & (A[:, r.c] > 0)
    t1, n1, m1, _ = clustered(mask, r.h, r.d, train)
    t2, n2, m2, pdte = clustered(mask, r.h, r.d, test)
    yrs = pdte.groupby(pd.to_datetime(pdte.index).year).mean() if pdte is not None else pd.Series(dtype=float)
    out.append(dict(h=r.h, dir="long" if r.d == 1 else "short", rule=" AND ".join(names[k] for k in sorted({r.a, r.b, r.c})),
                    train_dates=n1, train_t=t1, train_edge_bps=m1 * 1e4, test_dates=n2, test_t=t2, test_edge_bps=m2 * 1e4,
                    test_years_pos=f"{(yrs > 0).sum()}/{len(yrs)}"))
O = pd.DataFrame(out).drop_duplicates(["h", "dir", "rule"])
# the luck bar, recomputed the same honest way on the scrambled data, using the top-3000 null candidates
nul = []
for (h, d), (net, t) in res_nu.items():
    m = uniq & np.isfinite(t)
    top = np.argsort(np.where(m, t, -np.inf).ravel())[-300:]
    for flat in top:
        a, b, c = np.unravel_index(flat, t.shape)
        mask = (A[:, a] > 0) & (A[:, b] > 0) & (A[:, c] > 0)
        j = hidx[h]; x = (Rnull[:, j] if d == 1 else Rnull[:, j + 5]) * d - COST[h]
        sel = mask & ok
        pdn = pd.Series(x[sel]).groupby(DS[sel].values).mean()
        pdn = pdn.iloc[::HLEN[h]] if HLEN[h] > 1 else pdn
        if len(pdn) > 30: nul.append(pdn.mean() / pdn.std() * np.sqrt(len(pdn)))
bar = np.nanmax(nul)
print(f"Honest luck bar (best date-clustered t among scrambled top picks): {bar:.1f}")
final = O[(O.train_t > bar) & (O.test_t > 2) & (O.test_dates >= 30)].sort_values("test_t", ascending=False)
print(f"FINAL SURVIVORS: {len(final)} (beat luck bar on train, t>2 on unseen test, >=30 distinct test dates)\n")
print(final.round(1).head(40).to_string(index=False))
print("\nFor reference, best 15 by TRAIN honest t (whether or not they survived):")
print(O.sort_values("train_t", ascending=False).head(15).round(1).to_string(index=False))
O.to_csv(BASE + "honest_check.csv", index=False)
