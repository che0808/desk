"""Batch 31b: how bad can the first 1 or 3 years be? Rolling returns from every start month, 2008-2026."""
_b=open("b30.py").read(); exec(_b.split('print("=== 1.')[0]); exec("def mixA"+_b.split("def mixA")[1].split("scen={")[0])
nob=cash.copy()   # BTC sleeve with no edge at all (earns T-bills)
Bact,_=mixr([core,btc,dip_res],[0.6,0.25,0.15],"band5"); Bno,_=mixr([core,nob,dip_res],[0.6,0.25,0.15],"band5")
Aact,_=mixA(cm_,btc,True); Ano,_=mixA(cm_,nob,True)
spy=F["SPY"]["adj"].pct_change().reindex(idx).fillna(0)
def roll(r,yrs):
    m=(1+r["2008":"2026-11"]).resample("ME").prod(); e=m.cumprod(); k=12*yrs
    return ((e.shift(-k)/e)**(1/yrs)-1).dropna()
print(f"{'version':42s}{'yrs':>4s}{'worst':>8s}{'10th pct':>10s}{'median':>8s}{'best':>8s}{'% losing':>10s}{'% >=20%/yr':>12s}{'% behind SPY':>14s}")
for nm,r in [("B no-margin SIMPLE, actual BTC",Bact),("B, BTC with NO edge (T-bills)",Bno),("A margin, actual BTC",Aact),("A, BTC with NO edge",Ano),("SPY buy & hold",spy)]:
    for y in [1,3]:
        x=roll(r,y); s=roll(spy,y).reindex(x.index)
        print(f"{nm:42s}{y:4d}{x.min():8.0%}{x.quantile(.1):10.0%}{x.median():8.0%}{x.max():8.0%}{(x<0).mean():10.0%}{(x>=0.2).mean():12.0%}{(x<s).mean():14.0%}",flush=True)
x=roll(Bno,1); print("B no-edge: worst 1-yr windows start:", ", ".join(f"{d:%Y-%m} {v:+.0%}" for d,v in x.nsmallest(3).items()))
x=roll(Aact,1); print("A actual: worst 1-yr windows start:", ", ".join(f"{d:%Y-%m} {v:+.0%}" for d,v in x.nsmallest(3).items()))
print("idx starts", idx[0].date(), "| SPY data starts", F["SPY"]["adj"].dropna().index[0].date(), "| first nonzero SPY ret", spy[spy!=0].index[0].date(), "| core first nonzero", core[core!=0].index[0].date(), "| dip_res first", dip_res[dip_res!=cash].index[0].date() if (dip_res!=cash).any() else None)
