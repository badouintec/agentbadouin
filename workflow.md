# AGU 2026 Workflow and Journal

This file is both a short guide to the hackathon workflow and the participant's working journal. The agent maintains the journal under `AGENTS.md`. Preserve this guide and existing entries, and append new milestones; never rewrite the file from scratch.

This is not the final report. The final report is written separately under `reports/`.

## How this works

### Before you start

1. Fork this repository to your GitHub account, or use **Use this template** to create your own copy.
2. Clone your copy and open the folder in Claude Code, ChatGPT Codex, OpenCode, or Pi.
3. Optional: run `./start` to configure the Earthaccess inference connection and launch your agent. In a Codespace, run `./start` in the terminal.
4. Start working on your scientific question. The agent will fill in the journal sections below as the work develops.

### During the hackathon

- Work normally on your Earthdata question.
- The agent records only meaningful milestones: dataset discovery, data access, preparation, processing, analysis, visualization, interpretation, failures, blockers, and human decisions.
- You do not need to write a diary or continuously evaluate the agent.
- Do not record every prompt, response, shell command, or tool call.

### Data and work directories

- Put downloaded or staged NASA data in `data/`. Raw and staged files are ignored by Git.
- After downloading or staging data, update `data/manifest.tsv` with one row per staged file: relative path, size in bytes, modified time in UTC, and optionally a SHA-256. The manifest is tracked; the data files are not.
- Put notebooks, analysis scripts, small figures, and notes in `work/`. Commit the code and small artifacts; large intermediate outputs are ignored by `work/.gitignore`.
- Review `data/manifest.tsv` before committing. It contains only relative paths and file stats; never add credentials, signed URLs, or private filenames.

### At the end

1. Ask the agent to finalize the workflow report. A universal prompt is:

   > Finalize the AGU workflow report and prepare it for submission to the earthaccess-agu26/reports repository.

2. Review the report for accuracy and privacy.
3. Complete the participant assessment questions at the end of the report.
4. Explicitly approve submission.
5. The agent opens a pull request to `earthaccess-agu26/reports`.
6. Share the pull request URL with the organizers if you wish.

The report will be visible to people with access to the central repository. Remove or redact anything you do not want to share before approving. The agent must not submit without explicit approval, and it must not merge the pull request automatically.

Submission uses the GitHub CLI (`gh`). If it is not installed, not signed in, or your account lacks access to the central repository, the agent will explain the issue and give you the report file for manual submission.

### Platform notes

- **Claude Code:** reads `CLAUDE.md`, which imports `AGENTS.md`, and discovers the skill in `.claude/skills/`. Use your installed version's skill mechanism.
- **ChatGPT Codex:** reads `AGENTS.md` and can follow `.agents/skills/workflow-postmortem/SKILL.md` directly.
- **OpenCode:** reads `AGENTS.md` and discovers `.agents/skills/`. Mention `@workflow-postmortem` in a prompt to load the skill.
- **Pi:** reads `AGENTS.md` and discovers `.agents/skills/`. Use `/skill:workflow-postmortem` when skill commands are enabled.

The agents share the same instructions, so the workflow is the same in all four. Skill invocation differs by agent and installed version. If the skill cannot be invoked directly, use the universal prompt above.

Final submission uses `gh` and `git`, which work in PowerShell on Windows and in POSIX shells on macOS and Linux.

## Privacy

Do not record API keys, credentials, tokens, passwords, unnecessary personal information, raw NASA datasets, large data files, or private research data that has not been approved for sharing. Only the approved Markdown report is submitted to the central repository.

---

## Research objective

_Record the scientific question or research objective as soon as it is known._

Do rainfall and land surface temperature over Hermosillo, Sonora (Mexico), observed by NASA satellites, lead weekly dengue cases among Hermosillo residents in 2025–2026, and at what lag? Climate: GPM IMERG daily precipitation and MODIS 8-day land surface temperature. Cases: Mexico's Dirección General de Epidemiología (DGE) open dengue data, aggregated to weekly counts by symptom onset.

This hackathon extends section 5.5 of Gamez Badouin, "Operationalizing Planetary Boundaries for Public Health" (AGU26 poster GH13D-3153, working manuscript v0.20, <https://rubisco.science/agu2026>; see also sections 5.3 and 5.4). There, with ERA5-Land and 127 reconstructed issue dates, observed climate gave no stable gain over climatology for 4-week-ahead dengue forecasts (2024–2026). Here we test whether NASA satellite observations over Hermosillo (GPM IMERG precipitation and MODIS land surface temperature) carry a lagged signal for weekly confirmed dengue cases. The analysis is a lagged-association study, not a forecast-skill comparison against a climatology baseline. Following the paper, weeks too recent to be complete are excluded (week starts after 2026-11-08), confirmed cases are the primary target (confirmed + probable is a sensitivity check), a wrong-year climate control separates seasonality from weather, and counts of 1–2 are suppressed in figures and reports (k=3).

## Agent and tools

_Record the agent and tools being used when known._

- Agent: Claude Code (model Claude Opus 5.5) in the Claude desktop app, macOS.
- Environment: local clone of the fork; Python 3.12 virtualenv in `.venv` (created with `uv`, not committed).
- Libraries: `earthaccess` 1.0.0, `xarray` 2026.12.0, `h5netcdf`, `netCDF4`, `pandas`, `matplotlib`.
- Note (added later the same day): the later part of the session (IMERG download, analysis) ran on Claude Sonnet 5.5, not Opus 5.5.

## Milestones

_Append short, factual entries below. Include only the fields that are relevant._

### YYYY-MM-DD HH:MM — Short milestone title

- **Task:** What the agent was trying to accomplish.
- **Resources:** Relevant datasets, dataset identifiers, NASA services, APIs, tools, and libraries.
- **Outcome:** Successful, partially successful, failed, or blocked.
- **Evidence:** Relevant output, artifact path, result identifier, or other verifiable evidence.
- **Human involvement:** Important participant decisions, corrections, or interventions.

### 2026-12-09 15:55 — Local environment set up

- **Task:** Clone the fork and prepare a Python environment for `earthaccess`.
- **Resources:** `badouintec/agentbadouin` (fork of `earthaccess-agu26/agent`), `uv`, `earthaccess` 1.0.0, NASA CMR.
- **Outcome:** Partially successful. Environment works; an unauthenticated CMR collection search returned results. No Earthdata Login credentials are configured on this machine yet (no `~/.netrc`, no `EARTHDATA_*` variables), so authenticated downloads are blocked until the participant logs in.
- **Evidence:** `.venv/bin/python -c "import earthaccess; earthaccess.search_datasets(keyword='MODIS NDVI', count=2)"` returned 2 collections.
- **Human involvement:** Participant asked the agent to follow the hackathon repository workflow; `./start` (Earthaccess inference enrollment) was not run because the agent already runs in Claude Code.

### 2026-12-09 16:10 — Research objective chosen

- **Task:** Pick the scientific question.
- **Outcome:** Successful. Dengue climate drivers in Hermosillo, 2025–2026 (see Research objective).
- **Human involvement:** Participant chose this question from two candidates the agent proposed from the participant's Sonora public-health work.

### 2026-12-09 16:25 — Weekly dengue series for Hermosillo built from DGE open data

- **Task:** Get real, recent dengue case counts for the study area.
- **Resources:** DGE «Datos Abiertos Bases Históricas de Enfermedades Transmitidas por Vector (Dengue)», files `datos_abiertos_dengue_261225.zip` (2025) and `datos_abiertos_dengue_021226.zip` (2026); filter `ENTIDAD_RES=26`, `MUNICIPIO_RES=030`; week of `FECHA_SIGN_SINTOMAS` (Sunday start).
- **Outcome:** Successful. 4,829 Hermosillo-resident notifications with 2025–2026 onset: 2,038 confirmed (722 in 2025, 1,316 in 2026), 1,580 probable, 1,211 discarded. Span 2025-01-05 to 2026-11-22. The highest week (2026-11-08, 275 confirmed+probable) is still mostly probable, so recent weeks are preliminary.
- **Evidence:** `work/dengue_cases.py` → `data/dengue_hermosillo_weekly.csv` (aggregate only; case-level rows read in memory, not stored).
- **Human involvement:** The 2025 file link was not on the DGE page, only in its 2025 PDF index; the agent took it from there.

### 2026-12-09 16:35 — NASA collections identified

- **Task:** Find precipitation and land surface temperature (LST) collections covering Hermosillo for 2025–2026.
- **Resources:** `earthaccess.search_data`, bbox (-111.15, 28.95, -110.85, 29.20). `GPM_3IMERGDL` v07 (daily, Late run): 707 granules, ~26 MB each, through 2026-12-08. `GPM_3IMERGDF` v07 (Final run) stops at 2025-09-30, so Late run is used for the whole period for consistency. `MOD11A2` v061 (8-day, 1 km, tile h08v06): 89 granules, ~7 MB each, through 2026-11-25. `VNP21A2` v002 stops at 2026-11-01.
- **Outcome:** Successful. Chosen: `GPM_3IMERGDL` v07 + `MOD11A2` v061.
- **Evidence:** granule counts above from CMR.
- **Human involvement:** None. Downloads blocked until the participant completes Earthdata Login.

### 2026-12-09 16:50 — MODIS land surface temperature series for urban Hermosillo

- **Task:** Download and subset 8-day LST for the study area.
- **Resources:** `MOD11A2` v061, tile h08v06, `earthaccess.download`; `pyhdf`; bbox (-111.07, 29.02, -110.90, 29.17), pixel window rows 99–118 × cols 344–380 (684 px) computed from the MODIS sinusoidal grid; QC: mandatory bits 0, or 1 with LST error ≤ 2 K.
- **Outcome:** Successful. 89 composites (2025-01-01 to 2026-11-25), each with day and night LST; maximum day LST 47.8 °C (composite starting 2025-06-10).
- **Evidence:** `work/climate_fetch.py` → `data/modis_lst_hermosillo_8day.csv`; 89 HDF granules (578 MB) in `data/modis/` (not committed).
- **Human involvement:** Participant completed Earthdata Login in a terminal (credentials saved to `~/.netrc`, never shown to the agent).

### 2026-12-09 16:30 — Integración con el paper AGU

- **Task:** Align the analysis design with the participant's paper (section 5.5 extension) before running it.
- **Resources:** Gamez Badouin, AGU26 poster GH13D-3153, manuscript v0.20 (sections 5.3, 5.4, 5.5); `work/analysis.py`.
- **Outcome:** Successful. `analysis.py` now (a) excludes weeks starting after 2026-11-08 (paper 5.3: the newest week has only 10–16% of its cases at issue time; ~2 weeks to reach 97%), (b) uses confirmed cases as primary and confirmed + probable as sensitivity, (c) adds a swapped-year control (2026 cases vs 2025 climate of the same week of year and vice versa, i.e. a 52-week shift) to separate seasonality from weather, (d) hides counts of 1 and 2 (k=3) in `work/weekly_joined.csv` and figures.
- **Evidence:** `work/analysis.py`; the paper figures quoted above come from the participant, not verified by the agent.
- **Human involvement:** Juan pidió alinear el flujo con su paper.

### 2026-12-09 16:30 — Decision: municipal weekly series with MODIS only (no ECOSTRESS/Landsat)

- **Task:** Choose the spatial unit and thermal data source.
- **Resources:** `MOD11A2` v061 (1 km pixel, 0.86 km² at this latitude); paper section 5.4 (ECOSTRESS and Landsat already used there for intra-urban heat by AGEB).
- **Outcome:** Decided. DGE open data only report municipality of residence, so the unit here is the Hermosillo municipal weekly series. ECOSTRESS and Landsat are not used; a MODIS pixel is larger than 92% of AGEBs (per the paper), which is acceptable at municipal scale.
- **Human involvement:** Participant decided to use MODIS only and keep the municipal scale.

### 2026-12-09 16:47 — IMERG daily precipitation series for urban Hermosillo

- **Task:** Read GPM IMERG daily rain over the study bbox for 2025-01-01..2026-12-08 without downloading whole granules.
- **Resources:** `GPM_3IMERGDL` v07 (Late run), `earthaccess.open` byte-range reads + `h5netcdf`; mean of the 4 grid cells (0.1°) inside bbox (-111.07, 29.02, -110.90, 29.17).
- **Outcome:** Successful. 707 daily values, 707 unique dates, 4 cells every day, no failed granules. The first serial run was cut off after 40 days (~10 s per granule); `imerg()` was changed to read 8 granules in parallel (~1.8 s per granule) and resumed. A 16-day test reproduced the serial values for the 9 overlapping days. Total 753.5 mm over the 707 days; maximum 52.3 mm on 2025-09-03 (IMERG Late, not checked against rain gauges).
- **Evidence:** `work/climate_fetch.py imerg` → `data/imerg_hermosillo_daily.csv`.
- **Human involvement:** Participant asked for the parallel read after the first run was interrupted.

### 2026-12-09 16:47 — Correction: MODIS series has 88 unique composites

- **Task:** Fix a duplicate found when `analysis.py` failed on the MODIS CSV.
- **Outcome:** Successful. Composite `A2026217` was downloaded twice (reprocessed versions, production times 2026229 and 2026327) with identical values, so 89 granules gave 88 unique composite dates, not 89 as in the earlier entry. `modis()` now keeps the latest production per date and the CSV was deduplicated.
- **Evidence:** `data/modis_lst_hermosillo_8day.csv` (88 rows), `work/climate_fetch.py`.

### 2026-12-09 16:47 — Lagged association analysis (first results)

- **Task:** Spearman correlation of weekly dengue vs IMERG rain and MODIS day/night LST at climate lags of 0–16 weeks, with the swapped-year control.
- **Resources:** `work/analysis.py`; 97 weeks, 2025-01-05..2026-11-08; targets confirmed (primary) and confirmed + probable (sensitivity).
- **Outcome:** Successful, with limits. Confirmed cases: rain peaks at lag 12 weeks (ρ=+0.55, n=85) vs ρ=+0.27 for wrong-year rain at the same lag (wrong-year best +0.36). Night LST rises with lag up to 16 weeks, the end of the range (ρ=+0.70 vs +0.47 wrong-year at 16 weeks; wrong-year best +0.55). Day LST correlates better with the wrong year (+0.66) than the right year (+0.49). So only rain beats its wrong-year control; the LST correlations look mostly seasonal. The sensitivity target gives the same pattern. Limits: about two seasons and one complete epidemic peak (2025), the 2026 rise is still ongoing; autocorrelated weekly series; no significance tests; association, not forecast skill over a climatology.
- **Evidence:** `work/lag_correlations.csv`, `work/weekly_joined.csv` (counts of 1–2 hidden), `work/fig_dengue_climate.png`, `work/fig_lag_correlation.png`.
- **Human involvement:** None in this step; the participant had specified the design (paper alignment).

### 2026-12-09 16:47 — Data manifest updated

- **Task:** Record staged files in `data/manifest.tsv`.
- **Outcome:** Successful. 92 files listed (3 CSVs plus 89 MODIS HDF granules, including the superseded duplicate `A2026217`) with size, UTC modified time, SHA-256. Data files stay untracked (`data/.gitignore`); only the manifest is tracked.
- **Evidence:** `work/manifest.py` → `data/manifest.tsv`.

### 2026-12-09 16:57 — Self-contained interactive HTML report

- **Task:** Build a simple offline HTML report with three interactive charts in the participant's visual identity (Rubisco), from the analysis outputs only.
- **Resources:** `work/build_report.py` reads `work/weekly_joined.csv` and `work/lag_correlations.csv` (counts of 1–2 already hidden, k=3) and embeds the logo (`work/assets/rubisco.png`, inverted to white with CSS) and Apache ECharts 6.1.0 (`work/assets/echarts.min.js`). Charts: (1) weekly confirmed and confirmed + probable dengue with IMERG rain on a secondary axis, (2) MODIS day/night LST, (3) Spearman ρ by lead 0–16 weeks, same-year vs swapped-year, with a confirmed / confirmed + probable selector. All numbers in the text and the results table are computed from the two CSVs. Fonts (Source Serif 4, Inter) load from Google Fonts when online, with system serif/sans fallbacks.
- **Outcome:** Successful. Checked in headless Chrome: no console errors, 3 charts rendered, the selector changes the series (rain lead-9 ρ 0.54 → 0.546, matching the CSV), layout reviewed on a full-page screenshot. Two defects found and fixed during review: uppercase CSS turned ρ into a capital Ρ in table headers, and the chart 3 legend was truncated.
- **Evidence:** `work/report.html` (1.2 MB, single file), `work/build_report.py`.
- **Human involvement:** The participant denied the agent access to files outside this repository and copied the logo and ECharts into `work/assets/` instead; the agent did not read anything outside the repository after that. The rain/dengue/MODIS design choices came from the participant's brief.

### 2026-12-09 17:11 — Report: mobile layout fixes and study-area map

- **Task:** (1) Make the three charts readable at any width (≈430 px phones). (2) Add a study-area map section before the charts, built with ECharts and no web tiles.
- **Resources:** `work/build_report.py`; `work/assets/hermosillo_agebs.geojson` (585 urban AGEB polygons, INEGI Marco Geoestadístico, WGS84, provided by the participant); new `work/modis_pixels.py` → `work/modis_pixel_lst.csv` and `.meta.json` (per-pixel mean day/night LST over 88 composites, 684 pixels, same window and QC rule as the weekly series; environmental data only); `climate_fetch.py` refactored to share `window()`, `read_lst()` and `latest_granules()`. Pixel corners are the inverse MODIS sinusoidal projection of each tile pixel; IMERG cells are the 4 0.1° cells whose centres fall in the analysis box (-111.07, 29.02, -110.90, 29.17).
- **Outcome:** Successful. Charts: HTML legends outside the plot area, short x labels (e.g. Jan 2025) with `hideOverlap`, `containLabel` grids, axis names given room, resize on window and container changes. Map: AGEB outlines, analysis box, IMERG cells, MODIS pixels as polygons coloured by mean LST with a Day/Night selector and per-pixel tooltips; the note about the urban footprint exceeding the box is shown on the page. Checks in headless Chrome at a true 430 px viewport (iframe, since Chrome's minimum window is 500 px) and at 1280 px: no JS errors or warnings captured, no horizontal overflow, 4 charts mounted, Night selector changes the scale (19.2–24.7 °C), a pixel tooltip matched the CSV (row 107, col 356: 33.93 / 21.55 °C, n = 86). The per-pixel script reproduces the weekly-series input within 0.005 °C (rounding). A first screenshot review also found the x-axis title of the lag chart clipped and the last date label cut off; both fixed.
- **Evidence:** `work/report.html`, `work/build_report.py`, `work/modis_pixels.py`, `work/modis_pixel_lst.csv`.
- **Human involvement:** The participant reported the mobile overlap, specified the map layers, and supplied the AGEB GeoJSON.

### 2026-12-09 17:11 — Finding: the MODIS window is mostly outside the analysis box

- **Task:** Draw the MODIS window used for the weekly LST series (rows 99:118, columns 344:380 of tile h08v06).
- **Outcome:** Problem found, not fixed. The window is the bounding rectangle of the box in the tile's sinusoidal grid. Because columns are skewed against longitude at this location, the 684 pixels span about -111.25 to -110.73 longitude, and only 321 pixel centres lie inside the box (inverse-projected centres round-trip to their own row and column for all 684). Mean of the per-pixel 2025–2026 means: day 33.10 °C inside vs 34.33 °C outside the box; night 22.74 °C inside vs 21.23 °C outside. So the weekly LST series mixes urban and non-urban pixels, which attenuates its contrast and may change the lag correlations. The effect on those correlations has not been measured. The report now states this on the map page and in its limits.
- **Evidence:** `work/report.html` (map section), `work/modis_pixel_lst.csv`.
- **Human involvement:** Pending participant decision on whether to restrict the series to pixels inside the box (or inside the AGEB footprint) and re-run `analysis.py`.

### 2026-12-09 17:15 — Correction: MODIS series restricted to the urban footprint

- **Task:** Fix the MODIS pixel selection found in the previous entry and re-run the analysis.
- **Resources:** `work/climate_fetch.py` (new `pixel_lonlat()`, `ageb_union()`, `window()`, `urban_mask()`, `modis_series()`), `work/assets/hermosillo_agebs.geojson`, `shapely` 2.2.0, `work/modis_pixels.py`, `work/analysis.py`, `work/manifest.py`, `work/build_report.py`.
- **Outcome:** Successful. Error: the original cut was a rectangular window in the tile's sinusoidal grid, derived from the lon/lat analysis box; it contained 684 pixels, of which only 321 fell inside the box (see the previous entry). Correction: the weekly MODIS series now averages the good-quality pixels whose centre lies inside the union of the 585 AGEB polygons (229 pixels, in a 26 × 33 pixel window built from every footprint vertex); the lon/lat box is now used only for IMERG. The mask was checked against `shapely` point-in-polygon on a sample (0 mismatches of 99) and inverse-projected pixel centres round-trip to their own row and column. The series was regenerated from the local HDF granules by the same function `modis()` now calls (no new download); one composite (2025-12-27) has no good urban night pixel and is left empty. Effect on the results: rain is unchanged (IMERG untouched); confirmed cases, best lead and ρ same-year / swapped-year at that lead: IMERG rain 12 wk, +0.55 / +0.27 (unchanged); MODIS day 16 wk, +0.49 → +0.50 / +0.66 → +0.65; MODIS night 16 wk, +0.70 → +0.70 / +0.47 → +0.48. The largest change in any LST ρ across all 136 LST rows of the lag table is 0.03. The interpretation is unchanged.
- **Evidence:** `data/modis_lst_hermosillo_8day.csv` (regenerated), `work/lag_correlations.csv`, `work/modis_pixel_lst.csv` (229 rows, pixels used only), `work/report.html` (map now draws only the pixels used), `data/manifest.tsv` (92 files).
- **Human involvement:** The participant diagnosed the original cut as an error (not a decision) and chose the rule: pixel centre inside the AGEB union, bbox only for IMERG.

### 2026-12-09 17:22 — Attribution corrections: two agents, and who decided what

- **Task:** Record that two agents worked in this session, and correct attributions in earlier entries and in the final report. Earlier entries are left as written.
- **Resources:** Participant's clarification; `reports/2026-12-09-badouintec.md` (draft, not submitted).
- **Outcome:** Successful. (A) A coordinating agent, Claude Code in the Claude desktop app (Claude Opus 5.5, the participant's own account), did the start-up, the dengue data, the MODIS data and the first versions of the scripts, then acted as coordinator: the participant talked to it and it relayed instructions. (B) A working agent, Claude Code CLI on hackathon credits (Claude Sonnet 5.5), worked from the IMERG download onward. Many messages the working agent received were written by the coordinating agent, not by the participant.
  - Asked for or decided by the participant: the research question; Earthdata Login; activating the hackathon credits; asking whether ECOSTRESS or Landsat would beat MODIS (the coordinating agent recommended MODIS for the municipal scale and the participant followed); asking to integrate the paper into the workflow; the HTML report in the Rubisco identity with interactive charts; reporting the overlap on a phone and asking for the map; asking for an eloquent report with the HTML and for publication on GitHub Pages.
  - Decided by the coordinating agent, not the participant: the concrete rules taken from the paper (week cutoff, confirmed cases as primary, swapped-year control, k=3); speeding up IMERG; refusing reads outside the fork and copying the logo and ECharts to `work/assets/`; extracting the 585 AGEB from the INEGI Marco Geoestadístico (local copy in another repository) to `work/assets/`; declaring the MODIS cut an error and fixing the AGEB-footprint rule.
  - Corrections to earlier entries: the MODIS cut error was the coordinating agent's (it wrote `climate_fetch.py`); the "Human involvement" lines of the 16:57, 17:11 and 17:15 entries that credit the participant with the outside-fork refusal, the AGEB file, the error diagnosis and the footprint rule describe coordinating-agent decisions; the coordinating agent read sections 3, 4.3–4.6, 5.3–5.5 and the discussion of the paper, while the working agent did not read it; the ~10 s per granule for the serial IMERG read was the coordinating agent's estimate, not a participant report or a measured value.
- **Evidence:** Participant statement in the session; this entry; the report draft.
- **Human involvement:** The participant supplied the clarification.

### 2026-12-09 17:22 — Published to the fork and GitHub Pages

- **Task:** Publish the code, small artifacts and the HTML report from the fork, at the participant's request.
- **Resources:** `git`, `gh`; commit `1ec60d0` on `main` of `badouintec/agentbadouin` (scripts, `work/report.html`, `work/assets/`, figures, aggregated CSVs, `workflow.md`, `data/manifest.tsv`, a root `index.html` that redirects to the report); GitHub Pages enabled from `main` at the root.
- **Outcome:** Successful. `https://badouintec.github.io/agentbadouin/work/report.html` returned HTTP 200 (1,395,270 bytes) and the root page redirects to it. The staged diff was scanned for credential-like strings and personal paths with no findings; `data/` files stay untracked and `reports/` was not committed. Nothing has been submitted to `earthaccess-agu26/reports`.
- **Evidence:** Commit `1ec60d0`; the Pages URL above.
- **Human involvement:** Publication on GitHub Pages was requested by the participant (relayed by the coordinating agent); the report awaits the participant's review and approval before any submission.

### 2026-12-09 17:35 — Report submitted to the central repository

- **Task:** Submit the approved workflow report to `earthaccess-agu26/reports` and record the fork's final state.
- **Resources:** `gh`, `git`; `reports/2026-12-09-badouintec.md`; central repository `earthaccess-agu26/reports` (default branch `main`).
- **Outcome:** Successful. Before submitting: `gh` authenticated as `badouintec` with write access to the central repository, the filename did not exist there, and no branch with a conflicting name existed. The report was added alone (one file, 180 lines, SHA-256 identical to the approved local copy, participant assessment left unanswered) on branch `reports/badouintec` from a temporary clone, and pull request #2 was opened against `main`. The pull request was not merged. The same report and this journal were committed to `main` of the fork as `616a9c1`.
- **Evidence:** https://github.com/earthaccess-agu26/reports/pull/2 (state OPEN, mergeable, 1 changed file); fork commit `616a9c1`.
- **Human involvement:** The participant explicitly approved submission of the report as it stood, with the participant assessment unanswered; the pull request was opened only after that approval.
