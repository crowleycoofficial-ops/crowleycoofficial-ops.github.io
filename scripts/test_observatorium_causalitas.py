import copy,unittest
from fractions import Fraction as F
from observatorium_causalitas import (evaluate,graph,MODELS,distribution,prob,association,effect,adjustment,joint,counterfactual,evaluate_world)
from observatorium_verificatio import digest
class CausalitasTests(unittest.TestCase):
    def test_exact_checks(self):
        r=evaluate();self.assertEqual(r["checks_passed"],14);self.assertEqual(r["checks_total"],14)
    def test_graph(self):
        for exo,eq in MODELS.values():self.assertTrue(graph(exo,eq)["edges"])
    def test_cycle_rejected(self):
        with self.assertRaises(ValueError):graph({"U":F(1,2)},[("X",("Y",),lambda y:y),("Y",("X",),lambda x:x)])
    def test_confounding(self):
        d=distribution("confounded");self.assertEqual(association(d),F(3,4));self.assertEqual(adjustment(d,["U"]),F(1,2))
    def test_selection(self):self.assertEqual(association(distribution("collider"),{"S":1}),-F(1,2))
    def test_observational_equivalence(self):
        self.assertEqual(joint(distribution("direct")),joint(distribution("hidden_common_cause")))
        self.assertNotEqual(effect("direct"),effect("hidden_common_cause"))
    def test_positivity(self):
        with self.assertRaises(ValueError):adjustment(distribution("hidden_common_cause"),["U"])
    def test_impossible_evidence(self):
        with self.assertRaises(ValueError):counterfactual("confounded",{"X":1,"Y":0})
    def test_bad_intervention(self):
        with self.assertRaises(ValueError):evaluate_world("direct",{"A":0,"E":0},{"A":1})
    def test_mediator(self):self.assertEqual(effect("mediated"),F(1,4))
    def test_hash(self):
        r=evaluate();h=r.pop("report_sha256");self.assertEqual(h,digest(r))
    def test_no_real_claim(self):self.assertEqual(evaluate()["real_world_causal_identification"],"not_performed")
if __name__=="__main__":unittest.main()
