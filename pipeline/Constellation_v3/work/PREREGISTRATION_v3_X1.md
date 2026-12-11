# Constellation v3, follow-on X1: how far from station before the gain breaks (EXPLORATORY)

Written 2026-12-10, after the B2 result was seen, at Greg Knutson's request. Everything below is fixed before any X1 value is computed. Because the question was posed after B2, every X1 number is labelled EXPLORATORY and SIMULATED; it cannot change any B2 verdict.

**Question.** ATLANTEON's node design moves vertically and laterally (a triangle path that returns to station). How far can a node be from its station point when a storm passes before the gain over the Navy analysis falls away? Where does a drifting profiler, which moves steadily away from where it was placed, sit on the same curve?

**Framework (unchanged from B2 and v2 Exp 11).** The same 17 storm-field entries (2019 to 2023), the same verification profiles (20 to 150 m, 14 depths), GOFS 3.1 background at T0, GLORYS12V1 truth, optimal interpolation (Gaussian covariance, 150 km length scale, noise ratio 0.01, up to 12 nodes within 450 km). Station points = the 4 by 4 grid (16 nodes) of B2. A node whose position has no valid model value (land or water shallower than the depth) contributes nothing at that depth, as in B2.

**Arms (16 nodes; 50 random draws per arm per entry; random stream seed 20261029 + 7).**
1. RING_R: every node sits exactly R km from its station point in an independent random direction. R = 0, 5, 10, 25, 50, 75, 100, 150, 200 km. R = 0 is HOLD16 and must reproduce B2's HOLD16 error (check).
2. DISK_R: every node sits at an independent random point uniformly inside a disk of radius R around its station point (a node somewhere in its excursion when the storm arrives). Same R values except 0.
3. DRIFT_D: every node is moved by real Argo float trajectories (B2's float pool and chaining rule) for D days ending at T0, D = 5, 10, 20, 30, 45, 60, 90 days, plus FULL (from 15 May, which is B2's DRIFT16). The median distance of the nodes from their station points is recorded for each D.

**Metrics.** Pooled RMSE over all verification points. Gain retained G = (RMSE_GOFS minus RMSE_arm) / (RMSE_GOFS minus RMSE_HOLD16), so G = 1 for holding station and 0 for no sensors. 95% intervals from 2,000 bootstrap resamples of whole entries (seed 20261029), as in B2.

**Break points (descriptive, no pass or fail).** From the RING curve: R90, R75 and R50 = the distance at which G falls to 0.90, 0.75 and 0.50, by linear interpolation between tested radii (reported as "beyond 200 km" if never reached). Drift crossing: the shortest drift duration D whose median node distance exceeds R75, and the G of each DRIFT_D arm placed on the same distance axis.

**Reporting.** One figure (G against distance from station, RING and DISK curves with intervals, DRIFT_D points at their median distance), a table, a memo. Labels: SIMULATED nodes on MODELED ocean; drift trajectories MEASURED; EXPLORATORY. No hardware claim: the excursion a real ATLANTEON node makes on its triangle path is a design question, not measured here.
