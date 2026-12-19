# Euro area inflation: how far apart did the 20 members run?

The same currency, the same policy rate, 20 national inflation rates. This project measures **how far apart
they were each month**, when the gap was widest, and whether it has closed. Annual change in the all-items
harmonised index of consumer prices (HICP), January 2015 to December 2025.

The short answer: in the quiet years the 20 rates sat about **0.8 percentage points** apart on average. In
**September 2022** they sat **5.17 points** apart, and in August 2022 the highest and lowest member were
**18.6 points** apart — Estonia at 25.2% against France at 6.6%. By December 2025 the spread is back to
**1.08 points**, close to but not quite at the old normal, with the euro area rate at 1.9%.

Live dashboard: https://haniahendy.github.io/euro-inflation-dashboard/

## The data

| | |
|---|---|
| Source | ECB Data Portal (data-api.ecb.europa.eu) |
| Series key | `ICP/M..N.000000.4.ANR` — monthly HICP, all items, neither seasonally nor working-day adjusted, annual rate of change |
| Licence | ECB data, reused with attribution |
| Pulled | 2026-12-19, `startPeriod=2015-01`, snapshot sha256 `41f6b6ad190a3144` |
| Observations | **4,502** area-months |
| Reference areas | 35 (the 20 euro area members, the euro area aggregate `U2`, the EU aggregates, and European countries outside the euro) |
| Months | 2015-01 to 2025-12 (132) |
| Analysis sample | the **20 euro area members**, 2,640 member-months, no gaps |

The raw CSV (1.2 MB) is not committed; `src/fetch.py` downloads it from the ECB API and records the
checksum and observation count.

## What the pipeline does

1. `src/fetch.py` — pulls the whole `ICP` series for all reference areas in one request, checks the
   observation count against the expected 4,502, and writes `data/snapshot.txt`.
2. `src/clean.py` — keeps the area, month and value, attaches readable names, marks the 20 euro area
   members and the `U2` aggregate, and refuses to continue if a member has a missing month, if any
   area-month is duplicated, or if a value falls outside −30% to +60%.
3. `src/build.py` — computes, for every month, the standard deviation, range, minimum, maximum and mean
   of the 20 national rates, joins the euro area rate, aggregates by year, and writes
   `dashboard/index.html` with plotly.js inlined. The page makes no network requests.
4. `src/report_numbers.py` — prints every number quoted in this README.

The page ships all 4,502 rows, so the month slider, the highlight picker and every hover run in the
browser. `tests/test_pipeline.py` checks the panel, the payload and the dispersion arithmetic.

## Findings

**The euro area rate.** Peaked at **10.6% in October 2022**, from a mean of **0.98%** across 2015–2019 and
**5.48%** across 2021–2023. It was **2.9% in December 2023**, **2.4% in December 2024** and **1.9% in
December 2025**. Its lowest reading in the panel is −0.6% in January 2015.

**The spread.** Standard deviation across the 20 members, and the range:

| Period | Average standard deviation | Widest range in the period |
|---|---|---|
| 2015–2019 | 0.81 pp | 5.1 pp |
| 2020 | 0.93 pp | 4.3 pp |
| 2021 | 1.32 pp | 9.4 pp |
| 2022 | 4.07 pp | 18.6 pp |
| 2023 | 2.91 pp | 15.6 pp |
| 2024 | 1.17 pp | 4.9 pp |
| 2025 | 1.17 pp | 6.2 pp |

The spread in 2022 was about **five times** the pre-2020 average, and it has since come back to roughly
where it started — slightly above the old normal, not below it.

**Who ran hot.** Average inflation 2021–2023 against 2015–2019, in percentage points:

| Country | 2015–2019 | 2021–2023 | 2025 | Change |
|---|---|---|---|---|
| Lithuania | 1.70 | 10.80 | 3.44 | +9.10 |
| Estonia | 2.04 | 11.10 | 4.81 | +9.06 |
| Latvia | 1.71 | 9.97 | 3.81 | +8.26 |
| Slovakia | 1.18 | 8.67 | 4.23 | +7.49 |
| Croatia | 0.55 | 7.26 | 4.38 | +6.71 |
| … | | | | |
| France | 0.99 | 4.55 | 0.92 | +3.56 |
| Malta | 1.31 | 4.14 | 2.39 | +2.83 |

The three Baltic states ran roughly three times the euro area average during the spike. The ordering has
not fully settled: in December 2025 the highest members were Slovakia (4.1%), Estonia (4.0%) and Austria
(3.8%), while Cyprus (0.1%) and France (0.7%) were at the bottom — the same countries are still not
converged, they are just closer.

**Extremes.** The highest single member-month in the panel is **Estonia at 25.2% (August 2022)**; the
lowest is **Cyprus at −2.9% (August 2020)**. Prices fell in **355 of 2,640 member-months (13.4%)**, spread
across 18 of the 20 countries.

## Limits

- **HICP is a national basket.** The weights differ by country (housing, energy, food), so part of any gap
  is a different basket rather than a different price shock. The page measures the gap, not its cause.
- **The 20 members are today's membership.** Croatia joined the euro in 2023; its rate is included for the
  whole period because the HICP series exists, but it was not in the currency union before then.
- **Dispersion is not welfare.** A country with a high rate may be catching up in price levels rather than
  diverging in real terms. The Baltics have been converging for two decades, which shows up here as
  persistently higher inflation.
- **Standard deviation and range say different things.** The standard deviation weights every country, the
  range is driven by the two outliers. Both are shown because a single measure would flatter or exaggerate
  the story depending on which one you pick.
- **Annual rates lag.** A monthly annual rate compares with the same month a year earlier, so the peak of
  the spread reflects the 2021 base effects as much as 2022 prices.
- **The last month is provisional.** HICP flash and final estimates can be revised, and December 2025 is the
  newest point in the snapshot.

## Running it

```bash
python3 src/fetch.py          # ECB API -> data/hicp.csv
python3 src/clean.py          # 4,502 area-months, 20 members marked
python3 src/build.py          # monthly dispersion -> dashboard/index.html
python3 src/report_numbers.py # every number quoted above
python3 tests/test_pipeline.py
```

Requires pandas, numpy and plotly.

## Licence

Code: MIT (see `LICENSE`). Data: ECB Data Portal, reused with attribution.
