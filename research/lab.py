"""Signal lab: thousands of indicators, millions of combinations, strict out-of-sample test.
Target: BTC direction over the next 15 and 60 minutes, decided at every 15-minute mark (Nov 2024 - Oct 2026).
Year 1 (to 2025-11-01) = discovery, year 2 = test. Features use only data available at the decision time."""
import numpy as np, pandas as pd, glob, csv, math, time, json, datetime as dt
T0 = time.time(); CUT = int(dt.datetime(2025, 11, 1, tzinfo=dt.timezone.utc).timestamp())
def p(*x): print(f"[{time.time()-T0:6.0f}s]", *x, flush=True)
COINS = ["BTCUSDT", "ETHUSDT", "SOLUSDT", "XRPUSDT"]
def load(sym):
    a = np.concatenate([np.load(f) for f in sorted(glob.glob(f"raw/{sym}-1m-*.npy"))]); a = a[np.argsort(a[:, 0])]
    df = pd.DataFrame(a[:, 1:], index=a[:, 0].astype(np.int64), columns=["o", "h", "l", "c", "v", "tb"])
    df = df[~df.index.duplicated()]
    idx = np.arange(df.index.min(), df.index.max() + 60, 60); df = df.reindex(idx)
    df["c"] = df["c"].ffill(); df[["o", "h", "l"]] = df[["o", "h", "l"]].T.fillna(df["c"]).T if False else df[["o", "h", "l"]].apply(lambda s: s.fillna(df["c"]))
    df[["v", "tb"]] = df[["v", "tb"]].fillna(0); return df
D = {s: load(s) for s in COINS}
common = D["BTCUSDT"].index
for s in COINS: common = common.intersection(D[s].index)
for s in COINS: D[s] = D[s].loc[common]
t = common.values; N = len(t)
dec = np.nonzero((t % 900 == 0))[0]; dec = dec[(dec > 3000) & (dec < N - 61)]       # decision minute index (minute starting at t)
p(f"{N:,} minutes, {len(dec):,} decision points")
LS = [1, 2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 25, 30, 40, 45, 60, 75, 90, 120, 150, 180, 240, 300, 360, 480, 600, 720, 960, 1440, 2880]
SUB = [2, 5, 10, 15, 30, 60, 120, 240, 480, 960, 1440, 2880]
FEATS = {}; at = dec - 1                         # features read the bar that just closed

def add(name, arr):
    v = np.asarray(arr, dtype=np.float64)[at]
    if np.isfinite(v).mean() < 0.9 or np.nanstd(v) == 0: return
    FEATS[name] = v.astype(np.float32)

def coin_feats(sym, tag):
    df = D[sym]; c, h, l, o, v, tb = (df[k] for k in ("c", "h", "l", "o", "v", "tb"))
    lc = np.log(c); r = lc.diff()
    vol = r.rolling(1440, min_periods=600).std()
    for L in LS:
        add(f"{tag}ret{L}", (lc - lc.shift(L)) / (vol * math.sqrt(L)))
        if L >= 2:
            g = r.clip(lower=0).ewm(span=L, adjust=False).mean(); dn = (-r).clip(lower=0).ewm(span=L, adjust=False).mean()
            add(f"{tag}rsi{L}", 100 - 100 / (1 + g / (dn + 1e-12)))
            sma = c.rolling(L).mean(); sd = c.rolling(L).std(); ema = c.ewm(span=L, adjust=False).mean()
            add(f"{tag}sma{L}", (c / sma - 1) / (vol + 1e-12)); add(f"{tag}ema{L}", (c / ema - 1) / (vol + 1e-12)); add(f"{tag}bb{L}", (c - sma) / (sd + 1e-12))
            hh = h.rolling(L).max(); ll = l.rolling(L).min()
            add(f"{tag}stoch{L}", (c - ll) / (hh - ll + 1e-12)); add(f"{tag}brkup{L}", (c >= hh).astype(float)); add(f"{tag}brkdn{L}", (c <= ll).astype(float))
            tp = (h + l + c) / 3; add(f"{tag}cci{L}", (tp - tp.rolling(L).mean()) / (0.015 * tp.rolling(L).std() + 1e-12))
            add(f"{tag}atr{L}", ((h - l) / c).rolling(L).mean() / (vol + 1e-12))
            add(f"{tag}volz{L}", (v.rolling(L).mean() - v.rolling(1440, min_periods=600).mean()) / (v.rolling(1440, min_periods=600).std() + 1e-12))
            add(f"{tag}taker{L}", tb.rolling(L).sum() / (v.rolling(L).sum() + 1e-12) - 0.5)
            add(f"{tag}accel{L}", (lc - lc.shift(L)) - (lc.shift(L) - lc.shift(2 * L)))
        if L in (30, 60, 240, 1440):
            add(f"{tag}skew{L}", r.rolling(L).skew()); add(f"{tag}kurt{L}", r.rolling(L).kurt()); add(f"{tag}ac{L}", r.rolling(L).corr(r.shift(1)))
    for i, a_ in enumerate(SUB):
        for b_ in SUB[i + 1:]:
            add(f"{tag}smax{a_}_{b_}", c.rolling(a_).mean() / c.rolling(b_).mean() - 1)
            add(f"{tag}emax{a_}_{b_}", c.ewm(span=a_, adjust=False).mean() / c.ewm(span=b_, adjust=False).mean() - 1)
            add(f"{tag}vr{a_}_{b_}", r.rolling(a_).std() / (r.rolling(b_).std() + 1e-12))
            add(f"{tag}vlr{a_}_{b_}", v.rolling(a_).mean() / (v.rolling(b_).mean() + 1e-12))
            add(f"{tag}tkr{a_}_{b_}", tb.rolling(a_).sum() / (v.rolling(a_).sum() + 1e-12) - tb.rolling(b_).sum() / (v.rolling(b_).sum() + 1e-12))
    for f_ in (6, 12, 24, 48):
        for s_ in (26, 52, 104, 208):
            if s_ <= f_: continue
            mac = c.ewm(span=f_, adjust=False).mean() - c.ewm(span=s_, adjust=False).mean()
            for g_ in (9, 18):
                sig = mac.ewm(span=g_, adjust=False).mean(); add(f"{tag}macd{f_}_{s_}_{g_}", (mac - sig) / c / (vol + 1e-12))
            add(f"{tag}macdl{f_}_{s_}", mac / c / (vol + 1e-12))
    body = (c - o) / (h - l + 1e-12); up_w = (h - np.maximum(c, o)) / (h - l + 1e-12); lo_w = (np.minimum(c, o) - l) / (h - l + 1e-12)
    for k in range(5):
        add(f"{tag}body{k}", body.shift(k)); add(f"{tag}uw{k}", up_w.shift(k)); add(f"{tag}lw{k}", lo_w.shift(k))
    sgn = np.sign(r).fillna(0); grp = (sgn != sgn.shift()).cumsum(); add(f"{tag}streak", sgn * sgn.groupby(grp).cumcount().add(1))
    for unit in (100, 500, 1000) if tag == "B" else ():
        add(f"{tag}round{unit}", (c % unit) / unit)

for s, tag in zip(COINS, "BESX"):
    coin_feats(s, tag); p(f"{s} done -> {len(FEATS):,} indicators")
# relative strength vs BTC
for tag in "ESX":
    for L in (5, 15, 60, 240, 1440):
        if f"{tag}ret{L}" in FEATS: FEATS[f"{tag}rel{L}"] = FEATS[f"{tag}ret{L}"] - FEATS[f"Bret{L}"]
# time
from zoneinfo import ZoneInfo
ET = ZoneInfo("America/New_York"); lt = [dt.datetime.fromtimestamp(int(x), ET) for x in t[dec]]
hr = np.array([d.hour for d in lt]); wd = np.array([d.weekday() for d in lt]); mi = np.array([d.minute for d in lt])
FEATS["hsin"] = np.sin(2 * np.pi * hr / 24).astype(np.float32); FEATS["hcos"] = np.cos(2 * np.pi * hr / 24).astype(np.float32)
for k in range(7): FEATS[f"wd{k}"] = (wd == k).astype(np.float32)
for k in (0, 15, 30, 45): FEATS[f"min{k}"] = (mi == k).astype(np.float32)
FEATS["usopen"] = ((wd < 5) & (hr >= 9) & (hr < 16)).astype(np.float32)
# futures (BTC, ETH): readings usable only 10 minutes after their stamp
for sym, tag in (("BTCUSDT", "FB"), ("ETHUSDT", "FE")):
    rows = []
    for f in sorted(glob.glob(f"fut/{sym}-metrics-*.csv")):
        for r_ in csv.reader(open(f)):
            if not r_ or not r_[0][:1].isdigit(): continue
            try: rows.append([int(dt.datetime.fromisoformat(r_[0]).replace(tzinfo=dt.timezone.utc).timestamp()) + 600] + [float(x) if x else np.nan for x in r_[2:8]])
            except Exception: pass
    m = np.array(rows); m = m[np.argsort(m[:, 0])]
    ix = np.searchsorted(m[:, 0], t[dec], "right") - 1; ok = ix >= 12
    oi, ta, tp_, ls_, tk = m[:, 1], m[:, 3], m[:, 4], m[:, 5], m[:, 6]
    def g(a, k=0): out = np.full(len(dec), np.nan); out[ok] = a[ix[ok] - k]; return out
    for k in (1, 3, 6, 12, 48):
        add_ = lambda n, v_: FEATS.__setitem__(n, v_.astype(np.float32)) if np.isfinite(v_).mean() > 0.9 else None
        add_(f"{tag}oi{k}", np.log(g(oi) / g(oi, k))); add_(f"{tag}ls{k}", np.log(g(ls_) / g(ls_, k))); add_(f"{tag}tk{k}", np.log(g(tk) / g(tk, k)))
    for n_, a_ in (("lsr", ls_), ("toplsa", ta), ("toplsp", tp_), ("tkr", tk)): FEATS[f"{tag}{n_}"] = np.log(g(a_)).astype(np.float32)
names = list(FEATS); X = np.column_stack([FEATS[k] for k in names]).astype(np.float32); del FEATS
p(f"TOTAL INDICATORS: {X.shape[1]:,}")
cB = D["BTCUSDT"]["c"].values
Y = {"15m": (cB[dec + 14] > cB[dec - 1]), "60m": (cB[dec + 59] > cB[dec - 1])}
y1 = t[dec] < CUT; y2 = ~y1
p(f"year 1: {y1.sum():,} points, year 2: {y2.sum():,} points; up-rate 15m {Y['15m'].mean():.3f}")

# ---------- masks: every indicator x 6 thresholds (cut points set on year 1 only) ----------
masks, mnames = [], []
for jx, nm in enumerate(names):
    col = X[:, jx]; v1 = col[y1 & np.isfinite(col)]
    if len(v1) < 1000: continue
    uniq = np.unique(v1)
    if len(uniq) <= 3:            # binary flags
        for val in uniq: masks.append(col == val); mnames.append(f"{nm}={val:g}")
        continue
    for q in (0.05, 0.10, 0.20):
        lo, hi = np.quantile(v1, q), np.quantile(v1, 1 - q)
        masks.append(col <= lo); mnames.append(f"{nm}<=p{int(q*100)}"); masks.append(col >= hi); mnames.append(f"{nm}>=p{int(100-q*100)}")
M = np.array(masks); del masks
p(f"single-indicator conditions: {len(M):,}")
def bits(rowsel): return np.packbits(M[:, rowsel], axis=1, bitorder="little")
def pack64(b): pad = (-b.shape[1]) % 8; b = np.ascontiguousarray(np.pad(b, ((0, 0), (0, pad)))); return b.view(np.uint64)
B1, B2 = pack64(bits(y1)), pack64(bits(y2))
U = {k: (pack64(np.packbits(v[y1][None, :], axis=1, bitorder="little"))[0], pack64(np.packbits(v[y2][None, :], axis=1, bitorder="little"))[0]) for k, v in Y.items()}
pc = lambda a: np.bitwise_count(a).sum(axis=-1).astype(np.int64)
RES = {}
for H, (u1, u2) in U.items():
    tested = 0; strong = []
    def evaluate(combo_idx, label):
        global tested
        for s0 in range(0, len(combo_idx), 20000):
            cb = combo_idx[s0:s0 + 20000]; m1 = B1[cb[:, 0]].copy(); m2 = B2[cb[:, 0]].copy()
            for k in range(1, cb.shape[1]): m1 &= B1[cb[:, k]]; m2 &= B2[cb[:, k]]
            n1 = pc(m1); k1 = pc(m1 & u1); ok = n1 >= 150
            z1 = np.where(ok, (k1 / np.maximum(n1, 1) - 0.5) / np.sqrt(0.25 / np.maximum(n1, 1)), 0)
            hit = np.nonzero(np.abs(z1) >= 4)[0]
            if len(hit):
                n2 = pc(m2[hit]); k2 = pc(m2[hit] & u2)
                for ii, h_ in enumerate(hit): strong.append((float(z1[h_]), int(n1[h_]), float(k1[h_] / n1[h_]), int(n2[ii]), float(k2[ii] / max(n2[ii], 1)), label, tuple(int(x) for x in cb[h_])))
            tested += len(cb)
    rng = np.random.default_rng(7)
    nM = len(M)
    evaluate(np.arange(nM)[:, None], "single")
    # rank conditions by year-1 strength for pairs / triples
    n1 = pc(B1); k1 = pc(B1 & u1); z = np.abs((k1 / np.maximum(n1, 1) - 0.5) / np.sqrt(0.25 / np.maximum(n1, 1)))
    top600 = np.argsort(-z)[:600]; ii, jj = np.triu_indices(600, 1)
    evaluate(np.column_stack([top600[ii], top600[jj]]), "pair")
    top2000 = np.argsort(-z)[:2000]
    trip = top2000[rng.integers(0, 2000, size=(1_500_000, 3))]; trip = trip[(trip[:, 0] != trip[:, 1]) & (trip[:, 1] != trip[:, 2]) & (trip[:, 0] != trip[:, 2])]
    evaluate(trip, "triple")
    rand2 = rng.integers(0, nM, size=(1_000_000, 2)); rand2 = rand2[rand2[:, 0] != rand2[:, 1]]
    evaluate(rand2, "random pair")
    strong.sort(key=lambda r_: -abs(r_[0]))
    surv = [r_ for r_ in strong if r_[3] >= 100 and ((r_[2] > 0.5) == (r_[4] > 0.5)) and abs(r_[4] - 0.5) / math.sqrt(0.25 / r_[3]) >= 3]
    hold = [r_ for r_ in strong if r_[3] >= 100]
    same = sum(1 for r_ in hold if (r_[2] > 0.5) == (r_[4] > 0.5))
    avg_y2 = np.mean([abs(r_[4] - 0.5) if (r_[2] > 0.5) == (r_[4] > 0.5) else -abs(r_[4] - 0.5) for r_ in hold]) if hold else 0
    p(f"\n=== BTC next {H}: {tested:,} combinations tested on year 1")
    p(f"  looked strong on year 1 (|z| >= 4): {len(strong):,}   (luck alone would give roughly {int(tested * 6.3e-5):,}, more because combinations overlap)")
    p(f"  of those, same direction on year 2: {same:,} of {len(hold):,} ({100*same/max(1,len(hold)):.0f}%; 50% = luck); average year-2 edge {100*avg_y2:+.2f} points")
    p(f"  SURVIVED year 2 at |z| >= 3: {len(surv):,}   (luck alone ~{int(len(hold)*0.00135)+1})")
    for r_ in surv[:12]:
        p(f"    {' & '.join(mnames[i] for i in r_[6])[:90]:90} | y1 {100*r_[2]:.1f}% up n={r_[1]} | y2 {100*r_[4]:.1f}% up n={r_[3]}")
    RES[H] = dict(tested=tested, strong=len(strong), same=same, hold=len(hold), surv=len(surv), top=[(' & '.join(mnames[i] for i in r_[6]), r_[2], r_[1], r_[4], r_[3]) for r_ in surv[:30]])
    if H == '15m':
        import os
        pm = {}
        for f in glob.glob('/home/user/atlas/pmus/*.json'):
            dd = json.load(open(f)); st_ = int(os.path.basename(f)[:-5])
            if dd['hist'] and dd['settle'] is not None:
                hh = {int(x['timestamp']) // 60 * 60: x for x in dd['hist']}; h1 = hh.get(st_ + 60)
                if h1: pm[st_] = (float(dd['settle']) > 0.5, float(h1['longPrice']), float(h1['shortPrice']))
        tdec = t[dec]; rows_pm = np.array([i for i in range(len(dec)) if int(tdec[i]) in pm])
        p(f"  Polymarket US check: {len(rows_pm):,} windows where minute data and Polymarket US prices overlap (Oct 2026)")
        allp = []
        for coef, lab_ in ((0.11, 'app fee'), (0.02085, 'API fee')):
            per = []
            for r_ in surv[:300]:
                m = np.ones(len(dec), bool)
                for i in r_[6]: m &= M[i]
                side_up = r_[2] > 0.5; pn = []
                for ri in rows_pm[m[rows_pm]]:
                    up, lp, sp = pm[int(tdec[ri])]; price = lp if side_up else sp
                    if not 0.05 <= price <= 0.95: continue
                    won = up if side_up else not up; pn.append((1 - price if won else -price) - coef * price * (1 - price))
                if len(pn) >= 20: per.append((np.mean(pn), len(pn), np.mean([1 if x > 0 else 0 for x in pn])))
            if per:
                a_ = np.array(per); p(f"  top {len(per)} surviving combos at Polymarket US prices ({lab_}): average {100*a_[:,0].mean():+.2f}c/contract, best {100*a_[:,0].max():+.2f}c, positive in {np.mean(a_[:,0]>0)*100:.0f}% of combos; avg trades {a_[:,1].mean():.0f}")
                RES[H]['pmus_' + lab_.split()[0]] = dict(avg=float(a_[:,0].mean()), best=float(a_[:,0].max()), share_pos=float(np.mean(a_[:,0] > 0)))

# ---------- combined model: all indicators at once (ridge logistic, year 1 -> year 2) ----------
good = np.isfinite(X[y1]).mean(0) > 0.9; X = X[:, good]
mu = np.nanmean(X[y1], 0); sd = np.nanstd(X[y1], 0); sd[~np.isfinite(sd) | (sd == 0)] = 1; mu[~np.isfinite(mu)] = 0
Xs = np.nan_to_num(np.clip((X - mu) / sd, -6, 6)).astype(np.float32)
for H, yv in Y.items():
    y_ = yv.astype(np.float64); A1 = np.column_stack([np.ones(y1.sum(), np.float32), Xs[y1]]).astype(np.float64); w = np.zeros(A1.shape[1])
    for lam in (3000.0,):
        for _ in range(8):
            pr = 1 / (1 + np.exp(-np.clip(A1 @ w, -30, 30))); g = A1.T @ (pr - y_[y1]) + lam * np.r_[0, w[1:]]
            Hs = (A1 * (pr * (1 - pr))[:, None]).T @ A1 + lam * np.diag(np.r_[0, np.ones(len(w) - 1)]); w -= np.linalg.solve(Hs, g)
    A2 = np.column_stack([np.ones(y2.sum()), Xs[y2]]); pt = 1 / (1 + np.exp(-np.clip(A2 @ w, -30, 30))); yy = y_[y2]
    acc = np.mean((pt > 0.5) == (yy == 1)); conf = np.abs(pt - 0.5) >= np.quantile(np.abs(pt - 0.5), 0.9)
    ll = -np.mean(yy * np.log(pt) + (1 - yy) * np.log(1 - pt)); base = -np.mean(yy * np.log(yy.mean()) + (1 - yy) * np.log(1 - yy.mean()))
    p(f"\n=== ALL {X.shape[1]:,} INDICATORS IN ONE MODEL -> BTC next {H}, year 2: right {100*acc:.1f}% (most confident 10%: {100*np.mean((pt[conf] > 0.5) == (yy[conf] == 1)):.1f}%); log-loss {ll:.4f} vs coin flip {base:.4f}")
    RES[H]["model_acc"] = float(acc); RES[H]["model_top10"] = float(np.mean((pt[conf] > 0.5) == (yy[conf] == 1)))
RES["n_indicators"] = int(X.shape[1]); RES["n_conditions"] = int(len(M))
json.dump(RES, open("lab_results.json", "w"), indent=1)
p("saved lab_results.json")
