# Experiment 5 memo: does measuring the water column improve acoustic prediction?

Atlanteon Constellation v2, Package C. Real acoustic data from SWellEx-96 (Scripps Marine Physical Lab, 1996, off San Diego) and a normal-mode propagation model written and unit-tested for this program. No Atlanteon hardware involved. 2026-10-29.

## Question
If the model knows the measured sound-speed profile, does it predict the sound field on a real hydrophone array better than with a climatology or with no profile at all?

## Data and model
- Event S5: a ship towed a source at 54 m depth past a 21-hydrophone vertical array (94 to 212 m depth, 216.5 m water) for 75 minutes, from 8.6 km to 0.9 km and back out to 2.6 km. 13 known tones from 49 to 388 Hz.
- 149 thirty-second windows; 1,248 of 1,937 (window, tone) pairs passed the pre-registered 10 dB detection threshold.
- Model: range-independent normal modes with the published SWellEx-96 seabed. Its eigenvalues match the discrete theory to 1 part in 10^9 in an analytic test case. Three water columns: measured CTD (station 5), WOA23 climatology, and constant 1500 m/s.

## Pre-registered primary result
**NO ESTABLISHED IMPROVEMENT.** Match (Bartlett, 0 to 1) between measured array data and the model at the GPS source position: in-situ 0.118, climatology 0.113, no profile 0.117. In-situ minus climatology +0.006 (CI -0.008 to +0.019).

**But this endpoint could not discriminate between environments.** Every model matched poorly at the exact GPS point. Diagnosis (Deviation D9): the measured signal is highly coherent across the array (91%), and the model does match well a short distance away. The GPS-point comparison is dominated by source-position uncertainty: ship GPS vs towed source, one-minute range resolution while the source moves about 150 m per minute, and the array's unmodelled 2 to 3 degree tilt.

## Secondary results
- **Localisation (matched-field search over 0.5 to 10 km and 2 to 210 m):** the source was found within 10% of range and 10 m of depth in 5.2% (in situ), 6.7% (climatology) and 0% (no profile) of 135 windows. Median depth error 14 m with either measured or climatological profiles, 134 m with no profile. Median range error 1.3 km (in situ), 2.0 km (climatology), 2.6 km (no profile).
- **Extrapolation below the deepest CTD sample (164 m)** made no difference (0.119 vs 0.118).

## Exploratory result (post hoc, Deviation D9)
Allowing for source-position uncertainty (best match within plus or minus 500 m and 40 to 70 m depth):
- in-situ 0.417, climatology 0.394, no profile 0.404
- **in-situ minus climatology +0.024 (CI +0.006 to +0.043), higher at all 13 tones**, but below the pre-registered +0.05 bar
- climatology was no better than no profile (-0.010, CI -0.031 to +0.012)
- the best-matching depth was 58 m (true 54 m)

## What this means for Atlanteon
On a classic real-world acoustic benchmark, using the measured sound-speed profile gave a small but consistent improvement in model-data agreement over climatology, while climatology was no better than assuming no profile. The dominant limits were geometry: where the source and receivers actually are, array tilt, and seafloor variation along the track. For underwater acoustic prediction, precise knowledge of sensor positions and local seabed matters at least as much as the water-column profile. This is a cooperative-source research experiment from 1996; it is not an Atlanteon measurement and not a detection or tracking capability claim.

## Figures
`figures/fig1_match_and_localisation.png` (pre-registered), `figures/fig2_ambiguity_surfaces.png`, `figures/fig3_exploratory_near_gps.png` (exploratory). Numbers trace to `primary_result.json`, `exploratory_result.json` and `localisation_summary.csv`.
