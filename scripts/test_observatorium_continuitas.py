import copy,unittest,json
from urllib.error import URLError
from observatorium_acquisitio import run,TOPICS
from observatorium_continuitas import advance,state_of,restore_state,queue
from test_observatorium_acquisitio import FIXTURES
def fetch(url):
    return json.dumps(FIXTURES["crossref" if "crossref.org" in url else "zenodo" if "zenodo.org" in url else "europe-pmc"]).encode()
def batch(topic):
    return run(topic,fetcher=fetch,sleep=lambda _:None)
class ContinuityTests(unittest.TestCase):
    def setUp(self):
        self.seed=batch("metrology");self.batches=[batch(t) for t in TOPICS]
    def test_initial(self):
        s,l,q,r=advance(None,self.batches,self.seed)
        self.assertEqual(r["records_this_cycle"],15)
        self.assertEqual(r["acquisition_status"],"ok")
        self.assertEqual(l,restore_state(s))
        self.assertEqual(len(q["items"]),3)
    def test_repeat(self):
        s,l,q,r=advance(None,self.batches,self.seed)
        s2,l2,q2,r2=advance(s,self.batches)
        self.assertEqual(s,s2);self.assertEqual(r2["new_document_ids"],0)
    def test_no_promotion(self):
        s,l,q,r=advance(None,self.batches,self.seed)
        self.assertTrue(all(x["review_state"]=="requires_review" and x["independent_evidence_count"] is None for x in q["items"]))
    def test_state_tamper(self):
        s,_,_,_=advance(None,self.batches,self.seed);s["ledger_sha256"]="0"*64
        with self.assertRaises(ValueError):restore_state(s)
    def test_missing_topic(self):
        with self.assertRaises(ValueError):advance(None,self.batches[:-1],self.seed)
    def test_duplicate_topic(self):
        with self.assertRaises(ValueError):advance(None,[self.batches[0]]*5,self.seed)
    def test_degraded(self):
        def fail(url):raise URLError("synthetic outage")
        b=run("energy",fetcher=fail,sleep=lambda _:None)
        cycles=[b if x["topic"]=="energy" else x for x in self.batches]
        s,l,q,r=advance(None,cycles,self.seed)
        self.assertEqual(r["acquisition_status"],"degraded")
        self.assertEqual(len(q["items"]),3)
        self.assertTrue(any(x["status"]=="degraded" for x in l["batch_reports"]))
    def test_ambiguous_initialization(self):
        with self.assertRaises(ValueError):advance(None,self.batches)
        s,_,_,_=advance(None,self.batches,self.seed)
        with self.assertRaises(ValueError):advance(s,self.batches,self.seed)
    def test_wrong_seed(self):
        with self.assertRaises(ValueError):advance(None,self.batches,batch("materials"))
    def test_capacity(self):
        with self.assertRaises(ValueError):state_of([self.seed]*101)
if __name__=="__main__":unittest.main()
