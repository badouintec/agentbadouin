"""Weekly dengue cases of Hermosillo residents from DGE open data (2025 + 2026 files).

Source: Dirección General de Epidemiología, «Datos Abiertos Bases Históricas de Enfermedades
Transmitidas por Vector (Dengue)». Case-level files are read in memory and only the Hermosillo
weekly aggregate is written (data/dengue_hermosillo_weekly.csv, not committed).
Codes (DGE dictionary): ENTIDAD_RES 26 Sonora, MUNICIPIO_RES 030 Hermosillo, ESTATUS_CASO
1 probable / 2 confirmed / 3 discarded, FECHA_SIGN_SINTOMAS = symptom onset.
Week = calendar week Sunday–Saturday of onset (DGE epi weeks also start on Sunday).
"""
import csv, io, sys, zipfile
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

import requests

BASE = "https://datosabiertos.salud.gob.mx/gobmx/salud/datos_abiertos/etv/historicos"
FILES = [f"{BASE}/2025/datos_abiertos_dengue_261225.zip", f"{BASE}/2026/datos_abiertos_dengue_021226.zip"]
OUT = Path(__file__).resolve().parents[1] / "data" / "dengue_hermosillo_weekly.csv"


def rows(url):
    r = requests.get(url, timeout=120, headers={"user-agent": "agu26-hackathon"})
    r.raise_for_status()
    with zipfile.ZipFile(io.BytesIO(r.content)) as z:
        [name] = [n for n in z.namelist() if n.lower().endswith(".csv")]
        raw = z.read(name)
    text = raw.decode("utf-8-sig", errors="strict") if raw[:3] == b"\xef\xbb\xbf" else raw.decode("latin-1")
    return name, csv.DictReader(io.StringIO(text))


def week_start(d):  # Sunday that opens the week
    return d - timedelta(days=(d.weekday() + 1) % 7)


counts = Counter()  # (week_start, status) -> n
for url in FILES:
    name, reader = rows(url)
    year = url.split("/")[-2]
    n = 0
    for row in reader:
        if row["ENTIDAD_RES"] != "26" or row["MUNICIPIO_RES"].zfill(3) != "030":
            continue
        try:
            onset = date.fromisoformat(row["FECHA_SIGN_SINTOMAS"])
        except ValueError:
            continue
        if str(onset.year) != year:  # each yearly file owns its own year's onsets
            continue
        counts[(week_start(onset), row["ESTATUS_CASO"])] += 1
        n += 1
    print(f"{name}: {n} Hermosillo-resident rows with {year} onset", file=sys.stderr)

weeks = sorted({w for w, _ in counts})
w, end = weeks[0], weeks[-1]
OUT.parent.mkdir(exist_ok=True)
with OUT.open("w", newline="") as f:
    out = csv.writer(f)
    out.writerow(["week_start", "confirmed", "probable", "discarded", "notified_not_discarded"])
    while w <= end:  # weeks with no row are true zeros in these files
        c, p, d = (counts[(w, s)] for s in ("2", "1", "3"))
        out.writerow([w.isoformat(), c, p, d, c + p])
        w += timedelta(days=7)
print(f"wrote {OUT} ({len(weeks)} weeks with cases, span {weeks[0]}..{end})", file=sys.stderr)
