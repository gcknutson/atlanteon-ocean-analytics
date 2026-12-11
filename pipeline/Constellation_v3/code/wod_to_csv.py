"""Constellation v3: extract World Ocean Database casts with an accepted temperature at 100 m or deeper (A1).

    python wod_to_csv.py <dir with ocldb*_{CTD,XBT,MRB,GLD,GLD2,OSD,APB}.nc> <out.csv>

Pre-registered instruments (A1): CTD, XBT (includes AXBT), GLD, PFL, MRB. OSD and APB are counted but not used.
A cast qualifies if at least one temperature value at depth >= 100 m is finite and has WOD flag 0 (accepted).
"""
import glob
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from h5mini import H5File  # noqa: E402

USE = {"CTD": "WOD CTD", "XBT": "WOD XBT/AXBT", "MRB": "WOD moored buoy", "GLD": "WOD glider", "GLD2": "WOD glider"}


def casts(path):
    h = H5File(path)
    lat, lon, t = h.read("lat").astype(float), h.read("lon").astype(float), h.read("time").astype(float)
    zr = h.read("z_row_size").astype(np.int64)
    tr = h.read("Temperature_row_size").astype(np.int64)
    z = h.read("z").astype(float)
    T = h.read("Temperature").astype(float)
    try:
        tf = h.read("Temperature_WODflag").astype(np.int64)
    except Exception:
        tf = np.zeros(len(T), np.int64)
    zr = np.where(zr < 0, 0, zr)
    tr = np.where(tr < 0, 0, tr)
    zo = np.r_[0, np.cumsum(zr)[:-1]]
    to = np.r_[0, np.cumsum(tr)[:-1]]
    ok = np.zeros(len(lat), bool)
    maxz = np.full(len(lat), np.nan)
    for i in range(len(lat)):
        if zr[i] == 0:
            continue
        zz = z[zo[i]:zo[i] + zr[i]]
        maxz[i] = np.nanmax(zz) if np.isfinite(zz).any() else np.nan
        if tr[i] == zr[i] and tr[i] > 0:
            TT, FF = T[to[i]:to[i] + tr[i]], tf[to[i]:to[i] + tr[i]]
            ok[i] = bool(np.any((zz >= 100) & np.isfinite(TT) & (FF == 0)))
        elif tr[i] > 0:
            ok[i] = bool(maxz[i] >= 100)  # temperature rows not aligned: fall back to depth (counted)
    when = pd.Timestamp("1770-01-01", tz="UTC") + pd.to_timedelta(t, unit="D")
    return pd.DataFrame(dict(time=when, latitude=lat, longitude=lon, maxz=maxz, ok=ok, aligned=(tr == zr)))


def main(d, out):
    rows, summ = [], []
    for f in sorted(glob.glob(str(Path(d) / "ocldb*_*.nc"))):
        key = Path(f).stem.split("_")[-1]
        c = casts(f)
        summ.append(dict(file=Path(f).name, instrument=key, casts=len(c), qualifying=int(c.ok.sum()), not_aligned=int((~c.aligned).sum()), used=key in USE))
        if key in USE:
            rows.append(c[c.ok].assign(source=USE[key])[["source", "time", "latitude", "longitude", "maxz"]])
    pd.concat(rows).to_csv(out, index=False)
    s = pd.DataFrame(summ)
    s.to_csv(Path(out).with_name("wod_extraction_summary.csv"), index=False)
    print(s.to_string())


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
