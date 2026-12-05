import copy,unittest
from observatorium_convergentia import export,validate,compare,envelope
from observatorium_analytica import build
from observatorium_verificatio import replay
from test_observatorium_verificatio import batch
from test_observatorium_analytica import ledger,draft

def fixture(l=None):
    if l is None:l=ledger()
    d=draft(l);return export(l,d,build(l,d))
def rehash(x):return envelope({k:v for k,v in x.items() if k!="exchange_sha256"})
class ConvergentiaTests(unittest.TestCase):
    def setUp(self):self.x=fixture()
    def reject(self,fn):
        fn(self.x)
        with self.assertRaises((ValueError,TypeError,KeyError)):validate(rehash(self.x))
    def test_roundtrip(self):
        self.assertEqual(validate(self.x),self.x);self.assertEqual(len(self.x["references"]),1)
    def test_determinism(self):self.assertEqual(self.x,fixture())
    def test_minimal(self):
        r=self.x["references"][0];o=r["observations"][0]
        self.assertNotIn("title",r);self.assertNotIn("record",o);self.assertNotIn("claims",self.x)
        self.assertIsNone(r["independent_evidence_count"])
    def test_tamper(self):
        self.x["topic"]="energy"
        with self.assertRaises(ValueError):validate(self.x)
    def test_schema(self):self.reject(lambda x:x.update(schema="other"))
    def test_no_extra_fields(self):self.reject(lambda x:x.update(claims=[]))
    def test_no_promotion(self):self.reject(lambda x:x["references"][0].update(independent_evidence_count=2))
    def test_retraction_unverified(self):self.reject(lambda x:x["references"][0].update(retraction_status="confirmed"))
    def test_bad_doi(self):self.reject(lambda x:x["references"][0].update(doi="not-a-doi"))
    def test_duplicate(self):self.reject(lambda x:x["references"].append(copy.deepcopy(x["references"][0])))
    def test_notice_mismatch(self):self.reject(lambda x:x["references"][0].update(notice_flags=["correction_notice_candidate"]))
    def test_bad_time(self):self.reject(lambda x:x["references"][0]["observations"][0].update(retrieved_at="2026-12-05"))
    def test_doi_less(self):
        x=fixture(replay([batch("zenodo",None)]));self.assertEqual(x["references"],[]);self.assertEqual(x["excluded_document_count"],1)
    def test_conflict(self):
        x=fixture(replay([batch("zenodo"),batch("zenodo","10.1234/other")]));self.assertEqual(x["references"],[]);self.assertEqual(x["excluded_document_count"],1)
    def test_dossier_replay(self):
        l=ledger();d=draft(l);a=build(l,d);a["claims"][0]["assessment"]="verified"
        with self.assertRaises(ValueError):export(l,d,a)
    def test_compare_idempotent(self):
        d=compare(self.x,self.x);self.assertEqual((d["added"],d["missing_from_new_snapshot"],d["changed"]),([],[],[]))
    def test_compare_notice(self):
        old=fixture(replay([batch()]));new=fixture(replay([batch(),batch(kind="Published Erratum",stamp="2026-12-06T00:00:00+00:00")]))
        d=compare(old,new);self.assertEqual(d["changed"][0]["notice_flags_after"],["correction_notice_candidate"])
    def test_missing_is_not_retraction(self):
        new=fixture(replay([batch("zenodo",None)]));d=compare(self.x,new)
        self.assertEqual(d["missing_from_new_snapshot"],[self.x["references"][0]["doi"]]);self.assertEqual(d["interpretation"],"snapshot_difference_not_retraction_or_evidence")
    def test_topic_mismatch(self):
        other=rehash({**self.x,"topic":"energy"})
        with self.assertRaises(ValueError):compare(self.x,other)
if __name__=="__main__":unittest.main()
