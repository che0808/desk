#!/usr/bin/env python3
"""The strategy lab: one bench that puts any trading idea through brain/investing/STANDARD.md.

  python3 brain/investing/lab.py list                what ideas exist and why they might work
  python3 brain/investing/lab.py run <idea>|all      full trial: gates, verdict, logged forever
  python3 brain/investing/lab.py unseen <idea>       same frozen rule on 1962-2002, years it was never fitted to
  python3 brain/investing/lab.py compare             the existing systems side by side, same risk, by era
  python3 brain/investing/lab.py ledger              every trial ever run here, failures included

An idea (ideas.py) is a reason plus a rule: who is on the other side, why they keep doing it, and
weights decided at the close of day t. The lab does the rest, always the harsh way: trades happen at the NEXT
close, costs are paid, the market's own return is removed, and luck is measured. Reads research/data, never writes it.
"""
import hashlib
import inspect
import json
import math
import sys
from datetime import datetime, timezone
from itertools import combinations
from pathlib import Path
from statistics import NormalDist

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
DATA = HERE.parents[1] / "research" / "data"
LEDGER = HERE / "trials.jsonl"
COST = 0.0005            # per side, per dollar traded
PRIOR_TRIALS = 100       # low end of the independent tries the earlier research estimated for itself (batch 39)
SPLIT = "2014-01-01"
N01 = NormalDist()
# Yearly dividend yields (%) and T-bill rates: same approximations as research/scripts/lt_engine.py.
DIV = dict(SPY=1.8, DIA=2.0, IWM=1.3, QQQ=0.7, XLK=1.0, XLF=2.0, XLE=3.0, XLV=1.6, XLY=1.3, XLP=2.6, XLI=1.9, XLU=3.3,
           XLB=2.0, EFA=2.8, EEM=2.2, TLT=3.0, IEF=2.3, AGG=2.8, SHY=1.6, VNQ=4.0, DBC=0.5)
TB = dict(zip(range(1999, 2027), [4.7, 5.8, 3.4, 1.6, 1.0, 1.4, 3.2, 4.8, 4.4, 1.4, .15, .14, .05, .09, .06, .03, .05, .32,
                                  .93, 1.94, 2.06, .37, .05, 2.02, 5.07, 4.97, 4.2, 3.7]))


def load():
    P = pd.read_csv(DATA / "long_close_fixed.csv", index_col=0, parse_dates=True)
    return P


def cash_rate(index):
    return pd.Series([TB.get(y, 3.7) / 25200 for y in index.year], index=index)


def total_returns(P):
    R = P.pct_change(fill_method=None)
    for s, y in DIV.items():
        if s in R:
            R[s] += y / 25200
    return R


def calendar(index):
    """Trading day of the month from the start (1..) and from the end (1 = last). Exchanges publish this ahead."""
    end = index[-1] + pd.offsets.MonthEnd(0)
    full = index.append(pd.bdate_range(index[-1] + pd.Timedelta(days=1), end)) if end > index[-1] else index
    s = pd.Series(1, index=full)
    g = s.groupby(full.to_period("M"))
    return pd.DataFrame({"dom": g.cumsum(), "left": g.transform("size") - g.cumsum() + 1}).loc[index]


# ---------- statistics ----------
def alpha_stats(r, F, cash):
    """What is left after removing the market: yearly alpha, Newey-West t, and the leftover daily series."""
    d = pd.concat([r - cash, F.sub(cash, axis=0)], axis=1).dropna()
    y, X = d.iloc[:, 0].to_numpy(), np.column_stack([np.ones(len(d)), d.iloc[:, 1:].to_numpy()])
    XtX = np.linalg.pinv(X.T @ X)
    b = XtX @ X.T @ y
    u = y - X @ b
    Z = X * u[:, None]
    S = Z.T @ Z
    for k in range(1, 11):
        G = Z[k:].T @ Z[:-k]
        S += (1 - k / 11) * (G + G.T)
    se = math.sqrt(max((XtX @ S @ XtX)[0, 0], 1e-30))
    if u.std() < 1e-10:      # an exact multiple of the market: nothing left over to judge
        return b[0] * 252, 0.0, pd.Series(u + b[0], index=d.index)
    return b[0] * 252, b[0] / se, pd.Series(u + b[0], index=d.index)


def deflated(e, trials):
    """Chance the true Sharpe of a daily series is above zero after `trials` tries (Bailey & Lopez de Prado)."""
    e = np.asarray(e)
    T, sd = len(e), e.std()
    if T < 60 or sd < 1e-12:
        return 0.0
    sr, z = e.mean() / sd, (e - e.mean()) / sd
    bar = 0.0
    if trials > 1:
        g = 0.5772156649
        bar = math.sqrt(1 / T) * ((1 - g) * N01.inv_cdf(1 - 1 / trials) + g * N01.inv_cdf(1 - 1 / (trials * math.e)))
    return N01.cdf((sr - bar) * math.sqrt(T - 1) / math.sqrt(max(1 - (z**3).mean() * sr + ((z**4).mean() - 1) / 4 * sr**2, 1e-9)))


def overfit_odds(E, blocks=10):
    """PBO: how often the version that looked best on half the history lands in the bottom half on the rest."""
    if E.shape[1] < 3:
        return float("nan")
    parts = np.array_split(E.to_numpy(), blocks)
    m, v, n = (np.array(x) for x in ([p.mean(0) for p in parts], [(p**2).mean(0) for p in parts], [len(p) for p in parts]))

    def sharpe(ix):
        w = n[ix] / n[ix].sum()
        mu = w @ m[ix]
        return mu / np.sqrt(np.maximum(w @ v[ix] - mu**2, 1e-18))
    bad, combos = 0, list(combinations(range(blocks), blocks // 2))
    for c in combos:
        rest = [i for i in range(blocks) if i not in c]
        out = sharpe(np.array(rest))
        bad += (out < out[int(np.argmax(sharpe(np.array(c))))]).mean() < .5
    return bad / len(combos)


def growth(r):
    eq = (1 + r).cumprod()
    return eq.iloc[-1] ** (252 / len(r)) - 1, (1 - eq / eq.cummax()).max()


# ---------- engine ----------
def play(W, R, cash, delay, cost=COST):
    """Weights decided at close t, traded `delay` closes later; idle money earns T-bills; costs on every change."""
    W = W.reindex(R.index).fillna(0.0)
    held = W.shift(delay).fillna(0.0)
    gross = (held * R[W.columns].fillna(0)).sum(axis=1) + (1 - held.sum(axis=1)) * cash
    return gross - held.diff().abs().sum(axis=1).fillna(0) * cost, held


def peeks(idea, P, cal, params, checks=12):
    """Re-decide past days with the future cut off. Any different decision means the rule saw the future."""
    full = idea.rule(P, cal, **params)
    lo = min(len(P) - 2, 800)
    for i in np.linspace(lo, len(P) - 2, checks).astype(int):
        # Three days in a row at each point, so month and week boundaries get hit too.
        for j in range(i, min(i + 3, len(P) - 1)):
            cut = idea.rule(P.iloc[:j + 1], cal, **params).iloc[-1]
            if not np.allclose(cut.fillna(0), full.iloc[j].fillna(0), atol=1e-9):
                return True
    return False


def trial(idea, P, trials=PRIOR_TRIALS, shuffles=300, seed=7):
    """Every gate for one idea. Returns plain numbers; nothing is judged on how good the chart looks."""
    R, cash, cal = total_returns(P), cash_rate(P.index), calendar(P.index)
    F = pd.DataFrame({k: (R[list(v)].mean(axis=1) if isinstance(v, (list, tuple)) else R[v]) for k, v in idea.market.items()})
    # A rule tied to the calendar is known days ahead, so it can trade at that very close; anything reading prices waits a day.
    delay = 1 if idea.known_ahead else 2
    versions = [idea.params] + [v for v in idea.neighbours if v != idea.params]
    W0 = idea.rule(P, cal, **idea.params)
    used = W0.columns[(W0.fillna(0) != 0).any()]
    start = max([F.dropna().index[0]] + [P[c].first_valid_index() for c in used]) if len(used) else F.dropna().index[0]
    start = P.index[min(P.index.get_loc(start) + idea.warmup, len(P) - 300)]

    def leftovers(params, cost=COST, dly=delay):
        r, held = play(idea.rule(P, cal, **params), R, cash, dly, cost)
        a, t, e = alpha_stats(r[start:], F[start:], cash[start:])
        return a, t, e, r[start:], held[start:]
    a, t, e, r, held = leftovers(idea.params)
    a2 = leftovers(idea.params, cost=2 * COST)[0]
    a_late = leftovers(idea.params, dly=delay + 1)[0]
    runs = [(a, t, e)] + [leftovers(v)[:3] for v in versions[1:]]
    E = pd.concat([x[2] for x in runs], axis=1).dropna()
    # Walk-forward: choose the version on the early years only, judge it on the later years.
    early = [x[2][:SPLIT] for x in runs]
    pick = int(np.argmax([x.mean() / (x.std() + 1e-12) for x in early]))
    late = runs[pick][2][SPLIT:]
    late_t = late.mean() / (late.std() + 1e-12) * math.sqrt(len(late)) if len(late) > 60 else 0.0
    # Same positions, random dates: does the timing beat luck?
    rng, H, Rn, cs = np.random.default_rng(seed), held.to_numpy(), R.loc[held.index, held.columns].fillna(0).to_numpy(), cash[held.index]
    fees = held.diff().abs().sum(axis=1).fillna(0) * COST
    beaten = 0
    for k in rng.integers(60, len(H) - 60, shuffles):
        S = np.roll(H, k, axis=0)
        beaten += alpha_stats(pd.Series((S * Rn).sum(1) + (1 - S.sum(1)) * cs.to_numpy(), index=held.index) - fees,
                              F.loc[held.index], cs)[1] < t
    # Each stretch between position changes is one bet.
    change = (held.diff().abs().sum(axis=1) > 1e-9).cumsum().reindex(e.index)
    bets = e.groupby(change).sum().sort_values()
    trimmed = bets.iloc[: len(bets) - math.ceil(.05 * len(bets))].sum()
    related = {}
    for name, swap in idea.related.items():
        rr, hh = play(idea.rule(P, cal, **{**idea.params, **swap["params"]}), R, cash, delay)
        FF = pd.DataFrame({k: R[list(v)].mean(axis=1) if isinstance(v, (list, tuple)) else R[v] for k, v in swap["market"].items()})
        s = max(FF.dropna().index[0], start)
        related[name] = round(alpha_stats(rr[s:], FF[s:], cash[s:])[0], 4)
    bench = F.iloc[:, 0][start:].fillna(0)
    x, xb = r - cash[start:], bench - cash[start:]
    scaled = cash[start:] + x * (xb.std() / x.std()) if x.std() > 0 else cash[start:]
    trials_now = trials + len(versions)
    pbo = overfit_odds(E)
    near = [v[0] for v in runs[1:]]
    out = dict(
        years=round(len(r) / 252, 1), alpha=a, t=t, alpha_double_cost=a2, alpha_one_day_late=a_late,
        early_alpha=e[:SPLIT].mean() * 252, late_alpha=late.mean() * 252, late_t=late_t,
        deflated=deflated(e, trials_now), deflated_1000=deflated(e, 1000), pbo=pbo,
        beats_random=beaten / shuffles, bets=int(len(bets)), without_best=trimmed, neighbours_ok=float(np.mean([v > 0 for v in near])) if near else 0.0,
        related=related, growth=growth(r)[0], worst_fall=growth(r)[1], bench_growth=growth(bench)[0], bench_fall=growth(bench)[1],
        same_risk_growth=growth(scaled)[0], trials=trials_now, peeks=peeks(idea, P, cal, idea.params))
    out["gates"] = {
        "3 luck-adjusted (deflated Sharpe >= 0.95)": out["deflated"] >= .95,
        "4 strong (t > 3) and not overfit (PBO < 0.2)": t > 3 and (math.isnan(pbo) or pbo < .2),
        "4b beats 95% of random timings": out["beats_random"] >= .95,
        "5 later years, version picked on early years": late_t > 1.64,
        "6 costs doubled": a2 > 0,
        "7 never saw the future": not out["peeks"],
        "8 at least 100 bets": len(bets) >= 100,
        "9 neighbours, relatives, minus best 5% of bets": out["neighbours_ok"] >= .75 and trimmed > 0
        and (not related or np.mean([v > 0 for v in related.values()]) >= .5),
        "10 beats the index at the same risk": out["same_risk_growth"] > out["bench_growth"],
    }
    out["verdict"] = verdict(out["gates"])
    return out


def verdict(gates):
    g = {k.split()[0]: v for k, v in gates.items()}
    if not g["7"]:
        return "Broken test (it saw the future)"
    if not all(g[k] for k in ("3", "4", "4b", "5", "6", "10")):
        return "Noise"
    return "Lead (unproven)" if not (g["8"] and g["9"]) else "Ready for paper test"   # Candidate only after 3-6 months live


# ---------- ledger ----------
def ledger():
    return [json.loads(x) for x in LEDGER.read_text().splitlines()] if LEDGER.exists() else []


def fingerprint(idea):
    body = inspect.getsource(idea.rule) + json.dumps([idea.params, idea.neighbours, idea.market], sort_keys=True, default=str)
    return hashlib.sha256(body.encode()).hexdigest()[:12]


def log(row):
    with LEDGER.open("a") as f:
        f.write(json.dumps({"at": datetime.now(timezone.utc).isoformat(timespec="seconds"), **row}, default=float) + "\n")


def run(idea, P):
    fp, past = fingerprint(idea), ledger()
    tried = {(x["idea"], x["fingerprint"]): x["versions"] for x in past if x["event"] == "registered"}
    tried.pop((idea.name, fp), None)
    log(dict(event="registered", idea=idea.name, fingerprint=fp, versions=1 + len(idea.neighbours), params=idea.params, why=idea.why))
    res = trial(idea, P, trials=PRIOR_TRIALS + sum(tried.values()))
    log(dict(event="result", idea=idea.name, fingerprint=fp, data_to=str(P.index[-1].date()), **res))
    return res


def show(idea, o):
    p = lambda v: f"{v * 100:+.1f}%"
    print(f"\n{idea.name}: {o['verdict']}\n  Why it might work: {idea.why}")
    print(f"  Edge over the market {p(o['alpha'])}/yr (t {o['t']:.1f}) over {o['years']} years, {o['bets']} bets; "
          f"early {p(o['early_alpha'])}, later years {p(o['late_alpha'])} (t {o['late_t']:.1f})")
    print(f"  Costs doubled {p(o['alpha_double_cost'])}; one day late {p(o['alpha_one_day_late'])}; beats {o['beats_random']:.0%} of random timings; "
          f"chance real after {o['trials']} tries {o['deflated']:.0%}; overfit odds {o['pbo']:.0%}")
    print(f"  Grew {p(o['growth'])}/yr, worst fall {o['worst_fall']:.0%}; at index risk {p(o['same_risk_growth'])} vs index {p(o['bench_growth'])} (fall {o['bench_fall']:.0%}); "
          f"related {({k: p(v) for k, v in o['related'].items()})}")
    print("  Failed: " + ("; ".join(k for k, v in o["gates"].items() if not v) or "nothing"))


def unseen(idea):
    """The rule exactly as first written, on decades before its data began. No version picking, so t can be read plainly."""
    D = pd.read_csv(HERE / "data" / "old_prices.csv", index_col=0, parse_dates=True)
    R = D[["stocks", "bonds"]].rename(columns={"stocks": "SPY", "bonds": "TLT"})
    P, cash, cal = (1 + R).cumprod() * 100, D["cash"], calendar(D.index)
    r, held = play(idea.rule(P, cal, **idea.params), R, cash, 1 if idea.known_ahead else 2)
    F = R[list(idea.market.values())]
    rows = []
    for a, b in (("1962", "2002-07"), ("1962", "1981"), ("1982", "2002-07"), ("2002-08", "2026")):
        x = [alpha_stats(play(idea.rule(P, cal, **idea.params), R, cash, 1 if idea.known_ahead else 2, c)[0][a:b], F[a:b], cash[a:b]) for c in (0, COST, 2 * COST)]
        rows.append(dict(years=f"{a}-{b}", before_costs=x[0][0], edge=x[1][0], t=x[1][1], costs_doubled=x[2][0]))
        print(f"  {rows[-1]['years']:>13}: edge {x[1][0]:+.1%}/yr (t {x[1][1]:.1f}); before costs {x[0][0]:+.1%} (t {x[0][1]:.1f}); costs doubled {x[2][0]:+.1%}")
    log(dict(event="unseen", idea=idea.name, fingerprint=fingerprint(idea), rows=rows))


def compare():
    """Existing systems, same yardstick. Streams come with no weights, so only the return-based gates apply."""
    L = pd.read_csv(DATA / "lt_returns.csv", index_col=0, parse_dates=True)
    L = L.join(pd.read_csv(DATA / "strategy_library.csv", index_col=0, parse_dates=True), rsuffix="_dup")
    L = L[[c for c in L if not c.endswith("_dup") and "Bitcoin" not in c]].loc["2000-09":]
    cash, spy = cash_rate(L.index), L["SPY buy&hold"]
    rows = []
    for c in L:
        r = L[c].fillna(0)
        if r.std() == 0 or c == "SPY buy&hold":
            continue
        a, t, e = alpha_stats(r, spy.to_frame("SPY"), cash)
        x, xb = r - cash, spy - cash
        per = {}
        for tag, s, f in (("2000-09", "2000", "2009"), ("2010-19", "2010", "2019"), ("2020-26", "2020", "2026")):
            k = xb[s:f].std() / max(x[s:f].std(), 1e-12)
            per[tag] = growth((cash + x * k)[s:f])[0] - growth(spy[s:f])[0]
        rows.append(dict(system=c, growth=growth(r)[0], fall=growth(r)[1], alpha=a, t=t, real_100=deflated(e, 100), **per,
                         eras_won=sum(v > 0 for v in per.values())))
    d = pd.DataFrame(rows).set_index("system").sort_values("t", ascending=False)
    g, f = growth(spy.fillna(0))
    print(f"S&P 500 buy and hold over the same dates: {g:.1%}/yr, worst fall {f:.0%}. Era columns: points per year over it at equal risk.")
    print(d.to_string(formatters={k: (lambda v: f"{v:.1%}") for k in d if k not in ("t", "eras_won")} | {"t": "{:.1f}".format}))
    return d


def main(argv):
    sys.path.insert(0, str(HERE))
    from ideas import IDEAS
    cmd = argv[0] if argv else "list"
    if cmd == "list":
        for i in IDEAS.values():
            print(f"{i.name}: {i.why}")
    elif cmd == "run" and len(argv) == 2 and (argv[1] == "all" or argv[1] in IDEAS):
        P = load()
        for i in IDEAS.values() if argv[1] == "all" else [IDEAS[argv[1]]]:
            show(i, run(i, P))
    elif cmd == "unseen" and len(argv) == 2 and argv[1] in ("month-end-bonds", "rebalancing-flow"):
        unseen(IDEAS[argv[1]])
    elif cmd == "compare":
        compare()
    elif cmd == "ledger":
        for x in ledger():
            if x["event"] == "result":
                print(f"{x['at'][:10]} {x['idea']}: {x['verdict']}; edge {x['alpha']:+.1%}/yr, t {x['t']:.1f}")
    else:
        print(__doc__)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
