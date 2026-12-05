import copy,json,unittest
import test_observatorium_memoria as fixtures
from observatorium_acquisitio import run,TOPICS
from observatorium_memoria import daily
from observatorium_verificatio import digest
from observatorium_redactio import prepare,LIMIT
from observatorium_perennitas import raw_sha
from observatorium_analytica import build
class RedactioTests(unittest.TestCase):
    def setUp(self):
        f=fixtures.MemoriaTests();f.setUp();self.f=f
    def packets(self,archives):
        return prepare(self.f.seed,archives,self.f.build(archives),self.f.h)
    def novel(self,topic):
        def fetch(url):
            data=json.loads(fixtures.fetch(url))
            if "crossref.org" in url:
                item=data["message"]["items"][0]
                data["message"]["items"]=[{**item,"DOI":f"10.1234/novel-{i}"} for i in range(8)]
            return json.dumps(data).encode()
        return run(topic,fetcher=fetch,sleep=lambda _:None)
    def archive(self):
        return daily("2026-12-05",[self.novel(t) for t in TOPICS],digest(self.f.seed))
    def test_existing_only(self):
        files,m=self.packets([self.f.a])
        self.assertEqual(len(files),6);self.assertEqual(sum(r["selected"] for r in m["topics"]),0)
    def test_selection_limit(self):
        files,m=self.packets([self.archive()])
        self.assertTrue(all(r["selected"]==LIMIT and r["eligible"]==8 and r["deferred"]==3 for r in m["topics"]))
    def test_replay_deterministic(self):
        a=self.archive();self.assertEqual(self.packets([a]),self.packets([copy.deepcopy(a)]))
    def test_dossier_replay(self):
        files,m=self.packets([self.archive()])
        for t in TOPICS:
            ledger,draft,dossier=[json.loads(files[f"{t}/{n}.json"]) for n in ("ledger","draft","dossier")]
            self.assertEqual(build(ledger,draft),dossier)
            for c in dossier["claims"]:
                self.assertEqual(c["class"],"INCERTITUDO")
                self.assertEqual(c["assessment"],"unassessed")
                self.assertTrue(all(r["role"]=="context" for r in c["references"]))
    def test_manifest(self):
        files,m=self.packets([self.archive()])
        self.assertEqual(m["files"],{k:raw_sha(v) for k,v in sorted(files.items()) if k!="manifest.json"})
        h=m.pop("manifest_sha256");self.assertEqual(h,digest(m))
    def test_invalid_memory(self):
        a=self.archive();index=self.f.build([a]);index["days"]=2
        with self.assertRaises(ValueError):prepare(self.f.seed,[a],index,self.f.h)
    def test_no_archive(self):
        with self.assertRaises(ValueError):self.packets([])
    def test_second_day_repeated(self):
        a=self.archive();b=daily("2026-12-06",a["batches"],a["sha256"])
        _,m=self.packets([a,b]);self.assertEqual(sum(r["selected"] for r in m["topics"]),0)
if __name__=="__main__":unittest.main()
