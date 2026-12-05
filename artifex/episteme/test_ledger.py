import copy,unittest,sys
from pathlib import Path
from ledger import append,replay,make_ledger,event_hash,bi,TRANSITIONS
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"dialectica"))
from build_cases import experiments

class LedgerTests(unittest.TestCase):
    def setUp(self):
        rows,_=experiments();self.cases={r["id"]:r for r in rows}
        self.claims,self.events=make_ledger(self.cases)
    def replay(self,until=None):
        return replay(self.claims,self.events,self.cases,until)
    def rehash(self):
        last=None
        for e in self.events:
            e["previous_event_sha256"]=last
            e["event_sha256"]=event_hash(e)
            last=e["event_sha256"]
    def test_final(self):
        self.assertEqual({k:v["state"] for k,v in self.replay().items()},
                         {"E01":"supported","E02":"refuted","E03":"uncertain","E04":"refuted","E05":"underdetermined"})
    def test_historical_replay(self):
        self.assertEqual(self.replay(0),{})
        self.assertEqual({k:v["state"] for k,v in self.replay(5).items()},
                         {"E01":"unknown","E02":"hypothesis","E03":"hypothesis","E04":"hypothesis","E05":"unknown"})
        self.assertEqual(self.replay(6)["E01"]["state"],"supported")
        self.assertEqual(self.replay(6)["E02"]["state"],"hypothesis")
    def test_bad_step(self):
        for step in (-1,11,True):
            with self.assertRaises(ValueError):self.replay(step)
    def test_tamper(self):
        self.events[5]["reason"]["fr"]="modifié"
        with self.assertRaises(ValueError):self.replay()
    def test_reorder(self):
        self.events[5],self.events[6]=self.events[6],self.events[5]
        with self.assertRaises(ValueError):self.replay()
    def test_missing_evidence(self):
        self.events[5]["evidence"]=[];self.rehash()
        with self.assertRaises(ValueError):self.replay()
    def test_wrong_evidence(self):
        self.events[5]["evidence"]=self.cases["D02"]["evidence"];self.rehash()
        with self.assertRaises(ValueError):self.replay()
    def test_wrong_case(self):
        self.events[5]["case"]="D02";self.rehash()
        with self.assertRaises(ValueError):self.replay()
    def test_invalid_revision(self):
        self.events[5]["revision"]=3;self.rehash()
        with self.assertRaises(ValueError):self.replay()
    def test_invalid_transition(self):
        self.events[5]["state"]="unknown";self.rehash()
        with self.assertRaises(ValueError):self.replay()
    def test_revision_retains_old(self):
        old=copy.deepcopy(self.events)
        append(self.events,"E01","uncertain",bi("Exercice de réouverture.","Reopening exercise."),self.cases["D01"]["evidence"],"D01")
        self.assertEqual(self.events[:-1],old)
        self.assertEqual(self.replay(10)["E01"]["state"],"supported")
        self.assertEqual(self.replay()["E01"]["state"],"uncertain")
    def test_superseded_needs_replacement(self):
        append(self.events,"E01","superseded",bi("Révision.","Revision."),self.cases["D01"]["evidence"],"D01")
        with self.assertRaises(ValueError):self.replay()
    def test_determinism(self):
        a,b=make_ledger(self.cases)
        self.assertEqual((a,b),(self.claims,self.events))
if __name__=="__main__":unittest.main()
