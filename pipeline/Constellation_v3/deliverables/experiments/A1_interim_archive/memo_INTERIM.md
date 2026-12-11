# A1. The hurricane blind spot (DESCRIPTIVE, MEASURED): INTERIM

**Status: INTERIM, UPPER BOUND.** Argo and IOOS glider profiles only. Under the frozen completeness rule this is not the A1 result until World Ocean Database casts (ship CTD, XBT including aircraft-dropped AXBT, moorings, other gliders) are added. Do not quote in external material yet.

Pre-registration: work/PREREGISTRATION_v3.md, A1 (frozen 2026-10-29T22:04Z). No deviations. Code: code/exp_a1.py. Data: IBTrACS v04r01 (5,706 six-hourly track points at depression strength or stronger, 274 storms, 91 rapid-intensification onsets, 2010 to 2024); Argo profiles reaching 100 dbar (335,619); IOOS Glider DAC profiles reaching 100 m (654,289 from 799 deployments, fetched 2026-10-29).

## Interim result (Argo and gliders only)
- **Primary:** 97.2% of track points had no profile within 50 km in the prior 48 hours (storm-cluster 95% interval 96.7 to 97.7%).
- **Co-primary:** **0 of 91 rapid-intensification onsets** had one (100% blind). The nearest profile was a median 289 km away; 4 of 91 had one within 100 km.
- Sensitivity: 100 km radius 90.3% blind (RI onsets 94.5%); 25 km 99.2%; 24 h window 98.4%; 72 h window 96.1%.
- By region: Gulf of Mexico 94.7%, Caribbean 96.9%, Main Development Region 97.7%, Western Atlantic and US East Coast 97.5%. No year below 94.9%.
- Sources: Argo covered 2.1% of track points, IOOS gliders 0.6%.
- Satellite contrast: gap-filled satellite sea-surface temperature exists at 100% of points, surface only (PUBLISHED-DERIVED).

## Checks done
- A brute-force recomputation on 300 random track points agreed with the code on every point.
- Hurricane Fiona 2022 shows as covered near Puerto Rico (18 September), where the hurricane gliders used in v2 Exp 4B were operating.

## What could change when the World Ocean Database is added
Aircraft-dropped AXBTs are released in and around storms during reconnaissance flights, so they target exactly these points. Adding them, and ship CTDs, will lower the blind share, possibly noticeably for rapid-intensification onsets. The final headline waits for that.

## Limitations (final memo will repeat)
- Archived, quality-controlled data are used; some real-time data that reached forecasters (for example on the GTS) may not be archived, and archives can include data that arrived too late to be used.
- Best-track positions are post-season reconstructions.
- "Within 50 km in the prior 48 hours" is a coverage test, not a test of whether the profile was assimilated or useful.

Evidence class: MEASURED (profile positions and times) against PUBLISHED-DERIVED tracks.
