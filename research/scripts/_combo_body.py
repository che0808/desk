# ---------------- (B) combined portfolio ----------------
print("\n(B) COMBINED PORTFOLIO OF THE LEADS (weights fixed in advance)")
FIN = 0.03 + 0.0095
def lev_ret(r, w):
    return w.shift(1) * r - (w.shift(1) - 1).clip(lower=0) * FIN / 252 - w.diff().abs().fillna(0) * 0.0005
q = C["QQQ"]; rq = R["QQQ"]; volq = rq.rolling(20).std() * np.sqrt(252)
sleeve1 = lev_ret(rq, (0.20 / volq).clip(upper=2.0).fillna(0))
SECT = ["XLK", "XLF", "XLE", "XLV", "XLY", "XLP", "XLI", "XLU", "XLB"]
me = C.index.to_series().groupby(C.index.to_period("M")).transform("max") == C.index.to_series()
W = pd.DataFrame(np.nan, index=C.index, columns=SECT)
for t in C.index[me.values]:
    h = C[SECT].loc[:t]
    if len(h) > 252:
        mom = h.iloc[-1] / h.iloc[-253] - 1; top3 = mom.nlargest(3).index
        W.loc[t] = [1 / 3 if s in top3 else 0 for s in SECT]
W = W.ffill().fillna(0)
sleeve2 = (W.shift(1) * R[SECT]).sum(axis=1) - W.diff().abs().sum(axis=1).fillna(0) * 0.0005
up = (q > q.rolling(200).mean()).astype(float)
sleeve3 = up.shift(1) * (3 * rq - 2 * FIN / 252) - up.diff().abs().fillna(0) * 0.0005
combo = 0.4 * sleeve1 + 0.4 * sleeve2 + 0.2 * sleeve3
