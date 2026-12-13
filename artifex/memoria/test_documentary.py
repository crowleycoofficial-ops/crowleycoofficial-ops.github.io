import json
from pathlib import Path
import tempfile
import unittest

from artifex.episteme.ledger import canonical, sha
from artifex.memoria.documentary import FILES, Store, read_capture, validate_capture
from substack_errata import ERRATA


def fixture():
    passages, archived, miners, bibliotheca, graph = [], [], [], [], []
    search = {"fr": [], "en": []}
    for ident, erratum in ERRATA.items():
        route = "notes/substack/" + ident
        anchor = "erratum-" + erratum["id"]
        passages.append({"id": ident, "route": route, "anchor": anchor, "text": erratum["text"],
                         "sources": erratum["sources"]})
        original = "Historical claim: " + ident
        url = "https://example.test/" + ident
        archived.append({"id": ident, "text": original, "url": url})
        miners.append({"id": ident, "text_sha256": sha(original.encode())})
        bibliotheca.append({"id": ident})
        graph.append({"id": ident, "route": route, "source": url})
        for lang in search:
            search[lang].append({"route": route, "anchor": anchor, "text": erratum["text"][lang]})
    return {name: canonical(doc) for name, doc in {
        "assistant-corpus.json": {"passages": passages},
        "substack-corpus.json": {"articles": archived},
        "substack-miners.json": {"records": miners},
        "substack-bibliotheca.json": {"nodes": bibliotheca},
        "substack-convergentia.json": {"records": graph, "relations": []},
        **{f"quaestio-{lang}.json": {"entries": rows} for lang, rows in search.items()},
    }.items()}


class DocumentaryTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.store = Store(self.root / "store")
        self.files = fixture()
        self.first = self.store.capture(self.files, None)

    def test_checkpoint_roundtrip_and_rollback(self):
        second_files = dict(self.files, **{"substack.json": b'{"revision":2}'})
        second = self.store.capture(second_files, self.first["head"])
        rolled = self.store.rollback(self.first["snapshot"], second["head"])
        self.assertEqual(self.store.verify(rolled["head"])["snapshots"], 2)
        target = self.root / "restored"
        self.store.restore(self.first["snapshot"], target)
        self.assertEqual(read_capture(target), self.files)
        self.assertEqual(len(json.loads((target / "MEMORIA-RESTORE.json").read_bytes())["files"]), 7)
        with self.assertRaises(ValueError):
            self.store.restore(self.first["snapshot"], target)

    def test_stale_writer_rejected_without_new_event(self):
        with self.assertRaisesRegex(ValueError, "Tête modifiée"):
            self.store.capture(self.files, None)
        self.assertEqual(len(self.store.history()), 1)

    def test_index_reintroduction_even_without_anchor(self):
        candidate = dict(self.files)
        path = "quaestio-en.json"
        doc = json.loads(candidate[path])
        doc["entries"].append(dict(doc["entries"][0], anchor="", text="Obsolete claim"))
        candidate[path] = canonical(doc)
        with self.assertRaisesRegex(ValueError, "unreviewed_index_entry"):
            self.store.capture(candidate, self.first["head"])
        self.assertEqual(self.store.head(), self.first["head"])

    def test_publication_requires_sealed_documentary_inputs(self):
        manifest = {"schema": "lf.site.release.v1", "commit": "fixture",
                    "files": {name: sha(self.files[name]) for name in FILES}}
        files = dict(self.files, **{"site-release.json": canonical(manifest)})
        with self.assertRaisesRegex(ValueError, "non couverts"):
            validate_capture(files, require_release=True)
        with self.assertRaisesRegex(ValueError, "Manifeste de diffusion incohérent"):
            manifest["files"]["assistant-corpus.json"] = "0" * 64
            validate_capture(dict(files, **{"site-release.json": canonical(manifest)}))

    def test_corrupted_blob_rejected_before_restore(self):
        manifest = self.store.manifest(self.first["snapshot"])
        blob = manifest["files"]["assistant-corpus.json"]
        (self.store.objects / blob).write_bytes(b"damaged")
        with self.assertRaisesRegex(ValueError, "Objet altéré"):
            self.store.verify(self.first["head"])
        with self.assertRaisesRegex(ValueError, "Objet altéré"):
            self.store.restore(self.first["snapshot"], self.root / "unsafe")
        self.assertFalse((self.root / "unsafe").exists())


if __name__ == "__main__":
    unittest.main()
