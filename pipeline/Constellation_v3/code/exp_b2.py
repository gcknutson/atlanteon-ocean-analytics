"""Constellation v3, Experiment B2: drift versus hold, analysis impact (PREREGISTRATION_v3.md B2; deviations D6, D7).

Exp 11 framework unchanged (GOFS 3.1 background at T0, GLORYS12 truth, October verification profiles, OI 150 km,
ratio 0.01, 12 nearest within 450 km). Only node positions differ: HOLD = Exp 11 grid points (station keeping,
a DESIGN TARGET); DRIFT = same start points displaced by real Argo float (primary) or GDP drifter (secondary)
trajectories from 15 May to T0. Evidence: SIMULATED nodes on MODELED ocean; trajectories MEASURED.

    python exp_b2.py --v2code ../Constellation_v2/code --oct ../Constellation_v2/data/raw/october_study \
        --argo data/raw/argo --gdp data/raw/gdp --out deliverables/experiments/B2
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

SEED, NBOOT, NDRAW = 20261029, 2000, 50
POOLBOX = {"R2": [((18, 31), (-98, -80))], "RC": [((9, 22), (-88, -60))],
           "R3": [((35, 42), (-77, -69)), ((33, 39), (-76, -68))]}
GULFBOX = ((18, 31), (-98, -80))
KM_LAT = 111.195


def inbox(lat, lon, box):
    (a, b), (c, d) = box
    return (lat >= a) & (lat <= b) & (lon >= c) & (lon <= d)


def build_pool(df, kind, max_gap):
    """df: id, t, lat, lon sorted. Returns {region: [traj dict]} for assets deployed April to July."""
    pools = {k: [] for k in POOLBOX}
    for aid, g in df.groupby("id"):
        g = g.sort_values("t")
        t0 = g.t.iloc[0]
        if t0.month not in (4, 5, 6, 7):
            continue
        la0, lo0 = g.lat.iloc[0], g.lon.iloc[0]
        day = (g.t - t0).dt.total_seconds().to_numpy() / 86400.0
        gaps = np.diff(day)
        cut = np.where(gaps > max_gap)[0]
        n = (cut[0] + 1) if len(cut) else len(day)
        day, la, lo = day[:n], g.lat.to_numpy()[:n], g.lon.to_numpy()[:n]
        if day[-1] < 1:
            continue
        dd = np.arange(0, int(np.floor(day[-1])) + 1)
        ila, ilo = np.interp(dd, day, la), np.interp(dd, day, lo)
        tr = dict(id=f"{kind}{aid}", lat0=la0, lon0=lo0, dx=(ilo - lo0) * KM_LAT * np.cos(np.radians(la0)), dy=(ila - la0) * KM_LAT,
                  end_lat=ila[-1], end_lon=ilo[-1], nday=len(dd) - 1)
        for reg, boxes in POOLBOX.items():
            ok = any(inbox(la0, lo0, b) for b in boxes)
            if reg == "RC":
                ok = ok and not inbox(la0, lo0, GULFBOX)
            if ok:
                pools[reg].append(tr)
    return pools


def hav(lat1, lon1, lat2, lon2):
    p1, p2 = np.radians(lat1), np.radians(lat2)
    a = np.sin((p2 - p1) / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(np.radians(np.asarray(lon2) - lon1) / 2) ** 2
    return 2 * 6371.0 * np.arcsin(np.sqrt(np.clip(a, 0, 1)))


def displacement(pool, first, D, rng_unused=None):
    """Displacement (dx, dy km) after D days following trajectory index `first`, chaining per D7(d). None if lost."""
    used, cur, rem, ax, ay = {first}, pool[first], D, 0.0, 0.0
    while rem > cur["nday"]:
        ax += cur["dx"][-1]
        ay += cur["dy"][-1]
        rem -= cur["nday"]
        cand = [(hav(cur["end_lat"], cur["end_lon"], t["lat0"], t["lon0"]), i) for i, t in enumerate(pool) if i not in used]
        cand = [c for c in cand if c[0] <= 100.0]
        if not cand:
            return None
        i = min(cand)[1]
        used.add(i)
        cur = pool[i]
    r = int(round(rem))
    return ax + cur["dx"][r], ay + cur["dy"][r]


def place(nla, nlo, disp):
    la = nla + disp[:, 1] / KM_LAT
    lo = nlo + disp[:, 0] / (KM_LAT * np.cos(np.radians(nla)))
    return la, lo


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--v2code", type=Path, required=True)
    ap.add_argument("--oct", type=Path, required=True)
    ap.add_argument("--argo", type=Path, required=True)
    ap.add_argument("--gdp", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    sys.path.insert(0, str(a.v2code))
    sys.path.insert(0, str(Path(__file__).parent))
    import exp11 as X  # noqa: E402
    import exp_b1 as B1  # noqa: E402

    floats = B1.load_floats(a.argo)
    drif = B1.load_drifters(a.gdp)
    P_f = build_pool(floats, "F", 30.0)
    P_d = build_pool(drif, "D", 1.0)
    pool_n = {f"{k}_floats": len(v) for k, v in P_f.items()} | {f"{k}_drifters": len(v) for k, v in P_d.items()}
    print("pools", pool_n)

    prof, n_el = X.verification(a.oct)
    storms = prof.drop_duplicates("storm_id")[["storm_id", "storm_name", "primary_cycle_utc"]]
    rng = np.random.default_rng(SEED)
    se_rows, pos_rows = [], []
    arms = ["GOFS", "HOLD16", "HOLD36", "DRIFT16", "DRIFT36", "DRIFT16_gdp", "DRIFT36_gdp", "DRIFT16_reseed", "DRIFT36_reseed"]
    for _, s in storms.iterrows():
        t0 = pd.Timestamp(s.primary_cycle_utc)
        G = X.load_gofs(a.oct / "fields" / f"{s.storm_id}_GOFS_T0_decoded.nc")
        Y = X.load_glorys(a.oct / "fields" / f"{s.storm_id}_GLORYS_bracketing.nc", t0)
        P = prof[prof.storm_id == s.storm_id]
        D = max(0.0, (t0 - pd.Timestamp(f"{t0.year}-05-15", tz="UTC")).total_seconds() / 86400.0)
        for fid in P.field.unique():
            Pf = P[P.field == fid]
            entry = f"{fid} {s.storm_name} {s.storm_id[-4:]}"
            gb, tr = np.stack(Pf.gofs), np.stack(Pf.glorys)
            plat, plon = Pf.lat.to_numpy(), Pf.lon.to_numpy()

            def sse(nla, nlo):
                ok = np.isfinite(nla)
                if ok.sum() == 0:
                    return float(np.nansum((gb - tr) ** 2)), int(np.isfinite(gb - tr).sum())
                innov = X.interp(Y, nla[ok], nlo[ok]) - X.interp(G, nla[ok], nlo[ok])
                ana = np.stack([X.oi_point(la, lo, nla[ok], nlo[ok], innov) for la, lo in zip(plat, plon)])
                e = gb + ana - tr
                return float(np.nansum(e ** 2)), int(np.isfinite(e).sum())

            rec = dict(entry=entry, field=fid, storm=s.storm_name, year=int(s.storm_id[-4:]), drift_days=D, profiles=len(Pf))
            rec["GOFS_sse"], rec["GOFS_n"] = float(np.nansum((gb - tr) ** 2)), int(np.isfinite(gb - tr).sum())
            for n in (4, 6):
                N = n * n
                nla, nlo = X.nodes(fid, n)
                rec[f"HOLD{N}_sse"], rec[f"HOLD{N}_n"] = sse(nla, nlo)
                for tag, pool, reseed in (("", P_f[fid], False), ("_gdp", P_d[fid], False), ("_reseed", P_f[fid], True)):
                    vals, inside, lost, valid = [], [], [], []
                    for draw in range(NDRAW):
                        disp = np.full((N, 2), np.nan)
                        for k in range(N):
                            if reseed:
                                d = D % 30.0
                            else:
                                d = D
                            r = displacement(pool, int(rng.integers(len(pool))), d)
                            if r is not None:
                                disp[k] = r
                        la, lo = place(nla, nlo, disp)
                        F = X.FIELDS[fid]
                        ins = np.isfinite(la) & (la >= F["lat"][0]) & (la < F["lat"][1]) & (lo >= F["lon"][0]) & (lo < F["lon"][1])
                        inside.append(ins.mean())
                        lost.append(np.isnan(la).mean())
                        if np.isfinite(la).any():
                            inn = X.interp(Y, la[np.isfinite(la)], lo[np.isfinite(la)]) - X.interp(G, la[np.isfinite(la)], lo[np.isfinite(la)])
                            valid.append(np.isfinite(inn[:, -1]).mean() * np.isfinite(la).mean())
                        else:
                            valid.append(0.0)
                        vals.append(sse(la, lo))
                        if tag == "" and draw == 0:
                            for k in range(N):
                                pos_rows.append(dict(entry=entry, arm=f"DRIFT{N}", node=k, start_lat=nla[k], start_lon=nlo[k], lat=la[k], lon=lo[k]))
                    rec[f"DRIFT{N}{tag}_sse"] = float(np.mean([v[0] for v in vals]))
                    rec[f"DRIFT{N}{tag}_n"] = int(np.mean([v[1] for v in vals]))
                    rec[f"DRIFT{N}{tag}_inside_box"] = float(np.mean(inside))
                    rec[f"DRIFT{N}{tag}_lost"] = float(np.mean(lost))
                    rec[f"DRIFT{N}{tag}_valid_150m"] = float(np.mean(valid))
            se_rows.append(rec)
            print(entry, "D=%.0f" % D, {k: round(np.sqrt(rec[k + "_sse"] / rec[k + "_n"]), 3) for k in arms})
    S = pd.DataFrame(se_rows).set_index("entry").sort_index()
    S.to_csv(a.out / "per_entry_sse.csv")
    pd.DataFrame(pos_rows).to_csv(a.out / "drift_positions_draw0.csv", index=False)
    E = S.index.to_numpy()
    idx = np.random.default_rng(SEED).integers(0, len(E), (NBOOT, len(E)))

    def rmse(arm, m=None):
        q = S if m is None else S[m]
        return float(np.sqrt(q[arm + "_sse"].sum() / q[arm + "_n"].sum()))

    def compare(x, y):
        ex, nx, ey, ny = (S[c].to_numpy() for c in (x + "_sse", x + "_n", y + "_sse", y + "_n"))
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
        px, py = np.sqrt(ex / nx), np.sqrt(ey / ny)
        er = (py - px) / py
        return dict(a=rx, b=ry, diff=rx - ry, ci95=[float(lo), float(hi)], rel_reduction=rel, decision=dec,
                    median_entry_rel=float(np.median(er)), entries_better=int((er > 0).sum()), entries_worse=int((er < 0).sum()))

    cmp = {"PRIMARY HOLD16 vs DRIFT16": compare("HOLD16", "DRIFT16"), "HOLD36 vs DRIFT36": compare("HOLD36", "DRIFT36"),
           "HOLD16 vs DRIFT16_gdp": compare("HOLD16", "DRIFT16_gdp"), "HOLD36 vs DRIFT36_gdp": compare("HOLD36", "DRIFT36_gdp"),
           "HOLD16 vs DRIFT16_reseed": compare("HOLD16", "DRIFT16_reseed"), "HOLD36 vs DRIFT36_reseed": compare("HOLD36", "DRIFT36_reseed"),
           "DRIFT16 vs GOFS": compare("DRIFT16", "GOFS"), "HOLD16 vs GOFS (Exp 11 check)": compare("HOLD16", "GOFS")}
    per_field = {f: {arm: rmse(arm, S.field == f) for arm in arms} for f in ("R2", "R3", "RC")}
    box = {k: float(S[k].mean()) for k in S.columns if k.endswith(("_inside_box", "_lost", "_valid_150m"))}
    out = dict(experiment="B2", evidence="SIMULATED nodes on MODELED ocean (GOFS background, GLORYS truth); drift trajectories MEASURED",
               n_entries=len(E), entries=list(E), pools=pool_n, ndraw=NDRAW, mde_80pct="about 22% (pre-registered)",
               rmse={arm: rmse(arm) for arm in arms}, comparisons=cmp, per_field=per_field, drift_node_status=box,
               drift_days_median=float(S.drift_days.median()), seed=SEED)
    (a.out / "result.json").write_text(json.dumps(out, indent=2, default=float))
    print(json.dumps(dict(rmse=out["rmse"], cmp={k: (round(v["rel_reduction"] * 100, 1), [round(c, 3) for c in v["ci95"]], v["decision"], v["entries_better"], v["entries_worse"]) for k, v in cmp.items()},
                          per_field=per_field, box=box), indent=1, default=float))


if __name__ == "__main__":
    main()
