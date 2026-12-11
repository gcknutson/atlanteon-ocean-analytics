# Constellation v3 pre-registration: Pillars 3 and 4 (FROZEN)

**Status:** FROZEN 2026-12-10T03:58Z (drafted 2026-10-29T22:30Z; node price, AXBT and flight-hour rows finalised 2026-12-10 before freezing). Seen before freezing: A1 (interim), A2, A3, B1 results; the B2 run had finished but its output had not been opened. C1 rules were not changed after any result. Program-wide rules, evidence labels, bootstrap settings and verdict words are those of PREREGISTRATION_v3.md (frozen 2026-10-29T22:04Z). This file is frozen separately, before any C1, C2, D1 or D2 analysis. Nothing in Pillars 3 or 4 has been computed. Already seen: A2 results (they do not feed these experiments).

---

# Pillar 3: scale and economics

## C1. Cost-effectiveness frontier (NON-INFERIORITY AT LOWER COST, MODELED economics)

**Question.** In a 6 by 8 degree field, what does each alternative cost per 90-day mission and per 183-day hurricane season to reach a given reduction in 20 to 150 m analysis error, compared with an ATLANTEON node swath?

**Performance inputs (from our own results, SIMULATED).** Error reduction versus the operational analysis as a function of profile count N in the field at analysis time: Exp 11 (FIELD16 30.5%, FIELD36 35.0%), the Exp 10 scaling curve (20, 320, 2,000 nodes), and B2 (HOLD versus DRIFT, re-seeded drift). A curve is fitted through these points (monotone piecewise-linear in log N); no extrapolation beyond the largest N measured.

**How each alternative delivers N profiles at analysis time (the modeling assumptions, fixed now).**
- *ATLANTEON swath:* N station-keeping nodes, months on station (design target), performance = HOLD curve.
- *Gliders:* N gliders holding virtual station; one glider counts as one profiling node (generous to gliders, which profile more often than needed here). Performance = HOLD curve.
- *Argo-type floats:* N floats deployed at season start; performance = DRIFT curve from B2 (they leave the field). Re-seeded variant: redeploy every 30 days.
- *Aircraft-deployed probes (AXBT or ALAMO):* N probes per sortie, dropped at the grid points, one sortie per storm threat (best case: on time and on target, which A2 shows is often not achievable). Performance = HOLD curve for that storm only. Cost counts one sortie per storm passage in the field (count from C2; where C2 is not run, the Exp 11 count of 17 entries over 5 seasons is used).
- *Ship CTD:* N stations occupied before each storm passage at a pre-set rate of 12 stations per ship-day in a 6 by 8 degree box (transit included at 10 knots). Performance = HOLD curve for that storm only.

**Cost inputs (each cited, low and high).** Values are 2026 US dollars where the source year is recent; older figures are used as published and flagged, not inflated.
| Item | Low | High | Source |
|---|---|---|---|
| ATLANTEON node (PLANNING TARGET, not validated) | $11,000 | $25,000 | ATLANTEON market model, Greg 2026-12-09: $25,000 early units falling to $11,000 at volume |
| ATLANTEON deployment vessel day (small charter to regional class) | $3,000 | $35,000 | Ocean News & Technology, May 2011 (small boat $3,000/day); Deep-Sea News 2011 (regional ship $25,000 to $35,000/day) |
| Glider unit | $100,000 | $300,000 | Ocean News & Technology, May 2011 ($100,000 in 2005); Beyond Tomorrow 2026 review ($150,000 to $300,000); Oregon State sole-source notice 2026 ($200,000 to $500,000 band, custom G3) |
| Glider operations | $1,200/day | $80,000/year | ONT 2011 (UNCW day rate); Beyond Tomorrow 2026 ($30,000 to $80,000 per glider-year) |
| Argo float, all-in | $20,000 | $40,000 | Argo FAQ, UCSD (about $20,000 each, about double with deployment and data) |
| ALAMO float | $20,000 | $20,000 | Navy SBIR topic N181-029 (about $20,000 with CTD) |
| AXBT probe | not cited | not cited | No current public unit price found (2026-12-10 search; the only figure found is a 1977 production estimate). Per the rule below, AXBT is reported qualitatively; the airborne option is costed with ALAMO floats |
| Aircraft flight hour | $6,000 | $6,000 | HFIP 2009 report (low bound after removing expendables). No higher public figure confirmed, so the low value is used for both bounds, which favours the aircraft option |
| Sortie length | 11 h | 11 h | US Air Force WC-130J fact sheet (average mission about 11 hours) |
| Ship day | $15,000 | $35,000 | Mail & Guardian 2006 citing Scripps ($15,000/day large vessel); Deep-Sea News 2011 |

Rules: every value used must appear in `C1_cost_inputs.csv` with source and access date. If a row is still "to be cited" when C1 runs, that alternative is reported without a cost number. Ownership costs are not depreciated beyond one season (conservative for gliders, which are reusable; this is stated beside the result, with a 3-season amortization sensitivity).

**Endpoints.**
- **Primary:** for each alternative, the cost ratio (alternative cost / ATLANTEON cost) to match the error reduction of a 16-node ATLANTEON swath over a 183-day season, under the pessimistic case (ATLANTEON high cost, alternative low cost) and the central case (midpoints).
- **Decision (non-inferiority at lower cost):** "ATLANTEON is lower cost at equal performance" against an alternative if, in the pessimistic case, the ratio exceeds 1 and the alternative's performance curve is not better than HOLD by more than 2 percentage points of error reduction (the non-inferiority margin) at the matched N. Performance uncertainty: entry-cluster bootstrap on the Exp 11 and B2 curves.
- **Output:** frontier chart (season cost vs error reduction, low to high bands), a 90-day mission version, and one-line statements of the form "same error reduction as X gliders at Y% of the cost".

## C2. Season-long replay: two constellations (DESCRIPTIVE, SIMULATED on Exp 11 machinery)

**Question.** If two persistent 16-node fields had been in place every Atlantic season 2019 to 2024, how many storm passages per season would they have seen, and with what average gain?

**Fields.** Primary pair: Gulf of Mexico (R2) and Caribbean (RC), as Exp 11. The Main Development Region field is not used (no storm files exist for it).

**Endpoints.** Storm-field entries per season (October eligibility and verification rules; 2019 to 2023 entries only, following deviation D6 of PREREGISTRATION_v3); per-season pooled RMSE reduction FIELD16 vs GOFS with entry-cluster bootstrap where a season has at least 3 entries; share of all eligible storms that passed through at least one field. Descriptive.

---

# Pillar 4: multi-object awareness (dual use)

Surface vessels and marine mammals only, from passive acoustic data. No submarine or UUV claims.

## D1. Vessels and whales: network continuity (DESCRIPTIVE, MEASURED)

**Data.** NOAA SanctSound vessel detection events (`noaaSanctSound_<site>_<deployment>_ships`, CoastWatch ERDDAP) and hourly whale presence products where available, at Channel Islands, Monterey Bay, Florida Keys and Gray's Reef. AIS from MarineCadastre (clipped by region and date with the AccessAIS tool). Site positions from each dataset's `geospatial_bounds`.

**Sampling (fixed from metadata only, before any detection is read).** Per sanctuary, the longest window in which at least 2 sites recorded at once; within it, up to 28 days (the first 28 complete days). Sanctuaries with no multi-site overlap are dropped and listed.

**Definitions.**
- *AIS passage:* one vessel's contiguous AIS track (gaps under 30 min) inside a box 30 km beyond the outermost sites, at least 30 min long.
- *Covered minute:* a passage minute during which the vessel is within 10 km of a site (sensitivity 5 and 20 km) and that site has a vessel detection event spanning that minute.
- *Acoustic-only event:* a vessel detection event at a site with no AIS position within 20 km of that site during the event.
- *Risk hour:* an hour with whale presence and vessel detection at the same site.

**Endpoints.**
- **Primary:** share of passage time covered, best single site versus all sites together (union), passage-cluster bootstrap, per sanctuary and pooled.
- **Secondary:** acoustic-only events, as a share of detection events (labelled: a vessel without AIS, or an AIS gap, or a detector false alarm; not separable here); risk hours per site and for the union; continuity (longest uncovered gap per passage).

**Precision gate.** At least 30 AIS passages per sanctuary for a reported sanctuary figure.

## D2. Cold Pool tracking (SUPERIORITY, truth MEASURED, sparse profilers SIMULATED by subsampling)

**Question.** In the Mid-Atlantic Bight, do sparse persistent bottom-to-surface profilers estimate bottom temperature (the Cold Pool) better than a satellite-based estimate and than the last seasonal ship survey?

**Region and season.** 38.5 to 41.5 N, 74.5 to 69.5 W, water depth 30 to 100 m (from the glider's maximum profile depth), June to September. Tuning years 2018 to 2020; test years 2021 to 2023.

**Truth (MEASURED).** Bottom temperature from real glider profiles (mean of the deepest 5 m of profiles that reach within 10 m of their deployment's local maximum depth), averaged to one value per glider per day per 10 km along-track segment.

**Arms.**
- *PROFILERS:* optimal interpolation of bottom temperature (Exp 11 operator form; length scale tuned on 2018 to 2020 only) from other real glider profiles in the previous 3 days, thinned to at most one profile per 25 km cell per day, which mimics a sparse fixed array. The held-out glider is never used.
- *SATELLITE:* linear regression of bottom temperature on same-day MUR SST and depth, fitted on 2018 to 2020 truth.
- *SHIP:* the most recent NOAA NEFSC survey bottom temperature within 30 km, persisted; if none within 60 days, the tuning-period monthly mean.

**Endpoints.** **Primary:** RMSE, PROFILERS versus SATELLITE, glider-deployment cluster bootstrap. Rule: SUPERIORITY. **Secondary:** PROFILERS versus SHIP; classification of Cold Pool presence (bottom temperature under 10 C) with Heidke skill score.

**Power check.** Counted from the glider catalogue before freezing the code: number of test-year MAB glider deployments with bottom-reaching profiles. Gate: at least 12 deployments; otherwise the minimum detectable effect is stated next to the result.

---

## Deviations
(none yet)

## Freeze
Frozen: 2026-12-10T03:58Z (Greg's go-ahead to run the program in two days, 2026-12-09 22:13 ET). SHA-256 in work/freeze_log.csv.
