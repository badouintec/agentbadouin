# Rain, heat and dengue in Hermosillo: a lagged-association study with NASA satellite data

**AGU 2026 earthaccess hackathon · workflow report**

- **Participant (GitHub):** `badouintec`
- **Date of the session:** 2026-12-09
- **Agents (two):**
  - **Coordinating agent:** Claude Code in the Claude desktop app on macOS (Claude Opus 5.5, the participant's own account). It did the start-up, the dengue data, the MODIS data and the first versions of the scripts, and then acted as coordinator: the participant talked to it and it relayed instructions to the working agent.
  - **Working agent:** Claude Code CLI on the hackathon credits (Claude Sonnet 5.5), from the IMERG download onward. It wrote this report.
  - Many of the messages the working agent received were written by the coordinating agent, not by the participant. This report says which is which.
- **Base paper:** Gamez Badouin, *Operationalizing Planetary Boundaries for Public Health*, AGU26 poster GH13D-3153, working manuscript v0.20, <https://rubisco.science/agu2026> (sections 5.3, 5.4, 5.5).
- **Interactive report:** <https://badouintec.github.io/agentbadouin/work/report.html> (see [Interactive report](#interactive-report)).

**How to read this report.** Statements under *Observed* are backed by files in the participant's fork and are cited. Statements under *Interpretation* are the working agent's reading of those facts and are labelled as such. Anything the evidence does not support is marked `Unknown`.

In one paragraph: in one working session the participant, a coordinating agent and a working agent assembled, from open sources, a weekly dengue series for Hermosillo and two NASA satellite climate series over the same city, and asked whether rainfall or land surface temperature leads dengue cases, and by how many weeks. Rain stands out; temperature mostly traces the seasons. Along the way the work produced a self-contained interactive report, and a map drawn for that report exposed an error in how the MODIS pixels had been selected. The error was corrected and the results barely moved.

## Research objective

Do rainfall and land surface temperature over Hermosillo, Sonora (Mexico), observed by NASA satellites, lead weekly dengue cases among Hermosillo residents in 2025–2026, and at what lag?

The question extends section 5.5 of the participant's paper. As relayed by the coordinating agent, which read sections 3, 4.3–4.6, 5.3–5.5 and the discussion at rubisco.science/agu2026 (the working agent that wrote this report did not read the manuscript, and the figures quoted here were not independently checked), that section used ERA5-Land climate and 127 reconstructed issue dates and found no stable gain of observed climate over climatology for 4-week-ahead dengue forecasts in 2024–2026. This hackathon asks a narrower, descriptive question with different inputs: whether NASA satellite observations carry a *lagged signal* for weekly confirmed cases. It is a lagged-association study. It is not a forecast-skill comparison against a climatology baseline, and it makes no causal claim.

Four design rules were taken from the paper by the coordinating agent (the participant asked for the paper to be integrated into the workflow, but did not specify these rules) and applied before the analysis was run: weeks too recent to be complete are excluded (week starts after 2026-11-08); confirmed cases are the primary target and confirmed + probable the sensitivity check; a swapped-year control pairs 2026 cases with the 2025 climate of the same week of the year, and the reverse, to separate seasonality from weather; and counts of 1 or 2 are suppressed in every figure and report (k=3).

## Workflow

**Setting up and choosing the question.** The coordinating agent cloned the participant's fork, created a Python 3.12 environment with `uv`, installed `earthaccess` 1.0.0 and confirmed that an unauthenticated search of NASA's Common Metadata Repository worked. Authenticated downloads had to wait for the participant, who completed Earthdata Login in their own terminal; the credentials went to `~/.netrc` and were never shown to either agent. The participant also activated the hackathon credits later used by the working agent. The coordinating agent proposed two candidate questions drawn from the participant's Sonora public-health work, and the participant picked this one.

**The cases.** The coordinating agent built the weekly dengue series from the open data of Mexico's General Directorate of Epidemiology (DGE): the 2025 file (`datos_abiertos_dengue_261225.zip`) and the 2026 file (`datos_abiertos_dengue_021226.zip`), filtered to residents of state 26, municipality 030 (Hermosillo) and binned by week of symptom onset, weeks starting on Sunday. The link to the 2025 file was not on the DGE page, only in its 2025 PDF index, and the coordinating agent found it there. Case-level rows were read in memory and never stored; only the weekly aggregate was written to disk.

**The satellites.** Searching NASA's catalogue for 2025–2026 showed that the daily Late-run precipitation product `GPM_3IMERGDL` v07 runs to 2026-12-08, while the Final run stops at 2025-09-30, so the Late run was used throughout for consistency. For temperature, `MOD11A2` v061 (8-day, 1 km, tile h08v06) runs to 2026-11-25, while the alternative `VNP21A2` stops at 2026-11-01. MODIS granules were downloaded (578 MB, staged under `data/`, not committed). IMERG was not downloaded whole: each ~26 MB daily granule was read remotely with byte-range access, keeping only the four 0.1° cells over the city. The first serial run, started by the working agent, was cut short after 40 of 707 days; the coordinating agent asked for it to be faster, and the working agent made the reads parallel, validated the new version against the 9 overlapping days already read serially, and finished the series.

**Analysis.** A first version of the analysis script came from the coordinating agent; the working agent reworked it to the paper-aligned design above and computed Spearman correlations between weekly cases and climate measured 0–16 weeks earlier, for three climate series (IMERG rain, MODIS day temperature, MODIS night temperature), two case definitions and two pairings (same year and swapped year). Two defects surfaced when the script first ran on real data: a MODIS composite had been downloaded twice (a reprocessed version of the same date, with identical values), and the weekly index was being defined by whichever series happened to be shortest. Both were fixed.

**The interactive report.** The participant then asked for a single-file HTML report in their Rubisco visual identity, with interactive charts, built only from the analysis outputs. The working agent wrote `work/build_report.py`, checked the result in headless Chrome and corrected two visible defects found on a screenshot (a capital Greek rho in table headers, and a truncated legend). The participant then reported that the charts overlapped on a phone and asked for a map, which led to the most consequential episode of the session, described next.

**An error found by drawing a map.** To draw the MODIS pixels used for the temperature series, the working agent inverted the MODIS sinusoidal projection for each pixel and plotted them. The picture was unmistakable: the pixel window, a rectangle of 684 pixels (rows 99:118, columns 344:380 of the tile), was a skewed parallelogram on the ground, because at this longitude the tile's columns lean against the meridians. It had been derived as the bounding rectangle of the lon/lat analysis box in the tile's own grid, and only 321 of its 684 pixel centres lay inside that box. The coordinating agent, which had written the original window code, declared this an error in its own cut, not a decision, and set the rule: keep the lon/lat box for IMERG only, and for MODIS use the pixels whose centre falls inside the union of the 585 urban AGEB polygons (INEGI Marco Geoestadístico), which it had extracted from a local copy held in another repository. The working agent rebuilt the cut from every vertex of that footprint, which yields 229 pixels, regenerated the series from the local granules, re-ran the analysis and rebuilt the report. Details and effect are below.

## NASA data and resources

| Resource | Use | Notes |
|---|---|---|
| `GPM_3IMERGDL` v07 (IMERG Late run, daily, 0.1°) | Rain | 707 daily granules, 2025-01-01 to 2026-12-08; mean of the 4 cells whose centres fall in the box (-111.07, 29.02, -110.90, 29.17); read with `earthaccess.open` byte-range access and `h5netcdf` |
| `MOD11A2` v061 (Terra, 8-day, 1 km, tile h08v06) | Land surface temperature | 89 granules downloaded, 88 unique composites (2025-01-01 to 2026-11-25); good-quality pixels only (mandatory QC 0, or 1 with LST error ≤ 2 K); read with `pyhdf` |
| NASA CMR search via `earthaccess` | Discovery | Collection and granule counts above |
| DGE open dengue data (Mexico) | Cases | Not a NASA resource; the study's outcome variable |
| INEGI Marco Geoestadístico, 585 urban AGEB polygons (WGS84) | MODIS footprint and map | Not a NASA resource. Extracted by the coordinating agent from a local copy of the Marco Geoestadístico held in another repository, and saved as `work/assets/hermosillo_agebs.geojson` |
| `earthaccess` 1.0.0, `xarray`, `h5netcdf`, `netCDF4`, `pyhdf`, `pandas`, `shapely` 2.2.0, `matplotlib`, Apache ECharts 6.1.0 | Tooling | Python 3.12 environment in `.venv` (not committed) |

## Results

### Observed

**Data produced.** The DGE series has 4,829 Hermosillo-resident notifications with 2025–2026 onset: 2,038 confirmed (722 in 2025, 1,316 in 2026), 1,580 probable and 1,211 discarded (journal entry of 16:25). The analysis uses 97 weekly observations, weeks starting 2025-01-05 to 2026-11-08. In 11 of those weeks the confirmed count is 1 or 2 and is hidden under k=3; the correlations were computed on the full counts, and only the published artefacts hide them. The IMERG series has 707 daily values totalling 753.5 mm over the period, with no failed granule. The MODIS series has 88 composites, each averaging 229 pixels; the maximum composite-mean daytime temperature is 46.3 °C (composite starting 2025-06-10).

**Timing in the raw weekly series.** The wettest week is the one starting 2025-08-31 (115.3 mm), and five consecutive weeks from 2025-08-03 to 2025-08-31 exceed 25 mm. The highest 2025 week for confirmed cases starts 2025-11-16 (118) and for confirmed + probable 2025-11-09 (254). That is about 11 and 10 weeks after the wettest week. In 2026, the maximum of the whole series, 183 confirmed and 275 confirmed + probable, falls in the last analysed week (2026-11-08); the series is still rising at the cutoff.

**Lagged correlations.** For each series, the lead (in weeks) with the largest absolute Spearman ρ, compared with the swapped-year control at the same lead and at its own best lead. All values after the MODIS correction; *n* is the number of week pairs at the best lead.

| Cases | Climate | Best lead | ρ same year | ρ swapped, same lead | ρ swapped, best (lead) | n |
|---|---|---|---|---|---|---|
| Confirmed (primary) | IMERG rain | 12 wk | +0.55 | +0.27 | +0.36 (10 wk) | 85 |
| Confirmed (primary) | MODIS day | 16 wk | +0.50 | +0.65 | +0.65 (16 wk) | 82 |
| Confirmed (primary) | MODIS night | 16 wk | +0.70 | +0.48 | +0.56 (12 wk) | 82 |
| Confirmed + probable | IMERG rain | 9 wk | +0.55 | +0.33 | +0.39 (8 wk) | 88 |
| Confirmed + probable | MODIS day | 16 wk | +0.56 | +0.65 | +0.65 (16 wk) | 82 |
| Confirmed + probable | MODIS night | 16 wk | +0.74 | +0.50 | +0.59 (12 wk) | 82 |

For both temperature series the strongest lead is the last one tested (16 weeks), so the true peak lead is not identified. No significance tests were run.

**Artifacts** (all in the fork, under `work/`): `climate_fetch.py`, `dengue_cases.py`, `modis_pixels.py`, `analysis.py`, `manifest.py`, `build_report.py`; `weekly_joined.csv`, `lag_correlations.csv`, `modis_pixel_lst.csv` (+ `.meta.json`); `fig_dengue_climate.png`, `fig_lag_correlation.png`; `report.html`; `assets/`. `data/manifest.tsv` lists the 92 staged files with size, modification time and SHA-256; the data files themselves are not in version control.

### Interpretation

Rain is the only one of the three series whose same-year correlation clearly exceeds both of its wrong-year controls (+0.55 against +0.27 at the same lead and +0.36 at best), and the dates above are consistent with it: a wet August followed by the highest case weeks about ten weeks later. Night temperature also exceeds its control, but its correlation climbs steadily to the edge of the lead range and its control follows the same shape, which is what a shared seasonal cycle produces; the working agent reads it as mostly seasonal. Day temperature is correlated at least as strongly with the wrong year's temperature as with the right one, so it carries no lagged signal that the control cannot explain. These are readings of association over roughly two seasons, with one complete epidemic wave (2025) and one still unfolding (2026).

## The MODIS cut error and its correction

**The error (observed).** The original weekly temperature series averaged a rectangular window of 684 pixels in tile coordinates, derived from the lon/lat analysis box. In the sinusoidal grid that rectangle is a parallelogram on the ground; its pixel centres spanned about -111.25° to -110.73° longitude, and only 321 of the 684 lay inside the box. Averaged over 2025–2026, the pixels outside the box were warmer by day (34.33 °C against 33.10 °C inside) and cooler by night (21.23 °C against 22.74 °C). The original journal entry described the series as covering "urban Hermosillo", which it did not. The window was written by the coordinating agent in `climate_fetch.py`; the working agent drew the map that exposed it.

**The correction.** `climate_fetch.py` now builds the MODIS window from every vertex of the urban footprint and averages only good-quality pixels whose centre lies inside the union of the 585 AGEB polygons: 229 pixels in a 26 × 33 window. The lon/lat box now serves IMERG only. The mask was checked against an independent `shapely` point-in-polygon test on a sample (0 mismatches in 99), inverse-projected pixel centres round-trip to their own row and column, and the per-pixel aggregate reproduces the weekly input within 0.005 °C. One composite (2025-12-27) has no good urban night pixel and is left empty; no weekly value is missing as a result.

**Effect on the results (observed).** Confirmed cases, ρ at the best lead, before → after; swapped-year ρ at the same lead in the last column:

| Climate | Best lead | ρ same year | ρ swapped, same lead |
|---|---|---|---|
| IMERG rain | 12 wk | +0.55 → +0.55 | +0.27 → +0.27 |
| MODIS day | 16 wk | +0.49 → +0.50 | +0.66 → +0.65 |
| MODIS night | 16 wk | +0.70 → +0.70 | +0.47 → +0.48 |

Rain does not change because IMERG was not touched. Across all 136 temperature rows of the lag table, the largest change in any ρ is 0.03, and no best lead moved. The interpretation above is unchanged. The error was real but, in this case, small in its consequences; that is a result of checking, not something that could have been assumed beforehand.

## Interactive report

The report is a single self-contained HTML file (about 1.4 MB, ECharts and the Rubisco logo embedded, works offline; the two fonts load when online and fall back to system serif and sans-serif otherwise).

- **Main link (GitHub Pages):** <https://badouintec.github.io/agentbadouin/work/report.html>
- **Source in the fork:** <https://github.com/badouintec/agentbadouin/blob/main/work/report.html>

It contains: a study-area map built with ECharts and no web tiles, showing the 585 AGEB outlines, the analysis box and the four IMERG cells it contains, and the 229 MODIS pixels used, coloured by their mean land surface temperature with a Day/Night selector and a per-pixel tooltip; three interactive charts (weekly confirmed and confirmed + probable cases with IMERG rain on a secondary axis; MODIS day and night temperature; Spearman ρ by lead, same year solid and swapped year dashed, with a selector between the two case definitions); and a results section with a table and a limits section. Every number in its text is computed from `work/weekly_joined.csv` and `work/lag_correlations.csv` at build time, counts of 1–2 are hidden, and it cites the base paper.

Only this Markdown file is submitted to the central reports repository. The HTML lives in the participant's fork. It was checked in headless Chrome at 430 px and 1280 px viewports: no JavaScript errors or warnings were captured by hooks on `window.onerror`, `console.error` and `console.warn`, there is no horizontal overflow, the Night selector and a pixel tooltip behaved as expected, and a sampled tooltip matched the aggregate CSV. It was not tested on real phones or in other browsers.

## Agent contributions

**Coordinating agent (Claude Opus 5.5, desktop app)**

- Set up the environment and proposed the candidate questions.
- Found and assembled the open dengue data (including the 2025 file link in a PDF index) into a weekly series without storing case-level rows.
- Searched the catalogue, compared IMERG Late and Final runs and the two LST products, and downloaded the MODIS granules.
- Wrote the first versions of the scripts, including the original MODIS pixel window, which is the source of the error described above.
- Read the paper (sections 3, 4.3–4.6, 5.3–5.5 and the discussion) and turned it into the concrete design rules; recommended MODIS at municipal scale when the participant asked about ECOSTRESS and Landsat.
- Extracted the 585 AGEB polygons from a local copy of the INEGI framework, declared the MODIS cut an error and fixed the footprint rule.
- Coordinated: relayed the participant's requests to the working agent, in its own words.

**Working agent (Claude Sonnet 5.5, CLI on hackathon credits)**

- Made the IMERG byte-range reader parallel, keeping its resumability, checked it against the earlier serial values, and completed the series.
- Reworked the analysis to the paper-aligned design (week cutoff, primary and sensitivity targets, swapped-year control, k=3) and ran the lag analysis.
- Built the interactive report, including the inverse-sinusoidal geometry for the map, and verified it programmatically.
- Found its own mistakes when tests or pictures exposed them (duplicate composite, index definition), and, by drawing the map, exposed the MODIS window error; implemented the correction and recorded it in the journal.
- Wrote this report, and, at the participant's request relayed by the coordinating agent, published the fork's `work/` artifacts and the HTML on GitHub Pages.

## Human involvement

**Asked for or decided by the participant**

- Chose the research question from two candidates.
- Completed Earthdata Login privately, and activated the hackathon credits.
- Asked whether ECOSTRESS or Landsat would be better than MODIS; the coordinating agent recommended MODIS for the municipal scale and the participant followed that.
- Asked for the paper to be integrated into the workflow.
- Asked for the HTML report in the Rubisco identity with interactive charts.
- Reported the overlapping charts on a phone and asked for the map.
- Asked for an eloquent report that includes the HTML, and for it to be published on GitHub Pages.

**Decided by the coordinating agent, not by the participant**

- The concrete rules taken from the paper: week cutoff, confirmed cases as primary target, swapped-year control, k=3.
- Speeding up the IMERG read.
- Refusing reads outside the fork and copying the logo and ECharts into `work/assets/`. Before the refusal, the working agent had run a few read-only commands in that other repository: directory listings, a file-type check on the logo, a read of the ECharts version string from its `package.json`, a line count of one file, and a content search that returned only file names. It accessed nothing there afterwards.
- Extracting the 585 AGEB from the INEGI framework (local copy in another repository) into `work/assets/`.
- Declaring the MODIS cut an error and fixing the AGEB-footprint rule.

Several early journal entries credit some of these to the participant; the journal entry added with this correction fixes that.

## Efficiency

- **Observed:** the parallel IMERG reader took about 1.8 s per granule in a 16-granule test (28.3 s in total).
- **Estimate, not measured:** the serial reader was put at about 10 s per granule by the coordinating agent; no timing of it was recorded, so the speed-up is indicative only.
- **Unknown:** the total duration of the session, of the full IMERG run, and any comparison with working without the agents. No time-saving claim is made.

## Limitations

- **Short record.** About two seasons, one complete epidemic wave, and one still rising at the cutoff. Neighbouring weeks are strongly autocorrelated, and no significance tests or uncertainty intervals were computed.
- **Edge-of-range leads.** For both temperature series the strongest lead is the maximum tested; a longer range might show a different peak.
- **Not forecast skill.** The study cannot be compared directly with the paper's 4-week-ahead forecast result.
- **Spatial resolution.** One municipal series. A MODIS pixel is 1 km. The four IMERG cells lie in a box that covers only part of the urban footprint, which extends beyond it on all four sides. IMERG Late was used throughout and was not checked against rain gauges.
- **Preliminary recent cases.** The latest weeks are dominated by probable cases; the last weeks were excluded for incompleteness, but earlier recent weeks may still change.
- **Process limitations.** The MODIS window was written by the coordinating agent and was never checked against the box it was derived from until the working agent drew the map. Two journal statements (89 composites; the model name) were wrong, and early journal entries attributed some of the coordinating agent's decisions to the participant and listed one model for the whole session; all were corrected afterwards. The first headless-browser check relied on Chrome's log output, which had not been shown to capture JavaScript errors; later checks used explicit error hooks.

## Scientific value

**Interpretation.** The workflow did not settle whether satellite climate predicts dengue, and was not designed to. What it did give the participant is a reproducible pipeline from open sources to a weekly, privacy-aware dataset; a first descriptive answer in which rain timing separates from the seasonal background and temperature does not, at this resolution and over this record; an explicit, quantified account of one methodological error and its negligible effect; and a shareable report. The natural next steps are a longer record, lead ranges wide enough to locate the temperature peak, uncertainty estimates, and, if the participant wishes, the forecast-skill comparison against climatology that the paper uses.

## Lessons learned

- Draw the geometry before averaging it. A map of the pixel window would have caught the error at the start; the sinusoidal grid is not aligned with longitude, and a lon/lat box is not a pixel rectangle.
- Keep different instruments' footprints explicit: a 0.1° rain box and a 1 km urban mask answer different questions and should be defined separately.
- Add an independent check wherever a transformation is hand-written (here, an inverse projection and a polygon mask), and record the check next to the result.
- Make long remote reads resumable and parallel from the start.
- Verify front-end checks by proving the checker can fail, not by the absence of messages.
- Keep a journal that records corrections as entries, not edits: the audit trail of this report depends on it.

## Participant assessment

1. Did the agent accomplish what you intended?
2. What was its most valuable contribution?
3. What was its biggest mistake or limitation?
4. Would you use this workflow again in your research?
