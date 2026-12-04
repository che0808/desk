"""Batch 29a: oil-filter RE-ENTRY variants since 1950 (monthly proxy, same frame as b18). Pre-registered list, no tuning."""
exec(open("scripts/b18.py").read().split('# spells')[0])
yl = yoy.shift(2)  # known at end of month t
gm10 = gm.rolling(10).mean()
def run_rule(kind):
    out = []; st = False
    for t in yl.index:
        y = yl.loc[t]
        if np.isnan(y): out.append(False); continue
        if kind == "current": st = y > 0.25
        elif kind == "hyst10": st = (y > 0.25) or (st and y > 0.10)          # slower: stay out until y/y < 10%
        elif kind == "hyst0": st = (y > 0.25) or (st and y > 0.0)            # slower: until oil below a year ago
        elif kind == "peak":                                                # faster: back in once y/y has fallen 2 months in a row
            prev = yl.shift(1).loc[t]; prev2 = yl.shift(2).loc[t]
            st = (y > 0.25) and not (y < prev < prev2)
        elif kind == "trend_in":                                            # faster: back in if S&P above its 10-month avg
            st = (y > 0.25) and not (gm.loc[:t].iloc[-1] > gm10.loc[:t].iloc[-1])
        elif kind == "min3":                                                # once out, stay out at least 3 months
            pass
        out.append(st)
    s = pd.Series(out, index=yl.index)
    if kind == "min3":
        b = (yl > 0.25); s = b.copy(); cnt = 0
        for i in range(len(b)):
            if b.iloc[i]: cnt = 3
            s.iloc[i] = cnt > 0; cnt = max(0, cnt - 1)
    return s.shift(1).reindex(df.index).fillna(False).astype(bool)
pd.set_option("display.width", 200)
print(f"{'re-entry rule':44s}{'1950-99':>16s}{'2000-26':>16s}{'all':>16s}  months out  null beats")
rng = np.random.default_rng(1)
for k, lbl in [("current", "CURRENT: in when y/y <= 25%"), ("hyst10", "slower: stay out until y/y < 10%"), ("hyst0", "slower: until y/y < 0%"),
               ("min3", "stay out at least 3 months"), ("peak", "faster: in once y/y fell 2 months running"),
               ("trend_in", "faster: in if S&P above 10-month avg")]:
    off = run_rule(k); r = {}
    for a_, b_ in [("1950", "1999"), ("2000", "2026-11"), ("1950", "2026-11")]:
        x = df.loc[a_:b_]; r[a_ + b_] = met(np.where(off.loc[a_:b_], x.tb, x.spx))
    real = r["19502026-11"]; nr = []
    for _ in range(300):
        o2 = np.roll(off.values, int(rng.integers(24, len(df) - 24))); nr.append(met(np.where(o2, df.tb, df.spx))[0])
    print(f"{lbl:44s}" + "".join(f"{v[0]:9.1%}/DD{v[1]:3.0%}" for v in r.values()) + f"   {off.mean():6.0%}    {np.mean(np.array(nr) < real[0]):5.0%}")
a = met(df.spx); print(f"{'S&P plain':44s}{met(df.loc['1950':'1999'].spx)[0]:9.1%}/DD{met(df.loc['1950':'1999'].spx)[1]:3.0%}{met(df.loc['2000':].spx)[0]:9.1%}/DD{met(df.loc['2000':].spx)[1]:3.0%}{a[0]:9.1%}/DD{a[1]:3.0%}")
