"""Constellation v3, Experiment B1: drift versus hold, measured (PREREGISTRATION_v3.md, B1; deviation D3).

    python exp_b1.py --argo-dir data/raw/argo --gdp-dir data/raw/gdp --out deliverables/experiments/B1

Evidence class: MEASURED (Argo cycle positions, GDP 6-hourly drifter positions).
"""
from __future__ import annotations

import argparse
import glob
import json
from pathlib import Path

import numpy as np
import pandas as pd

SEED, NBOOT = 20261029, 2000
EV = "MEASURED"
R_EARTH = 6371.0
REGIONS = ["Gulf", "Caribbean", "MAB", "SoCal"]
DAYS = [7, 30, 90]
SEASON = 183
TOL = {"float": 6.0, "drifter": 1.0}  # days
FLOAT_END = pd.Timestamp("2024-12-31T23:59:59Z")
FLOAT_INTERP_MAX_GAP = 30.0  # days (D3)


def hav(lat1, lon1, lat2, lon2):
    p1, p2 = np.radians(lat1), np.radians(lat2)
    dphi, dl = p2 - p1, np.radians(np.asarray(lon2) - np.asarray(lon1))
    a = np.sin(dphi / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dl / 2) ** 2
    return 2 * R_EARTH * np.arcsin(np.sqrt(np.clip(a, 0, 1)))


def region_of(lat, lon):
    g = (lat >= 18) & (lat <= 31) & (lon >= -98) & (lon <= -80)
    c = (lat >= 9) & (lat <= 22) & (lon >= -88) & (lon <= -60) & ~g
    m = (lat >= 35) & (lat <= 42) & (lon >= -77) & (lon <= -69)
    s = (lat >= 31) & (lat <= 35) & (lon >= -121) & (lon <= -116.5)
    out = np.full(len(lat), None, dtype=object)
    for k, mm in [("Gulf", g), ("Caribbean", c), ("MAB", m), ("SoCal", s)]:
        out[np.asarray(mm)] = k
    return out


def load_floats(d):
    a = pd.concat([pd.read_csv(f, skiprows=[1]) for f in sorted(glob.glob(str(Path(d) / "*.csv")))])
    a = a[a.position_qc.isin([1, 2, 5, 8])].copy()
    a["t"] = pd.to_datetime(a.time)
    a = a.drop_duplicates(["platform_number", "cycle_number"]).sort_values(["platform_number", "t"])
    a = a.rename(columns={"platform_number": "id", "latitude": "lat", "longitude": "lon"})
    first = a.groupby("id").first()
    # D3: floats already deployed before the window (first record before 2010-01-21 with cycle > 3) are excluded
    keep = ~((first.t < pd.Timestamp("2010-01-21", tz="UTC")) & (first.cycle_number > 3))
    a = a[a.id.isin(first.index[keep])]
    a["type"] = "float"
    a["data_end"] = FLOAT_END
    return a[["id", "type", "t", "lat", "lon", "data_end"]]


def load_drifters(d):
    sel = pd.read_csv(Path(d) / "b1_selected_drifters.csv")
    tr = pd.concat([pd.read_csv(f, skiprows=[1]) for f in sorted(glob.glob(str(Path(d) / "gdp_6h_tracks_*.csv")))])
    tr = tr[tr.ID.isin(sel.ID)].copy()
    tr["t"] = pd.to_datetime(tr.time)
    tr = tr.rename(columns={"ID": "id", "latitude": "lat", "longitude": "lon"}).sort_values(["id", "t"])
    tr["type"] = "drifter"
    tr["data_end"] = tr.t.max()
    return tr[["id", "type", "t", "lat", "lon", "data_end"]]


def per_asset(df):
    rows, tracks = [], []
    for (typ, aid), g in df.groupby(["type", "id"]):
        g = g.sort_values("t")
        t0, la0, lo0 = g.t.iloc[0], g.lat.iloc[0], g.lon.iloc[0]
        reg = region_of(np.array([la0]), np.array([lo0]))[0]
        if reg is None:
            continue
        day = (g.t - t0).dt.total_seconds().to_numpy() / 86400.0
        la, lo = g.lat.to_numpy(), g.lon.to_numpy()
        data_end_day = (g.data_end.iloc[0] - t0).total_seconds() / 86400.0
        r = dict(type=typ, id=aid, region=reg, t0=t0, lat0=la0, lon0=lo0, last_day=day[-1], data_end_day=data_end_day)
        for dd in DAYS:
            if dd > data_end_day:
                r[f"dist_{dd}d"] = np.nan
                r[f"censor_{dd}d"] = "beyond data window"
                continue
            j = int(np.argmin(np.abs(day - dd)))
            if abs(day[j] - dd) <= TOL[typ]:
                r[f"dist_{dd}d"] = float(hav(la0, lo0, la[j], lo[j]))
                r[f"censor_{dd}d"] = ""
            else:
                r[f"dist_{dd}d"] = np.nan
                r[f"censor_{dd}d"] = "no record near day (stopped reporting or left download box)" if dd > day[-1] else "gap"
        # time in box, days 0..182
        if SEASON - 1 > data_end_day:
            r["box_share"] = np.nan
            r["box_share_alive"] = np.nan
        else:
            dgrid = np.arange(SEASON, dtype=float)
            lat_i = np.interp(dgrid, day, la)
            lon_i = np.interp(dgrid, day, lo)
            alive = dgrid <= day[-1]
            if typ == "float":  # do not interpolate across long gaps (D3)
                k = np.searchsorted(day, dgrid, side="right")
                k0, k1 = np.clip(k - 1, 0, len(day) - 1), np.clip(k, 0, len(day) - 1)
                gap = day[k1] - day[k0]
                alive &= (gap <= FLOAT_INTERP_MAX_GAP) | (k0 == k1)
            inbox = alive & (np.abs(lat_i - la0) <= 3.0) & (np.abs(lon_i - lo0) <= 4.0)
            r["box_share"] = float(inbox.mean())
            r["box_share_alive"] = float(inbox[alive].mean()) if alive.any() else np.nan
        rows.append(r)
        m = day <= 183
        tracks.append(pd.DataFrame(dict(type=typ, id=aid, region=reg, day=day[m], lat=la[m], lon=lo[m])))
    return pd.DataFrame(rows), pd.concat(tracks)


def boot(x, stat, rng):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    if len(x) == 0:
        return np.nan, np.nan, np.nan, 0
    v = stat(x)
    b = np.array([stat(rng.choice(x, len(x))) for _ in range(NBOOT)])
    return float(v), float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5)), len(x)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--argo-dir", required=True)
    ap.add_argument("--gdp-dir", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out)
    (out / "figures").mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    assets, tracks = per_asset(pd.concat([load_floats(a.argo_dir), load_drifters(a.gdp_dir)]))
    assets.to_csv(out / "per_asset.csv", index=False)
    tracks.to_csv(out / "tracks_first_183d.csv.gz", index=False)

    M = []
    for typ in ["float", "drifter"]:
        for reg in REGIONS + ["ALL"]:
            s = assets[(assets.type == typ) & ((assets.region == reg) if reg != "ALL" else True)]
            n = len(s)
            label = f"{typ}_{reg}"
            flag = "n under 20" if n < 20 else ""
            M.append(dict(experiment="B1", metric=f"n_assets_{label}", value=n, ci_lo=np.nan, ci_hi=np.nan, n=n, unit="count", evidence_class=EV, note=flag))
            for dd in DAYS:
                v, lo, hi, k = boot(s[f"dist_{dd}d"], np.median, rng)
                M.append(dict(experiment="B1", metric=f"median_km_day{dd}_{label}", value=v, ci_lo=lo, ci_hi=hi, n=k, unit="km", evidence_class=EV, note=flag))
                for thr in [100, 300]:
                    if dd == 7:
                        continue
                    v, lo, hi, k = boot(s[f"dist_{dd}d"], lambda x, t=thr: np.mean(x > t), rng)
                    M.append(dict(experiment="B1", metric=f"share_over_{thr}km_day{dd}_{label}", value=v, ci_lo=lo, ci_hi=hi, n=k, unit="share", evidence_class=EV, note=flag))
            v, lo, hi, k = boot(s.box_share, np.median, rng)
            M.append(dict(experiment="B1", metric=f"median_season_share_in_box_{label}", value=v, ci_lo=lo, ci_hi=hi, n=k, unit="share", evidence_class=EV, note=flag))
            v, lo, hi, k = boot(s.box_share, np.mean, rng)
            M.append(dict(experiment="B1", metric=f"mean_season_share_in_box_{label}", value=v, ci_lo=lo, ci_hi=hi, n=k, unit="share", evidence_class=EV, note=flag))
            v, lo, hi, k = boot(s.box_share_alive, np.mean, rng)
            M.append(dict(experiment="B1", metric=f"mean_season_share_in_box_alive_only_{label}", value=v, ci_lo=lo, ci_hi=hi, n=k, unit="share", evidence_class=EV, note="sensitivity; " + flag))
    M.append(dict(experiment="B1", metric="station_keeping_reference_km", value=0.0, ci_lo=np.nan, ci_hi=np.nan, n=np.nan, unit="km", evidence_class="DESIGN TARGET", note="by design, not measured"))
    m = pd.DataFrame(M)
    m.to_csv(out / "metrics.csv", index=False)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.4), dpi=150)
    cols = {"float": "#1f5fa8", "drifter": "#c0392b"}
    x = np.arange(len(REGIONS))
    for i, typ in enumerate(["float", "drifter"]):
        med = [m.loc[m.metric == f"median_km_day30_{typ}_{r}", "value"].iloc[0] for r in REGIONS]
        lo = [m.loc[m.metric == f"median_km_day30_{typ}_{r}", "ci_lo"].iloc[0] for r in REGIONS]
        hi = [m.loc[m.metric == f"median_km_day30_{typ}_{r}", "ci_hi"].iloc[0] for r in REGIONS]
        axes[0].bar(x + (i - 0.5) * 0.38, med, 0.38, color=cols[typ], label=f"Argo floats" if typ == "float" else "Surface drifters",
                    yerr=[np.subtract(med, lo), np.subtract(hi, med)], capsize=3)
        sh = [m.loc[m.metric == f"mean_season_share_in_box_{typ}_{r}", "value"].iloc[0] * 100 for r in REGIONS]
        axes[1].bar(x + (i - 1) * 0.27, sh, 0.27, color=cols[typ], label=f"Argo floats" if typ == "float" else "Surface drifters")
    axes[1].bar(x + 0.27, [100] * 4, 0.27, color="#2e8b57", label="Station-keeping node (design target)")
    axes[1].set_ylim(0, 125)
    axes[1].set_yticks(range(0, 101, 20))
    for ax, t, yl in [(axes[0], "Median distance from deployment point after 30 days", "km"),
                      (axes[1], "Share of a 183-day season inside a 6 by 8 degree box", "% of days")]:
        ax.set_xticks(x)
        ax.set_xticklabels(["Gulf of Mexico", "Caribbean", "Mid-Atlantic Bight", "S. California Bight"], fontsize=8)
        ax.set_title(t, fontsize=10)
        ax.set_ylabel(yl)
        ax.grid(axis="y", alpha=0.25)
    axes[0].legend(frameon=False, fontsize=8)
    axes[1].legend(frameon=False, fontsize=8, loc="upper center", ncol=3)
    fig.text(0.01, 0.005, "MEASURED: Argo (Ifremer ERDDAP) and Global Drifter Program 6-hourly QC, deployments 2010 to 2024. Station-keeping bar is a design target, not a measurement.", fontsize=7, color="#555")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(out / "figures" / "B1_drift_vs_hold.png")
    (out / "result.json").write_text(json.dumps({r.metric: dict(value=r.value, ci=[r.ci_lo, r.ci_hi], n=r.n) for r in m.itertuples()}, indent=1, default=float))
    print(m[m.metric.str.contains("ALL|n_assets")].to_string())


if __name__ == "__main__":
    main()
