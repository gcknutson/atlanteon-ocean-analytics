"""Constellation v3 follow-on X1 (EXPLORATORY): gain retained against distance from station (work/PREREGISTRATION_v3_X1.md).

Same framework as B2. Arms: RING_R (every node exactly R km from its station, random direction), DISK_R (uniform in a disk of
radius R), DRIFT_D (real Argo float trajectories for D days ending at T0; FULL = from 15 May, B2's DRIFT16).

    python code/exp_x1.py --v2code ../Constellation_v2/code --oct ../Constellation_v2/data/raw/october_study \
        --argo data/raw/argo --gdp data/raw/gdp --out deliverables/experiments/X1
"""
from __future__ import annotations

import argparse
import json
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

SEED, NBOOT, NDRAW = 20261029, 2000, 50
RADII = [0, 5, 10, 25, 50, 75, 100, 150, 200]
DRIFTS = [5, 10, 20, 30, 45, 60, 90, "FULL"]
G = {}


def setup(a):
    sys.path.insert(0, str(a.v2code))
    sys.path.insert(0, str(Path(__file__).parent))
    import exp11 as X
    import exp_b1 as B1
    import exp_b2 as B2
    G.update(X=X, B2=B2, P_f=B2.build_pool(B1.load_floats(a.argo), "F", 30.0))
    prof, _ = X.verification(a.oct)
    G["prof"] = prof
    return prof


def offset(nla, nlo, r_km, ang):
    dx, dy = r_km * np.cos(ang), r_km * np.sin(ang)
    return G["B2"].place(nla, nlo, np.column_stack([dx, dy]))


def run_entry(job):
    a, sid, fid = job
    if not G:
        setup(a)
    X, B2, prof = G["X"], G["B2"], G["prof"]
    s = prof[prof.storm_id == sid].iloc[0]
    t0 = pd.Timestamp(s.primary_cycle_utc)
    Gf = X.load_gofs(a.oct / "fields" / f"{sid}_GOFS_T0_decoded.nc")
    Y = X.load_glorys(a.oct / "fields" / f"{sid}_GLORYS_bracketing.nc", t0)
    Pf = prof[(prof.storm_id == sid) & (prof.field == fid)]
    entry = f"{fid} {s.storm_name} {sid[-4:]}"
    gb, tr = np.stack(Pf.gofs), np.stack(Pf.glorys)
    plat, plon = Pf.lat.to_numpy(), Pf.lon.to_numpy()
    full_D = max(0.0, (t0 - pd.Timestamp(f"{t0.year}-05-15", tz="UTC")).total_seconds() / 86400.0)
    seed_entry = SEED + 7 + int.from_bytes(entry.encode(), "little") % 100000
    rng = np.random.default_rng(seed_entry)

    def sse(nla, nlo):
        ok = np.isfinite(nla)
        if ok.sum() == 0:
            return float(np.nansum((gb - tr) ** 2)), int(np.isfinite(gb - tr).sum())
        innov = X.interp(Y, nla[ok], nlo[ok]) - X.interp(Gf, nla[ok], nlo[ok])
        ana = np.stack([X.oi_point(la, lo, nla[ok], nlo[ok], innov) for la, lo in zip(plat, plon)])
        e = gb + ana - tr
        return float(np.nansum(e ** 2)), int(np.isfinite(e).sum())

    nla, nlo = X.nodes(fid, 4)
    rec = dict(entry=entry, field=fid, full_drift_days=full_D)
    rec["GOFS_sse"], rec["GOFS_n"] = float(np.nansum((gb - tr) ** 2)), int(np.isfinite(gb - tr).sum())
    rec["HOLD16_sse"], rec["HOLD16_n"] = sse(nla, nlo)
    for R in RADII[1:]:
        for kind in ("RING", "DISK"):
            v = []
            for _ in range(NDRAW):
                ang = rng.uniform(0, 2 * np.pi, 16)
                r = np.full(16, float(R)) if kind == "RING" else R * np.sqrt(rng.uniform(0, 1, 16))
                v.append(sse(*offset(nla, nlo, r, ang)))
            rec[f"{kind}_{R}_sse"], rec[f"{kind}_{R}_n"] = float(np.mean([x[0] for x in v])), float(np.mean([x[1] for x in v]))
    pool = G["P_f"][fid]
    for D in DRIFTS:
        d = full_D if D == "FULL" else float(D)
        v, dist = [], []
        for _ in range(NDRAW):
            disp = np.full((16, 2), np.nan)
            for k in range(16):
                r = B2.displacement(pool, int(rng.integers(len(pool))), d)
                if r is not None:
                    disp[k] = r
            dist.extend(np.hypot(disp[:, 0], disp[:, 1])[np.isfinite(disp[:, 0])].tolist())
            v.append(sse(*B2.place(nla, nlo, disp)))
        rec[f"DRIFT_{D}_sse"], rec[f"DRIFT_{D}_n"] = float(np.mean([x[0] for x in v])), float(np.mean([x[1] for x in v]))
        rec[f"DRIFT_{D}_dist_median"] = float(np.median(dist)) if dist else np.nan
        rec[f"DRIFT_{D}_dists"] = dist
    print(entry, "done", flush=True)
    return rec


def main():
    ap = argparse.ArgumentParser()
    for k in ("v2code", "oct", "argo", "gdp", "out"):
        ap.add_argument(f"--{k}", type=Path, required=True)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    prof = setup(a)
    jobs = [(a, sid, fid) for sid in prof.storm_id.unique() for fid in prof[prof.storm_id == sid].field.unique()]
    with Pool(2) as p:
        recs = p.map(run_entry, jobs, chunksize=1)
    dists = {D: sum((r.pop(f"DRIFT_{D}_dists") for r in recs), []) for D in DRIFTS}
    S = pd.DataFrame(recs).set_index("entry").sort_index()
    S.to_csv(a.out / "per_entry_sse.csv")
    idx = np.random.default_rng(SEED).integers(0, len(S), (NBOOT, len(S)))

    def r_of(arm, ix=None):
        e, n = S[arm + "_sse"].to_numpy(), S[arm + "_n"].to_numpy()
        return np.sqrt(e.sum() / n.sum()) if ix is None else np.sqrt(e[ix].sum(1) / n[ix].sum(1))

    g0, h0 = r_of("GOFS"), r_of("HOLD16")
    gb, hb = r_of("GOFS", idx), r_of("HOLD16", idx)

    def gain(arm):
        x, xb = r_of(arm), r_of(arm, idx)
        gb_ = (gb - xb) / (gb - hb)
        lo, hi = np.percentile(gb_, [2.5, 97.5])
        return dict(rmse=float(x), gain_retained=float((g0 - x) / (g0 - h0)), ci95=[float(lo), float(hi)], rel_reduction_vs_gofs=float((g0 - x) / g0))

    rows = [dict(arm="HOLD16", kind="RING", distance_km=0.0, **gain("HOLD16")), dict(arm="HOLD16", kind="DISK", distance_km=0.0, **gain("HOLD16"))]
    for R in RADII[1:]:
        for kind in ("RING", "DISK"):
            rows.append(dict(arm=f"{kind}_{R}", kind=kind, distance_km=float(R), **gain(f"{kind}_{R}")))
    for D in DRIFTS:
        dm = float(np.median(dists[D])) if dists[D] else np.nan
        q25, q75 = (np.percentile(dists[D], [25, 75]) if dists[D] else (np.nan, np.nan))
        rows.append(dict(arm=f"DRIFT_{D}", kind="DRIFT", drift_days=(float(S.full_drift_days.median()) if D == "FULL" else float(D)),
                         distance_km=dm, distance_q25=float(q25), distance_q75=float(q75), **gain(f"DRIFT_{D}")))
    T = pd.DataFrame(rows)
    T["ci_lo"], T["ci_hi"] = T.ci95.str[0], T.ci95.str[1]
    T.drop(columns="ci95").to_csv(a.out / "curve.csv", index=False)

    ring = T[T.kind == "RING"].sort_values("distance_km")

    def cross(level, d=ring):
        x, y = d.distance_km.to_numpy(), d.gain_retained.to_numpy()
        for i in range(1, len(x)):
            if y[i] < level <= y[i - 1]:
                return float(x[i - 1] + (y[i - 1] - level) * (x[i] - x[i - 1]) / (y[i - 1] - y[i]))
        return None if y.min() >= level else float(x[0])

    bp = {f"R{int(l * 100)}": cross(l) for l in (0.9, 0.75, 0.5)}
    disk = T[T.kind == "DISK"].sort_values("distance_km")
    bp_disk = {f"R{int(l * 100)}": cross(l, disk) for l in (0.9, 0.75, 0.5)}
    dr = T[T.kind == "DRIFT"]
    r75 = bp["R75"]
    crossing = None
    if r75 is not None:
        over = dr[(dr.drift_days.notna()) & (dr.distance_km > r75)].sort_values("drift_days")
        crossing = None if over.empty else dict(arm=over.arm.iloc[0], drift_days=float(over.drift_days.iloc[0]), median_km=float(over.distance_km.iloc[0]))
    out = dict(experiment="X1", label="EXPLORATORY; SIMULATED nodes on MODELED ocean; drift trajectories MEASURED", n_entries=len(S),
               ndraw=NDRAW, rmse_gofs=float(g0), rmse_hold16=float(h0), breakpoints_ring_km=bp, breakpoints_disk_km=bp_disk,
               drift_crossing_of_R75=crossing, curve=T.drop(columns=["ci_lo", "ci_hi"]).to_dict(orient="records"), seed=SEED)
    (a.out / "result.json").write_text(json.dumps(out, indent=2, default=float))
    print(T[["arm", "distance_km", "rmse", "gain_retained", "ci_lo", "ci_hi"]].round(3).to_string())
    print("breakpoints ring", bp, "disk", bp_disk, "crossing", crossing)


if __name__ == "__main__":
    main()
