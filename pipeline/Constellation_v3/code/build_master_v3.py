"""master_metrics_v3.csv: every v3 experiment's metrics.csv plus v2 master rows carried forward (program column)."""
from pathlib import Path
import pandas as pd
R = Path(__file__).resolve().parents[1]
parts = []
A1 = "A1" if (R / "deliverables/experiments/A1/metrics_FINAL.flag").exists() else "A1_with_wod_additions"
for e in [A1, "A2", "A3", "B1", "B2", "B4", "C1", "C2", "X1"]:
    d = pd.read_csv(R / "deliverables/experiments" / e / "metrics.csv", dtype=str, keep_default_na=False)
    d["experiment"] = d["experiment"].replace({"A1_with_wod_additions": "A1"})
    d.insert(0, "program", "v3")
    d["source_file"] = f"deliverables/experiments/{e}/metrics.csv"
    parts.append(d)
x = pd.read_csv(R / "deliverables/experiments/A3/exploratory_x1_metrics.csv", dtype=str, keep_default_na=False)
x.insert(0, "program", "v3")
x["source_file"] = "deliverables/experiments/A3/exploratory_x1_metrics.csv"
parts.append(x)
v2 = R.parent / "Constellation_v2/deliverables/master_metrics.csv"
d = pd.read_csv(v2, dtype=str, keep_default_na=False)
d.insert(0, "program", "v2 (carried forward)")
d["source_file"] = "Constellation_v2/deliverables/master_metrics.csv"
parts.append(d)
M = pd.concat(parts, ignore_index=True).fillna("")
M.to_csv(R / "deliverables/master_metrics_v3.csv", index=False)
print(len(M), M.groupby("program").size().to_dict())
