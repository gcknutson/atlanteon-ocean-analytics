# A2. Too late to insert (DESCRIPTIVE, PUBLISHED-DERIVED)

Pre-registration: work/PREREGISTRATION_v3.md, A2 (frozen 2026-10-29T22:04Z). Deviations D1, D2 (clarifications before results). Code: code/exp_a2.py. Data: IBTrACS v04r01 North Atlantic, 2000 to 2024 seasons, 447 storms with at least one TD/TS/HU/SD/SS best-track point.

## Result
- **Primary:** of 128 storms that underwent rapid intensification (RI, at least 30 kt in 24 h), **62.5% began their first RI less than 48 hours after the first advisory** (95% interval 53.9% to 71.1%). Median 33 hours (quartiles 12 to 60). For 12.5%, RI was already under way at the first advisory.
- **Co-primary:** of 190 storms that made landfall, **48.9% made first landfall less than 48 hours after the first advisory** (42.1% to 55.8%). Median 48 hours (quartiles 19.5 to 90).
- Under 24 hours: 35.2% of RI storms, 25.3% of landfalls. Under 72 hours: 77.3% and 62.6%.
- US mainland landfalls (approximate coast box, D1): 46.7% under 48 hours (34.7% to 57.3%, n = 75).
- No clear change between 2000 to 2012 and 2013 to 2024 (RI 61% vs 64%; landfall 45% vs 54%; intervals overlap).
- Precision gate (n at least 60) met for both endpoints.

## Reading
Published targeted air deployments of profiling floats have gone in about 24 to 36 hours ahead of storm passage. For most rapidly intensifying storms, the ocean needed to be measured before a targeted deployment could realistically happen. Sensors already in place when a storm forms are the only way to have the ocean measured in time for those storms. This is the case for persistent pre-positioning; the same time-of-need logic applies to other missions but is not measured here.

## Limitations
- "First advisory" is the first best-track point at depression strength or stronger, a post-season reconstruction. Real advisories (including potential tropical cyclone advisories since 2017) can start earlier. Real lead times may therefore be somewhat longer than shown. This is the largest caveat.
- Landfall uses the IBTrACS land mask, which misses some small islands (for example Beryl 2024 at Carriacou is not flagged; its first flagged landfall is Yucatan). Missing small-island landfalls make landfall lead times longer, so the landfall share is, if anything, understated.
- RI uses 6-hourly best-track winds; the wind 24 h later is taken whatever the storm's status (D2).
- Descriptive only. It shows timing, not that a measurement would have changed a forecast.

Evidence class: PUBLISHED-DERIVED. Sources for the deployment lead time: Davis et al., OSM 2022 (Hurricane Teddy ALAMO array, about 24 h ahead); Reservist magazine, Nov 2018 (ALAMO deployed 36 h ahead).
