import copy,json,unittest
from pathlib import Path
from observatorium_generalisatio import evaluate,pontius_rows,norris_rows,splits,fit,prediction,DEGREES
from observatorium_verificatio import digest
ROOT=Path(__file__).resolve().parents[1]/"data/observatorium"
P=json.loads((ROOT/"empirica-pontius-v1.json").read_text())
N=json.loads((ROOT/"generalisatio-norris-v1.json").read_text())
class GeneralisatioTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.report=evaluate(P,N)
    def test_reference(self):self.assertTrue(all(x["pass"] for x in self.report["norris_certified"].values()))
    def test_rows(self):self.assertEqual([d["rows"] for d in self.report["datasets"]],[40,36])
    def test_model_count(self):self.assertEqual(sum(len(d["evaluations"]) for d in self.report["datasets"]),20)
    def test_fold_count(self):self.assertEqual(sum(len(e["folds"]) for d in self.report["datasets"] for e in d["evaluations"]),100)
    def test_group_disjoint(self):
        for rows in (pontius_rows(P),norris_rows(N)):
            for kind in ("interleaved","blocked"):
                for _,a,b in splits(rows,kind):
                    self.assertFalse({x for i,x,y in a}&{x for i,x,y in b})
    def test_coverage(self):
        for d in self.report["datasets"]:
            for e in d["evaluations"]:
                self.assertEqual(e["test_pooled"]["count"],d["rows"])
    def test_extrapolation(self):
        for d in self.report["datasets"]:
            for e in d["evaluations"]:
                self.assertGreater(e["extrapolation"]["count"],0)
                self.assertEqual(e["interpolation"]["count"]+e["extrapolation"]["count"],d["rows"])
    def test_scaling(self):
        rows=pontius_rows(P)
        _,a,b=next(splits(rows,"blocked"));m=fit(a,2)
        lo=min(x for i,x,y in a);hi=max(x for i,x,y in a)
        self.assertEqual(m[1],(lo+hi)/2);self.assertEqual(m[2],(hi-lo)/2)
    def test_digest(self):
        r=copy.deepcopy(self.report);h=r.pop("report_sha256");self.assertEqual(h,digest(r))
    def test_reference_mismatch(self):
        n=copy.deepcopy(N);n["certified"]["sse"]="1"
        self.assertEqual(evaluate(P,n)["status"],"fail")
    def test_row_order(self):
        n=copy.deepcopy(N);n["rows"].reverse()
        with self.assertRaises(ValueError):norris_rows(n)
    def test_no_transfer(self):self.assertEqual(self.report["external_transfer"],"not_performed")
if __name__=="__main__":unittest.main()
