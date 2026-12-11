# Data

All inputs are public datasets, extracted to tidy CSV files for this study. SHA-256 hashes, sizes, sources and licences for every file are in [`raw/DATA_RAW_MANIFEST_v3.csv`](raw/DATA_RAW_MANIFEST_v3.csv). Three large files are stored gzipped to fit GitHub's file limits; their hashes in the manifests refer to the decompressed CSV.

| Folder | Contents | Rows | Source |
|---|---|---|---|
| `raw/argo/` | Argo profiles reaching 100 dbar, Atlantic 2010 to 2024, plus a Southern California set | 343,922 | Argo, [doi:10.17882/42182](https://doi.org/10.17882/42182) |
| `raw/gliders/` | IOOS Glider DAC profiles reaching 100 m, Atlantic 2010 to 2024 (gzipped) | 657,770 | [gliders.ioos.us](https://gliders.ioos.us/) |
| `raw/wod/` | World Ocean Database casts reaching 100 m: recent additions plus the full main release, merged (gzipped) | 1,237,001 | NOAA NCEI [World Ocean Database](https://www.ncei.noaa.gov/products/world-ocean-database) |
| `raw/gdp/` | Global Drifter Program six-hourly tracks, Atlantic and Southern California | 572,898 positions | NOAA AOML [Global Drifter Program](https://www.aoml.noaa.gov/phod/gdp/) |
| `../../Constellation_v2/data/raw/ibtracs/` | IBTrACS v04r01 North Atlantic best tracks (gzipped) | | NOAA NCEI [IBTrACS](https://www.ncei.noaa.gov/products/international-best-track-archive) |
| `../../Constellation_v2/data/raw/october_study/fields/` | Storm-window subsets of GLORYS12 reanalysis (truth) and Navy GOFS 3.1 analysis (background), NetCDF | 32 files | [GLORYS12V1](https://doi.org/10.48670/moi-00021), [HYCOM GOFS 3.1](https://www.hycom.org/data/glby0pt08/expt-93pt0) |

Not included: the PIRATA mooring file used by the exploratory A3 experiment (NOAA PMEL [GTMBA](https://www.pmel.noaa.gov/gtmba/)), and the raw World Ocean Database NetCDF downloads (`code/wod_main_to_csv.py` converts them).

Generated using E.U. Copernicus Marine Service Information (doi:10.48670/moi-00021). Each dataset remains under its original licence; see [`../deliverables/LICENSES_v3.md`](../deliverables/LICENSES_v3.md).
