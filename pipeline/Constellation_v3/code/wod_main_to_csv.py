"""Constellation v3 A1 final: extract World Ocean Database main-release casts (WODselect request ocldb1796873411) with an
accepted temperature at 100 m or deeper. Same rule as wod_to_csv.py (pre-registered instruments CTD, XBT incl. AXBT, GLD,
PFL, MRB; OSD, APB, UOR, DRB counted, not used). Processes each .nc.gz once into data/raw/wod/main_casts/<file>.csv.

    python code/wod_main_to_csv.py <dir with ocldb*.nc.gz>
"""
import gzip
import re
import shutil
import sys
import tempfile
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "Constellation_v2/code"))
from wod_to_csv import casts  # noqa: E402

USE = {"CTD": "WOD CTD", "XBT": "WOD XBT/AXBT", "MRB": "WOD moored buoy", "GLD": "WOD glider", "PFL": "WOD profiling float"}
R = Path(__file__).resolve().parents[1]
OUT = R / "data/raw/wod/main_casts"


def main(d):
    OUT.mkdir(parents=True, exist_ok=True)
    for f in sorted(Path(d).glob("ocldb1796873411*.nc.gz")):
        if "(" in f.name:
            continue  # duplicate browser download
        dst = OUT / (f.name.replace(".nc.gz", ".csv"))
        if dst.exists():
            continue
        key = re.sub(r"\d+$", "", f.name.split("_")[-1].split(".")[0])
        with tempfile.NamedTemporaryFile(suffix=".nc") as tmp:
            with gzip.open(f, "rb") as g:
                shutil.copyfileobj(g, tmp)
            tmp.flush()
            c = casts(tmp.name)
        c = c.assign(source=USE.get(key, f"WOD {key} (not used)"), instrument=key, used=key in USE)
        c[["source", "instrument", "used", "time", "latitude", "longitude", "maxz", "ok", "aligned"]].to_csv(dst, index=False)
        print(f.name, key, len(c), int(c.ok.sum()), flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
