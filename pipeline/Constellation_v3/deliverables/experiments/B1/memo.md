# B1. Drift versus hold, measured (DESCRIPTIVE, MEASURED)

Pre-registration: work/PREREGISTRATION_v3.md, B1 (frozen 2026-10-29T22:04Z). Deviation D3 (clarifications before results). Code: code/exp_b1.py. Data: Argo cycle positions with a profile reaching 100 dbar (Ifremer ERDDAP), 230 floats; Global Drifter Program 6-hourly QC tracks, 603 drifters; all deployed 2010 to 2024 in the four regions.

## Result
| | Argo floats (n = 230) | Surface drifters (n = 603) | Station-keeping node |
|---|---|---|---|
| Median distance from deployment, day 7 | 30 km | 94 km | 0 km (design target) |
| Median distance, day 30 | 86 km (76 to 100) | 273 km (247 to 302) | 0 km |
| Median distance, day 90 | 172 km (153 to 189) | 561 km (500 to 601) | 0 km |
| More than 100 km away at day 90 | 78% (72 to 84) | 97% (95 to 99) | 0% |
| More than 300 km away at day 90 | 21% (16 to 27) | 81% (76 to 85) | 0% |
| Mean share of a 183-day season inside a 6 by 8 degree box around the deployment point | 84% (80 to 87) | 29% (27 to 31) | 100% |

By region (median distance at day 90; mean season share in box):
- Gulf of Mexico: floats 164 km, 90%; drifters 540 km, 27%.
- Caribbean: floats 161 km, 86%; drifters 680 km, 19%.
- Mid-Atlantic Bight (Gulf Stream influence): floats 518 km, 45%; drifters 866 km, 27%. Float n = 20, at the precision gate.
- Southern California Bight: floats 155 km, 76%; drifters 465 km, 41%. Float n = 21.

## Reading (stated precisely)
- **Surface drifters leave fast and far.** Within a month the median drifter is about 270 km from where it was placed, and drifters spend less than a third of a season inside a 6 by 8 degree box around their deployment point.
- **Argo floats drift more slowly** because they park at depth. Most stay inside a large 6 by 8 degree box for most of a season (84%), except where the Gulf Stream carries them off (Mid-Atlantic Bight, 45%).
- **At the scale that matters for a point of need, floats still leave.** Exp 3 found that the benefit of an in-water profile fades beyond about 100 km. After 90 days, 78% of floats are more than 100 km from where they were placed. A float keeps reporting from the region, but not from the point it was put to measure.
- The honest headline is therefore: "Drifting profilers wander off the point of need within weeks to months; surface drifters leave the region entirely; a station-keeping node is designed to stay." It is not true that Argo floats leave a large regional box quickly, except in the Gulf Stream.

## Implication for B2 (stated before B2 is run)
B2 replays real float trajectories inside the Exp 11 fields. Because floats mostly stay within a 6 by 8 degree box, the drift penalty for a 16-node field may be modest in the Gulf and Caribbean and larger at Cape Hatteras. B2's frozen rule is unchanged; this is an expectation, recorded so it cannot be adjusted after the fact.

## Limitations
- 23% of drifters stopped reporting before day 30 and 40% before day 90; their distances at those days are missing, not imputed. Drifters that stop early are often those caught in strong flows or on coasts, so the medians may understate drift.
- Float positions come only from cycles that reached 100 dbar (about every 10 days), interpolated in time for the box measure; gaps over 30 days count as not reporting (D3).
- The station-keeping column is a design target, not a measured ATLANTEON result.
- Mid-Atlantic Bight and Southern California float results rest on 20 and 21 floats.

Evidence class: MEASURED (station-keeping column: DESIGN TARGET).
