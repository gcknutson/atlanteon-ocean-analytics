"""Write metrics.csv for B2, B4, C1, C2 from their result files (no new analysis)."""
import json
from pathlib import Path
import pandas as pd

D = Path(__file__).resolve().parents[1] / "deliverables/experiments"
C = ["experiment", "metric", "value", "ci_lo", "ci_hi", "n", "n_clusters", "unit", "evidence_class", "note"]


def w(exp, rows):
    pd.DataFrame(rows, columns=C).to_csv(D / exp / "metrics.csv", index=False)


r = json.loads((D / "B2/result.json").read_text())
ev = "SIMULATED"
rows = [["B2", f"rmse_{k}", v, None, None, None, r["n_entries"], "C", ev, "pooled 20 to 150 m RMSE vs GLORYS12 truth"] for k, v in r["rmse"].items()]
for k, v in r["comparisons"].items():
    rows.append(["B2", "rel_reduction", v["rel_reduction"], None, None, None, r["n_entries"], "share", ev, f"{k}; {v['decision']}; {v['entries_better']} of {r['n_entries']} entries better"])
    rows.append(["B2", "diff_rmse", v["diff"], v["ci95"][0], v["ci95"][1], None, r["n_entries"], "C", ev, k])
for k, v in r["drift_node_status"].items():
    rows.append(["B2", k, v, None, None, None, r["n_entries"], "share", ev, "mean over entries and draws"])
rows.append(["B2", "drift_days_median", r["drift_days_median"], None, None, None, r["n_entries"], "days", ev, "15 May to storm analysis time"])
for k, v in r["pools"].items():
    rows.append(["B2", f"pool_{k}", v, None, None, None, None, "count", "MEASURED", "trajectories deployed April to July"])
for f, d in r["per_field"].items():
    for k, v in d.items():
        rows.append(["B2", f"rmse_field_{f}_{k}", v, None, None, None, None, "C", ev, ""])
w("B2", rows)

r = json.loads((D / "B4/result.json").read_text())
rows = []
for arm, d in r["pooled"].items():
    for k, v in d.items():
        rows.append(["B4", f"{k}_{arm}", v, None, None, r["n_profiles"], r["n_entries"], "score", ev, "RI-favourable: TCHP >= 50 kJ/cm2 and D26 >= 50 m"])
for k, v in r["hss_differences"].items():
    rows.append(["B4", "hss_difference", v["diff"], v["ci95"][0], v["ci95"][1], r["n_profiles"], r["n_entries"], "score", ev, k])
rows.append(["B4", "truth_favourable_share", r["truth_favourable_share"], None, None, r["n_profiles"], r["n_entries"], "share", "MODELED", "GLORYS12"])
w("B4", rows)

r = json.loads((D / "C1/result.json").read_text())
rows = [["C1", f"reduction_{k}", v["reduction"], v["ci95"][0], v["ci95"][1], None, 17, "share", ev, "vs operational analysis"] for k, v in r["performance"].items()]
R = pd.read_csv(D / "C1/cost_ratios.csv")
for _, x in R.iterrows():
    rows.append(["C1", "cost_ratio", x.cost_ratio, None, None, None, None, "ratio", "MODELED", f"{x.horizon}; {x.case}; {x.option}; matched N {x.matched_N}; lower cost at equal performance: {x.lower_cost_equal_perf}"])
    rows.append(["C1", "option_cost_usd", x.option_cost, None, None, None, None, "USD", "MODELED", f"{x.horizon}; {x.case}; {x.option}"])
    rows.append(["C1", "atlanteon_cost_usd", x.atl_cost, None, None, None, None, "USD", "MODELED", f"{x.horizon}; {x.case}; 16-node swath; price is a planning target"])
for k, v in r["sensitivity"].items():
    rows.append(["C1", k, v, None, None, None, None, "ratio", "MODELED", "sensitivity"])
rows.append(["C1", "ship_days_16_stations", r["ship_days_16_stations"], None, None, None, None, "days", "MODELED", "transit plus 12 stations per day"])
w("C1", rows)

r = json.loads((D / "C2/result.json").read_text())
rows = [["C2", k, r[k], None, None, None, None, "count" if "share" not in k and "reduction" not in k else "share", ev, ""] for k in
        ("entries", "storms", "eligible_storms_october_rule", "share_of_eligible_storms_seen", "entries_per_season_mean", "pooled_reduction_HOLD16")]
for s in r["per_season"]:
    rows.append(["C2", "season_reduction_HOLD16", s["reduction_HOLD16"], s["ci_lo"], s["ci_hi"], None, s["entries"], "share", ev, f"season {s['season']}; {s['entries_better']} of {s['entries']} better"])
w("C2", rows)
print("ok")
