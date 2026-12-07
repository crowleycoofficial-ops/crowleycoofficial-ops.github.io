import json,tempfile,unittest,shutil
from pathlib import Path
import archiva_catalogue as c
from archiva_provenance_test import fixture,sources,envelope,metadata
from technical_library_test import pdf_fixture
from technical_library import sha,build
class CatalogueTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name);(self.root/"data").mkdir();(self.root/"library-input").mkdir()
        self.out=self.root/"out";self.out.mkdir()
        (self.root/"data"/"archiva-publica-sources.json").write_text(json.dumps(sources()))
        shutil.copyfile(Path(__file__).parent/"technical-library.js",self.root/"technical-library.js")
        self.p=self.root/"library-input"/"fixture.pdf";pdf_fixture(self.p)
        self.record=fixture(sha(self.p),self.p.stat().st_size)
    def write(self,state,local=False):
        self.record["decision"]=state
        (self.root/"data"/"archiva-publica-provenance.json").write_text(json.dumps(envelope(self.record)))
        if local:self.p.with_suffix(".pdf.json").write_text(json.dumps(metadata(self.record)))
        else:self.p.unlink()
        build(self.root,self.out)
    def test_reference_not_original(self):
        self.write("reference-only");data=c.publish(self.root,self.out,sources());r=data["records"][0]
        self.assertIsNone(r["original"]);self.assertEqual(r["status"],"reference-only")
        self.assertNotIn("Synthetic permission",str(data));self.assertNotIn("review_date",str(data))
        for l in ("fr","en"):
            html=c.render(l,data,self.out,lambda d,p:p)
            self.assertIn("data-archive-status",html);self.assertIn("data-archive-edition",html)
            self.assertIn(r["source_url"],html);self.assertNotIn("original.pdf",html)
    def test_revoked_hidden(self):
        self.write("revoked");self.assertEqual(c.build(self.root,self.out,sources())["records"],[])
    def test_missing_original(self):
        self.write("approved");r=c.build(self.root,self.out,sources())["records"][0]
        self.assertEqual(r["status"],"approved-missing");self.assertIsNone(r["original"])
    def test_exact_original(self):
        self.write("approved",True);r=c.build(self.root,self.out,sources())["records"][0]
        self.assertEqual(r["original"]["sha256"],self.record["sha256"])
        p=self.out/r["original"]["path"];p.write_bytes(p.read_bytes()+b"x")
        with self.assertRaises(ValueError):c.build(self.root,self.out,sources())
    def test_duplicate_local_fails(self):
        self.write("approved",True);p=self.p.with_name("copy.pdf")
        shutil.copyfile(self.p,p);shutil.copyfile(self.p.with_suffix(".pdf.json"),p.with_suffix(".pdf.json"))
        build(self.root,self.out)
        r=c.build(self.root,self.out,sources())["records"][0]
        self.assertEqual(r["status"],"approved-mismatch");self.assertIsNone(r["original"])
    def test_no_unadmitted_local(self):
        self.write("reference-only",True)
        r=c.build(self.root,self.out,sources())["records"][0]
        self.assertEqual(r["status"],"reference-only");self.assertIsNone(r["original"])
    def test_nine_valid_one_quarantined(self):
        records=[]
        for i in range(10):
            p=self.root/"library-input"/f"case-{i}.pdf"
            pdf_fixture(p)
            p.write_bytes(p.read_bytes()+f"\n% synthetic fixture {i}\n".encode())
            x=fixture(sha(p),p.stat().st_size)
            x.update(id=f"case-{i}",accession=f"TEST-{i:03d}",document_url=f"https://www.archives.gov/test/case-{i}.pdf")
            p.with_suffix(".pdf.json").write_text(json.dumps(metadata(x)))
            records.append(x)
            if i==9:p.write_bytes(p.read_bytes()+b"changed")
        self.p.unlink()
        (self.root/"data"/"archiva-publica-provenance.json").write_text(json.dumps(dict(schema=envelope(records[0])["schema"],records=records)))
        build(self.root,self.out)
        result=c.build(self.root,self.out,sources())
        self.assertEqual(result["counts"]["preserved-exact"],9)
        self.assertEqual(result["counts"]["approved-mismatch"],1)
        self.assertIsNone(next(x for x in result["records"] if x["id"]=="case-9")["original"])
        self.assertTrue((self.root/"library-input"/"case-9.pdf").is_file())
if __name__=="__main__":unittest.main()
