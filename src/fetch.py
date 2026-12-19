"""Download monthly HICP annual inflation rates from the ECB Data Portal.

Series: ICP, monthly, all reference areas, all-items HICP (ICP_ITEM 000000),
neither seasonally nor working-day adjusted, annual rate of change (ANR).

Source: ECB Data Portal (data-api.ecb.europa.eu), series key ICP/M..N.000000.4.ANR
Licence: ECB data may be reused with attribution.
Run: python3 src/fetch.py [--force]
"""
import argparse
import hashlib
import pathlib
import sys
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
URL = ("https://data-api.ecb.europa.eu/service/data/ICP/M..N.000000.4.ANR"
       "?format=csvdata&startPeriod=2015-01")
RAW = DATA / "hicp.csv"
EXPECTED_ROWS = 4502


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    DATA.mkdir(parents=True, exist_ok=True)
    if args.force or not RAW.exists():
        print(f"downloading {URL}")
        urllib.request.urlretrieve(URL, RAW)
    lines = RAW.read_text().splitlines()
    digest = hashlib.sha256(RAW.read_bytes()).hexdigest()[:16]
    print(f"{RAW.name}: {len(lines) - 1:,} observations, sha256 {digest}")
    (DATA / "snapshot.txt").write_text(f"{digest} {len(lines) - 1}\n")
    if len(lines) - 1 != EXPECTED_ROWS:
        print(f"WARNING: expected {EXPECTED_ROWS:,} observations", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
