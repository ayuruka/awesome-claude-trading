"""
Turn-of-the-month effect (Ariel, 1987; Lakonishok & Smidt, 1988).
Hold the index only from the last trading day of a month through the 3rd trading day
of the next month. Sit in cash otherwise.

Guide: strategies/equities/turn-of-the-month.md
By @RitOnchain · https://x.com/RitOnchain · maths at https://hft.md
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import pandas as pd
from qtlib import base_args, load_prices, backtest, report, maybe_plot

def main():
    p = base_args(__doc__.splitlines()[1], ["SPY"], start="1995-01-01")
    p.add_argument("--days-after", type=int, default=3)
    a = p.parse_args()
    px = load_prices(a.tickers[:1], a.start, a.end, a.synthetic)
    idx = px.index
    ym = pd.Series(idx.year * 100 + idx.month, index=idx)
    day_no = ym.groupby(ym).cumcount() + 1                 # 1 = first trading day of month
    is_last = ym != ym.shift(-1)                           # last trading day of the month
    is_last.iloc[-1] = False                               # data may end mid-month: unknown
    # The days whose return (previous close -> this close) we want to OWN:
    # the last trading day of a month and trading days 1..N of the next month.
    earn = is_last | (day_no <= a.days_after)
    # backtest(lag=1): a weight decided at close t is filled at close t+1 and first
    # earns the return of day t+2. So decide 2 days ahead. This only uses the trading
    # calendar (known in advance), never future prices.
    w = pd.DataFrame({a.tickers[0]: earn.shift(-2, fill_value=False).astype(float)}, index=idx)
    res = backtest(px, w, a.cost_bps)
    report(res, "turn of month", px.iloc[:, 0].pct_change())
    maybe_plot(res, "turn of month", a.plot, px.iloc[:, 0].pct_change())

if __name__ == "__main__":
    main()
