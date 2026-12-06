import unittest
from archiva_exchange import project
from archiva_catalogue import SCHEMA
def fixture():
    return dict(schema=SCHEMA,records=[dict(id="demo",title="Synthetic administrative report",institution="NARA",country="US",accession="TEST",edition="2025",release="official-publication",release_date=None,source_url="https://www.archives.gov/test/report.pdf",status="reference-only",original=None)])
class ExchangeTests(unittest.TestCase):
    def test_metadata_only(self):
        r=project(fixture())["records"][0]
        self.assertEqual(r["coverage"],"metadata-only")
        self.assertEqual(r["evidence_scope"],"bibliographic-only")
        self.assertNotIn("original",r)
    def test_no_private_url(self):
        f=fixture();f["records"][0]["source_url"]="https://drive.google.com/test/file"
        with self.assertRaises(ValueError):project(f)
    def test_no_extra_fields(self):
        f=fixture();f["records"][0]["text"]="Synthetic private text"
        with self.assertRaises(ValueError):project(f)
    def test_no_revoked(self):
        f=fixture();f["records"][0]["status"]="revoked"
        with self.assertRaises(ValueError):project(f)
    def test_no_original_bytes(self):
        f=fixture();f["records"][0].update(status="preserved-exact",original=dict(path="technical-library/test/original.pdf",sha256="a"*64,bytes=100))
        self.assertNotIn("sha256",project(f)["records"][0])
    def test_duplicate(self):
        f=fixture();f["records"]*=2
        with self.assertRaises(ValueError):project(f)
if __name__=="__main__":unittest.main()
