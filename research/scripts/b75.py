"""Batch 75: while the oil filter has the core in cash, let the core's cash also trade the dip rules (same rules/off-switches,
2x funds for B, 3x for C). Pre-2000 check: S&P RSI(2) edge during oil-spike months 1950-1999. Usage (scratchpad): python3 b75.py"""
exec(open("b72.py").read().split("FX={}")[0])
o=pd.to_numeric(pd.read_csv("ext/fred_WTISPLC.csv",index_col=0,parse_dates=True).iloc[:,0],errors="coerce").resample("ME").last().ffill().shift(2)
spm=((np.log(o).diff(12))>np.log(1.25))
g=pd.read_pickle("/home/user/desk/research/ext/old/GSPC.pkl")["close"]; r=g.pct_change(); pos=ruleA(g).shift(1).fillna(0)
spk=spm.reindex(g.index,method="ffill").fillna(False).astype(bool)
for a,b in [("1950","1999"),("2000","2026")]:
    x=r[a:b]; ps=pos[a:b]>0; sk=spk[a:b]
    print(f"S&P RSI2 {a}-{b}: edge in oil-spike periods {(x[ps&sk].mean()-x[sk].mean())*1e4:+.1f} bp ({(ps&sk).sum()} trade days), outside {(x[ps&~sk].mean()-x[~sk].mean())*1e4:+.1f} bp")
sp=spm.reindex(idx,method="ffill").fillna(False).astype(bool)
cB=pd.read_pickle("ext/b33_simple.pkl")["12m equal (current)"].reindex(idx).fillna(0)
cC=pd.read_pickle("ext/b48_core.pkl")["BOOST 3x legs cap 2.5"].reindex(idx).fillna(0)
for vn,core,f3 in [("B",cB,False),("C",cC,True)]:
    ex,u=us_reserve(f3)
    core2=core+sp.astype(float)*ex          # core cash runs the same dip trades as a reserve of its own size
    for nm,cc in [("current",core),("+ core cash trades dips during oil spikes",core2)]:
        rr,_=mixr([cc,btc,cash+ex],[0.6,0.25,0.15],"band5")
        x=m2(rr,"2015","2020"); y=m2(rr,"2021","2026-11"); z=m2(rr,"2015","2026-11")
        print(f"{vn}: {nm:42s} 2015-20 {x[0]:5.1%}/DD{x[1]:3.0%}  2021-26 {y[0]:5.1%}/DD{y[1]:3.0%}  2015-26 {z[0]:5.1%}/DD{z[1]:3.0%}",flush=True)
