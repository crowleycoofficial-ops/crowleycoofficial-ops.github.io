import copy,json,tempfile,unittest
from pathlib import Path
from exchange import normalize,compare,build,canonical,git_blob,sha,COMMIT,BLOB,HERE

RAW=(HERE/"fixtures"/"miners-47529083764.json").read_bytes()
def mutated(change):
    d=json.loads(RAW);change(d);raw=canonical(d)
    return normalize(raw,COMMIT,git_blob(raw))

class ExchangeTests(unittest.TestCase):
    def test_exact_upstream(self):
        item=normalize(RAW,COMMIT,BLOB)
        self.assertEqual(item["total"],73)
        self.assertEqual(item["successful_sources"],9)
        self.assertEqual(item["source"]["raw_sha256"],sha(RAW))
        self.assertEqual(item["promotion"],"not-evidence-or-training")
    def test_timeout_not_zero(self):
        row=next(x for x in normalize(RAW,COMMIT,BLOB)["sources"] if x["source"]=="europepmc")
        self.assertEqual(row["total"],6);self.assertIsNone(row["received"]);self.assertIsNone(row["http"])
        self.assertEqual(row["added"],0)
    def test_reject_tamper(self):
        with self.assertRaises(ValueError):normalize(RAW+b" ",COMMIT,BLOB)
    def test_duplicate_source(self):
        with self.assertRaises(ValueError):mutated(lambda d:d["sources"][1].update(source=d["sources"][0]["source"]))
    def test_unknown_source(self):
        with self.assertRaises(ValueError):mutated(lambda d:d["sources"][0].update(source="unknown"))
    def test_invalid_total(self):
        with self.assertRaises(ValueError):mutated(lambda d:d.update(total=74))
    def test_negative_count(self):
        with self.assertRaises(ValueError):mutated(lambda d:d["sources"][0].update(added=-1))
    def test_bool_count(self):
        with self.assertRaises(ValueError):mutated(lambda d:d["sources"][0].update(added=True))
    def test_bad_http(self):
        with self.assertRaises(ValueError):mutated(lambda d:d["sources"][0].update(http=404))
    def test_failed_addition(self):
        with self.assertRaises(ValueError):mutated(lambda d:d["sources"][5].update(added=1))
    def test_bad_schema(self):
        with self.assertRaises(ValueError):mutated(lambda d:d.update(schema=2))
    def test_timezone(self):
        with self.assertRaises(ValueError):mutated(lambda d:d.update(collected_at="2026-12-05T14:11:19"))
    def test_duplicate_key(self):
        raw=RAW.replace(b'"schema": 1',b'"schema": 1, "schema": 1',1)
        with self.assertRaises(ValueError):normalize(raw,COMMIT,git_blob(raw))
    def test_projection(self):
        x=normalize(RAW,COMMIT,BLOB)
        for s in x["sources"]:
            self.assertEqual(set(s),{"source","status","total","added","received","http","response_sha256"})
    def test_replay(self):
        x=normalize(RAW,COMMIT,BLOB)
        self.assertEqual(compare(x,x),{"state":"unchanged","delta":0})
        y=copy.deepcopy(x);y["total"]+=1
        with self.assertRaises(ValueError):compare(x,y)
        y=copy.deepcopy(x);y["collected_at"]="2026-12-04T14:11:19+00:00"
        with self.assertRaises(ValueError):compare(x,y)
    def test_newer(self):
        x=normalize(RAW,COMMIT,BLOB);y=copy.deepcopy(x)
        y["collected_at"]="2026-12-06T14:11:19+00:00"
        self.assertEqual(compare(x,y),{"state":"newer","delta":0})
    def test_deterministic_artifacts(self):
        with tempfile.TemporaryDirectory() as a,tempfile.TemporaryDirectory() as b:
            build(Path(a));build(Path(b))
            for name in ("exchange.json","manifest.json"):
                self.assertEqual((Path(a)/name).read_bytes(),(Path(b)/name).read_bytes())

if __name__=="__main__":unittest.main()
