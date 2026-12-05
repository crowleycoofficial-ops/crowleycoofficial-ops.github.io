import copy,json,unittest
from fractions import Fraction as F
from pathlib import Path
from observatorium_experimentatio import design,execute,evaluate,ALPHA,POWER
from observatorium_epistemologia import reports_for,construct
from observatorium_verificatio import digest
ROOT=Path(__file__).resolve().parents[1]/"data/observatorium"
P=json.loads((ROOT/"empirica-pontius-v1.json").read_text())
N=json.loads((ROOT/"generalisatio-norris-v1.json").read_text())
class ExperimentatioTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reports=reports_for(P,N);cls.journal=construct(cls.reports);cls.report=evaluate(cls.journal,cls.reports)
    def test_checks(self):self.assertEqual(self.report["checks_passed"],12)
    def test_budget(self):self.assertIsNone(design(10)["selected"])
    def test_no_infeasible_execution(self):self.assertEqual(execute(design(10))["simulation_draws"],0)
    def test_size(self):self.assertLessEqual(F(design(60)["selected"]["size"]),ALPHA)
    def test_power(self):self.assertGreaterEqual(F(design(60)["selected"]["power"]),POWER)
    def test_minimal(self):
        p=design(60);self.assertEqual(p["selected"],next(r for r in p["design_candidates"] if r["meets_targets"]))
    def test_invalid_budget(self):
        with self.assertRaises(ValueError):design(100)
    def test_protocol_tamper(self):
        p=design(60);p["selected"]["n"]=1
        with self.assertRaises(ValueError):execute(p)
    def test_protocol_hash(self):
        p=design(60);h=p.pop("protocol_sha256");self.assertEqual(h,digest(p))
    def test_report_hash(self):
        r=copy.deepcopy(self.report);h=r.pop("report_sha256");self.assertEqual(h,digest(r))
    def test_simulation_count(self):self.assertEqual(len(self.report["runs"][1]["results"]),2)
    def test_no_real_experiment(self):self.assertEqual(self.report["real_experiment"],"not_performed")
if __name__=="__main__":unittest.main()
