"""Print every number the README quotes. Run: python3 src/report_numbers.py"""
import pathlib

import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "inflation.csv"


def main():
    df = pd.read_csv(DATA)
    mem = df[df["member"] == 1]
    agg = df[df["aggregate"] == 1].set_index("month")["inflation"]
    months = sorted(df["month"].unique())

    print("== coverage ==")
    print(f"area-months: {len(df):,}")
    print(f"areas: {df['area'].nunique()} ({mem['area'].nunique()} euro area members)")
    print(f"months: {df['month'].min()} to {df['month'].max()} ({len(months)})")

    print("\n== euro area aggregate ==")
    print(f"latest ({agg.index[-1]}): {agg.iloc[-1]:.1f}%")
    print(f"peak: {agg.max():.1f}% in {agg.idxmax()}")
    print(f"minimum: {agg.min():.1f}% in {agg.idxmin()}")
    print(f"mean 2015-2019: {agg[agg.index < '2020-01'].mean():.2f}%")
    print(f"mean 2021-2023: {agg[(agg.index >= '2021-01') & (agg.index <= '2023-12')].mean():.2f}%")

    print("\n== dispersion across the 20 members ==")
    stats = mem.groupby("month")["inflation"].agg(["std", "min", "max", "mean", "count"])
    stats["range"] = stats["max"] - stats["min"]
    print(f"peak standard deviation: {stats['std'].max():.2f} pp in {stats['std'].idxmax()}")
    print(f"peak range: {stats['range'].max():.2f} pp in {stats['range'].idxmax()}")
    print(f"latest standard deviation: {stats['std'].iloc[-1]:.2f} pp ({stats.index[-1]})")
    print(f"latest range: {stats['range'].iloc[-1]:.2f} pp")
    print(f"pre-2020 average standard deviation: {stats[stats.index < '2020-01']['std'].mean():.2f} pp")
    print(f"2022 average standard deviation: {stats[(stats.index >= '2022-01') & (stats.index <= '2022-12')]['std'].mean():.2f} pp")
    print(f"2025 average standard deviation: {stats[stats.index >= '2025-01']['std'].mean():.2f} pp")

    print("\n== by year (members) ==")
    print("year   mean std   max range   months with range < 1pp")
    for year, part in stats.groupby(stats.index.str[:4]):
        print(f"{year}  {part['std'].mean():7.2f}  {part['range'].max():9.2f}   {int((part['range'] < 1).sum()):3d} of {len(part)}")

    peak = stats["std"].idxmax()
    print(f"\n== at the peak of divergence ({peak}) ==")
    at = mem[mem["month"] == peak].sort_values("inflation", ascending=False)
    for r in at.itertuples():
        print(f"  {r.name:<14} {r.inflation:5.1f}%")
    print(f"euro area aggregate: {agg[peak]:.1f}%")

    last = stats.index[-1]
    print(f"\n== latest month ({last}) ==")
    at = mem[mem["month"] == last].sort_values("inflation", ascending=False)
    for r in at.itertuples():
        print(f"  {r.name:<14} {r.inflation:5.1f}%")
    print(f"euro area aggregate: {agg[last]:.1f}%")

    print("\n== country averages ==")
    before = mem[mem["month"] < "2020-01"].groupby("name")["inflation"].mean()
    spike = mem[(mem["month"] >= "2021-01") & (mem["month"] <= "2023-12")].groupby("name")["inflation"].mean()
    now = mem[mem["month"] >= "2025-01"].groupby("name")["inflation"].mean()
    table = pd.DataFrame({"2015-2019": before, "2021-2023": spike, "2025": now})
    table["change"] = table["2021-2023"] - table["2015-2019"]
    for name, row in table.sort_values("change", ascending=False).iterrows():
        print(f"  {name:<14} {row['2015-2019']:6.2f}  {row['2021-2023']:6.2f}  {row['2025']:6.2f}   {row['change']:+6.2f}")

    print("\n== extremes in the spike ==")
    print(f"highest average 2021-2023: {spike.idxmax()} {spike.max():.2f}%")
    print(f"lowest average 2021-2023: {spike.idxmin()} {spike.min():.2f}%")
    print(f"highest single month: {mem.loc[mem['inflation'].idxmax(), 'name']} "
          f"{mem['inflation'].max():.1f}% in {mem.loc[mem['inflation'].idxmax(), 'month']}")
    print(f"lowest single month: {mem.loc[mem['inflation'].idxmin(), 'name']} "
          f"{mem['inflation'].min():.1f}% in {mem.loc[mem['inflation'].idxmin(), 'month']}")
    neg = mem[mem["inflation"] < 0]
    print(f"member-months with falling prices: {len(neg)} of {len(mem):,} "
          f"({len(neg)/len(mem)*100:.1f}%), in {neg['name'].nunique()} countries")


if __name__ == "__main__":
    main()
