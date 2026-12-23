#!/usr/bin/env python3
"""Build data/old_prices.csv: daily US stocks and a 10-year Treasury from 1962, for testing rules on years they never saw.

  python3 brain/investing/old_prices.py <F-F_Research_Data_Factors_daily.csv> <DGS10.csv>
Sources: Ken French data library (daily factors) and FRED series DGS10. The bond is a par 10-year note bought each day
and repriced at the next day's yield, the standard way to turn a yield history into returns.
"""
import sys
from pathlib import Path

import pandas as pd


def bond_returns(y, years=10):
    y0, y1, n = y.shift(1) / 100, y / 100, 2 * years
    days = y.index.to_series().diff().dt.days
    disc = (1 + y1 / 2) ** -n
    return y0 / 2 * (1 - disc) / (y1 / 2) + disc - 1 + y0 * days / 365


def main(ff, dgs):
    f = pd.read_csv(ff, skiprows=lambda i: i < 3, on_bad_lines="skip")
    f = f.rename(columns={f.columns[0]: "d"})
    f = f[f["d"].astype(str).str.strip().str.fullmatch(r"\d{8}")]
    f.index = pd.to_datetime(f["d"].astype(str).str.strip())
    f = f[["Mkt-RF", "RF"]].astype(float) / 100
    y = pd.read_csv(dgs, index_col=0, parse_dates=True).iloc[:, 0]
    d = f.join(y.rename("y"), how="inner").dropna()
    out = pd.DataFrame({"stocks": d["Mkt-RF"] + d["RF"], "bonds": bond_returns(d["y"]), "cash": d["RF"]}).dropna()
    out.round(7).to_csv(Path(__file__).parent / "data" / "old_prices.csv", index_label="date")
    print(len(out), out.index[0].date(), out.index[-1].date())


if __name__ == "__main__":
    main(*sys.argv[1:3])
