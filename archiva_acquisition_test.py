import json, tempfile, unittest, shutil
from pathlib import Path
from archiva_acquisition import audit
from archiva_provenance_test import fixture,sources,envelope,metadata
from technical_library_test import pdf_fixture
from technical_library import sha
class AcquisitionTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name);(self.root/"data").mkdir();(self.root/"library-input").mkdir()
        (self.root/"data"/"archiva-publica-sources.json").write_text(json.dumps(sources()))
        self.path=self.root/"library-input"/"fixture.pdf";pdf_fixture(self.path)
        self.record=fixture(sha(self.path),self.path.stat().st_size)
    def write(self,state="approved",with_file=True):
        self.record["decision"]=state
        (self.root/"data"/"archiva-publica-provenance.json").write_text(json.dumps(envelope(self.record)))
        self.path.with_suffix(".pdf.json").write_text(json.dumps(metadata(self.record)))
        if not with_file:self.path.unlink()
    def test_exact(self):
        self.write();r=audit(self.root)
        self.assertEqual(r["counts"]["preserved-exact"],1);self.assertEqual(r["preserved_bytes"],self.record["bytes"])
    def test_missing(self):
        self.write(with_file=False);self.assertEqual(audit(self.root)["counts"]["approved-missing"],1)
    def test_tamper(self):
        self.write();self.path.write_bytes(self.path.read_bytes()+b"x")
        self.assertEqual(audit(self.root)["counts"]["approved-mismatch"],1)
    def test_reference_only(self):
        self.write("reference-only");r=audit(self.root)
        self.assertEqual(r["counts"]["reference-only"],1);self.assertEqual(r["preserved_bytes"],0);self.assertEqual(r["unadmitted_local_files"],1)
    def test_revoked(self):
        self.write("revoked");self.assertEqual(audit(self.root)["counts"]["preserved-exact"],0)
    def test_duplicate_local(self):
        self.write();p=self.path.with_name("copy.pdf")
        shutil.copyfile(self.path,p);shutil.copyfile(self.path.with_suffix(".pdf.json"),p.with_suffix(".pdf.json"))
        self.assertEqual(audit(self.root)["counts"]["approved-mismatch"],1)
    def test_undated_official_publication_exact_bytes(self):
        self.record.update(release="official-publication",release_date=None,
                           release_evidence=self.record["document_url"])
        self.write()
        result=audit(self.root)
        self.assertEqual(result["counts"]["preserved-exact"],1)
        self.assertEqual(result["preserved_bytes"],self.path.stat().st_size)
        self.path.write_bytes(self.path.read_bytes()+b"x")
        self.assertEqual(audit(self.root)["counts"]["approved-mismatch"],1)
    def test_report_no_paths(self):
        self.write();self.assertNotIn("fixture.pdf",str(audit(self.root)))
if __name__=="__main__":unittest.main()
