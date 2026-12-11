"""Constellation v3, A3 exploratory E-A3-X1 (deviation D5, post hoc): event visibility in bracketing samples."""
import sys, json
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import exp_a3 as A

def main(pirata, out):
    out = Path(out); rng = np.random.default_rng(A.SEED)
    P = A.load(pirata); rows = []
    for st in A.STATIONS:
        S, ref = A.series(P, st)
        for y in sorted(set(S.index.year)):
            w = S[(S.index >= f"{y}-05-15") & (S.index <= f"{y}-12-15")]
            season = (w.index >= f"{y}-06-01") & (w.index <= f"{y}-11-30")
            if season.sum() < 150 or np.isfinite(w["T"].to_numpy()[season]).mean() < 0.8:
                continue
            for kind, col, thr in [("cool", "T", A.COOL), ("mix", "MLD", A.MIX)]:
                v = w[col].to_numpy()
                for o, e in A.events(v, thr, kind):
                    if not season[o]:
                        continue
                    r = dict(unit=f"{st}_{y}", kind=kind)
                    for name, I in [("argo_10d", 10), ("glider_5d", 5), ("sens_3d", 3)]:
                        vis, dl = [], []
                        for ph in range(I):
                            s1 = max([s for s in range(0, o + 1) if (s - ph) % I == 0], default=None)
                            s2 = min([s for s in range(e, len(v)) if (s - ph) % I == 0], default=None)
                            if s1 is None or s2 is None or not (np.isfinite(v[s1]) and np.isfinite(v[s2])):
                                vis.append(np.nan); continue
                            ch = v[s2] - v[s1]
                            ok = (ch <= thr) if kind == "cool" else (ch >= thr)
                            vis.append(float(ok)); dl.append(s2 - e)
                        r[f"vis_{name}"] = np.nanmean(vis) if np.isfinite(vis).any() else np.nan
                        r[f"delay_{name}"] = np.mean(dl) if dl else np.nan
                    rows.append(r)
    E = pd.DataFrame(rows); E.to_csv(out / "exploratory_x1_events.csv", index=False)
    M = []
    for name in ["argo_10d", "glider_5d", "sens_3d"]:
        for kind in ["all", "cool", "mix"]:
            d = E if kind == "all" else E[E.kind == kind]
            d = d.dropna(subset=[f"vis_{name}"])
            g = d.groupby("unit")[f"vis_{name}"].agg(["sum", "count"]); S, C = g["sum"].to_numpy(), g["count"].to_numpy()
            idx = rng.integers(0, len(g), (A.NBOOT, len(g))); b = S[idx].sum(1) / C[idx].sum(1)
            M.append(dict(experiment="A3", metric=f"EXPLORATORY_visible_share_{name}_{kind}", value=S.sum()/C.sum(), ci_lo=np.percentile(b,2.5), ci_hi=np.percentile(b,97.5), n=int(C.sum()), n_clusters=len(g), unit="share", evidence_class="MEASURED", note="EXPLORATORY, post hoc (D5)"))
        M.append(dict(experiment="A3", metric=f"EXPLORATORY_mean_delay_days_{name}", value=E[f"delay_{name}"].mean(), ci_lo=np.nan, ci_hi=np.nan, n=int(E[f"delay_{name}"].notna().sum()), n_clusters=np.nan, unit="days", evidence_class="MEASURED", note="EXPLORATORY: days from event end to the first scheduled sample"))
    m = pd.DataFrame(M); m.to_csv(out / "exploratory_x1_metrics.csv", index=False); print(m.to_string())

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
