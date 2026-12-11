"""Shared ocean utilities for Package B (Experiments 3, 4A, 4B).

Sound speed: UNESCO 1983 (Chen & Millero 1977; Fofonoff & Millard 1983), check value 1731.995 m/s
at S=40, T68=40 C, p=10000 dbar. Depth from pressure: UNESCO 1983, check value 9712.653 m at
p=10000 dbar, lat 30. (gsw/TEOS-10 cannot be installed in this environment.)
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import scipy.io as sio

sys.path.insert(0, str(Path(__file__).parent))
from h5mini import H5File  # noqa: E402

STD_Z = np.array([10, 25, 50, 75, 100, 150, 200, 300, 400, 500], float)
SEED = 20261029


# ---------------- seawater ----------------
def sound_speed_unesco(S, T90, p_dbar):
    T = 1.00024 * np.asarray(T90, float)
    S = np.asarray(S, float)
    P = np.asarray(p_dbar, float) / 10.0  # bar
    Cw = (1402.388 + 5.03711 * T - 5.80852e-2 * T**2 + 3.3420e-4 * T**3 - 1.47800e-6 * T**4 + 3.1464e-9 * T**5
          + (0.153563 + 6.8982e-4 * T - 8.1788e-6 * T**2 + 1.3621e-7 * T**3 - 6.1185e-10 * T**4) * P
          + (3.1260e-5 - 1.7107e-6 * T + 2.5974e-8 * T**2 - 2.5335e-10 * T**3 + 1.0405e-12 * T**4) * P**2
          + (-9.7729e-9 + 3.8504e-10 * T - 2.3643e-12 * T**2) * P**3)
    A = (1.389 - 1.262e-2 * T + 7.164e-5 * T**2 + 2.006e-6 * T**3 - 3.21e-8 * T**4
         + (9.4742e-5 - 1.2580e-5 * T - 6.4885e-8 * T**2 + 1.0507e-8 * T**3 - 2.0122e-10 * T**4) * P
         + (-3.9064e-7 + 9.1041e-9 * T - 1.6002e-10 * T**2 + 7.988e-12 * T**3) * P**2
         + (1.100e-10 + 6.649e-12 * T - 3.389e-13 * T**2) * P**3)
    B = -1.922e-2 - 4.42e-5 * T + (7.3637e-5 + 1.7945e-7 * T) * P
    D = 1.727e-3 - 7.9836e-6 * P
    return Cw + A * S + B * np.abs(S) ** 1.5 + D * S**2


def depth_from_pressure(p_dbar, lat):
    x = np.sin(np.radians(lat)) ** 2
    p = np.asarray(p_dbar, float)
    gr = 9.780318 * (1.0 + (5.2788e-3 + 2.36e-5 * x) * x) + 1.092e-6 * p
    return ((((-1.82e-15 * p + 2.279e-10) * p - 2.2512e-5) * p + 9.72659) * p) / gr


def pressure_from_depth(z, lat):
    """Saunders (1981)."""
    c1 = (5.92 + 5.25 * np.sin(np.radians(lat)) ** 2) * 1e-3
    return ((1 - c1) - np.sqrt((1 - c1) ** 2 - 8.84e-6 * np.asarray(z, float))) / 4.42e-6


def haversine_km(lat1, lon1, lat2, lon2):
    la1, lo1, la2, lo2 = map(np.radians, (lat1, lon1, lat2, lon2))
    a = np.sin((la2 - la1) / 2) ** 2 + np.cos(la1) * np.cos(la2) * np.sin((lo2 - lo1) / 2) ** 2
    return 2 * 6371.0088 * np.arcsin(np.sqrt(np.clip(a, 0, 1)))


# ---------------- WOA23 climatology ----------------
class WOA23:
    """Seasonal climatology, bilinear lat/lon, linear depth, linear in time between seasonal mid-points."""
    MID_DOY = np.array([46, 135, 227, 319])  # 15 Feb, 15 May, 15 Aug, 15 Nov

    def __init__(self, folder: Path, lat_rng=(10, 40), lon_rng=(-130, -55)):
        self.f = {}
        for var, key in (("t", "t_an"), ("s", "s_an")):
            arrs = []
            for k, season in enumerate(("13", "14", "15", "16")):
                with H5File(str(folder / f"woa23_decav91C0_{var}{season}_01.nc")) as h:
                    lat, lon, dep = h.read("lat"), h.read("lon"), h.read("depth")
                    iy = np.where((lat >= lat_rng[0]) & (lat <= lat_rng[1]))[0]
                    ix = np.where((lon >= lon_rng[0]) & (lon <= lon_rng[1]))[0]
                    a = h.read(key)[0][:, iy][:, :, ix]
                a = np.where(np.abs(a) > 1e30, np.nan, a)
                arrs.append(a)
            self.f[var] = np.stack(arrs)  # season, depth, lat, lon
        self.lat, self.lon, self.dep = lat[iy], lon[ix], dep

    def _weights_time(self, doy):
        d = np.asarray(doy, float)
        mids = np.r_[self.MID_DOY - 365, self.MID_DOY, self.MID_DOY + 365]
        k = np.searchsorted(mids, d) - 1
        w = (d - mids[k]) / (mids[k + 1] - mids[k])
        return k % 4, (k + 1) % 4, w

    def at(self, var, lat, lon, doy, z):
        """Vectorised: arrays lat, lon, doy (same length n); z standard depths (m). Returns n x len(z)."""
        lat, lon, doy = map(np.atleast_1d, (lat, lon, doy))
        A = self.f[var]
        fy = np.interp(lat, self.lat, np.arange(len(self.lat)))
        fx = np.interp(lon, self.lon, np.arange(len(self.lon)))
        y0, x0 = np.floor(fy).astype(int), np.floor(fx).astype(int)
        y1, x1 = np.minimum(y0 + 1, len(self.lat) - 1), np.minimum(x0 + 1, len(self.lon) - 1)
        wy, wx = fy - y0, fx - x0
        s0, s1, wt = self._weights_time(doy)
        out = np.full((len(lat), len(z)), np.nan)
        for j, zz in enumerate(z):
            kz = np.searchsorted(self.dep, zz)
            if self.dep[kz] == zz:
                layers = [(kz, 1.0)]
            else:
                wz = (zz - self.dep[kz - 1]) / (self.dep[kz] - self.dep[kz - 1])
                layers = [(kz - 1, 1 - wz), (kz, wz)]
            acc = np.zeros(len(lat))
            wsum = np.zeros(len(lat))
            for kk, wzk in layers:
                for s, ws in ((s0, 1 - wt), (s1, wt)):
                    for (yy, xx, wsp) in ((y0, x0, (1 - wy) * (1 - wx)), (y0, x1, (1 - wy) * wx), (y1, x0, wy * (1 - wx)), (y1, x1, wy * wx)):
                        v = A[s, kk, yy, xx]
                        ok = ~np.isnan(v)
                        w = wzk * ws * wsp * ok
                        acc += np.where(ok, v, 0) * w
                        wsum += w
            # renormalised over ocean cells (Deviation D5): coastal points use the available ocean neighbours
            out[:, j] = np.where(wsum > 1e-9, acc / np.where(wsum > 0, wsum, 1), np.nan)
        return out


# ---------------- profile loaders ----------------
def _to_std(z, v, maxgap=25.0):
    """Linear interpolation of one profile to STD_Z where bracketed within maxgap."""
    ok = ~np.isnan(z) & ~np.isnan(v)
    z, v = z[ok], v[ok]
    out = np.full(len(STD_Z), np.nan)
    if len(z) < 2:
        return out
    o = np.argsort(z)
    z, v = z[o], v[o]
    for j, zz in enumerate(STD_Z):
        k = np.searchsorted(z, zz)
        if k < len(z) and z[k] == zz:
            out[j] = v[k]
        elif 0 < k < len(z) and (zz - z[k - 1]) <= maxgap and (z[k] - zz) <= maxgap:
            out[j] = v[k - 1] + (v[k] - v[k - 1]) * (zz - z[k - 1]) / (z[k] - z[k - 1])
    return out


def load_spray(path: Path) -> pd.DataFrame:
    d = pd.read_csv(path, skiprows=[1])
    d["time"] = pd.to_datetime(d["time"], utc=True)
    rows = []
    for pid, g in d.groupby("profile", sort=False):
        T = _to_std(g.depth.to_numpy(float), g.temperature.to_numpy(float))
        S = _to_std(g.depth.to_numpy(float), g.salinity.to_numpy(float))
        rows.append(dict(source="spray", sensor=f"spray_m{int(g.mission.iloc[0])}", pid=f"s{pid}", time=g.time.iloc[0],
                         lat=float(g.latitude.mean()), lon=float(g.longitude.mean()), **{f"T{int(z)}": t for z, t in zip(STD_Z, T)},
                         **{f"S{int(z)}": s for z, s in zip(STD_Z, S)}))
    return pd.DataFrame(rows)


def load_argo(path: Path) -> pd.DataFrame:
    d = pd.read_csv(path, skiprows=[1])
    d["time"] = pd.to_datetime(d["time"], utc=True)
    adj = d.data_mode.isin(["D", "A"])
    for v in ("pres", "temp", "psal"):
        d[f"{v}_use"] = np.where(adj, d[f"{v}_adjusted"], d[v])
        d[f"{v}_q"] = np.where(adj, d[f"{v}_adjusted_qc"], d[f"{v}_qc"])
    good = lambda q: pd.to_numeric(q, errors="coerce").isin([1, 2])  # noqa: E731
    rows = []
    for (pf, cy), g in d.groupby(["platform_number", "cycle_number"], sort=False):
        lat = float(g.latitude.iloc[0])
        okp = good(g.pres_q)
        z = depth_from_pressure(g.pres_use.where(okp).to_numpy(float), lat)
        T = _to_std(z, g.temp_use.where(good(g.temp_q)).to_numpy(float))
        S = _to_std(z, g.psal_use.where(good(g.psal_q)).to_numpy(float))
        rows.append(dict(source="argo", sensor=f"argo_{pf}", pid=f"a{pf}_{cy}", time=g.time.iloc[0], lat=lat,
                         lon=float(g.longitude.iloc[0]), **{f"T{int(z)}": t for z, t in zip(STD_Z, T)},
                         **{f"S{int(z)}": s for z, s in zip(STD_Z, S)}))
    return pd.DataFrame(rows)


class MUR:
    def __init__(self, path: Path):
        d = sio.netcdf_file(str(path), "r", mmap=False)
        v = d.variables["analysed_sst"]
        a = v[:].astype(float)
        sf = getattr(v, "scale_factor", 1.0)
        ao = getattr(v, "add_offset", 0.0)
        fv = getattr(v, "_FillValue", None)
        if fv is not None:
            a = np.where(v[:] == fv, np.nan, a)
        a = a * sf + ao
        if np.nanmean(a) > 200:  # Kelvin
            a = a - 273.15
        self.sst = a
        self.t = pd.to_datetime(d.variables["time"][:].astype(float), unit="s", utc=True)
        self.lat = d.variables["latitude"][:].astype(float)
        self.lon = d.variables["longitude"][:].astype(float)

    def at(self, lat, lon, time, max_days=3.0):
        lat, lon = np.atleast_1d(lat), np.atleast_1d(lon)
        time = pd.DatetimeIndex(np.atleast_1d(time))
        tt = self.t.as_unit("s").asi8.astype(float)
        q = (time.tz_localize("UTC") if time.tz is None else time).as_unit("s").asi8.astype(float)
        k = np.clip(np.searchsorted(tt, q), 1, len(tt) - 1)
        k = np.where(np.abs(tt[k - 1] - q) <= np.abs(tt[k] - q), k - 1, k)
        ok_t = np.abs(tt[k] - q) <= max_days * 86400
        fy = np.interp(lat, self.lat, np.arange(len(self.lat)))
        fx = np.interp(lon, self.lon, np.arange(len(self.lon)))
        y0, x0 = np.floor(fy).astype(int), np.floor(fx).astype(int)
        y1, x1 = np.minimum(y0 + 1, len(self.lat) - 1), np.minimum(x0 + 1, len(self.lon) - 1)
        wy, wx = fy - y0, fx - x0
        v = ((1 - wy) * (1 - wx) * self.sst[k, y0, x0] + (1 - wy) * wx * self.sst[k, y0, x1]
             + wy * (1 - wx) * self.sst[k, y1, x0] + wy * wx * self.sst[k, y1, x1])
        inside = (lat >= self.lat[0]) & (lat <= self.lat[-1]) & (lon >= self.lon[0]) & (lon <= self.lon[-1])
        return np.where(ok_t & inside, v, np.nan)
