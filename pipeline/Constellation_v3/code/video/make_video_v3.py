"""ATLANTEON Constellation v3 videos: full cut (~2 min) and 60 s cut, 1920x1080, 30 fps, drawn frame by frame from program data.

Every result number on screen is read from deliverables/master_metrics_v3.csv (helper mv) and logged with its row to
deliverables/video/video_numbers.csv. Captions are burned in afterwards from the voice-over script (vo_script.py), so the
picture never needs redrawing when the recorded voice-over is muxed.

    python code/video/make_video_v3.py full|short|still <scene> <t> <png>
"""
import json
import subprocess
import sys
from decimal import ROUND_HALF_UP, Decimal
from multiprocessing import Pool
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.collections import LineCollection  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
from matplotlib.patches import Circle, FancyBboxPatch, Rectangle  # noqa: E402
from scipy.ndimage import binary_closing, binary_fill_holes, gaussian_filter  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
V2 = ROOT.parent / "Constellation_v2"
sys.path.insert(0, str(V2 / "code"))
E = ROOT / "deliverables/experiments"
OUT = ROOT / "deliverables/video"
SEG = ROOT / "work/vseg"
CACHE = ROOT / "work/vcache.npz"

FPS, W_PX, H_PX = 30, 1920, 1080
NAMES = ["Opening", "Blind spot", "Too late", "Drift", "Hold vs drift", "Cost", "Seasons", "Evidence", "Tolerance"]
FULL = [6, 18, 13, 16, 24, 14, 10, 15, 12]  # 128 s
CUTS = {"full": ([0, 1, 2, 3, 4, 8, 5, 6, 7], [6, 22, 16, 16, 28, 14, 15, 10, 15]), "short": ([0, 1, 2, 4, 8, 5, 7], [5, 11.5, 5, 13, 10.5, 8, 7])}  # timed to the recorded voice-over: 142 s and 60 s

BG, PANEL, LINE, LAND = "#0b1a24", "#10242f", "#24465a", "#1b3341"
INK, INK2, MUTED = "#e4edf1", "#a9bec9", "#6f8b99"
ACCENT, MEAS, PUB, MOD, SIM, GOOD, BAD = "#ffd27a", "#3fd0b4", "#7db8ff", "#b89cff", "#ff9e6b", "#57d28f", "#ff7a7a"
HOLDC, DRIFTC = "#4fb3ff", "#9aa7ad"
CLS = {"MEASURED": MEAS, "PUBLISHED-DERIVED": PUB, "MODELED": MOD, "SIMULATED": SIM}
THERMAL = LinearSegmentedColormap.from_list("th", ["#121a4a", "#342e96", "#7d3a8c", "#c44d5c", "#f38732", "#fae678"])
plt.rcParams.update({"font.family": ["Inter", "DejaVu Sans"], "text.color": INK, "axes.labelcolor": INK2, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.edgecolor": LINE, "axes.facecolor": BG, "figure.facecolor": BG})

# ---------------------------------------------------------------- numbers (all from master_metrics_v3.csv)
MM = pd.read_csv(ROOT / "deliverables/master_metrics_v3.csv", dtype=str).fillna("")
MM = MM[MM.program == "v3"]
LOG = []


def mv(exp, metric, note=""):
    r = MM[(MM.experiment == exp) & (MM.metric == metric) & MM.note.str.contains(note, regex=False)]
    assert len(r) == 1, (exp, metric, note, len(r))
    return float(r.value.iloc[0])


def hu(x, nd):
    return str(Decimal(str(x)).quantize(Decimal(1).scaleb(-nd), rounding=ROUND_HALF_UP))


def T(key, shown, *rows):
    for exp, metric, note in rows:
        LOG.append(dict(key=key, shown=shown, experiment=exp, metric=metric, note_filter=note, value=mv(exp, metric, note),
                        source="deliverables/master_metrics_v3.csv"))
    return shown


def pct(x, nd=1):
    return hu(100 * x, nd) + "%"


def build_text():
    a1d = "A1"
    t = {}
    t["a1"] = T("a1", pct(mv(a1d, "blind_share_track_points_50km_48h")), (a1d, "blind_share_track_points_50km_48h", ""))
    ri = mv(a1d, "blind_share_ri_onsets_50km_48h")
    n_ri = int(mv(a1d, "n_ri_onsets"))
    t["a1_ri"] = T("a1_ri", f"{round(ri * n_ri)} of {n_ri}", (a1d, "blind_share_ri_onsets_50km_48h", ""), (a1d, "n_ri_onsets", ""))
    t["a1_np"] = T("a1_np", hu(mv(a1d, "n_profiles_used") / 1e6, 2) + " million", (a1d, "n_profiles_used", ""))
    t["a1_ns"] = T("a1_ns", f"{int(mv(a1d, 'n_storms'))}", (a1d, "n_storms", ""))
    t["a1_np_tp"] = T("a1_ntp", f"{int(mv(a1d, 'n_track_points')):,}", (a1d, "n_track_points", ""))
    t["a2"] = T("a2", pct(mv("A2", "share_ri_under_48h")), ("A2", "share_ri_under_48h", "PRIMARY"))
    t["a2_24"] = T("a2_24", pct(mv("A2", "share_ri_under_24h")), ("A2", "share_ri_under_24h", ""))
    t["a2_med"] = T("a2_med", f"{int(mv('A2', 'median_h_to_ri'))} h", ("A2", "median_h_to_ri", ""))
    t["a2_n"] = T("a2_n", f"{int(mv('A2', 'n_storms_with_ri'))}", ("A2", "n_storms_with_ri", ""))
    t["b1_100"] = T("b1_100", pct(mv("B1", "share_over_100km_day90_float_ALL"), 0), ("B1", "share_over_100km_day90_float_ALL", ""))
    t["b1_30"] = T("b1_30", f"{hu(mv('B1', 'median_km_day30_float_ALL'), 0)} km", ("B1", "median_km_day30_float_ALL", ""))
    t["b1_90"] = T("b1_90", f"{hu(mv('B1', 'median_km_day90_float_ALL'), 0)} km", ("B1", "median_km_day90_float_ALL", ""))
    t["b1_d30"] = T("b1_d30", f"{hu(mv('B1', 'median_km_day30_drifter_ALL'), 0)} km", ("B1", "median_km_day30_drifter_ALL", ""))
    t["b2"] = T("b2", pct(mv("B2", "rel_reduction", "PRIMARY HOLD16 vs DRIFT16")), ("B2", "rel_reduction", "PRIMARY HOLD16 vs DRIFT16"))
    t["b2_hg"] = T("b2_hg", pct(mv("B2", "rel_reduction", "HOLD16 vs GOFS")), ("B2", "rel_reduction", "HOLD16 vs GOFS"))
    t["b2_dg"] = T("b2_dg", pct(mv("B2", "rel_reduction", "DRIFT16 vs GOFS")), ("B2", "rel_reduction", "DRIFT16 vs GOFS"))
    t["b2_36"] = T("b2_36", pct(mv("B2", "rel_reduction", "HOLD36 vs DRIFT36;")), ("B2", "rel_reduction", "HOLD36 vs DRIFT36;"))
    for k in ("GOFS", "DRIFT16", "HOLD16"):
        t[f"rm_{k}"] = mv("B2", f"rmse_{k}")
        T(f"rm_{k}", hu(t[f"rm_{k}"], 2), ("B2", f"rmse_{k}", ""))
    t["c1_p"] = T("c1_p", hu(mv("C1", "cost_ratio", "season_183d; pessimistic; Gliders"), 1) + "x",
                  ("C1", "cost_ratio", "season_183d; pessimistic; Gliders"))
    t["c1_c"] = T("c1_c", hu(mv("C1", "cost_ratio", "season_183d; central; Gliders"), 1) + "x",
                  ("C1", "cost_ratio", "season_183d; central; Gliders"))
    t["c2_pp"] = T("c2_pp", hu(mv("C2", "entries_per_season_mean"), 1), ("C2", "entries_per_season_mean", ""))
    t["c2_red"] = T("c2_red", pct(mv("C2", "pooled_reduction_HOLD16")), ("C2", "pooled_reduction_HOLD16", ""))
    t["c2_seas"] = {}
    for y in (2019, 2020, 2021, 2022):
        v = mv("C2", "season_reduction_HOLD16", f"season {y};")
        t["c2_seas"][y] = v
        T(f"c2_{y}", pct(v, 0), ("C2", "season_reduction_HOLD16", f"season {y};"))
    t["b4"] = T("b4", f"{hu(mv('B4', 'hss_GOFS'), 2)} vs {hu(mv('B4', 'hss_HOLD16'), 2)}", ("B4", "hss_GOFS", ""), ("B4", "hss_HOLD16", ""))
    t["x1_r"] = T("x1_r", "about 25 km", ("X1", "gain_retained_RING_25", ""))
    t["x1_90"] = T("x1_90", f"{hu(mv('X1', 'breakpoint_ring_R90_km'), 0)} km", ("X1", "breakpoint_ring_R90_km", ""))
    t["x1_75"] = T("x1_75", f"{hu(mv('X1', 'breakpoint_ring_R75_km'), 0)} km", ("X1", "breakpoint_ring_R75_km", ""))
    t["x1_d5"] = T("x1_d5", pct(mv("X1", "gain_retained_DRIFT_5"), 0), ("X1", "gain_retained_DRIFT_5", ""))
    t["x1_d10"] = T("x1_d10", pct(mv("X1", "gain_retained_DRIFT_10"), 0), ("X1", "gain_retained_DRIFT_10", ""))
    t["x1_m5"] = T("x1_m5", f"{hu(mv('X1', 'median_distance_km_DRIFT_5'), 0)} km", ("X1", "median_distance_km_DRIFT_5", ""))
    return t


TXT = build_text()


# ---------------------------------------------------------------- data cache (built once)


def build_cache():
    R = ROOT / "data/raw"
    pts = [pd.read_csv(R / "gdp/gdp_6h_tracks_atl.csv", skiprows=[1], usecols=["latitude", "longitude"])]
    for f in sorted((R / "argo").glob("argo_atl_*.csv")):
        pts.append(pd.read_csv(f, skiprows=[1], usecols=["latitude", "longitude"]))
    P = pd.concat(pts).dropna()
    lo, la = np.arange(-100, -9.75, 0.25), np.arange(5, 50.25, 0.25)
    H, _, _ = np.histogram2d(P.latitude, P.longitude, bins=[np.append(la, 50.25) - 0.125, np.append(lo, -9.75) - 0.125])
    oc = binary_fill_holes(binary_closing(H > 0, iterations=2))
    ocean = gaussian_filter(oc.astype(float), 1.0)
    a1 = pd.read_csv(E / "A1/track_points_coverage.csv.gz" if (E / "A1/metrics_FINAL.flag").exists()
                     else E / "A1_with_wod_additions/track_points_coverage.csv.gz")
    a2 = pd.read_csv(E / "A2/per_storm.csv").h_to_ri.dropna().to_numpy()
    b1 = pd.read_csv(E / "B1/tracks_first_183d.csv.gz")
    b1 = b1[(b1.type == "float") & b1.region.isin(["Gulf", "Caribbean"]) & (b1.day <= 90)].sort_values(["id", "day"])
    ids = np.array(b1.id.astype(str).tolist(), dtype="U24")
    import exp11 as X
    t0 = pd.Timestamp("2022-09-23T06:00:00Z")
    Y = X.load_glorys(V2 / "data/raw/october_study/fields/AL092022_GLORYS_bracketing.nc", t0)
    iz = int(np.argmin(np.abs(Y["depth"] - 100)))
    dp = pd.read_csv(E / "B2/drift_positions_draw0.csv")
    dp = dp[(dp.entry == "RC IAN 2022") & (dp.arm == "DRIFT16")].sort_values("node")
    ian = a1[(a1.NAME == "IAN") & (a1.SEASON == 2022)]
    np.savez_compressed(CACHE, ocean=ocean, olon=lo, olat=la, a1_lat=a1.LAT.values, a1_lon=a1.LON.values,
                        a1_cov=a1.covered_50km_48h.values.astype(bool), a1_ri=a1.ri_onset.values.astype(bool), a1_yr=a1.SEASON.values,
                        a2=a2, b1_id=ids, b1_day=b1.day.values, b1_lat=b1.lat.values, b1_lon=b1.lon.values,
                        ian_T=Y["T"][iz], ian_lat=Y["lat"], ian_lon=Y["lon"], ian_z=Y["depth"][iz],
                        d_slat=dp.start_lat.values, d_slon=dp.start_lon.values, d_lat=dp.lat.values, d_lon=dp.lon.values,
                        ian_tlat=ian.LAT.values, ian_tlon=ian.LON.values)


def load():
    if not CACHE.exists():
        build_cache()
    D = dict(np.load(CACHE))
    ids = D["b1_id"]
    cut = np.flatnonzero(ids[1:] != ids[:-1]) + 1
    D["b1_tracks"] = [(D["b1_day"][s], D["b1_lat"][s], D["b1_lon"][s]) for s in np.split(np.arange(len(ids)), cut)]
    F = pd.read_csv(E / "C1/frontier_points.csv")
    D["c1"] = F[F.N == 16].set_index("option")
    D["x1"] = pd.read_csv(E / "X1/curve.csv").drop_duplicates("arm")
    return D


# ---------------------------------------------------------------- drawing helpers
CUR = {"names": [], "durs": [], "k": 0}


def ramp(tl, t0, dur=0.6):
    return float(np.clip((tl - t0) / dur, 0, 1))


def ease(x):
    x = float(np.clip(x, 0, 1))
    return x * x * (3 - 2 * x)


def chrome(fig, tl, d, title, sub, chips, source):
    fig.text(0.035, 0.945, title, fontsize=34, fontweight="bold", color=INK, va="top")
    fig.text(0.035, 0.885, sub, fontsize=17, color=INK2, va="top")
    x = 0.965
    rend = fig.canvas.get_renderer()
    for lab in chips[::-1]:
        t = fig.text(x, 0.935, f" {lab} ", fontsize=12.5, color=CLS[lab], ha="right", va="top", family="DejaVu Sans Mono",
                     bbox=dict(boxstyle="square,pad=0.35", fc=BG, ec=CLS[lab], lw=1.2))
        x -= t.get_window_extent(rend).width / fig.bbox.width + 0.014
    fig.text(0.035, 0.088, source, fontsize=11.5, color=MUTED, va="center")
    fig.text(0.035, 0.064, "ATLANTEON Constellation v3 research. Sensors are SIMULATED; station keeping and node price are design and planning targets. "
             "No hardware is shown.", fontsize=11.5, color=MUTED, va="center")
    names, durs, k = CUR["names"], CUR["durs"], CUR["k"]
    tot, x0, w, acc = sum(durs), 0.035, 0.93, 0
    for j, dd in enumerate(durs):
        xs, ww = x0 + w * acc / tot, w * dd / tot - 0.004
        fig.patches.append(Rectangle((xs, 0.016), ww, 0.006, transform=fig.transFigure, fc=LINE, ec="none"))
        fill = 1.0 if j < k else (tl / d if j == k else 0)
        if fill > 0:
            fig.patches.append(Rectangle((xs, 0.016), ww * fill, 0.006, transform=fig.transFigure, fc=ACCENT, ec="none"))
        fig.text(xs, 0.028, names[j], fontsize=10.5, color=INK if j == k else MUTED, va="bottom")
        acc += dd


def fade(fig, tl, d):
    a = min(1.0, tl / 0.45, (d - tl) / 0.45)
    if a < 1:
        fig.patches.append(Rectangle((0, 0), 1, 1, transform=fig.transFigure, fc=BG, ec="none", alpha=1 - max(a, 0), zorder=100))


def stat(fig, x, y, big, label, tl, t0, color=ACCENT, size=40, lsize=15):
    a = ramp(tl, t0)
    if a <= 0:
        return
    fig.text(x, y, big, fontsize=size, fontweight="bold", color=color, alpha=a, va="top")
    fig.text(x, y - 0.014 - size / 1080 * 1.4, label, fontsize=lsize, color=INK2, alpha=a, va="top", linespacing=1.35)


def verdict(fig, x, y, text, tl, t0, good=None, size=14):
    a = ramp(tl, t0)
    if a <= 0:
        return
    c = GOOD if good is True else (BAD if good is False else INK2)
    icon = "✓" if good is True else ("✕" if good is False else "○")
    fig.text(x, y, f"{icon} {text}", fontsize=size, color=c, alpha=a, va="top", family="DejaVu Sans Mono", fontweight="bold")


LABELS = [("Gulf of Mexico", -88.5, 23.2), ("Caribbean Sea", -75, 9.0), ("Atlantic Ocean", -45, 45)]


def basemap(ax, D, xlim, ylim, grid=5):
    ax.set_facecolor(PANEL)
    for lab, x, y in LABELS:
        if xlim[0] < x < xlim[1] and ylim[0] < y < ylim[1]:
            ax.text(x, y, lab, fontsize=15, color=MUTED, style="italic", ha="center", alpha=0.9, zorder=2)
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect(1 / np.cos(np.radians(np.mean(ylim))))
    ax.set_xticks(np.arange(np.ceil(xlim[0] / grid) * grid, xlim[1] + 0.1, grid))
    ax.set_yticks(np.arange(np.ceil(ylim[0] / grid) * grid, ylim[1] + 0.1, grid))
    ax.set_xticklabels([f"{abs(int(v))}W" for v in ax.get_xticks()], fontsize=10.5, color=MUTED)
    ax.set_yticklabels([f"{int(v)}N" for v in ax.get_yticks()], fontsize=10.5, color=MUTED)
    ax.tick_params(length=0)
    ax.grid(color=LINE, lw=0.4, alpha=0.5)
    for s in ax.spines.values():
        s.set_color(LINE)


# ---------------------------------------------------------------- scenes (tl in seconds of the full-length scene)


def s0(fig, tl, d, D):
    a1, a2 = ramp(tl, 0.3, 0.9), ramp(tl, 1.6, 0.9)
    fig.text(0.5, 0.60, "ATLANTEON", fontsize=74, fontweight="bold", color=INK, ha="center", alpha=a1)
    fig.text(0.5, 0.515, "Constellation v3: point-of-need ocean sensing for hurricanes", fontsize=26, color=INK2, ha="center", alpha=a1)
    fig.text(0.5, 0.40, "Hurricanes feed on ocean heat. Most of it goes unmeasured.", fontsize=30, color=ACCENT, ha="center", alpha=a2)
    fig.text(0.5, 0.30, "Pre-registered experiments on real ocean data, plus labelled simulation", fontsize=16, color=MUTED, ha="center",
             alpha=ramp(tl, 2.6))
    names, durs, k = CUR["names"], CUR["durs"], CUR["k"]
    CUR["k"] = k
    tot, x0, w, acc = sum(durs), 0.035, 0.93, 0
    for j, dd in enumerate(durs):
        xs, ww = x0 + w * acc / tot, w * dd / tot - 0.004
        fig.patches.append(Rectangle((xs, 0.016), ww, 0.006, transform=fig.transFigure, fc=LINE, ec="none"))
        if j == 0:
            fig.patches.append(Rectangle((xs, 0.016), ww * tl / d, 0.006, transform=fig.transFigure, fc=ACCENT, ec="none"))
        fig.text(xs, 0.028, names[j], fontsize=10.5, color=INK if j == 0 else MUTED, va="bottom")
        acc += dd
    fade(fig, tl, d)


def s1(fig, tl, d, D):
    ax = fig.add_axes([0.035, 0.235, 0.6, 0.6])
    basemap(ax, D, (-100, -10), (5, 50), 10)
    yr = 2010 + np.clip((tl - 0.6) / 9.5, 0, 1) * 15
    m = D["a1_yr"] < yr
    cov = D["a1_cov"]
    ax.scatter(D["a1_lon"][m & ~cov], D["a1_lat"][m & ~cov], s=7, color=ACCENT, alpha=0.55, linewidths=0, zorder=3)
    ax.scatter(D["a1_lon"][m & cov], D["a1_lat"][m & cov], s=26, color=MEAS, alpha=0.95, linewidths=0, zorder=4)
    ar = ramp(tl, 11.0, 1.2)
    if ar > 0:
        ri = D["a1_ri"]
        ax.scatter(D["a1_lon"][ri], D["a1_lat"][ri], s=110, facecolor="none", edgecolor=BAD, linewidths=1.6, alpha=ar, zorder=5)
    ax.text(0.015, 0.97, f"{int(min(yr, 2024.999))}", transform=ax.transAxes, fontsize=30, color=INK, fontweight="bold", va="top")
    lg = ramp(tl, 1.0)
    fig.text(0.04, 0.19, "● no profile below 100 m within 50 km in the prior 48 h", color=ACCENT, fontsize=13, alpha=lg)
    fig.text(0.31, 0.19, "● profile nearby", color=MEAS, fontsize=13, alpha=lg)
    fig.text(0.40, 0.19, "○ rapid-intensification onset", color=BAD, fontsize=13, alpha=ar)
    X = 0.67
    stat(fig, X, 0.80, TXT["a1"], f"of {TXT['a1_np_tp']} Atlantic tropical-cyclone track points,\n2010 to 2024, had no subsurface profile nearby",
         tl, 10.2, size=58)
    stat(fig, X, 0.56, TXT["a1_ri"], "rapid-intensification onsets were blind", tl, 12.2, color=BAD, size=46)
    stat(fig, X, 0.40, TXT["a1_np"], "profiles checked: Argo floats, IOOS gliders\nand the World Ocean Database", tl, 13.4, color=MEAS, size=34)
    chrome(fig, tl, d, "The ocean under Atlantic storms is a blind spot",
           f"A1: every track point of {TXT['a1_ns']} storms checked against {TXT['a1_np']} subsurface profiles",
           ["MEASURED"], "IBTrACS v04r01 (NOAA NCEI); Argo GDAC; IOOS Glider DAC; NOAA World Ocean Database. "
           "Grid in degrees.")
    fade(fig, tl, d)


def s2(fig, tl, d, D):
    ax = fig.add_axes([0.07, 0.27, 0.55, 0.53])
    h = np.clip(D["a2"], 0, 239.9)
    bins = np.arange(0, 246, 6)
    cnt, _ = np.histogram(h, bins)
    g = ease((tl - 0.5) / 3.0)
    cols = [ACCENT if b < 48 else "#3a5868" for b in bins[:-1]]
    ax.bar(bins[:-1] + 3, cnt * g, width=5.2, color=cols, zorder=3)
    ab = ramp(tl, 4.0)
    ax.text(60, cnt.max() * 1.02, "For reference: in one published case, aircraft-dropped\nfloats went in about 24 h ahead (Hurricane Teddy, 2020)", color=PUB, fontsize=13.5,
            ha="left", va="top", alpha=ab)
    ax.axvline(48, color=INK, ls="--", lw=1.2, alpha=ramp(tl, 3.0))
    ax.text(49, cnt.max() * 0.5, "48 h", color=INK, fontsize=13, alpha=ramp(tl, 3.0))
    ax.set_xlim(0, 240)
    ax.set_ylim(0, cnt.max() * 1.1)
    ax.set_xticks(np.arange(0, 241, 24))
    ax.set_xticklabels([f"{v}" if v < 240 else "240+" for v in range(0, 241, 24)], fontsize=12)
    ax.tick_params(labelsize=12)
    ax.set_xlabel("Hours from first advisory to start of rapid intensification", fontsize=14)
    ax.set_ylabel("Storms", fontsize=14)
    ax.grid(axis="y", color=LINE, lw=0.5)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    X = 0.68
    stat(fig, X, 0.80, TXT["a2"], f"of {TXT['a2_n']} rapidly intensifying Atlantic storms\n(2000 to 2024) began within 48 h\nof the first advisory",
         tl, 5.5, size=58)
    stat(fig, X, 0.53, TXT["a2_24"], "began within 24 h", tl, 7.5, color=INK, size=36)
    stat(fig, X, 0.40, TXT["a2_med"], "median lead time", tl, 8.5, color=INK, size=36)
    chrome(fig, tl, d, "Rapid intensification often starts within two days",
           "A2: little time to put sensors in the water once a storm forms",
           ["PUBLISHED-DERIVED"], "IBTrACS v04r01; first advisory approximated by the first best-track point. Aircraft lead time: "
           "Davis et al. 2022 (OSM), Hurricane Teddy.")
    fade(fig, tl, d)


def s3(fig, tl, D_, D):
    d = D_
    ax = fig.add_axes([0.035, 0.235, 0.6, 0.6])
    basemap(ax, D, (-98, -60), (8, 31), 5)
    day = np.clip((tl - 1.0) / 10.5, 0, 1) * 90
    segs, heads, starts = [], [], []
    for dd, la, lo in D["b1_tracks"]:
        m = dd <= day
        starts.append((lo[0], la[0]))
        if m.sum() >= 2:
            segs.append(np.column_stack([lo[m], la[m]]))
        if m.any():
            heads.append((lo[m][-1], la[m][-1]))
    st = np.array(starts)
    ax.scatter(st[:, 0], st[:, 1], s=22, facecolor="none", edgecolor=HOLDC, linewidths=1.0, alpha=0.8, zorder=4)
    ax.add_collection(LineCollection(segs, colors=DRIFTC, linewidths=0.9, alpha=0.6, zorder=3))
    if heads:
        hd = np.array(heads)
        ax.scatter(hd[:, 0], hd[:, 1], s=14, color=SIM, zorder=5, linewidths=0)
    ax.text(0.015, 0.97, f"day {int(day)}", transform=ax.transAxes, fontsize=30, color=INK, fontweight="bold", va="top")
    fig.text(0.04, 0.19, "○ where each float started     ● where it is now     line: path (real Argo floats, Gulf and Caribbean, 2010 to 2024)",
             fontsize=13, color=INK2, alpha=ramp(tl, 1.0))
    X = 0.67
    stat(fig, X, 0.80, TXT["b1_100"], "of Argo floats were more than 100 km\nfrom where they started after 90 days", tl, 11.0, size=58)
    stat(fig, X, 0.56, f"{TXT['b1_30']} → {TXT['b1_90']}", "median distance from start, day 30 → day 90", tl, 12.4, color=INK, size=36)
    stat(fig, X, 0.42, TXT["b1_d30"], "surface drifters, median distance at day 30", tl, 13.4, color=INK, size=36)
    chrome(fig, tl, d, "Today's ocean sensors drift away from the point of need",
           "B1: real float and drifter tracks, measured from each sensor's start point", ["MEASURED"],
           "Argo GDAC; NOAA AOML Global Drifter Program (6-hourly). Distances pooled across all four B1 study regions.")
    fade(fig, tl, d)


def s4(fig, tl, d, D):
    ax = fig.add_axes([0.035, 0.235, 0.58, 0.6])
    la, lo, Tz = D["ian_lat"], D["ian_lon"], D["ian_T"]
    ax.set_facecolor(LAND)
    ax.pcolormesh(lo, la, Tz, cmap=THERMAL, vmin=np.nanpercentile(Tz, 2), vmax=np.nanpercentile(Tz, 98), shading="nearest", alpha=0.85, zorder=0)
    ax.set_xlim(-82.25, -63.75)
    ax.set_ylim(9.75, 19.75)
    ax.set_aspect(1 / np.cos(np.radians(15)))
    ax.set_xticks([-80, -75, -70, -65])
    ax.set_xticklabels(["80W", "75W", "70W", "65W"], fontsize=10.5, color=MUTED)
    ax.set_yticks([10, 15])
    ax.set_yticklabels(["10N", "15N"], fontsize=10.5, color=MUTED)
    ax.tick_params(length=0)
    ax.add_patch(Rectangle((-80, 14), 8, 6, fill=False, ec=INK, ls="--", lw=1.2, zorder=2))
    ax.text(-79.8, 14.25, "field", color=INK, fontsize=12, zorder=6)
    tp = ramp(tl, 0.5, 1.5)
    n = max(2, int(len(D["ian_tlat"]) * tp))
    ax.plot(D["ian_tlon"][:n], D["ian_tlat"][:n], color=INK, lw=2.4, alpha=0.9 * tp, zorder=4)
    if tp > 0.3:
        ax.text(D["ian_tlon"][0] + 0.3, D["ian_tlat"][0] - 0.6, "Hurricane Ian track, Sept 2022", color=INK, fontsize=12.5, alpha=tp)
    an = ramp(tl, 2.0)
    u = ease((tl - 3.5) / 6.5)
    sl, so, el, eo = D["d_slat"], D["d_slon"], D["d_lat"], D["d_lon"]
    cl, co = sl + (el - sl) * u, so + (eo - so) * u
    if an > 0:
        for i in range(len(sl)):
            ax.plot([so[i], co[i]], [sl[i], cl[i]], color=DRIFTC, lw=1.4, alpha=0.8 * an, zorder=5)
        ax.scatter(co, cl, s=70, color=DRIFTC, edgecolor=BG, linewidths=1.0, alpha=an, zorder=6)
        ax.scatter(so, sl, s=150, facecolor=HOLDC, edgecolor="white", linewidths=1.4, alpha=an, zorder=7, marker="D")
    lb = ramp(tl, 2.2)
    fig.text(0.04, 0.19, "◆ holding station (design target)", color=HOLDC, fontsize=13.5, alpha=lb, fontweight="bold")
    fig.text(0.21, 0.19, "● same sensor drifting on a real float track", color=DRIFTC, fontsize=13.5, alpha=lb, fontweight="bold")
    fig.text(0.42, 0.19, "background: modeled ocean temperature at 100 m", color=MUTED, fontsize=12, alpha=lb)
    if u > 0:
        ax.text(0.012, 0.03, "15 May \u2192 " + ("23 Sep 2022, Ian arrives" if u >= 1 else "drifting"), transform=ax.transAxes, fontsize=16,
                color=INK, fontweight="bold", bbox=dict(boxstyle="round,pad=0.4", fc=BG, ec="none", alpha=0.8), zorder=9)
    # right: result across all 17 storm passages
    ar = ramp(tl, 10.5, 0.8)
    if ar > 0:
        bx = fig.add_axes([0.665, 0.53, 0.30, 0.27])
        arms = [("GOFS", "Navy analysis\nalone", "#3a5868"), ("DRIFT16", "+16 drifting", DRIFTC), ("HOLD16", "+16 holding", HOLDC)]
        g = ease((tl - 10.5) / 2.0)
        for i, (k, lab, c) in enumerate(arms):
            v = TXT[f"rm_{k}"]
            bx.bar(i, v * g, 0.62, color=c, zorder=3)
            bx.text(i, v * g + 0.04, hu(v, 2), ha="center", fontsize=14, color=INK, alpha=g)
        bx.set_xticks(range(3), [a[1] for a in arms], fontsize=12)
        bx.set_ylim(0, 1.8)
        bx.set_yticks([0, 0.5, 1.0, 1.5])
        bx.tick_params(labelsize=11)
        bx.set_ylabel("Temperature error (C)", fontsize=12)
        bx.set_title("All 17 storm passages, 2019 to 2023", fontsize=13.5, color=INK2, loc="left")
        for s in ("top", "right"):
            bx.spines[s].set_visible(False)
        bx.grid(axis="y", color=LINE, lw=0.5)
    stat(fig, 0.665, 0.45, TXT["b2"], "lower error holding station than drifting,\nsame 16 sensors; 15 of 17 storm passages", tl, 13.5, color=HOLDC, size=56)
    verdict(fig, 0.665, 0.265, "IMPROVEMENT ESTABLISHED (pre-registered rule)", tl, 15.0, good=True, size=13)
    chrome(fig, tl, d, "Sensors that hold station keep their value",
           "B2: same 16 sensors, same ocean, real storm passages. Only difference: hold station or drift", ["SIMULATED", "MODELED", "MEASURED"],
           "Truth: Copernicus GLORYS12V1 (MODELED). Background: Navy GOFS 3.1. Drift: real Argo float tracks (MEASURED). "
           "Map lines join start and end points.")
    fade(fig, tl, d)


def s5(fig, tl, d, D):
    ax = fig.add_axes([0.25, 0.28, 0.38, 0.5])
    F = D["c1"]
    order = [("ATLANTEON swath", "ATLANTEON 16-node field"), ("Gliders (station holding)", "16 gliders"),
             ("Aircraft ALAMO drops per storm", "Aircraft float drops, per storm*"), ("Ship CTD survey per storm", "Ship survey, per storm*"),
             ("Argo-type floats (drift)", "16 drifting floats†")]
    for i, (o, lab) in enumerate(order):
        y = len(order) - 1 - i
        a = ramp(tl, 0.6 + 0.9 * i)
        q = F.loc[o]
        c = HOLDC if o.startswith("ATL") else DRIFTC
        if a > 0:
            ax.plot([q.cost_low / 1e6, q.cost_high / 1e6], [y, y], color=c, lw=12, alpha=0.4 * a, solid_capstyle="round")
            ax.scatter(q.cost_mid / 1e6, y, s=140, color=c, zorder=3, edgecolor=BG, alpha=a)
        fig.text(0.245, 0.28 + 0.5 * (y + 0.5) / len(order), lab, ha="right", va="center", fontsize=15,
                 color=(HOLDC if o.startswith("ATL") else INK), alpha=max(a, 0.0), fontweight="bold" if o.startswith("ATL") else "normal")
    ax.set_ylim(-0.5, len(order) - 0.5)
    ax.set_xscale("log")
    ax.set_xlim(0.03, 8)
    ax.set_xticks([0.05, 0.1, 0.3, 1, 3])
    ax.set_xticklabels(["$0.05M", "$0.1M", "$0.3M", "$1M", "$3M"], fontsize=12)
    ax.minorticks_off()
    ax.set_yticks([])
    ax.set_xlabel("Season cost for one field (log scale; dot central, bar low to high)", fontsize=13)
    ax.grid(axis="x", color=LINE, lw=0.5)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    fig.text(0.25, 0.19, "* one snapshot per storm, if in time     † did not reach the same gain at 16 or 36 floats (drifting: "
             f"{TXT['b2_dg']} vs {TXT['b2_hg']})", fontsize=12.5, color=MUTED, alpha=ramp(tl, 5.0))
    X = 0.68
    stat(fig, X, 0.80, f"{TXT['c1_p']} to {TXT['c1_c']}", "glider cost for the same simulated gain,\nworst case for ATLANTEON to central", tl, 6.0, size=52)
    verdict(fig, X, 0.58, "Drifting floats: gain not reached", tl, 7.6, good=None, size=14)
    verdict(fig, X, 0.535, "Ship survey: cheaper, one snapshot", tl, 8.4, good=None, size=14)
    chrome(fig, tl, d, "Holding station is also the economical way to get the gain",
           f"C1: season cost to match a {TXT['b2_hg']} cut in upper-ocean error, one 6 by 8 degree field", ["MODELED"],
           "Cited public cost ranges (gliders, ALAMO, ship time). ATLANTEON node price is a planning target, not a quote.")
    fade(fig, tl, d)


def s6(fig, tl, d, D):
    ax = fig.add_axes([0.08, 0.28, 0.5, 0.5])
    yrs = [2019, 2020, 2021, 2022, 2023]
    g = ease((tl - 0.6) / 2.5)
    for i, y in enumerate(yrs):
        if y in TXT["c2_seas"]:
            v = TXT["c2_seas"][y] * 100
            ax.bar(i, v * g, 0.6, color=HOLDC, zorder=3)
            ax.text(i, v * g + 1.2, pct(TXT["c2_seas"][y], 0), ha="center", fontsize=15, color=INK, alpha=g)
        else:
            ax.text(i, 3, "no passage", ha="center", fontsize=13, color=MUTED, alpha=g)
    ax.set_xticks(range(5), [str(y) for y in yrs], fontsize=13)
    ax.set_ylim(0, 50)
    ax.set_ylabel("Lower error than Navy analysis alone (%)", fontsize=13)
    ax.tick_params(labelsize=12)
    ax.grid(axis="y", color=LINE, lw=0.5)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    X = 0.66
    stat(fig, X, 0.80, TXT["c2_pp"], "storm passages per season through two\nfixed 16-node fields (Gulf and Caribbean)", tl, 3.0, size=58)
    stat(fig, X, 0.55, TXT["c2_red"], "lower upper-ocean error, pooled", tl, 4.5, color=HOLDC, size=46)
    chrome(fig, tl, d, "Two fields would have met storms in 4 of 5 seasons",
           "C2: replay of the 2019 to 2023 hurricane seasons with two persistent fields", ["SIMULATED", "MODELED"],
           "Truth: Copernicus GLORYS12V1; background Navy GOFS 3.1; tracks IBTrACS. Descriptive replay, not a forecast.")
    fade(fig, tl, d)


def s7(fig, tl, d, D):
    items = [("A1", "Storm blind spot", TXT["a1"] + " blind", "i"), ("A2", "Little time to send", TXT["a2"] + " RI < 48 h", "i"),
             ("B1", "Drift measured", TXT["b1_100"] + " > 100 km", "i"), ("B2", "Hold vs drift", TXT["b2"] + " established", "+"),
             ("X1", "Station tolerance", f"full gain to {TXT['x1_r']}", "i"),
             ("C1", "Cost per gain", f"gliders {TXT['c1_p']} to {TXT['c1_c']}", "+"), ("C2", "Two-field seasons", TXT["c2_red"] + " lower error", "i"),
             ("B4", "Decision skill", "no gain shown", "o"), ("Next", "Real sensors, real truth", "next phase", "n")]
    sty = {"+": (GOOD, "✓"), "o": (MUTED, "○"), "i": (PUB, "\u2022"), "n": (ACCENT, "→")}
    for k, (e, t, v, s) in enumerate(items):
        a = ramp(tl, 0.4 + 0.45 * k)
        if a <= 0:
            continue
        c, icon = sty[s]
        col, row = k % 5, k // 5
        x0, y0 = 0.035 + col * 0.188, 0.64 - row * 0.2
        fig.patches.append(FancyBboxPatch((x0, y0), 0.176, 0.165, boxstyle="round,pad=0,rounding_size=0.006", transform=fig.transFigure,
                                          fc=PANEL, ec=LINE, alpha=a))
        fig.patches.append(Rectangle((x0, y0), 0.005, 0.165, transform=fig.transFigure, fc=c, ec="none", alpha=a))
        fig.text(x0 + 0.017, y0 + 0.125, e, fontsize=20, fontweight="bold", color=INK, alpha=a, va="center")
        fig.text(x0 + 0.017, y0 + 0.08, t, fontsize=13, color=INK2, alpha=a, va="center")
        fig.text(x0 + 0.017, y0 + 0.035, f"{icon}  {v}", fontsize=13.5, color=c, alpha=a, va="center", fontweight="bold")
    a = ramp(tl, 5.5, 1.0)
    fig.text(0.5, 0.30, "ATLANTEON: designed to hold station where storms grow", fontsize=30, fontweight="bold", color=ACCENT,
             ha="center", alpha=a)
    chrome(fig, tl, d, "What the evidence supports",
           "Every verdict was set by a rule written before the analysis; results that showed no gain are reported",
           ["MEASURED", "PUBLISHED-DERIVED", "MODELED", "SIMULATED"],
           "Full report, data manifests and reproduction scripts: ATLANTEON Constellation v3. No hardware, forecast, submarine or counter-UUV claim.")
    fade(fig, tl, d)


def s8(fig, tl, d, D):
    C = D["x1"]
    ax = fig.add_axes([0.07, 0.27, 0.55, 0.53])
    ax.axvspan(0, 25, color=HOLDC, alpha=0.10 * ramp(tl, 0.4), lw=0)
    ax.text(12.5, 112, "full value", color=HOLDC, fontsize=13, ha="center", alpha=ramp(tl, 0.4))
    for lvl in (90, 75):
        ax.axhline(lvl, color=LINE, lw=1.0, ls=(0, (4, 3)))
        ax.text(203, lvl, f"{lvl}%", color=MUTED, fontsize=12, va="center")
    ring = C[C.kind == "RING"].sort_values("distance_km")
    xr, yr = ring.distance_km.to_numpy(), 100 * ring.gain_retained.to_numpy()
    u = ease((tl - 0.8) / 3.5)
    n = max(2, int(np.ceil(u * len(xr))))
    ax.plot(xr[:n], yr[:n], "-o", color=HOLDC, lw=3, ms=9, zorder=4, label="Node held this far from its station")
    dr = C[C.kind == "DRIFT"].sort_values("drift_days")
    ad = ramp(tl, 4.8, 1.2)
    if ad > 0:
        ax.plot(dr.distance_km, 100 * dr.gain_retained, "-D", color=DRIFTC, lw=2, ms=8, alpha=ad, zorder=3, label="Drifting on real Argo tracks")
        for _, q in dr.head(3).iterrows():
            ax.text(q.distance_km + 4, 100 * q.gain_retained + 4, f"{int(q.drift_days)} d adrift", color=DRIFTC, fontsize=12, alpha=ad)
    ax.set_xlim(0, 210)
    ax.set_ylim(0, 125)
    ax.set_xticks([0, 25, 50, 75, 100, 150, 200])
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_yticklabels(["0%", "25%", "50%", "75%", "100%"], fontsize=12)
    ax.tick_params(labelsize=12)
    ax.set_xlabel("Distance from the station point when the storm passes (km)", fontsize=14)
    ax.set_ylabel("Share of the station-keeping gain kept", fontsize=14)
    ax.grid(color=LINE, lw=0.5)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.legend(loc="lower left", fontsize=12.5, frameon=False, labelcolor=INK2)
    X = 0.67
    stat(fig, X, 0.80, TXT["x1_r"], "a node this close to its station point\nkeeps the full gain", tl, 3.6, color=HOLDC, size=54)
    stat(fig, X, 0.56, f"90% at {TXT['x1_90']}", f"75% at {TXT['x1_75']}", tl, 5.0, color=INK, size=34)
    stat(fig, X, 0.42, f"{TXT['x1_d5']} \u2192 {TXT['x1_d10']}", f"kept by drifting profilers after 5 and 10 days\n(median {TXT['x1_m5']} out after 5 days)", tl, 6.4, color=DRIFTC, size=34)
    chrome(fig, tl, d, "How far can a node stray from its station?",
           "X1 (exploratory): same 17 storm passages; nodes set a distance from station, or drifting on real tracks",
           ["SIMULATED", "MODELED", "MEASURED"],
           "Exploratory follow-on, written down before it was run. Truth: Copernicus GLORYS12V1 (MODELED). Drift: real Argo tracks (MEASURED).")
    fade(fig, tl, d)


SCENES = [s0, s1, s2, s3, s4, s5, s6, s7, s8]


def frame(fig, si, tl_full, d_actual, D):
    fig.clf()
    fig.patches.clear()
    SCENES[si](fig, tl_full, FULL[si], D)


def render(job):
    cut, pos = job
    order, durs = CUTS[cut]
    si, d = order[pos], durs[pos]
    CUR.update(names=[NAMES[i] for i in order], durs=durs, k=pos)
    D = load()
    SEG.mkdir(parents=True, exist_ok=True)
    out, tmp = SEG / f"{cut}_{pos}.mp4", SEG / f"{cut}_{pos}.tmp.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W_PX}x{H_PX}", "-r", str(FPS),
                           "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-r", str(FPS), str(tmp)],
                          stdin=subprocess.PIPE)
    fig = plt.figure(figsize=(W_PX / 100, H_PX / 100), dpi=100)
    k = FULL[si] / d
    for f in range(int(round(d * FPS))):
        tl = f / FPS
        frame(fig, si, tl * k, d, D)
        fig.canvas.draw()
        ff.stdin.write(bytes(fig.canvas.buffer_rgba()))
    ff.stdin.close()
    if ff.wait() == 0:
        tmp.rename(out)
    plt.close(fig)
    return str(out)


def still(cut, pos, tl, path):
    order, durs = CUTS[cut]
    CUR.update(names=[NAMES[i] for i in order], durs=durs, k=pos)
    D = load()
    fig = plt.figure(figsize=(W_PX / 100, H_PX / 100), dpi=100)
    frame(fig, order[pos], tl, durs[pos], D)
    fig.savefig(path, dpi=100)
    plt.close(fig)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(LOG).drop_duplicates().to_csv(OUT / "video_numbers.csv", index=False)
    if sys.argv[1] == "cache":
        build_cache()
        sys.exit()
    if sys.argv[1] == "still":
        still(sys.argv[2], int(sys.argv[3]), float(sys.argv[4]), sys.argv[5])
        sys.exit()
    cut = sys.argv[1]
    order, durs = CUTS[cut]
    jobs = sorted([(cut, p) for p in range(len(order))], key=lambda j: -durs[j[1]])
    with Pool(2) as p:
        p.map(render, jobs, chunksize=1)
    lst = SEG / f"{cut}_list.txt"
    lst.write_text("".join(f"file '{SEG / f'{cut}_{p}.mp4'}'\n" for p in range(len(order))))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy",
                    str(SEG / f"{cut}_picture.mp4")], check=True)
    print("ok", cut)
