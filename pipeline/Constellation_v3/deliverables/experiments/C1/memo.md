# C1. Cost-effectiveness (NON-INFERIORITY AT LOWER COST, MODELED economics)

Pre-registration: work/PREREGISTRATION_v3_P34.md, C1 (frozen 2026-12-10T03:58Z, before the B2 output was opened). Deviation D9 (clarifications before any C1 number). Code: code/exp_c1.py. Cost inputs with sources: C1_cost_inputs.csv.

## Result (one 6 by 8 degree field, one 183-day season, matching a 16-node station-keeping swath: 30.5% lower error than the operational analysis)
| Alternative | Performance at 16 units | Cost relative to ATLANTEON, worst case for ATLANTEON / central | Lower cost at equal performance? |
|---|---|---|---|
| 16 gliders holding station | 30.5% (same as swath) | 3.7x / 10.8x | Yes, in both cases |
| 16 Argo-type floats (drift) | 9.3% | not reached at 16 or 36 floats | Performance not reached |
| Floats re-seeded every 30 days | 9.6% (36 floats: 23.5%) | not reached | Performance not reached |
| Aircraft ALAMO drops, one sortie per storm (on time) | 30.5% at that storm only | 0.9x / 1.3x | No in the worst case; yes in central |
| Ship CTD survey, one per storm | 30.5% at that storm only | 0.1x / 0.2x | No (cheaper per season) |

ATLANTEON swath cost per season: about $0.18M to $0.50M (16 nodes at $11,000 to $25,000 plus 2.9 vessel days at $3,000 to $35,000). Sensitivities: gliders amortised over 3 seasons are still 1.6x in the worst case; two ATLANTEON deployments per season still leave gliders 3.1x; a glider day-rate of $1,200 gives 19.8x (central).

## Reading
- For persistent regional awareness, the node swath is the low-cost way to the 30.5% gain: gliders cost several times more for the same result, and drifting floats never reach it.
- Storm-triggered options (one ship survey or one aircraft sortie per storm) can cost less per season, but they give one snapshot per storm, only if deployed on time (A2: 62.5% of rapid intensifications began within 48 hours of the first advisory), and nothing between storms (A3: a sparse schedule never registers about two thirds of rapid upper-ocean events). That value is not priced here.

## Limitations
- ATLANTEON node price is a PLANNING TARGET from the company's market model, not a validated cost; endurance of a full season is a design target.
- Several cost sources are dated (2006 to 2011) and used as published. AXBT not costed (no current public unit price). Flight-hour cost uses the low cited value for both bounds, which favours aircraft.
- Ownership costs are counted for one season (except the glider sensitivity).

Evidence class: MODELED economics; performance SIMULATED.
