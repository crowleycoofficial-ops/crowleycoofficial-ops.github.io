# CAUSALITAS — exact educational causal counterexamples

INCERTITUDO PR 145 passed four workflows; 204 tests and 1000 bootstrap samples. Upstream PR 143 remains blocked by site validation. This stacked PR changes no site configuration.

Five fixed binary structural models and exact rational enumeration of independent exogenous bits. Graph order validation, observation versus do-intervention (replace endogenous equation), adjustment with explicit support checks, selection on a collider, observational equivalence of two causal structures, controlled direct effect and same-exogenous-state counterfactual. No executable expressions loaded from external data. Models are synthetic mathematical counterexamples, not calibrated real systems. The two observationally equivalent models have the same joint X,Y distribution but different effects under intervention. A latent common cause cannot be resolved from that marginal distribution alone. Adjustment is shown only in a specified valid graph and a positivity failure example; not a universal adjustment-set finder or causal discovery algorithm. Conditioning on a selected collider introduces an association despite zero causal effect. Counterfactuals rely on the stipulated structural equations; no inference of individual real-world outcomes.

14 predetermined exact checks; 12 new tests, 216 cumulative expected. Fixed models have no sampling uncertainty; any real causal application would require explicit identification assumptions, defensible experimental or observational design, adequate support, uncertainty and external validation. No real-world interventions, collection expansion, targeting, deployment or publication. The report remains unreviewed and records SHA-256 and runtime.

Reference: Cinelli, Forney and Pearl, A Crash Course in Good and Bad Controls, https://doi.org/10.1177/00491241221099552 . See also https://pmc.ncbi.nlm.nih.gov/articles/PMC11658928/ for graphical confounding and collider examples.

Run: python3 scripts/observatorium_causalitas.py --output /tmp/causalitas
