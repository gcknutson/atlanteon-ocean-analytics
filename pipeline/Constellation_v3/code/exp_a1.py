"""Constellation v3, Experiment A1: the hurricane blind spot (PREREGISTRATION_v3.md, A1).

    python exp_a1.py --ibtracs <csv> --argo-dir <dir> --gliders <csv> [--wod <csv>] --out <dir>

Evidence class: MEASURED (profile positions and times) against PUBLISHED-DERIVED best tracks.
--wod expects a CSV of World Ocean Database casts reaching 100 m: columns source,time,latitude,longitude
(built by wod_to_csv.py from WODselect output). Without it the result is labelled an upper bound.
"""
from __future__ import annotations

import argparse
import glob
import json
from pathlib import Path

import numpy as np
import pandas as pd

SEED, NBOOT = 20261029, 2000
TRACK_STATUS = {"TD", "TS", "HU", "SD", "SS"}
R_EARTH = 6371.0


def hav(lat1, lon1, lat2, lon2):
    p1, p2 = np.radians(lat1), np.radians(lat2)
    dphi, dl = p2 - p1, np.radians(lon2 - lon1)
    a = np.sin(dphi / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dl / 2) ** 2
    return 2 * R_EARTH * np.arcsin(np.sqrt(np.clip(a, 0, 1)))


def track_points(path):
    cols = ["SID", "SEASON", "NAME", "ISO_TIME", "TRACK_TYPE", "LAT", "LON", "USA_WIND", "USA_STATUS", "DIST2LAND"]
    d = pd.read_csv(path, skiprows=[1], usecols=cols, low_memory=False, keep_default_na=False, na_values=[" ", ""])
    d = d[d.TRACK_TYPE == "main"].copy()
    d["t"] = pd.to_datetime(d.ISO_TIME).dt.tz_localize("UTC")
    for c in ["SEASON", "LAT", "LON", "USA_WIND", "DIST2LAND"]:
        d[c] = pd.to_numeric(d[c], errors="coerce")
    d["USA_STATUS"] = d.USA_STATUS.astype(str).str.strip()
    syn = d[(d.t.dt.minute == 0) & d.t.dt.hour.isin([0, 6, 12, 18]) & (d.SEASON >= 2010) & (d.SEASON <= 2024)].copy()
    out = []
    for sid, g in syn.groupby("SID"):
        g = g.sort_values("t").set_index("t")
        trk = g[g.USA_STATUS.isin(TRACK_STATUS)].copy()
        if trk.empty:
            continue
        w24 = g.USA_WIND.reindex(trk.index + pd.Timedelta(hours=24)).to_numpy()
        ri = (w24 - trk.USA_WIND.to_numpy()) >= 30
        ri = np.where(np.isnan(w24) | trk.USA_WIND.isna().to_numpy(), False, ri)
        trk["ri_onset"] = ri & ~np.r_[False, ri[:-1]]
        out.append(trk.reset_index())
    tp = pd.concat(out, ignore_index=True)
    tp["LON"] = ((tp.LON + 180) % 360) - 180
    la, lo = tp.LAT, tp.LON
    gulf = la.between(18, 31, inclusive="both") & (lo <= -80) & (lo >= -98)
    carib = la.between(9, 22) & lo.between(-88, -60) & ~gulf
    mdr = la.between(8, 20) & lo.between(-60, -20)
    west = (la > 20) & (lo < -50) & ~gulf & ~carib
    tp["region"] = np.select([gulf, carib, mdr, west], ["Gulf of Mexico", "Caribbean", "Main Development Region", "Western Atlantic and US East Coast"], "Other")
    return tp


def load_profiles(argo_dir, gliders, wod):
    P = []
    a = pd.concat([pd.read_csv(f, skiprows=[1]) for f in sorted(glob.glob(str(Path(argo_dir) / "argo_atl_*.csv")))])
    a = a[a.position_qc.isin([1, 2, 5, 8])]
    P.append(pd.DataFrame(dict(source="Argo", time=a.time, latitude=a.latitude, longitude=a.longitude)))
    g = pd.read_csv(gliders)
    P.append(pd.DataFrame(dict(source="Glider (IOOS DAC)", time=g.time, latitude=g.latitude, longitude=g.longitude)))
    if wod:
        w = pd.read_csv(wod)
        P.append(w[["source", "time", "latitude", "longitude"]])
    p = pd.concat(P, ignore_index=True)
    p["t"] = pd.to_datetime(p.time, utc=True, errors="coerce", format="ISO8601")
    p["latitude"] = pd.to_numeric(p.latitude, errors="coerce")
    p["longitude"] = ((pd.to_numeric(p.longitude, errors="coerce") + 180) % 360) - 180
    p = p.dropna(subset=["t", "latitude", "longitude"])
    p = p[(p.t >= "2009-12-25") & (p.t < "2025-01-01")]
    p = dedup(p.reset_index(drop=True))
    return p.sort_values("t").reset_index(drop=True)


def dedup(p, km=5.0, hours=1.0):
    """Pre-registered: duplicates across sources within 1 h and 5 km count once (D11). Priority Argo, IOOS gliders, WOD.
    Within one source only exact repeats (within 0.5 km and 1 min) are dropped, so consecutive glider dives stay.
    Candidate pairs from a Chebyshev k-d tree on Earth-centred km and scaled time, then exact great-circle and time checks.
    Coverage shares cannot change; only profile counts do."""
    from scipy.spatial import cKDTree
    pri = np.where(p.source == "Argo", 0, np.where(p.source == "Glider (IOOS DAC)", 1, 2))
    order = np.lexsort((np.arange(len(p)), pri))
    q = p.iloc[order].reset_index(drop=True)
    la, lo = np.radians(q.latitude.to_numpy()), np.radians(q.longitude.to_numpy())
    th = (q.t - pd.Timestamp("2010-01-01", tz="UTC")).dt.total_seconds().to_numpy() / 3600.0
    X = np.column_stack([6371 * np.cos(la) * np.cos(lo), 6371 * np.cos(la) * np.sin(lo), 6371 * np.sin(la), th * km / hours])
    pairs = cKDTree(X).query_pairs(km, p=np.inf, output_type="ndarray")
    drop = np.zeros(len(q), bool)
    if len(pairs):
        i, j = pairs[:, 0], pairs[:, 1]
        d = 2 * 6371 * np.arcsin(np.sqrt(np.sin((la[j] - la[i]) / 2) ** 2 + np.cos(la[i]) * np.cos(la[j]) * np.sin((lo[j] - lo[i]) / 2) ** 2))
        src = q.source.to_numpy()
        same = src[i] == src[j]
        cross = (~same) & (d <= km) & (np.abs(th[j] - th[i]) <= hours)
        repeat = same & (d <= 0.5) & (np.abs(th[j] - th[i]) <= 1 / 60)  # the same cast delivered twice (e.g. two WOD releases)
        ok = cross | repeat
        drop[np.maximum(i[ok], j[ok])] = True
    print(f"dedup: {int(drop.sum())} of {len(q)} profiles dropped as cross-source or repeat duplicates", flush=True)
    return q[~drop]


def coverage(tp, p, radius_km, hours, by_source=False):
    pt = p.t.values.astype("datetime64[s]").astype(np.int64)
    tt = tp.t.values.astype("datetime64[s]").astype(np.int64)
    lo_idx = np.searchsorted(pt, tt - hours * 3600, side="left")
    hi_idx = np.searchsorted(pt, tt, side="right")
    plat, plon, src = p.latitude.to_numpy(), p.longitude.to_numpy(), p.source.to_numpy()
    covered = np.zeros(len(tp), bool)
    srcs = sorted(p.source.unique())
    cov_src = {s: np.zeros(len(tp), bool) for s in srcs}
    for i in range(len(tp)):
        a, b = lo_idx[i], hi_idx[i]
        if b <= a:
            continue
        d = hav(tp.LAT.iat[i], tp.LON.iat[i], plat[a:b], plon[a:b])
        m = d <= radius_km
        if m.any():
            covered[i] = True
            if by_source:
                for s in set(src[a:b][m]):
                    cov_src[s][i] = True
    return (covered, cov_src) if by_source else covered


def cluster_share(blind, sid, rng):
    df = pd.DataFrame(dict(b=blind.astype(float), s=sid))
    g = df.groupby("s").b.agg(["sum", "count"])
    v = g["sum"].sum() / g["count"].sum()
    idx = rng.integers(0, len(g), size=(NBOOT, len(g)))
    S, C = g["sum"].to_numpy(), g["count"].to_numpy()
    bs = S[idx].sum(1) / C[idx].sum(1)
    return float(v), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5)), int(g["count"].sum()), len(g)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ibtracs", required=True)
    ap.add_argument("--argo-dir", required=True)
    ap.add_argument("--gliders", required=True)
    ap.add_argument("--wod", default=None)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out)
    (out / "figures").mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    tp = track_points(a.ibtracs)
    p = load_profiles(a.argo_dir, a.gliders, a.wod)
    complete = a.wod is not None
    label = "" if complete else "UPPER BOUND: Argo and glider only (World Ocean Database not included)"
    ev = "MEASURED"

    cov, cov_src = coverage(tp, p, 50, 48, by_source=True)
    tp["covered_50km_48h"] = cov
    for s, v in cov_src.items():
        tp[f"covered_by_{s}"] = v
    M = []

    def add(metric, val, lo=np.nan, hi=np.nan, n=np.nan, n_storms=np.nan, unit="share", note=""):
        M.append(dict(experiment="A1", metric=metric, value=val, ci_lo=lo, ci_hi=hi, n=n, n_clusters=n_storms, unit=unit, evidence_class=ev, note=(note + ("; " + label if label else "")).strip("; ")))

    add("n_track_points", len(tp), unit="count")
    add("n_storms", tp.SID.nunique(), unit="count")
    add("n_ri_onsets", int(tp.ri_onset.sum()), unit="count")
    add("n_profiles_used", len(p), unit="count")
    for s in sorted(p.source.unique()):
        add(f"n_profiles_{s}", int((p.source == s).sum()), unit="count")
    v = cluster_share(~cov, tp.SID.to_numpy(), rng)
    add("blind_share_track_points_50km_48h", *v, note="PRIMARY")
    ri = tp.ri_onset.to_numpy()
    v = cluster_share(~cov[ri], tp.SID.to_numpy()[ri], rng)
    add("blind_share_ri_onsets_50km_48h", *v, note="CO-PRIMARY")
    ow = (tp.DIST2LAND > 0).to_numpy()
    v = cluster_share(~cov[ow], tp.SID.to_numpy()[ow], rng)
    add("blind_share_track_points_over_water_50km_48h", *v, note="secondary")
    for r_km, h in [(25, 48), (100, 48), (50, 24), (50, 72)]:
        c = coverage(tp, p, r_km, h)
        v = cluster_share(~c, tp.SID.to_numpy(), rng)
        add(f"blind_share_track_points_{r_km}km_{h}h", *v, note="sensitivity")
        v = cluster_share(~c[ri], tp.SID.to_numpy()[ri], rng)
        add(f"blind_share_ri_onsets_{r_km}km_{h}h", *v, note="sensitivity")
    for reg in sorted(tp.region.unique()):
        m = (tp.region == reg).to_numpy()
        v = cluster_share(~cov[m], tp.SID.to_numpy()[m], rng)
        add(f"blind_share_region_{reg}", *v, note="secondary by region")
    for y in range(2010, 2025):
        m = (tp.SEASON == y).to_numpy()
        if m.sum():
            v = cluster_share(~cov[m], tp.SID.to_numpy()[m], rng)
            add(f"blind_share_year_{y}", *v, note="secondary by year")
    for s in sorted(p.source.unique()):
        add(f"covered_share_by_{s}", float(tp[f"covered_by_{s}"].mean()), n=len(tp), note="share of track points with at least one profile from this source")
    add("satellite_sst_surface_availability", 1.0, unit="share", note="PUBLISHED-DERIVED: gap-filled satellite SST analyses (e.g. MUR) give a surface value at every point by construction; surface only")
    m = pd.DataFrame(M)
    m.loc[m.metric == "satellite_sst_surface_availability", "evidence_class"] = "PUBLISHED-DERIVED"
    m.to_csv(out / "metrics.csv", index=False)
    tp.to_csv(out / "track_points_coverage.csv.gz", index=False)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(10, 6), dpi=150)
    b = tp[~tp.covered_50km_48h]
    c = tp[tp.covered_50km_48h]
    ax.scatter(b.LON, b.LAT, s=3, c="#c0392b", alpha=0.5, lw=0, label=f"No subsurface profile within 50 km, prior 48 h ({len(b):,})")
    ax.scatter(c.LON, c.LAT, s=4, c="#1f5fa8", alpha=0.8, lw=0, label=f"At least one profile ({len(c):,})")
    r = tp[tp.ri_onset]
    ax.scatter(r.LON, r.LAT, s=28, facecolors="none", edgecolors="k", lw=0.8, label=f"Rapid intensification onset ({len(r)})")
    ax.set_xlim(-100, -5)
    ax.set_ylim(5, 55)
    ax.set_xlabel("Longitude")
    ax.set_ylabel("Latitude")
    ax.set_aspect(1.15)
    ax.grid(alpha=0.2)
    ax.legend(loc="lower left", fontsize=8, frameon=True)
    ax.set_title("A1. Atlantic tropical cyclone track points 2010 to 2024: was the ocean below measured?")
    fig.text(0.01, 0.005, "MEASURED profile positions (Argo, IOOS gliders" + (", World Ocean Database" if complete else "") + ") against IBTrACS v04r01 tracks. " + ("" if complete else label), fontsize=7, color="#555")
    fig.tight_layout(rect=(0, 0.02, 1, 1))
    fig.savefig(out / "figures" / "A1_blind_spot_map.png")
    (out / "result.json").write_text(json.dumps({r.metric: dict(value=r.value, ci=[r.ci_lo, r.ci_hi], n=r.n) for r in m.itertuples()}, indent=1, default=float))
    print(m.head(12).to_string())


if __name__ == "__main__":
    main()
