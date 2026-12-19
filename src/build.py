"""Measure how far apart euro area inflation ran, and write a self-contained dashboard.

Two measures per month across the 20 members: the standard deviation of their
annual inflation rates (how far apart they are on average) and the range
(highest minus lowest). Both are in percentage points, so they share one axis.

Run: python3 src/build.py
"""
import hashlib
import json
import pathlib
from datetime import date

import numpy as np
import pandas as pd
import plotly.offline as po

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "inflation.csv"
OUT = ROOT / "dashboard" / "index.html"


def main() -> None:
    df = pd.read_csv(DATA)
    mem = df[df["member"] == 1]
    agg = df[df["aggregate"] == 1][["month", "inflation"]].rename(columns={"inflation": "ea"})

    disp = mem.groupby("month")["inflation"].agg(["std", "min", "max", "mean", "count"]).reset_index()
    disp["range"] = disp["max"] - disp["min"]
    disp = disp.merge(agg, on="month", how="left")

    years = []
    for year, part in disp.groupby(disp["month"].str[:4]):
        years.append({
            "y": int(year),
            "std": round(float(part["std"].mean()), 3),
            "range": round(float(part["range"].max()), 2),
            "ea": round(float(part["ea"].mean()), 2),
        })

    rows = [[r.area, r.name, r.month, round(float(r.inflation), 2), int(r.member), int(r.aggregate)]
            for r in df.itertuples()]

    payload = {
        "meta": {
            "source": "ECB Data Portal, harmonised index of consumer prices (HICP)",
            "series_key": "ICP/M..N.000000.4.ANR (all-items HICP, annual rate of change, not adjusted)",
            "source_url": "https://data-api.ecb.europa.eu/service/data/ICP/M..N.000000.4.ANR",
            "licence": "ECB data, reused with attribution",
            "snapshot_sha256": hashlib.sha256((ROOT / "data" / "hicp.csv").read_bytes()).hexdigest()[:16],
            "rows": int(len(df)),
            "areas": int(df["area"].nunique()),
            "members": int(mem["area"].nunique()),
            "months": [df["month"].min(), df["month"].max()],
            "built": date.today().isoformat(),
        },
        "dispersion": [{
            "m": r.month, "std": round(float(r.std), 3), "range": round(float(r.range), 2),
            "min": round(float(r.min), 2), "max": round(float(r.max), 2),
            "mean": round(float(r.mean), 2), "ea": None if pd.isna(r.ea) else round(float(r.ea), 2),
        } for r in disp.itertuples()],
        "years": years,
        "rows": rows,
    }

    OUT.parent.mkdir(parents=True, exist_ok=True)
    html = TEMPLATE.replace("__PLOTLY__", po.get_plotlyjs()).replace("__DATA__", json.dumps(payload, separators=(",", ":")))
    OUT.write_text(html, encoding="utf-8")
    peak = max(disp.itertuples(), key=lambda r: r.std)
    print(f"wrote {OUT.relative_to(ROOT)} ({OUT.stat().st_size / 1e6:.2f} MB)")
    print(f"{len(df):,} area-months, {mem['area'].nunique()} members, {df['month'].min()}-{df['month'].max()}")
    print(f"peak dispersion {peak.std:.2f} pp in {peak.month}")


TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Euro area inflation: how far apart did the 20 members run?</title>
<style>
  :root { --ink:#eef2f6; --muted:#93a4b4; --line:#22303d; --accent:#57c4a3; --warm:#e8a33d; --bg:#0b1319; --card:#111d26; }
  * { box-sizing:border-box; }
  body { margin:0; background:var(--bg); color:var(--ink); font-family:-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif; line-height:1.5; }
  .wrap { max-width:1180px; margin:0 auto; padding:28px 18px 60px; }
  h1 { font-size:26px; margin:0 0 6px; letter-spacing:-0.01em; }
  .sub { color:var(--muted); font-size:14px; margin:0 0 6px; max-width:860px; }
  .src { color:var(--muted); font-size:12px; margin:8px 0 20px; }
  .kpis { display:grid; grid-template-columns:repeat(auto-fit,minmax(160px,1fr)); gap:10px; margin-bottom:18px; }
  .kpi { background:var(--card); border:1px solid var(--line); border-radius:12px; padding:12px 14px; }
  .kpi .label { font-size:11px; letter-spacing:0.06em; text-transform:uppercase; color:var(--muted); }
  .kpi .value { font-size:23px; font-weight:700; margin-top:4px; font-variant-numeric:tabular-nums; }
  .kpi .note { font-size:11.5px; color:var(--muted); margin-top:2px; }
  .controls { display:flex; flex-wrap:wrap; gap:18px; align-items:flex-end; background:var(--card); border:1px solid var(--line); border-radius:12px; padding:14px 16px; margin-bottom:18px; }
  .ctl { display:flex; flex-direction:column; gap:6px; min-width:180px; }
  .ctl label { font-size:11px; letter-spacing:0.06em; text-transform:uppercase; color:var(--muted); }
  .ctl output { font-size:13px; font-weight:600; color:var(--accent); }
  input[type=range] { width:210px; accent-color:var(--accent); }
  select { background:#0d1720; color:var(--ink); border:1px solid var(--line); border-radius:8px; padding:7px 9px; font:inherit; font-size:13px; }
  .panel { background:var(--card); border:1px solid var(--line); border-radius:12px; padding:6px 10px 10px; margin-bottom:16px; }
  .panel h2 { font-size:14px; margin:12px 8px 0; font-weight:600; }
  .panel p.cap { font-size:12.5px; color:var(--muted); margin:4px 8px 0; max-width:920px; }
  .grid2 { display:grid; grid-template-columns:1fr 1fr; gap:16px; }
  @media (max-width:880px) { .grid2 { grid-template-columns:1fr; } }
  footer { color:var(--muted); font-size:12px; margin-top:24px; border-top:1px solid var(--line); padding-top:14px; }
</style>
</head>
<body>
<div class="wrap">
  <h1>Euro area inflation: how far apart did the 20 members run?</h1>
  <p class="sub">The same currency, the same interest rate, 20 national inflation rates. This page measures how far
     apart they were each month, when the gap was widest, and whether it has closed. Annual change in the
     all-items harmonised index of consumer prices, 2015&ndash;2025.</p>
  <p class="src">Data: ECB Data Portal, series <code>ICP/M..N.000000.4.ANR</code>, pulled <span id="meta-built"></span>,
     snapshot <span id="meta-snap"></span>, <span id="meta-rows"></span> area-months across
     <span id="meta-areas"></span> areas. Analysis uses the 20 euro area members.</p>

  <div class="kpis" id="kpis"></div>

  <div class="controls">
    <div class="ctl">
      <label for="ctl-month">Month</label>
      <input type="range" id="ctl-month" min="0" max="131" step="1" value="131">
      <output id="out-month">2025-12</output>
    </div>
    <div class="ctl">
      <label for="ctl-highlight">Highlight</label>
      <select id="ctl-highlight"></select>
    </div>
  </div>

  <div class="panel">
    <h2>Twenty national rates, one currency</h2>
    <p class="cap" id="cap-fan"></p>
    <div id="fig-fan" style="height:420px"></div>
  </div>

  <div class="grid2">
    <div class="panel">
      <h2>Who is highest and lowest right now</h2>
      <p class="cap" id="cap-rank"></p>
      <div id="fig-rank" style="height:420px"></div>
    </div>
    <div class="panel">
      <h2>How far apart, month by month</h2>
      <p class="cap" id="cap-disp">Standard deviation of the 20 national rates: how far the average country sits
         from the euro area average, in percentage points. Hover any month for the range too.</p>
      <div id="fig-disp" style="height:420px"></div>
    </div>
  </div>

  <div class="panel">
    <h2>Average dispersion by year</h2>
    <p class="cap">Mean standard deviation across the 20 members each year, with the euro area's own average
       inflation for scale.</p>
    <div id="fig-year" style="height:320px"></div>
  </div>

  <footer>
    Built by Hania Khaled. Data: ECB Data Portal (HICP), reused with attribution. Code: MIT.
    Dispersion is descriptive: it says how far apart the rates were, not why, and the HICP basket is national.
  </footer>
</div>

<script>__PLOTLY__</script>
<script>
const DATA = __DATA__;
const BASE = {
  paper_bgcolor: "#111d26", plot_bgcolor: "#111d26",
  font: { color: "#eef2f6", size: 12 },
  margin: { l: 56, r: 18, t: 12, b: 44 },
  xaxis: { gridcolor: "#1c2a36", zerolinecolor: "#1c2a36" },
  yaxis: { gridcolor: "#1c2a36", zerolinecolor: "#1c2a36" },
  showlegend: false
};
const CFG = { displayModeBar: false, responsive: true };

const members = {};
for (const r of DATA.rows) if (r[4] === 1) (members[r[0]] = members[r[0]] || { name: r[1], points: [] }).points.push([r[2], r[3]]);
const aggregate = DATA.rows.filter(r => r[5] === 1).map(r => [r[2], r[3]]);
const months = DATA.dispersion.map(d => d.m);
const state = { idx: months.length - 1, highlight: "" };

function monthAt(i) { return months[i]; }
function dispAt(i) { return DATA.dispersion[i]; }
function rateAt(area, month) {
  const p = members[area].points.find(x => x[0] === month);
  return p ? p[1] : null;
}

function kpis() {
  const d = dispAt(state.idx);
  const peakStd = DATA.dispersion.reduce((a, b) => (b.std > a.std ? b : a));
  const peakRange = DATA.dispersion.reduce((a, b) => (b.range > a.range ? b : a));
  const pre = DATA.dispersion.filter(x => x.m < "2020-01");
  const preStd = pre.reduce((s, x) => s + x.std, 0) / pre.length;
  const cards = [
    ["Euro area inflation", d.ea === null ? "n/a" : d.ea.toFixed(1) + "%", monthAt(state.idx)],
    ["Spread right now", d.std.toFixed(2) + " pp", "standard deviation across 20 members"],
    ["Widest month", peakStd.std.toFixed(2) + " pp", peakStd.m + " (range " + peakStd.range.toFixed(1) + " pp)"],
    ["Widest range", peakRange.range.toFixed(1) + " pp", peakRange.m + " (" + peakRange.max.toFixed(1) + "% vs " + peakRange.min.toFixed(1) + "%)"],
    ["Before 2020", preStd.toFixed(2) + " pp", "average spread 2015-2019"]
  ];
  document.getElementById("kpis").innerHTML = cards.map(c =>
    `<div class="kpi"><div class="label">${c[0]}</div><div class="value">${c[1]}</div><div class="note">${c[2]}</div></div>`
  ).join("");
}

function drawFan() {
  const traces = [];
  for (const area of Object.keys(members)) {
    const isHi = state.highlight === area;
    traces.push({
      x: members[area].points.map(p => p[0]), y: members[area].points.map(p => p[1]),
      mode: "lines", type: "scatter", name: members[area].name,
      line: { color: isHi ? "#e8a33d" : "#2b3d4b", width: isHi ? 3 : 1 },
      hovertemplate: members[area].name + " %{x}: %{y:.1f}%<extra></extra>",
      showlegend: false
    });
  }
  traces.push({
    x: aggregate.map(p => p[0]), y: aggregate.map(p => p[1]), mode: "lines", type: "scatter",
    name: "Euro area", line: { color: "#57c4a3", width: 3 },
    hovertemplate: "Euro area %{x}: %{y:.1f}%<extra></extra>"
  });
  const d = dispAt(state.idx);
  traces.push({
    x: [monthAt(state.idx), monthAt(state.idx)], y: [d.min, d.max], mode: "markers", type: "scatter",
    marker: { size: 9, color: "#e8a33d" }, name: "selected month",
    hovertemplate: "%{x}: %{y:.1f}%<extra></extra>"
  });
  document.getElementById("cap-fan").textContent =
    `${monthAt(state.idx)}: the 20 members ran between ${d.min.toFixed(1)}% and ${d.max.toFixed(1)}%, ` +
    `a spread of ${d.range.toFixed(1)} points, around a euro area rate of ${d.ea === null ? "n/a" : d.ea.toFixed(1) + "%"}. ` +
    `Thin lines are the members, green is the euro area, the two orange dots are the lowest and highest member that month.`;
  Plotly.react("fig-fan", traces, Object.assign({}, BASE, {
    xaxis: Object.assign({}, BASE.xaxis, { type: "category", tickangle: 0, nticks: 8, title: "month" }),
    yaxis: Object.assign({}, BASE.yaxis, { type: "linear", title: "annual inflation (%)", zeroline: true, zerolinecolor: "#3c4c5a" }),
    shapes: [{ type: "line", x0: monthAt(state.idx), x1: monthAt(state.idx), yref: "paper", y0: 0, y1: 1,
               line: { color: "#e8a33d", width: 1, dash: "dot" } }]
  }), CFG);
}

function drawRank() {
  const month = monthAt(state.idx);
  const d = dispAt(state.idx);
  const rows = Object.keys(members)
    .map(a => ({ area: a, name: members[a].name, v: rateAt(a, month) }))
    .filter(r => r.v !== null)
    .sort((a, b) => b.v - a.v);
  Plotly.react("fig-rank", [{
    x: rows.map(r => r.v), y: rows.map(r => r.name), type: "bar", orientation: "h",
    marker: { color: rows.map(r => (d.ea !== null && r.v > d.ea) ? "#e8a33d" : "#57c4a3") },
    text: rows.map(r => r.v.toFixed(1) + "%"), textposition: "outside",
    textfont: { size: 10, color: "#93a4b4" },
    hovertemplate: "%{y}: %{x:.1f}%<extra></extra>"
  }], Object.assign({}, BASE, {
    margin: { l: 130, r: 60, t: 12, b: 44 },
    xaxis: Object.assign({}, BASE.xaxis, { type: "linear", title: "annual inflation (%)", zeroline: true, zerolinecolor: "#3c4c5a" }),
    yaxis: Object.assign({}, BASE.yaxis, { autorange: "reversed", tickfont: { size: 11 } })
  }), CFG);
  document.getElementById("cap-rank").textContent =
    `${month}: orange bars are above the euro area rate of ${d.ea === null ? "n/a" : d.ea.toFixed(1) + "%"}, green below.`;
}

function drawDisp() {
  const peak = DATA.dispersion.reduce((a, b) => (b.std > a.std ? b : a));
  Plotly.react("fig-disp", [
    { x: months, y: DATA.dispersion.map(d => d.std), mode: "lines", type: "scatter",
      line: { color: "#57c4a3", width: 2.5 }, name: "standard deviation",
      customdata: DATA.dispersion.map(d => [d.range, d.max, d.min]),
      hovertemplate: "spread %{x}: %{y:.2f} pp<br>range %{customdata[0]:.1f} pp (%{customdata[2]:.1f}% to %{customdata[1]:.1f}%)<extra></extra>" }
  ], Object.assign({}, BASE, {
    xaxis: Object.assign({}, BASE.xaxis, { type: "category", tickangle: 0, nticks: 8, title: "month" }),
    yaxis: Object.assign({}, BASE.yaxis, { type: "linear", title: "percentage points", rangemode: "tozero" }),
    shapes: [{ type: "line", x0: monthAt(state.idx), x1: monthAt(state.idx), yref: "paper", y0: 0, y1: 1,
               line: { color: "#e8a33d", width: 1, dash: "dot" } }]
  }), CFG);
  document.getElementById("cap-disp").textContent =
    `Standard deviation of the 20 national rates, in percentage points. It peaked at ${peak.std.toFixed(2)} pp in ${peak.m}; ` +
    `before 2020 the average was ${(DATA.dispersion.filter(x => x.m < "2020-01").reduce((s, x) => s + x.std, 0) / DATA.dispersion.filter(x => x.m < "2020-01").length).toFixed(2)} pp. Hover any month for the range too.`;
}

function drawYear() {
  Plotly.react("fig-year", [
    { x: DATA.years.map(y => String(y.y)), y: DATA.years.map(y => y.std), type: "bar",
      marker: { color: "#57c4a3" }, name: "average spread",
      text: DATA.years.map(y => y.std.toFixed(2)), textposition: "inside", insidetextanchor: "end",
      textfont: { size: 10, color: "#0b1319" },
      hovertemplate: "%{x}: average spread %{y:.2f} pp<extra></extra>" },
    { x: DATA.years.map(y => String(y.y)), y: DATA.years.map(y => y.ea), type: "scatter", mode: "lines+markers",
      line: { color: "#e8a33d", width: 2 }, marker: { size: 5 }, name: "euro area average inflation",
      hovertemplate: "%{x}: euro area average %{y:.2f}%<extra></extra>" }
  ], Object.assign({}, BASE, {
    showlegend: true, legend: { orientation: "h", y: -0.22, font: { size: 10 } },
    xaxis: Object.assign({}, BASE.xaxis, { type: "category", tickangle: 0, title: "year" }),
    yaxis: Object.assign({}, BASE.yaxis, { type: "linear", title: "percentage points / per cent", rangemode: "tozero" })
  }), CFG);
}

function render() {
  kpis();
  drawFan();
  drawRank();
  drawDisp();
  drawYear();
}

function init() {
  document.getElementById("meta-built").textContent = DATA.meta.built;
  document.getElementById("meta-snap").textContent = DATA.meta.snapshot_sha256;
  document.getElementById("meta-rows").textContent = DATA.meta.rows.toLocaleString();
  document.getElementById("meta-areas").textContent = DATA.meta.areas;

  const hl = document.getElementById("ctl-highlight");
  hl.innerHTML = `<option value="">No country highlighted</option>` +
    Object.keys(members).map(a => `<option value="${a}">${members[a].name}</option>`).join("");

  const slider = document.getElementById("ctl-month");
  slider.max = String(months.length - 1);
  slider.addEventListener("input", () => {
    state.idx = Number(slider.value);
    document.getElementById("out-month").textContent = monthAt(state.idx);
    render();
  });
  hl.addEventListener("change", () => { state.highlight = hl.value; render(); });

  document.getElementById("out-month").textContent = monthAt(state.idx);
  render();
}

init();
</script>
</body>
</html>
"""


if __name__ == "__main__":
    main()
