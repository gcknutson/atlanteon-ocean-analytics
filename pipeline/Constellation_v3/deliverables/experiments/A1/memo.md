# A1: the hurricane blind spot (FINAL)

**Question (pre-registered).** How often did an Atlantic hurricane track point (2010 to 2024) have a subsurface temperature profile reaching 100 m within 50 km in the prior 48 hours?

**Data.** IBTrACS v04r01 six-hourly track points for hurricanes (5,706 points, 274 storms, 91 rapid-intensification onsets). Profiles: Argo GDAC, IOOS Glider DAC, and the World Ocean Database (recent additions plus the full main release, WODselect request ocldb1796873411: CTD, XBT including aircraft AXBT, glider, profiling float and moored buoy casts with an accepted temperature at 100 m or deeper). Duplicates across sources within 1 h and 5 km count once (D11), leaving 1,310,915 profiles.

**Result (MEASURED, FINAL).**
- 94.6% of track points were blind (95% CI 93.5 to 95.6; 2,000 storm bootstraps).
- All 91 rapid-intensification onsets were blind (100%), also at 24 and 72 h and at 25 km; at 100 km, 91.2% of onsets.
- Track points at 100 km: 85.5% blind; at 25 km: 98.4%; over water only: 94.2%.
- By region: Gulf of Mexico 92.0%, Caribbean 91.3%, Main Development Region 95.8%, Western Atlantic and US East Coast 94.2%.
- Coverage by source (share of track points with at least one profile from it): WOD XBT/AXBT 2.4%, Argo 2.1%, IOOS gliders 0.6%, WOD moored buoys 0.2%, WOD profiling floats 0.1%, WOD gliders 0.07%, WOD CTD 0.02%.

**Change from the interim.** The interim (WOD recent additions only) gave 97.2%. The main release added mostly aircraft-dropped and ship XBT/AXBT probes, whose coverage rose from 0.09% to 2.4% of track points. Adding data could only lower the share; it fell 2.6 points. Rapid-intensification onsets stayed fully blind.

**Reading.** About one track point in twenty had a subsurface profile nearby, most often from probes dropped during storm reconnaissance; none of the 91 onsets did. The gap is real at the moments that matter most.

**Limits.** Profiles must reach 100 m; shallower aircraft probes are not counted. Satellite sea-surface temperature is available everywhere but does not measure the subsurface.
