import copy,json,unittest
from xml.etree import ElementTree as ET
from observatorium_editoria import render,checked
from observatorium_analytica import build
from observatorium_verificatio import digest
from test_observatorium_analytica import ledger,draft
def bundle():
    l=ledger();dr=draft(l);d=build(l,dr)
    a={"schema_version":"0.6","slug":"synthetic-example","title":{"fr":"Exemple synthétique","en":"Synthetic example"},"summary":{"fr":"Exemple de test.","en":"Test example."},"dossier_sha256":d["dossier_sha256"],"claims":[{"claim_id":"c-1","statement":{"fr":"Observation de test.","en":"Test observation."},"limitations":{"fr":"Aucun texte intégral vérifié.","en":"No full text verified."},"test_condition":None}],"history":[{"version":1,"date":"2026-12-05","note":{"fr":"Exemple initial.","en":"Initial example."}}]}
    r={"article_sha256":digest(a),"dossier_sha256":d["dossier_sha256"],"decision":"approved_for_staging","reviewed_on":"2026-12-05","acknowledged_flags":sorted({f for c in d["claims"] for f in c["flags"]}),"checks":{k:True for k in ("source_content_reviewed","translation_reviewed","limitations_preserved","publication_rights_checked")}}
    return {"ledger":l,"draft":dr,"dossier":d,"article":a,"review":r}
def rebind(b): b["review"]["article_sha256"]=digest(b["article"])
class EditoriaTests(unittest.TestCase):
    def setUp(self):self.b=bundle()
    def reject(self,fn,re=True):
        fn(self.b)
        if re:rebind(self.b)
        with self.assertRaises((ValueError,TypeError,KeyError)):render([self.b])
    def test_render(self):
        f=render([self.b]);self.assertEqual(len(f),8)
        self.assertIn('hreflang="en"',f["fr/news/editions/synthetic-example/index.html"])
        self.assertIn("Aucun texte intégral vérifié.",f["fr/news/editions/synthetic-example/index.html"])
        self.assertIn("No full text verified.",f["en/news/editions/synthetic-example/index.html"])
    def test_determinism(self):self.assertEqual(render([self.b]),render([copy.deepcopy(self.b)]))
    def test_xml(self):
        f=render([self.b]);self.assertEqual(len(ET.fromstring(f["fr/news/editions/feed.xml"]).findall("./channel/item")),1)
        self.assertEqual(len(ET.fromstring(f["observatorium-editions-sitemap.xml"])),4)
    def test_review_digest(self):self.reject(lambda b:b["article"]["title"].update(fr="Modifié"),False)
    def test_review_decision(self):self.reject(lambda b:b["review"].update(decision="draft"))
    def test_missing_ack(self):self.reject(lambda b:b["review"].update(acknowledged_flags=[]))
    def test_missing_review(self):self.reject(lambda b:b["review"]["checks"].update(translation_reviewed=False))
    def test_missing_translation(self):self.reject(lambda b:b["article"]["claims"][0]["limitations"].pop("en"))
    def test_claim_parity(self):self.reject(lambda b:b["article"]["claims"][0].update(claim_id="unknown"))
    def test_no_extra_claim(self):self.reject(lambda b:b["article"]["claims"].append(copy.deepcopy(b["article"]["claims"][0])))
    def test_condition_parity(self):self.reject(lambda b:b["article"]["claims"][0].update(test_condition={"fr":"Test","en":"Test"}))
    def test_slug(self):self.reject(lambda b:b["article"].update(slug="../../other"))
    def test_revision(self):self.reject(lambda b:b["article"]["history"][0].update(version=2))
    def test_review_date(self):self.reject(lambda b:b["review"].update(reviewed_on="2026-12-04"))
    def test_dossier_replay(self):self.reject(lambda b:b["dossier"]["claims"][0].update(assessment="verified"))
    def test_escape(self):
        self.b["article"]["title"]["fr"]="</script><script>alert(1)</script>";rebind(self.b)
        p=render([self.b])["fr/news/editions/synthetic-example/index.html"]
        self.assertNotIn("<script>alert(1)</script>",p);self.assertIn("&lt;script&gt;",p)
    def test_duplicate_slug(self):
        with self.assertRaises(ValueError):render([self.b,self.b])
    def test_multi_index(self):
        b=copy.deepcopy(self.b);b["article"]["slug"]="another-example";rebind(b)
        f=render([self.b,b]);self.assertEqual(len(ET.fromstring(f["en/news/editions/feed.xml"]).findall("./channel/item")),2)
    def test_manifest(self):
        f=render([self.b]);m=json.loads(f["observatorium-editions-manifest.json"])
        self.assertEqual(m["publication_state"],"staged_not_published")
        self.assertEqual(m["files"]["fr/news/editions/feed.xml"],digest(f["fr/news/editions/feed.xml"]))
if __name__=="__main__":unittest.main()
