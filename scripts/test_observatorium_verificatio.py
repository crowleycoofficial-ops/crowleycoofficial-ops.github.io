import copy, unittest
from observatorium_verificatio import replay, digest, notice

D="10.1234/example"
T="2026-12-05T00:00:00+00:00"
def batch(source="crossref",doi=D,ident=None,stamp=T,title="Synthetic materials record",kind="journal-article"):
    ident=ident or (doi if source=="crossref" else "123" if source=="zenodo" else "MED:123")
    r={"source":source,"source_record_id":ident,"doi":doi,"title":title,"published":"2025-02","kind":kind,
       "url":"https://doi.org/"+doi if doi else "https://zenodo.org/records/123","topic":"materials","category":"industry","retrieved_at":stamp,"state":"unreviewed"}
    return {"schema_version":"0.3","topic":"materials","status":"ok","publication_state":"not_reviewed","reports":[
        {"source":source,"status":"ok","retrieved_at":stamp,"response_sha256":"a"*64,"records":1,"skipped":0}],"records":[r]}
class VerificationTests(unittest.TestCase):
    def test_same_doi(self):
        d=replay([batch(),batch("zenodo")])["documents"]
        self.assertEqual(len(d),1);self.assertEqual(d[0]["catalogue_count"],2);self.assertIsNone(d[0]["independent_evidence_count"])
    def test_no_title_merge(self):
        d=replay([batch(),batch("zenodo","10.1234/other")])["documents"];self.assertEqual(len(d),2)
    def test_source_only(self):
        d=replay([batch("zenodo",None),batch("europe-pmc",None)])["documents"];self.assertEqual(len(d),2)
    def test_alias_late_doi(self):
        d=replay([batch("zenodo",None),batch("zenodo")])["documents"];self.assertEqual(len(d),1);self.assertEqual(len(d[0]["observations"]),2)
    def test_identity_conflict(self):
        d=replay([batch("zenodo",None),batch("zenodo"),batch("zenodo","10.1234/other")])["documents"]
        self.assertEqual(len(d),3);self.assertTrue(all(x["identity_conflict"] for x in d))
    def test_history(self):
        d=replay([batch(),batch(stamp="2026-12-06T00:00:00+00:00",title="Revised synthetic title")])["documents"][0]
        self.assertEqual(len(d["observations"]),2);self.assertIn("title",d["metadata_disagreements"])
    def test_replay_order(self):
        a,b=batch(),batch("zenodo");self.assertEqual(replay([a,b,a]),replay([b,a]))
    def test_digest(self):
        d=replay([batch()]);h=d.pop("ledger_sha256");self.assertEqual(h,digest(d))
        d["documents"][0]["doi"]="changed";self.assertNotEqual(h,digest(d))
    def test_notices(self):
        for kind,flag in [("Retracted Publication","source_labels_work_retracted"),("Journal Article; Retraction of Publication","retraction_notice_candidate"),("Published Erratum","correction_notice_candidate"),("Expression of Concern","expression_of_concern_candidate")]:
            with self.subTest(kind=kind):
                d=replay([batch(kind=kind)])["documents"][0];self.assertEqual(d["notice_flags"],[flag]);self.assertEqual(d["retraction_status"],"unverified")
    def test_title_not_notice(self):
        d=replay([batch(title="Study of retraction")])["documents"][0];self.assertEqual(d["notice_flags"],[])
    def test_failed_report(self):
        b=batch();b["reports"][0]["status"]="error";b["status"]="degraded"
        with self.assertRaises(ValueError):replay([b])
    def test_count_mismatch(self):
        b=batch();b["reports"][0]["records"]=0
        with self.assertRaises(ValueError):replay([b])
    def test_missing_hash(self):
        b=batch();b["reports"][0]["response_sha256"]="invalid"
        with self.assertRaises(ValueError):replay([b])
    def test_timestamp_mismatch(self):
        b=batch();b["records"][0]["retrieved_at"]="2026-12-06T00:00:00+00:00"
        with self.assertRaises(ValueError):replay([b])
    def test_invalid_date(self):
        b=batch();b["records"][0]["published"]="2025-99"
        with self.assertRaises(ValueError):replay([b])
    def test_unreviewed(self):
        b=batch();b["records"][0]["state"]="verified"
        with self.assertRaises(ValueError):replay([b])
    def test_degraded_empty(self):
        b=batch();b["records"]=[];b["reports"]=[{"source":"crossref","status":"error","retrieved_at":T,"records":0}];b["status"]="degraded"
        d=replay([b]);self.assertEqual(d["documents"],[]);self.assertEqual(d["batch_reports"][0]["status"],"degraded")
if __name__=="__main__":unittest.main()
