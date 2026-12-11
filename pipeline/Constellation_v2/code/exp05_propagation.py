"""Experiment 5: acoustic propagation validation on SWellEx-96 Event S5 (preregistration.md, frozen 06:12Z).

    python exp05_propagation.py --raw data/raw --out deliverables/experiments/05
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
import normal_modes as nm  # noqa: E402
from ocean_common import SEED, WOA23, pressure_from_depth, sound_speed_unesco  # noqa: E402

FS = 1500.0
NFFT, HOP, NSNAP = 8192, 4096, 10
WIN = NFFT + (NSNAP - 1) * HOP  # 45056 samples, 30.04 s
NCH, PTS, REC = 21, 2048, 8192
DEPTHS = np.array([94.125, 99.755, 105.38, 111.00, 116.62, 122.25, 127.88, 139.12, 144.74, 150.38, 155.99, 161.62,
                   167.26, 172.88, 178.49, 184.12, 189.76, 195.38, 200.99, 206.62, 212.25])
TONES = [49, 64, 79, 94, 112, 130, 148, 166, 201, 235, 283, 338, 388]
ZS = 54.0
WD = 216.5
VLA_LAT, VLA_LON = 32 + 40.254 / 60, -(117 + 21.620 / 60)
R_GRID = np.arange(500.0, 10000.0 + 1, 25.0)
Z_GRID = np.arange(2.0, 210.0 + 1, 2.0)


# ---------------- data ----------------
class VLA:
    def __init__(self, path):
        self.mm = np.memmap(path, dtype=">f4", mode="r", offset=REC).reshape(-1, PTS)
        self.n = 6750000

    def segment(self, s0, n):
        r0, r1 = s0 // PTS, (s0 + n - 1) // PTS
        out = np.empty((NCH, (r1 - r0 + 1) * PTS), np.float32)
        for k, r in enumerate(range(r0, r1 + 1)):
            out[:, k * PTS:(k + 1) * PTS] = self.mm[r * NCH:(r + 1) * NCH]
        a = s0 - r0 * PTS
        return out[:, a:a + n].astype(np.float64)


def window_csdm(x, tone):
    """x: (21, WIN). Returns K (21x21), peak frequency, SNR dB."""
    w = np.hanning(NFFT)
    snaps = np.stack([np.fft.rfft(x[:, i * HOP:i * HOP + NFFT] * w, axis=1) for i in range(NSNAP)])  # (S, 21, F)
    f = np.fft.rfftfreq(NFFT, 1 / FS)
    pw = (np.abs(snaps) ** 2).sum((0, 1))
    band = np.where(np.abs(f - tone) <= 1.0)[0]
    pk = band[np.argmax(pw[band])]
    noise = np.where((np.abs(f - f[pk]) >= 1.0) & (np.abs(f - f[pk]) <= 3.0))[0]
    snr = 10 * np.log10(pw[pk] / np.median(pw[noise]))
    d = snaps[:, :, pk]  # (S, 21)
    K = (d[:, :, None] * d[:, None, :].conj()).mean(0)
    return K, float(f[pk]), float(snr)


def bartlett(W, K):
    """W: (..., 21) replicas; normalised Bartlett in [0,1]."""
    num = np.real(np.einsum("...i,ij,...j->...", W.conj(), K, W))
    return num / (np.real(np.einsum("...i,...i->...", W.conj(), W)) * np.real(np.trace(K)))


# ---------------- environments ----------------
def load_ctd(path):
    a = np.loadtxt(path)
    return a[:, 0], a[:, 3]


def water_profiles(raw: Path):
    zc, cc = load_ctd(raw / "swellex96/x/ctds/i9605.prn")
    zmax = zc.max()
    g = np.polyfit(zc[zc >= zmax - 20], cc[zc >= zmax - 20], 1)[0]
    insitu = lambda z: np.where(z <= zmax, np.interp(z, zc, cc), cc[-1])  # noqa: E731
    insitu_lin = lambda z: np.where(z <= zmax, np.interp(z, zc, cc), cc[-1] + g * (z - zmax))  # noqa: E731
    woa = WOA23(raw / "woa23")
    zz = np.arange(0, WD + 1, 1.0)
    T = woa.at("t", [VLA_LAT], [VLA_LON], [131], zz)[0]
    S = woa.at("s", [VLA_LAT], [VLA_LON], [131], zz)[0]
    cw = sound_speed_unesco(S, T, pressure_from_depth(zz, VLA_LAT))
    ok = ~np.isnan(cw)
    clim = lambda z: np.interp(z, zz[ok], cw[ok])  # noqa: E731
    iso = lambda z: np.full_like(z, 1500.0)  # noqa: E731
    return dict(M1_insitu=insitu, M2_climatology=clim, M0_isovelocity=iso, M1s_insitu_linear=insitu_lin), \
        dict(ctd_max_depth=float(zmax), ctd_gradient_below=float(g), woa_valid_to_m=float(zz[ok].max()))


def ranges(raw: Path):
    d = pd.read_csv(raw / "swellex96/x/RangeEventS5/SproulToVLA.S5.txt", sep=r"\s+")
    d.columns = [c.strip() for c in d.columns]
    return d.iloc[:, 2].to_numpy(float) * 60.0, d.iloc[:, 3].to_numpy(float) * 1000.0  # seconds, metres


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    vla = VLA(a.raw / "swellex96/J1312315.vla.21els.sio")
    t_rng, r_rng = ranges(a.raw)
    profiles, prof_meta = water_profiles(a.raw)
    nwin = vla.n // WIN
    # ---- data side
    rows, Ks = [], {}
    for wi in range(nwin):
        s0 = wi * WIN
        x = vla.segment(s0, WIN)
        if (np.abs(x).sum(0) == 0).any():
            continue  # zero padding
        tc = (s0 + WIN / 2) / FS
        rt = float(np.interp(tc, t_rng, r_rng))
        for tone in TONES:
            K, fpk, snr = window_csdm(x, tone)
            rows.append(dict(win=wi, t_s=tc, range_m=rt, tone=tone, f_peak=fpk, snr_db=snr, valid=snr >= 10.0))
            Ks[(wi, tone)] = K
    D = pd.DataFrame(rows)
    # ---- model side
    res_rows = []
    amb = {}
    for arm, cfn in profiles.items():
        acc = {}
        for tone in TONES:
            m = nm.swellex_env(float(tone), cfn, water_depth=WD)
            Wtrue_cache = {}
            Wg = nm.field(m, Z_GRID, DEPTHS, R_GRID)  # (Z, R, 21)
            for r in D[(D.tone == tone)].itertuples():
                if not r.valid:
                    continue
                K = Ks[(r.win, tone)]
                if r.win not in Wtrue_cache:
                    Wtrue_cache[r.win] = nm.field(m, ZS, DEPTHS, [r.range_m])[0, 0]
                b_true = float(bartlett(Wtrue_cache[r.win], K))
                res_rows.append(dict(arm=arm, win=r.win, tone=tone, bartlett_true=b_true, n_modes=len(m.k)))
                if arm != "M1s_insitu_linear":
                    B = bartlett(Wg, K)
                    if r.win in acc:
                        acc[r.win][0] += B
                        acc[r.win][1] += 1
                    else:
                        acc[r.win] = [B.copy(), 1]
            print(arm, tone, "modes", len(m.k), flush=True)
        amb[arm] = acc
    Rr = pd.DataFrame(res_rows)
    Rr.to_csv(a.out / "bartlett_true_position.csv", index=False)
    D.to_csv(a.out / "tone_detection.csv", index=False)
    # ---- localisation
    loc = []
    for arm, acc in amb.items():
        for wi, (Bsum, n) in acc.items():
            B = Bsum / n
            iz, ir = np.unravel_index(np.argmax(B), B.shape)
            rt = float(D[D.win == wi].range_m.iloc[0])
            loc.append(dict(arm=arm, win=wi, n_tones=n, range_true=rt, range_est=float(R_GRID[ir]), depth_est=float(Z_GRID[iz]),
                            peak=float(B[iz, ir])))
            if arm == "M1_insitu" and wi in (10, 75, 130):
                np.save(a.out / f"ambiguity_M1_win{wi}.npy", B)
    L = pd.DataFrame(loc)
    L["range_err"] = (L.range_est - L.range_true).abs()
    L["depth_err"] = (L.depth_est - ZS).abs()
    L["correct"] = (L.range_err <= 0.1 * L.range_true) & (L.depth_err <= 10)
    L.to_csv(a.out / "localisation.csv", index=False)
    # ---- primary statistic and block bootstrap
    piv = Rr.pivot_table(index=["win", "tone"], columns="arm", values="bartlett_true").dropna()
    blocks = (D.drop_duplicates("win").set_index("win").t_s // 300).astype(int)
    piv["block"] = blocks.reindex(piv.index.get_level_values(0)).to_numpy()
    rng = np.random.default_rng(SEED)
    ub = np.unique(piv.block)

    def boot(col_a, col_b):
        diffs = (piv[col_a] - piv[col_b]).to_numpy()
        bl = piv.block.to_numpy()
        idx = [np.where(bl == b)[0] for b in ub]
        st = [np.mean(diffs[np.concatenate([idx[k] for k in rng.integers(0, len(ub), len(ub))])]) for _ in range(2000)]
        return float(np.mean(diffs)), float(np.percentile(st, 2.5)), float(np.percentile(st, 97.5))

    d12, lo12, hi12 = boot("M1_insitu", "M2_climatology")
    d10, lo10, hi10 = boot("M1_insitu", "M0_isovelocity")
    dec = "IN-SITU IMPROVEMENT ESTABLISHED" if (d12 >= 0.05 and lo12 > 0) else ("WORSE" if hi12 < 0 else "NO ESTABLISHED IMPROVEMENT")
    means = {c: float(piv[c].mean()) for c in profiles}
    by_tone = piv.groupby(level="tone")[list(profiles)].mean().round(4)
    by_tone.to_csv(a.out / "bartlett_by_tone.csv")
    rb = pd.cut(D.drop_duplicates("win").set_index("win").range_m, [0, 2000, 4000, 6000, 9000], labels=["<2 km", "2-4 km", "4-6 km", "6-9 km"])
    piv["range_band"] = rb.reindex(piv.index.get_level_values(0)).astype(str).to_numpy()
    by_range = piv.groupby("range_band")[list(profiles)].mean().round(4)
    by_range.to_csv(a.out / "bartlett_by_range.csv")
    locs = L.groupby("arm").agg(windows=("win", "size"), median_range_err_m=("range_err", "median"), median_depth_err_m=("depth_err", "median"),
                                share_correct=("correct", "mean")).round(4)
    locs.to_csv(a.out / "localisation_summary.csv")
    out = dict(experiment="5", event="SWellEx-96 S5", n_windows=int(D.win.nunique()), n_pairs_total=int(len(D)), n_pairs_valid=int(D.valid.sum()),
               n_pairs_scored=int(len(piv)), valid_by_tone=D.groupby("tone").valid.mean().round(3).to_dict(), profiles=prof_meta,
               mean_bartlett_true=means,
               primary=dict(endpoint="mean Bartlett at true source position, M1 in-situ minus M2 climatology", diff=d12, ci95=[lo12, hi12], decision=dec),
               insitu_vs_isovelocity=dict(diff=d10, ci95=[lo10, hi10]),
               localisation=locs.reset_index().to_dict("records"), seed=SEED)
    (a.out / "primary_result.json").write_text(json.dumps(out, indent=2, default=float))
    print(json.dumps({k: out[k] for k in ("n_windows", "n_pairs_valid", "mean_bartlett_true", "primary", "insitu_vs_isovelocity", "localisation")}, indent=1, default=float))


if __name__ == "__main__":
    main()
