import copy,json,unittest
from pathlib import Path
from observatorium_epistemologia import reports_for,construct,replay,resolve,reference
from observatorium_verificatio import digest
ROOT=Path(__file__).resolve().parents[1]/"data/observatorium"
P=json.loads((ROOT/"empirica-pontius-v1.json").read_text())
N=json.loads((ROOT/"generalisatio-norris-v1.json").read_text())
class EpistemologiaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reports=reports_for(P,N);cls.journal=construct(cls.reports)
    def test_counts(self):
        i=replay(self.journal,self.reports)
        self.assertEqual((i["proposition_count"],i["event_count"],i["revision_count"]),(6,8,2))
    def test_causal_revision(self):
        a=[e for e in self.journal["events"] if e["claim_id"]=="causal-zero"]
        self.assertEqual([e["state"] for e in a],["underdetermined","refuted_in_scope"])
        self.assertEqual(a[1]["supersedes"],a[0]["event_sha256"])
    def test_negative_retained(self):
        self.assertTrue(any(e["state"]=="insufficient_information" for e in self.journal["events"]))
        self.assertTrue(any(e["state"]=="refuted_in_scope" for e in self.journal["events"]))
    def test_repeat(self):self.assertEqual(construct(self.reports),self.journal)
    def test_report_tamper(self):
        r=copy.deepcopy(self.reports);r["empirica"]["status"]="fail"
        with self.assertRaises(ValueError):replay(self.journal,r)
    def test_event_tamper(self):
        j=copy.deepcopy(self.journal);j["events"][0]["reason"]="changed"
        with self.assertRaises(ValueError):replay(j,self.reports)
    def test_removed_event(self):
        j=copy.deepcopy(self.journal);j["events"].pop(0)
        with self.assertRaises(ValueError):replay(j,self.reports)
    def test_wrong_tip(self):
        j=copy.deepcopy(self.journal);j["tip_sha256"]="0"*64
        with self.assertRaises(ValueError):replay(j,self.reports)
    def test_definition_change(self):
        j=copy.deepcopy(self.journal);j["definitions"]["causal-zero"]["scope"]="universal"
        with self.assertRaises(ValueError):replay(j,self.reports)
    def test_invalid_locator(self):
        with self.assertRaises(ValueError):resolve(self.reports["falsificatio"],["hypotheses",-1])
    def test_reference(self):
        r=reference(self.reports,"falsificatio",["hypotheses",0])
        self.assertEqual(r["value_sha256"],digest(self.reports["falsificatio"]["hypotheses"][0]))
    def test_index_digest(self):
        i=replay(self.journal,self.reports);h=i.pop("index_sha256")
        self.assertEqual(h,digest(i));self.assertIsNone(i["truth_score"]);self.assertEqual(i["publication_state"],"not_reviewed")
if __name__=="__main__":unittest.main()
