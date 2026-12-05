import copy,json,unittest
from pathlib import Path
from observatorium_incertitudo import evaluate,quantile,partition,bootstrap,LEVELS
from observatorium_generalisatio import pontius_rows,norris_rows,splits
from observatorium_verificatio import digest
ROOT=Path(__file__).resolve().parents[1]/"data/observatorium"
P=json.loads((ROOT/"empirica-pontius-v1.json").read_text())
N=json.loads((ROOT/"generalisatio-norris-v1.json").read_text())
class IncertitudoTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.report=evaluate(P,N)
    def test_counts(self):
        self.assertEqual(self.report["interval_fits_attempted"],20)
        self.assertEqual(self.report["bootstrap_attempts"],1000)
    def test_no_group_leakage(self):
        for rows in (pontius_rows(P),norris_rows(N)):
            for _,train,test in splits(rows,"blocked"):
                fit,cal=partition(train,test)
                sets=[{r[1] for r in a} for a in (fit,cal,test)]
                self.assertTrue(all(not sets[i]&sets[j] for i,j in ((0,1),(0,2),(1,2))))
    def test_exact_rank(self):self.assertEqual(quantile(list(range(9)),90)["radius"],8)
    def test_small_sample(self):
        q=quantile(list(range(8)),90);self.assertEqual(q["rank"],9);self.assertIsNone(q["radius"])
    def test_no_fake_bounds(self):
        for d in self.report["datasets"]:
            for f in d["folds"]:
                for m in f["methods"]:
                    if m["state"]!="ok":continue
                    for r in m["intervals"]:
                        if r["radius"] is None:self.assertTrue(all(p["lower"] is None and p["upper"] is None for p in r["points"]))
    def test_monotonic(self):
        for d in self.report["datasets"]:
            for f in d["folds"]:
                for m in f["methods"]:
                    if m["state"]!="ok":continue
                    rs=[float("inf") if i["radius"] is None else i["radius"] for i in m["intervals"]]
                    self.assertEqual(rs,sorted(rs))
    def test_coverage_counts(self):
        for d in self.report["datasets"]:
            for s in d["summary"]:
                self.assertEqual(s["finite_points"]["n"]+s["unbounded_points"],s["points_all_including_unbounded"]["n"])
                self.assertEqual(s["finite_groups"]["n"]+s["unbounded_groups"],s["groups_all_including_unbounded"]["n"])
                self.assertEqual(s["finite_interpolation_points"]["n"]+s["finite_extrapolation_points"]["n"],s["finite_points"]["n"])
    def test_pontius_90_unbounded(self):
        p=self.report["datasets"][0]
        self.assertTrue(all(s["finite_points"]["n"]==0 for s in p["summary"] if s["nominal_percent"]>=90))
    def test_bootstrap_counts(self):
        for d in self.report["datasets"]:
            for f in d["folds"]:
                b=f["bootstrap"];self.assertEqual(b["successful"]+b["failed"],100)
    def test_bootstrap_seed(self):
        _,a,b=next(splits(pontius_rows(P),"blocked"));fit,cal=partition(a,b)
        self.assertEqual(bootstrap(fit,2,123),bootstrap(fit,2,123))
    def test_digest(self):
        r=copy.deepcopy(self.report);h=r.pop("report_sha256");self.assertEqual(h,digest(r))
    def test_no_guarantee(self):self.assertEqual(self.report["external_coverage_guarantee"],"not_established")
if __name__=="__main__":unittest.main()
