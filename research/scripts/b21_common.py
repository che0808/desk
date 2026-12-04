import numpy as np, pandas as pd
def setup(g):
    D2o=g["D2"].copy(); emb2o=dict(g["emb2"]); csv_s=pd.Series(g["csv"],index=D2o.index); D=g["D"]; emb=g["emb"]; cols=g["cols"]
    lx=lambda c,L: L*D2o[c]-(L-1)*(csv_s+0.004/252)-0.0095/252
    allx=[c for c in D2o.columns if emb2o[c]==1 and "Bitcoin" not in c]
    thin=["TLT","EFA","EEM","Dual Momentum","Faber","60/40","Sector momentum top-3"]
    liquid=[c for c in allx if not any(k in c for k in thin)]
    spyqqq=[c for c in liquid if c.startswith(("SPY","QQQ"))]; others=[c for c in liquid if c not in spyqqq]
    three=[c for c in D.columns if emb[c]==3]
    return D2o,emb2o,lx,liquid,spyqqq,others,three,cols.index("SPY 1x + 200d trend"),cols.index("QQQ 1x + 200d trend")
def simple(k,wt,leg,iS,iQ):
    def f(h,live,top):
        w=np.zeros_like(h); w[top[:k]]=wt; w[iS]+=leg; w[iQ]+=leg; return w
    return f
