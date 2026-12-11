# Constellation v3 pre-registration: Pillars 1 and 2 (FROZEN)

**Status:** drafted 2026-10-29T21:45Z, reviewed by Greg (decisions below), frozen 2026-10-29T22:04Z. Any later change is a logged deviation. Pillars 3 and 4 (C1, C2, D1, D2) will be added and frozen separately before Phase 2 and Phase 3 analysis starts.

**What has been looked at before writing this.** IBTrACS v04r01 North Atlantic was opened only to count storms, 6-hourly track points and rapid-intensification (RI) episodes for the power checks (counts below). No subsurface data, no lead times, no landfall times, no drift distances and no analysis errors have been computed. Prior knowledge disclosed: all v2 results (Exps 1 to 11), the October 2026 study, and the published ALAMO deployment accounts cited under A2.

## Program-wide rules (apply to every experiment below)
- **Seed** 20261029. **Bootstrap** 2,000 resamples, 95% percentile intervals, resampling whole storms, moorings, assets (floats or drifters), glider deployments or storm-field entries, never individual points.
- **Evidence labels:** every number carries one of MEASURED, PUBLISHED-DERIVED, MODELED, SIMULATED.
- **Success forms:** SUPERIORITY (at least 10% better and the interval excludes zero); NON-INFERIORITY AT LOWER COST (within a pre-set margin of the gold standard while costing less); DESCRIPTIVE (measurement of a real-world gap, with a pre-set precision target). Each experiment names its form below.
- **Verdict words** for superiority endpoints, as v2: IMPROVEMENT ESTABLISHED (at least 10% better, interval excludes zero); SUBSTANTIAL (established and at least 25%); WORSE (interval entirely on the wrong side of zero); otherwise NO ESTABLISHED IMPROVEMENT.
- **Deviations** are logged in this file with a UTC timestamp, the reason, and whether results had been seen.
- **Claim limits:** no hardware performance, no endurance beyond "months" as a design target, no revenue or agreements, no forecast-improvement claims, no submarine or counter-UUV claims. Published links from better ocean analysis to better forecasts are cited as published, never as our result.
- **Common definitions.**
  - *Track point:* an IBTrACS `main` track record at 00, 06, 12 or 18 UTC with `USA_STATUS` in {TD, TS, HU, SD, SS}.
  - *RI onset:* a track point where the USA_WIND 24 hours later is at least 30 kt higher (NHC definition), and the previous track point was not itself an RI point. Each storm can have several RI episodes.
  - *Subsurface profile:* a profile with valid temperature at 100 m (or 100 dbar) or deeper, from Argo, IOOS Glider DAC gliders, or World Ocean Database CTD, XBT (including AXBT), glider (GLD), profiling float (PFL) and moored buoy (MRB) casts. Duplicates across sources (within 1 hour and 5 km) count once.
  - *Distance:* great-circle (haversine, Earth radius 6,371 km).

---

# Pillar 1: the gap

## A1. The hurricane blind spot (DESCRIPTIVE, MEASURED)

**Question.** For Atlantic tropical cyclones 2010 to 2024, what share of track points, and of RI onsets, had any real subsurface profile within 50 km in the 48 hours before?

**Data.** IBTrACS v04r01 NA (in hand). Argo (Ifremer ERDDAP, profiles with data between 95 and 110 dbar, position_qc 1, 2, 5 or 8). IOOS Glider DAC (profile positions and times reaching 100 m). World Ocean Database (CTD, XBT, GLD, PFL, MRB casts reaching 100 m).

**Endpoints.**
- **Primary:** share of track points with no subsurface profile within 50 km in the prior 48 hours (the blind-spot share), pooled over all track points, storm-cluster bootstrap interval.
- **Co-primary:** the same share for RI onsets.
- **Secondary:** by year; by region (Gulf of Mexico west of 80 W and north of 18 N; Caribbean 9 to 22 N, 88 to 60 W outside the Gulf; Main Development Region 8 to 20 N, 60 to 20 W; Western Atlantic and US East Coast, the remainder north of 20 N and west of 50 W; other); sensitivity radii 25 and 100 km and windows 24 and 72 hours; share by instrument type.
- **Satellite contrast:** satellite SST analyses (for example MUR) provide a gap-filled surface value at every track point by construction. Shown as 100% surface availability, labelled PUBLISHED-DERIVED, to make the surface-versus-interior contrast. No new satellite data are needed.

**Rules fixed in advance.** Land-falling and over-land points are included (they are part of the track); a secondary result restricts to points over water (IBTrACS `DIST2LAND` greater than 0). Profiles after the track point time do not count.

**Completeness rule.** If World Ocean Database casts cannot be obtained, the result is reported as "Argo and glider coverage only, an upper bound on the blind spot" and is not presented as total coverage.

**Power / precision check.** 2010 to 2024: 278 storms, 8,167 six-hourly records (5,499 with tropical-storm nature), 96 RI episodes in 78 storms. Treating storms as the effective sample, a share near 50% has a 95% half-width of about 6 points for track points and about 10 points for RI onsets. Precision target: half-width at most 10 points for the primary and at most 12 points for RI onsets. Both targets are met by the sample size.

## A2. Too late to insert (DESCRIPTIVE, PUBLISHED-DERIVED from IBTrACS)

**Question.** For storms 2000 to 2024, how many hours passed from the first advisory to RI onset and to landfall? What share had less than 48 hours?

**Definitions.**
- *First advisory (proxy):* the first track point with `USA_STATUS` in {TD, TS, HU, SD, SS}. IBTrACS does not carry advisory issue times; best-track genesis is a post-season reconstruction and advisories for potential tropical cyclones (since 2017) can begin earlier. The proxy is labelled as such. If NHC advisory archive times can be obtained in Phase 1, they are used as a sensitivity analysis, not a replacement.
- *First RI onset* per storm, as defined above.
- *First landfall:* the first track point at or after the first advisory with IBTrACS `LANDFALL` equal to 0 (landfall within the next 6 hours) or `DIST2LAND` equal to 0. Storms that never make landfall are excluded from the landfall endpoint and counted.

**Endpoints.**
- **Primary:** share of storms with RI whose first RI onset came less than 48 hours after the first advisory.
- **Co-primary:** share of landfalling storms whose first landfall came less than 48 hours after the first advisory.
- **Secondary:** distributions (median, quartiles) of both lead times; shares under 24 and 72 hours; landfalls on the US mainland only (from IBTrACS positions); 2000 to 2012 versus 2013 to 2024.

**Cited lead time.** Targeted air deployments of profiling floats have been made about 24 hours (Hurricane Teddy 2020, about 450 km ahead) to 36 hours ahead of storm passage (published ALAMO accounts; Davis et al., OSM 2022; Jayne, Reservist, 2018). These justify 48 hours as a generous realistic ceiling for a targeted deployment (it allows time to decide, load and fly). The 48-hour threshold is fixed here.

**Precision check.** 2000 to 2024: 451 storms, 414 reaching 34 kt. The number of storms with RI and of landfalling storms is counted in Phase 1 before lead times are computed; if either is under 60, the half-width for that endpoint is reported as the precision achieved. Expected half-widths 5 to 9 points.

## A3. What a 10-day cycle misses (DESCRIPTIVE plus paired comparison, MEASURED)

**Question.** In real long, fixed-point records of upper-ocean temperature, what share of significant events does each sampling schedule catch: Argo-like (one profile every 10 days), glider-revisit-like (every 5 days), or daily (what a station-keeping node allows)?

**Data.** Daily subsurface temperature from fixed moorings in the tropical and subtropical Atlantic: PIRATA (all northern-hemisphere sites with at least 1 year of daily data at 1 or 10 m and at least four depths to 120 m or deeper), NTAS (15 N, 51 W) and any NDBC station with comparable subsurface temperature. Unit: mooring-year (June to November, the hurricane season). The station list is fixed from metadata (record lengths) before any temperature values are read.

**Events (defined from the full daily record, the truth).**
- *Cooling event:* the temperature at the shallowest level at or above 10 m drops by at least 1.0 C over at most 3 days (daily means).
- *Mixing event:* mixed-layer depth deepens by at least 20 m over at most 3 days. Mixed-layer depth is the depth where temperature first falls 0.2 C below the 10 m value (de Boyer Montegut et al. 2004), linearly interpolated between sensors.
- Events closer than 5 days to each other are merged into one. The event window runs from onset (the start of the qualifying drop) to the end of the drop.

**Catch rule.** A schedule catches an event if it has one sample in the 3 days before onset (or at onset) and one sample inside the window or within 2 days after it ends, and the change between those two samples meets the same threshold. Each schedule is evaluated at every possible phase offset (10 offsets for 10-day, 5 for 5-day) and the catch share is averaged across offsets.

**Endpoints.**
- **Primary:** event catch share, daily versus 10-day, pooled over both event types, mooring-year cluster bootstrap. Paired difference with interval.
- **Secondary:** each event type separately; 5-day schedule; catch share by event size.

**Power / precision check.** Effect of interest: a catch-share difference of 30 points or more. If events are about 50% caught at 10 days and about 100% daily, 10 mooring-years with 3 or more events each give a half-width under 15 points. Gate: at least 8 mooring-years and 30 events in total; below that the result is reported descriptively with the precision achieved.

## B1. Drift versus hold, measured (DESCRIPTIVE, MEASURED)

**Question.** Argo floats and Global Drifter Program drifters deployed in four regions: how far are they from their deployment point after 7, 30 and 90 days, and what share of a 183-day hurricane season does each spend inside a 6 by 8 degree box centred on its deployment point?

**Regions (deployment point inside).** Gulf of Mexico (18 to 31 N, 98 to 80 W); Caribbean (9 to 22 N, 88 to 60 W, outside the Gulf box); Mid-Atlantic Bight (35 to 42 N, 77 to 69 W); Southern California Bight (31 to 35 N, 121 to 116.5 W). Deployments 2010 to 2024.

**Data and definitions.**
- *Drifters:* GDP 6-hour interpolated QC product (6-hourly is enough to resolve 7, 30 and 90-day displacement; the hourly product adds volume, not information, for these endpoints). Deployment point is the drifter's first record; drifters whose first record falls in the first 6 hours of 2010 are excluded (already deployed).
- *Floats:* Argo cycle positions from the A1 and Southern California files (profiles reaching 100 dbar). Deployment point is the first such cycle. Positions between cycles are linearly interpolated in time.
- *Distance at day d:* great-circle distance from the deployment point to the position nearest in time to day d, within 1 day for drifters and 6 days for floats; otherwise missing.
- *Time in box:* share of days 0 to 183 with the asset inside the box. Days after the asset stops reporting count as outside (it is no longer providing data at the point of need). Sensitivity: alive days only.

**Endpoints.** Median distance at 7, 30 and 90 days by region and asset type; share of assets more than 100 km and more than 300 km away at 30 and 90 days; median time-in-box share. Intervals by asset-cluster bootstrap. Station-keeping reference: 0 km by design (a design target, not a measured result).

**Precision check.** Asset counts per region are counted from metadata before any distance is computed. Gate: at least 20 assets per region and type for a reported regional figure; smaller groups are pooled with the label "n under 20".

---

# Pillar 2: point of need

## B2. Drift versus hold, analysis impact (SUPERIORITY, SIMULATED on the Exp 11 framework)

**Question.** In the Exp 11 fields, how much better is a station-keeping field than the same number of drifting profilers that start at the same points and drift along real float tracks?

**Set-up (Exp 11 unchanged except node positions).** The 17 Exp 11 storm-field entries plus 2024 entries added under Decision 1; background (GOFS 3.1 at T0), truth (GLORYS12V1 at T0), OI operator (150 km, ratio 0.01, up to 12 nodes within 450 km), verification cells and 20 to 150 m depths. Fields active 15 May to 15 November.

**Arms.**
- HOLD16, HOLD36: Exp 11 FIELD16 and FIELD36 (nodes at the grid points).
- DRIFT16, DRIFT36: each node starts at its grid point on 15 May and is displaced by a real Argo float trajectory drawn from B1 floats deployed in the same region (R2 Gulf, R3 Mid-Atlantic Bight and Cape Hatteras, using B1 Mid-Atlantic Bight floats plus Gulf Stream floats deployed 33 to 39 N, 76 to 68 W; RC Caribbean). The trajectory is used as a displacement in kilometres from its own deployment point and time, so day 0 of the trajectory is 15 May. Trajectories are drawn from floats deployed in April to July of any year 2010 to 2024 (season matching). Node position at T0 is the start point plus the displacement at (T0 minus 15 May). If a trajectory ends before T0, it is continued with another pool trajectory whose deployment point is nearest (within 100 km) to the end point; if none, the node is lost and counted as lost.
- A drifting node observes the full 20 to 150 m profile at its T0 position, under the same validity rule as Exp 11 (inside the storm files, both models valid).
- 50 random draws of trajectories to nodes (seeded); each entry's DRIFT RMSE is the mean over draws.

**Endpoints.**
- **Primary:** pooled 20 to 150 m RMSE, HOLD16 versus DRIFT16, all entries, storm-entry cluster bootstrap. Rule: SUPERIORITY (HOLD at least 10% lower and interval excludes zero).
- **Secondary:** HOLD36 versus DRIFT36; GDP surface-drifter trajectories instead of floats; a re-seeded drift arm (drifting nodes redeployed at the grid points every 30 days, a best case for drifting at higher operating cost); per field; share of drifting nodes still inside the field box at T0.

**Power check (honest).** The unit is the storm-field entry (17). Using the v2 Exp 11 entry-level spread of the relative difference between two field arms (FIELD36 versus FIELD16: SD 0.32) as the proxy for HOLD versus DRIFT, the standard error of the mean relative difference is about 0.077, so the minimum detectable effect at 80% power is about 22%. A true 10% advantage would probably return NO ESTABLISHED IMPROVEMENT. Drift effects should be larger than 10% where currents carry nodes out of the box (Loop Current, Gulf Stream), but that is a hypothesis. See decision point 1 for Greg.

## B3. Real-truth check: gliders as stand-in nodes (SUPERIORITY, truth MEASURED)

**Question.** Against real held-out glider profiles, does the operational analysis improve when corrected with the other real in-water profiles nearby? Real gliders stand in for ATLANTEON nodes. This is stated plainly in every output.

**Data.** IOOS Glider DAC profiles, 1 June to 30 November, 2019 to 2024 (GOFS 3.1 expt_93.0 is available from December 2018), inside 15 to 40 N, 98 to 60 W (Gulf, Caribbean, US East Coast). Argo profiles from A1 as additional nearby data. HYCOM GOFS 3.1 expt_93.0 temperature (HYCOM NCSS), downloaded in Greg's browser.

**Design.**
- *Truth:* each held-out glider's profiles, averaged to one profile per glider per UTC day (to limit autocorrelation), on 20 to 150 m at 10 m.
- *Baseline:* GOFS analysis valid 24 hours before the truth time, interpolated to the profile position (age-24h, as the October study). Sensitivity: 48 hours.
- *Corrected:* the same lagged analysis plus an OI correction (Exp 11 operator: 150 km, ratio 0.01, up to 12 profiles within 450 km) using every other real profile (other gliders and Argo) from the 48 hours before the truth time. The held-out glider's own profiles are never used (leave-one-glider-out).
- Truth days with no other profile within 450 km in the prior 48 hours are counted and excluded from the primary (the correction is identically zero there); they enter the "coverage" secondary.

**Endpoints.**
- **Primary:** pooled RMSE, corrected versus baseline, over all eligible truth days, glider-deployment cluster bootstrap. Rule: SUPERIORITY.
- **Secondary:** gain versus distance to the nearest other profile (bins 0 to 25, 25 to 50, 50 to 100, 100 to 200, 200 to 450 km), which feeds node spacing; by region; 48-hour lag; the unlagged analysis at the truth time as an upper-bound baseline (it may already contain the held-out glider, so it is reported only as context).

**Known limits stated in advance.** The lagged baseline is harder for the analysis than a real-time nowcast; that is the price of keeping the truth independent. The nearby real profiles may themselves be assimilated in later analyses; that does not matter because only the lagged analysis is used.

**Power check.** Unit: glider deployment. The number of eligible deployments is counted from the glider catalogue and profile positions only (no HYCOM values) before freezing the analysis code. Using the v2 Exp 3 gain as a guide (37% versus climatology, a much weaker baseline) and an assumed cluster SD of the relative difference of 0.40, 30 deployments give a minimum detectable effect of about 20% and 60 give about 14%. Gate: if fewer than 30 eligible deployments, B3 is reported with the minimum detectable effect stated next to the result. A modest result is reported as is.

## B4. Decision skill (secondary, pre-registered, SIMULATED for Exp 11 and MEASURED truth for B3)

**Question.** Does the field improve the classification of RI-favourable ocean?

**Definition.** A cell or truth day is RI-favourable if tropical-cyclone heat potential is at least 50 kJ/cm2 and the 26 C isotherm is at least 50 m deep. Both are computed from 0 to 150 m: the 0 to 20 m layer takes the 20 m value; TCHP integrates (T minus 26 C) over the layer where T exceeds 26 C, with density 1,025 kg/m3 and heat capacity 4,000 J/(kg K). Because the profile stops at 150 m, TCHP is a lower bound where T(150 m) exceeds 26 C; such cells are flagged.

**Endpoints.** Hit rate, false-alarm ratio and Heidke skill score against truth, for (a) Exp 11 FIELD16 versus GOFS and HOLD16 versus DRIFT16, and (b) B3 corrected versus baseline. Difference in Heidke score with entry or deployment cluster bootstrap intervals. No pass or fail rule; reported as secondary.

---

## Decisions (Greg, 2026-10-29T21:55Z, before any outcome data)
1. **B2 power: enlarge the sample.** Greg will register for a Copernicus Marine account (free) so GLORYS12 files can be added. B2 adds 2024-season storm-field entries in the same three fields, built with the October study's eligibility and verification rules, and uses all entries (2019 to 2024) for its primary endpoint. Exp 11's own result is unchanged (2019 to 2023, 17 entries). Availability of GOFS 3.1 expt_93.0 analyses for the 2024 season is checked in Phase 0 from file metadata; if it ends before a storm's T0, that storm is not added. Honest expectation: about 25 entries would bring the minimum detectable effect to about 18%, still above 10%. The detectable effect is stated beside the result whatever the final count. If the Copernicus login cannot be obtained at no cost, B2 runs on the 17 Exp 11 entries with the 22% figure stated.
2. **A3:** 5-day revisit is "glider-like"; 3 and 10 days are sensitivity checks.
3. **A1:** World Ocean Database casts are included.
4. **B3 lag:** 24 hours primary, 48 hours sensitivity.
5. **Data fetching:** files that need many requests (gliders, HYCOM subsets) are fetched through the browser on Greg's computer with his approval.

## Deviations
(none yet)

## Freeze
Frozen: 2026-10-29T22:04Z (Greg's go-ahead, 2026-10-29 22:03Z)
SHA-256 of this file as frozen: recorded in work/freeze_log.csv
