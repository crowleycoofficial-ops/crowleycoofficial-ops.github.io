import unittest,copy
from test_observatorium_editoria import bundle
from observatorium_hermeneutica import prepare
from observatorium_verificatio import digest
def bi(s):return {"fr":s,"en":s}
def fixture():
    b=bundle();d=b["draft"];d["claims"][0]["class"]="ASSERTIO"
    from observatorium_analytica import build
    dos=build(b["ledger"],d)
    c=d["claims"][0]
    r={"schema":"observatorium.hermeneutica.v1","dossier_sha256":dos["dossier_sha256"],"read_on":"2026-12-05","title":bi("Test"),"summary":bi("Test summary"),"claims":[{"claim_id":c["claim_id"],"statement":bi("Reported statement"),"limitations":bi("Abstract only"),"test_condition":None,"readings":[{"document_id":x["document_id"],"observation_id":x["observation_id"],"role":x["role"],"scope":"abstract","locator":"Abstract","summary":bi("Reported method"),"limits":bi("No reproduction")} for x in c["references"]]}],"comparison":{"status":"not_performed","notes":bi("No comparison")},"reproduction":{"status":"not_performed","plan":bi("Test independently"),"limitations":bi("No data")}}
    return b["ledger"],d,r
class HermeneuticaTests(unittest.TestCase):
    def setUp(self):self.l,self.d,self.r=fixture()
    def reject(self,fn):
        fn(self.r)
        with self.assertRaises(ValueError):prepare(self.l,self.d,self.r)
    def test_roundtrip(self):
        d,p=prepare(self.l,self.d,self.r)
        self.assertEqual(p["publication_state"],"not_reviewed")
        self.assertEqual(p["claims"][0]["assessment"],"unassessed")
        self.assertEqual(p["source_access"],"declared_not_machine_verified")
    def test_digest(self):
        _,p=prepare(self.l,self.d,self.r);h=p.pop("proposal_sha256");self.assertEqual(digest(p),h)
    def test_determinism(self):self.assertEqual(prepare(self.l,self.d,self.r),prepare(self.l,self.d,copy.deepcopy(self.r)))
    def test_wrong_digest(self):self.reject(lambda r:r.update(dossier_sha256="0"*64))
    def test_translation_missing(self):self.reject(lambda r:r["claims"][0]["limitations"].pop("en"))
    def test_reference_missing(self):self.reject(lambda r:r["claims"][0].update(readings=[]))
    def test_wrong_observation(self):self.reject(lambda r:r["claims"][0]["readings"][0].update(observation_id="0"*64))
    def test_metadata_support(self):self.reject(lambda r:r["claims"][0]["readings"][0].update(scope="metadata"))
    def test_comparison(self):self.reject(lambda r:r["comparison"].update(status="comparison_declared"))
    def test_reproduction(self):self.reject(lambda r:r["reproduction"].update(status="verified"))
    def test_approval_not_accepted(self):self.reject(lambda r:r.update(publication_state="approved"))
    def test_date(self):self.reject(lambda r:r.update(read_on="2026-02-31"))
if __name__=="__main__":unittest.main()
