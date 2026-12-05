import copy,json,tempfile,unittest
from pathlib import Path
from urllib.error import URLError
from observatorium_acquisitio import run
from observatorium_verificatio import replay,digest
from observatorium_analytica import build
from observatorium_editoria import render
from observatorium_perennitas import pack,restore,pipeline,write_new_tree,write_new_file,json_bytes
from test_observatorium_acquisitio import FIXTURES
from test_observatorium_analytica import draft
from test_observatorium_editoria import bundle,rebind

def synthetic():
    def fetch(url):
        source="crossref" if "api.crossref.org" in url else "zenodo" if "zenodo.org" in url else "europe-pmc"
        return json.dumps(FIXTURES[source]).encode()
    b=run("materials",fetcher=fetch,sleep=lambda t:None)
    l=replay([b]);dr=draft(l);d=build(l,dr)
    ed=bundle();ed["article"]["dossier_sha256"]=d["dossier_sha256"]
    ed["review"]["dossier_sha256"]=d["dossier_sha256"]
    ed["review"]["acknowledged_flags"]=sorted({f for c in d["claims"] for f in c["flags"]})
    rebind(ed)
    return [b],dr,ed["article"],ed["review"]
class PerennitasTests(unittest.TestCase):
    def setUp(self):self.inputs=synthetic();self.backup=pack(*self.inputs)
    def test_end_to_end(self):
        files=restore(self.backup);self.assertEqual(len(files),11)
        self.assertIn("staged/fr/news/editions/synthetic-example/index.html",files)
        self.assertEqual(json.loads(files["exchange.json"])["admission_state"],"references_only_not_evidence")
        self.assertEqual(json.loads(files["ledger.json"])["publication_state"],"not_reviewed")
    def test_replay_exact_bytes(self):self.assertEqual(restore(self.backup),pipeline(*self.inputs))
    def test_pack_deterministic(self):self.assertEqual(pack(*self.inputs),self.backup)
    def test_payload_corrupt(self):
        self.backup["payload"]["draft"]["title"]="Changed"
        with self.assertRaises(ValueError):restore(self.backup)
    def test_manifest_corrupt(self):
        self.backup["manifest"]["outputs"]["ledger.json"]["bytes"]+=1
        with self.assertRaises(ValueError):restore(self.backup)
    def test_rehashed_manifest_wrong_output(self):
        self.backup["manifest"]["outputs"]["ledger.json"]["sha256"]="0"*64
        self.backup["manifest_sha256"]=digest(self.backup["manifest"])
        with self.assertRaises(ValueError):restore(self.backup)
    def test_path_injection(self):
        self.backup["manifest"]["outputs"]["../../escape"]={"bytes":0,"sha256":"0"*64}
        self.backup["manifest_sha256"]=digest(self.backup["manifest"])
        with self.assertRaises(ValueError):restore(self.backup)
    def test_review_changed(self):
        self.inputs[3]["decision"]="draft"
        with self.assertRaises(ValueError):pack(*self.inputs)
    def test_restore_tree(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"restore";files=restore(self.backup);write_new_tree(p,files)
            self.assertEqual({str(f.relative_to(p)):f.read_bytes() for f in p.rglob("*") if f.is_file()},files)
            with self.assertRaises(ValueError):write_new_tree(p,files)
    def test_backup_no_overwrite(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"backup.json";write_new_file(p,json_bytes(self.backup))
            with self.assertRaises(ValueError):write_new_file(p,b"changed")
            self.assertEqual(json.loads(p.read_bytes()),self.backup)
    def test_degraded_preserved(self):
        def fetch(url):
            if "zenodo.org" in url:raise URLError("synthetic outage")
            return json.dumps(FIXTURES["crossref" if "crossref.org" in url else "europe-pmc"]).encode()
        b=run("materials",fetcher=fetch,sleep=lambda t:None)
        self.assertEqual(b["status"],"degraded")
        l=replay([b]);self.assertEqual(l["batch_reports"][0]["status"],"degraded")
    def test_empty_batch_rejected(self):
        self.backup["payload"]["batches"]=[]
        self.backup["manifest"]["payload_sha256"]=digest(self.backup["payload"])
        self.backup["manifest_sha256"]=digest(self.backup["manifest"])
        with self.assertRaises(ValueError):restore(self.backup)
if __name__=="__main__":unittest.main()
