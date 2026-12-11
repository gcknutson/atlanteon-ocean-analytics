"""Constellation v3, Experiment A2: too late to insert (PREREGISTRATION_v3.md, A2, frozen 2026-10-29T22:04Z).

    python exp_a2.py --ibtracs <ibtracs.NA.list.v04r01.csv> --out <deliverables/experiments/A2>

Evidence class: PUBLISHED-DERIVED (IBTrACS best tracks). First-advisory time is a best-track proxy.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

SEED, NBOOT = 20261029, 2000
TRACK_STATUS = {"TD", "TS", "HU", "SD", "SS"}
EV = "PUBLISHED-DERIVED"


def load(path):
    cols = ["SID", "SEASON", "NAME", "ISO_TIME", "TRACK_TYPE", "LAT", "LON", "USA_WIND", "USA_STATUS", "LANDFALL", "DIST2LAND"]
    d = pd.read_csv(path, skiprows=[1], usecols=cols, low_memory=False, keep_default_na=False, na_values=[" ", ""])
    d = d[d.TRACK_TYPE == "main"].copy()
    d["t"] = pd.to_datetime(d.ISO_TIME)
    for c in ["SEASON", "LAT", "LON", "USA_WIND", "LANDFALL", "DIST2LAND"]:
        d[c] = pd.to_numeric(d[c], errors="coerce")
    d["USA_STATUS"] = d.USA_STATUS.astype(str).str.strip()
    syn = d[(d.t.dt.minute == 0) & d.t.dt.hour.isin([0, 6, 12, 18])].copy()
    return syn


def us_mainland(lat, lon):
    """Approximate US mainland coast box (fixed in deviation D1 before any result)."""
    ok = (lat >= 25.0) & (lon >= -97.8) & (lon <= -66.9)
    ok &= ~((lat < 27.5) & (lon > -80.0))  # Bahamas
    ok &= ~((lon < -97.0) & (lat < 25.9))  # Mexico south of the Rio Grande
    return ok


def per_storm(syn, y0=2000, y1=2024):
    rows = []
    for sid, g in syn[(syn.SEASON >= y0) & (syn.SEASON <= y1)].groupby("SID"):
        g = g.sort_values("t").set_index("t")
        trk = g[g.USA_STATUS.isin(TRACK_STATUS)]
        if trk.empty:
            continue
        t_adv = trk.index[0]
        # RI onset: track point with +30 kt at t+24h (any synoptic main-track record), previous track point not RI
        w = g.USA_WIND
        w24 = w.reindex(trk.index + pd.Timedelta(hours=24)).to_numpy()
        ri = (w24 - trk.USA_WIND.to_numpy()) >= 30
        ri = np.where(np.isnan(w24) | trk.USA_WIND.isna().to_numpy(), False, ri)
        onset = ri & ~np.r_[False, ri[:-1]]
        t_ri = trk.index[onset][0] if onset.any() else pd.NaT
        n_ri = int(onset.sum())
        after = trk[trk.index >= t_adv]
        lf = after[(after.LANDFALL == 0) | (after.DIST2LAND == 0)]
        t_lf = lf.index[0] if len(lf) else pd.NaT
        rows.append(dict(SID=sid, season=int(g.SEASON.iloc[0]), name=str(g.NAME.iloc[0]), t_first_advisory=t_adv,
                         t_first_ri=t_ri, n_ri_episodes=n_ri, t_first_landfall=t_lf,
                         landfall_lat=lf.LAT.iloc[0] if len(lf) else np.nan, landfall_lon=lf.LON.iloc[0] if len(lf) else np.nan,
                         max_wind=float(g.USA_WIND.max())))
    s = pd.DataFrame(rows)
    s["h_to_ri"] = (s.t_first_ri - s.t_first_advisory).dt.total_seconds() / 3600
    s["h_to_landfall"] = (s.t_first_landfall - s.t_first_advisory).dt.total_seconds() / 3600
    s["us_mainland_landfall"] = us_mainland(s.landfall_lat, s.landfall_lon) & s.t_first_landfall.notna()
    return s


def share_ci(x, thr, rng):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    p = float(np.mean(x < thr))
    b = np.array([np.mean(rng.choice(x, len(x)) < thr) for _ in range(NBOOT)])
    return p, float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5)), len(x)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ibtracs", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out)
    (out / "figures").mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    s = per_storm(load(a.ibtracs))
    s.to_csv(out / "per_storm.csv", index=False)

    M = []

    def add(metric, val, lo=np.nan, hi=np.nan, n=np.nan, unit="share", note=""):
        M.append(dict(experiment="A2", metric=metric, value=val, ci_lo=lo, ci_hi=hi, n=n, unit=unit, evidence_class=EV, note=note))

    add("n_storms_2000_2024", len(s), unit="count")
    ri = s.h_to_ri.dropna()
    lf = s.h_to_landfall.dropna()
    add("n_storms_with_ri", len(ri), unit="count")
    add("n_storms_with_landfall", len(lf), unit="count")
    gate = {"ri": len(ri) >= 60, "landfall": len(lf) >= 60}
    for lab, x in [("ri", ri), ("landfall", lf)]:
        for thr in [24, 48, 72]:
            p, lo, hi, n = share_ci(x, thr, rng)
            tag = "PRIMARY" if (lab == "ri" and thr == 48) else ("CO-PRIMARY" if (lab == "landfall" and thr == 48) else "secondary")
            add(f"share_{lab}_under_{thr}h", p, lo, hi, n, note=tag)
        q = np.percentile(x, [25, 50, 75])
        add(f"median_h_to_{lab}", float(q[1]), float(q[0]), float(q[2]), len(x), unit="hours", note="ci columns hold quartiles")
    usl = s[s.us_mainland_landfall].h_to_landfall
    p, lo, hi, n = share_ci(usl, 48, rng)
    add("share_us_mainland_landfall_under_48h", p, lo, hi, n, note="secondary; approximate coast box (D1)")
    for (y0, y1) in [(2000, 2012), (2013, 2024)]:
        sub = s[(s.season >= y0) & (s.season <= y1)]
        for lab, col in [("ri", "h_to_ri"), ("landfall", "h_to_landfall")]:
            p, lo, hi, n = share_ci(sub[col], 48, rng)
            add(f"share_{lab}_under_48h_{y0}_{y1}", p, lo, hi, n, note="secondary")
    add("first_advisory_at_or_after_onset_ri", float(np.mean(ri <= 0)), n=len(ri), note="lead time 0: RI begins at first track point")
    add("first_advisory_at_landfall", float(np.mean(lf <= 0)), n=len(lf), note="lead time 0: landfall within 6 h of first track point")
    m = pd.DataFrame(M)
    m.to_csv(out / "metrics.csv", index=False)

    # figure: cumulative share with 48 h line
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(8, 4.5), dpi=150)
    for x, lab, c in [(ri, "First rapid intensification", "#c0392b"), (lf, "First landfall", "#1f5fa8")]:
        xs = np.sort(x.to_numpy())
        ax.step(np.r_[0, xs], np.r_[0, np.arange(1, len(xs) + 1) / len(xs)], where="post", color=c, lw=2, label=f"{lab} (n = {len(xs)})")
    ax.axvline(48, color="#444", ls="--", lw=1)
    ax.axvspan(24, 36, color="#999", alpha=0.18, lw=0)
    ax.text(30, 0.03, "published air-drop\nlead 24 to 36 h", ha="center", fontsize=8, color="#333")
    ax.text(49, 0.95, "48 h", fontsize=9, color="#444", va="top")
    ax.set_xlim(0, 240)
    ax.set_ylim(0, 1)
    ax.set_xlabel("Hours from first advisory (best-track proxy)")
    ax.set_ylabel("Share of storms")
    ax.set_title("A2. Time from first advisory to rapid intensification and landfall, Atlantic 2000 to 2024")
    ax.legend(loc="lower right", frameon=False)
    ax.grid(alpha=0.25)
    fig.text(0.01, 0.005, "PUBLISHED-DERIVED from IBTrACS v04r01. First advisory = first TD/TS/HU/SD/SS best-track point.", fontsize=7, color="#555")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(out / "figures" / "A2_lead_time_cdf.png")

    res = {r.metric: dict(value=r.value, ci=[r.ci_lo, r.ci_hi], n=r.n) for r in m.itertuples()}
    res["precision_gate_n_at_least_60"] = gate
    (out / "result.json").write_text(json.dumps(res, indent=2, default=float))
    print(m.to_string())


if __name__ == "__main__":
    main()
