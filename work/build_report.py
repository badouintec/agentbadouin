"""Build work/report.html: one self-contained page (logo, ECharts and data embedded; opens offline).

Reads work/weekly_joined.csv and work/lag_correlations.csv (counts of 1-2 are already hidden there,
k=3), the study-area map inputs (work/modis_pixel_lst.csv + .meta.json from modis_pixels.py, and
work/assets/hermosillo_agebs.geojson, INEGI) plus work/assets/{rubisco.png,echarts.min.js}.
Every number in the text is computed here.
Fonts (Source Serif 4, Inter) load from Google Fonts when online and fall back to system serif/sans.
"""
import base64
import json
import math
from pathlib import Path

import pandas as pd

import climate_fetch as cf  # BBOX and the MODIS sinusoidal grid constants

W = Path(__file__).resolve().parent
weekly = pd.read_csv(W / "weekly_joined.csv", index_col=0, parse_dates=True)
lags = pd.read_csv(W / "lag_correlations.csv")

LABEL = {"rain_mm": "IMERG rain", "lst_day_c": "MODIS LST day", "lst_night_c": "MODIS LST night"}
TARGET = {"confirmed": "Confirmed", "cases": "Confirmed + probable"}
MAXLAG = int(lags.lag_weeks.max())


def fmt(x):  # signed, typographic minus
    return f"{x:+.2f}".replace("-", "−")


def listify(s, nd):
    return [None if pd.isna(v) else round(float(v), nd) for v in s]


def span(s):
    s = s.dropna()
    return f"{s.index.min():%Y-%m-%d} → {s.index.max():%Y-%m-%d}"


# ---- data for the charts -------------------------------------------------------------------
data = {
    "dates": [d.strftime("%Y-%m-%d") for d in weekly.index],
    "confirmed": listify(weekly.confirmed, 0),
    "cases": listify(weekly.cases, 0),
    "rain": listify(weekly.rain_mm, 1),
    "day": listify(weekly.lst_day_c, 1),
    "night": listify(weekly.lst_night_c, 1),
    "lags": {},
    "labels": LABEL,
    "targets": TARGET,
}
for t in TARGET:
    data["lags"][t] = {}
    for d in LABEL:
        for s in ("same_year", "swapped_year"):
            r = lags[(lags.target == t) & (lags.driver == d) & (lags.series == s)].sort_values("lag_weeks")
            data["lags"][t][f"{d}|{s}"] = [{"value": None if pd.isna(a) else a, "n": int(n)} for a, n in zip(r.spearman, r.n)]
lo, hi = lags.spearman.min(), lags.spearman.max()
data["ymin"], data["ymax"] = round(min(lo, 0) - 0.05, 1), round(hi + 0.05, 1)

# ---- numbers for the text (all computed) -------------------------------------------------------
rows = []
for t in TARGET:
    for d in LABEL:
        s = lags[(lags.target == t) & (lags.driver == d)]
        same, sw = s[s.series == "same_year"], s[s.series == "swapped_year"]
        b = same.loc[same.spearman.abs().idxmax()]
        sw_at = sw[sw.lag_weeks == b.lag_weeks].iloc[0]
        sw_best = sw.loc[sw.spearman.abs().idxmax()]
        rows.append(dict(target=t, driver=d, lag=int(b.lag_weeks), rho=b.spearman, n=int(b.n), sw_at=sw_at.spearman,
                         sw_best=sw_best.spearman, sw_best_lag=int(sw_best.lag_weeks)))

table = "".join(
    f"<tr><td>{TARGET[r['target']]}</td><td>{LABEL[r['driver']]}</td><td class=num>{r['lag']} wk</td>"
    f"<td class=num>{fmt(r['rho'])}</td><td class=num>{fmt(r['sw_at'])}</td>"
    f"<td class=num>{fmt(r['sw_best'])} <span class=muted>({r['sw_best_lag']} wk)</span></td><td class=num>{r['n']}</td></tr>"
    for r in rows)


def sentence(r):
    above = abs(r["rho"]) > abs(r["sw_best"])
    s = (f"<li><strong>{LABEL[r['driver']]}</strong> is most strongly associated at a {r['lag']}-week lead "
         f"(ρ = {fmt(r['rho'])}). The swapped-year control gives {fmt(r['sw_at'])} at that lead and at most "
         f"{fmt(r['sw_best'])} at any lead, so the same-year value is {'above' if above else 'not above'} the control.")
    if r["lag"] in (0, MAXLAG):
        s += f" The maximum sits at the edge of the 0–{MAXLAG} week range, so the peak lead is not identified."
    return s + "</li>"


primary = [r for r in rows if r["target"] == "confirmed"]
sens = [r for r in rows if r["target"] == "cases"]
def same_order(rs):
    return [r["driver"] for r in sorted(rs, key=lambda r: -abs(r["rho"]))]


sens_note = ("With confirmed + probable cases the drivers rank " +
             (" > ".join(LABEL[d] for d in same_order(sens)) + " by |ρ|, against " +
              (" > ".join(LABEL[d] for d in same_order(primary)) + " for confirmed cases.")))
hidden = int(weekly.confirmed.isna().sum())
n_weeks = len(weekly)

stats = [("Weeks analysed", str(n_weeks)), ("First week", f"{weekly.index.min():%Y-%m-%d}"),
         ("Last week", f"{weekly.index.max():%Y-%m-%d}"), ("Lead range", f"0–{MAXLAG} weeks")]
stats_html = "".join(f"<div><div class=label>{k}</div><div class=value>{v}</div></div>" for k, v in stats)

sources = [
    ("Dengue cases", "DGE open data, dengue", "Mexico's General Directorate of Epidemiology (DGE). Hermosillo residents, weekly counts by symptom onset.",
     f"{weekly.index.min():%Y-%m-%d} → {weekly.index.max():%Y-%m-%d}"),  # every analysed week has a record
    ("Precipitation", "NASA GPM IMERG, GPM_3IMERGDL v07", "Daily, Late run, 0.1°. Mean of the grid cells inside the analysis box, summed by week.",
     span(weekly.rain_mm)),
    ("Land surface temperature", "NASA MODIS, MOD11A2 v061", "8-day composites, 1 km, tile h08v06. Mean of good-quality pixels whose centre is inside the urban AGEB footprint, as weekly means.",
     span(weekly.lst_day_c)),
]
sources_html = "".join(
    f"<div><div class=label>{a}</div><div class=name>{b}</div><p>{c}</p><div class=label>Weeks covered</div><div class=mono>{d}</div></div>"
    for a, b, c, d in sources)

# ---- study-area map ----------------------------------------------------------------------------
TILE_H, TILE_V = 8, 6
pix = pd.read_csv(W / "modis_pixel_lst.csv")  # only the pixels used in the weekly series
meta = json.loads((W / "modis_pixel_lst.meta.json").read_text())
geo = json.loads((W / "assets" / "hermosillo_agebs.geojson").read_text())
assert len(pix) == meta["n_used"]


def corner(row, col):  # inverse MODIS sinusoidal: tile pixel corner -> [lon, lat]
    return [round(float(v), 5) for v in cf.pixel_lonlat(row, col, TILE_H, TILE_V)]


def nn(v):
    return None if pd.isna(v) else round(float(v), 2)


pixels = [{"row": int(r.row), "col": int(r.col),
           "p": [corner(r.row + dr, r.col + dc) for dr, dc in ((0, 0), (0, 1), (1, 1), (1, 0))],
           "c": corner(r.row + .5, r.col + .5), "day": nn(r.lst_day_c), "night": nn(r.lst_night_c),
           "nd": int(r.n_day), "nn": int(r.n_night)} for r in pix.itertuples()]
ageb = []  # one entry per AGEB: its rings as [lon, lat] lists (properties dropped, 5 decimals)
for f in geo["features"]:
    g = f["geometry"]
    polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
    ageb.append([[[round(x, 5), round(y, 5)] for x, y in ring] for poly in polys for ring in poly])
Wb, Sb, Eb, Nb = cf.BBOX
cell_c = lambda lo, hi: [round(0.1 * k + 0.05, 2) for k in range(math.floor((lo - 0.05) / 0.1), math.ceil((hi - 0.05) / 0.1) + 1)  # noqa: E731
                         if lo <= 0.1 * k + 0.05 <= hi]  # IMERG 0.1 deg grid: cell centres at x.x5
cells = [[[round(x - .05, 2), round(y - .05, 2)], [round(x + .05, 2), round(y - .05, 2)],
          [round(x + .05, 2), round(y + .05, 2)], [round(x - .05, 2), round(y + .05, 2)]]
         for x in cell_c(Wb, Eb) for y in cell_c(Sb, Nb)]
pts = [c for a in ageb for ring in a for c in ring] + [c for q in pixels for c in q["p"]] + [c for q in cells for c in q]
ab = [c for a in ageb for ring in a for c in ring]
ab_w, ab_e = min(c[0] for c in ab), max(c[0] for c in ab)
ab_s, ab_n = min(c[1] for c in ab), max(c[1] for c in ab)
ext = [math.floor(min(c[0] for c in pts) * 100) / 100, math.ceil(max(c[0] for c in pts) * 100) / 100,
       math.floor(min(c[1] for c in pts) * 100) / 100, math.ceil(max(c[1] for c in pts) * 100) / 100]
data["map"] = {"ageb": ageb, "pixels": pixels, "cells": cells, "bbox": [Wb, Sb, Eb, Nb], "ext": ext,
               "range": {"day": [float(pix.lst_day_c.min()), float(pix.lst_day_c.max())],
                         "night": [float(pix.lst_night_c.min()), float(pix.lst_night_c.max())]}}
sides = [n for n, out in (("west", ab_w < Wb), ("south", ab_s < Sb), ("east", ab_e > Eb), ("north", ab_n > Nb)) if out]
mn = lambda v: f"{v:.3f}".replace("-", "−")  # noqa: E731
map_note = (f"<strong>IMERG box.</strong> Rain is averaged over the {len(cells)} IMERG cells whose centres fall in the analysis box. "
            f"The urban footprint extends beyond the box on the {', '.join(sides)}: AGEB boundaries reach {mn(ab_w)}° longitude and "
            f"{mn(ab_s)}° latitude, against {mn(Wb)}° and {mn(Sb)}° for the box, so the rain series covers part of the city."
            if sides else f"<strong>IMERG box.</strong> Rain is averaged over the {len(cells)} IMERG cells in the analysis box, which contains the AGEB footprint.")
map_note += (f'</p><p class="note"><strong>MODIS pixels.</strong> The temperature series averages the {len(pixels)} 1 km pixels whose centre '
             f"lies inside the union of the {len(ageb)} AGEB polygons. Pixels outside the urban footprint are neither used nor drawn.")
map_caption = (f"Thin grey lines: {len(ageb)} urban AGEB boundaries (INEGI, Marco Geoestadístico, the national geostatistical framework). "
               f"Green rectangle: analysis box used for IMERG (west {mn(Wb)}°, south {mn(Sb)}°, east {mn(Eb)}°, north {mn(Nb)}°). "
               f"Blue squares: the {len(cells)} IMERG 0.1° cells whose centres fall inside the box. "
               f"Colour: mean MODIS land surface temperature (tile h08v06) of each of the {len(pixels)} 1 km pixels used, "
               f"over up to {meta['composites']} good-quality 8-day composites from {meta['first']} to {meta['last']}. "
               "Hover a pixel for its values.")
pix_limit = (f"MODIS averages the {len(pixels)} 1 km pixels whose centre is inside the AGEB footprint, while IMERG averages the "
             f"{len(cells)} cells in the analysis box, which covers only part of the footprint." if sides else
             f"MODIS averages the {len(pixels)} 1 km pixels whose centre is inside the AGEB footprint; IMERG averages the {len(cells)} cells in the analysis box.")
n_gap = int(weekly.lst_night_c.isna().sum())
gap_limit = (f"<li>{n_gap} week{'s' if n_gap != 1 else ''} lack night temperature because no good-quality urban pixel was available in the composite.</li>"
             if n_gap else "")

logo = base64.b64encode((W / "assets" / "rubisco.png").read_bytes()).decode()
echarts = (W / "assets" / "echarts.min.js").read_text()
assert "</script" not in echarts

TEMPLATE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Satellite rain and heat vs dengue in Hermosillo</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Source+Serif+4:wght@600&display=swap">
<style>
:root{--bg:#1a1a1a;--fg:#e8e6e1;--muted:#9a978f;--line:rgba(232,230,225,.14);--accent:#9fbe82;
--serif:'Source Serif 4',Georgia,'Times New Roman',serif;--sans:Inter,system-ui,-apple-system,'Segoe UI',Helvetica,Arial,sans-serif}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:400 16px/1.6 var(--sans);-webkit-font-smoothing:antialiased}
main{max-width:960px;margin:0 auto;padding:40px 16px 64px}
header{padding-bottom:32px}
.logo{height:64px;width:auto;filter:invert(1);display:block;margin-bottom:32px}
.eyebrow,.label,th{font-size:12px;font-weight:600;letter-spacing:.16em;text-transform:uppercase}
.eyebrow{color:var(--accent);margin:0 0 12px}
.label,th{color:var(--muted);margin-bottom:4px}
h1,h2{font-family:var(--serif);font-weight:600;line-height:1.15;margin:0}
h1{font-size:clamp(32px,5vw,48px);margin-bottom:16px}
h2{font-size:26px;margin-bottom:16px}
section{border-top:1px solid var(--line);padding:32px 0}
p{margin:0 0 12px;max-width:68ch}
a{color:var(--accent)}
.lede{font-size:18px;color:var(--fg)}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:24px 32px}
.stats{grid-template-columns:repeat(auto-fit,minmax(140px,1fr));margin-top:24px}
.value{font-family:var(--serif);font-weight:600;font-size:28px;line-height:1.2}
.name{font-weight:600;margin-bottom:6px}
.mono{font-variant-numeric:tabular-nums;color:var(--fg)}
.muted{color:var(--muted)}
.rho{text-transform:none}
.chart{width:100%;height:380px}
.legend{display:flex;flex-wrap:wrap;gap:6px 16px;font-size:12px;margin:0 0 8px}
.legend span{display:inline-flex;align-items:center;white-space:nowrap}
.legend i{display:inline-block;width:14px;height:0;border-top:3px solid;margin-right:6px}
.legend i.dash{border-top-style:dashed;border-top-width:2px}
.legend i.box{width:12px;height:12px;border:1.5px solid;margin-right:6px}
.mapgrid{display:grid;grid-template-columns:minmax(0,560px) minmax(0,1fr);grid-template-areas:"map tabs" "map side";grid-template-rows:auto 1fr;gap:0 32px}
.mapgrid .tabs{grid-area:tabs}#map{grid-area:map;width:100%}.mapside{grid-area:side;padding-top:8px}
.bar{height:10px;border-radius:2px;margin-top:4px}
.scale{display:flex;justify-content:space-between;font-size:12px;color:var(--muted);font-variant-numeric:tabular-nums;margin-top:4px}
.note{border-left:2px solid var(--accent);padding-left:12px;font-size:14px;margin:16px 0 0}
@media (max-width:760px){
.mapgrid{grid-template-columns:minmax(0,1fr);grid-template-areas:"tabs" "map" "side"}
.chart{height:320px}h2{font-size:22px}.value{font-size:24px}
}
figcaption{color:var(--muted);font-size:14px;margin-top:8px;max-width:80ch}
figure{margin:0 0 40px}
.tabs{display:flex;gap:24px;margin:0 0 8px;border-bottom:1px solid var(--line)}
.tabs button{background:none;border:0;border-bottom:2px solid transparent;color:var(--muted);font:600 12px var(--sans);letter-spacing:.16em;text-transform:uppercase;padding:8px 0;cursor:pointer;margin-bottom:-1px}
.tabs button[aria-pressed=true]{color:var(--accent);border-bottom-color:var(--accent)}
.tabs button:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.tablewrap{overflow-x:auto}
table{border-collapse:collapse;width:100%;font-size:14px;margin:16px 0 24px}
th{text-align:left;padding:8px 12px 8px 0;border-bottom:1px solid var(--line);white-space:nowrap}
td{padding:8px 12px 8px 0;border-bottom:1px solid var(--line);white-space:nowrap}
.num{text-align:right;font-variant-numeric:tabular-nums}th.num{text-align:right}
ul{padding-left:20px;max-width:72ch}li{margin-bottom:8px}
footer{border-top:1px solid var(--line);padding-top:24px;color:var(--muted);font-size:13px}
</style></head><body><main>
<header>
<img class="logo" alt="Rubisco" src="data:image/png;base64,__LOGO__">
<p class="eyebrow">AGU 2026 · Earthaccess hackathon</p>
<h1>Satellite rain and heat vs dengue in Hermosillo</h1>
<p class="lede">Do rainfall and land surface temperature observed by NASA satellites lead weekly dengue cases in Hermosillo, Sonora, and at what lag?</p>
<div class="grid stats">__STATS__</div>
</header>

<section>
<p class="eyebrow">Research question</p>
<h2>Is there a lagged satellite signal?</h2>
<p>This work extends section 5.5 of Gamez Badouin, <em>Operationalizing Planetary Boundaries for Public Health</em> (AGU26 poster GH13D-3153, <a href="https://rubisco.science/agu2026">rubisco.science/agu2026</a>). There, ERA5-Land climate gave no stable gain over climatology in 4-week-ahead dengue forecasts for 2024–2026. Here we ask whether NASA satellite observations over Hermosillo carry a lagged signal for weekly dengue cases.</p>
<p>Confirmed cases are the primary target and confirmed + probable cases a sensitivity check. The most recent weeks are excluded because their reporting is incomplete. Counts of 1 or 2 are hidden (k=3).</p>
</section>

<section>
<p class="eyebrow">Data</p>
<h2>Three public sources</h2>
<div class="grid">__SOURCES__</div>
</section>

<section>
<p class="eyebrow">Study area</p>
<h2>Where the satellites look</h2>
<figure>
<div class="mapgrid">
<div class="tabs" role="group" aria-label="Time of day"><button type="button" data-m="day" aria-pressed="true">Day</button><button type="button" data-m="night" aria-pressed="false">Night</button></div>
<div id="map" role="img" aria-label="Map of urban Hermosillo with AGEB boundaries, the analysis box, IMERG cells and MODIS pixels coloured by mean land surface temperature"></div>
<div class="mapside">
<div class="label" id="scale-title">Mean land surface temperature</div>
<div class="bar" id="bar"></div><div class="scale"><span id="lo"></span><span id="hi"></span></div>
<div class="legend" style="margin-top:16px"><span><i style="border-color:rgba(232,230,225,.5);border-top-width:1px"></i>AGEB boundary</span><span><i class="box" style="border-color:#9fbe82"></i>IMERG box</span><span><i class="box" style="border-color:#6fa8dc"></i>IMERG cell</span></div>
<p class="note">__MAPNOTE__</p>
</div>
</div>
<figcaption>__MAPCAPTION__</figcaption>
</figure>
</section>

<section>
<p class="eyebrow">Charts</p>
<h2>Cases and climate, week by week</h2>
<figure><div class="legend" id="l1"></div><div id="c1" class="chart" role="img" aria-label="Weekly dengue cases and IMERG rain"></div>
<figcaption>Bars: dengue cases by week of symptom onset (DGE). Weeks with 1–2 cases are hidden (k=3). Line: IMERG rain, weekly total (right axis).</figcaption></figure>
<figure><div class="legend" id="l2"></div><div id="c2" class="chart" role="img" aria-label="Weekly MODIS land surface temperature, day and night"></div>
<figcaption>MODIS land surface temperature over urban Hermosillo, weekly mean of the 8-day composites.</figcaption></figure>
<figure>
<div class="tabs" role="group" aria-label="Case definition"><button type="button" data-t="confirmed" aria-pressed="true">Confirmed</button><button type="button" data-t="cases" aria-pressed="false">Confirmed + probable</button></div>
<div class="legend" id="l3" style="margin-top:12px"></div><div id="c3" class="chart" role="img" aria-label="Spearman correlation by lead time, same year and swapped year"></div>
<figcaption>Spearman ρ between weekly cases and climate measured N weeks earlier. Solid: same year. Dashed: control that pairs 2026 cases with the 2025 climate of the same week of the year, and the reverse. If the wrong year correlates as well, the pattern is seasonality, not weather.</figcaption></figure>
</section>

<section>
<p class="eyebrow">Results</p>
<h2>What the correlations show</h2>
<p>Strongest association by climate series, confirmed cases:</p>
<ul>__BULLETS__</ul>
<p>__SENS__</p>
<div class="tablewrap"><table>
<thead><tr><th>Cases</th><th>Climate</th><th class="num">Best lead</th><th class="num"><span class="rho">ρ</span> same year</th><th class="num"><span class="rho">ρ</span> swapped, same lead</th><th class="num"><span class="rho">ρ</span> swapped, best</th><th class="num">Pairs</th></tr></thead>
<tbody>__TABLE__</tbody></table></div>
</section>

<section>
<p class="eyebrow">Limits</p>
<h2>How far to trust this</h2>
<ul>
<li>Short record: __NWEEKS__ weekly observations, so a few seasons at most. Neighbouring weeks are strongly autocorrelated and no significance tests are applied.</li>
<li>This is an association at a lag, not a causal estimate, and not forecast skill against a climatology baseline.</li>
<li>Rain and temperature share the annual cycle with dengue. The swapped-year control reduces, but does not remove, that confounding.</li>
<li>Resolution: one municipal series. A MODIS pixel is 1 km and IMERG cells are 0.1°, so intra-urban differences are not resolved.</li>
<li>__HIDDEN__ weeks have 1–2 confirmed cases and are hidden (k=3), so they are missing from the chart; the correlations were computed on the full counts.</li>
<li>__PIXLIMIT__</li>
__GAPLIMIT__
<li>IMERG Late run is used for the whole period and was not checked against rain gauges.</li>
</ul>
</section>

<footer>
<p>Built by <code>work/build_report.py</code> from <code>work/weekly_joined.csv</code> and <code>work/lag_correlations.csv</code>. Dengue data: Mexico's General Directorate of Epidemiology (DGE) open data. Climate data: NASA GPM IMERG and MODIS, accessed with earthaccess. AGEB boundaries: INEGI, Marco Geoestadístico (WGS84). Charts: Apache ECharts (Apache-2.0). Based on Gamez Badouin, AGU26 GH13D-3153, <a href="https://rubisco.science/agu2026">rubisco.science/agu2026</a>.</p>
</footer>
</main>

<script id="data" type="application/json">__DATA__</script>
<script>__ECHARTS__</script>
<script>
const D = JSON.parse(document.getElementById('data').textContent);
const C = {fg:'#e8e6e1', muted:'#9a978f', line:'rgba(232,230,225,.14)', accent:'#9fbe82', rain:'#6fa8dc', day:'#e0a458', night:'#c49be0'};
const font = getComputedStyle(document.body).fontFamily;
const MONTHS = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
const shortDate = (v) => MONTHS[+v.slice(5, 7) - 1] + ' ' + v.slice(0, 4);
const tooltipBase = {backgroundColor:'#242424', borderColor:'rgba(232,230,225,.2)', textStyle:{color:C.fg, fontFamily:font, fontSize:13}, confine:true};
// legends are HTML (wrap on any width, never cover the plot); grid.containLabel keeps axis labels inside the canvas
const base = () => ({
  backgroundColor:'transparent', textStyle:{fontFamily:font, color:C.muted},
  tooltip:{trigger:'axis', ...tooltipBase},
  grid:{left:8, right:20, top:36, bottom:8, containLabel:true}
});
const axisX = () => ({type:'category', data:D.dates, axisLine:{lineStyle:{color:C.line}}, axisTick:{show:false},
  axisLabel:{color:C.muted, hideOverlap:true, formatter:shortDate}});
const axisY = (name, o={}) => Object.assign({type:'value', name, nameTextStyle:{color:C.muted, align:'left'},
  axisLabel:{color:C.muted}, splitLine:{lineStyle:{color:C.line}}, axisLine:{show:false}}, o);
const dot = (c) => `<span style="display:inline-block;width:8px;height:8px;border-radius:50%;background:${c};margin-right:6px"></span>`;
const tip = (title, row) => (ps) => `<div style="font-weight:600;margin-bottom:4px">${title(ps[0])}</div>` +
  ps.map(p => `<div>${dot(p.color)}${p.seriesName}: <b>${row(p)}</b></div>`).join('');
const week = (p) => 'Week of ' + p.axisValue;
const legend = (id, items) => { document.getElementById(id).innerHTML = items.map(i =>
  `<span><i class="${i.kind || ''}" style="border-color:${i.color}"></i>${i.label}</span>`).join(''); };
const pressed = (sel, on) => document.querySelectorAll(sel).forEach(x => x.setAttribute('aria-pressed', x === on));

const charts = [];
const mk = (id, opt) => { const c = echarts.init(document.getElementById(id), null, {renderer:'canvas'}); c.setOption(opt); charts.push(c); return c; };

legend('l1', [{color:C.accent, label:'Confirmed'}, {color:'rgba(159,190,130,.4)', label:'Confirmed + probable'}, {color:C.rain, label:'IMERG rain'}]);
mk('c1', Object.assign(base(), {
  tooltip:{...base().tooltip, formatter: tip(week, p => p.seriesName === 'IMERG rain' ? (p.data == null ? '—' : p.data + ' mm') : (p.data == null ? 'hidden (1–2, k=3)' : p.data))},
  xAxis: axisX(),
  yAxis:[axisY('Cases / week'), axisY('Rain, mm / week', {splitLine:{show:false}, nameTextStyle:{color:C.muted, align:'right'}})],
  series:[
    {name:'Confirmed + probable', type:'bar', data:D.cases, itemStyle:{color:'rgba(159,190,130,.35)'}, barGap:'-100%', barCategoryGap:'20%'},
    {name:'Confirmed', type:'bar', data:D.confirmed, itemStyle:{color:C.accent}},
    {name:'IMERG rain', type:'line', yAxisIndex:1, data:D.rain, showSymbol:false, lineStyle:{width:1.5, color:C.rain}, itemStyle:{color:C.rain}}
  ]
}));

legend('l2', [{color:C.day, label:'Day'}, {color:C.night, label:'Night'}]);
mk('c2', Object.assign(base(), {
  tooltip:{...base().tooltip, formatter: tip(week, p => p.data == null ? '—' : p.data + ' °C')},
  xAxis: axisX(), yAxis: axisY('LST, °C', {scale:true}),
  series:[
    {name:'Day', type:'line', data:D.day, showSymbol:false, lineStyle:{width:2, color:C.day}, itemStyle:{color:C.day}},
    {name:'Night', type:'line', data:D.night, showSymbol:false, lineStyle:{width:2, color:C.night}, itemStyle:{color:C.night}}
  ]
}));

const drivers = [['rain_mm', C.rain], ['lst_day_c', C.day], ['lst_night_c', C.night]];
legend('l3', drivers.map(([d, col]) => ({color:col, label:D.labels[d]})).concat(
  [{color:C.muted, label:'Same year'}, {color:C.muted, kind:'dash', label:'Swapped year'}]));
const lagsAxis = Array.from({length: D.lags.confirmed['rain_mm|same_year'].length}, (_, i) => i);
const c3 = mk('c3', {});
function draw3(t) {
  const series = [];
  drivers.forEach(([d, col], i) => ['same_year', 'swapped_year'].forEach(s => series.push({
    name: D.labels[d] + (s === 'same_year' ? ' · same year' : ' · swapped year'), type:'line',
    data: D.lags[t][d + '|' + s], showSymbol: s === 'same_year', symbolSize:6,
    lineStyle:{width: s === 'same_year' ? 2 : 1.5, type: s === 'same_year' ? 'solid' : 'dashed', color:col}, itemStyle:{color:col},
    ...(i === 0 && s === 'same_year' ? {markLine:{silent:true, symbol:'none', label:{show:false}, lineStyle:{color:'rgba(232,230,225,.35)', width:1}, data:[{yAxis:0}]}} : {})
  })));
  c3.setOption({...base(),
    grid:{...base().grid, bottom:32},
    tooltip:{...base().tooltip, formatter: tip(p => 'Climate leads cases by ' + p.axisValue + ' weeks', p => (p.data.value == null ? '—' : (p.data.value > 0 ? '+' : '−') + Math.abs(p.data.value).toFixed(2)) + ' <span style="color:#9a978f">(n = ' + p.data.n + ')</span>')},
    xAxis:{type:'category', data:lagsAxis, name:'Climate leads cases by (weeks)', nameLocation:'middle', nameGap:26, nameTextStyle:{color:C.muted},
      axisLine:{lineStyle:{color:C.line}}, axisTick:{show:false}, axisLabel:{color:C.muted, hideOverlap:true}},
    yAxis: axisY('Spearman ρ', {min:D.ymin, max:D.ymax}),
    series}, true);
}
draw3('confirmed');
document.querySelectorAll('[data-t]').forEach(b => b.addEventListener('click', () => { pressed('[data-t]', b); draw3(b.dataset.t); }));

// ---- study-area map: cartesian lon/lat axes, equal scale, no tiles ----
const M = D.map, mapEl = document.getElementById('map');
const GL = 56, GR = 8, GT = 8, GB = 28;
const ramp = ['#440154', '#3b528b', '#21918c', '#5ec962', '#fde725'];  // viridis stops
const rgb = (h) => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
const color = (t) => { t = Math.max(0, Math.min(1, t)); const x = t * (ramp.length - 1), i = Math.min(Math.floor(x), ramp.length - 2), f = x - i;
  const a = rgb(ramp[i]), b = rgb(ramp[i + 1]); return 'rgb(' + a.map((v, k) => Math.round(v + (b[k] - v) * f)).join(',') + ')'; };
const kx = Math.cos((M.ext[2] + M.ext[3]) / 2 * Math.PI / 180);
function fitMap() {  // height from width so that 1 degree of latitude and longitude*cos(lat) have the same pixel size
  const inner = mapEl.clientWidth - GL - GR;
  const h = Math.round(inner * (M.ext[3] - M.ext[2]) / ((M.ext[1] - M.ext[0]) * kx)) + GT + GB;
  if (Math.abs(mapEl.clientHeight - h) > 1) mapEl.style.height = h + 'px';
}
fitMap();
const mapChart = mk('map', {});
let mode = 'day';
const val = (v, n) => v == null ? '—' : v.toFixed(1) + ' °C <span style="color:#9a978f">(n = ' + n + ')</span>';
const pixTip = (p) => `<div style="font-weight:600;margin-bottom:4px">MODIS pixel · row ${p.row}, col ${p.col}</div>` +
  `<div style="color:#9a978f;margin-bottom:4px">Centre ${p.c[1].toFixed(4)}°N, ${Math.abs(p.c[0]).toFixed(4)}°W</div>` +
  `<div>${mode === 'day' ? '<b>' : ''}Day: ${val(p.day, p.nd)}${mode === 'day' ? '</b>' : ''}</div>` +
  `<div>${mode === 'night' ? '<b>' : ''}Night: ${val(p.night, p.nn)}${mode === 'night' ? '</b>' : ''}</div>`;
const lonAxis = {type:'value', min:M.ext[0], max:M.ext[1], interval:0.05, axisLine:{lineStyle:{color:C.line}}, axisTick:{show:false}, splitLine:{show:false},
  axisLabel:{color:C.muted, fontSize:11, hideOverlap:true, formatter:(v) => Math.abs(v).toFixed(2) + '°' + (v < 0 ? 'W' : 'E')}};
const latAxis = {...lonAxis, min:M.ext[2], max:M.ext[3], axisLabel:{...lonAxis.axisLabel, formatter:(v) => v.toFixed(2) + '°' + (v < 0 ? 'S' : 'N')}};
const poly = (api, pts, style) => ({type:'polygon', shape:{points: pts.map(c => api.coord(c))}, style});
const one = (id, pts, style) => ({id, type:'custom', silent:true, data:[[0]], renderItem:(params, api) => poly(api, pts, style)});
const rect = (b) => [[b[0], b[1]], [b[2], b[1]], [b[2], b[3]], [b[0], b[3]]];
function drawMap() {
  const [lo, hi] = M.range[mode];
  mapChart.setOption({
    backgroundColor:'transparent', textStyle:{fontFamily:font, color:C.muted},
    tooltip:{trigger:'item', ...tooltipBase, formatter:(p) => p.seriesId === 'px' ? pixTip(M.pixels[p.dataIndex]) : ''},
    grid:{left:GL, right:GR, top:GT, bottom:GB}, xAxis:lonAxis, yAxis:latAxis,
    series:[
      {id:'px', type:'custom', data:M.pixels.map((_, i) => [i]), renderItem:(params, api) => { const p = M.pixels[params.dataIndex], v = p[mode];
        return poly(api, p.p, {fill: v == null ? 'none' : color((v - lo) / (hi - lo)), stroke:'rgba(26,26,26,.55)', lineWidth:0.5}); }},
      {id:'ageb', type:'custom', silent:true, data:M.ageb.map((_, i) => [i]), renderItem:(params, api) => ({type:'group',
        children: M.ageb[params.dataIndex].map(r => poly(api, r, {fill:'none', stroke:'rgba(232,230,225,.3)', lineWidth:0.6}))})},
      {id:'cells', type:'custom', silent:true, data:M.cells.map((_, i) => [i]), renderItem:(params, api) =>
        poly(api, M.cells[params.dataIndex], {fill:'none', stroke:C.rain, lineWidth:1.5})},
      one('bbox-halo', rect(M.bbox), {fill:'none', stroke:'rgba(26,26,26,.8)', lineWidth:5}),
      one('bbox', rect(M.bbox), {fill:'none', stroke:C.accent, lineWidth:2})
    ]
  }, true);
  document.getElementById('bar').style.background = 'linear-gradient(90deg,' + ramp.join(',') + ')';
  document.getElementById('lo').textContent = lo.toFixed(1) + ' °C';
  document.getElementById('hi').textContent = hi.toFixed(1) + ' °C';
  document.getElementById('scale-title').textContent = 'Mean ' + (mode === 'day' ? 'daytime' : 'night-time') + ' land surface temperature';
}
drawMap();
document.querySelectorAll('[data-m]').forEach(b => b.addEventListener('click', () => { pressed('[data-m]', b); mode = b.dataset.m; drawMap(); }));

const refit = () => { fitMap(); charts.forEach(c => c.resize()); };
window.addEventListener('resize', refit);
if (window.ResizeObserver) new ResizeObserver(refit).observe(document.querySelector('main'));
</script>
</body></html>
"""

html = TEMPLATE
for key, val in {
    "__LOGO__": logo, "__STATS__": stats_html, "__SOURCES__": sources_html,
    "__BULLETS__": "".join(sentence(r) for r in primary), "__SENS__": sens_note, "__TABLE__": table,
    "__NWEEKS__": str(n_weeks), "__HIDDEN__": str(hidden),
    "__MAPNOTE__": map_note, "__PIXLIMIT__": pix_limit, "__GAPLIMIT__": gap_limit, "__MAPCAPTION__": map_caption,
    "__DATA__": json.dumps(data).replace("</", "<\\/"),
}.items():
    html = html.replace(key, val)
html = html.replace("__ECHARTS__", echarts)  # last: the library text must not be scanned for tokens
(W / "report.html").write_text(html, encoding="utf-8")
print(f"wrote {W / 'report.html'} ({len(html) / 1e6:.2f} MB)")
