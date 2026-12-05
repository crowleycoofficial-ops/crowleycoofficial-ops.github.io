import copy,json,unittest
from pathlib import Path
from observatorium_dialectica import evaluate,validate_rules,evaluate_support,grounded,RULES
from observatorium_epistemologia import reports_for,construct
from observatorium_verificatio import digest
ROOT=Path(__file__).resolve().parents[1]/"data/observatorium"
P=json.loads((ROOT/"empirica-pontius-v1.json").read_text())
N=json.loads((ROOT/"generalisatio-norris-v1.json").read_text())
class DialecticaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reports=reports_for(P,N);cls.journal=construct(cls.reports);cls.report=evaluate(cls.journal,cls.reports)
    def test_exact_checks(self):self.assertEqual(self.report["checks_passed"],13)
    def test_snapshots(self):self.assertEqual(len(self.report["snapshots"]),8)
    def test_cycle(self):
        r=copy.deepcopy(RULES);r["raw_route"]["requires"]=["contrast_route"]
        with self.assertRaises(ValueError):validate_rules(r)
    def test_unknown_dependency(self):
        r=copy.deepcopy(RULES);r["raw_route"]["requires"]=["missing"]
        with self.assertRaises(ValueError):validate_rules(r)
    def test_missing_premise(self):self.assertEqual(evaluate_support(RULES,{})["zero_candidate"]["state"],"support_pending")
    def test_refutation_not_truth(self):
        r=evaluate_support(RULES,{"causal-zero":"refuted_in_scope"})["zero_candidate"]
        self.assertEqual(r["state"],"support_unavailable");self.assertEqual(r["conclusion_truth"],"not_assessed")
    def test_alternative_retained(self):
        r=self.report["snapshots"][-1]["arguments"]
        self.assertEqual(r["adjusted_route"]["state"],"support_available");self.assertEqual(r["raw_route"]["state"],"support_unavailable")
    def test_mutual_attack(self):self.assertEqual(grounded(["a","b"],[["a","b"],["b","a"]])["undecided"],["a","b"])
    def test_defense(self):self.assertEqual(grounded(["a","b","c"],[["a","b"],["b","c"]])["accepted"],["a","c"])
    def test_unknown_attack(self):
        with self.assertRaises(ValueError):grounded(["a"],[["a","b"]])
    def test_journal_tamper(self):
        j=copy.deepcopy(self.journal);j["events"][0]["state"]="refuted_in_scope"
        with self.assertRaises(ValueError):evaluate(j,self.reports)
    def test_hash(self):
        r=copy.deepcopy(self.report);h=r.pop("report_sha256");self.assertEqual(h,digest(r))
if __name__=="__main__":unittest.main()
