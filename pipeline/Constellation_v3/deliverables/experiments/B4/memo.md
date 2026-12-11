# B4. Decision skill: RI-favourable ocean (secondary, no pass or fail rule)

Pre-registration: work/PREREGISTRATION_v3.md, B4. Code: code/exp_b4.py. Part (b) on B3 not run (D10).

## Result
On the 257 verification profiles (17 entries), with RI-favourable defined as TCHP at least 50 kJ/cm2 and 26 C isotherm at least 50 m (0 to 150 m), the Heidke skill score was 0.68 for the operational analysis, 0.69 with 16 station-keeping nodes and 0.70 with 16 drifting floats (20 draws). Differences: station keeping minus operational +0.01 (95% interval -0.18 to +0.17); station keeping minus drifting 0.00 (-0.05 to +0.06). Hit rate rose from 81% to 90% with the field; false alarms rose from 2% to 8%.

## Reading
No decision-skill gain was shown. 71% of verification points were RI-favourable in the truth, so the threshold was already crossed in most places and the operational analysis already classified well. The error reductions in B2 and Exp 11 occur mostly below the 26 C isotherm, where this binary threshold does not look. Reported as found.

## Limitations
Binary threshold on a model truth; one profile flagged as a TCHP lower bound (T at 150 m above 26 C).

Evidence class: SIMULATED nodes, MODELED truth.
