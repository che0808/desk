exec(open("scripts/dmach.py").read())
me=[dates.get_loc(d) for d in pd.Series(dates,index=dates).groupby(dates.to_period("M")).last() if dates.get_loc(d)>260]
def realistic(k=5,lb=63,ew=0.5,lev=1.5,vt=0.30,dip=None,drop=(),reb=me,cost=0.001,maxlev=3.0):
    cols=[i for i,c in enumerate(D.columns) if c not in drop]; reb=set(reb)
    h=np.zeros(Dv.shape[1]); u=np.zeros(Dv.shape[1]); ucash=1.0; ueq=1.0; loan=0.0; cashpos=1.0; eq=1.0; peak=1.0; out=np.zeros(n); mret=[]; lastm=1.0
    for i in range(1,n):
        r=np.nan_to_num(Dv[i]); h=h*(1+r); u=u*(1+r); ucash*=1+csv[i]; cashpos*=1+csv[i]; loan*=1+csv[i]+0.005/252
        new=h.sum()+cashpos-loan; out[i]=new/eq-1; eq=new; peak=max(peak,eq)
        if eq<=0: out[i:]=0; out[i]=-1; break
        if i in reb:
            un=u.sum()+ucash; mret.append(un/ueq-1) if u.sum()>0 else None
            live=[j for j in cols if avail[i-lb:i,j].all()]
            m=np.prod(1+Dv[i-lb:i,live],axis=0)-1; top=[live[j] for j in np.argsort(-m)[:k]]
            w=np.zeros_like(h); w[live]=ew/len(live); w[top]+=(1-ew)/k
            # vol target from the strategy's own past 12 monthly returns (as in backtest), leverage of the unlevered mix
            pr=np.array(mret[-12:]); s=pr.std()*np.sqrt(12) if len(pr)>=4 else 0
            Lvt=min(2.0,vt/s*(1 if True else 1)) if s>0 else 1.0
            Lvt=Lvt/ (lev if mret and False else 1)
            LL=lev
            if dip is not None and eq/peak-1<-dip[0]: LL=dip[1]
            tot=0.0 if spd[min(i+1,n-1)] else min(maxlev,Lvt*LL)
            u=w.copy(); ucash=1-w.sum(); ueq=1.0
            target=w*eq*tot
            c=np.abs(target-h).sum()*cost
            h=target; loan=max(0.0,target.sum()-eq); cashpos=max(0.0,eq-target.sum())-c
    return pd.Series(out,index=dates)
s=realistic(); print("REALISTIC drift, month-end rebalance, 1.5x + oil:",fmt(s))
for L_ in [1.0,1.25]:
    print(f"REALISTIC {L_}x + oil:                            ",fmt(realistic(lev=L_)))
print("REALISTIC dip>10%: 1.5x->2x:                    ",fmt(realistic(dip=(0.10,2.0))))
print("REALISTIC dip>10%: 1.25x->2x:                   ",fmt(realistic(lev=1.25,dip=(0.10,2.0))))
sm=(1+s).resample("ME").prod()-1; c=(1+sm["2002":]).cumprod(); print("  (same realistic run measured only at month ends: max DD",f"{(1-c/c.cummax()).max():.0%})")
pd.to_pickle(s,"ext/realistic_base.pkl")
