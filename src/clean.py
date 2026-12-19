"""Turn the ECB CSV into one row per area-month, with the euro area marked.

Run: python3 src/clean.py
"""
import pathlib

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "hicp.csv"
OUT = ROOT / "data" / "inflation.csv"

# The 20 euro area members as of 2025, plus the euro area aggregate itself.
MEMBERS = ["AT", "BE", "HR", "CY", "EE", "FI", "FR", "DE", "GR", "IE",
           "IT", "LV", "LT", "LU", "MT", "NL", "PT", "SK", "SI", "ES"]
AGGREGATE = "U2"
NAMES = {
    "AT": "Austria", "BE": "Belgium", "HR": "Croatia", "CY": "Cyprus", "EE": "Estonia",
    "FI": "Finland", "FR": "France", "DE": "Germany", "GR": "Greece", "IE": "Ireland",
    "IT": "Italy", "LV": "Latvia", "LT": "Lithuania", "LU": "Luxembourg", "MT": "Malta",
    "NL": "Netherlands", "PT": "Portugal", "SK": "Slovakia", "SI": "Slovenia", "ES": "Spain",
    "BG": "Bulgaria", "CZ": "Czechia", "DK": "Denmark", "HU": "Hungary", "PL": "Poland",
    "RO": "Romania", "SE": "Sweden", "GB": "United Kingdom", "AL": "Albania",
    "ME": "Montenegro", "XK": "Kosovo", "U2": "Euro area (20 countries)",
    "I8": "EU (27, changing composition)", "I9": "EU (changing composition)",
    "D0": "EU (27, fixed composition)",
}


def clean() -> pd.DataFrame:
    raw = pd.read_csv(RAW)
    df = pd.DataFrame({
        "area": raw["REF_AREA"],
        "month": raw["TIME_PERIOD"],
        "inflation": raw["OBS_VALUE"].astype(float),
    })
    df["date"] = pd.to_datetime(df["month"] + "-01", format="%Y-%m-%d")
    df["name"] = df["area"].map(NAMES).fillna(df["area"])
    df["member"] = df["area"].isin(MEMBERS).astype(int)
    df["aggregate"] = (df["area"] == AGGREGATE).astype(int)

    df = df.sort_values(["area", "date"]).reset_index(drop=True)
    if df.duplicated(["area", "month"]).any():
        raise SystemExit("duplicate area-month rows")
    if df["inflation"].isna().any():
        raise SystemExit("missing inflation values")
    if not df["inflation"].between(-30, 60).all():
        raise SystemExit("inflation outside a plausible range")
    if df["member"].sum() != len(MEMBERS) * df["month"].nunique():
        missing = df[df["member"] == 1].groupby("area")["month"].count()
        raise SystemExit(f"a euro area member has missing months: {missing.to_dict()}")

    df.to_csv(OUT, index=False)
    print(f"wrote data/inflation.csv: {len(df):,} area-months, {df['area'].nunique()} areas, "
          f"{df['month'].min()} to {df['month'].max()}")
    print(f"euro area members: {df[df['member'] == 1]['area'].nunique()}")
    return df


if __name__ == "__main__":
    clean()
