import pandas as pd, numpy as np, io, contextlib, sys
sys.path.insert(0,".")
with contextlib.redirect_stdout(io.StringIO()):
    exec(open("ultimate.py").read().split("start=M.index.get_loc")[0])   # M (monthly old pool), Mc
P=pd.read_csv("ext/yf/adjclose.csv",index_col=0,parse_dates=True)
Pm=P.resample("ME").last(); Rm=Pm.pct_change(fill_method=None)
Mc_=Mc.reindex(Rm.index).ffill().fillna(0.003)
def strat(W):  # W: monthly weights decided at t, applied to t+1; remainder in cash; 0.1% cost
    W=W.fillna(0); nxt=Rm.shift(-1).reindex(W.index)[W.columns].fillna(0)
    ret=(W*nxt).sum(1)+(1-W.sum(1))*Mc_.shift(-1).reindex(W.index)-W.diff().abs().sum(1)*0.001
    return ret.shift(1)   # realized in month t+1
def mom(L,skip=0): return Pm.shift(skip)/Pm.shift(L)-1
countries="EWJ EWG EWU EWQ EWL EWP EWI EWN EWD EWC EWA EWH EWS EWT EWY EWZ EWW FXI INDA EZA ECH TUR VGK EPP EWX".split()
inds="SMH IBB XBI KRE KBE ITB XHB XOP OIH GDX XME IYT".split()
comm="USO UNG DBA DBB SLV GLD CPER DBC".split(); fx="UUP FXE FXY FXB FXA FXC FXF".split(); cred="HYG EMB LQD TIP PFF MBB BWX".split()
allx=[c for c in P.columns]
def topk(cols,L,k,skip=0,trend=True):
    m=mom(L,skip)[cols]; W=pd.DataFrame(0.0,index=Pm.index,columns=cols)
    for t in Pm.index:
        x=m.loc[t].dropna()
        if len(x)<k+2: continue
        top=x.nlargest(k); 
        if trend: top=top[mom(12)[cols].loc[t,top.index]>0]
        W.loc[t,top.index]=1/k
    return strat(W)
def tsmom(cols,L=12):
    m=mom(L)[cols]; avail=m.notna().sum(1).replace(0,np.nan)
    W=(m>0).astype(float).div(avail,axis=0).where(m.notna(),0); return strat(W)
NS={}
NS["Country momentum top-3 (12-1m) + trend"]=topk(countries,12,3,1)
NS["Industry ETF momentum top-3 (6m) + trend"]=topk(inds,6,3)
NS["Commodity trend (12m TSMOM)"]=tsmom(comm)
NS["Currency trend (12m TSMOM)"]=tsmom(fx)
NS["Credit/bond trend (12m TSMOM)"]=tsmom(cred)
NS["Managed-futures style: TSMOM on all 70 ETFs"]=tsmom(allx)
NS["Global asset momentum top-5 of all 70 (6m) + trend"]=topk(allx,6,5)
N2=pd.DataFrame(NS)
def st(r,a,b):
    x=r[a:b].dropna(); 
    if len(x)<24: return "   n/a"
    c=(1+x).cumprod(); return f"{c.iloc[-1]**(12/len(x))-1:6.1%} DD{(1-c/c.cummax()).max():4.0%}"
print(f"{'new stream':52s} 2008-13        2014-26")
for k in N2: print(f"{k:52s} {st(N2[k],'2008','2013')}  {st(N2[k],'2014','2026-11')}")
print("corr with SPY (2008-26):",N2.corrwith(M['SPY buy&hold']).round(2).to_dict())
N2.to_pickle("ext/new_streams.pkl")
