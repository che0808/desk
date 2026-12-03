import numpy as np, pandas as pd, io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    exec(open("news_test.py").read().split("# --- machine overlay")[0])
X=NF.shift(1).reindex(Mx.index).ffill()
D=pd.read_pickle("ext/news_overlay.pkl"); e=D[D.feat.str.startswith("EPU_daily")]
print("EPU (news uncertainty) family, ALL variants: share with positive train value",f"{(e.val_tr>0).mean():.0%}",
      "| direction 'more invested when uncertainty HIGH':",f"train+ {(e[e.dir==1].val_tr>0).mean():.0%} test+ {(e[e.dir==1].val_te>0).mean():.0%}",
      "| direction LOW:",f"train+ {(e[e.dir==-1].val_tr>0).mean():.0%} test+ {(e[e.dir==-1].val_te>0).mean():.0%}")
# combine with oil: simple pre-set rule, EPU 30d avg above its trailing 5y median -> 'high uncertainty'
epu=raw["EPU_daily"]; hi=(epu>epu.rolling(60,min_periods=36).median()).shift(1).reindex(Mx.index).fillna(False).values
o=pd.to_numeric(pd.read_csv("ext/fred_WTISPLC.csv",index_col=0,parse_dates=True).iloc[:,0],errors="coerce").resample("ME").last().ffill().shift(2)
spike=((np.log(o).diff(12))>np.log(1.25)).shift(1).reindex(Mx.index).fillna(False).values
def dd(r): c=np.cumprod(1+r); return (1-c/np.maximum.accumulate(c)).max()
def show(nm,L):
    r=L*base-(L-1)*(cv+np.where(L>1,0.005/12,0))
    print(f"{nm:52s} 02-26 {g(r):5.1%}  train {g(r,tr):5.1%}  test {g(r,te):5.1%}  DD {dd(r):.0%}  avgL {L.mean():.2f}")
g=lambda r,m=None: np.expm1(np.log1p(r if m is None else r[m]).mean()*12)
show("oil only: 1.5x calm / cash spike",np.where(spike,0,1.5))
show("oil + EPU: 2x if uncertainty high, 1.25x if low, cash spike",np.where(spike,0,np.where(hi,2.0,1.25)))
show("oil + EPU: 1.75x high / 1.25x low",np.where(spike,0,np.where(hi,1.75,1.25)))
Lc=np.where(spike,0,np.where(hi,2.0,1.25)).mean()/np.where(spike,0,1).mean()
show(f"control: oil + constant {Lc:.2f}x (same avg leverage)",np.where(spike,0,Lc))
# market 1985-2026 standalone: 1.5x when uncertainty high, 0.75x when low vs constant
F=pd.read_pickle("ext/F-F_Research_Data_Factors_daily.pkl")
mk=((1+F["Mkt-RF"]+F["RF"]).resample("ME").prod()-1); rfm=(1+F["RF"]).resample("ME").prod()-1
h2=(epu>epu.rolling(60,min_periods=36).median()).shift(1).reindex(mk.index)
for a,b in [("1988","2001"),("2002","2013"),("2014","2026")]:
    m_=mk[a:b]; f_=rfm[a:b]; hh=h2[a:b].fillna(False).values; L=np.where(hh,1.5,0.75)
    r=L*m_.values-(L-1)*f_.values; Lb=L.mean(); rc=Lb*m_.values-(Lb-1)*f_.values
    print(f"US market {a}-{b}: lever up when news uncertainty high {g(r):.1%} vs constant {Lb:.2f}x {g(rc):.1%}  (high {hh.mean():.0%} of months)")
print("Current EPU 30d avg:",round(epu.iloc[-1]),"vs 5y median",round(epu.rolling(60).median().iloc[-1]))
