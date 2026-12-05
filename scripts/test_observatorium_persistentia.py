import json,tempfile,unittest
from pathlib import Path
from observatorium_persistentia import build,verify,load_tree,restore,verify_archive
from observatorium_perennitas import json_bytes
from observatorium_verificatio import digest
ROOT=Path(__file__).resolve().parents[1]/"data/observatorium"
P=json.loads((ROOT/"empirica-pontius-v1.json").read_text())
N=json.loads((ROOT/"generalisatio-norris-v1.json").read_text())
COMMIT="a"*40
class PersistentiaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.files=build(P,N,COMMIT)
    def test_inventory(self):self.assertEqual(len(self.files),11)
    def test_verify(self):self.assertEqual(verify(self.files)["source_commit"],COMMIT)
    def test_rebuild(self):self.assertEqual(build(P,N,COMMIT),self.files)
    def test_corruption(self):
        f=dict(self.files);f["journal.json"]+=b" "
        with self.assertRaises(ValueError):verify(f)
    def test_missing(self):
        f=dict(self.files);f.pop("index.json")
        with self.assertRaises(ValueError):verify(f)
    def test_extra(self):
        f=dict(self.files);f["extra.json"]=b"{}"
        with self.assertRaises(ValueError):verify(f)
    def test_manifest(self):
        f=dict(self.files);m=json.loads(f["manifest.json"]);m["source_commit"]="b"*40;f["manifest.json"]=json_bytes(m)
        with self.assertRaises(ValueError):verify(f)
    def test_restore(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"restored";restore(self.files,p);self.assertEqual(load_tree(p),self.files)
    def test_no_overwrite(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"restored";restore(self.files,p)
            with self.assertRaises(ValueError):restore(self.files,p)
    def test_symlink(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"restored";restore(self.files,p);(p/"extra").symlink_to(p/"index.json")
            with self.assertRaises(ValueError):load_tree(p)
    def test_archive_path(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"archive";restore(self.files,p/COMMIT)
            self.assertEqual(len(verify_archive(p)),1)
            (p/COMMIT).rename(p/("b"*40))
            with self.assertRaises(ValueError):verify_archive(p)
    def test_review(self):self.assertEqual(verify(self.files)["publication_state"],"not_reviewed")
if __name__=="__main__":unittest.main()
