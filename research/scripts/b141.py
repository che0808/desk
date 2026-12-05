"""Batch 141 (new direction): momentum-crash guard (Daniel & Moskowitz 2016). In a 'bear state' (market return over the past
24 months < 0 at the month-end), the 50% top-5 slot is spread over ALL live streams instead of the 5 leaders. Proxy 1929-2026 (b22/b51
model, 12-month ranking, oil filter on, B 2x and C 3x legs). Pre-registered: proxy must improve 1929-2026 and in >=4 of 5 eras for B and C,
then the real B/C cores 2002-26 must improve in both halves (worst drop <= 1 pt deeper). Run from research/: python3 scripts/b141.py"""
import numpy as np, pandas as pd
src=open("scripts/b22.py").read().split("S = run(")[0]
src=src.replace("V[i - 63:i + 1, j]","V[i - 252:i + 1, j]").replace("V[i - 62:i + 1, live]","V[i - 251:i + 1, live]")
src=src.replace('if kind == "full"','if kind == "guard" and BEAR[i]: new[live] = 0.5 / len(live); nl = (0.25, 0.25)\n            elif kind == "full"')
exec(src)
mk=(1+mkt.reindex(idx).fillna(0)).cumprod(); BEAR=(mk/mk.shift(504)-1<0).values
def leg(r, L):
    r=r.fillna(0); px=(1+r).cumprod(); on=(px>px.rolling(200).mean()).shift(1).fillna(False); Ls=pd.Series(float(L),index=r.index).where(on,0.0)
    fee=np.where(Ls>2,0.0095,np.where(Ls>1,0.0090,0.0009))/252
    return Ls*r-(Ls-1).clip(lower=0)*(rf+0.004/252)+(1-Ls).clip(lower=0)*rf-fee*(Ls>0)-Ls.diff().abs().fillna(0)*0.001/3
E=[("1929","1949"),("1950","1974"),("1975","1999"),("2000","2013"),("2014","2026")]
me=idx.to_series().groupby(idx.to_period("M")).transform("max")==idx.to_series()
print("bear-state month-ends: "+", ".join(f"{a}-{b[2:]} {BEAR[me.values & (idx>=a) & (idx<=b+'-12-31')].mean():.0%}" for a,b in E))
print(f"{'':24s}"+"".join(f"{a+'-'+b[2:]:>15s}" for a,b in E)+"      1929-2026")
for vn,L in [("B",2),("C",3)]:
    s=leg(spx,L); q=leg(ndq,L).where(ndq.notna()).fillna(s); legS=s.fillna(rf); legQ=q.fillna(legS)
    for kind in ("simple","guard"):
        r=run(kind); out=[]
        for a,b in E+[("1929","2026")]:
            e=(1+r[a:b]).cumprod(); y=len(e)/252; out.append(f"{e.iloc[-1]**(1/y)-1:6.1%}/DD{(1-e/e.cummax()).max():3.0%}")
        print(f"{vn+' '+('current' if kind=='simple' else 'bear-state guard'):24s}"+"".join(f"{c:>15s}" for c in out),flush=True)
