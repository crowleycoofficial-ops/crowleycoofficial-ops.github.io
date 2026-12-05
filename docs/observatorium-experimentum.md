# EXPERIMENTUM — independent synthetic metrology benchmark

HERMENEUTICA PR 132 merged: 144 tests passed and the real abstract-based reading proposal was replayed. Its proposal SHA-256 is 736faa6dbe6baefd1fd8edc04f5e44ac7da1e51ed81d1bdd9e993b45cead053c. The new benchmark is motivated by this reading, not a reconstruction of its scientific workbook. No source workbook has been downloaded or executed.

## Model / modèle

Linear scalar measurement y = a*x + b*z. Inputs in arbitrary consistent units, jointly Gaussian with known standard uncertainties and correlation rho. Exact variance = (a ux)^2 + (b uz)^2 + 2 a b rho ux uz. Sensitivity coefficients dy/dx = a, dy/dz = b. Reference: NIST TN 1297, Appendix A, https://www.nist.gov/pml/nist-technical-note-1297/nist-tn-1297-appendix-law-propagation-uncertainty ; JCGM 100:2008, https://doi.org/10.59161/JCGM100-2008E . For this linear model the variance formula is exact under stated finite-moment assumptions; Gaussian sampling is a separate numerical check, not an independent experiment.

Six authored synthetic cases with exact decimal input and expected mean/variance: independent, positive and negative correlation, weighted difference, perfect cancellation, zero uncertainty. Rational arithmetic, floating-point factorized variance, finite-difference sensitivity, seeded Monte Carlo (20,000 draws each). Predetermined checks per case: exact mean/variance; float mean/variance (relative 1e-12, absolute 1e-10); derivative agreement (relative 1e-8, absolute 1e-7); simulated mean within five standard errors (floor 1e-9) and simulated standard deviation within 3% (floor 1e-9). These are engineering test thresholds, not universal confidence intervals. Fixed seed and Python runtime recorded. Cross-runtime bit-for-bit equivalence is not claimed. A failed check is preserved and returns nonzero. No tuning to observed outputs.

## Run

```sh
python3 scripts/observatorium_experimentum.py --dataset data/observatorium/experimentum-metrology-v1.json --output /tmp/experimentum
```

Report and dataset hashes, raw-byte file manifest, per-case residuals and sensitivity, all 48 planned checks, explicitly unreviewed output. Twelve new tests; 156 total expected. Workflow on PR/manual only, no scheduled sampling and no deployment to the public site.

## Limitations

This verifies the implementation of a deliberately small linear reference model, not the Talanta article, its spreadsheets, method-validation data, nonlinear measurement models or actual laboratory uncertainty. No physical experiment, calibration or certification. The three numerical paths share assumptions, and cannot establish scientific truth by agreement alone. Future real reproduction needs lawful access to the workbook, an independently specified calculation and documented input/output comparisons. Do not equate simulation with physical validation.
