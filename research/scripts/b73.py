"""Batch 73: dip rule A (RSI2) on US small caps (IWM via UWM 2x / TNA 3x) as a 4th dip rule. Independent: FF size portfolios 1929-1999
(caveat: small-cap index returns have stale-price reversal bias). Usage (scratchpad): python3 b73.py"""
exec(open("b72.py").read().split("FX={}")[0])
FFm=pd.read_pickle("/home/user/desk/research/ext/Portfolios_Formed_on_ME_daily.pkl")
for col in ["Lo 30","Med 40","Hi 30"]:
    r=FFm[col].where(FFm[col]>-0.99); p=(1+r.fillna(0)).cumprod(); pos=ruleA(p).shift(1).fillna(0)
    out=[]
    for a,b in [("1929","1959"),("1960","1989"),("1990","2026")]:
        x=r[a:b]; ps=pos[a:b]; out.append(f"{a}-{b[2:]} {(x[ps>0].mean()-x.mean())*1e4:+5.1f}bp")
    print(f"FF size {col:6s}: "+"  ".join(out))
iwm=F["IWM"]["adj"].dropna(); r=iwm.pct_change(); pos=ruleA(iwm).shift(1).fillna(0)
for a,b in [("2001","2013"),("2014","2026")]:
    x=r[a:b]; ps=pos[a:b]; print(f"IWM {a}-{b}: edge {(x[ps>0].mean()-x.mean())*1e4:+.1f} bp/day in trade, in trade {ps.mean():.0%}")
uwm=yb("UWM"); tna=yb("TNA")
cB=pd.read_pickle("ext/b33_simple.pkl")["12m equal (current)"].reindex(idx).fillna(0)
cC=pd.read_pickle("ext/b48_core.pkl")["BOOST 3x legs cap 2.5"].reindex(idx).fillna(0)
for vn,core,f3,fund in [("B",cB,False,uwm),("C",cC,True,tna)]:
    TP4=dict(TP); TP4[("IWM","RSI2 small caps")]=(iwm,ruleA(iwm))
    P=[];E=[]
    for (a,s),(p,pos) in TP4.items():
        pos=gate(pos,p); c=cf.reindex(p.index).ffill()
        if a=="IWM": rv=fund.pct_change().reindex(p.index)
        else: v={"SPY":"UPRO" if f3 else "SSO","QQQ":"TQQQ" if f3 else "QLD"}[a]; rv=F[v]["adj"].pct_change().reindex(p.index)
        P.append(pos.shift(1)*(rv-c)-pos.diff().abs()*0.0006); E.append(pos.shift(1))
    P=pd.concat(P,axis=1).fillna(0).reindex(idx).fillna(0); E=pd.concat(E,axis=1).fillna(0).reindex(idx).fillna(0)
    e=E.sum(axis=1); sc=np.minimum(1,1/e.replace(0,np.nan)).fillna(1); res4=cash+P.sum(axis=1)*sc
    ex,u=us_reserve(f3)
    for nm,res in [("current 3 rules",cash+ex),("+ IWM RSI2 rule",res4)]:
        rr,_=mixr([core,btc,res],[0.6,0.25,0.15],"band5")
        x=m2(rr,"2015","2020"); y=m2(rr,"2021","2026-11"); z=m2(rr,"2015","2026-11")
        print(f"{vn}: {nm:20s} 2015-20 {x[0]:5.1%}/DD{x[1]:3.0%}  2021-26 {y[0]:5.1%}/DD{y[1]:3.0%}  2015-26 {z[0]:5.1%}/DD{z[1]:3.0%}",flush=True)
