"""Synthetic, non-sensitive PDF fixture tests."""
import json, tempfile, unittest, shutil
from pathlib import Path
import technical_library as lib

def pdf_fixture(path):
    text = b'BT /F1 14 Tf 50 700 Td (Test documentation of ceramic materials and thermal expansion.) Tj ET'
    objects = [
      b'<< /Type /Catalog /Pages 2 0 R >>',
      b'<< /Type /Pages /Kids [3 0 R] /Count 1 >>',
      b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>',
      b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>',
      b'<< /Length '+str(len(text)).encode()+b' >>\nstream\n'+text+b'\nendstream'
    ]
    content = b'%PDF-1.4\n'
    offsets = []
    for i, obj in enumerate(objects,1):
        offsets.append(len(content))
        content += str(i).encode()+b' 0 obj\n'+obj+b'\nendobj\n'
    xref = len(content)
    content += b'xref\n0 6\n0000000000 65535 f \n'
    content += b''.join(f'{o:010d} 00000 n \n'.encode() for o in offsets)
    content += b'trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n'+str(xref).encode()+b'\n%%EOF\n'
    path.write_bytes(content)

class ArchiveTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        self.source=self.root/'library-input'
        self.source.mkdir()
        self.out=self.root/'site'
        self.out.mkdir()
        shutil.copyfile(Path(lib.__file__).parent/'technical-library.js', self.root/'technical-library.js')
    def index(self):
        return json.loads((self.out/lib.ASSET/'index.json').read_text())
    def approve(self, path, **extra):
        meta = dict(author='François Mathieu', provenance='Synthetic test fixture', license='Test permission', publication_status='approved', approved_sha256=lib.sha(path), rights_class='author-owned', rights_basis='Synthetic test authorization', rights_review='cleared-for-public-copy-and-index', sensitive_data_review='cleared')
        meta.update(extra)
        path.with_suffix('.pdf.json').write_text(json.dumps(meta))
    def test_empty(self):
        lib.build(self.root,self.out)
        self.assertEqual(self.index()['originals'],0)
    @unittest.skipUnless(shutil.which('pdfinfo') and shutil.which('pdftotext'),'Poppler required')
    def test_duplicate_and_pages(self):
        a=self.source/'example.pdf';pdf_fixture(a)
        b=self.source/'alias.pdf';shutil.copyfile(a,b)
        self.approve(a, title='Materials', version='2', work_id='materials')
        self.approve(b)
        before=a.read_bytes();digest=lib.sha(a)
        lib.build(self.root,self.out)
        index=self.index()
        self.assertEqual(index['originals'],1)
        self.assertEqual(index['source_files'],2)
        rec=index['entries'][0]
        self.assertEqual(rec['sha256'],digest)
        self.assertEqual(rec['page_count'],1)
        self.assertIn('2',[m['version'] for m in rec['records']])
        dest=self.out/lib.ASSET/digest
        self.assertEqual((dest/'original.pdf').read_bytes(),before)
        self.assertEqual(a.read_bytes(),before)
        self.assertEqual(b.read_bytes(),before)
        self.assertEqual(rec['pages_sha256'],lib.sha(dest/'pages.json'))
        pages=json.loads((dest/'pages.json').read_text())['pages']
        self.assertEqual(pages[0]['page'],1)
        self.assertIn('ceramic materials',pages[0]['text'])
        lib.build(self.root,self.out)
        self.assertEqual(self.index(),index)
    def test_bad_input(self):
        (self.source/'bad.pdf').write_text('not a PDF')
        lib.build(self.root,self.out)
        self.assertEqual(self.index()['originals'],0)
        self.assertEqual(self.index()['admission_counts'],{'quarantined':1})
    def test_unreadable_original_retained(self):
        p=self.source/'broken.pdf';p.write_bytes(b'%PDF-1.4\nbroken')
        self.approve(p)
        lib.build(self.root,self.out)
        self.assertEqual(self.index()['entries'][0]['status'],'extraction_failed')
        self.assertEqual((self.out/lib.ASSET/lib.sha(p)/'original.pdf').read_bytes(),p.read_bytes())

    def test_unapproved_and_mismatched_hash_not_published(self):
        p=self.source/'pending.pdf';pdf_fixture(p)
        digest=lib.sha(p)
        lib.build(self.root,self.out)
        self.assertEqual(self.index()['originals'],0)
        self.assertFalse((self.out/lib.ASSET/digest).exists())
        self.approve(p, approved_sha256='0'*64)
        lib.build(self.root,self.out)
        self.assertEqual(self.index()['originals'],0)
        self.assertTrue(p.exists())
    def test_missing_rights_not_published(self):
        p=self.source/'missing.pdf';pdf_fixture(p)
        self.approve(p, license='')
        lib.build(self.root,self.out)
        self.assertEqual(self.index()['originals'],0)
    @unittest.skipUnless(shutil.which('pdfinfo') and shutil.which('pdftotext'),'Poppler required')
    def test_revocation_removes_derivatives(self):
        p=self.source/'revoked.pdf';pdf_fixture(p)
        self.approve(p)
        lib.build(self.root,self.out)
        self.assertEqual(self.index()['originals'],1)
        self.approve(p, publication_status='pending')
        lib.build(self.root,self.out)
        self.assertEqual(self.index()['originals'],0)
        self.assertFalse((self.out/lib.ASSET/lib.sha(p)).exists())
        self.assertTrue(p.exists())

    def test_third_party_never_copied_or_extracted(self):
        from unittest.mock import patch
        p=self.source/'third-party.pdf';pdf_fixture(p)
        self.approve(p,rights_class='third-party')
        with patch.object(lib,'cached_extract',side_effect=AssertionError('unauthorized extraction')):
            lib.build(self.root,self.out)
        self.assertEqual(self.index()['originals'],0)
        self.assertEqual(self.index()['admission_counts'],{'reference-only':1})
        self.assertFalse((self.out/lib.ASSET/lib.sha(p)).exists())
    def test_shared_and_unknown(self):
        from unittest.mock import patch
        for category in ('private-shared','unknown',''):
            p=self.source/(category or 'unclassified');p=p.with_suffix('.pdf');pdf_fixture(p)
            self.approve(p,rights_class=category)
        with patch.object(lib,'cached_extract',side_effect=AssertionError('unauthorized extraction')):
            lib.build(self.root,self.out)
        self.assertEqual(self.index()['originals'],0)
    def test_legacy_approval_not_sufficient(self):
        p=self.source/'legacy.pdf';pdf_fixture(p)
        p.with_suffix('.pdf.json').write_text(json.dumps(dict(author='Other',provenance='Public',license='Unknown',publication_status='approved',approved_sha256=lib.sha(p))))
        lib.build(self.root,self.out)
        self.assertEqual(self.index()['originals'],0)
    def test_official_requires_public_provenance(self):
        from unittest.mock import patch
        p=self.source/'official.pdf';pdf_fixture(p)
        self.approve(p,rights_class='official-public-record',author='Synthetic Agency',official_release='public-declassified-release',provenance='https://drive.google.com/file/d/test')
        with patch.object(lib,'cached_extract',side_effect=AssertionError('unauthorized extraction')):
            lib.build(self.root,self.out)
        self.assertEqual(self.index()['originals'],0)
    @unittest.skipUnless(shutil.which('pdfinfo') and shutil.which('pdftotext'),'Poppler required')
    def test_cleared_official_fixture(self):
        p=self.source/'official.pdf';pdf_fixture(p)
        from archiva_provenance_test import fixture, sources, envelope
        x=fixture(lib.sha(p),p.stat().st_size)
        (self.root/'data').mkdir()
        (self.root/'data'/'archiva-publica-sources.json').write_text(json.dumps(sources()))
        (self.root/'data'/'archiva-publica-provenance.json').write_text(json.dumps(envelope(x)))
        self.approve(p,rights_class='official-public-record',author='Synthetic Agency',official_release=x['release'],provenance=x['document_url'],edition=x['edition'],archive_record_id=x['id'])
        lib.build(self.root,self.out)
        self.assertEqual(self.index()['originals'],1)
        self.assertEqual(self.index()['admission_counts'],{'full-text':1})
    def test_official_sidecar_cannot_bypass_registry(self):
        from unittest.mock import patch
        p=self.source/'official.pdf';pdf_fixture(p)
        self.approve(p,rights_class='official-public-record',author='Synthetic Agency',official_release='public-foia-release',provenance='https://www.archives.gov/test/fixture.pdf')
        with patch.object(lib,'cached_extract',side_effect=AssertionError('unauthorized extraction')):
            lib.build(self.root,self.out)
        self.assertEqual(self.index()['admission_counts'],{'provenance-review-required':1})
    def test_missing_privacy_review(self):
        p=self.source/'pending-review.pdf';pdf_fixture(p)
        self.approve(p,sensitive_data_review='')
        lib.build(self.root,self.out)
        self.assertEqual(self.index()['originals'],0)
    def test_other_author_not_owner(self):
        p=self.source/'other.pdf';pdf_fixture(p)
        self.approve(p,author='Other author')
        lib.build(self.root,self.out)
        self.assertEqual(self.index()['originals'],0)

if __name__=='__main__': unittest.main()
