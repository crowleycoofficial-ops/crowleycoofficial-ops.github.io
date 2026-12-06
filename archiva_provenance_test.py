import copy,json,tempfile,unittest
from pathlib import Path
import archiva_provenance as p

def sources():
    return json.loads((Path(__file__).parent/"data"/"archiva-publica-sources.json").read_text(encoding="utf-8"))
def fixture(digest="a"*64,size=100):
    return dict(id="synthetic-edition",source_id="us-foia",accession="TEST-001",edition="released-v1",title="Synthetic administrative record",
                document_url="https://www.archives.gov/test/fixture.pdf",release="public-foia-release",release_evidence="https://www.archives.gov/test/release",
                release_date="2025-01-01",decision="approved",rights=dict(basis="explicit-permission",evidence_url="https://www.archives.gov/test/permission",note="Synthetic permission"),
                privacy="cleared",annexes="cleared",scope="historical-administrative",sha256=digest,bytes=size,review_date="2025-02-01")
def envelope(x):return dict(schema=p.SCHEMA,records=[x])
def metadata(x):
    return dict(author="Synthetic agency",license="Synthetic permission",rights_basis="Synthetic authorization",rights_review="cleared-for-public-copy-and-index",sensitive_data_review="cleared",
                rights_class="official-public-record",publication_status="approved",approved_sha256=x["sha256"],archive_record_id=x["id"],provenance=x["document_url"],official_release=x["release"],edition=x["edition"])
class ProvenanceTests(unittest.TestCase):
    def validate(self,x):return p.validate(envelope(x),sources())
    def test_exact_edition(self):
        x=fixture();self.assertTrue(p.official_admission(metadata(x),x["sha256"],x["bytes"],self.validate(x)))
    def test_no_registry(self):
        x=fixture();self.assertFalse(p.official_admission(metadata(x),x["sha256"],x["bytes"],{}))
    def test_mismatch(self):
        x=fixture();reg=self.validate(x)
        for k,v in (("edition","other"),("provenance","https://www.archives.gov/test/other.pdf"),("official_release","official-publication"),("archive_record_id","other")):
            self.assertFalse(p.official_admission(dict(metadata(x),**{k:v}),x["sha256"],x["bytes"],reg))
        self.assertFalse(p.official_admission(metadata(x),x["sha256"],101,reg))
        self.assertFalse(p.official_admission(metadata(x),"b"*64,x["bytes"],reg))
    def test_reference_only_and_revocation(self):
        for state in ("reference-only","revoked"):
            x=fixture();x["decision"]=state
            self.assertFalse(p.official_admission(metadata(x),x["sha256"],x["bytes"],self.validate(x)))
    def test_communication_pointer_not_document_source(self):
        from archiva_publica import COMMUNICATION_ONLY
        for key,url in COMMUNICATION_ONLY.items():
            x=fixture();x.update(source_id=key,document_url=url,release_evidence=url)
            with self.assertRaises(ValueError):self.validate(x)
    def test_unknown_rights(self):
        x=fixture();x["rights"]["basis"]="unknown"
        with self.assertRaises(ValueError):self.validate(x)
    def test_missing_rights_evidence(self):
        x=fixture();x["rights"]["evidence_url"]=None
        with self.assertRaises(ValueError):self.validate(x)
    def test_privacy_and_annexes(self):
        for k in ("privacy","annexes"):
            x=fixture();x[k]="pending"
            with self.assertRaises(ValueError):self.validate(x)
    def test_unrelated_hosts(self):
        for k in ("document_url","release_evidence"):
            x=fixture();x[k]="https://drive.google.com/test/file"
            with self.assertRaises(ValueError):self.validate(x)
        x=fixture();x["rights"]["evidence_url"]="https://www.nasa.gov/test/rights"
        with self.assertRaises(ValueError):self.validate(x)
    def test_invalid_date(self):
        x=fixture();x["release_date"]="2026-01-01"
        with self.assertRaises(ValueError):self.validate(x)
    def test_unknown_posting_date_requires_direct_official_evidence(self):
        x=fixture();x.update(release="official-publication",release_date=None)
        with self.assertRaises(ValueError):self.validate(x)
        x["release_evidence"]=x["document_url"]
        self.assertIn(x["id"],self.validate(x))
        x["release"]="public-foia-release"
        with self.assertRaises(ValueError):self.validate(x)
    def test_missing_hash(self):
        x=fixture();x.update(sha256=None,bytes=None)
        with self.assertRaises(ValueError):self.validate(x)
        x["decision"]="reference-only";self.assertIn(x["id"],self.validate(x))
    def test_duplicate_edition(self):
        x=fixture();y=dict(x,id="second",sha256="b"*64)
        with self.assertRaises(ValueError):p.validate(dict(schema=p.SCHEMA,records=[x,y]),sources())
    def test_scope_and_size(self):
        for k,v in (("scope","other"),("bytes",p.MAX_BYTES+1),("bytes",True)):
            with self.assertRaises(ValueError):self.validate(dict(fixture(),**{k:v}))
    def test_summary_has_no_record_details(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);(root/"data").mkdir()
            (root/"data"/"archiva-publica-sources.json").write_text(json.dumps(sources()))
            (root/"data"/"archiva-publica-provenance.json").write_text(json.dumps(envelope(fixture())))
            out=root/"out";out.mkdir();r=p.publish(root,out)
            self.assertEqual(r["counts"]["approved"],1)
            self.assertNotIn("Synthetic administrative record",str(r))
if __name__=="__main__":unittest.main()
