"""Do the reversal signals make money at real Polymarket US prices? (Oct-Nov 2026, BTC 15-min windows)
Signal computed from BTC 1-minute closes up to the window start; buy the reversal side 1 minute in (or at the first
minute the signal fires), at Polymarket US's displayed buy price, hold to settlement. Fees: app 0.11 and API ~0.021."""
import json, glob, os, math, numpy as np, pandas as pd
S = json.load(open("/home/user/desk/signals.json"))
z = np.load("/home/user/btc-model/data/spot.npz"); T0 = int(z["t0"]); C = z["c"]
m1 = C[59::60]; tm = T0 + 60 * np.arange(len(m1)) + 59                    # close of each minute
s = pd.Series(m1); lr = np.log(s).diff(); vol = lr.rolling(1440, min_periods=600).std()
g = lr.clip(lower=0).ewm(span=60, adjust=False).mean(); d = (-lr).clip(lower=0).ewm(span=60, adjust=False).mean()
F = {"Brsi60": (100 - 100 / (1 + g / (d + 1e-12))).values,
     "Bret15": ((np.log(s) - np.log(s.shift(15))) / (vol * math.sqrt(15))).values,
     "Bret60": ((np.log(s) - np.log(s.shift(60))) / (vol * math.sqrt(60))).values,
     "Brsi15": (lambda g_, d_: (100 - 100 / (1 + g_ / (d_ + 1e-12))).values)(lr.clip(lower=0).ewm(span=15, adjust=False).mean(), (-lr).clip(lower=0).ewm(span=15, adjust=False).mean())}
def feat(name, t):                                                         # value using minutes that closed before t
    i = int((t - T0) // 60) - 1
    return F[name][i] if 0 <= i < len(m1) else np.nan
rows = []
for f in glob.glob("/home/user/atlas/pmus/*.json"):
    dd = json.load(open(f)); st = int(os.path.basename(f)[:-5])
    if not dd["hist"] or dd["settle"] is None: continue
    up = float(dd["settle"]) > 0.5; H = {int(h["timestamp"]) // 60 * 60: h for h in dd["hist"]}
    rows.append((st, up, H))
print(f"{len(rows)} Polymarket US BTC 15-min windows (Oct-Nov)")
for fee_name, coef in (("app fee 0.11", 0.11), ("API fee ~0.021", 0.02085)):
    print(f"\n--- {fee_name}")
    for name in ("Brsi60", "Brsi15", "Bret15", "Bret60"):
        lo, hi = S[name]["p10"], S[name]["p90"]
        for mode in ("at window start", "first minute it fires (min 1-10)"):
            res = []
            for st, up, H in rows:
                mins = [1] if mode == "at window start" else range(1, 11)
                for k in mins:
                    t = st + 60 * k; v = feat(name, t)
                    if not np.isfinite(v): break
                    side = "Up" if v <= lo else "Down" if v >= hi else None
                    if side is None: continue
                    h = H.get(t + 60)                                       # act one minute later
                    if not h: break
                    price = float(h["longPrice"] if side == "Up" else h["shortPrice"])
                    if not 0.05 <= price <= 0.95: break
                    won = up if side == "Up" else not up
                    res.append(((1 - price if won else -price) - coef * price * (1 - price), won, price)); break
            a = np.array(res)
            if len(a) < 20: print(f"  {S[name]['label']:16} {mode:34}: only {len(a)} trades"); continue
            pnl = a[:, 0]; tt = pnl.mean() / (pnl.std() / math.sqrt(len(pnl)))
            half = len(pnl) // 2
            print(f"  {S[name]['label']:16} {mode:34}: {len(a):4d} trades ({len(a)/60:.1f}/day) won {100*a[:,1].mean():.0f}% avg price {100*a[:,2].mean():.0f}c -> {100*pnl.mean():+.2f}c/contract (t={tt:+.1f}) | halves {100*pnl[:half].mean():+.1f} / {100*pnl[half:].mean():+.1f}")
