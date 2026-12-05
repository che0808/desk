"""Batch 149: joint parameter shake (robustness plateau check), proxy 1929-2026 (b22/b51 model).
40 random draws per version; every key setting moved at once: legs' moving average 180-220 days, pool streams' trend 190-230,
oil threshold +20..+30%, oil publication lag 1-3 months, breaker -20..-30% within 15-25 days, top-N 4-6 (50% split equally),
lookback 210-294 days. Question: does the adopted set sit in the middle of a plateau (robust) or on a peak (overfit)?
Run from research/: python3 scripts/b149.py"""
import numpy as np, pandas as pd, os
CACHE="ext/fred_WTISPLC.csv"
if not os.path.exists(CACHE):
    pd.read_csv("https://fred.stlouisfed.org/graph/fredgraph.csv?id=WTISPLC").to_csv(CACHE,index=False)
base=open("scripts/b22.py").read().split("S = run(")[0]
base=(base.replace('"https://fred.stlouisfed.org/graph/fredgraph.csv?id=WTISPLC"','CACHE')
      .replace("def trend_stream(r, n=210)","def trend_stream(r, n=PN)").replace("shift(2)\nspm = (o / o.shift(12) - 1) > 0.25","shift(OL)\nspm = (o / o.shift(12) - 1) > OT")
      .replace("max(hist[-21:]) - 1 < -0.25","max(hist[-BW:]) - 1 < BK").replace("V[i - 63:i + 1, j]","V[i - LB:i + 1, j]")
      .replace("V[i - 62:i + 1, live]","V[i - LB + 1:i + 1, live]").replace("np.argsort(-m)[:5]","np.argsort(-m)[:TN]")
      .replace("else: new[top] = 0.1; nl","else: new[top] = 0.5 / TN; nl"))
for tok in ["n=PN","shift(OL)","> OT","hist[-BW:]","< BK","i - LB:","[:TN]","0.5 / TN"]: assert tok in base, tok
def leg(r, L, n):
    r=r.fillna(0); px=(1+r).cumprod(); f=(px>px.rolling(n).mean()).astype(float).shift(1).fillna(0.0)
    return f*(L*r-(L-1)*(rf+0.004/252)-(0.0095 if L>2 else 0.009)/252)+(1-f)*rf-f.diff().abs().fillna(0)*0.001
E=[("1929","1949"),("1950","1974"),("1975","1999"),("2000","2013"),("2014","2026"),("1929","2026")]
rng=np.random.default_rng(149); rows=[]
draws=[dict(PN=210,OT=0.25,OL=2,BK=-0.25,BW=21,TN=5,LB=252,MA=200)]+[dict(PN=int(rng.integers(190,231)),OT=float(rng.uniform(0.20,0.30)),OL=int(rng.integers(1,4)),
       BK=float(rng.uniform(-0.30,-0.20)),BW=int(rng.integers(15,26)),TN=int(rng.integers(4,7)),LB=int(rng.integers(210,295)),MA=int(rng.integers(180,221))) for _ in range(40)]
for k,d in enumerate(draws):
    globals().update(d); exec(base)
    for vn,L in [("B",2),("C",3)]:
        s=leg(spx,L,MA); q=leg(ndq,L,MA).where(ndq.notna()).fillna(s); legS=s.fillna(rf); legQ=q.fillna(legS)
        r=run("simple"); out={"v":vn,"draw":k}
        for a,b in E:
            e=(1+r[a:b]).cumprod(); y=len(e)/252; out[f"{a}-{b}"]=e.iloc[-1]**(1/y)-1; out[f"dd{a}"]=(1-e/e.cummax()).max()
        rows.append(out)
    print(f"draw {k}: {d} -> B {rows[-2]['1929-2026']:.1%}/DD{rows[-2]['dd1929']:.0%}  C {rows[-1]['1929-2026']:.1%}/DD{rows[-1]['dd1929']:.0%}",flush=True)
R=pd.DataFrame(rows); R.to_csv("ext/b149_draws.csv",index=False)
for vn in "BC":
    x=R[R.v==vn]; b0=x[x.draw==0].iloc[0]; o=x[x.draw>0]
    print(f"=== {vn}: adopted vs 40 random neighbours (CAGR)")
    for a,b in E:
        c=o[f"{a}-{b}"]; print(f"  {a}-{b}: adopted {b0[f'{a}-{b}']:.1%} | neighbours 10% {c.quantile(.1):.1%} median {c.median():.1%} 90% {c.quantile(.9):.1%} | adopted beats {(c<b0[f'{a}-{b}']).mean():.0%}")
