exec(open("scripts/drift.py").read().split('s=realistic(); print')[0])
for nm,kw in [("1.0x + oil",{"lev":1.0}),("0.75x + oil",{"lev":0.75}),("1.5x + oil (month-end exact)",{})]:
    out=[]
    for o in range(-10,11,2):
        s=realistic(reb=[min(n-2,max(261,i+o)) for i in me],**kw)["2002":"2026-11"]
        yr=(1+s).groupby(s.index.year).prod()-1
        eq=1.0; carry=0.0
        for g in yr.values:   # nearly all gains short-term (monthly turnover): tax 30% of net gains, losses carried forward
            gain=eq*g; taxable=max(0.0,gain+carry); carry=min(0.0,gain+carry); eq=eq+gain-0.30*taxable
        pre=(1+s).prod()**(252/len(s))-1; post=eq**(1/len(yr))-1; out.append((pre,post))
    a=np.array(out); print(f"{nm:30s} pre-tax median {np.median(a[:,0]):5.1%} | after 30% short-term tax {np.median(a[:,1]):5.1%} | in a Roth IRA (no tax): {np.median(a[:,0]):5.1%}")
