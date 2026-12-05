import copy,json,unittest
from pathlib import Path
from observatorium_robustitas import evaluate,perturb,train_model,SCENARIOS,METHODS
from observatorium_generalisatio import pontius_rows,splits
from observatorium_verificatio import digest
ROOT=Path(__file__).resolve().parents[1]/"data/observatorium"
P=json.loads((ROOT/"empirica-pontius-v1.json").read_text())
N=json.loads((ROOT/"generalisatio-norris-v1.json").read_text())
class RobustitasTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.report=evaluate(P,N)
    def test_numeric_reference(self):self.assertTrue(all(d["numeric_reference"]["pass"] for d in self.report["datasets"]))
    def test_count(self):self.assertEqual(self.report["fits_attempted"],740)
    def test_scenarios(self):self.assertTrue(all(len(d["summary"])==9 for d in self.report["datasets"]))
    def test_clean(self):
        for d in self.report["datasets"]:
            self.assertEqual(d["summary"][0]["scenario"],"clean")
            self.assertEqual(d["summary"][0]["ols"]["median_ratio_to_clean"],1)
    def test_no_leakage(self):
        for d in self.report["datasets"]:
            for t in d["trials"]:
                for f in t["perturbations"]:
                    self.assertFalse(set(f["test_rows"])&set(f["retained_rows"]))
                    self.assertFalse(set(f["test_rows"])&set(f["removed_rows"]))
    def test_seed(self):
        _,a,b=next(splits(pontius_rows(P),"blocked"))
        self.assertEqual(perturb(a,2,"mixed",123),perturb(a,2,"mixed",123))
    def test_missing(self):
        _,a,b=next(splits(pontius_rows(P),"blocked"))
        c,m=perturb(a,2,"missing_random_20",123)
        self.assertEqual(len(a)-len(c),round(.2*len(a)))
        self.assertEqual(set(m["removed_rows"])|set(m["retained_rows"]),{r[0] for r in a})
    def test_clean_unchanged(self):
        _,a,b=next(splits(pontius_rows(P),"blocked"))
        c,m=perturb(a,2,"clean",123)
        self.assertEqual(c,[(i,float(x),float(y)) for i,x,y in a])
    def test_outliers(self):
        _,a,b=next(splits(pontius_rows(P),"blocked"))
        c,m=perturb(a,2,"outliers_20",123)
        self.assertEqual(len(m["outlier_rows"]),round(.2*len(a)))
    def test_failure_retained(self):
        with self.assertRaises(ValueError):train_model([(1,1.,2.),(2,1.,3.)],1,"huber")
        for d in self.report["datasets"]:
            for t in d["trials"]:
                for m in METHODS:
                    s=t["methods"][m]
                    self.assertEqual(s["metrics"] is not None,s["successful_folds"]==5)
    def test_hash(self):
        r=copy.deepcopy(self.report);h=r.pop("report_sha256");self.assertEqual(h,digest(r))
    def test_no_physical_claim(self):self.assertEqual(self.report["physical_validation"],"not_performed")
if __name__=="__main__":unittest.main()
