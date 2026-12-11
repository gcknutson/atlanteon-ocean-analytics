# X1: how far from station before the gain breaks (EXPLORATORY)

**Status.** Pre-registered after the B2 result was seen, at Greg's request, and frozen before any X1 value was computed (work/PREREGISTRATION_v3_X1.md, SHA-256 in work/freeze_log.csv). Labelled EXPLORATORY and SIMULATED. It does not change any B2 verdict.

**Set-up.** B2's framework unchanged: 17 storm-field entries (2019 to 2023), GOFS 3.1 background, GLORYS12V1 truth, optimal interpolation (150 km, noise ratio 0.01, 12 nodes within 450 km), verification profiles 20 to 150 m. 16 nodes on the B2 grid. RING: each node exactly R km from its station point in a random direction. DISK: anywhere within R. DRIFT: moved by real Argo float tracks for D days before the storm. 50 draws per arm. Gain retained G = (RMSE_GOFS minus RMSE_arm) / (RMSE_GOFS minus RMSE_HOLD16). Intervals: 2,000 entry bootstraps. R = 0 reproduced B2's HOLD16 error (1.045 C).

**Result.**
- RING: 5 km 99.6%, 10 km 100.0%, 25 km 107.0%, 50 km 88.7%, 75 km 56.3%, 100 km 55.1%, 150 km 38.7%, 200 km 42.8%.
- Break points (RING, linear interpolation): 90% at 48 km, 75% at 61 km, 50% at 116 km. DISK: 90% at 74 km, 75% at 95 km, 50% at 142 km.
- DRIFT (median distance from station, gain retained): 5 d 24 km 80.8%; 10 d 49 km 66.2%; 20 d 70 km 37.9%; 30 d 98 km 53.3%; 45 d 120 km 49.2%; 60 d 134 km 44.4%; 90 d 169 km 49.9%; from 15 May 184 km 28.4% (B2's DRIFT16 gave 1.365 C against 1.374 C here, the same within draw noise).
- First drift duration whose median distance passes the 75% break point: 20 days (70 km). In gain terms drifting profilers fall below 75% by 10 days.

**Reading.** A station-keeping node does not have to sit on a point: within about 25 km it keeps the whole gain, and about 90% out to about 48 km. In the first 20 to 30 days adrift, drifting profilers do worse than symmetric wander at the same median distance, consistent with currents moving drifting nodes together and opening gaps (not tested directly). After a month or more adrift they lie close to the exact-distance curve. Intervals beyond 50 km are wide (17 passages), and the 107% at 25 km is noise around 100%.

**Limits.** Model truth. Small sample. The excursion an ATLANTEON node actually makes on its triangle path is a design question; this gives the tolerance, not the hardware's performance.
