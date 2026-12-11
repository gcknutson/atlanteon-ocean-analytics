"""Constellation v3, Experiment C2: season replay with two persistent fields, Gulf (R2) and Caribbean (RC)
(PREREGISTRATION_v3_P34.md C2; 2019 to 2023 per D6). DESCRIPTIVE, SIMULATED on Exp 11 machinery (B2 per-entry SSE).

    python exp_c2.py --b2 deliverables/experiments/B2/per_entry_sse.csv --v2code ../Constellation_v2/code \
        --oct ../Constellation_v2/data/raw/october_study --out deliverables/experiments/C2
"""
import argparse, json, sys
from pathlib import Path
import numpy as np, pandas as pd

SEED, NBOOT = 20261029, 2000
ap = argparse.ArgumentParser()
for k in ("b2", "v2code", "oct", "out"):
    ap.add_argument("--" + k, type=Path, required=True)
a = ap.parse_args()
a.out.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(a.v2code))
import exp11 as X
prof, n_el = X.verification(a.oct)
S = pd.read_csv(a.b2, index_col=0)
S = S[S.field.isin(["R2", "RC"])]
v = pd.read_csv(a.oct / "ocean_OSSE_common_grid_verification_corrected.csv.gz", usecols=["storm_id"]).storm_id.unique()
el_ids = sorted(set(prof.storm_id)) if False else None
rows = []
rng = np.random.default_rng(SEED)
for yr, g in S.groupby("year"):
    red = 1 - np.sqrt(g.HOLD16_sse.sum() / g.HOLD16_n.sum()) / np.sqrt(g.GOFS_sse.sum() / g.GOFS_n.sum())
    r = dict(season=int(yr), entries=len(g), storms=g.storm.nunique(), reduction_HOLD16=float(red), ci_lo=np.nan, ci_hi=np.nan,
             entries_better=int((g.HOLD16_sse / g.HOLD16_n < g.GOFS_sse / g.GOFS_n).sum()))
    if len(g) >= 3:
        ix = rng.integers(0, len(g), (NBOOT, len(g)))
        b = 1 - np.sqrt(g.HOLD16_sse.to_numpy()[ix].sum(1) / g.HOLD16_n.to_numpy()[ix].sum(1)) / np.sqrt(g.GOFS_sse.to_numpy()[ix].sum(1) / g.GOFS_n.to_numpy()[ix].sum(1))
        r["ci_lo"], r["ci_hi"] = np.percentile(b, [2.5, 97.5])
    rows.append(r)
R = pd.DataFrame(rows)
R.to_csv(a.out / "per_season.csv", index=False)
tot = 1 - np.sqrt(S.HOLD16_sse.sum() / S.HOLD16_n.sum()) / np.sqrt(S.GOFS_sse.sum() / S.GOFS_n.sum())
out = dict(experiment="C2", evidence="SIMULATED nodes on MODELED ocean; DESCRIPTIVE", fields=["R2 Gulf of Mexico", "RC Caribbean"],
           seasons="2019 to 2023", entries=len(S), storms=int(S.storm.nunique()), eligible_storms_october_rule=int(n_el),
           share_of_eligible_storms_seen=float(S.storm.nunique() / n_el), entries_per_season_mean=float(len(S) / 5),
           pooled_reduction_HOLD16=float(tot), per_season=R.to_dict(orient="records"))
(a.out / "result.json").write_text(json.dumps(out, indent=2, default=float))
print(R.round(3).to_string()); print({k: v for k, v in out.items() if k != "per_season"})
