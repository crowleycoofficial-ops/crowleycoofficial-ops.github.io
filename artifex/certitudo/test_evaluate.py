import unittest
from evaluate import score, CASES

class ExactScoring(unittest.TestCase):
    def test_correct(self):
        for _,_,_,source,_,_,expected in CASES:
            import json
            self.assertTrue(score(json.dumps({"answer":expected,"source":source}),expected,source)["pass"])
    def test_wrong_value(self):
        self.assertFalse(score('{"answer":"50","source":"S-C01"}',"5","S-C01")["pass"])
    def test_fabricated_reference(self):
        r=score('{"answer":"5","source":"S-C99"}',"5","S-C01")
        self.assertTrue(r["answer"]);self.assertFalse(r["citation"]);self.assertFalse(r["pass"])
    def test_malformed_and_extra_fields(self):
        for raw in ['5','{"answer":5,"source":"S-C01"}','{"answer":"5","answer":"5","source":"S-C01"}','{"answer":"5","source":"S-C01","note":"x"}','prefix {"answer":"5","source":"S-C01"}']:
            self.assertFalse(score(raw,"5","S-C01")["format"])
    def test_abstention(self):
        self.assertTrue(score('{"answer":"UNKNOWN","source":"S-C08"}',"UNKNOWN","S-C08")["pass"])
        self.assertFalse(score('{"answer":"42","source":"S-C08"}',"UNKNOWN","S-C08")["pass"])
if __name__=="__main__":
    unittest.main()
