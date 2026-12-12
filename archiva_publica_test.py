import copy,json,unittest,tempfile
from pathlib import Path
from html import escape
import archiva_publica as a
class SourcesTests(unittest.TestCase):
    def setUp(self):self.data=json.loads((Path(__file__).parent/"data"/"archiva-publica-sources.json").read_text())
    def test_seed(self):self.assertEqual(len(a.validate(self.data)["sources"]),56)
    def test_no_promotion(self):
        for k,v in (("rights","approved"),("status","full-text")):
            d=copy.deepcopy(self.data);d["sources"][0][k]=v
            with self.assertRaises(ValueError):a.validate(d)
    def test_private_or_spoofed_host(self):
        for u in ("https://drive.google.com/file/x","https://www.archives.gov.example.org/x","https://www.archives.gov@evil.org/x"):
            d=copy.deepcopy(self.data);d["sources"][0]["url"]=u
            with self.assertRaises(ValueError):a.validate(d)
    def test_communication_only(self):
        x=next(x for x in self.data["sources"] if x["id"]=="us-pursue-announcement")
        self.assertEqual(x["url"],a.COMMUNICATION_ONLY[x["id"]])
        self.assertNotIn("www.war.gov",a.HOSTS["US"])
        x["url"]="https://www.war.gov/other"
        with self.assertRaises(ValueError):a.validate(self.data)
    def test_civil_references_exact(self):
        for key,(url,country,kind) in a.CIVIL_REFERENCE_ONLY.items():
            for field,value in (("url",url+"/other"),("country","ZZ"),("kind","reuse-guidance")):
                d=copy.deepcopy(self.data)
                next(x for x in d["sources"] if x["id"]==key)[field]=value
                with self.assertRaises(ValueError):a.validate(d)
    def test_duplicate(self):
        self.data["sources"].append(self.data["sources"][0])
        with self.assertRaises(ValueError):a.validate(self.data)
    def test_publication(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp);a.publish(Path(__file__).parent,out)
            self.assertEqual(json.loads((out/"archiva-publica-sources.json").read_text()),self.data)
            for lang in ("fr","en"):
                markup=a.render(lang,self.data,out,lambda d,p:p)
                self.assertIn('href="archiva-publica-sources.json"',markup)
                self.assertEqual(markup.count('class="discovery-record"'),len(self.data["sources"]))
                for record in self.data["sources"]:
                    self.assertIn(f'href="{escape(record["url"],quote=True)}"',markup)
if __name__=="__main__":unittest.main()
