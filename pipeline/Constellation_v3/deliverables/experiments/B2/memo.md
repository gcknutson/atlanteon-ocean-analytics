# B2. Drift versus hold, analysis impact (SUPERIORITY, SIMULATED on the Exp 11 framework)

Pre-registration: work/PREREGISTRATION_v3.md, B2 (frozen 2026-10-29T22:04Z). Deviations D6 (17 entries, 2024 additions withdrawn before any B2 value) and D7 (implementation details, before any B2 value). Code: code/exp_b2.py. Exp 11 was reproduced exactly from the restored October files before B2 ran.

## Result
**IMPROVEMENT ESTABLISHED.** Over 17 storm-field entries (2019 to 2023, 257 verification profiles), 16 station-keeping nodes gave 1.045 C error (20 to 150 m) against 1.365 C for the same 16 nodes drifting on real Argo float tracks from 15 May: **23.4% lower** (difference -0.32 C, 95% interval -0.61 to -0.10), 15 of 17 entries better. The minimum detectable effect at 80% power was about 22% (pre-registered); the result exceeds it.

| Comparison | Lower error with station keeping | 95% interval of the difference (C) | Verdict | Entries better |
|---|---|---|---|---|
| HOLD16 vs DRIFT16 (Argo floats), primary | 23.4% | -0.61 to -0.10 | IMPROVEMENT ESTABLISHED | 15 of 17 |
| HOLD36 vs DRIFT36 | 28.1% | -0.56 to -0.16 | SUBSTANTIAL | 14 of 17 |
| HOLD16 vs DRIFT16, surface drifters | 25.0% | -0.58 to -0.17 | IMPROVEMENT ESTABLISHED | 15 of 17 |
| HOLD16 vs DRIFT16, floats re-seeded every 30 days | 23.1% | -0.54 to -0.05 | IMPROVEMENT ESTABLISHED | 14 of 17 |
| HOLD36 vs DRIFT36, re-seeded | 15.0% | -0.23 to -0.10 | IMPROVEMENT ESTABLISHED | 12 of 17 |

Against the Navy operational analysis (1.504 C): station keeping 30.5% lower (Exp 11, reproduced); 16 drifting floats 9.3% lower, interval includes zero (NO ESTABLISHED IMPROVEMENT). Drifting floats kept about a third of the gain.

By field (error, C; operational / drifting 16 / station-keeping 16): Gulf 1.33 / 1.12 / 0.98; Cape Hatteras 2.49 / 2.44 / 1.75; Caribbean 0.91 / 0.65 / 0.54.

Drifting node status at the storm (mean over entries and 50 draws; median drift time 108 days): Argo floats 67% still inside the field box, 3% lost; surface drifters 17% inside, 33% lost; re-seeded floats 91% inside.

## Reading
- Station keeping matters even where floats stay in the region. B1 recorded before B2 that the penalty might be modest in the Gulf and Caribbean; it was not: drifting floats bunch up and leave gaps, and the field loses most of its value.
- Re-seeding floats every 30 days (a best case for drifting, at higher operating cost) did not close the gap at 16 nodes.

## Limitations
- SIMULATED nodes on MODELED ocean: the truth is GLORYS12 reanalysis, not measurements (B3, the real-measurement check, was not run: D10).
- Drift is applied as a displacement from real trajectories deployed April to July in the same region; real floats would also profile on their own cycle, which this does not model.
- Station keeping is a DESIGN TARGET, not a measured ATLANTEON capability.
- 17 entries; the 2024 additions were withdrawn (D6).

Evidence class: SIMULATED (drift paths MEASURED; truth MODELED).
