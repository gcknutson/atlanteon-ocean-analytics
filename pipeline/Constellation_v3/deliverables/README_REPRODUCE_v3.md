# ATLANTEON Constellation v3: how to reproduce

Everything here reruns from the raw files listed in `data/raw/DATA_RAW_MANIFEST_v3.csv`, the October 2026 study files (`../Constellation_v2/data/raw/october_study`, hashes in each experiment's `data_manifest.csv`) and IBTrACS v04r01 (`../Constellation_v2/data/raw/ibtracs`, gzipped). Seed 20261029, 2,000 bootstrap resamples of whole clusters. Software versions are in `run_manifest_v3.json`; every output file and script is hashed in `run_manifest_files_v3.csv`.

Pre-registrations: `work/PREREGISTRATION_v3.md` (A1 to B1) and `work/PREREGISTRATION_v3_P34.md` (B2, B4, C1, C2), both frozen before their test data were analysed (`work/freeze_log.csv`). Every departure is logged with a UTC time in `work/DEVIATIONS_v3.md` (D1 to D11).

## Order of runs (from the Constellation_v3 folder)

| Step | Command | Output |
|---|---|---|
| A2 | `python code/exp_a2.py --ibtracs ../Constellation_v2/data/raw/ibtracs/ibtracs.NA.list.v04r01.csv.gz --out deliverables/experiments/A2` | lead times to RI and landfall |
| A1 (final) | `python code/wod_main_to_csv.py <dir with ocldb1796873411*.nc.gz>`, merge with `data/raw/wod/wod_additions_casts_100m.csv` into `data/raw/wod/wod_all_casts_100m.csv.gz` (included), then `python code/exp_a1.py --ibtracs ../Constellation_v2/data/raw/ibtracs/ibtracs.NA.list.v04r01.csv.gz --argo-dir data/raw/argo --gliders data/raw/gliders/ioos_gliders_100m_profiles_atl_2010_2024.csv.gz --wod data/raw/wod/wod_all_casts_100m.csv.gz --out deliverables/experiments/A1` (cross-source duplicates counted once, D11) | blind share of track points; interim runs archived in `experiments/A1_with_wod_additions` and `experiments/A1_interim_archive` |
| A3 | `python code/exp_a3.py --pirata data/raw/moorings/pirata_daily_T_north_2000_2024.csv --out deliverables/experiments/A3`; exploratory: `python code/exp_a3_x1.py` | sampling-interval catch shares |
| B1 | `python code/exp_b1.py --argo-dir data/raw/argo --gdp-dir data/raw/gdp --out deliverables/experiments/B1` | measured drift |
| B2 | `python code/exp_b2.py --v2code ../Constellation_v2/code --oct ../Constellation_v2/data/raw/october_study --argo data/raw/argo --gdp data/raw/gdp --out deliverables/experiments/B2` | hold vs drift (about 10 min) |
| B4 | `python code/exp_b4.py` (same arguments as B2, `--out deliverables/experiments/B4`) | RI-favourable ocean skill |
| C1 | `python code/exp_c1.py --b2 deliverables/experiments/B2/per_entry_sse.csv --out deliverables/experiments/C1` | cost per gain |
| C2 | `python code/exp_c2.py --b2 deliverables/experiments/B2/per_entry_sse.csv --v2code ../Constellation_v2/code --oct ../Constellation_v2/data/raw/october_study --out deliverables/experiments/C2` | two-field seasons |
| X1 (exploratory) | `python code/exp_x1.py --v2code ../Constellation_v2/code --oct ../Constellation_v2/data/raw/october_study --argo data/raw/argo --gdp data/raw/gdp --out deliverables/experiments/X1` (pre-registration `work/PREREGISTRATION_v3_X1.md`) | gain retained against distance from station |
| Tables | `python code/write_metrics_phase2.py`, then `python code/build_master_v3.py` | `master_metrics_v3.csv` (v3 rows plus v2 carried forward) |
| Figures | `python code/figs_phase2.py`, `python code/dashboard_v3.py` | experiment figures, `ATLANTEON_Performance_Dashboard_v3.png` |
| Video | `python code/video/vo_script.py`, then `python code/video/make_video_v3.py full` and `... short`; captions burned with ffmpeg `subtitles` (see below) | `deliverables/video/` |
| Data-room report | `python code/figs_report.py`, then `xelatex main.tex` twice in `deliverables/report/tex/` | `report/ATLANTEON_TR-2026-01_Holding_Station_Where_Storms_Grow.pdf` |
| Slide | `python code/build_evidence_slide.py` (needs a slide template saved as `work/brief.pptx`; not included) | `deliverables/slide/` |

Caption burn used for both cuts: `ffmpeg -i <cut>_picture.mp4 -vf "subtitles=captions_<cut>.srt:force_style='FontName=Inter,Fontsize=9,PrimaryColour=&H00F1EDE4,BackColour=&H90241A0B,BorderStyle=3,Outline=6,Shadow=0,MarginV=36,Alignment=2'" -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p`. Voice-over: `python code/video/mix_voiceover.py <folder with the recorded takes>` places each take by silence detection, normalises loudness to -16 LUFS, times the captions to the speech and muxes both cuts (the recorded takes are not included).

## Number tracing

Public-repository note: the v2 Exp 5 rows (SWellEx-96, proprietary Scripps data used with permission) are included in the metrics tables. The raw recordings are not redistributed, so Exp 5 cannot be re-run from this repository alone.


Every number in the report, dashboard, video and slide comes from `master_metrics_v3.csv`. The video logs each on-screen number and its row in `video/video_numbers.csv`; the slide in `slide/slide_numbers.csv`. Sentences that may and may not be claimed are in `claims_ledger_v3.csv`.

## Status

A1 is final (2026-12-11): it includes the World Ocean Database recent additions and the full main release (SHA-256 of the 31 delivered files in `data/raw/wod/sha256_wod_main_release_gz.txt`); `experiments/A1/metrics_FINAL.flag` makes every downstream script read it. B3, D1 and D2 are next-phase work (D10).

The report's map land outline comes from the GLORYS12 2024 regional file (10 to 34N, 100 to 66W) and the October-study GOFS 3.1 files, saved as `report/landmask_glorys_gofs.npz`.
