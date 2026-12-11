"""Journal-style figures for the data-room technical report (deliverables/report/figures/*.pdf and .png).
All values read from experiment result files; no new analysis. Palette validated with the dataviz checker (light surface)."""
import json
from pathlib import Path

import matplotlib
from matplotlib import font_manager as fm

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

R = Path(__file__).resolve().parents[1]
E = R / "deliverables/experiments"
OUT = R / "deliverables/report/figures"
OUT.mkdir(parents=True, exist_ok=True)
GY = "/usr/share/texmf/fonts/opentype/public/tex-gyre/"
for f in ("texgyreheros-regular.otf", "texgyreheros-bold.otf", "texgyreheros-italic.otf"):
    fm.fontManager.addfont(GY + f)
ATL, DRIFT, THIRD, REF = "#008F83", "#C2741A", "#4A5FA8", "#9AA5AE"
INK, MUTED, GRID = "#1B2A36", "#5B6B78", "#E3E7EA"
plt.rcParams.update({"font.family": "TeX Gyre Heros", "font.size": 8.5, "axes.titlesize": 9, "axes.labelsize": 8.5,
                     "xtick.labelsize": 8, "ytick.labelsize": 8, "legend.fontsize": 7.8, "axes.edgecolor": "#8C979F",
                     "axes.linewidth": 0.6, "xtick.color": MUTED, "ytick.color": MUTED, "axes.labelcolor": INK, "text.color": INK,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.5,
                     "xtick.major.width": 0.6, "ytick.major.width": 0.6, "legend.frameon": False, "pdf.fonttype": 42,
                     "savefig.bbox": "tight", "savefig.pad_inches": 0.03})
A1D = "A1" if (E / "A1/metrics_FINAL.flag").exists() else "A1_with_wod_additions"
W1, W2 = 3.35, 6.9  # one and two column widths (in)


def save(fig, name):
    fig.savefig(OUT / f"{name}.pdf")
    fig.savefig(OUT / f"{name}.png", dpi=220)
    plt.close(fig)


def panel(ax, s):
    ax.text(-0.02, 1.02, s, transform=ax.transAxes, fontsize=10, fontweight="bold", ha="right", va="bottom")


def fig_a2():
    p = pd.read_csv(E / "A2/per_storm.csv")
    fig, ax = plt.subplots(figsize=(W1, 2.5))
    for col, lab, c in (("h_to_ri", "Start of rapid intensification", DRIFT), ("h_to_landfall", "First landfall", THIRD)):
        x = np.sort(p[col].dropna().to_numpy())
        ax.step(np.r_[0, x], np.r_[0, np.arange(1, len(x) + 1) / len(x)], where="post", color=c, lw=1.6, label=f"{lab} (n = {len(x)})")
    ax.axvline(48, color=INK, lw=0.8, ls=(0, (3, 2)))
    ax.text(51, 0.93, "48 h", fontsize=7.8, color=INK)
    ax.set_xlim(0, 240)
    ax.set_xticks(range(0, 241, 48))
    ax.set_ylim(0, 1)
    ax.set_xlabel("Hours after the first advisory (best-track proxy)")
    ax.set_ylabel("Share of storms")
    ax.legend(loc="lower right")
    save(fig, "fig_a2_lead_time")


def fig_b1():
    m = pd.read_csv(E / "B1/metrics.csv")
    regs = [("Gulf", "Gulf of\nMexico"), ("Caribbean", "Caribbean"), ("MAB", "Mid-Atlantic\nBight"), ("SoCal", "Southern\nCalifornia")]
    v = lambda k: float(m[m.metric == k].value.iloc[0])  # noqa: E731
    fig, axs = plt.subplots(1, 2, figsize=(W2, 2.4), gridspec_kw=dict(wspace=0.32))
    x = np.arange(len(regs))
    for j, (t, lab, c) in enumerate((("float", "Argo floats", DRIFT), ("drifter", "Surface drifters", THIRD))):
        y = [v(f"median_km_day30_{t}_{r}") for r, _ in regs]
        y90 = [v(f"median_km_day90_{t}_{r}") for r, _ in regs]
        axs[0].bar(x + (j - 0.5) * 0.36, y, 0.34, color=c, label=f"{lab}, day 30", zorder=3)
        axs[0].scatter(x + (j - 0.5) * 0.36, y90, marker="_", s=120, color=INK, zorder=4, linewidths=1.4, label="Day 90" if j == 0 else None)
    axs[0].set_xticks(x, [l for _, l in regs], fontsize=7.2)
    axs[0].set_ylabel("Median distance from deployment (km)")
    axs[0].legend(loc="upper left", fontsize=7, ncol=1)
    axs[0].set_ylim(0, 1000)
    panel(axs[0], "a")
    for j, (t, lab, c) in enumerate((("float", "Argo floats", DRIFT), ("drifter", "Surface drifters", THIRD))):
        y = [100 * v(f"mean_season_share_in_box_{t}_{r}") for r, _ in regs]
        axs[1].bar(x + (j - 1) * 0.27, y, 0.25, color=c, label=lab, zorder=3)
    axs[1].bar(x + 0.27, [100] * 4, 0.25, color=ATL, label="Station keeping (design target)", zorder=3, alpha=0.35, hatch="////", edgecolor=ATL, lw=0)
    axs[1].set_xticks(x, [l for _, l in regs], fontsize=7.2)
    axs[1].set_ylim(0, 125)
    axs[1].set_ylabel("Season days inside a 6 x 8 degree box (%)")
    axs[1].legend(loc="upper left", ncol=2, fontsize=7)
    panel(axs[1], "b")
    for ax in axs:
        ax.grid(axis="x", visible=False)
    save(fig, "fig_b1_drift")


def fig_b2():
    b = json.loads((E / "B2/result.json").read_text())
    groups = [("All 17", None), ("Gulf of Mexico", "R2"), ("Cape Hatteras", "R3"), ("Caribbean", "RC")]
    arms = [("GOFS", "Navy GOFS 3.1 analysis alone", REF), ("DRIFT16", "+ 16 sensors drifting", DRIFT), ("HOLD16", "+ 16 sensors holding station", ATL)]
    fig, ax = plt.subplots(figsize=(W2 * 0.62, 2.5))
    x = np.arange(len(groups))
    for k, (a, lab, c) in enumerate(arms):
        y = [b["rmse"][a] if f is None else b["per_field"][f][a] for _, f in groups]
        ax.bar(x + (k - 1) * 0.27, y, 0.25, color=c, label=lab, zorder=3)
        for xi, yi in zip(x, y):
            ax.text(xi + (k - 1) * 0.27, yi + 0.03, f"{np.floor(yi * 100 + 0.5) / 100:.2f}", ha="center", fontsize=6.6, color=INK)
    ax.set_xticks(x, [g for g, _ in groups])
    ax.set_ylabel("RMS temperature error, 20 to 150 m (C)")
    ax.set_ylim(0, 2.85)
    ax.grid(axis="x", visible=False)
    ax.legend(loc="upper left", fontsize=7.2)
    save(fig, "fig_b2_hold_vs_drift")


def fig_x1():
    C = pd.read_csv(E / "X1/curve.csv")
    r = json.loads((E / "X1/result.json").read_text())
    fig, ax = plt.subplots(figsize=(W2, 3.0))
    ax.axvspan(0, 25, color=ATL, alpha=0.07, lw=0)
    ax.text(12.5, 118, "full value", ha="center", fontsize=7.4, color=ATL)
    for lvl in (90, 75):
        ax.axhline(lvl, color="#B8C1C7", lw=0.6, ls=(0, (2, 2)), zorder=1)
        ax.text(203, lvl, f"{lvl}%", fontsize=7, color=MUTED, va="center")
    for kind, lab, ls, mk in (("RING", "Node exactly this far from station", "-", "o"), ("DISK", "Node anywhere within this radius", "--", "s")):
        d = C[C.kind == kind].sort_values("distance_km")
        ax.plot(d.distance_km, 100 * d.gain_retained, ls=ls, marker=mk, ms=4.2, color=ATL, lw=1.6, label=lab, zorder=4,
                mfc=ATL if kind == "RING" else "white", mew=1.1)
        if kind == "RING":
            ax.errorbar(d.distance_km, 100 * d.gain_retained, yerr=[100 * (d.gain_retained - np.clip(d.ci_lo, 0, None)), 100 * (np.clip(d.ci_hi, None, 1.25) - d.gain_retained)],
                        fmt="none", ecolor=ATL, elinewidth=0.6, alpha=0.45, zorder=3)
    d = C[(C.kind == "DRIFT")].sort_values("drift_days")
    ax.plot(d.distance_km, 100 * d.gain_retained, "-D", ms=4.6, lw=1.0, color=DRIFT, label="Drifting profilers on real Argo tracks (days adrift, median distance)", zorder=5)
    for _, q in d.iterrows():
        lab = "15 May" if q.arm == "DRIFT_FULL" else f"{q.drift_days:.0f} d"
        off = {5: (5, 4), 10: (-22, -9), 20: (5, -6), 30: (-24, 5), 45: (-6, -12), 60: (0, -12), 90: (-8, 6)}.get(int(q.drift_days) if q.arm != "DRIFT_FULL" else -1, (5, -9))
        ax.annotate(lab, (q.distance_km, 100 * q.gain_retained), xytext=off, textcoords="offset points", fontsize=7, color=DRIFT, zorder=8,
                    bbox=dict(fc="white", ec="none", pad=0.4, alpha=0.9))
    bp = r["breakpoints_ring_km"]
    for k, lvl in (("R90", 90), ("R75", 75)):
        ax.plot([bp[k]], [lvl], marker="|", ms=10, color=INK, mew=1.2, zorder=6)
        ax.annotate(f"{bp[k]:.0f} km", (bp[k], lvl), xytext=(-4, -11), textcoords="offset points", fontsize=7.4, color=INK, ha="right", zorder=8,
                    bbox=dict(fc="white", ec="none", pad=0.4, alpha=0.9))
    ax.set_xlim(0, 215)
    ax.set_ylim(0, 125)
    ax.set_xlabel("Distance of each node from its station point when the storm passes (km)")
    ax.set_ylabel("Share of the station-keeping gain retained (%)")
    ax.legend(loc="lower left", fontsize=7.4)
    save(fig, "fig_x1_excursion")


def fig_c1():
    F = pd.read_csv(E / "C1/frontier_points.csv")
    F = F[F.N == 16].set_index("option")
    order = [("ATLANTEON swath", "ATLANTEON 16-node field (planning price)", ATL), ("Gliders (station holding)", "16 gliders holding station", THIRD),
             ("Aircraft ALAMO drops per storm", "Aircraft float drops, per storm*", REF), ("Ship CTD survey per storm", "Ship CTD survey, per storm*", REF),
             ("Argo-type floats (drift)", "16 drifting floats (gain not reached)", DRIFT)]
    fig, ax = plt.subplots(figsize=(W2 * 0.8, 2.4))
    for i, (o, lab, c) in enumerate(order[::-1]):
        q = F.loc[o]
        ax.plot([q.cost_low / 1e6, q.cost_high / 1e6], [i, i], color=c, lw=6, alpha=0.35, solid_capstyle="round")
        ax.scatter(q.cost_mid / 1e6, i, s=26, color=c, zorder=3, edgecolor="white", linewidths=0.8)
    ax.set_yticks(range(len(order)), [l for _, l, _ in order[::-1]])
    ax.set_xscale("log")
    ax.set_xticks([0.05, 0.1, 0.3, 1, 3], ["0.05", "0.1", "0.3", "1", "3"])
    ax.minorticks_off()
    ax.set_xlabel("Season cost for one 6 x 8 degree field (USD millions, log scale)")
    ax.grid(axis="y", visible=False)
    save(fig, "fig_c1_cost")


def fig_c2():
    S = pd.read_csv(E / "C2/per_season.csv")
    fig, ax = plt.subplots(figsize=(W1, 2.2))
    yrs = [2019, 2020, 2021, 2022, 2023]
    for i, y in enumerate(yrs):
        q = S[S.season == y]
        if len(q):
            v = 100 * q.reduction_HOLD16.iloc[0]
            ax.bar(i, v, 0.6, color=ATL, zorder=3)
            ax.text(i, v + 1.2, f"{v:.0f}%", ha="center", fontsize=7.4)
            ax.text(i, 2, f"n={int(q.entries.iloc[0])}", ha="center", fontsize=6.8, color="white")
        else:
            ax.text(i, 3, "no passage", ha="center", fontsize=7, color=MUTED)
    ax.set_xticks(range(5), [str(y) for y in yrs])
    ax.set_ylim(0, 50)
    ax.set_ylabel("Error reduction vs GOFS (%)")
    ax.grid(axis="x", visible=False)
    save(fig, "fig_c2_seasons")


if __name__ == "__main__":
    for f in (fig_a2, fig_b1, fig_b2, fig_x1, fig_c1, fig_c2):
        f()
    print("ok")


def fig_map():
    """Fig. 1: western Atlantic blind-spot map with study fields. Land outline from GLORYS12 and GOFS 3.1 model land masks."""
    d = np.load(R / "deliverables/report/landmask_glorys_gofs.npz")
    la, lo, M = d["lat"], d["lon"], d["ocean"].copy()
    LO, LA = np.meshgrid(lo, la)
    M[np.isnan(M) & (LO < -80) & (LA > 33.9)] = 0
    M[np.isnan(M)] = 1
    a = pd.read_csv(E / A1D / "track_points_coverage.csv.gz")
    fig, ax = plt.subplots(figsize=(W2, 4.3))
    ax.contourf(lo, la, M, levels=[-0.5, 0.5], colors=["#E9ECEE"], zorder=1)
    ax.contour(lo, la, M, levels=[0.5], colors=["#9AA5AE"], linewidths=0.45, zorder=2)
    ax.set_facecolor("white")
    cov = a.covered_50km_48h.astype(bool)
    ax.scatter(a.LON[~cov], a.LAT[~cov], s=2.2, color=DRIFT, alpha=0.55, lw=0, zorder=3, label="No profile within 50 km, prior 48 h")
    ax.scatter(a.LON[cov], a.LAT[cov], s=7, color=THIRD, lw=0, zorder=4, label="Profile nearby")
    ri = a.ri_onset.astype(bool)
    ax.scatter(a.LON[ri], a.LAT[ri], s=22, facecolor="none", edgecolor=INK, lw=0.7, zorder=5, label="Rapid-intensification onset")
    boxes = [("Gulf of Mexico field", (-92, -84), (23, 29)), ("Cape Hatteras field", (-76, -68), (33, 39)), ("Caribbean field", (-80, -72), (14, 20))]
    for name, (x0, x1), (y0, y1) in boxes:
        ax.add_patch(plt.Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, ec=ATL, lw=1.4, zorder=6))
        ax.text(x0 + 0.2, y1 + 0.35, name, color=ATL, fontsize=7.4, fontweight="bold", zorder=7)
    ax.set_xlim(-99, -62)
    ax.set_ylim(10, 40.5)
    ax.set_aspect(1 / np.cos(np.radians(25)))
    ax.set_xticks(range(-95, -61, 5), [f"{-v}W" for v in range(-95, -61, 5)])
    ax.set_yticks(range(10, 41, 5), [f"{v}N" for v in range(10, 41, 5)])
    ax.grid(color=GRID, lw=0.4, zorder=0)
    lg = ax.legend(loc="upper left", fontsize=7, markerscale=1.6, framealpha=0.95, frameon=True, facecolor="white", edgecolor="#D5DADE")
    lg.set_zorder(10)
    save(fig, "fig_map_blind_spot")


if __name__ == "__main__":
    fig_map()
