import unittest
from archive_policy import admission,official_url
class AdmissionTests(unittest.TestCase):
    def setUp(self):
        self.digest="a"*64
        self.meta=dict(author="François Mathieu",provenance="https://example.org/own.pdf",license="Rights reserved",rights_basis="Author permission",publication_status="approved",approved_sha256=self.digest,rights_class="author-owned",rights_review="cleared-for-public-copy-and-index",sensitive_data_review="cleared")
    def test_author(self):self.assertEqual(admission(self.meta,self.digest),"full-text")
    def test_categories(self):
        for k,v in (("third-party","reference-only"),("private-shared","withheld"),("unknown","withheld"),("","unclassified")):
            self.assertEqual(admission(dict(self.meta,rights_class=k),self.digest),v)
    def test_missing_attestation(self):
        for k in ("rights_basis","rights_review","sensitive_data_review","author","provenance","license"):
            self.assertEqual(admission(dict(self.meta,**{k:""}),self.digest),"review-required")
    def test_hash(self):self.assertEqual(admission(self.meta,"b"*64),"review-required")
    def test_official(self):
        m=dict(self.meta,rights_class="official-public-record",author="Agency",provenance="https://example.gov/foia/record.pdf",official_release="public-foia-release")
        self.assertEqual(admission(m,self.digest),"full-text")
        self.assertEqual(admission(m,"b"*64),"review-required")
        self.assertEqual(admission(dict(m,official_release=""),self.digest),"review-required")
    def test_spoofed_host(self):
        for u in ("https://example.gov.evil.test/a","https://example.gov@evil.test/a","https://drive.google.com/file/a","https://example.gov./a","https://example.gov:123/a","https://example.gov/","http://example.gov/a","https://example.gov/a#b"):
            self.assertFalse(official_url(u))
    def test_valid_host(self):
        for u in ("https://www.nasa.gov/a","https://www.dia.mil/a","https://www.defense.gouv.fr/a","https://www.gov.uk/a"):
            self.assertTrue(official_url(u))
if __name__=="__main__":unittest.main()
