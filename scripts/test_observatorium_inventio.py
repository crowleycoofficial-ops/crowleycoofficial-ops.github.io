import copy,json,unittest
from fractions import Fraction as F
from pathlib import Path
from observatorium_inventio import evaluate,entropy,information,binomial_likelihood,minimum_groups,causal_options,rare_options
from observatorium_epistemologia import reports_for,construct
from observatorium_verificatio import digest
ROOT=Path(__file__).resolve().parents[1]/"data/observatorium"
P=json.loads((ROOT/"empirica-pontius-v1.json").read_text())
N=json.loads((ROOT/"generalisatio-norris-v1.json").read_text())
class InventioTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reports=reports_for(P,N);cls.journal=construct(cls.reports);cls.report=evaluate(cls.journal,cls.reports)
    def test_checks(self):self.assertEqual(self.report["checks_passed"],12)
    def test_entropy(self):self.assertEqual(entropy([F(1,2),F(1,2)]),1.)
    def test_perfect_discrimination(self):
        r=information({"a":F(1,2),"b":F(1,2)},{"a":{"0":F(1),"1":F(0)},"b":{"0":F(0),"1":F(1)}})
        self.assertEqual(r["information_gain_bits"],1.)
    def test_bad_likelihood(self):
        with self.assertRaises(ValueError):information({"a":F(1,2),"b":F(1,2)},{"a":{"0":F(1)},"b":{"0":F(1,2)}})
    def test_observation(self):self.assertAlmostEqual(causal_options()[0]["evaluation"]["information_gain_bits"],0.)
    def test_intervention(self):self.assertGreater(causal_options()[1]["evaluation"]["information_gain_bits"],0.)
    def test_binomial(self):self.assertEqual(sum(binomial_likelihood(F(1,10),30).values()),1)
    def test_rare_not_eliminated(self):
        for r in rare_options():
            for o in r["evaluation"]["outcomes"]:self.assertEqual(o["eliminated_under_exact_model"],[])
    def test_groups(self):self.assertEqual([minimum_groups(l) for l in (80,90,95,99)],[4,9,19,99])
    def test_no_empirical_gain(self):self.assertEqual(self.report["research_tasks"][2]["options"],[])
    def test_journal_tamper(self):
        j=copy.deepcopy(self.journal);j["events"][0]["state"]="refuted_in_scope"
        with self.assertRaises(ValueError):evaluate(j,self.reports)
    def test_hash(self):
        r=copy.deepcopy(self.report);h=r.pop("report_sha256");self.assertEqual(h,digest(r))
if __name__=="__main__":unittest.main()
