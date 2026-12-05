# FALSIFICATIO — scoped hypothesis tests and negative results

CAUSALITAS passed four workflows, 216 tests and 14 exact checks. This PR consolidates the 17 unchanged added files of PRs 143–146 on the current main base c120adaa20955d7da733b0adfee50753a1f4a395, plus four FALSIFICATIO files. No replacement of main's recent research, site or OCULUS files. Earlier PRs remain historical until consolidated checks and merge are confirmed.

## Protocol

Five exact statements in specified synthetic SCMs: confounding, adjustment, collider selection, two observationally indistinguishable models, and hypothetical interventional evidence. Distinguish refuted in scope, not refuted in scope, and underdetermined among the enumerated candidate models. No claim of exhaustive real-world model space. Seven hypothetical binomial count cases. Exact rational lower/upper tails. One-sided H0:p>=0.05 versus p<0.05, alpha 0.05, zero-event counts at n=10,58,59,100. No claim that p=0. Binomial equivalence with margins 0.4 and 0.6 (TOST), separate two-sided equal-tail point null at 0.5; sample counts 10/20,100/200,140/200. Margins and sample counts are illustrative, not empirical or independently preregistered. Fixed criteria in source before CI; known mathematical expectations, not blind discovery. Separate illustrative tests, no familywise inference. Assumes independent Bernoulli trials at constant p. Non-rejection is not confirmation. Reference: https://itl.nist.gov/div898/software/dataplot/refman2/auxillar/exacbici.htm and https://doi.org/10.1177/2515245918770963 .

All outcomes, including negative and inconclusive, retained in report with protocol hash, report hash and raw-byte manifest. 12 planned checks, 12 new tests, 228 cumulative expected. CI artifact retention 30 days; protocol and tests reproducible from Git. No permanent scientific belief ledger or real-world causal inference, external deployment, automatic publication, or new acquisition.

Run: python3 scripts/observatorium_falsificatio.py --output /tmp/falsificatio
