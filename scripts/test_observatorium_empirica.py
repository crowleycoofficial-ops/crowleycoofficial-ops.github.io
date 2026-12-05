import copy,json,unittest
from pathlib import Path
from fractions import Fraction as F
from observatorium_empirica import evaluate,validate,fit,solve,metrics
from observatorium_verificatio import digest
DATA=json.loads((Path(__file__).resolve().parents[1]/"data/observatorium/empirica-pontius-v1.json").read_text())
class EmpiricaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.report=evaluate(DATA)
    def test_certified(self):self.assertEqual(self.report["checks_passed"],6)
    def test_rows(self):self.assertEqual(len(validate(DATA)),40)
    def test_holdout_disjoint(self):
        for m in self.report["holdout"]["models"]:
            self.assertEqual(len(m["validation_residuals"]),20)
            self.assertFalse(set(m["train_rows"])&set(m["validation_rows"]))
    def test_predictive_comparison(self):
        a,b=self.report["holdout"]["models"]
        self.assertAlmostEqual(a["validation"]["rmse"],0.0020746244872646164,places=12)
        self.assertAlmostEqual(b["validation"]["rmse"],0.00023633983932400528,places=12)
    def test_determinism(self):self.assertEqual(self.report,evaluate(DATA))
    def test_digest(self):
        r=copy.deepcopy(self.report);h=r.pop("report_sha256");self.assertEqual(h,digest(r))
    def test_singular(self):
        with self.assertRaises(ValueError):fit([(F(1),F(2))]*3,2)
    def test_reference_mismatch(self):
        d=copy.deepcopy(DATA);d["certified"]["sse"]="0.01"
        self.assertEqual(evaluate(d)["status"],"fail")
    def test_no_publication_claim(self):self.assertEqual(self.report["publication_reproduction"],"not_performed")
    def reject(self,fn):
        d=copy.deepcopy(DATA);fn(d)
        with self.assertRaises(ValueError):validate(d)
    def test_row_order(self):self.reject(lambda d:d["rows"].reverse())
    def test_missing_row(self):self.reject(lambda d:d["rows"].pop())
    def test_wrong_grid(self):self.reject(lambda d:d["rows"][0].update(x="1"))
if __name__=="__main__":unittest.main()
