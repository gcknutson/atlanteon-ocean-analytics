"""ATLANTEON_Performance_Dashboard_v3.png from result files (master_metrics_v3.csv rows); no new analysis."""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

R = Path(__file__).resolve().parents[1]
E = R / "deliverables/experiments"
INK, INK2, MUTED, SURF = "#1f2328", "#4a5560", "#7a858f", "#f7f6f2"
ACC, GREY, GREY2, GOOD, CRIT = "#1f6fd1", "#c9c7bd", "#a8a69c", "#0b7a0b", "#c0392b"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#c9ced3",
                     "axes.grid": True, "grid.color": "#e6e6e0", "axes.facecolor": SURF})
A1d = "A1" if (E / "A1/metrics_FINAL.flag").exists() else "A1_with_wod_additions"


def m(exp, metric, col="value"):
    d = pd.read_csv(E / exp / "metrics.csv")
    return float(d[d.metric == metric][col].iloc[0])


def tile(fig, x, y, w, h, big, l1, l2, tag):
    ax = fig.add_axes([x, y, w, h])
    ax.set_axis_off()
    ax.add_patch(FancyBboxPatch((0, 0), 1, 1, boxstyle="round,pad=0,rounding_size=0.04", transform=ax.transAxes, fc="white", ec="#dedcd3"))
    ax.text(0.06, 0.86, l1, transform=ax.transAxes, fontsize=10.5, color=INK2, va="top", fontweight="bold")
    ax.text(0.06, 0.62, big, transform=ax.transAxes, fontsize=25, color=ACC, va="center", fontweight="bold")
    ax.text(0.06, 0.43, l2, transform=ax.transAxes, fontsize=9, color=INK2, va="top", linespacing=1.35)
    ax.text(0.06, 0.04, tag, transform=ax.transAxes, fontsize=8, color=MUTED, va="bottom")


def main():
    b2 = json.loads((E / "B2/result.json").read_text())
    c1 = pd.read_csv(E / "C1/cost_ratios.csv")
    c1 = c1[c1.horizon == "season_183d"]
    a1 = m(A1d, "blind_share_track_points_50km_48h")
    a3 = pd.read_csv(E / "A3/metrics.csv")
    fig = plt.figure(figsize=(16, 10.4), dpi=150)
    fig.patch.set_facecolor(SURF)
    fig.text(0.03, 0.965, "Why ATLANTEON: storms pass over unmeasured ocean; sensors that hold station keep their value",
             fontsize=19, fontweight="bold", color=INK, va="top")
    fig.text(0.03, 0.928, "Constellation v3, pre-registered experiments on real ocean data plus labelled simulation. Gap first, then the solution.",
             fontsize=11.5, color=INK2, va="top")
    W, H, Y = 0.178, 0.185, 0.71
    x1 = json.loads((E / "X1/result.json").read_text())
    x1c = pd.read_csv(E / "X1/curve.csv").drop_duplicates("arm").set_index("arm")
    p1 = b2["comparisons"]["PRIMARY HOLD16 vs DRIFT16"]
    g = lambda cs: c1[(c1.option == "Gliders (station holding)") & (c1.case == cs)].cost_ratio.iloc[0]  # noqa: E731
    tile(fig, 0.030, Y, W, H, f"{a1:.1%}", "A1  The blind spot", "of Atlantic tropical-cyclone track points,\n2010 to 2024, with no subsurface profile\nwithin 50 km in 48 h; 91 of 91 RI onsets", "MEASURED; final")
    tile(fig, 0.219, Y, W, H, "62.5%", "A2  Little time to insert", "of rapid intensifications began\nwithin 48 h of the first advisory; aircraft\nfloats went in about 24 h ahead in\none published case", "PUBLISHED-DERIVED (best-track proxy)")
    tile(fig, 0.408, Y, W, H, f"{p1['rel_reduction']:.1%}", "B2  Hold vs drift", f"lower error, same 16 sensors holding\nstation vs drifting on real float tracks;\n{p1['entries_better']} of 17 passages; ESTABLISHED", "SIMULATED on modeled ocean")
    tile(fig, 0.597, Y, W, H, "~25 km", "X1  How far can it stray?", f"from its station point and a node still keeps\nthe full gain; 90% at {x1['breakpoints_ring_km']['R90']:.0f} km. Drifting\nprofilers keep {100 * x1c.loc['DRIFT_10', 'gain_retained']:.0f}% after 10 days", "SIMULATED; EXPLORATORY")
    tile(fig, 0.786, Y, W, H, f"{g('pessimistic'):.1f}x to {g('central'):.1f}x", "C1  Cost for the same gain", "glider cost relative to a 16-node field\n(worst case to central); drifting\nfloats did not reach it at 16 or 36", "MODELED; node price is a planning target")

    ax = fig.add_axes([0.05, 0.31, 0.40, 0.31])
    groups = [("All 17", None), ("Gulf", "R2"), ("Cape Hatteras", "R3"), ("Caribbean", "RC")]
    arms = [("GOFS", "Navy operational analysis", GREY), ("DRIFT16", "+ 16 sensors drifting", GREY2), ("HOLD16", "+ 16 sensors holding station", ACC)]
    x = np.arange(len(groups))
    f2 = lambda v: f"{np.floor(v * 100 + 0.5 + 1e-9) / 100:.2f}"  # noqa: E731
    for k, (arm, lab, c) in enumerate(arms):
        v = [b2["rmse"][arm] if f is None else b2["per_field"][f][arm] for _, f in groups]
        ax.bar(x + (k - 1) * 0.27, v, 0.25, color=c, label=lab, zorder=2)
        for xi, yv in zip(x, v):
            ax.text(xi + (k - 1) * 0.27, yv + 0.03, f2(yv), ha="center", fontsize=8, color=INK2)
    ax.set_xticks(x, [g_ for g_, _ in groups])
    ax.set_ylabel("Temperature error, 20 to 150 m (C)", color=INK2)
    ax.grid(axis="x", visible=False)
    ax.legend(frameon=False, fontsize=9, loc="upper left", ncol=3, bbox_to_anchor=(0, 1.0))
    ax.set_ylim(0, 3.1)
    ax.set_title("B2: station keeping keeps the gain (17 storm passages, 2019 to 2023)", loc="left", fontsize=11.5, color=INK, fontweight="bold")

    ax = fig.add_axes([0.62, 0.31, 0.35, 0.31])
    F = pd.read_csv(E / "C1/frontier_points.csv")
    F = F[F.N == 16].set_index("option")
    order = [("ATLANTEON swath", "ATLANTEON 16-node field"), ("Gliders (station holding)", "16 gliders"), ("Aircraft ALAMO drops per storm", "Aircraft drops, per storm*"),
             ("Ship CTD survey per storm", "Ship survey, per storm*"), ("Argo-type floats (drift)", "16 drifting floats (9.3% only)")]
    for i, (o, lab) in enumerate(order[::-1]):
        q = F.loc[o]
        c = ACC if o.startswith("ATL") else GREY2
        ax.plot([q.cost_low / 1e6, q.cost_high / 1e6], [i, i], color=c, lw=7, alpha=0.45, solid_capstyle="round")
        ax.scatter(q.cost_mid / 1e6, i, s=70, color=c, zorder=3, edgecolor="white")
    ax.set_yticks(range(len(order)), [l for _, l in order[::-1]], fontsize=9.5)
    ax.set_xscale("log")
    ax.set_xticks([0.05, 0.1, 0.3, 1, 3], ["0.05", "0.1", "0.3", "1", "3"])
    ax.minorticks_off()
    ax.set_xlabel("Season cost, one 6 by 8 degree field (USD millions, log; dot central, bar low to high)", color=INK2, fontsize=9.5)
    ax.grid(axis="y", visible=False)
    ax.set_title("C1: cost of the same 30.5% gain", loc="left", fontsize=11.5, color=INK, fontweight="bold")
    ax.text(0.99, 0.02, "* one snapshot per storm, if on time", transform=ax.transAxes, ha="right", fontsize=8.5, color=MUTED)

    sb = fig.add_axes([0.03, 0.07, 0.945, 0.16])
    sb.set_axis_off()
    sb.set_xlim(0, 10)
    sb.set_ylim(0, 1.25)
    sb.text(0, 1.22, "Every v3 experiment, verdict set by a rule written before the analysis", fontsize=11.5, fontweight="bold", color=INK, va="top")
    items = [("A1", "Storm blind spot", "94.6% blind", "i"), ("A2", "Little time to insert", "62.5% RI < 48 h", "i"),
             ("A3", "Sparse sampling", "69% missed", "i"), ("B1", "Drift measured", "78% > 100 km", "i"),
             ("B2", "Hold vs drift", "23.4% established", "+"), ("X1", "Station tolerance", "full gain ~25 km", "i"), ("B4", "Decision skill", "no gain shown", "o"),
             ("C1", "Cost per gain", "3.7x to 10.8x", "+"), ("C2", "Two-field seasons", "31.8% lower error", "i"),
             ("B3 D1 D2", "Real truth, vessels", "next phase", "n")]
    sty = {"+": (GOOD, "✓"), "o": (GREY2, "○"), "i": (ACC, "\u2022"), "n": (MUTED, "→")}
    for k, (e, t, v, s) in enumerate(items):
        c, icon = sty[s]
        x0 = k + 0.03
        sb.add_patch(FancyBboxPatch((x0, 0.08), 0.94, 0.86, boxstyle="round,pad=0,rounding_size=0.05", fc="white", ec="#dedcd3"))
        sb.add_patch(FancyBboxPatch((x0, 0.08), 0.035, 0.86, boxstyle="square,pad=0", fc=c, ec="none"))
        sb.text(x0 + 0.09, 0.78, e, fontsize=10, fontweight="bold", color=INK, va="center")
        sb.text(x0 + 0.09, 0.52, t, fontsize=8.2, color=INK2, va="center")
        sb.text(x0 + 0.09, 0.24, f"{icon} {v}", fontsize=7.8, color=c if s != "o" else INK2, va="center", fontweight="bold")
    fig.text(0.03, 0.025, "Sources: Constellation_v3/deliverables/master_metrics_v3.csv. MEASURED: IBTrACS, Argo, IOOS gliders, World Ocean Database, GDP drifters, PIRATA. "
             "MODELED: Navy GOFS 3.1, Copernicus GLORYS12V1, cited costs.", fontsize=8, color=MUTED)
    fig.text(0.03, 0.008, "All nodes SIMULATED. Station keeping, endurance and node price are design or planning targets. No hardware, forecast, submarine or counter-UUV claim.",
             fontsize=8, color=MUTED)
    fig.savefig(R / "deliverables/ATLANTEON_Performance_Dashboard_v3.png", dpi=150, facecolor=SURF)
    print("ok")


if __name__ == "__main__":
    main()
