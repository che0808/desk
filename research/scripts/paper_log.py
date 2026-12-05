"""Forward paper test (batch 132): hypothetical $10,000 per version, following each week's targets with real closing prices.

Weekly use, from research/ (after update_prices.py etc.):
    SIMPLE=1 NOMARGIN=1          TARGETS_OUT=data/targets_B.json python3 scripts/signals.py
    SIMPLE=1 NOMARGIN=1 BOOST=1  TARGETS_OUT=data/targets_C.json python3 scripts/signals.py
    NOMARGIN=1                   TARGETS_OUT=data/targets_F.json python3 scripts/signals.py
    python3 scripts/paper_log.py
Files:
    data/paper_targets.jsonl  every week's targets per version (append-only; the whole paper account is recomputed from it each run)
    data/paper_log.csv        one row per version per run (append-only; never edit past rows)
Model (the same rules as the backtest, simplified where noted):
  - Start 2026-12-07 (PAPER_START). New targets take effect at the close of the first trading day after their 'asof' date
    (the weekly run is on Sunday, so you trade at Monday's close). Before the first targets take effect, the account is cash.
  - Core sleeve: the target tickers (fractions of the account) bought at that close and held (they drift) until the next targets;
    the core is re-set fully each week (the live 4-tranche rotation is not modelled; batch 128 found it makes little difference).
  - BTC sleeve: each NYSE day at the close, invested share = fraction of BTC's 20/50/100-day averages (BTC-USD closes) that the
    price is above; invested money follows IBIT. Rest in T-bills.
  - Dip reserve: rules A (SPY RSI2<10 above 200-day, exit above 5-day avg), B (QQQ IBS<0.2, 1 day), C (Monday down, to Tuesday), each
    gated by the 3-year off-switch, decided at the close; the whole reserve goes in (split if two fire) in SSO/QLD (B, FULL) or
    UPRO/TQQQ (C). Calendar trades are NOT included (optional extras).
  - Sleeves re-set to their weights at a month-end close only if one is more than 5 points off (batch 30), or when the BTC
    safeguard changes the weights.
  - Idle cash earns the 13-week T-bill (^IRX). Costs: 2bp per side on every dollar traded.
  - Not modelled: the daily circuit breaker (check it yourself), intraday prices, taxes. Version A (margin) is not covered.
  - SPY buy-and-hold from the same first close, for comparison.
Information only; it never places trades.
"""
import json, os, sys, urllib.request
import numpy as np, pandas as pd

START = pd.Timestamp(os.environ.get("PAPER_START", "2026-12-07"))
DATA = os.environ.get("PAPER_DIR", "data")
TGT = os.path.join(DATA, "paper_targets.jsonl"); LOG = os.path.join(DATA, "paper_log.csv")
COST = 0.0002
VERSIONS = {"B": "targets_B.json", "C": "targets_C.json", "FULL": "targets_F.json"}
UA = {"User-Agent": "Mozilla/5.0"}


def yahoo(sym, rng="5y"):
    d = json.load(urllib.request.urlopen(urllib.request.Request(
        f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range={rng}&interval=1d", headers=UA), timeout=30))["chart"]["result"][0]
    q = d["indicators"]["quote"][0]; ix = pd.to_datetime(d["timestamp"], unit="s").normalize()
    adj = (d["indicators"].get("adjclose") or [{}])[0].get("adjclose") or q["close"]
    df = pd.DataFrame({"open": q["open"], "high": q["high"], "low": q["low"], "close": q["close"], "adj": adj}, index=ix)
    return df[~df.index.duplicated(keep="last")].dropna(subset=["close"])


# ---- 1. record this week's targets (append-only, one record per version and asof date) ----
os.makedirs(DATA, exist_ok=True)
hist = [json.loads(l) for l in open(TGT)] if os.path.exists(TGT) else []
for v, fn in VERSIONS.items():
    p = os.path.join(DATA, fn)
    if not os.path.exists(p): continue
    t = json.load(open(p)); t["version"] = v
    if any(h["version"] == v and h["asof"] == t["asof"] for h in hist): continue
    t["logged"] = str(pd.Timestamp.today().date()); hist.append(t)
    with open(TGT, "a") as f: f.write(json.dumps(t) + "\n")
if not hist: sys.exit("no targets recorded yet")

# ---- 2. prices ----
spy = yahoo("SPY"); qqq = yahoo("QQQ"); days = spy.index
tick = {"IBIT", "SSO", "QLD", "UPRO", "TQQQ"} | {k for h in hist for k in h["core"]}
PX = {s: spy if s == "SPY" else qqq if s == "QQQ" else yahoo(s) for s in tick | {"SPY", "QQQ"}}
ADJ = pd.DataFrame({s: PX[s]["adj"] for s in PX}).reindex(days).ffill()
RET = ADJ.pct_change().fillna(0.0)
irx = yahoo("^IRX")["close"].reindex(days).ffill().bfill() / 100
TB = (1 + irx) ** (1 / 252) - 1
btc = yahoo("BTC-USD")["close"]
score = (sum((btc > btc.rolling(n).mean()).astype(float) for n in (20, 50, 100)) / 3).reindex(days, method="ffill").fillna(0.0)

# dip rules on SPY / QQQ closes (same as scripts/dip_signals.py and the backtest's 3-year off-switch, batches 30, 112)
def rsi2(p):
    d = p.diff(); up = d.clip(lower=0).ewm(alpha=1/2).mean(); dn = (-d.clip(upper=0)).ewm(alpha=1/2).mean(); return 100 - 100 / (1 + up / dn)
def gate(pos, p, yrs=3):
    r = p.pct_change(); ex = (r - r.rolling(252).mean()).where(pos.shift(1) > 0, 0.0)
    return pos.where(ex.rolling(252 * yrs, min_periods=252).sum().shift(1) > 0, 0.0)
ps = spy["close"]; pq = qqq["close"].reindex(days)
ent = (rsi2(ps) < 10) & (ps > ps.rolling(200).mean()); ma5 = ps.rolling(5).mean(); a = np.zeros(len(ps)); inn = False
for i in range(len(ps)):
    if inn and ps.iloc[i] > ma5.iloc[i]: inn = False
    elif not inn and ent.iloc[i]: inn = True
    a[i] = inn
pA = gate(pd.Series(a, index=days), ps)
q = qqq.reindex(days); pB = gate(((q.close - q.low) / (q.high - q.low) < 0.2).astype(float).fillna(0.0), pq)
pC = gate(pd.Series(((days.dayofweek == 0) & (ps.diff() < 0)).astype(float), index=days), ps)

# ---- 3. simulate each version from START ----
def eff_day(asof):
    later = days[days > pd.Timestamp(asof)]
    return later[0] if len(later) else None

def simulate(v):
    recs = sorted([h for h in hist if h["version"] == v], key=lambda h: h["asof"])
    sched = {}
    for h in recs:
        e = eff_day(h["asof"])
        if e is not None: sched[max(e, START)] = h          # a later record for the same day replaces an earlier one
    run = days[days >= START]
    if not len(sched) or not len(run): return None
    first = min(sched)
    run = run[run >= first]
    boost = recs[-1]["boost"]; fA, fB = ("UPRO", "TQQQ") if boost else ("SSO", "QLD")
    core, cash_core, btc_in, btc_cash, dip, dip_cash = {}, 0.0, 0.0, 0.0, {}, 0.0
    W = None; out = []; spy0 = None; month = run.to_period("M")
    for k, t in enumerate(run):
        if k > 0:   # returns from the previous close to this close
            core = {s: x * (1 + RET.at[t, s]) for s, x in core.items()}; cash_core *= 1 + TB[t]
            btc_in *= 1 + RET.at[t, "IBIT"]; btc_cash *= 1 + TB[t]
            dip = {s: x * (1 + RET.at[t, s]) for s, x in dip.items()}; dip_cash *= 1 + TB[t]
        Vc = sum(core.values()) + cash_core; Vb = btc_in + btc_cash; Vd = sum(dip.values()) + dip_cash
        tot = (Vc + Vb + Vd) if k > 0 else 10000.0
        traded = 0.0
        new = sched.get(t)
        month_end = k + 1 < len(run) and month[k + 1] != month[k]
        if new is not None:
            Wn = (new["core_w"], new["btc_w"], new["dip_w"])
            if W is None or Wn != W or (k > 0 and max(abs(x / tot - w) for x, w in zip((Vc, Vb, Vd), Wn)) > 0.05 and month_end):
                W = Wn; Vc, Vb, Vd = (tot * w for w in W)
            tgt = {s: Vc * f / new["core_w"] if new["core_w"] else 0.0 for s, f in new["core"].items()}
            traded += sum(abs(tgt.get(s, 0) - core.get(s, 0)) for s in set(tgt) | set(core))
            core = tgt; cash_core = Vc - sum(tgt.values())
        elif W is not None and month_end and max(abs(x / tot - w) for x, w in zip((Vc, Vb, Vd), W)) > 0.05:
            sc = W[0] * tot / Vc if Vc else 0.0
            new_core = {s: x * sc for s, x in core.items()}; traded += sum(abs(new_core[s] - core[s]) for s in core)
            core = new_core; cash_core *= sc; Vb, Vd = W[1] * tot, W[2] * tot
        # BTC sleeve, re-set daily to the trend score
        b_t = score[t] * Vb; traded += abs(b_t - btc_in); btc_in, btc_cash = b_t, Vb - b_t
        # dip reserve, decided at this close
        e = {"A": pA[t], "B": pB[t], "C": pC[t]}; s_ = sum(e.values()); scl = min(1.0, 1.0 / s_) if s_ > 0 else 0.0
        want = {fA: (e["A"] + e["C"]) * scl * Vd, fB: e["B"] * scl * Vd}
        traded += sum(abs(want.get(s, 0) - dip.get(s, 0)) for s in set(want) | set(dip))
        dip = {s: x for s, x in want.items() if x > 0}; dip_cash = Vd - sum(dip.values())
        cost = traded * COST; cash_core -= cost * (W[0] if W else 1); btc_cash -= cost * (W[1] if W else 0); dip_cash -= cost * (W[2] if W else 0)
        val = sum(core.values()) + cash_core + btc_in + btc_cash + sum(dip.values()) + dip_cash
        spy0 = spy0 or ADJ.at[t, "SPY"]
        out.append((t, val, 10000 * ADJ.at[t, "SPY"] / spy0, sum(core.values()) / val, btc_in / val, sum(dip.values()) / val))
    return pd.DataFrame(out, columns=["date", "value", "spy", "core_inv", "btc_inv", "dip_inv"]).set_index("date")

# ---- 4. log and report ----
old = pd.read_csv(LOG) if os.path.exists(LOG) else pd.DataFrame(columns=["run_date", "version", "asof", "value", "spy_value"])
rows = []
print(f"Forward paper test, hypothetical $10,000 per version from {START.date()} (backtest rules, real closes; calendar trades and breaker not modelled)")
for v in VERSIONS:
    s = simulate(v)
    if s is None or s.empty:
        print(f"  {v}: not started yet (first targets take effect at the close of the first trading day on/after {START.date()})"); continue
    last = s.iloc[-1]; asof = str(s.index[-1].date())
    wk = s[s.index <= s.index[-1] - pd.Timedelta(days=7)]
    wret = last.value / wk.value.iloc[-1] - 1 if len(wk) else last.value / 10000 - 1
    print(f"  {v:4s} as of {asof}: ${last.value:,.0f} ({last.value/10000-1:+.1%} since start; {wret:+.1%} last week)  SPY ${last.spy:,.0f} ({last.spy/10000-1:+.1%})"
          f"  | now invested: core {last.core_inv:.0%}, BTC {last.btc_inv:.0%}, dip {last.dip_inv:.0%}")
    if not ((old["version"] == v) & (old["asof"] == asof)).any():
        rows.append({"run_date": str(pd.Timestamp.today().date()), "version": v, "asof": asof, "value": round(last.value, 2), "spy_value": round(last.spy, 2)})
if rows:
    pd.concat([old, pd.DataFrame(rows)], ignore_index=True).to_csv(LOG, index=False)
    print(f"Appended {len(rows)} row(s) to {LOG}")
