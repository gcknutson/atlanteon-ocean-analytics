"""Exp 5 exploratory analysis E5-X1 (Deviation D9): max Bartlett within the GPS uncertainty region."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import exp05_propagation as E, normal_modes as nm
from ocean_common import SEED

raw, out = Path(sys.argv[1]), Path(sys.argv[2])
vla = E.VLA(raw / "swellex96/J1312315.vla.21els.sio")
P, _ = E.water_profiles(raw)
D = pd.read_csv(out / "tone_detection.csv")
D = D[D.valid]
zg = np.arange(40.0, 70.0 + 1e-9, 2.0)
rows = []
arms = ["M1_insitu", "M2_climatology", "M0_isovelocity"]
modes = {(a, t): nm.swellex_env(float(t), P[a], water_depth=E.WD) for a in arms for t in E.TONES}
for wi, g in D.groupby("win"):
    x = vla.segment(wi * E.WIN, E.WIN)
    rt = g.range_m.iloc[0]
    rg = np.arange(max(500.0, rt - 500), rt + 500 + 1e-9, 10.0)
    for r in g.itertuples():
        K, _, _ = E.window_csdm(x, r.tone)
        rec = dict(win=wi, tone=r.tone, range_m=rt, t_s=r.t_s)
        for a in arms:
            B = E.bartlett(nm.field(modes[(a, r.tone)], zg, E.DEPTHS, rg), K)
            iz, ir = np.unravel_index(np.argmax(B), B.shape)
            rec[a] = float(B[iz, ir]); rec[a + "_dr"] = float(rg[ir] - rt); rec[a + "_z"] = float(zg[iz])
        rows.append(rec)
R = pd.DataFrame(rows)
R.to_csv(out / "exploratory_bartlett_near_gps.csv", index=False)
blk = (R.t_s // 300).astype(int).to_numpy(); ub = np.unique(blk); rng = np.random.default_rng(SEED)
idx = [np.where(blk == b)[0] for b in ub]
def boot(a, b):
    d = (R[a] - R[b]).to_numpy()
    st = [d[np.concatenate([idx[k] for k in rng.integers(0, len(ub), len(ub))])].mean() for _ in range(2000)]
    return float(d.mean()), float(np.percentile(st, 2.5)), float(np.percentile(st, 97.5))
res = dict(analysis="E5-X1 exploratory (D9)", n_pairs=int(len(R)), mean={a: float(R[a].mean()) for a in arms},
           by_tone=R.groupby("tone")[arms].mean().round(4).to_dict(),
           insitu_minus_climatology=boot("M1_insitu", "M2_climatology"), insitu_minus_isovelocity=boot("M1_insitu", "M0_isovelocity"),
           climatology_minus_isovelocity=boot("M2_climatology", "M0_isovelocity"),
           median_best_depth={a: float(R[a + "_z"].median()) for a in arms}, median_abs_range_offset={a: float(R[a + "_dr"].abs().median()) for a in arms})
(out / "exploratory_result.json").write_text(json.dumps(res, indent=2))
print(json.dumps({k: res[k] for k in ("n_pairs", "mean", "insitu_minus_climatology", "insitu_minus_isovelocity", "climatology_minus_isovelocity", "median_best_depth", "median_abs_range_offset")}, indent=1))
print(pd.DataFrame(res["by_tone"]))
