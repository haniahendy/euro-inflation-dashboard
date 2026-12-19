"""Checks on the cleaned panel, the dispersion arithmetic and the built page.
Run: python3 tests/test_pipeline.py"""
import json
import pathlib
import re

import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "inflation.csv"
PAGE = ROOT / "dashboard" / "index.html"
MEMBERS = ["AT", "BE", "HR", "CY", "EE", "FI", "FR", "DE", "GR", "IE",
           "IT", "LV", "LT", "LU", "MT", "NL", "PT", "SK", "SI", "ES"]


def check(name, condition, detail=""):
    if not condition:
        raise SystemExit(f"FAIL {name} {detail}")
    print(f"ok   {name} {detail}")


def main():
    df = pd.read_csv(DATA)
    check("row count", len(df) == 4502, f"{len(df):,} area-months")
    check("areas", df["area"].nunique() == 35)
    check("months", df["month"].nunique() == 132 and df["month"].min() == "2015-01"
          and df["month"].max() == "2025-12")
    check("no duplicate area-month", not df.duplicated(["area", "month"]).any())
    check("no missing values", not df[["inflation", "member", "aggregate"]].isna().any().any())
    check("inflation in range", df["inflation"].between(-30, 60).all(),
          f"{df['inflation'].min():.1f} to {df['inflation'].max():.1f}")

    mem = df[df["member"] == 1]
    check("20 members", sorted(mem["area"].unique()) == sorted(MEMBERS))
    check("every member has every month", len(mem) == 20 * 132, f"{len(mem):,} member-months")
    check("aggregate is separate from members", (df[df["aggregate"] == 1]["area"] == "U2").all())

    html = PAGE.read_text(encoding="utf-8")
    check("page built", len(html) > 1_000_000, f"{len(html)/1e6:.2f} MB")
    check("no network assets", "<script src=" not in html and "<link rel=\"stylesheet\"" not in html)

    match = re.search(r"const DATA = (\{.*?\});\n", html, re.S)
    check("payload present", match is not None)
    data = json.loads(match.group(1))
    check("payload rows reconcile", len(data["rows"]) == len(df))
    check("dispersion series length", len(data["dispersion"]) == 132)
    check("months line up", [d["m"] for d in data["dispersion"]] == sorted(df["month"].unique()))

    for entry in data["dispersion"][::12]:
        part = mem[mem["month"] == entry["m"]]["inflation"].values
        check(f"{entry['m']} spread", abs(np.std(part, ddof=1) - entry["std"]) < 0.002,
              f"{entry['std']:.3f} vs {np.std(part, ddof=1):.3f}")
        check(f"{entry['m']} range", abs((part.max() - part.min()) - entry["range"]) < 0.01)

    own = html[:html.index("<script>")].lower()
    for banned in ["instinct", "claude", "openai", "anthropic", "assistant"]:
        check(f"no branding: {banned}", banned not in own)
    print("\nall checks passed")


if __name__ == "__main__":
    main()
