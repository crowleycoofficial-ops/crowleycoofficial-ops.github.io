# GENERALISATIO — model validity on observed civil scientific reference data

EMPIRICA PR 140 merged: 168 tests and 6/6 NIST comparisons, report a3df4bce34261c70ee5f1cb17472f32e3bbb8ff4212cc687ec679c0eebf3de50. Its 20/20 repeat-series test achieved 88.608% lower holdout RMSE with a quadratic model on Pontius.

## Datasets and protocol

Pontius (40 load/deflection observations) from EMPIRICA. Norris (36 observed ozone-monitor measurements), original data transcribed from https://itl.nist.gov/div898/strd/lls/data/LINKS/DATA/Norris.dat on 2026-12-05. NIST description https://itl.nist.gov/div898/strd/lls/data/Norris.shtml and certified reference https://itl.nist.gov/div898/strd/lls/data/LINKS/v-Norris.shtml . The Norris response is the customer's measured ozone concentration; predictor is NIST's measurement. Numerical values in original scale. No new laboratory measurements.

Five polynomial degrees: 0 (mean baseline), 1, 2, 3, 5. Two predefined grouped five-fold protocols: interleaved distinct sorted x levels, or contiguous blocks of distinct sorted x levels. Identical numerical x values remain together. Nearby but unequal x values (notably Norris) may occur in different folds; this is not group-by-instrument or group-by-experiment. Per-fold training-only scaling to [-1,1], exact rational normal equations, predictions on held-out x groups. Report pooled RMSE, MAE, bias, max absolute residual, train/test gap, interpolation/extrapolation subsets and per-row residuals. Interleaved folds can contain edge extrapolation too. Range-normalized RMSE is descriptive only, calculated after fitting; it does not make the domains physically equivalent.

20 model/protocol/dataset comparisons, 100 fits, 760 held-out predictions across repeated evaluations (not independent observations). Five certified Norris numerical comparisons (two coefficients, residual standard deviation, R², SSE) at relative tolerance 1e-10. No tuning or selection based on test folds. Report status pass refers only to the reference comparisons, not generalization. No cross-dataset transfer of physical coefficients, no blind discovery, no independent lab or instrument validation. Exact rational arithmetic checks numerical correctness; it is not an empirical robustness guarantee. No universal extrapolation validity. No perturbation or condition-number study in this version. Twelve new tests; 180 cumulative expected.

Run: python3 scripts/observatorium_generalisatio.py --pontius data/observatorium/empirica-pontius-v1.json --norris data/observatorium/generalisatio-norris-v1.json --output /tmp/generalisatio

The CI report includes dataset and report digests, fold memberships and residuals. No automatic publication, collection expansion or production prediction service.
