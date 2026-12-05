import copy, unittest
from observatorium_analytica import build, CLASSES
from observatorium_verificatio import replay, digest
from test_observatorium_verificatio import batch

def ledger():
    return replay([batch(),batch("zenodo","10.1234/other")])
def ref(l,i=0,role="supports"):
    d=l["documents"][i]
    return {"document_id":d["document_id"],"observation_id":d["observations"][0]["observation_id"],"role":role,"locator":"Synthetic metadata record"}
def draft(l,kind="FACTUM"):
    return {"schema_version":"0.5-draft","topic":"materials","title":"Synthetic dossier","claims":[
        {"claim_id":"c-1","class":kind,"statement":"Candidate statement from synthetic fixture.",
         "limitations":"No full text inspected.","test_condition":"Specify measurement and uncertainty." if kind in {"HYPOTHESIS","REPRODUCTIO","FALSIFICATIO"} else None,
         "references":[ref(l,0,"method" if kind=="REPRODUCTIO" else "supports")]+([ref(l,1,"challenges")] if kind=="CONTRADICTIO" else [])}]}
class AnalyticaTests(unittest.TestCase):
    def setUp(self): self.l=ledger();self.d=draft(self.l)
    def reject(self,fn):
        fn(self.d)
        with self.assertRaises((ValueError,KeyError,TypeError)): build(self.l,self.d)
    def test_all_classes(self):
        for kind in CLASSES:
            with self.subTest(kind=kind):
                c=build(self.l,draft(self.l,kind))["claims"][0]
                self.assertEqual(c["class"],kind);self.assertEqual(c["assessment"],"unassessed")
                self.assertIsNone(c["independent_evidence_count"])
    def test_no_promotion(self):
        self.reject(lambda d:d["claims"][0].update(assessment="verified"))
    def test_unknown_class(self):
        self.reject(lambda d:d["claims"][0].update({"class":"TRUTH"}))
    def test_missing_limits(self):
        self.reject(lambda d:d["claims"][0].update(limitations=""))
    def test_hypothesis_condition(self):
        self.reject(lambda d:d["claims"][0].update({"class":"HYPOTHESIS","test_condition":None}))
    def test_ref_document(self):
        self.reject(lambda d:d["claims"][0]["references"][0].update(document_id="missing"))
    def test_ref_observation(self):
        self.reject(lambda d:d["claims"][0]["references"][0].update(observation_id="missing"))
    def test_duplicate_reference(self):
        self.reject(lambda d:d["claims"][0]["references"].append(copy.deepcopy(d["claims"][0]["references"][0])))
    def test_duplicate_claim(self):
        self.reject(lambda d:d["claims"].append(copy.deepcopy(d["claims"][0])))
    def test_fact_without_support(self):
        self.reject(lambda d:d["claims"][0]["references"][0].update(role="context"))
    def test_contradiction_same_document(self):
        self.reject(lambda d:(d["claims"][0].update({"class":"CONTRADICTIO"}),d["claims"][0]["references"].append(ref(self.l,0,"challenges"))))
    def test_reproduction_no_method(self):
        self.reject(lambda d:d["claims"][0].update({"class":"REPRODUCTIO","test_condition":"Synthetic measurement"}))
    def test_no_reference_fact(self):
        self.reject(lambda d:d["claims"][0].update(references=[]))
    def test_uncertainty_no_reference(self):
        d=draft(self.l,"INCERTITUDO");d["claims"][0]["references"]=[]
        self.assertIn("evidence_missing",build(self.l,d)["claims"][0]["flags"])
    def test_topic_mismatch(self):
        self.reject(lambda d:d.update(topic="energy"))
    def test_ledger_tamper(self):
        self.l["documents"][0]["doi"]="changed"
        with self.assertRaises(ValueError):build(self.l,self.d)
    def test_observation_tamper_rehash(self):
        self.l["documents"][0]["observations"][0]["record"]["title"]="Changed"
        self.l["ledger_sha256"]=digest({k:v for k,v in self.l.items() if k!="ledger_sha256"})
        with self.assertRaises(ValueError):build(self.l,self.d)
    def test_determinism(self):
        d=draft(self.l,"CONTRADICTIO");a=build(self.l,d);d["claims"][0]["references"].reverse()
        self.assertEqual(a,build(self.l,d));h=a.pop("dossier_sha256");self.assertEqual(h,digest(a))
    def test_notice(self):
        l=replay([batch(kind="Retracted Publication")]);c=build(l,draft(l))["claims"][0]
        self.assertIn("publication_notice",c["flags"]);self.assertEqual(c["assessment"],"unassessed")
if __name__=="__main__":unittest.main()
