"""NASA climate series for urban Hermosillo, 2025-01-01 .. 2026-12-08.

Rain: GPM_3IMERGDL v07 daily (0.1 deg), read remotely with byte-range access (earthaccess.open),
      mean of the grid cells whose centres fall in BBOX -> data/imerg_hermosillo_daily.csv
LST:  MOD11A2 v061 8-day 1 km, tile h08v06, downloaded to data/modis/, mean of good-quality
      pixels whose centre lies inside the union of the 585 urban AGEB polygons
      (work/assets/hermosillo_agebs.geojson, INEGI) -> data/modis_lst_hermosillo_8day.csv
      (BBOX is not used for MODIS: its rectangle is skewed in the sinusoidal grid and mostly
      missed the city; see urban_mask().)
Needs Earthdata Login (~/.netrc or EARTHDATA_USERNAME/PASSWORD).
"""
import csv, json, math, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import earthaccess as ea
import numpy as np
import xarray as xr

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
BBOX = (-111.07, 29.02, -110.90, 29.17)  # W, S, E, N: IMERG cells and the CMR searches (not the MODIS pixels)
AGEB = ROOT / "work" / "assets" / "hermosillo_agebs.geojson"
SPAN = ("2025-01-01", "2026-12-08")
W, S, E, N = BBOX


def imerg():
    out = DATA / "imerg_hermosillo_daily.csv"
    done = {r["date"] for r in csv.DictReader(out.open())} if out.exists() else set()
    granules = ea.search_data(short_name="GPM_3IMERGDL", version="07", bounding_box=BBOX, temporal=SPAN)
    todo = [g for g in granules if g["umm"]["TemporalExtent"]["RangeDateTime"]["BeginningDateTime"][:10] not in done]
    print(f"IMERG: {len(granules)} granules, {len(todo)} to read", file=sys.stderr)
    def read(g):  # one granule per thread; only the Hermosillo byte ranges are fetched
        day = g["umm"]["TemporalExtent"]["RangeDateTime"]["BeginningDateTime"][:10]
        for attempt in range(3):
            try:
                with xr.open_dataset(ea.open([g])[0], engine="h5netcdf") as ds:
                    p = ds["precipitation"].sel(lon=slice(W, E), lat=slice(S, N)).load()
                return [day, round(float(p.mean()), 3), int(p.count())]
            except Exception as e:  # transient network error: retry, then give up on this day (rerun resumes)
                if attempt == 2:
                    print(f"  {day} failed: {e!r}", file=sys.stderr)
                    return None

    new = not out.exists()
    with out.open("a", newline="") as f, ThreadPoolExecutor(8) as pool:
        w = csv.writer(f)
        if new:
            w.writerow(["date", "precip_mm", "n_cells"])
        for i in range(0, len(todo), 40):
            rows = [r for r in pool.map(read, todo[i:i + 40]) if r]
            w.writerows(rows)
            f.flush()
            print(f"  {min(i + 40, len(todo))}/{len(todo)}", file=sys.stderr)


# MODIS sinusoidal grid (MODLAND): sphere R, 1200x1200 px per 1 km tile
R, TILE, NPX = 6371007.181, 1111950.5197665, 1200
X0, Y0 = -20015109.354, 10007554.677


def pixel(lon, lat, h, v):
    x = R * math.radians(lon) * math.cos(math.radians(lat))
    y = R * math.radians(lat)
    return int((Y0 - y - v * TILE) / (TILE / NPX)), int((x - X0 - h * TILE) / (TILE / NPX))


def pixel_lonlat(row, col, h=8, v=6):
    """lon, lat (degrees) of the top-left corner of tile pixel (row, col); add .5 for the centre. Works on arrays."""
    px = TILE / NPX
    y = Y0 - v * TILE - row * px
    lat = y / R
    return np.degrees((X0 + h * TILE + col * px) / (R * np.cos(lat))), np.degrees(lat)


def ageb_union():
    """Urban footprint: union of the AGEB polygons (shapely geometry, lon/lat)."""
    from shapely.geometry import shape
    from shapely.ops import unary_union

    return unary_union([shape(f["geometry"]).buffer(0) for f in json.loads(AGEB.read_text())["features"]])


def window(h=8, v=6):
    """Pixel window (r0, r1, c0, c1) of tile hXXvYY covering the urban footprint, with a 1 px margin.

    Built from every footprint vertex, not from a lon/lat box: sinusoidal x depends on latitude, so a
    lon/lat rectangle is a skewed shape in pixel space and its bounding window includes many pixels outside it.
    """
    geoms = getattr(ageb_union(), "geoms", [ageb_union()])
    pts = [c for g in geoms for ring in [g.exterior, *g.interiors] for c in ring.coords]
    rows, cols = zip(*(pixel(lo, la, h, v) for lo, la in pts))
    r0, r1, c0, c1 = min(rows) - 1, max(rows) + 2, min(cols) - 1, max(cols) + 2
    assert 0 <= r0 and r1 <= NPX and 0 <= c0 and c1 <= NPX, "footprint spans more than one MODIS tile"
    return r0, r1, c0, c1


def urban_mask(win, h=8, v=6):
    """Boolean (rows, cols) array over the window: pixel centre inside the urban footprint."""
    import shapely

    r0, r1, c0, c1 = win
    rr, cc = np.mgrid[r0:r1, c0:c1]
    lon, lat = pixel_lonlat(rr + 0.5, cc + 0.5, h, v)
    return shapely.contains_xy(ageb_union(), lon, lat)


def read_lst(sd, band, r0, r1, c0, c1):
    """LST in degC over the window (band 'Day' or 'Night'); NaN where the QC rule fails."""
    lst = sd.select(f"LST_{band}_1km")[r0:r1, c0:c1].astype(float)
    qc = sd.select(f"QC_{band}")[r0:r1, c0:c1]
    mandatory, err = qc & 0b11, (qc >> 6) & 0b11
    good = (lst >= 7500) & ((mandatory == 0) | ((mandatory == 1) & (err <= 1)))  # error <= 2 K
    return np.where(good, lst * 0.02 - 273.15, np.nan)


def latest_granules(files):
    """One granule per composite date {AYYYYDDD: path}: reprocessed duplicates keep the latest production time."""
    return {Path(p).name.split(".")[1][1:]: p for p in sorted(map(str, files)) if ".h08v06." in Path(p).name}


def modis_series(files, out=None):
    """Weekly-input series: per 8-day composite, mean day/night LST over the good pixels inside the urban footprint."""
    from pyhdf.SD import SD, SDC

    win = window()
    mask = urban_mask(win)
    out = out or DATA / "modis_lst_hermosillo_8day.csv"
    with out.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["start_date", "lst_day_c", "lst_night_c", "n_day", "n_night", "n_pixels"])
        for yd, path in latest_granules(files).items():  # AYYYYDDD
            start = np.datetime64(f"{yd[:4]}-01-01") + np.timedelta64(int(yd[4:]) - 1, "D")
            sd = SD(path, SDC.READ)
            vals = []
            for band in ("Day", "Night"):
                k = read_lst(sd, band, *win)[mask]
                k = k[~np.isnan(k)]
                vals.append((round(float(k.mean()), 2) if k.size else "", int(k.size)))
            sd.end()
            w.writerow([str(start), vals[0][0], vals[1][0], vals[0][1], vals[1][1], int(mask.sum())])
    print(f"MODIS: window rows {win[0]}:{win[1]} cols {win[2]}:{win[3]}, {int(mask.sum())} urban pixels; wrote {out}", file=sys.stderr)


def modis():
    folder = DATA / "modis"
    folder.mkdir(exist_ok=True)
    granules = ea.search_data(short_name="MOD11A2", version="061", bounding_box=BBOX, temporal=SPAN)
    modis_series(ea.download(granules, str(folder)))


if __name__ == "__main__":
    ea.login(strategy="netrc") if (Path.home() / ".netrc").exists() else ea.login(strategy="environment")
    which = sys.argv[1:] or ["modis", "imerg"]
    if "modis" in which:
        modis()
    if "imerg" in which:
        imerg()
