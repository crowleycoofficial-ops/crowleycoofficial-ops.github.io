import unittest,copy
import test_observatorium_memoria as fixtures
from observatorium_speculum import aggregate
from observatorium_memoria import daily
from observatorium_verificatio import digest
class SpeculumTests(unittest.TestCase):
    def setUp(self):
        f=fixtures.MemoriaTests();f.setUp();self.f=f
    def test_seed_only(self):
        f=self.f;s=aggregate(f.seed,[],f.build([]))
        self.assertEqual(s["archive_days"],0);self.assertEqual(s["latest_reports"],[])
    def test_aggregate(self):
        f=self.f;s=aggregate(f.seed,[f.a],f.build([f.a]))
        self.assertEqual(s["archive_days"],1);self.assertEqual(len(s["latest_reports"]),15)
        self.assertEqual(s["history"][0]["records"],15)
        self.assertEqual(s["history"][0]["new_ids"],0)
        self.assertEqual(s["history"][0]["repeated_notices"],15)
        self.assertEqual(s["document_ids"],3)
    def test_second_day(self):
        f=self.f;b=daily("2026-12-06",f.batches,f.a["sha256"])
        s=aggregate(f.seed,[f.a,b],f.build([f.a,b]))
        self.assertEqual([x["cumulative_ids"] for x in s["history"]],[3,3])
    def test_mismatch(self):
        f=self.f;i=f.build([f.a]);i["days"]=2
        with self.assertRaises(ValueError):aggregate(f.seed,[f.a],i)
    def test_no_individual_records(self):
        f=self.f;s=aggregate(f.seed,[f.a],f.build([f.a]))
        self.assertNotIn("documents",s);self.assertNotIn("doi",str(s).lower())
    def test_digest(self):
        f=self.f;s=aggregate(f.seed,[f.a],f.build([f.a]));h=s.pop("snapshot_sha256")
        self.assertEqual(h,digest(s))
if __name__=="__main__":unittest.main()
