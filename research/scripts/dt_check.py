exec(open("dt_test.py").read().split('print("=== A/B')[0])
cols=[s for s in stk if G[s]=="sp600"]
for g in [0.06,0.10]:
    m=gap[cols]<-g
    gross=oc[cols].where(m)
    pt=gross.stack()
    yr=pt.groupby(pt.index.get_level_values(0).year).agg(["mean","median","count"])
    net,_=daily(m,1,oc[cols])
    yr["net_daily_portfolio"]=(1+net).groupby(net.index.year).prod()-1
    print(f"\nsp600 gap down >{g:.0%}: gross avg open->close per trade by year (cost assumed 0.8% round trip)")
    print(yr.round(4).to_string())
