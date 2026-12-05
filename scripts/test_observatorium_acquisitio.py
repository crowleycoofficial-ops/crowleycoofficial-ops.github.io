import json, unittest, io
from urllib.error import HTTPError, URLError
from observatorium_acquisitio import normalize, run, url_for, fetch, LIMIT, MAX_BYTES, NoRedirect, TOPICS
STAMP="2026-12-05T00:00:00+00:00"
FIXTURES={
 "crossref":{"message":{"items":[{"DOI":"10.1234/Example","title":["Sample materials paper"],"published":{"date-parts":[[2025,2]]},"type":"journal-article"}]}},
 "zenodo":{"hits":{"hits":[{"id":123,"metadata":{"title":"Sample dataset","doi":"10.1234/data","publication_date":"2025-03-01","resource_type":{"type":"dataset"}}}]}},
 "europe-pmc":{"resultList":{"result":[{"source":"MED","id":"12345","title":"Sample epidemiology paper","pubYear":"2025","pubType":"article"}]}}
}
class Tests(unittest.TestCase):
    def test_crossref(self):
        r,n=normalize("crossref","materials",FIXTURES["crossref"],STAMP)
        self.assertEqual((r[0]["doi"],r[0]["published"],n),("10.1234/example","2025-02",0))
    def test_zenodo(self):
        r,n=normalize("zenodo","materials",FIXTURES["zenodo"],STAMP)
        self.assertEqual((r[0]["source_record_id"],r[0]["kind"],n),("123","dataset",0))
    def test_pmc(self):
        r,n=normalize("europe-pmc","biomedical",FIXTURES["europe-pmc"],STAMP)
        self.assertEqual((r[0]["url"],n),("https://europepmc.org/article/MED/12345",0))
    def test_malformed(self):
        r,n=normalize("crossref","materials",{"message":{"items":[{}]}},STAMP)
        self.assertEqual((r,n),([],1))
    def test_bound(self):
        r,n=normalize("crossref","materials",{"message":{"items":FIXTURES["crossref"]["message"]["items"]*20}},STAMP)
        self.assertEqual(len(r),LIMIT)
    def test_unreviewed(self):
        b=run("materials",["crossref"],lambda u:json.dumps(FIXTURES["crossref"]).encode(),lambda t:None)
        self.assertEqual(b["status"],"ok")
        self.assertEqual(b["records"][0]["state"],"unreviewed")
        self.assertEqual(len(b["reports"][0]["response_sha256"]),64)
        self.assertNotIn("author",b["records"][0])
    def test_failure(self):
        def fail(u): raise URLError("offline")
        b=run("materials",["crossref"],fail,lambda t:None)
        self.assertEqual((b["status"],b["records"],b["reports"][0]["status"]),("degraded",[],"error"))
    def test_partial(self):
        b=run("materials",["crossref"],lambda u:b'{"message":{"items":[{}]}}',lambda t:None)
        self.assertEqual(b["status"],"degraded")
    def test_topics_closed(self):
        with self.assertRaises(KeyError): url_for("crossref","arbitrary")
    def test_retry(self):
        class O:
            n=0
            def open(self,*a,**k):
                self.n+=1
                if self.n==1: raise HTTPError("https://example.org",429,"limit",{"Retry-After":"3"},None)
                return io.BytesIO(b"{}")
        waits=[]
        self.assertEqual(fetch("https://example.org",O(),waits.append),b"{}")
        self.assertEqual(waits,[3])
    def test_no_retry_403(self):
        class O:
            def open(self,*a,**k): raise HTTPError("https://example.org",403,"forbidden",{},None)
        with self.assertRaises(HTTPError): fetch("https://example.org",O(),lambda t:self.fail("retry"))
    def test_limit_response(self):
        class O:
            def open(self,*a,**k): return io.BytesIO(b"x"*(MAX_BYTES+1))
        with self.assertRaises(ValueError): fetch("https://example.org",O(),lambda t:None)
    def test_redirect_denied(self):
        self.assertIsNone(NoRedirect().redirect_request(None,None,None,None,None,None))
    def test_long_retry_after(self):
        class O:
            def open(self,*a,**k): raise HTTPError("https://example.org",429,"limit",{"Retry-After":"120"},None)
        with self.assertRaises(HTTPError): fetch("https://example.org",O(),lambda t:self.fail("retry"))
if __name__=="__main__": unittest.main()
