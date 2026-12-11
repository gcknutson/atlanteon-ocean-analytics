"""Experiment 5 figures (from results files only)."""
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, str(Path(__file__).parent))
from exp02_figures import INK, INK2, MUTED, SERIES, SURF  # noqa: E402,F401
from exp05_propagation import R_GRID, Z_GRID, ZS  # noqa: E402

FOOT = ("Data: SWellEx-96 Event S5 (Scripps MPL, 1996), 21-element VLA; CTD station 5; NOAA WOA23. Model: Atlanteon normal-mode code "
        "(MODELED). Atlanteon Constellation Exp 5.")
ARMS = [("M1_insitu", "Measured CTD (in situ)", SERIES[0]), ("M2_climatology", "Climatology (WOA23)", SERIES[1]),
        ("M0_isovelocity", "No knowledge (1500 m/s)", "#898781")]


def title(fig, t, s):
    fig.text(0.02, 0.965, t, fontsize=15, fontweight="bold", color=INK, va="top")
    fig.text(0.02, 0.915, s, fontsize=11, color=INK2, va="top")
    fig.text(0.02, 0.015, FOOT, fontsize=8, color=MUTED)


def main(r: Path):
    out = r / "figures"
    out.mkdir(exist_ok=True)
    P = json.loads((r / "primary_result.json").read_text())
    bt = pd.read_csv(r / "bartlett_by_tone.csv").set_index("tone")
    L = pd.read_csv(r / "localisation.csv")
    det = pd.read_csv(r / "tone_detection.csv").drop_duplicates("win").set_index("win")

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(13.5, 6.2), gridspec_kw=dict(width_ratios=[1.25, 1]))
    fig.subplots_adjust(top=0.78, bottom=0.14, left=0.07, right=0.97, wspace=0.25)
    x = np.arange(len(bt))
    for k, (arm, lab, col) in enumerate(ARMS):
        a1.plot(x, bt[arm], marker="o", ms=7, lw=1.8, color=col, mec=SURF, mew=1.5, label=f"{lab}: mean {P['mean_bartlett_true'][arm]:.2f}")
    a1.set_xticks(x, [str(t) for t in bt.index])
    a1.set_xlabel("Tone frequency (Hz)")
    a1.set_ylabel("Match between measured and predicted field (Bartlett, 0 to 1)")
    a1.set_ylim(0, 1)
    a1.legend(frameon=False, loc="upper right", fontsize=9.5)
    a1.grid(axis="x", visible=False)
    a1.set_title("At the true (GPS) source position, by tone", fontsize=11, color=INK2, loc="left")
    for k, (arm, lab, col) in enumerate(ARMS):
        g = L[L.arm == arm].sort_values("win")
        t = det.loc[g.win, "t_s"].to_numpy() / 60
        a2.scatter(t, g.range_est / 1000, s=14, color=col, alpha=0.85, label=lab, zorder=3 - k)
    g = det.sort_values("t_s")
    a2.plot(g.t_s / 60, g.range_m / 1000, color=INK, lw=1.5, label="True range (GPS)", zorder=4)
    a2.set_xlabel("Minutes into Event S5")
    a2.set_ylabel("Source range (km)")
    a2.set_ylim(0, 10)
    a2.legend(frameon=False, fontsize=9, loc="upper right")
    a2.set_title("Where the model says the source is (matched-field estimate)", fontsize=11, color=INK2, loc="left")
    pr = P["primary"]
    title(fig, "Does measuring the water column improve acoustic prediction?",
          f"Pre-registered: in-situ minus climatology = {pr['diff']:+.3f} (CI {pr['ci95'][0]:+.3f} to {pr['ci95'][1]:+.3f}); "
          f"{pr['decision'].lower()}. Known cooperative source, 1996 Navy research experiment.")
    fig.savefig(out / "fig1_match_and_localisation.png", dpi=150)
    plt.close(fig)

    files = sorted(r.glob("ambiguity_M1_win*.npy"))
    if files:
        fig, axs = plt.subplots(1, len(files), figsize=(13.5, 5.2), sharey=True)
        fig.subplots_adjust(top=0.76, bottom=0.15, left=0.07, right=0.93, wspace=0.08)
        for ax, f in zip(np.atleast_1d(axs), files):
            wi = int(f.stem.split("win")[1])
            B = np.load(f)
            im = ax.pcolormesh(R_GRID / 1000, Z_GRID, 10 * np.log10(B / B.max()), vmin=-10, vmax=0, cmap="viridis", shading="nearest", rasterized=True)
            rt = det.loc[wi, "range_m"] / 1000
            ax.scatter([rt], [ZS], s=140, facecolors="none", edgecolors="white", linewidths=2, label="true source (GPS)")
            ax.set_title(f"{det.loc[wi, 't_s'] / 60:.0f} min, true range {rt:.1f} km", fontsize=10.5, color=INK2, loc="left")
            ax.set_xlabel("Range (km)")
            ax.grid(False)
        np.atleast_1d(axs)[0].invert_yaxis()
        np.atleast_1d(axs)[0].set_ylabel("Source depth (m)")
        np.atleast_1d(axs)[0].legend(frameon=False, loc="lower left", fontsize=9, labelcolor="white")
        cax = fig.add_axes([0.94, 0.15, 0.012, 0.61])
        cb = fig.colorbar(im, cax=cax)
        cb.set_label("Match (dB re peak)")
        title(fig, "Matched-field ambiguity surfaces with the measured sound-speed profile",
              "Bright = where the model's predicted field best matches the 21 hydrophones; white ring = GPS truth.")
        fig.savefig(out / "fig2_ambiguity_surfaces.png", dpi=150)
        plt.close(fig)
    print("figures written")


if __name__ == "__main__":
    main(Path(sys.argv[1]))


def fig_exploratory(r: Path):
    X = json.loads((r / "exploratory_result.json").read_text())
    bt = pd.DataFrame(X["by_tone"])
    bt.index = bt.index.astype(int)
    bt = bt.sort_index()
    fig, ax = plt.subplots(figsize=(11.5, 6.0))
    fig.subplots_adjust(top=0.78, bottom=0.14, left=0.08, right=0.97)
    x = np.arange(len(bt))
    for arm, lab, col in ARMS:
        ax.plot(x, bt[arm], marker="o", ms=7, lw=1.8, color=col, mec=SURF, mew=1.5, label=f"{lab}: mean {X['mean'][arm]:.3f}")
    ax.set_xticks(x, [str(t) for t in bt.index])
    ax.set_xlabel("Tone frequency (Hz)")
    ax.set_ylabel("Best match within GPS uncertainty (Bartlett)")
    ax.set_ylim(0, 0.8)
    ax.legend(frameon=False, fontsize=9.5, loc="upper right")
    ax.grid(axis="x", visible=False)
    d = X["insitu_minus_climatology"]
    title(fig, "EXPLORATORY: allowing for position uncertainty, the measured profile fits best",
          f"Post-hoc (Deviation D9): range +/-500 m, depth 40-70 m. In-situ minus climatology {d[0]:+.3f} (CI {d[1]:+.3f} to {d[2]:+.3f}), "
          "below the +0.05 bar.")
    fig.savefig(r / "figures/fig3_exploratory_near_gps.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__" and len(sys.argv) > 1:
    fig_exploratory(Path(sys.argv[1]))
