"""Lagged association between NASA climate series and weekly dengue in Hermosillo (2025-2026).

Inputs (data/, not committed): dengue_hermosillo_weekly.csv, imerg_hermosillo_daily.csv,
modis_lst_hermosillo_8day.csv. Outputs (work/): weekly_joined.csv, lag_correlations.csv,
fig_dengue_climate.png, fig_lag_correlation.png.

Design (follows Gamez Badouin, AGU26 GH13D-3153, sections 5.3 and 5.5):
- Weeks starting after LAST_WEEK are excluded: the newest weeks are still incomplete at issue time.
- Primary target: confirmed cases. Sensitivity: confirmed + probable.
- Control "swapped_year": 2026 cases vs the same-week-of-year climate of 2025 and vice versa
  (climate shifted by 52 weeks). If the wrong year correlates as well as the right one, the signal
  is seasonality, not weather.
- Any case count written to work/ (CSV or figures) hides values 1 and 2 (k=3).
Spearman correlation of weekly cases vs climate shifted 0..16 weeks earlier. This is an association
with a lag, not a causal estimate and not forecast skill over a climatology baseline.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
D, W = ROOT / "data", ROOT / "work"
LAST_WEEK = pd.Timestamp("2026-11-08")
LAGS = range(0, 17)
DRIVERS = ("rain_mm", "lst_day_c", "lst_night_c")
COLORS = {"rain_mm": "#36c", "lst_day_c": "#d80", "lst_night_c": "#640"}


def suppress(s):  # k=3: small counts (1 and 2) are not published
    return s.mask(s.isin([1, 2]))


dengue = pd.read_csv(D / "dengue_hermosillo_weekly.csv", parse_dates=["week_start"]).set_index("week_start")
dengue = dengue[dengue.index <= LAST_WEEK]
assert (dengue.index.to_series().diff().dropna() == pd.Timedelta(days=7)).all(), "dengue weeks not contiguous"
rain = pd.read_csv(D / "imerg_hermosillo_daily.csv", parse_dates=["date"]).set_index("date").sort_index()
lst = pd.read_csv(D / "modis_lst_hermosillo_8day.csv", parse_dates=["start_date"]).set_index("start_date").sort_index()

# climate on its full weekly range (needed for lags and for the 52-week swap), cases joined on top
cols = {"rain_mm": rain["precip_mm"].resample("W-SUN", label="left", closed="left").sum(min_count=5)}
# 8-day composites -> daily step (each composite covers its 8 days) -> weekly mean
daily_lst = lst[["lst_day_c", "lst_night_c"]].resample("D").ffill(limit=7)
for col in ("lst_day_c", "lst_night_c"):
    cols[col] = daily_lst[col].resample("W-SUN", label="left", closed="left").mean()
cols["confirmed"] = dengue["confirmed"]
cols["cases"] = dengue["notified_not_discarded"]  # confirmed + probable
weekly = pd.DataFrame(cols).asfreq("7D")  # union of all series, contiguous weeks (shifts are positional)

out = weekly.loc[dengue.index].copy()
out[["confirmed", "cases"]] = out[["confirmed", "cases"]].apply(suppress)
out.to_csv(W / "weekly_joined.csv")


def climate(driver, lag, swapped):
    x = weekly[driver]
    if not swapped:
        return x.shift(lag)
    year = weekly.index.year
    # 2026 weeks take 2025 climate (52 weeks earlier), 2025 weeks take 2026 climate (52 weeks later)
    return x.shift(lag + 52).where(year == 2026).combine_first(x.shift(lag - 52).where(year == 2025))


rows = []
for target in ("confirmed", "cases"):
    for driver in DRIVERS:
        for swapped in (False, True):
            for lag in LAGS:
                pair = pd.concat([weekly[target], climate(driver, lag, swapped)], axis=1).dropna()
                rows.append({"target": target, "driver": driver, "series": "swapped_year" if swapped else "same_year",
                             "lag_weeks": lag, "n": len(pair), "spearman": round(pair.corr(method="spearman").iloc[0, 1], 3)})
lags = pd.DataFrame(rows)
lags.to_csv(W / "lag_correlations.csv", index=False)

print(f"weeks analysed: {dengue.index.min().date()} .. {dengue.index.max().date()} ({len(dengue)})")
for target in ("confirmed", "cases"):
    for driver in DRIVERS:
        s = lags[(lags.target == target) & (lags.driver == driver)]
        same, swap = s[s.series == "same_year"], s[s.series == "swapped_year"]
        b = same.loc[same.spearman.abs().idxmax()]
        sw_at = swap[swap.lag_weeks == b.lag_weeks].iloc[0]
        sw_best = swap.loc[swap.spearman.abs().idxmax()]
        print(f"{target:9s} {driver:11s} best same-year lag {int(b.lag_weeks):2d} wk rho {b.spearman:+.2f} (n={int(b.n)}) | "
              f"swapped at same lag {sw_at.spearman:+.2f} (n={int(sw_at.n)}); swapped best {sw_best.spearman:+.2f} at {int(sw_best.lag_weeks)} wk")

fig, axes = plt.subplots(4, 1, figsize=(10, 9), sharex=True)
axes[0].bar(out.index, out["cases"], width=6, color="#d99", label="confirmed + probable (sensitivity)")
axes[0].bar(out.index, out["confirmed"], width=6, color="#622", label="confirmed (primary)")
axes[0].set_ylabel("dengue / week"); axes[0].legend(loc="upper left")
axes[0].text(0.99, 0.95, "weeks with 1–2 cases hidden (k=3)", transform=axes[0].transAxes, ha="right", va="top", fontsize=8, color="#555")
axes[1].bar(out.index, out["rain_mm"], width=6, color="#36c"); axes[1].set_ylabel("IMERG rain\nmm / week")
axes[2].plot(out.index, out["lst_day_c"], color="#d80"); axes[2].set_ylabel("MODIS LST\nday (°C)")
axes[3].plot(out.index, out["lst_night_c"], color="#640"); axes[3].set_ylabel("MODIS LST\nnight (°C)")
axes[0].set_title("Hermosillo, Sonora: dengue (DGE open data) vs NASA GPM IMERG and MODIS LST, 2025–2026")
fig.tight_layout()
fig.savefig(W / "fig_dengue_climate.png", dpi=130)

fig, axes = plt.subplots(1, 2, figsize=(13, 4.2), sharey=True)
for ax, target, title in ((axes[0], "confirmed", "confirmed (primary)"), (axes[1], "cases", "confirmed + probable (sensitivity)")):
    for driver in DRIVERS:
        for series, style in (("same_year", "-"), ("swapped_year", "--")):
            s = lags[(lags.target == target) & (lags.driver == driver) & (lags.series == series)]
            ax.plot(s.lag_weeks, s.spearman, style, marker="o" if series == "same_year" else None, ms=4,
                    color=COLORS[driver], label=f"{driver} ({'same year' if series == 'same_year' else 'swapped year'})")
    ax.axhline(0, color="#999", lw=0.8); ax.set_xlabel("climate leads cases by (weeks)"); ax.set_title(title)
axes[0].set_ylabel("Spearman ρ"); axes[1].legend(fontsize=7, ncol=2)
fig.suptitle("Lagged correlation with weekly dengue; dashed = wrong-year climate control")
fig.tight_layout()
fig.savefig(W / "fig_lag_correlation.png", dpi=130)
