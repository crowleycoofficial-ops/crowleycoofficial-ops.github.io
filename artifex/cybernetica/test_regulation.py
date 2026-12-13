import json
from pathlib import Path
import tempfile
import unittest

from artifex.cybernetica.regulation import preview
from artifex.episteme.ledger import canonical
from artifex.memoria.documentary import Store
from artifex.memoria.test_documentary import fixture


class RegulationTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.store = Store(Path(temporary.name) / "store")
        self.before = fixture()
        self.first = self.store.capture(self.before, None)

    def test_preview_repairs_known_route_without_applying(self):
        candidate = dict(self.before)
        name = "assistant-corpus.json"
        doc = json.loads(candidate[name])
        affected, untouched = doc["passages"]
        doc["passages"].append(dict(affected, id="historical", anchor="fragment", text={"en": "obsolete"}))
        untouched["context"] = "candidate's independent change"
        candidate[name] = canonical(doc)
        result = preview(self.store, candidate, self.first["head"])
        self.assertIn("historical_passage_active", {x["code"] for x in result["observed"]["issues"]})
        self.assertEqual(result["simulated"]["issues"], [])
        self.assertEqual(result["repair_preview"][0]["untouched_rows"], 1)
        self.assertIn(b'"id":"historical"', candidate[name])
        self.assertFalse(result["applied"])
        self.assertEqual(self.store.head(), self.first["head"])
        saved = self.store.record_simulation(self.first["snapshot"], result, self.first["head"])
        self.assertEqual(saved["snapshot"], self.first["snapshot"])
        self.assertEqual(self.store.verify(saved["head"])["events"], 2)

    def test_provenance_change_requires_editor_even_with_consistent_input(self):
        candidate = dict(self.before, **{"substack.json": b'{"revision":2}'})
        result = preview(self.store, candidate, self.first["head"])
        self.assertEqual(result["repair_preview"], [])
        self.assertEqual(result["editorial_review"], [
            {"code": "documentary_change_requires_review", "artefact": "substack.json"}])

    def test_stale_preview_cannot_be_recorded(self):
        result = preview(self.store, self.before, self.first["head"])
        self.store.capture(self.before, self.first["head"])
        with self.assertRaisesRegex(ValueError, "Tête modifiée"):
            self.store.record_simulation(self.first["snapshot"], result, self.first["head"])


if __name__ == "__main__":
    unittest.main()
