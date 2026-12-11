"""Constellation v3, Experiment B4 (secondary): decision skill for RI-favourable ocean (PREREGISTRATION_v3.md B4).

RI-favourable: TCHP >= 50 kJ/cm2 and D26 >= 50 m, both from 0 to 150 m (0 to 20 m takes the 20 m value).
Arms on the Exp 11 / B2 verification profiles: GOFS (operational analysis), HOLD16 (station-keeping field),
DRIFT16 (Argo-float drift, 20 seeded draws; Heidke averaged over draws). Truth: GLORYS12. No pass or fail rule.
Exp 11 / B2 machinery imported unchanged. B3 part not run (B3 not run).

    python exp_b4.py --v2code ../Constellation_v2/code --oct ../Constellation_v2/data/raw/october_study \
        --argo data/raw/argo --gdp data/raw/gdp --out deliverables/experiments/B4
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

SEED, NBOOT, NDRAW = 20261029, 2000, 20
RHO, CP = 1025.0, 4000.0


def tchp_d26(T, depths):
    """T: (n, 14) on 20..150 m. Returns TCHP kJ/cm2, D26 m, flag where T(150) > 26 (lower bound)."""
    z = np.concatenate([[0.0], depths])
    TT = np.concatenate([T[:, :1], T], axis=1)
    ex = np.clip(TT - 26.0, 0, None)
    q = RHO * CP * np.trapezoid(ex, z, axis=1) / 1e7  # J/m2 -> kJ/cm2
    d26 = np.full(len(T), 0.0)
    for i in range(len(T)):
        t = TT[i]
        if t[0] < 26:
            d26[i] = 0.0
        elif t[-1] >= 26:
            d26[i] = z[-1]
        else:
            k = np.where(t < 26)[0][0]
            d26[i] = z[k - 1] + (t[k - 1] - 26) / (t[k - 1] - t[k]) * (z[k] - z[k - 1])
    return q, d26, TT[:, -1] > 26


def classes(T, depths):
    q, d, flag = tchp_d26(T, depths)
    return (q >= 50) & (d >= 50), flag


def heidke(f, o):
    a, b, c, d = (f & o).sum(), (f & ~o).sum(), (~f & o).sum(), (~f & ~o).sum()
    n = a + b + c + d
    e = ((a + b) * (a + c) + (c + d) * (b + d)) / n if n else np.nan
    hss = (a + d - e) / (n - e) if n != e else np.nan
    return dict(hits=int(a), false_alarms=int(b), misses=int(c), correct_neg=int(d),
                hit_rate=a / (a + c) if a + c else np.nan, far=b / (a + b) if a + b else np.nan, hss=hss)


def main():
    ap = argparse.ArgumentParser()
    for k in ("v2code", "oct", "argo", "gdp", "out"):
        ap.add_argument("--" + k, type=Path, required=True)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    sys.path.insert(0, str(a.v2code))
    sys.path.insert(0, str(Path(__file__).parent))
    import exp11 as X
    import exp_b1 as B1
    import exp_b2 as B2

    P_f = B2.build_pool(B1.load_floats(a.argo), "F", 30.0)
    prof, _ = X.verification(a.oct)
    storms = prof.drop_duplicates("storm_id")[["storm_id", "storm_name", "primary_cycle_utc"]]
    rng = np.random.default_rng(SEED + 4)
    rows = []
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

            def analysis(nla, nlo):
                ok = np.isfinite(nla)
                innov = X.interp(Y, nla[ok], nlo[ok]) - X.interp(G, nla[ok], nlo[ok])
                return gb + np.stack([X.oi_point(la, lo, nla[ok], nlo[ok], innov) for la, lo in zip(plat, plon)])

            nla, nlo = X.nodes(fid, 4)
            obs, flag = classes(tr, X.DEPTHS)
            rec = dict(entry=entry, n=len(Pf), truth_pos=int(obs.sum()), lower_bound_flags=int(flag.sum()))
            fc = {"GOFS": classes(gb, X.DEPTHS)[0], "HOLD16": classes(analysis(nla, nlo), X.DEPTHS)[0]}
            drift = []
            for _ in range(NDRAW):
                disp = np.full((16, 2), np.nan)
                for k in range(16):
                    r = B2.displacement(P_f[fid], int(rng.integers(len(P_f[fid]))), D)
                    if r is not None:
                        disp[k] = r
                la, lo = B2.place(nla, nlo, disp)
                drift.append(classes(analysis(la, lo), X.DEPTHS)[0])
            for arm, f in fc.items():
                for key, v in heidke(f, obs).items():
                    rec[f"{arm}_{key}"] = v
            for key in ("hits", "false_alarms", "misses", "correct_neg"):
                rec[f"DRIFT16_{key}"] = float(np.mean([heidke(f, obs)[key] for f in drift]))
            rows.append(rec)
            print(entry, {k: rec[k] for k in rec if k.endswith("_hss") or k == "truth_pos"})
    S = pd.DataFrame(rows).set_index("entry")
    S.to_csv(a.out / "per_entry_contingency.csv")

    def pooled(arm, ix):
        A, B, C, Dd = (S[f"{arm}_{k}"].to_numpy()[ix].sum() for k in ("hits", "false_alarms", "misses", "correct_neg"))
        n = A + B + C + Dd
        e = ((A + B) * (A + C) + (C + Dd) * (B + Dd)) / n
        return dict(hss=(A + Dd - e) / (n - e), hit_rate=A / (A + C) if A + C else np.nan, far=B / (A + B) if A + B else np.nan)

    allix = np.arange(len(S))
    idx = np.random.default_rng(SEED).integers(0, len(S), (NBOOT, len(S)))
    res = {arm: pooled(arm, allix) for arm in ("GOFS", "HOLD16", "DRIFT16")}
    diffs = {}
    for x, y in (("HOLD16", "GOFS"), ("HOLD16", "DRIFT16"), ("DRIFT16", "GOFS")):
        b = np.array([pooled(x, i)["hss"] - pooled(y, i)["hss"] for i in idx])
        diffs[f"{x} minus {y}"] = dict(diff=res[x]["hss"] - res[y]["hss"], ci95=[float(np.nanpercentile(b, 2.5)), float(np.nanpercentile(b, 97.5))])
    out = dict(experiment="B4", evidence="SIMULATED nodes on MODELED ocean; truth GLORYS12 (MODELED)", n_entries=len(S),
               n_profiles=int(S.n.sum()), truth_favourable_share=float(S.truth_pos.sum() / S.n.sum()),
               lower_bound_flags=int(S.lower_bound_flags.sum()), pooled=res, hss_differences=diffs, ndraw_drift=NDRAW, seed=SEED)
    (a.out / "result.json").write_text(json.dumps(out, indent=2, default=float))
    print(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    main()
