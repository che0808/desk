"""Monthly SPY cash-secured put-writing, Jan 2023 - Nov 2026 (47 months, real option closes).
Sell 1 put at the close on the prior monthly expiry (~4-5 weeks out), hold to expiry, settle at SPY close.
Strikes: ATM (nearest $1) and ~5% OTM. Slippage 0.03/share at entry + $0.65 commission. Collateral = strike
earns T-bill (4.5%/yr assumed; shown also without). Compared with SPY buy & hold over the same months."""
import json, glob, numpy as np, pandas as pd
TR = "/root/.claude/projects/-home-user-desk/655ed459-1807-5439-b640-2b30040c4b8f/tool-results/"
px = {}
for f in glob.glob(TR + "mcp-agent-get_option_historicals-17963118*.txt"):
    for r in json.load(open(f))["data"]["results"]:
        px[r["instrument_id"]] = {b["begins_at"][:10]: float(b["close_price"]) for b in r["bars"] if not b.get("interpolated")}
# last batch came back inline: entry closes
px.update({"2178e695-0d7e-40bb-9835-4d370aa0b7f7": {"2026-09-18": 8.72}, "11acaa42-e482-4760-97bd-fddd223b1a01": {"2026-09-18": 2.19},
           "b471dabb-50cf-4581-a415-87fde9633ede": {"2026-10-16": 12.65}, "aeb8b154-980b-4cb6-97d8-eb71256b7291": {"2026-10-16": 5.00}})
ids = pd.read_csv("data/put_ids.csv"); plan = pd.read_csv("data/putwrite_plan.csv").set_index("exp")
day = pd.read_csv("data/day.csv"); spy = day[day.symbol == "SPY"].assign(d=lambda x: x.t.str[:10]).set_index("d").c
rows = []
for r in ids.itertuples():
    e = plan.loc[r.exp]; kind = "ATM" if r.strike == e.atm else "5% OTM"
    prem = px.get(r.id, {}).get(e.entry)
    if prem is None: print("missing entry price", r.exp, r.strike); continue
    S0, ST = e.S, spy[r.exp]
    days = (pd.Timestamp(r.exp) - pd.Timestamp(e.entry)).days
    pnl = prem - 0.03 - 0.0065 - max(r.strike - ST, 0)
    rows.append(dict(exp=r.exp, kind=kind, K=r.strike, prem=prem, S0=S0, ST=ST, ret=pnl / r.strike, tbill=0.045 * days / 365,
                     spy=ST / S0 - 1, prem_pct=prem / r.strike))
D = pd.DataFrame(rows)
def stats(x, label):
    eq = (1 + x).cumprod(); yrs = len(x) / 12
    print(f"  {label:<38} CAGR {eq.iloc[-1]**(1/yrs)-1:6.1%}  worst month {x.min():6.1%}  MaxDD {(1-eq/eq.cummax()).max():5.1%}  "
          f"Sharpe {x.mean()/x.std()*np.sqrt(12):.2f}  win {(x>0).mean():.0%}")
for k in ["ATM", "5% OTM"]:
    d = D[D.kind == k].sort_values("exp").reset_index(drop=True)
    print(f"\n{k} puts: avg premium {d.prem_pct.mean():.2%} of strike per month, assigned (finished ITM) {(d.ST<d.K).mean():.0%} of months")
    stats(d.ret, "put-write, no interest on cash")
    stats(d.ret + d.tbill, "put-write + T-bill on collateral")
    stats(d.spy, "SPY price only, same months")
    for y in ["2023", "2024", "2025", "2026"]:
        m = d.exp.str[:4] == y
        print(f"     {y}: put-write+tbill {((1+d.ret[m]+d.tbill[m]).prod()-1):+6.1%}   SPY {((1+d.spy[m]).prod()-1):+6.1%}")
    worst = d.nsmallest(3, "ret")[["exp", "K", "prem", "ST", "ret", "spy"]]
    print("     worst months:\n" + worst.to_string(index=False))
# implied vs realized: is the premium "rich"?
a = D[D.kind == "ATM"]
print(f"\nATM premium vs what the put actually paid out: avg collected {a.prem.mean():.2f}, avg payout {np.maximum(a.K-a.ST,0).mean():.2f} "
      f"-> sellers kept {1-np.maximum(a.K-a.ST,0).sum()/a.prem.sum():.0%} of premium")
