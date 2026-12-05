import copy,json,unittest
from pathlib import Path
from fractions import Fraction
from observatorium_experimentum import validate,number,exact,floating,experiment,evaluate,FIELDS
from observatorium_verificatio import digest
DATA=json.loads((Path(__file__).resolve().parents[1]/"data/observatorium/experimentum-metrology-v1.json").read_text())
class ExperimentumTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.report=experiment(DATA)
    def test_reference_cases(self):
        for c in validate(DATA):
            q={k:number(c[k]) for k in FIELDS}
            self.assertEqual(exact(q),(q["expected_mean"],q["expected_variance"]))
    def test_all_checks(self):
        self.assertEqual(self.report["checks_total"],48)
        self.assertEqual(self.report["checks_passed"],48)
    def test_zero_variance(self):
        rows={r["id"]:r for r in self.report["results"]}
        for k in ("perfect-cancellation","zero-uncertainty"):
            self.assertEqual(rows[k]["standard_uncertainty"],0)
            self.assertIsNone(rows[k]["monte_carlo"]["std_relative_error"])
    def test_positive_negative(self):
        rows={r["id"]:r["standard_uncertainty"] for r in self.report["results"]}
        self.assertLess(rows["negative-correlation"],rows["independent"])
        self.assertLess(rows["independent"],rows["positive-correlation"])
    def test_reference_mismatch(self):
        c=copy.deepcopy(DATA["cases"][0]);c["expected_variance"]="0.26"
        self.assertEqual(evaluate(c)["status"],"fail")
    def test_determinism(self):self.assertEqual(self.report,experiment(DATA))
    def test_manifest_digest(self):
        p=copy.deepcopy(self.report);h=p.pop("report_sha256");self.assertEqual(h,digest(p))
    def reject(self,fn):
        d=copy.deepcopy(DATA);fn(d)
        with self.assertRaises(ValueError):validate(d)
    def test_bad_rho(self):self.reject(lambda d:d["cases"][0].update(rho="1.1"))
    def test_negative_uncertainty(self):self.reject(lambda d:d["cases"][0].update(ux="-0.1"))
    def test_non_numeric(self):self.reject(lambda d:d["cases"][0].update(x="NaN"))
    def test_duplicate(self):self.reject(lambda d:d["cases"].append(copy.deepcopy(d["cases"][0])))
    def test_no_reproduction_claim(self):self.assertEqual(self.report["publication_reproduction"],"not_performed")
if __name__=="__main__":unittest.main()
