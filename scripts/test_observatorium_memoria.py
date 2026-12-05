import copy,json,unittest
from urllib.error import URLError
from observatorium_acquisitio import run,TOPICS
from observatorium_verificatio import replay,digest
from observatorium_memoria import daily,rebuild,summary,validate_seed,MAX_DAYS
from test_observatorium_acquisitio import FIXTURES
def fetch(url):
    return json.dumps(FIXTURES["crossref" if "crossref.org" in url else "zenodo" if "zenodo.org" in url else "europe-pmc"]).encode()
def batch(t):return run(t,fetcher=fetch,sleep=lambda _:None)
class MemoriaTests(unittest.TestCase):
    def setUp(self):
        self.seed=batch("metrology");self.h=replay([self.seed])["ledger_sha256"]
        self.batches=[batch(t) for t in TOPICS]
        self.a=daily("2026-12-05",self.batches,digest(self.seed))
    def build(self,archives):return rebuild(self.seed,archives,self.h)
    def test_seed(self):
        self.assertEqual(validate_seed(self.seed,self.h),self.seed)
        with self.assertRaises(ValueError):validate_seed(self.seed,"0"*64)
    def test_replay(self):
        self.assertEqual(self.build([self.a]),self.build([copy.deepcopy(self.a)]))
        self.assertEqual(len(self.build([self.a])["documents"]),3)
    def test_cross_day_dedup(self):
        b=daily("2026-12-06",self.batches,self.a["sha256"])
        old=self.build([self.a]);new=self.build([self.a,b])
        self.assertEqual(len(new["documents"]),3)
        self.assertEqual(summary(old,new,b)["review_queue"],[])
    def test_chain(self):
        b=daily("2026-12-06",self.batches,"0"*64)
        with self.assertRaises(ValueError):self.build([self.a,b])
    def test_tamper(self):
        self.a["batches"][0]["records"][0]["title"]="changed"
        with self.assertRaises(ValueError):self.build([self.a])
    def test_duplicate_day(self):
        b=daily("2026-12-05",self.batches,self.a["sha256"])
        with self.assertRaises(ValueError):self.build([self.a,b])
    def test_missing_topic(self):
        with self.assertRaises(ValueError):daily("2026-12-05",self.batches[:-1],digest(self.seed))
    def test_limit(self):
        with self.assertRaises(ValueError):self.build([self.a]*(MAX_DAYS+1))
    def test_degraded(self):
        def fail(_):raise URLError("synthetic outage")
        b=run("energy",fetcher=fail,sleep=lambda _:None)
        a=daily("2026-12-05",[b if x["topic"]=="energy" else x for x in self.batches],digest(self.seed))
        self.assertEqual(summary(self.build([]),self.build([a]),a)["status"],"degraded")
    def test_no_promotion(self):
        self.assertTrue(all(x["review_state"]=="requires_review" and x["independent_evidence_count"] is None for x in self.build([self.a])["documents"]))
if __name__=="__main__":unittest.main()
