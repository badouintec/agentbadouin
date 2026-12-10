"""Per-pixel mean MODIS LST (day and night) of the pixels used in the weekly series, from the HDF granules in data/modis.

Same footprint mask and quality rule as climate_fetch.modis_series() (shared functions). Output
work/modis_pixel_lst.csv has one row per pixel used (centre inside the AGEB footprint) and holds
environmental data only (no cases). Check: the window mean of each composite must reproduce
data/modis_lst_hermosillo_8day.csv.
"""
import csv
import json
import warnings
from pathlib import Path

import numpy as np
from pyhdf.SD import SD, SDC

import climate_fetch as cf

HERE = Path(__file__).resolve().parent
win = cf.window()
r0, r1, c0, c1 = win
mask = cf.urban_mask(win)
paths = cf.latest_granules((cf.DATA / "modis").glob("*.hdf"))
stack = {"Day": [], "Night": []}
for yd, path in paths.items():
    sd = SD(path, SDC.READ)
    for band in stack:
        stack[band].append(cf.read_lst(sd, band, r0, r1, c0, c1))
    sd.end()
stack = {b: np.stack(a) for b, a in stack.items()}  # composites x rows x cols

with warnings.catch_warnings():
    warnings.simplefilter("ignore", RuntimeWarning)  # pixels with no good composite
    mean = {b: np.nanmean(a, axis=0) for b, a in stack.items()}
count = {b: (~np.isnan(a)).sum(axis=0) for b, a in stack.items()}

with (HERE / "modis_pixel_lst.csv").open("w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["row", "col", "lst_day_c", "lst_night_c", "n_day", "n_night"])
    for i in range(r1 - r0):
        for j in range(c1 - c0):
            if not mask[i, j]:
                continue
            val = lambda b: "" if np.isnan(mean[b][i, j]) else round(float(mean[b][i, j]), 2)  # noqa: E731
            w.writerow([r0 + i, c0 + j, val("Day"), val("Night"), int(count["Day"][i, j]), int(count["Night"][i, j])])

dates = [str(np.datetime64(f"{yd[:4]}-01-01") + np.timedelta64(int(yd[4:]) - 1, "D")) for yd in paths]
(HERE / "modis_pixel_lst.meta.json").write_text(json.dumps(
    {"composites": len(dates), "first": min(dates), "last": max(dates), "window": [r0, r1, c0, c1], "n_used": int(mask.sum())}) + "\n")

# check against the weekly-series input (window mean per composite)
ref = {r["start_date"]: r for r in csv.DictReader((cf.DATA / "modis_lst_hermosillo_8day.csv").open())}
worst = 0.0
for k, yd in enumerate(paths):
    date = str(np.datetime64(f"{yd[:4]}-01-01") + np.timedelta64(int(yd[4:]) - 1, "D"))
    for band, col in (("Day", "lst_day_c"), ("Night", "lst_night_c")):
        if ref[date][col] == "":  # composite with no good urban pixel (left empty in the series)
            assert not (~np.isnan(stack[band][k][mask])).any()
            continue
        worst = max(worst, abs(float(np.nanmean(stack[band][k][mask])) - float(ref[date][col])))
print(f"{len(paths)} composites, window rows {r0}:{r1} cols {c0}:{c1}, {int(mask.sum())} urban pixels used; "
      f"max |urban mean - weekly-series input| = {worst:.3f} degC")
for b in stack:
    print(b, "pixel mean range", round(float(np.nanmin(mean[b][mask])), 2), round(float(np.nanmax(mean[b][mask])), 2),
          "| used pixels with no good composite:", int(np.isnan(mean[b][mask]).sum()))
