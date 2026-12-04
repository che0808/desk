exec(open("old.py").read().split("decades=")[0])
decades=[("1930","1949"),("1950","1969"),("1970","1989"),("1990","2009"),("2010","2026")]
c=G.close; r=c.pct_change()
def gate(pos,rr,yrs):
    held=pos.shift(1)>0; ex=(rr-rr.rolling(252).mean()).where(held,0.0)  # excess on held days
    trail=ex.rolling(252*yrs,min_periods=252).sum()  # trailing total excess earned by the rule
    return pos.where(trail.shift(1)>0,0)
for nm,pos,src,rr in [("A RSI2 (S&P)",posA(c),G,r),("C Monday-down (S&P)",posC(c),G,r),("B IBS (S&P, from 1962)",posB(G),G,r)]:
    for yrs in [2,3]:
        g=gate(pos,rr,yrs)
        line=[]
        for a,b in decades:
            x=rr[a:b]
            for p_,lab in [(pos,"raw"),(g,"gated")]:
                m=(p_.shift(1)>0)[a:b]
                if m.sum()<10: line.append(f"{lab} n/a"); continue
                line.append(f"{lab} {((x[m]-x.mean()).sum()*1e2/ ((len(x))/252)):+.1f}%/yr")
        print(f"{nm:24s} off-switch {yrs}y: "+" | ".join(f"{decades[i//2][0][2:]}-{decades[i//2][1][2:]} {line[i]}, {line[i+1]}" for i in range(0,len(line),2)))
