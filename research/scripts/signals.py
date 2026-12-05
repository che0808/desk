"""Current target allocation for the machine + oil filter.

Run from research/ after update_prices.py, lt_suite.py, lib_build.py and ultimate.py:
    python3 scripts/signals.py
Prints stream weights (as % of the account), leverage, oil-filter status and recent performance.
Information only; it never places trades.

NOMARGIN=1 python3 scripts/signals.py  -> no-margin version (README batch 13-14): 60% core / 25% BTC trend / 15% dip reserve,
core capital capped at 100% of its sleeve, liquid 2x funds instead of 1x where the backtest did so, ticker-level holdings.
"""
import sys, io, contextlib
import numpy as np, pandas as pd

sys.path.insert(0, "scripts")
with contextlib.redirect_stdout(io.StringIO()):
    exec(open("scripts/ultimate.py").read().split("start=M.index.get_loc")[0])  # M, Mc, N
today = pd.Timestamp.today().normalize()
# use completed months only for decisions
Mf = M[M.index < today.to_period("M").to_timestamp()] if M.index[-1] >= today else M
t = Mf.index[-1]
live1 = [c for c in N if pd.notna(Mf[c].iloc[-1])]
# batches 31-32: top-5 by 12-month return (better than 3 months for both the margin core and SIMPLE, 2002-13 and 2014-26)
live12 = [c for c in N if Mf[c].iloc[-12:].notna().all()]
# batch 134: rank exactly as the backtest does: return over the last 252 trading days of each stream AS HELD (2x/3x funds in the
# no-margin versions, 3x streams in 2x funds), through the latest close. The old rule (12 completed months of the plain streams) matched
# the backtest's picks only ~3 of 5 (B) / ~2.5 of 5 (C) and tested slightly worse (README batch 134).
import os as _os0
from stream_holdings import top5_held
top5 = top5_held(L, cs, nomargin=_os0.environ.get("NOMARGIN") == "1", boost=_os0.environ.get("BOOST") == "1")
w = pd.Series(0.0, index=N)
w[live1] += 0.5 / len(live1)
w[top5.index] += 0.5 / 5

# vol target: machine (0.5 EW + 0.5 top5) monthly returns over the last 12 completed months
R = pd.read_pickle("ext/ultimate_R.pkl")
m = (0.5 * R["EW all"] + 0.5 * R["top5 by 3m"]).dropna()
h = m[m.index <= t].iloc[-12:]
Lvt = min(2.0, 0.30 / (h.std() * 12 ** 0.5))

# oil filter: monthly WTI, 2-month publication lag, decision for next month (same as the backtest)
o = pd.to_numeric(pd.read_csv("https://fred.stlouisfed.org/graph/fredgraph.csv?id=WTISPLC", index_col=0, parse_dates=True).iloc[:, 0], errors="coerce")
o = o.resample("ME").last().ffill()
oil_m = t - pd.offsets.MonthEnd(2)
yoy = o[:oil_m].iloc[-1] / o[:oil_m].iloc[-13] - 1
latest_yoy = o.iloc[-1] / o.iloc[-13] - 1
try:
    od = pd.to_numeric(pd.read_csv("https://fred.stlouisfed.org/graph/fredgraph.csv?id=DCOILWTICO", index_col=0, parse_dates=True).iloc[:, 0], errors="coerce").dropna()
    d_yoy = od.iloc[-1] / od[: od.index[-1] - pd.DateOffset(years=1)].iloc[-1] - 1
    d_txt = f"{d_yoy:+.0%} (daily WTI {od.index[-1].date()})"
except Exception:
    d_txt = "n/a"
spike = yoy > 0.25
import os
def btc_safeguard(bt):
    """Batch 28/30: if the BTC trend sleeve's trailing 3-year return is below T-bills, its share moves into the core."""
    bw = sum((bt > bt.rolling(n).mean()).astype(float) for n in (20, 50, 100)) / 3
    sl = (1 + bw.shift(1) * bt.pct_change() + (1 - bw.shift(1)) * 0.037 / 365 - bw.diff().abs() * 0.0005).iloc[-1095:].prod() - 1
    tb3 = (1 + 0.037) ** 3 - 1
    return sl, tb3, sl < tb3


LEV = float(os.environ.get('LEV', '1.5'))  # best return/drawdown setup (see README): 2x funds, total exposure cap 2.5x, breaker -25% in 20 days, 30% BTC trend sleeve
overlay = 0.0 if spike else LEV
# batch 133: apply the margin core's 2.5x exposure cap exactly as the backtest does (tr4/sim effcap=2.5): leverage inside the funds counts,
# 3x streams are held in 2x funds (emb2 in crash_m_v7.py: 3x -> 2, 2x -> 2, vol-target 1.5, else 1). Before this fix the printout skipped the cap.
ev = pd.Series({c: (2.0 if ("3x" in c or "HFEA" in c or "2x" in c) else 1.5 if "vol-target" in c else 1.0) for c in w.index})
cap_m = 2.5 / max(float((w * ev).sum()), 1e-9)
tot_m = 0.0 if spike else min(Lvt * LEV, cap_m)
final = w * tot_m
final = final[final > 0.0005].sort_values(ascending=False)

print(f"Decision as of {t.date()} for next month")
print(f"Oil filter: WTI {oil_m.strftime('%b %Y')} vs a year earlier {yoy:+.0%} -> {'SPIKE: hold CASH' if spike else f'calm: run system at {LEV}x'}")
if spike:
    print("  -> Oil exit applies to ALL tranches at once: sell the whole core now, don't wait for each tranche's turn.")
print("Circuit breaker: if the core drops more than 25% within 20 trading days, move the core to cash until its next rebalance. Check daily near the close.")
print(f"  early warning: latest monthly {o.index[-1].strftime('%b %Y')} {latest_yoy:+.0%}; latest daily {d_txt}")
print(f"Vol-target leverage {Lvt:.2f}x x overlay {overlay}x = {Lvt*overlay:.2f}x; exposure cap 2.5x incl. leverage inside funds allows {cap_m:.2f}x -> core invested {tot_m:.2f}x of the core sleeve")
print("Top-5 strategies by trailing 252-day return as held (batch 134):", ", ".join(f"{k} ({v:+.0%})" for k, v in top5.items()))
print("\nVersion A core targets, as % of the CORE SLEEVE (>100% = leverage). The core is 70% of a Version A account (100% if the BTC safeguard is off),\n"
      "so multiply by 0.7 to get % of the account. 3x streams are held in 2x funds at the same capital (batch 16):")
for k, v in final.items():
    print(f"  {v:7.1%}  {k}")
print(f"  {final.sum():7.1%}  TOTAL")
u = pd.read_pickle("ext/ult2.pkl")["vt30"]
print(f"\nMachine (vt30, before oil/1.5x) last months: " + " ".join(f"{i.strftime('%b')}:{x:+.1%}" for i, x in u.iloc[-4:].items()))
if os.environ.get("NOMARGIN") != "1":
    try:
        import json as _j, urllib.request as _u
        _d = _j.load(_u.urlopen(_u.Request("https://query1.finance.yahoo.com/v8/finance/chart/BTC-USD?range=5y&interval=1d",
                     headers={"User-Agent": "Mozilla/5.0"}), timeout=30))["chart"]["result"][0]
        _bt = pd.Series(_d["indicators"]["quote"][0]["close"], index=pd.to_datetime(_d["timestamp"], unit="s").normalize()).dropna()
        _sl, _tb3, _off = btc_safeguard(_bt)
        _fr = sum(float(_bt.iloc[-1] > _bt.iloc[-n:].mean()) for n in (20, 50, 100)) / 3
        print(f"\nVersion A sleeves: BTC safeguard (batch 30): trend sleeve trailing 3-yr {_sl:+.0%} vs T-bills {_tb3:+.0%} -> "
              + ("OFF: run 100% core / 0% BTC" if _off else f"ON: 70% core / 30% BTC trend sleeve; BTC above {int(_fr*3)}/3 of its 20/50/100-day averages -> {_fr*0.3:.0%} of account in IBIT/FBTC, rest T-bills"))
    except Exception as _e:
        print("BTC safeguard check failed:", _e)


NOMARGIN = os.environ.get("NOMARGIN") == "1"
if NOMARGIN:
    import json, urllib.request
    from stream_holdings import holdings, to_tickers, DAILY, emb_nm
    BOOST = os.environ.get("BOOST") == "1"   # batch 15: 3x funds for SPY/QQQ streams; +~1.5%/yr, bigger loss on a one-day crash
    exec(open("scripts/lt_engine.py").read().split("DIV =")[0])  # C = latest closes
    def ybars(sym, rng="1y"):
        d = json.load(urllib.request.urlopen(urllib.request.Request(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range={rng}&interval=1d",
                      headers={"User-Agent": "Mozilla/5.0"}), timeout=30))["chart"]["result"][0]
        return pd.Series(d["indicators"]["quote"][0]["close"], index=pd.to_datetime(d["timestamp"], unit="s").normalize()).dropna()
    SIMPLE = os.environ.get("SIMPLE") == "1"
    # batch 114: Version C (SIMPLE + BOOST) uses a 20% dip reserve (55/25/20); B and the full no-margin version keep 60/25/15
    CORE_W, BTC_W, DIP_W = (0.55, 0.25, 0.20) if (SIMPLE and BOOST) else (0.60, 0.25, 0.15)
    gb = ybars("GBTC"); bt = ybars("BTC-USD", "5y")
    H, t_px, t_me = holdings(C, gb)
    # SIMPLE (batch 20): top-5 streams (10% each) + SPY & QQQ 200d trend (25% each), ~8 tickers
    if SIMPLE:
        w = pd.Series(0.0, index=N); w[top5.index] += 0.1
        w["SPY 1x + 200d trend"] += 0.25; w["QQQ 1x + 200d trend"] += 0.25
    emb_w = sum(w[c] * emb_nm(c, BOOST) for c in w.index)
    # batch 135: B/C size the core with the vol target of their OWN core mix, exactly as the backtest sim (stream_holdings.core_lvt);
    # it only bites after violent years (C: about 1 month in 20, e.g. 2010 and late 2020), otherwise the 100% limit or the cap decides.
    if SIMPLE:
        from stream_holdings import core_lvt
        Lvt_nm, core_vol = core_lvt(L, cs, BOOST)
    else:
        Lvt_nm, core_vol = Lvt, float("nan")
    tot_nm = 0.0 if spike else min(Lvt_nm * LEV, 1.0, (2.5 if BOOST else 2.0) / max(emb_w, 1e-9))  # no margin: capital <= 100% of sleeve
    sw = (w * tot_nm * CORE_W)[lambda x: x > 0]               # stream -> fraction of ACCOUNT
    tk = to_tickers(H, sw.to_dict(), BOOST)
    btc_frac = sum(float(bt.iloc[-1] > bt.iloc[-n:].mean()) for n in (20, 50, 100)) / 3
    sl, tb3, btc_off = btc_safeguard(bt)
    if btc_off:
        CORE_W, BTC_W = CORE_W + BTC_W, 0.0
        sw = (w * tot_nm * CORE_W)[lambda x: x > 0]; tk = to_tickers(H, sw.to_dict(), BOOST)
    print(f"\n=== NO-MARGIN VERSION{' + BOOST (3x funds for SPY/QQQ)' if BOOST else ''}{' SIMPLE (top-5 + SPY/QQQ trend)' if SIMPLE else ''} ({CORE_W:.0%} core / {BTC_W:.0%} BTC trend / {DIP_W:.0%} dip reserve) ===")
    print(f"Strategy positions as of close {t_px.date()} (month-end rules use {t_me.date()}). Core sleeve invested: {tot_nm:.0%} of its {CORE_W:.0%}.")
    print(f"  sizing: vol target {Lvt_nm:.2f}x x {LEV} = {Lvt_nm*LEV:.2f}x{f' (own core vol {core_vol:.0%})' if SIMPLE else ''}; exposure cap allows "
          f"{(2.5 if BOOST else 2.0) / max(emb_w, 1e-9):.2f}x; never above 1.00x of the sleeve{' (oil spike: 0)' if spike else ''}")
    if spike: print(f"  Oil spike -> the whole core sleeve ({CORE_W:.0%} of account) sits in T-bills / a money-market fund.")
    print("Core holdings (% of whole account):")
    for k, v in tk.items(): print(f"  {v:6.1%}  {k}")
    core_cash = CORE_W - sum(tk.values())
    print(f"  {core_cash:6.1%}  T-bills / money market (core's uninvested part)")
    daily = [s for s in sw.index if s in DAILY]
    if daily: print("  Daily-rule streams in the mix (re-check these each day):", ", ".join(daily))
    print(f"BTC safeguard: trend sleeve trailing 3-yr {sl:+.0%} vs T-bills {tb3:+.0%} -> {'OFF: its 25% moved into the core' if btc_off else 'ON'}")
    print(f"BTC trend sleeve: price above {int(btc_frac*3)}/3 of its 20/50/100-day averages -> hold {btc_frac*BTC_W:.1%} of account in bitcoin "
          f"(spot BTC or a spot bitcoin ETF), {(1-btc_frac)*BTC_W:.1%} in T-bills. Check daily.")
    print(f"Dip reserve: {DIP_W:.0%} of account in T-bills; when the dip check below fires, move it into {'UPRO' if BOOST else 'SSO'} (rule A/C) or {'TQQQ' if BOOST else 'QLD'} (rule B), "
          f"at most the whole reserve (= {DIP_W*(3 if BOOST else 2):.0%} SPY/QQQ exposure).")
    print("Liquid 2x funds only (SSO QLD UGL UWM URE ROM UYG DIG RXL UCC); thin ones (UBT UST EFO EET UXI UGE UPW UYM) replaced by the 1x fund. Use limit orders.")
    if os.environ.get("TARGETS_OUT"):  # batch 132: machine-readable targets for scripts/paper_log.py (forward paper test)
        with open(os.environ["TARGETS_OUT"], "w") as _f:
            json.dump({"asof": str(t_px.date()), "simple": SIMPLE, "boost": BOOST, "spike": bool(spike), "btc_safeguard_off": bool(btc_off),
                       "core": {k: float(v) for k, v in tk.items()}, "core_w": CORE_W, "btc_w": BTC_W, "dip_w": DIP_W}, _f, indent=1)
        print(f"Targets written to {os.environ['TARGETS_OUT']}")

# Dip-buy add-on: see scripts/dip_signals.py (run daily at ~3:45pm ET). Summary of where SPY/QQQ stand:
import subprocess
print("\n--- Dip add-on (run scripts/dip_signals.py daily near the close) ---")
subprocess.run(["python3", "scripts/dip_signals.py"])
