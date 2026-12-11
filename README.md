# ATLANTEON Ocean Analytics

**A reproducible Python pipeline that measures where hurricanes go unobserved and simulates whether station-keeping ocean sensors close that gap.**

Hurricanes intensify over upper-ocean heat, but that heat is rarely measured where and when storms pass. This repository holds the data, code, results and outputs of a three-phase study for ATLANTEON Systems. It matched 1.3 million real ocean profiles to every Atlantic storm track from 2010 to 2024. It then ran a controlled simulation in which 16 virtual sensors either held station or drifted along real float tracks through 17 storm passages, and measured how much each improved the Navy's ocean analysis.

**Headline results**
- 94.6% of Atlantic tropical-cyclone track points had no subsurface ocean measurement nearby in the prior 48 hours (measured).
- In simulation, sensors that held station cut temperature error by 30.5%; the same sensors drifting cut it by 9.3%.
- Holding station kept its full advantage within about 25 km of the station point (exploratory).

![Evidence dashboard](docs/images/ATLANTEON_Performance_Dashboard_v3.png)

| | |
|---|---|
| Language | Python 3.13 (NumPy, pandas, SciPy, scikit-learn, matplotlib), LaTeX, ffmpeg |
| Code | 24 Python scripts, about 3,800 lines |
| Data | 2.2 million ocean profiles from three public archives before de-duplication (1.31 million after), plus storm tracks, drifter tracks and ocean model fields |
| Rigor | Three pre-registrations frozen with SHA-256 hashes; 11 logged deviations; 2,000-resample cluster bootstrap |
| Outputs | 15-page technical report, 2:22 and 60 s narrated videos, evidence slide, 1,381-row metrics table |

## Engineering highlights

### 1. Programming (Python)

| What | Where |
|---|---|
| Monte Carlo observing-system simulation: moves 16 virtual sensors along real Argo and drifter trajectories, blends their readings into the Navy analysis by Gaussian-process regression at 14 depths, and scores the result against an independent reanalysis. The tolerance sweep is parallelised with `multiprocessing`. | [`exp_b2.py`](pipeline/Constellation_v3/code/exp_b2.py), [`exp_x1.py`](pipeline/Constellation_v3/code/exp_x1.py), [`exp11.py`](pipeline/Constellation_v2/code/exp11.py) |
| A minimal HDF5 reader built on `ctypes` and the system libhdf5, written because the environment could not install `netCDF4` or `h5py`. It reads NetCDF-4 ragged arrays from NOAA's World Ocean Database. | [`h5mini.py`](pipeline/Constellation_v2/code/h5mini.py), [`wod_main_to_csv.py`](pipeline/Constellation_v3/code/wod_main_to_csv.py) |
| Space-time matching of 5,706 storm track points against 1.3 million profiles using a k-d tree, plus cross-source de-duplication with a Chebyshev-metric pair search (917,216 duplicates removed). | [`exp_a1.py`](pipeline/Constellation_v3/code/exp_a1.py) |
| Data-driven video: every frame drawn from the results files, scenes rendered in parallel and piped to ffmpeg. | [`make_video_v3.py`](pipeline/Constellation_v3/code/video/make_video_v3.py) |

### 2. Data science

- **Estimation:** Gaussian-process regression (optimal interpolation, or kriging), with minimum-variance weights solved in closed form. Settings were fixed in advance and never tuned on the storms being scored.
- **Statistics:** cluster bootstrap over whole storms, passages or moorings (2,000 resamples, fixed seed); power analysis before testing; Heidke skill score for classification.
- **Machine-learning benchmark:** ridge regression and gradient-boosted trees (scikit-learn) against a physics baseline, with train, validation and test sets split by encounter and the test set scored once. Run in phase 2; it fell short of the pre-set bar, so no improvement is claimed.
- **Data engineering:** eight public sources in mixed formats (CSV, NetCDF-4, HDF5 ragged arrays) cleaned, quality-flagged and merged into tidy tables with pandas.

### 3. Automation and process improvement

- **One source of truth.** Every number in the report, dashboard, video and slide is read from one table, [`master_metrics_v3.csv`](pipeline/Constellation_v3/deliverables/master_metrics_v3.csv). [`video_numbers.csv`](pipeline/Constellation_v3/deliverables/video/video_numbers.csv) and [`slide_numbers.csv`](pipeline/Constellation_v3/deliverables/slide/slide_numbers.csv) trace each on-screen number back to its row.
- **Audit trail.** A run manifest records the SHA-256 hash of every input, script and output ([`run_manifest_files_v3.csv`](pipeline/Constellation_v3/deliverables/run_manifest_files_v3.csv)). The pre-registrations are hash-frozen ([`freeze_log.csv`](pipeline/Constellation_v3/work/freeze_log.csv)), and every departure from them is logged with a UTC time ([`DEVIATIONS_v3.md`](pipeline/Constellation_v3/work/DEVIATIONS_v3.md)).
- **Scripted builds.** One command per experiment rebuilds its results. Figures, the LaTeX report, both video cuts and the slide regenerate from the results files, so a data refresh flows through to every output.
- **Automated audio post-production.** [`mix_voiceover.py`](pipeline/Constellation_v3/code/video/mix_voiceover.py) finds the speech in each recorded take by silence detection, places it on the scene timeline, normalises loudness to -16 LUFS and times the captions to the speech.
- **Claims control.** A claims ledger lists which sentences the evidence supports and which must not be claimed ([`claims_ledger_v3.csv`](pipeline/Constellation_v3/deliverables/claims_ledger_v3.csv)).

### 4. Prototyping

The study was built in fast iterations, each one shaped by what the last one showed:

1. **v1:** a first pass on recent hurricane-season ocean data.
2. **v2:** a nine-experiment program. Its negative results were kept: the machine-learning benchmark missed its bar, and some sensing ideas did not pay off.
3. **v3:** a re-scoped, pre-registered program focused on the question v2 left open: does holding station matter?
4. **X1 follow-on:** run after v3 to find where the station-keeping gain breaks down (about 25 km for the full gain; half lost beyond about 116 km).
5. **Data refresh:** NOAA's full World Ocean Database release was added when it arrived. The blind-spot figure moved from 97.2% (interim) to 94.6% (final), and the change was logged.
6. **Independent review:** two number-by-number checks of every figure against its source file and a senior-oceanographer-style review, each run as a separate AI reviewer, with every correction applied before publication.

Ideas that did not work were reported as such. For example, B4 tested whether the sensors improve classification of storm-favourable ocean, found no gain, and is reported as "no gain".

## Key results

| # | Finding | Result | Evidence |
|---|---|---|---|
| A1 | Blind spot | 94.6% (95% CI 93.5 to 95.6) of Atlantic tropical-cyclone track points, 2010 to 2024, had no profile reaching 100 m within 50 km in the prior 48 h; all 91 rapid-intensification onsets unobserved | Measured |
| A2 | Little warning | 62.5% of rapid intensifications began within 48 h of the first advisory | Published-derived |
| B1 | Floats drift | Argo floats were a median 172 km from deployment after 90 days | Measured |
| B2 | Hold vs drift | Held sensors cut error 30.5% against the Navy analysis; drifting 9.3%. Holding was 23.4% better than drifting (15 of 17 passages) and beat all six drifting variants tested | Simulated, pre-registered |
| X1 | Tolerance | Full gain within about 25 km of station; 90% within 48 km; half beyond about 116 km | Simulated, exploratory |
| V2-5 | Acoustic prediction (earlier study) | On a real 1996 shallow-water array experiment, using the measured sound-speed profile gave no established improvement at the pre-registered endpoint (+0.006, CI -0.008 to +0.019). A post hoc analysis allowing for source-position uncertainty showed a small, consistent gain (+0.024, CI +0.006 to +0.043), below the pre-registered bar. Not an ATLANTEON measurement | Modeled; exploratory part labelled |
| C1 | Cost | Gliders cost 3.7 to 10.8 times as much for the same gain | Modeled |

The full methods, statistics and limitations are in the [technical report](report/ATLANTEON_TR-2026-01_Holding_Station_Where_Storms_Grow.pdf).

| Station holding vs drifting | Gain against distance from station |
|---|---|
| ![B2](docs/images/fig_b2_hold_vs_drift.png) | ![X1](docs/images/fig_x1_excursion.png) |

## Outputs

- [Technical report (PDF, 15 pages)](report/ATLANTEON_TR-2026-01_Holding_Station_Where_Storms_Grow.pdf)
- [Narrated video, 2:22](video/ATLANTEON_Constellation_v3_Video_2min.mp4) and [60 s cut](video/ATLANTEON_Constellation_v3_Video_60s.mp4), with caption files
- [Executive evidence slide (PDF)](slide/ATLANTEON_Evidence_Slide_v3.pdf)

## Repository layout

```
report/  video/  slide/           finished outputs
docs/images/                      README figures
pipeline/Constellation_v3/
  code/                           experiments (exp_*.py), figures, report, dashboard, slide, video/
  data/                           processed public inputs (see data/README.md)
  deliverables/experiments/       per-experiment result.json, metrics.csv, memo.md
  deliverables/                   master metrics, claims ledger, run manifests, reproduce guide
  deliverables/report/tex/        LaTeX source of the report
  work/                           pre-registrations, deviations log, freeze hashes
pipeline/Constellation_v2/        phase-2 modules reused by v3, ocean fields, IBTrACS
```

## Reproduce

```bash
pip install numpy pandas scipy scikit-learn matplotlib    # plus the system libhdf5 for h5mini.py
cd pipeline/Constellation_v3
python code/exp_a2.py --ibtracs ../Constellation_v2/data/raw/ibtracs/ibtracs.NA.list.v04r01.csv.gz --out /tmp/A2   # about 2 s
python code/exp_b2.py --v2code ../Constellation_v2/code --oct ../Constellation_v2/data/raw/october_study \
    --argo data/raw/argo --gdp data/raw/gdp --out /tmp/B2                                                      # about 10 min
```

The full run order for every experiment, figure and output is in [`README_REPRODUCE_v3.md`](pipeline/Constellation_v3/deliverables/README_REPRODUCE_v3.md).

## Data sources

All inputs are public; each remains under its original licence.

| Dataset | Source |
|---|---|
| IBTrACS v04r01 hurricane best tracks (NOAA NCEI) | [doi:10.25921/82ty-9e16](https://doi.org/10.25921/82ty-9e16) |
| Argo float profiles and trajectories | [doi:10.17882/42182](https://doi.org/10.17882/42182) |
| IOOS Glider DAC profiles | [gliders.ioos.us](https://gliders.ioos.us/) |
| World Ocean Database (NOAA NCEI) | [ncei.noaa.gov](https://www.ncei.noaa.gov/products/world-ocean-database) |
| Global Drifter Program (NOAA AOML) | [aoml.noaa.gov](https://www.aoml.noaa.gov/phod/gdp/) |
| PIRATA moorings (NOAA PMEL) | [pmel.noaa.gov](https://www.pmel.noaa.gov/gtmba/) |
| Navy GOFS 3.1 HYCOM + NCODA analysis | [hycom.org](https://www.hycom.org/data/glby0pt08/expt-93pt0) |
| Copernicus Marine GLORYS12V1 reanalysis | [doi:10.48670/moi-00021](https://doi.org/10.48670/moi-00021) |
| SWellEx-96 shallow-water acoustic experiment (Scripps Institution of Oceanography): proprietary dataset, used with permission; raw data not redistributed, no link | Proprietary |
| World Ocean Atlas 2023 climatology (NOAA NCEI), used in the acoustic study | [ncei.noaa.gov](https://www.ncei.noaa.gov/products/world-ocean-atlas) |

The SWellEx-96 recordings are a proprietary Scripps dataset. They were used with Scripps' permission to state that the data were used and to publish the derived results (v2 Experiment 5, in `pipeline/Constellation_v2/deliverables/experiments/05/`). The raw recordings are not included here.

Generated using E.U. Copernicus Marine Service Information (doi:10.48670/moi-00021).

## How this was built

Greg Knutson designed and directed the study: the research questions, pre-registered decision rules, experiment specifications, data sourcing and review of every result. The code was written with Claude (Anthropic) as an AI coding assistant. Every result reproduces from the scripts and data in this repository.

## Scope

Sensor results are simulated against a reanalysis, not measured at sea. The study measures upper-ocean temperature analysis error, not hurricane forecast skill. Station keeping, endurance and node cost are design and planning targets; no ATLANTEON hardware performance is shown.

---

© 2026 ATLANTEON Systems. Code and outputs shared for review; datasets remain under their original licences.
