# A3. What a 10-day cycle misses (DESCRIPTIVE plus paired comparison, MEASURED)

Pre-registration: work/PREREGISTRATION_v3.md, A3 (frozen 2026-10-29T22:04Z). Deviations: D4 (clarifications before any value was read), D5 (exploratory analysis added after the primary result). Code: code/exp_a3.py (primary), code/exp_a3_x1.py (exploratory). Data: PIRATA daily temperature, 8 northern tropical Atlantic moorings (4N23W, 4N38W, 8N38W, 12N23W, 12N38W, 15N38W, 20N38W, 21N23W), June to November, 2000 to 2024: 120 eligible mooring-seasons, 307 events (33 rapid surface coolings of at least 1 C within 3 days, 274 mixed-layer deepenings of at least 20 m within 3 days), in 67 mooring-seasons that had at least one event.

## Pre-registered result
| Schedule | Events caught (frozen rule) |
|---|---|
| Every 10 days (Argo-like) | **1.1%** (0.6 to 1.6) |
| Every 5 days (glider revisit) | 26.3% (23.4 to 28.9) |
| Every 3 days (sensitivity) | 51.8% (47.8 to 55.2) |
| Daily (what a station-keeping node allows) | 100% by construction |

Paired difference daily minus 10-day: 98.9 points (98.4 to 99.4). Precision gate met (120 mooring-seasons, 307 events).

**Important caveat.** The frozen catch rule needs a sample within 3 days before onset and another no later than 2 days after the event ends. Since events last at most 3 days, the two samples can be at most 8 days apart, so a 10-day schedule can almost never satisfy it. The 1.1% figure is therefore mostly a consequence of how "caught" was defined, not a discovery. It is reported because it was pre-registered, but it should not be quoted on its own.

## Exploratory result (post hoc, D5; label as exploratory wherever used)
Question: between the two scheduled samples that bracket an event, does the change show up at all?
| Schedule | Event visible at all | Mean delay after the event ends |
|---|---|---|
| Every 10 days | **31%** (27 to 35) | 4.5 days |
| Every 5 days | 39% (35 to 43) | 2.0 days |
| Every 3 days | 51% (47 to 54) | 1.0 day |

For surface coolings of at least 1 C: visible to a 10-day schedule 54% of the time (42 to 67%, 33 events). For mixed-layer deepenings: 29%. Most short mixing events restratify before the next 10-day sample, so a sparse schedule never sees them.

## Reading
At fixed points in the tropical Atlantic during hurricane season, about **two thirds of rapid upper-ocean events leave no trace in an every-10-days record** (exploratory measure). When they do show up, they show up days late. Sampling frequency at a fixed point is what captures them. That is the physical case for persistent, frequent profiling at a fixed station, which a station-keeping node is designed to provide.

Suggested sanctioned wording: "At eight tropical Atlantic moorings, a 10-day sampling schedule would never have registered about two thirds of rapid upper-ocean cooling and mixing events (exploratory analysis of 307 measured events)."

## Limitations
- Moorings sit at fixed points in the open tropical Atlantic, not in the Gulf of Mexico or near the US coast.
- Mixed-layer depth from moored sensors spaced 10 to 20 m apart is coarse; mixing events dominate the count (274 of 307) and a 20 m threshold is about one sensor spacing. Coolings (33) are the cleaner measure.
- Daily means smooth sub-daily events, so daily sampling is the truth here by construction.
- PIRATA quality flags 1 to 3 used (D4).
- The exploratory measure was chosen after seeing the primary result.

Evidence class: MEASURED.
