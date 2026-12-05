import unittest
from fractions import Fraction as F
from observatorium_falsificatio import evaluate,tail,zero_case,equivalence_case,assess_exact
from observatorium_verificatio import digest
class FalsificatioTests(unittest.TestCase):
    def test_all_checks(self):
        r=evaluate();self.assertEqual(r["checks_passed"],12)
    def test_exact_zero(self):self.assertEqual(tail(0,59,F(1,20),"lower"),F(19,20)**59)
    def test_tail_endpoints(self):
        self.assertEqual(tail(3,3,F(1,2),"lower"),1)
        self.assertEqual(tail(0,3,F(1,2),"upper"),1)
    def test_counts(self):
        with self.assertRaises(ValueError):tail(4,3,F(1,2),"lower")
    def test_probability(self):
        with self.assertRaises(ValueError):tail(1,3,F(3,2),"lower")
    def test_zero_not_absence(self):
        self.assertEqual(zero_case(0,10)["decision"],"inconclusive")
    def test_equivalence_not_point_null(self):
        r=equivalence_case(100,200);self.assertTrue(r["equivalence_supported"]);self.assertFalse(r["point_null_rejected"])
    def test_underdetermined(self):
        self.assertEqual(assess_exact("test","test",{"a":F(0),"b":F(1)},F(0))["state"],"underdetermined")
    def test_empty_models(self):
        with self.assertRaises(ValueError):assess_exact("test","test",{},F(0))
    def test_preserve_negative(self):
        r=evaluate();self.assertEqual(len(r["hypotheses"]),5);self.assertEqual(len(r["zero_event_tests"])+len(r["equivalence_tests"]),7)
    def test_hashes(self):
        r=evaluate();self.assertEqual(r["protocol_sha256"],digest(r["protocol"]));h=r.pop("report_sha256");self.assertEqual(h,digest(r))
    def test_no_real_revision(self):self.assertEqual(evaluate()["knowledge_revision"],"scoped_synthetic_results_only")
if __name__=="__main__":unittest.main()
