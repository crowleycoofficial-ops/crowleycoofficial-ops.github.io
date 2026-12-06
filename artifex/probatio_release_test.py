"""Local deterministic release tests; no public network calls."""
import hashlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from urllib.parse import urlparse
from artifex.probatio_release import EXTRA, finalize
from verify_public_release import verify

class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        for name in ("index.html", *EXTRA):
            p = self.root / name
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(name.encode())
        self.base = {"schema": "lf.site.release.v1", "commit": "test",
                     "files": {"index.html": hashlib.sha256(b"index.html").hexdigest()}}
        (self.root / "site-release.json").write_text(json.dumps(self.base))

    def test_exact_extension_and_repeat(self):
        r = finalize(self.root)
        self.assertEqual(len(r["files"]), 1 + len(EXTRA))
        self.assertEqual(r, finalize(self.root))

    def test_missing_asset_fails_closed(self):
        (self.root / EXTRA[-1]).unlink()
        with self.assertRaises(FileNotFoundError):
            finalize(self.root)
        self.assertEqual(json.loads((self.root / "site-release.json").read_text()), self.base)

    def test_changed_base_fails_closed(self):
        (self.root / "index.html").write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "Base release changed"):
            finalize(self.root)

    def opener(self, req, timeout):
        path = urlparse(req.full_url).path.removeprefix("/")
        if not path or path.endswith("/"):
            path += "index.html"
        return io.BytesIO((self.root / path).read_bytes())

    def test_stream_public_verification(self):
        r = finalize(self.root)
        self.assertEqual(verify(self.root, "https://example.invalid", attempts=1, opener=self.opener), r)

    def test_tampered_public_asset_rejected(self):
        finalize(self.root)
        (self.root / "master/oculus-master.glb.gz").write_bytes(b"tampered")
        with self.assertRaisesRegex(ValueError, "Public byte mismatch"):
            verify(self.root, "https://example.invalid", attempts=1, opener=self.opener)

    def test_wrong_public_manifest_rejected(self):
        finalize(self.root)
        with self.assertRaisesRegex(ValueError, "Public release mismatch"):
            verify(self.root, "https://example.invalid", attempts=1,
                   opener=lambda req, timeout: io.BytesIO(json.dumps(self.base).encode()))
