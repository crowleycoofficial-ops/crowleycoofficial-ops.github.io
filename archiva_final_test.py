import tempfile,unittest,json
from pathlib import Path
from unittest.mock import patch
import archiva_final as f
from archiva_provenance_test import sources

class FinalTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name);self.out=self.root/"out";self.out.mkdir();(self.root/"data").mkdir()
        self.s=sources();self.put(self.root/"data","archiva-publica-sources.json",self.s)
        self.put(self.out,"archiva-publica-sources.json",self.s)
        self.acq=dict(counts={"preserved-exact":0},preserved_bytes=0)
        self.cat=dict(records=[])
        self.ex=dict(records=[])
        self.put(self.out,"archiva-publica-acquisition.json",self.acq)
        self.put(self.out,"archiva-publica-provenance.json",dict(counts={"approved":0,"reference-only":0,"revoked":0}))
        self.put(self.out,"archiva-publica-catalogue.json",self.cat)
        self.put(self.out,"archiva-publica-exchange.json",self.ex)
        for lang in ("fr","en"):
            d=self.out/lang/"archives"/"publica";d.mkdir(parents=True)
            (d/"index.html").write_text('<section data-archive-catalogue><script src="archiva-catalogue.js"></script></section>')
    def put(self,d,n,x):(d/n).write_text(json.dumps(x))
    def run_audit(self):
        with patch.object(f,"load",return_value={}),patch.object(f,"inspect",return_value=(self.acq,{})),patch.object(f,"build",return_value=self.cat),patch.object(f,"project",return_value=self.ex):
            return f.audit(self.root,self.out)
    def test_empty_is_not_acquisition(self):
        r=self.run_audit();self.assertEqual(r["acquisition_status"],"no-originals-preserved");self.assertEqual(r["preserved_originals"],0)
    def test_exchange_mismatch(self):
        self.put(self.out,"archiva-publica-exchange.json",dict(records=[{"text":"unexpected"}]))
        with self.assertRaises(ValueError):self.run_audit()
    def test_count_mismatch(self):
        self.put(self.out,"archiva-publica-provenance.json",dict(counts={"approved":1}))
        with self.assertRaises(ValueError):self.run_audit()
    def test_missing_page_content(self):
        (self.out/"fr/archives/publica/index.html").write_text("")
        with self.assertRaises(ValueError):self.run_audit()
    def test_acquisition_mismatch(self):
        self.put(self.out,"archiva-publica-acquisition.json",{})
        with self.assertRaises(ValueError):self.run_audit()
if __name__=="__main__":unittest.main()
