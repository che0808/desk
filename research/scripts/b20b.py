import pandas as pd, numpy as np, os
os.chdir("/home/user/desk/research"); exec(open("scripts/lt_engine.py").read()); os.chdir("/tmp/claude-0/-home-user-desk/655ed459-1807-5439-b640-2b30040c4b8f/scratchpad")
Y=pd.read_csv("ext/yf/more.csv",index_col=0,parse_dates=True); p=Y["BTC-USD"].dropna()
c=cash.reindex(p.index).ffill().fillna(0.0001)*252/365   # crypto trades 7 days: daily T-bill accrual per calendar day
r=p.pct_change().fillna(0)
def sleeve(mode):
    ma={n:p.rolling(n).mean() for n in (20,50,100)}; st={n:0.0 for n in ma}; W=[]
    for i,t in enumerate(p.index):
        for n in ma:
            if np.isnan(ma[n].iloc[i]): continue
            x=p.iloc[i]/ma[n].iloc[i]
            if mode.startswith("band"): k=float(mode[4:] or 2)/100; st[n]=1.0 if x>1+k else (0.0 if x<1-k else st[n])
            elif mode=="weekly":
                if t.dayofweek==4: st[n]=float(x>1)
            else: st[n]=float(x>1)
        W.append(sum(st.values())/3)
    w=pd.Series(W,index=p.index)
    ret=w.shift(1)*r+(1-w.shift(1))*c-w.diff().abs().fillna(0)*0.002
    return ret, (w.diff().abs()>0)
for mode in ["daily (current)","band1","band","band3","band5"]:
    ret,ch=sleeve(mode.split()[0])
    out=[]
    for a,b in [("2015","2020"),("2021","2026-11")]:
        x=ret[a:b]; e=(1+x).cumprod(); y=len(x)/365; out.append((e.iloc[-1]**(1/y)-1,(1-e/e.cummax()).max(),ch[a:b].sum()/y))
    print(f"BTC sleeve {mode:16s} 2015-20 {out[0][0]:6.1%}/DD{out[0][1]:3.0%} ({out[0][2]:.0f} changes/yr)   2021-26 {out[1][0]:6.1%}/DD{out[1][1]:3.0%} ({out[1][2]:.0f}/yr)")
