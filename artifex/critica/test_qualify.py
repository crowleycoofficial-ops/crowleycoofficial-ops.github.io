import unittest
from qualify import qualify
BASE=dict(kind="publication",access="full-text-examined",review="peer-reviewed",correction="none-documented",reproduction="not-assessed",contradiction="not-assessed")
class CriticaTests(unittest.TestCase):
    def item(self,**changes):
        return qualify(dict(BASE,**changes))
    def test_metadata(self):
        self.assertEqual(self.item(kind="aggregate-metadata",access="metadata-only")["disposition"],"metadata-only")
    def test_peer_review_not_proof(self):
        self.assertEqual(self.item()["disposition"],"review-required")
    def test_preprint(self):
        self.assertIn("preprint-status",self.item(kind="preprint",review="not-peer-reviewed")["flags"])
    def test_retraction(self):
        self.assertIn("publication-warning",self.item(correction="retracted")["flags"])
    def test_expression(self):
        self.assertEqual(self.item(kind="editorial-synthesis",reproduction="synthetic-reproduced",correction="expression-of-concern")["disposition"],"review-required")
    def test_failed(self):
        self.assertIn("reproduction-failed",self.item(reproduction="failed")["flags"])
    def test_synthetic(self):
        r=self.item(kind="editorial-synthesis",reproduction="synthetic-reproduced")
        self.assertEqual(r["disposition"],"educational-reference")
        self.assertIn("not-physical-evidence",r["flags"])
    def test_unknown(self):
        r=self.item(review="unknown",correction="unknown")
        self.assertIn("review-unknown",r["flags"])
        self.assertIn("correction-status-unknown",r["flags"])
    def test_independence(self):
        self.assertEqual(self.item(reproduction="independent-reproduction-documented")["disposition"],"review-required")
    def test_no_assessment(self):
        self.assertIn("contradictions-not-assessed",self.item()["flags"])
    def test_invalid(self):
        with self.assertRaises(ValueError):self.item(review="certain")
if __name__=="__main__":unittest.main()
