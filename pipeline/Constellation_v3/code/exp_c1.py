"""Constellation v3, Experiment C1: cost-effectiveness (PREREGISTRATION_v3_P34.md C1; deviation D9). MODELED economics.

Performance (relative 20 to 150 m RMSE reduction vs the operational analysis, SIMULATED): Exp 11 / B2 per-entry SSE
(deliverables/experiments/B2/per_entry_sse.csv), entry-cluster bootstrap. Costs: cited low/high ranges (C1_cost_inputs.csv).
ATLANTEON node price is a PLANNING TARGET, not a validated cost.

    python exp_c1.py --b2 deliverables/experiments/B2/per_entry_sse.csv --out deliverables/experiments/C1
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

SEED, NBOOT = 20261029, 2000
SEASON, MISSION = 183, 90
KNOT_KMH = 1.852
COST = [  # item, low, high, unit, source
    ("node", 11000, 25000, "USD per ATLANTEON node (PLANNING TARGET)", "ATLANTEON market model (Greg Knutson, 2026-12-09)"),
    ("vessel_day_small", 3000, 35000, "USD per deployment vessel day", "Ocean News & Technology May 2011; Deep-Sea News 2011"),
    ("glider_unit", 100000, 300000, "USD per glider", "ONT May 2011; Beyond Tomorrow 2026 review"),
    ("glider_ops_year", 30000, 80000, "USD per glider-year", "Beyond Tomorrow 2026 review"),
    ("glider_ops_day_sens", 1200, 1200, "USD per glider-day (sensitivity)", "ONT May 2011 (UNCW day rate)"),
    ("argo_float", 20000, 40000, "USD per float, all-in", "Argo FAQ, UCSD"),
    ("alamo_float", 20000, 20000, "USD per ALAMO float", "Navy SBIR N181-029"),
    ("flight_hour", 6000, 6000, "USD per aircraft flight hour", "HFIP 2009 report (low bound; no higher public figure confirmed)"),
    ("sortie_hours", 11, 11, "hours per sortie", "US Air Force WC-130J fact sheet"),
    ("ship_day", 15000, 35000, "USD per ship day", "Mail & Guardian 2006 citing Scripps; Deep-Sea News 2011"),
]
PORTS = {"R2": ((26.0, -88.0), (30.37, -89.09), "Gulfport, MS"), "R3": ((36.0, -72.0), (36.85, -76.29), "Norfolk, VA"),
         "RC": ((17.0, -76.0), (17.97, -76.79), "Kingston, Jamaica")}
PASSAGES_PER_FIELD_SEASON = 17 / (3 * 5)
STATIONS_PER_DAY = 12


def hav(a, b):
    p1, p2 = np.radians(a[0]), np.radians(b[0])
    x = np.sin((p2 - p1) / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(np.radians(b[1] - a[1]) / 2) ** 2
    return 2 * 6371 * np.arcsin(np.sqrt(x))


def ship_days(n_stations):
    transit = np.mean([2 * hav(c, p) / (10 * KNOT_KMH) / 24 for c, p, _ in PORTS.values()])
    return transit + n_stations / STATIONS_PER_DAY, transit


def costs(c, N, days, deployments=1, glider_ops="year"):
    """Season (days) cost for each option delivering N profiles at analysis time. c: dict item -> value."""
    sd, _ = ship_days(N)
    passages = PASSAGES_PER_FIELD_SEASON * days / SEASON
    out = {
        "ATLANTEON swath": N * c["node"] + deployments * sd * c["vessel_day_small"],
        "Gliders (station holding)": N * c["glider_unit"] + sd * c["vessel_day_small"]
        + N * (c["glider_ops_year"] * days / 365 if glider_ops == "year" else c["glider_ops_day_sens"] * days),
        "Argo-type floats (drift)": N * c["argo_float"],
        "Argo-type floats re-seeded every 30 d": N * c["argo_float"] * int(np.ceil(days / 30)),
        "Aircraft ALAMO drops per storm": passages * (N * c["alamo_float"] + c["sortie_hours"] * c["flight_hour"]),
        "Ship CTD survey per storm": passages * sd * c["ship_day"],
    }
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--b2", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(COST, columns=["item", "low", "high", "unit", "source"]).assign(accessed="2026-10-29 to 2026-12-10").to_csv(a.out / "C1_cost_inputs.csv", index=False)
    lo = {k: l for k, l, h, *_ in COST}
    hi = {k: h for k, l, h, *_ in COST}
    mid = {k: (lo[k] + hi[k]) / 2 for k in lo}

    S = pd.read_csv(a.b2, index_col=0)
    idx = np.random.default_rng(SEED).integers(0, len(S), (NBOOT, len(S)))

    def red(arm, ix=None):
        q = S if ix is None else S.iloc[ix]
        r = np.sqrt(q[arm + "_sse"].sum() / q[arm + "_n"].sum())
        g = np.sqrt(q["GOFS_sse"].sum() / q["GOFS_n"].sum())
        return 1 - r / g

    perf = {}
    for arm in ("HOLD16", "HOLD36", "DRIFT16", "DRIFT36", "DRIFT16_reseed", "DRIFT36_reseed"):
        b = np.array([red(arm, i) for i in idx])
        perf[arm] = dict(reduction=float(red(arm)), ci95=[float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))])
    target = perf["HOLD16"]["reduction"]
    # performance delivered by each option at N = 16 and 36
    opt_perf = {"ATLANTEON swath": ("HOLD16", "HOLD36"), "Gliders (station holding)": ("HOLD16", "HOLD36"),
                "Argo-type floats (drift)": ("DRIFT16", "DRIFT36"), "Argo-type floats re-seeded every 30 d": ("DRIFT16_reseed", "DRIFT36_reseed"),
                "Aircraft ALAMO drops per storm": ("HOLD16", "HOLD36"), "Ship CTD survey per storm": ("HOLD16", "HOLD36")}
    rows = []
    for days, lab in ((SEASON, "season_183d"), (MISSION, "mission_90d")):
        for case, cA, cX in (("pessimistic", hi, lo), ("central", mid, mid), ("optimistic", lo, hi)):
            atl = costs(cA, 16, days)["ATLANTEON swath"]
            for opt, (a16, a36) in opt_perf.items():
                if opt == "ATLANTEON swath":
                    continue
                p16, p36 = perf[a16]["reduction"], perf[a36]["reduction"]
                if p16 >= target - 0.02:
                    N, met = 16, True
                elif p36 >= target - 0.02:
                    N, met = 36, True
                else:
                    N, met = None, False
                c = costs(cX, N, days)[opt] if met else np.nan
                rows.append(dict(horizon=lab, case=case, option=opt, matched_N=N, reached_target=met,
                                 option_perf_16=p16, option_perf_36=p36, atl_cost=atl, option_cost=c, cost_ratio=c / atl if met else np.nan,
                                 lower_cost_equal_perf=bool(met and c / atl > 1)))
    R = pd.DataFrame(rows)
    R.to_csv(a.out / "cost_ratios.csv", index=False)
    # frontier points (season, central with low/high band) for N = 16 and 36
    fr = []
    for opt, arms in opt_perf.items():
        for N, arm in zip((16, 36), arms):
            fr.append(dict(option=opt, N=N, reduction=perf[arm]["reduction"], ci_lo=perf[arm]["ci95"][0], ci_hi=perf[arm]["ci95"][1],
                           cost_low=costs(lo, N, SEASON)[opt], cost_mid=costs(mid, N, SEASON)[opt], cost_high=costs(hi, N, SEASON)[opt]))
    F = pd.DataFrame(fr)
    F.to_csv(a.out / "frontier_points.csv", index=False)
    sens = dict(
        glider_3season_amortized_pessimistic=float((costs(lo, 16, SEASON)["Gliders (station holding)"] - 16 * lo["glider_unit"] * 2 / 3) / costs(hi, 16, SEASON)["ATLANTEON swath"]),
        glider_dayrate_ops_central=float(costs(mid, 16, SEASON, glider_ops="day")["Gliders (station holding)"] / costs(mid, 16, SEASON)["ATLANTEON swath"]),
        atlanteon_two_deployments_pessimistic_vs_glider=float(costs(lo, 16, SEASON)["Gliders (station holding)"] / costs(hi, 16, SEASON, deployments=2)["ATLANTEON swath"]),
    )
    sd, tr = ship_days(16)
    out = dict(experiment="C1", evidence="MODELED economics; performance SIMULATED (Exp 11, B2); ATLANTEON price is a planning target",
               target_reduction_HOLD16=target, performance=perf, ship_days_16_stations=sd, transit_days_mean=tr,
               passages_per_field_season=PASSAGES_PER_FIELD_SEASON, ports={k: v[2] for k, v in PORTS.items()},
               primary=R[(R.horizon == "season_183d")].to_dict(orient="records"), sensitivity=sens, seed=SEED)
    (a.out / "result.json").write_text(json.dumps(out, indent=2, default=float))
    pd.set_option("display.width", 250)
    print(R[R.horizon == "season_183d"][["case", "option", "matched_N", "option_perf_16", "option_perf_36", "atl_cost", "option_cost", "cost_ratio", "lower_cost_equal_perf"]].round(3).to_string())
    print(json.dumps(perf, indent=1), sens, sd, tr)


if __name__ == "__main__":
    main()
