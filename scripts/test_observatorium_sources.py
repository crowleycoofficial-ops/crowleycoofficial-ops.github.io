import copy, json, unittest
from pathlib import Path
from validate_observatorium_sources import validate
DATA=json.loads((Path(__file__).resolve().parents[1]/"data/observatorium/sources.json").read_text(encoding="utf-8"))
class FontesTests(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(validate(DATA),len(DATA["sources"]))
    def reject(self, mutate):
        d=copy.deepcopy(DATA);mutate(d)
        with self.assertRaises((ValueError,TypeError,KeyError)):
            validate(d)
    def test_duplicate(self):
        self.reject(lambda d:d["sources"][1].update(id=d["sources"][0]["id"]))
    def test_bad_url(self):
        self.reject(lambda d:d["sources"][0].update(url="http://example.org"))
    def test_bad_category(self):
        self.reject(lambda d:d["sources"][0].update(categories=["unknown"]))
    def test_missing_translation(self):
        self.reject(lambda d:d["sources"][0]["description"].pop("en"))
    def test_false_connector(self):
        self.reject(lambda d:d["sources"][0].update(connector_status="active"))
    def test_bad_date(self):
        self.reject(lambda d:d["sources"][0].update(checked_on=None))
    def test_scope(self):
        self.reject(lambda d:d["sources"][0].update(scope="private"))
if __name__=="__main__":
    unittest.main()
