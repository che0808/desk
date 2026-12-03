import zipfile, glob, pandas as pd, numpy as np
rows = []
for f in sorted(glob.glob("ext/bn/*.zip")):
    sym = f.split("/")[-1].split("-")[0]
    z = zipfile.ZipFile(f); d = pd.read_csv(z.open(z.namelist()[0]), header=None, usecols=[0, 1, 4])
    if not str(d.iloc[0, 0]).isdigit(): d = d.iloc[1:].astype(float)
    t = d[0].astype("int64"); t = np.where(t > 1e14, t // 1000, t)
    rows.append(pd.DataFrame({"sym": sym, "t": pd.to_datetime(t, unit="ms"), "o": d[1].values, "c": d[4].values}))
H = pd.concat(rows); C = H.pivot_table(index="t", columns="sym", values="c").sort_index()
R = C.pct_change(fill_method=None).clip(-0.5, 0.5)
print(f"hourly bars {C.index[0]} .. {C.index[-1]}, {len(C):,} hours")
SPL = "2022-01-01"; COST = 0.001
def tt(x): x = x.dropna(); return x.mean() / x.std() * np.sqrt(len(x))
print("\n1) HOUR-OF-DAY (UTC): avg BTC+ETH return per hour, train 2017-21 vs test 2022-26 (bps, t)")
P = R[["BTCUSDT", "ETHUSDT"]].mean(axis=1); hr = P.index.hour
for h in range(24):
    a, b = P[(hr == h) & (P.index < SPL)], P[(hr == h) & (P.index >= SPL)]
    flag = " <== same sign, both |t|>2" if np.sign(a.mean()) == np.sign(b.mean()) and abs(tt(a)) > 2 and abs(tt(b)) > 2 else ""
    print(f"   {h:02d}:00  train {a.mean()*1e4:+5.1f} (t={tt(a):+.1f})  test {b.mean()*1e4:+5.1f} (t={tt(b):+.1f}){flag}")
print("\n2) DAY OF WEEK (daily BTC+ETH returns)")
D = (1 + P).resample("D").prod() - 1
for dw, n in enumerate(["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]):
    a, b = D[(D.index.dayofweek == dw) & (D.index < SPL)], D[(D.index.dayofweek == dw) & (D.index >= SPL)]
    print(f"   {n}: train {a.mean()*1e4:+6.1f}bps (t={tt(a):+.1f})  test {b.mean()*1e4:+6.1f}bps (t={tt(b):+.1f})")
print("\n3) SHORT-TERM MOMENTUM / REVERSAL at hourly-to-daily horizons (trade the sign of last N hours over the next N hours, BTC; after 0.1% cost)")
b = C["BTCUSDT"]
for N in [1, 4, 12, 24, 72, 168]:
    past = b / b.shift(N) - 1; fut = b.shift(-N) / b - 1
    x = (np.sign(past) * fut).iloc[::N] - COST
    a1, b1 = x[x.index < SPL], x[x.index >= SPL]
    print(f"   N={N:>3}h  follow-trend: train {a1.mean()*1e4:+6.1f}bps t={tt(a1):+.1f}   test {b1.mean()*1e4:+6.1f}bps t={tt(b1):+.1f}")
print("\n4) CROSS-COIN MOMENTUM (weekly: hold the coin with the best last-4-week return among those listed)")
W = C.resample("W").last(); WR = W.pct_change(fill_method=None); s = (W / W.shift(4) - 1).shift(1)
pick = s.dropna(how="all").idxmax(axis=1).reindex(W.index); out = pd.Series([WR.loc[t, p] if isinstance(p, str) else np.nan for t, p in pick.items()], index=W.index) - 0.002
ew = WR.mean(axis=1)
for nm, x in [("best-coin momentum", out), ("equal-weight all 5", ew), ("BTC only", WR["BTCUSDT"])]:
    a1, b1 = x[x.index < SPL].dropna(), x[x.index >= SPL].dropna()
    g = lambda y: (1 + y).prod() ** (52 / len(y)) - 1
    print(f"   {nm:<22} train CAGR {g(a1):7.1%}   test CAGR {g(b1):7.1%}")
