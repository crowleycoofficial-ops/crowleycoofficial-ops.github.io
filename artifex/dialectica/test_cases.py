import unittest
from build_cases import compare,experiments
class DialecticaTests(unittest.TestCase):
    def test_equal_missing(self):self.assertEqual(compare(2,2),"underdetermined")
    def test_distinct_missing(self):self.assertEqual(compare(2,3),"discriminating-observation-missing")
    def test_both(self):self.assertEqual(compare(2,2,2),"both-compatible")
    def test_a(self):self.assertEqual(compare(2,3,2),"a-compatible")
    def test_b(self):self.assertEqual(compare(2,3,3),"b-compatible")
    def test_neither(self):self.assertEqual(compare(2,3,4),"neither-compatible")
    def test_observed_zero(self):self.assertEqual(compare(0,1,0),"a-compatible")
    def test_cases(self):
        rows,_=experiments();self.assertEqual(len(rows),4)
        self.assertEqual([r["outcome"] for r in rows],["compatible-different-metrics","a-compatible","a-lower-in-sample-error","discriminating-observation-missing"])
        self.assertEqual(rows[0]["comparison_observation"],[9,0])
        self.assertEqual([x["prediction"] for x in rows[1]["hypotheses"]],["2","3/2"])
        self.assertEqual(rows[2]["comparison_observation"],["1/3","1"])
        self.assertEqual([x["prediction"] for x in rows[3]["hypotheses"]],["17","18"])
        self.assertIsNone(rows[3]["comparison_observation"])
        self.assertTrue(all(r["scope"]=="synthetic-educational" for r in rows))
if __name__=="__main__":unittest.main()
