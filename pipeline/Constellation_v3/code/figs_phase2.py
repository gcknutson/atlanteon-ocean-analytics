"""Figures for B2, C1, C2 from their result files only."""
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

D = Path(__file__).resolve().parents[1] / "deliverables/experiments"
INK, INK2, MUTED, GRID = "#1f2328", "#4a5560", "#7a858f", "#e4e7ea"
HOLD, DRIFT, BASE = "#1f6fd1", "#d9822b", "#9aa3ab"
plt.rcParams.update({"text.usetex": False, "axes.formatter.use_mathtext": False, "font.family": "DejaVu Sans", "axes.edgecolor": "#c9ced3", "axes.grid": True, "grid.color": GRID,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.titlelocation": "left"})


def foot(fig, s):
    fig.text(0.01, 0.01, s, fontsize=7.5, color=MUTED)


def b2():
    r = json.loads((D / "B2/result.json").read_text())
    fig = plt.figure(figsize=(13, 6.2), dpi=150)
    ax = fig.add_axes([0.06, 0.14, 0.38, 0.66])
    groups = [("All 17", None), ("Gulf", "R2"), ("Cape Hatteras", "R3"), ("Caribbean", "RC")]
    arms = [("GOFS", "Navy operational analysis", BASE), ("DRIFT16", "+ 16 drifting floats", DRIFT), ("HOLD16", "+ 16 station-keeping nodes", HOLD)]
    x = np.arange(len(groups))
    for k, (arm, lab, c) in enumerate(arms):
        v = [r["rmse"][arm] if f is None else r["per_field"][f][arm] for _, f in groups]
        ax.bar(x + (k - 1) * 0.27, v, 0.25, color=c, label=lab, zorder=2)
        for xi, yv in zip(x, v):
            ax.text(xi + (k - 1) * 0.27, yv + 0.03, f"{yv:.2f}", ha="center", fontsize=8, color=INK2)
    ax.set_xticks(x, [g for g, _ in groups])
    ax.set_ylabel("Temperature error, 20 to 150 m (C)")
    ax.grid(axis="x", visible=False)
    ax.legend(frameon=False, fontsize=9, loc="upper left")
    ax.set_title("Error under 17 storm passages, 2019 to 2023", fontsize=11, color=INK)
    ax2 = fig.add_axes([0.70, 0.14, 0.27, 0.66])
    c = r["comparisons"]
    rows = [("16 nodes vs 16 drifting floats\n(primary)", "PRIMARY HOLD16 vs DRIFT16"), ("36 nodes vs 36 drifting floats", "HOLD36 vs DRIFT36"),
            ("16 nodes vs 16 surface drifters", "HOLD16 vs DRIFT16_gdp"), ("16 nodes vs 16 floats\nre-seeded every 30 days", "HOLD16 vs DRIFT16_reseed")]
    y = np.arange(len(rows))[::-1]
    for yi, (lab, k) in zip(y, rows):
        v = c[k]["rel_reduction"] * 100
        ax2.barh(yi, v, 0.55, color=HOLD if k.startswith("PRIMARY") else "#7fa9df", zorder=2)
        ax2.text(v + 0.8, yi, f"{v:.1f}%", va="center", fontsize=9, color=INK)
    ax2.axvline(10, color=MUTED, ls="--", lw=1)
    ax2.axvline(25, color=MUTED, ls="--", lw=1)
    ax2.text(10.4, -0.62, "10% bar", fontsize=8, color=MUTED)
    ax2.text(25.4, -0.62, "25% bar", fontsize=8, color=MUTED)
    ax2.set_yticks(y, [l for l, _ in rows], fontsize=9)
    ax2.set_xlim(0, 35)
    ax2.set_xlabel("%")
    ax2.grid(axis="y", visible=False)
    ax2.set_title("Lower error with station keeping\n(all four: interval excludes zero)", fontsize=11, color=INK)
    ax2.set_ylim(-0.8, len(rows) - 0.4)
    fig.text(0.06, 0.95, f"B2: holding station cut error {c['PRIMARY HOLD16 vs DRIFT16']['rel_reduction']:.1%} against the same 16 sensors drifting",
             fontsize=15, fontweight="bold", color=INK)
    fig.text(0.06, 0.905, "Drifting floats kept only about a third of the gain over the operational analysis (9.3% vs 30.5%).", fontsize=11, color=INK2)
    foot(fig, "SIMULATED nodes on MODELED ocean (GOFS 3.1 background, GLORYS12 truth). Drift paths: real Argo and GDP trajectories (MEASURED). Station keeping is a design target.")
    fig.savefig(D / "B2/figures/B2_hold_vs_drift.png")
    plt.close(fig)


def c1():
    F = pd.read_csv(D / "C1/frontier_points.csv")
    F = F[F.N == 16]
    order = ["ATLANTEON swath", "Ship CTD survey per storm", "Aircraft ALAMO drops per storm", "Gliders (station holding)",
             "Argo-type floats (drift)", "Argo-type floats re-seeded every 30 d"]
    lab = {"ATLANTEON swath": "ATLANTEON 16-node swath\n(price is a planning target)", "Ship CTD survey per storm": "Ship CTD, one survey\nper storm (snapshot)",
           "Aircraft ALAMO drops per storm": "Aircraft float drops\nper storm (if on time)", "Gliders (station holding)": "16 gliders\nholding station",
           "Argo-type floats (drift)": "16 Argo-type floats\n(drift)", "Argo-type floats re-seeded every 30 d": "16 floats re-seeded\nevery 30 days"}
    fig = plt.figure(figsize=(12.5, 6.4), dpi=150)
    ax = fig.add_axes([0.08, 0.13, 0.62, 0.7])
    for o in order:
        q = F[F.option == o].iloc[0]
        col = HOLD if o.startswith("ATL") else (DRIFT if "Argo" in o else BASE)
        ax.plot([q.cost_low / 1e6, q.cost_high / 1e6], [q.reduction * 100] * 2, color=col, lw=6, alpha=0.45, solid_capstyle="round")
        ax.scatter(q.cost_mid / 1e6, q.reduction * 100, s=70, color=col, zorder=3, edgecolor="white")
        dy = {"Ship CTD survey per storm": 2.2, "Aircraft ALAMO drops per storm": -3.2, "ATLANTEON swath": 2.2, "Gliders (station holding)": 2.2,
              "Argo-type floats (drift)": 2.2, "Argo-type floats re-seeded every 30 d": -4.0}[o]
        ax.text(q.cost_mid / 1e6, q.reduction * 100 + dy, lab[o], fontsize=8.5, ha="center", color=INK2)
    ax.set_xscale("log")
    ax.set_xticks([0.05, 0.1, 0.2, 0.5, 1, 2, 5], ["0.05", "0.1", "0.2", "0.5", "1", "2", "5"])
    ax.minorticks_off()
    ax.set_xlabel("Cost of one 183-day season, one 6 by 8 degree field (USD millions, log scale; bar = low to high cited cost)")
    ax.set_ylabel("Error reduction vs operational analysis (%)")
    ax.set_ylim(0, 42)
    ax.set_title("Same 30.5% gain: station-keeping swath vs alternatives", fontsize=11, color=INK)
    R = pd.read_csv(D / "C1/cost_ratios.csv")
    R = R[R.horizon == "season_183d"]
    g = lambda o, cs: R[(R.option == o) & (R.case == cs)].cost_ratio.iloc[0]  # noqa: E731
    t = ("Cost relative to the ATLANTEON swath\n(worst case for ATLANTEON / central)\n\n"
         f"Gliders: {g('Gliders (station holding)', 'pessimistic'):.1f}x / {g('Gliders (station holding)', 'central'):.1f}x\n"
         f"Aircraft drops: {g('Aircraft ALAMO drops per storm', 'pessimistic'):.1f}x / {g('Aircraft ALAMO drops per storm', 'central'):.1f}x\n"
         f"Ship survey: {g('Ship CTD survey per storm', 'pessimistic'):.1f}x / {g('Ship CTD survey per storm', 'central'):.1f}x\n"
         "Drifting floats: never reach 30.5%\nat 16 or 36 floats\n\n"
         "Aircraft and ship deliver one snapshot\nper storm, only if on time; the swath\nreports every day of the season.")
    fig.text(0.73, 0.8, t, fontsize=9.5, color=INK, va="top", linespacing=1.4)
    fig.text(0.08, 0.94, "C1: a node swath costs a fraction of gliders for the same gain; drifting floats never reach it",
             fontsize=14, fontweight="bold", color=INK)
    foot(fig, "MODELED economics with cited cost ranges (C1_cost_inputs.csv); performance SIMULATED (Exp 11, B2). ATLANTEON price 11,000 to 25,000 USD per node is a planning target, not a validated cost.")
    (D / "C1/figures").mkdir(exist_ok=True)
    fig.savefig(D / "C1/figures/C1_cost_frontier.png")
    plt.close(fig)


if __name__ == "__main__":
    (D / "B2/figures").mkdir(exist_ok=True)
    b2()
    c1()
    print("ok")
