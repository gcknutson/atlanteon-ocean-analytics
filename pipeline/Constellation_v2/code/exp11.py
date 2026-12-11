"""Experiment 11: dense regional fields vs the operational ocean analysis (GOFS background, GLORYS truth),
2019-2023 storms, using the October 2026 study's frozen verification points (preregistration.md, Exp 11).

    python exp11.py --oct data/raw/october_study --out deliverables/experiments/11 [--qc-only]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from h5mini import H5File  # noqa: E402
from ocean_common import SEED, haversine_km  # noqa: E402

DEPTHS = np.arange(20.0, 151.0, 10.0)
FIELDS = {"R2": dict(name="Gulf of Mexico", lat=(23.0, 29.0), lon=(-92.0, -84.0)),
          "R3": dict(name="Cape Hatteras", lat=(33.0, 39.0), lon=(-76.0, -68.0)),
          "RC": dict(name="Caribbean", lat=(14.0, 20.0), lon=(-80.0, -72.0))}
L_KM, RATIO, RADIUS_KM, MAXN = 150.0, 0.01, 450.0, 12


# ---------------- data ----------------
def load_gofs(path):
    h = H5File(str(path))
    T = h.read("water_temp")[0].astype(float)
    a = h.attrs("/water_temp")
    if "scale_factor" in a:  # undecoded file (not expected; decoded files are used)
        T = T * float(a["scale_factor"]) + float(a.get("add_offset", 0.0))
    T[~np.isfinite(T)] = np.nan
    lon = h.read("lon").astype(float)
    return dict(lat=h.read("lat").astype(float), lon=np.where(lon > 180, lon - 360, lon), depth=h.read("depth").astype(float), T=T)


def load_glorys(path, t0):
    h = H5File(str(path))
    raw = h.read("thetao").astype(float)
    a = h.attrs("/thetao")
    raw[raw == float(a["_FillValue"])] = np.nan
    T = raw * float(a["scale_factor"]) + float(a["add_offset"])
    th = h.read("time").astype(float)  # hours since 1950-01-01
    x = (t0 - pd.Timestamp("1950-01-01", tz="UTC")).total_seconds() / 3600.0
    i = int(np.clip(np.searchsorted(th, x) - 1, 0, len(th) - 2))
    w = (x - th[i]) / (th[i + 1] - th[i])
    if not (0 <= w <= 1):
        raise ValueError(f"T0 outside bracketing times: {w}")
    Tt = T[i] * (1 - w) + T[i + 1] * w
    lon = h.read("longitude").astype(float)
    return dict(lat=h.read("latitude").astype(float), lon=np.where(lon > 180, lon - 360, lon), depth=h.read("depth").astype(float), T=Tt)


def interp(F, lat, lon):
    """Bilinear horizontal (NaN if any corner NaN) and linear depth interpolation to DEPTHS. Returns (n, 14)."""
    lat, lon = np.atleast_1d(lat), np.atleast_1d(lon)
    la, lo, z, T = F["lat"], F["lon"], F["depth"], F["T"]
    out = np.full((len(lat), len(DEPTHS)), np.nan)
    iz = np.clip(np.searchsorted(z, DEPTHS) - 1, 0, len(z) - 2)
    wz = (DEPTHS - z[iz]) / (z[iz + 1] - z[iz])
    for k in range(len(lat)):
        if not (la[0] <= lat[k] <= la[-1] and lo[0] <= lon[k] <= lo[-1]):
            continue
        i = int(np.clip(np.searchsorted(la, lat[k]) - 1, 0, len(la) - 2))
        j = int(np.clip(np.searchsorted(lo, lon[k]) - 1, 0, len(lo) - 2))
        a = (lat[k] - la[i]) / (la[i + 1] - la[i])
        b = (lon[k] - lo[j]) / (lo[j + 1] - lo[j])
        col = (T[:, i, j] * (1 - a) * (1 - b) + T[:, i + 1, j] * a * (1 - b) + T[:, i, j + 1] * (1 - a) * b + T[:, i + 1, j + 1] * a * b)
        out[k] = col[iz] * (1 - wz) + col[iz + 1] * wz
    return out


def verification(oct_dir: Path):
    v = pd.read_csv(oct_dir / "ocean_OSSE_common_grid_verification_corrected.csv.gz")
    key = ["storm_id", "storm_name", "primary_cycle_utc", "lead_hour", "cross_track_km", "lat", "lon"]
    g = v.groupby(key)
    prof = g.common_valid.agg(["all", "size"]).reset_index()
    prof["complete"] = prof["all"] & (prof["size"] == len(DEPTHS))
    el = prof.groupby("storm_id").apply(lambda q: (q.complete.sum() >= 23) and (q[q.complete].lead_hour.nunique() >= 5)
                                        and (q[q.complete & (q.cross_track_km == 0)].shape[0] >= 1), include_groups=False)
    prof = prof[prof.complete & prof.storm_id.map(el)].copy()
    prof["field"] = None
    for fid, F in FIELDS.items():
        m = (prof.lat >= F["lat"][0]) & (prof.lat < F["lat"][1]) & (prof.lon >= F["lon"][0]) & (prof.lon < F["lon"][1])
        prof.loc[m, "field"] = fid
    prof = prof[prof.field.notna()]
    vals = v.set_index(key + ["depth_m"])[["GOFS_temp_C", "GLORYS_temp_C"]]
    G, Y = [], []
    for _, r in prof.iterrows():
        sub = vals.loc[tuple(r[c] for c in key)].sort_index()
        G.append(sub.GOFS_temp_C.to_numpy())
        Y.append(sub.GLORYS_temp_C.to_numpy())
    prof["gofs"], prof["glorys"] = G, Y
    return prof.reset_index(drop=True), int(el.sum())


def nodes(fid, n):
    F = FIELDS[fid]
    la = F["lat"][0] + (np.arange(n) + 0.5) * (F["lat"][1] - F["lat"][0]) / n
    lo = F["lon"][0] + (np.arange(n) + 0.5) * (F["lon"][1] - F["lon"][0]) / n
    A, B = np.meshgrid(la, lo, indexing="ij")
    return A.ravel(), B.ravel()


# ---------------- OI (October operator) ----------------
def oi_point(plat, plon, nlat, nlon, innov):
    """innov: (N, 14) node innovations (NaN where invalid). Returns (14,) analysis increment at the point."""
    inc = np.zeros(len(DEPTHS))
    d_pn = haversine_km(plat, plon, nlat, nlon)
    for k in range(len(DEPTHS)):
        ok = np.isfinite(innov[:, k]) & (d_pn <= RADIUS_KM)
        idx = np.where(ok)[0]
        if len(idx) == 0:
            continue
        idx = idx[np.argsort(d_pn[idx])][:MAXN]
        D = haversine_km(nlat[idx][:, None], nlon[idx][:, None], nlat[idx][None, :], nlon[idx][None, :])
        K = np.exp(-D**2 / (2 * L_KM**2)) + RATIO * np.eye(len(idx))
        kv = np.exp(-d_pn[idx] ** 2 / (2 * L_KM**2))
        inc[k] = kv @ np.linalg.solve(K, innov[idx, k])
    return inc


# ---------------- main ----------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--oct", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--qc-only", action="store_true")
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    prof, n_el = verification(a.oct)
    storms = prof.drop_duplicates("storm_id")[["storm_id", "storm_name", "primary_cycle_utc"]]
    fields_dir = a.oct / "fields"
    qc, rows, avail = [], [], []
    rng = np.random.default_rng(SEED)
    for _, s in storms.iterrows():
        t0 = pd.Timestamp(s.primary_cycle_utc)
        G = load_gofs(fields_dir / f"{s.storm_id}_GOFS_T0_decoded.nc")
        Y = load_glorys(fields_dir / f"{s.storm_id}_GLORYS_bracketing.nc", t0)
        P = prof[prof.storm_id == s.storm_id]
        g_me, y_me = interp(G, P.lat.to_numpy(), P.lon.to_numpy()), interp(Y, P.lat.to_numpy(), P.lon.to_numpy())
        qc.append(dict(storm=s.storm_id, gofs_mad=float(np.nanmedian(np.abs(g_me - np.stack(P.gofs)))),
                       glorys_mad=float(np.nanmedian(np.abs(y_me - np.stack(P.glorys)))), n=len(P)))
        if a.qc_only:
            continue
        for fid in P.field.unique():
            Pf = P[P.field == fid]
            entry = f"{fid} {s.storm_name} {s.storm_id[-4:]}"
            ana = {}
            for n, lab in ((4, "FIELD16"), (6, "FIELD36")):
                nla, nlo = nodes(fid, n)
                innov = interp(Y, nla, nlo) - interp(G, nla, nlo)
                avail.append(dict(entry=entry, arm=lab, nodes=n * n, valid_at_150m=int(np.isfinite(innov[:, -1]).sum()),
                                  valid_at_20m=int(np.isfinite(innov[:, 0]).sum())))
                noisy = innov + rng.normal(0, 0.05, innov.shape)
                ana[lab] = np.stack([oi_point(r.lat, r.lon, nla, nlo, innov) for _, r in Pf.iterrows()])
                ana[lab + "_noise"] = np.stack([oi_point(r.lat, r.lon, nla, nlo, noisy) for _, r in Pf.iterrows()])
            gb, tr = np.stack(Pf.gofs), np.stack(Pf.glorys)
            for i in range(len(Pf)):
                rec = dict(entry=entry, field=fid, storm=s.storm_name, year=int(s.storm_id[-4:]), point=i)
                for k, z in enumerate(DEPTHS):
                    r2 = dict(rec, depth=z, truth=tr[i, k], GOFS=gb[i, k])
                    for lab in ana:
                        r2[lab] = gb[i, k] + ana[lab][i, k]
                    rows.append(r2)
    QC = pd.DataFrame(qc)
    QC.to_csv(a.out / "qc_interpolation_vs_october.csv", index=False)
    passed = bool((QC.gofs_mad.median() <= 0.05) and (QC.glorys_mad.median() <= 0.05))
    print("QC median abs diff GOFS %.4f GLORYS %.4f -> %s" % (QC.gofs_mad.median(), QC.glorys_mad.median(), "PASS" if passed else "FAIL"))
    if a.qc_only or not passed:
        return
    R = pd.DataFrame(rows)
    R.to_csv(a.out / "verification_samples.csv.gz", index=False)
    pd.DataFrame(avail).to_csv(a.out / "node_availability.csv", index=False)
    entries = sorted(R.entry.unique())
    arms = ["GOFS", "FIELD16", "FIELD36", "FIELD16_noise", "FIELD36_noise"]
    se = {arm: R.assign(e2=(R[arm] - R.truth) ** 2).groupby("entry").e2.agg(["sum", "size"]).loc[entries] for arm in arms}

    def rmse(arm, ents=None):
        s = se[arm] if ents is None else se[arm].loc[ents]
        return float(np.sqrt(s["sum"].sum() / s["size"].sum()))

    idx = np.random.default_rng(SEED).integers(0, len(entries), (2000, len(entries)))

    def compare(x, y):
        ex, nx = se[x]["sum"].to_numpy(), se[x]["size"].to_numpy()
        ey, ny = se[y]["sum"].to_numpy(), se[y]["size"].to_numpy()
        st = np.sqrt(ex[idx].sum(1) / nx[idx].sum(1)) - np.sqrt(ey[idx].sum(1) / ny[idx].sum(1))
        lo, hi = np.percentile(st, [2.5, 97.5])
        rx, ry = rmse(x), rmse(y)
        rel = (ry - rx) / ry
        if rel >= 0.10 and hi < 0:
            dec = "SUBSTANTIAL IMPROVEMENT" if rel >= 0.25 else "IMPROVEMENT ESTABLISHED"
        elif lo > 0:
            dec = "WORSE"
        else:
            dec = "NO ESTABLISHED IMPROVEMENT"
        per = np.sqrt(se[y]["sum"] / se[y]["size"])
        perx = np.sqrt(se[x]["sum"] / se[x]["size"])
        rel_storm = ((per - perx) / per)
        return dict(a=rx, b=ry, diff=rx - ry, ci95=[float(lo), float(hi)], rel_reduction=rel, decision=dec,
                    median_entry_rel=float(rel_storm.median()), entries_better=int((rel_storm > 0).sum()), entries_worse=int((rel_storm < 0).sum()))

    cmp = {"PRIMARY FIELD16 vs GOFS": compare("FIELD16", "GOFS"), "FIELD36 vs GOFS": compare("FIELD36", "GOFS"),
           "FIELD36 vs FIELD16": compare("FIELD36", "FIELD16"), "FIELD16_noise vs GOFS": compare("FIELD16_noise", "GOFS"),
           "FIELD36_noise vs GOFS": compare("FIELD36_noise", "GOFS")}
    per_field = {fid: {arm: rmse(arm, [e for e in entries if e.startswith(fid)]) for arm in ("GOFS", "FIELD16", "FIELD36")} for fid in FIELDS}
    by_depth = {int(z): {arm: float(np.sqrt(np.mean((R[R.depth == z][arm] - R[R.depth == z].truth) ** 2))) for arm in ("GOFS", "FIELD16", "FIELD36")} for z in DEPTHS}
    per_entry = pd.DataFrame({arm: np.sqrt(se[arm]["sum"] / se[arm]["size"]) for arm in ("GOFS", "FIELD16", "FIELD36")})
    per_entry["profiles"] = (se["GOFS"]["size"] / len(DEPTHS)).astype(int)
    per_entry.to_csv(a.out / "per_entry_rmse.csv")
    out = dict(experiment="11", n_eligible_storms=n_el, n_entries=len(entries), n_profiles=int(len(R) / len(DEPTHS)), entries=entries,
               qc=dict(gofs_median_abs_diff=float(QC.gofs_mad.median()), glorys_median_abs_diff=float(QC.glorys_mad.median()), passed=passed),
               rmse={arm: rmse(arm) for arm in arms}, comparisons=cmp, per_field=per_field, by_depth=by_depth, seed=SEED)
    (a.out / "result.json").write_text(json.dumps(out, indent=2, default=float))
    print(json.dumps(dict(rmse=out["rmse"], cmp={k: (round(v["rel_reduction"] * 100, 1), [round(c, 3) for c in v["ci95"]], v["decision"],
                                                     round(v["median_entry_rel"] * 100, 1), v["entries_better"], v["entries_worse"]) for k, v in cmp.items()},
                          per_field=per_field), indent=1, default=float))


if __name__ == "__main__":
    main()
