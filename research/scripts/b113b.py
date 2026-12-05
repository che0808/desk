exec(open("scripts/b113.py").read().split("print(f\"reserve alone")[0])
RESd={L:rfg+e*((L*mk-(L-1)*rfg-0.0095/252)-rfg)-e.diff().abs().fillna(0)*0.0004 for L in (2,3)}
for nm,L in [("B",2),("C",3)]:
    s=leg(spx,L,L); q=leg(ndq,L,L).where(ndq.notna()).fillna(s); legS=s.fillna(rf); legQ=q.fillna(legS)
    core=run("simple")["1929":"2026-11"]
    for X in (0.0,0.10):
        for rl,res in [("T-bills+3%",None),("dip rules only",RESd[L]),("dip + calendar",RES[L])]:
            r=acct(core,X,res); b=roll(r,10); b90=b[b.index>="1990"]
            print(f"{nm} X={X:.0%} {rl:15s} 10y med all {b.median():6.1%} | 10y windows starting 1990+: med {b90.median():6.1%} P>=20% {(b90>=0.2).mean():4.0%}",flush=True)
