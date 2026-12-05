import unittest
from observatorium_consummatio import (ROUTES,BASE,MAX_RESPONSE,ANCHOR_COMMIT,ANCHOR_MANIFEST,check_snapshot,require_anchor,verify_body,live_check,NoRedirect)
from observatorium_verificatio import digest
def page(route):
    if route.endswith("feed.xml"):return b"<rss version='2.0'><channel/></rss>"
    return ('<html><title>Lux Ferox</title><link href="'+BASE+route+'"><div id="speculum-status"></div></html>').encode()
class ConsummatioTests(unittest.TestCase):
    def test_routes(self):self.assertEqual(len(set(ROUTES)),12)
    def test_positive_http(self):self.assertEqual(live_check(page)["state"],"verified")
    def test_failure_http(self):
        r=live_check(lambda route:b"invalid")
        self.assertEqual(r["state"],"unverified");self.assertEqual(len(r["routes"]),12)
    def test_unknown_route(self):
        with self.assertRaises(ValueError):verify_body("unexpected",b"data")
    def test_large(self):
        with self.assertRaises(ValueError):verify_body(ROUTES[0],b"x"*(MAX_RESPONSE+1))
    def test_feed_root(self):
        with self.assertRaises(ValueError):verify_body("fr/news/feed.xml",b"<html/>")
    def test_redirect(self):self.assertIsNone(NoRedirect().redirect_request(None,None,302,"",None,"https://example.com"))
    def test_anchor(self):require_anchor([{"source_commit":ANCHOR_COMMIT,"manifest_sha256":ANCHOR_MANIFEST}])
    def test_anchor_missing(self):
        with self.assertRaises(ValueError):require_anchor([])
    def test_snapshot(self):
        d={"generated_at":"2026-12-05T00:00:00+00:00","value":1}
        a={**d,"snapshot_sha256":digest(d)};check_snapshot(a,{**d,"generated_at":"2026-12-06T00:00:00+00:00"})
    def test_snapshot_tamper(self):
        with self.assertRaises(ValueError):check_snapshot({"snapshot_sha256":"0"*64},{"value":1})
    def test_snapshot_disagreement(self):
        d={"generated_at":"2026-12-05T00:00:00+00:00","value":1}
        with self.assertRaises(ValueError):check_snapshot({**d,"snapshot_sha256":digest(d)},{"value":2})
if __name__=="__main__":unittest.main()
