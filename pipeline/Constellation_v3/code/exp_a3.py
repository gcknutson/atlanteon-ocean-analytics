"""Constellation v3, Experiment A3: what a 10-day cycle misses (PREREGISTRATION_v3.md, A3; deviation D4).

    python exp_a3.py --pirata <csv> --out <dir>

Evidence class: MEASURED (PIRATA moored daily temperature).
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

SEED, NBOOT = 20261029, 2000
STATIONS = ["4n23w", "4n38w", "8n38w", "12n23w", "12n38w", "15n38w", "20n38w", "21n23w"]
SCHEDULES = {"daily": 1, "glider_5d": 5, "argo_10d": 10, "sens_3d": 3}
COOL, MIX, WIN, MERGE, PRE, POST = -1.0, 20.0, 3, 5, 3, 2


def load(path):
    d = pd.read_csv(path, skiprows=[1])
    d = d[d.station.isin(STATIONS) & d.QT_5020.isin([1, 2, 3])].copy()
    d["date"] = pd.to_datetime(d.time).dt.tz_convert(None).dt.normalize()
    return d.pivot_table(index=["station", "date"], columns="depth", values="T_20", aggfunc="mean")


def mld(row_T, depths, ref_depth):
    tref = row_T.get(ref_depth, np.nan)
    if not np.isfinite(tref):
        return np.nan
    z = [z for z in depths if z >= ref_depth and np.isfinite(row_T.get(z, np.nan))]
    for z0, z1 in zip(z[:-1], z[1:]):
        t0, t1 = row_T[z0], row_T[z1]
        if t1 < tref - 0.2:
            if t0 < tref - 0.2:
                return z0
            return z0 + (tref - 0.2 - t0) * (z1 - z0) / (t1 - t0)
    return np.nan


def series(P, st):
    x = P.loc[st].sort_index()
    x = x.reindex(pd.date_range(x.index.min(), x.index.max(), freq="D"))
    depths = sorted(c for c in x.columns if x[c].notna().any())
    # shallowest level at or above 10 m: 1 m where present that day, else 5 m, else 10 m
    surf = pd.Series(np.nan, index=x.index)
    for z in [10.0, 5.0, 1.0]:
        if z in depths:
            surf = x[z].combine_first(surf)
    ref = 10.0 if (10.0 in depths and x[10.0].notna().mean() > 0.3) else 1.0
    M = np.array([mld(r, depths, ref) for r in x[depths].to_dict("records")])
    return pd.DataFrame(dict(T=surf.to_numpy(), MLD=M), index=x.index), ref


def events(v, sign_thr, kind):
    """Onsets where v[d+k]-v[d] meets threshold for some k in 1..3; return list of (onset, end)."""
    n = len(v)
    out = []
    for d in range(n):
        if not np.isfinite(v[d]):
            continue
        for k in range(1, WIN + 1):
            if d + k < n and np.isfinite(v[d + k]):
                ch = v[d + k] - v[d]
                if (kind == "cool" and ch <= sign_thr) or (kind == "mix" and ch >= sign_thr):
                    out.append([d, d + k])
                    break
    merged = []
    for o, e in out:
        if merged and o - merged[-1][0] < MERGE:
            merged[-1][1] = max(merged[-1][1], e)
        else:
            merged.append([o, e])
    return merged


def caught(v, onset, end, interval, phase, thr, kind):
    s1 = [s for s in range(onset - PRE, onset + 1) if s >= 0 and (s - phase) % interval == 0 and s < len(v) and np.isfinite(v[s])]
    s2 = [s for s in range(onset + 1, end + POST + 1) if (s - phase) % interval == 0 and s < len(v) and np.isfinite(v[s])]
    for a in s1:
        for b in s2:
            ch = v[b] - v[a]
            if (kind == "cool" and ch <= thr) or (kind == "mix" and ch >= thr):
                return True
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pirata", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out)
    (out / "figures").mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    P = load(a.pirata)
    rows, units = [], []
    for st in STATIONS:
        S, ref = series(P, st)
        for y in sorted(set(S.index.year)):
            w = S[(S.index >= f"{y}-05-25") & (S.index <= f"{y}-12-05")]  # buffer for pre/post samples
            season = (w.index >= f"{y}-06-01") & (w.index <= f"{y}-11-30")
            if season.sum() < 150 or np.isfinite(w["T"].to_numpy()[season]).mean() < 0.8:
                continue
            units.append(dict(station=st, year=y, ref_depth=ref))
            for kind, col, thr in [("cool", "T", COOL), ("mix", "MLD", MIX)]:
                v = w[col].to_numpy()
                for o, e in events(v, thr, kind):
                    if not season[o]:
                        continue
                    r = dict(station=st, year=y, kind=kind, onset=w.index[o].date(), end=w.index[e].date(), size=float(v[e] - v[o]))
                    for name, I in SCHEDULES.items():
                        r[name] = np.mean([caught(v, o, e, I, ph, thr, kind) for ph in range(I)])
                    rows.append(r)
    E = pd.DataFrame(rows)
    U = pd.DataFrame(units)
    E.to_csv(out / "events.csv", index=False)
    U.to_csv(out / "mooring_years.csv", index=False)
    E["unit"] = E.station + "_" + E.year.astype(str)

    def boot_share(df, col):
        g = df.groupby("unit")[col].agg(["sum", "count"])
        S, C = g["sum"].to_numpy(), g["count"].to_numpy()
        idx = rng.integers(0, len(g), (NBOOT, len(g)))
        b = S[idx].sum(1) / C[idx].sum(1)
        return float(S.sum() / C.sum()), float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5)), int(C.sum()), len(g)

    def boot_diff(df, c1, c2):
        g = df.groupby("unit").agg(a=(c1, "sum"), b=(c2, "sum"), n=(c1, "count"))
        A, B, N = g.a.to_numpy(), g.b.to_numpy(), g.n.to_numpy()
        idx = rng.integers(0, len(g), (NBOOT, len(g)))
        bs = (A[idx].sum(1) - B[idx].sum(1)) / N[idx].sum(1)
        return float((A.sum() - B.sum()) / N.sum()), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5)), int(N.sum()), len(g)

    M = []

    def add(metric, v, unit="share", note=""):
        val, lo, hi, n, k = v if isinstance(v, tuple) else (v, np.nan, np.nan, np.nan, np.nan)
        M.append(dict(experiment="A3", metric=metric, value=val, ci_lo=lo, ci_hi=hi, n=n, n_clusters=k, unit=unit, evidence_class="MEASURED", note=note))

    add("n_mooring_years", len(U), "count")
    add("n_stations", U.station.nunique(), "count")
    add("n_events", len(E), "count")
    add("n_cooling_events", int((E.kind == "cool").sum()), "count")
    add("n_mixing_events", int((E.kind == "mix").sum()), "count")
    gate = len(U) >= 8 and len(E) >= 30
    for name in SCHEDULES:
        add(f"catch_share_{name}_all", boot_share(E, name), note="PRIMARY input" if name in ("daily", "argo_10d") else ("secondary" if name == "glider_5d" else "sensitivity"))
        for kind in ["cool", "mix"]:
            add(f"catch_share_{name}_{kind}", boot_share(E[E.kind == kind], name), note="secondary")
    add("missed_share_argo_10d_all", tuple([1 - boot_share(E, "argo_10d")[0]] + [1 - boot_share(E, "argo_10d")[2], 1 - boot_share(E, "argo_10d")[1]] + list(boot_share(E, "argo_10d")[3:])), note="1 minus catch share")
    add("paired_diff_daily_minus_argo_10d", boot_diff(E, "daily", "argo_10d"), note="PRIMARY")
    add("paired_diff_daily_minus_glider_5d", boot_diff(E, "daily", "glider_5d"), note="secondary")
    # by size
    E["big"] = np.where(E.kind == "cool", E["size"] <= -2.0, E["size"] >= 40.0)
    for big, lab in [(True, "large"), (False, "moderate")]:
        add(f"catch_share_argo_10d_{lab}_events", boot_share(E[E.big == big], "argo_10d"), note="secondary by size (large: cooling of 2 C or more, mixing of 40 m or more)")
    m = pd.DataFrame(M)
    m.to_csv(out / "metrics.csv", index=False)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(8, 4.4), dpi=150)
    labs = [("argo_10d", "Every 10 days\n(Argo-like)"), ("glider_5d", "Every 5 days\n(glider revisit)"), ("sens_3d", "Every 3 days"), ("daily", "Daily\n(station-keeping node)")]
    vals = [m.loc[m.metric == f"catch_share_{k}_all"].iloc[0] for k, _ in labs]
    x = np.arange(len(labs))
    ax.bar(x, [v.value * 100 for v in vals], color=["#c0392b", "#e08e45", "#9aa9b8", "#2e8b57"],
           yerr=[[100 * (v.value - v.ci_lo) for v in vals], [100 * (v.ci_hi - v.value) for v in vals]], capsize=4)
    for i, v in enumerate(vals):
        ax.text(i, v.value * 100 + 4, f"{v.value*100:.0f}%", ha="center", fontsize=10)
    ax.set_xticks(x)
    ax.set_xticklabels([l for _, l in labs], fontsize=8)
    ax.set_ylim(0, 112)
    ax.set_ylabel("Share of upper-ocean events caught")
    ax.set_title(f"A3. Rapid cooling and mixing events at {U.station.nunique()} PIRATA moorings ({len(E)} events)")
    ax.grid(axis="y", alpha=0.25)
    fig.text(0.01, 0.005, "MEASURED: PIRATA daily temperature, June to November 2000 to 2024. Daily equals the truth's own resolution (100% by construction).", fontsize=7, color="#555")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(out / "figures" / "A3_catch_share.png")
    res = {r.metric: dict(value=r.value, ci=[r.ci_lo, r.ci_hi], n=r.n) for r in m.itertuples()}
    res["precision_gate_met"] = gate
    (out / "result.json").write_text(json.dumps(res, indent=1, default=float))
    print(m.to_string())


if __name__ == "__main__":
    main()
