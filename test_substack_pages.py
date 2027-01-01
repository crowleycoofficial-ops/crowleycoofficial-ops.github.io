import unittest
import substack_pages as s

class SubstackTests(unittest.TestCase):
    def test_full_html_sanitization(self):
        import substack_full as full
        markup='<p>Title &amp; text</p><img src="https://substack-post-media.s3.amazonaws.com/public/images/example.png" alt="">'
        cleaned=full.sanitize(markup)
        self.assertIn('Title &amp; text',cleaned)
        self.assertIn('loading="lazy"',cleaned)
        for markup in ('<script>alert(1)</script>', '<img src="https://example.com/image.png">', '<a href="javascript:alert(1)">x</a>', '<p onclick="x()">text</p>'):
            with self.assertRaises(ValueError):
                full.sanitize(markup)
    def test_bibliotheca_identifiers(self):
        import substack_bibliotheca as b
        self.assertEqual(b.identifier("https://doi.org/10.1234/ABC"),"doi:10.1234/abc")
        self.assertEqual(b.identifier("https://zenodo.org/records/1234/files/x.pdf"),"zenodo:1234")
        self.assertEqual(b.identifier("https://arxiv.org/pdf/2401.12345v2.pdf"),"arxiv:2401.12345v2")
        self.assertEqual(b.identifier("https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1234"),"ssrn:1234")
        self.assertIsNone(b.identifier("https://doi.org.example.com/10.1234/ABC"))
    def test_approved_pdf_reference(self):
        import hashlib, json, pathlib, tempfile
        import substack_bibliotheca as b
        with tempfile.TemporaryDirectory() as temp:
            out=pathlib.Path(temp); root=out/"technical-library"; root.mkdir()
            raw=b"%PDF-fixture"; digest=hashlib.sha256(raw).hexdigest()
            p=root/digest; p.mkdir(); (p/"original.pdf").write_bytes(raw)
            row={"publication_status":"approved","approved_sha256":digest,"provenance":"https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1234","title":"Test","license":"All rights reserved"}
            (root/"index.json").write_text(json.dumps({"entries":[{"sha256":digest,"records":[row]}]}))
            self.assertEqual(b.approved_pdf_links(out)["ssrn:1234"][0]["sha256"],digest)
            row["publication_status"]="pending"
            (root/"index.json").write_text(json.dumps({"entries":[{"sha256":digest,"records":[row]}]}))
            self.assertEqual(b.approved_pdf_links(out),{})
    def test_propagatio_feeds_and_topics(self):
        import json, pathlib, tempfile, xml.etree.ElementTree as ET
        import substack_propagatio as p
        rows=[dict(id="substack-"+str(i),url=s.SOURCE+"/p/fixture-"+str(i),route="notes/substack/substack-"+str(i),title="Example & science",description="Original metadata only",date="2026-01-0"+str(i+1),topics=["science","ai"] if i==0 else ["science"],coverage="full-text",language="und",text="DO NOT COPY BODY") for i in range(3)]
        with tempfile.TemporaryDirectory() as temp:
            out=pathlib.Path(temp)
            groups=p.publish(out,"https://example.test/",rows)
            self.assertEqual(list(groups),["science"])
            feed=json.loads((out/"substack-feed.json").read_text())
            self.assertEqual([x["id"] for x in feed["items"]],[x["url"] for x in reversed(rows)])
            self.assertNotIn("DO NOT COPY BODY",str(feed))
            self.assertNotIn("date_published",feed["items"][0])
            self.assertEqual(feed["items"][0]["_lux_ferox"]["date_precision"],"day")
            rss=ET.parse(out/"substack-rss.xml")
            self.assertEqual(len(rss.findall("./channel/item")),3)
            self.assertEqual(rss.findtext("./channel/item/title"),"Example & science")
    def test_convergence_preserves_editions(self):
        import substack_convergentia as c
        source="https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1234"
        title="An exact long bibliographic title with enough words"
        research={"publications":[dict(id="p",title=title,doi="10.2139/ssrn.1234",source=source,version="v1")]}
        pdf={"entries":[dict(sha256="a"*64,records=[dict(title=title,provenance=source,work_id="p",version="v2")])]}
        graph=c.build([],research,[],{"nodes":[],"edges":[]},pdf,[])
        self.assertEqual(graph["counts"]["records"],2)
        self.assertEqual(graph["identifier_groups"][0]["identifier"],"ssrn:1234")
        self.assertEqual({x["version"] for x in graph["records"]},{"v1","v2"})
        self.assertEqual({e["type"] for e in graph["relations"]},{"same-identifier","declared-edition-of"})
    def test_convergence_title_is_not_identity(self):
        import substack_convergentia as c
        title="An exact long bibliographic title with enough words"
        row=dict(id="substack-fixture",title=title,route="notes/substack/substack-fixture",url="https://francoismathieu.substack.com/p/fixture",coverage="full-text",topics=["science"])
        research={"publications":[dict(id="p",title=title,doi=None,source="https://example.org/index",version="v1")]}
        graph=c.build([row],research,[],{"nodes":[],"edges":[]},{"entries":[]},[])
        self.assertEqual(graph["identifier_groups"],[])
        self.assertEqual(graph["counts"]["title_candidates"],1)
    def test_bibliotheca_graph(self):
        import substack_bibliotheca as b
        row=dict(id="substack-test",title="Test",url="https://francoismathieu.substack.com/p/test",route="notes/substack/substack-test",references=[dict(url="https://doi.org/10.1234/ABC",kind="doi")],text="10.1234/abc",related_books=["daemon"],matched_publications=[])
        nodes,edges=b.inventory([row])
        self.assertEqual(len(nodes),3)
        self.assertEqual({e["relation"] for e in edges},{"links-to","mentions-identifier","thematic-association"})
        ids={n["id"] for n in nodes}
        self.assertTrue(all(e["from"] in ids and e["to"] in ids for e in edges))
    def test_media_archive_policy(self):
        import substack_media as m
        self.assertTrue(m.allowed("https://substack-post-media.s3.amazonaws.com/public/images/test.png"))
        self.assertFalse(m.allowed("https://substack-post-media.s3.amazonaws.com/private/test.png"))
        self.assertFalse(m.allowed("https://example.com/public/images/test.png"))
        with self.assertRaises(Exception):
            m.inspect(b"<html>not an image</html>")
    def test_documentary_index(self):
        import substack_index as idx
        text,images,links=idx.extract('<p>Artificial intelligence</p><p>Second paragraph</p><a href="https://doi.org/10.1/example">Reference</a>')
        self.assertIn('Second paragraph',text)
        self.assertEqual(idx.reference(links[0])['kind'],'doi')
        self.assertEqual(' '.join(idx.chunks(text,12)), ' '.join(text.split()))
        self.assertIn('ai',idx.topics('Artificial intelligence','',text))
    def test_historical_seed(self):
        import pathlib
        path = pathlib.Path(__file__).parent / "data" / "substack-archive.json"
        records = s.parse_archive(path.read_bytes())
        self.assertEqual(len(records), 71)
        self.assertEqual(len({x["url"] for x in records}), 71)
        self.assertEqual(len({x["id"] for x in records}), 71)
        self.assertEqual(min(x["date"] for x in records), "2024-01-19")
        self.assertEqual(max(x["date"] for x in records), "2026-11-25")
    def test_feed_and_dedup(self):
        raw = b"""<rss xmlns:content="http://purl.org/rss/1.0/modules/content/" xmlns:dc="http://purl.org/dc/elements/1.1/"><channel>
        <item><dc:creator>Fran&#231;ois Mathieu</dc:creator><title>Article &amp; science</title><link>https://francoismathieu.substack.com/p/one?utm_source=x</link>
        <description><![CDATA[<p>Hello <script>bad()</script>world</p>]]></description>
        <content:encoded>PRIVATE BODY</content:encoded><pubDate>Sun, 06 Dec 2026 10:00:00 GMT</pubDate></item>
        <item><title>External</title><link>https://elsewhere.test/p/one</link></item>
        </channel></rss>"""
        records = s.parse_feed(raw)
        self.assertEqual(len(records), 1)
        x = records[0]
        self.assertEqual(x["description"], "")
        self.assertEqual(x["url"], s.SOURCE+"/p/one")
        self.assertEqual(x["date"], "2026-12-06")
        self.assertEqual(s.merge(records, records), records)
        self.assertNotIn("PRIVATE BODY", str(records))
    def test_feed_excludes_guest_and_unknown_author(self):
        raw = """<rss xmlns:dc="http://purl.org/dc/elements/1.1/"><channel>
        <item><dc:creator>Other author</dc:creator><title>Guest</title><link>https://francoismathieu.substack.com/p/guest</link></item>
        <item><title>Unknown</title><link>https://francoismathieu.substack.com/p/unknown</link></item>
        <item><dc:creator>François Mathieu</dc:creator><dc:creator>Guest</dc:creator><title>Joint</title><link>https://francoismathieu.substack.com/p/joint</link></item>
        <item><dc:creator>François Mathieu</dc:creator><title>Own</title><link>https://francoismathieu.substack.com/p/own</link></item>
        </channel></rss>""".encode("utf-8")
        self.assertEqual([x["title"] for x in s.parse_feed(raw)],["Own"])
    def test_cache_cannot_admit_new_article(self):
        import json, pathlib, tempfile
        with tempfile.TemporaryDirectory() as temp:
            root=pathlib.Path(temp); (root/"data").mkdir(); (root/".substack-cache").mkdir()
            own=s.record(s.SOURCE+"/p/own","Own","Author text","2026-01-01")
            guest=s.record(s.SOURCE+"/p/guest","Guest","Other text","2026-01-02")
            (root/"data"/"substack-archive.json").write_text(json.dumps(s.payload([own])))
            (root/".substack-cache"/"substack.json").write_text(json.dumps(s.payload([own,guest])))
            self.assertEqual(s.load(root),[own])
    def test_refresh_records_candidates_without_admitting_them(self):
        import json, pathlib, tempfile
        from unittest.mock import patch
        from urllib.error import HTTPError

        with tempfile.TemporaryDirectory() as temp:
            root = pathlib.Path(temp)
            (root/"data").mkdir()
            own = s.record(s.SOURCE+"/p/own", "Approved", "Author text", "2026-01-01")
            (root/"data"/"substack-archive.json").write_text(json.dumps(s.payload([own])))
            feed = root/"capture.xml"
            feed.write_bytes(b"<rss><channel><item><author>Fran&#231;ois Mathieu</author>"
                             b"<title>Candidate</title><link>https://francoismathieu.substack.com/p/new</link>"
                             b"</item></channel></rss>")
            collected = s.refresh(root, feed)
            self.assertEqual(collected["source"], "operator_capture")
            self.assertEqual([x["title"] for x in collected["candidates"]], ["Candidate"])
            self.assertEqual(s.load(root), [own])
            with patch.object(s, "fetch", side_effect=HTTPError(s.FEED, 403, "Forbidden", {}, None)):
                blocked = s.refresh(root)
            self.assertEqual((blocked["state"], blocked["http_status"], blocked["candidates"]),
                             ("unavailable", 403, []))
            self.assertEqual(s.parse_archive((root/".substack-cache"/"substack.json").read_bytes()), [own])

    def test_reviewed_home_links(self):
        import substack_propagatio as pages
        links = s.reviewed_links([])
        self.assertTrue(links)
        self.assertEqual(s.reviewed_links(links), [])
        for lang in ("fr", "en"):
            html = pages.latest(lang, [], None, lambda d, route: route, "")
            expected = [x for x in links if x["language"] == lang][:3]
            self.assertEqual(html.count("<time "), len(expected))
            for x in expected:
                self.assertIn(x["url"], html)
            self.assertEqual(pages.new_links(lang, []).count("<time "), len(links))

    def test_reject_dtd(self):
        with self.assertRaises(ValueError):
            s.parse_feed(b'<!DOCTYPE rss><rss/>')
    def test_reject_foreign_urls(self):
        for url in ("http://francoismathieu.substack.com/p/a", "https://francoismathieu.substack.com.evil.test/p/a", "https://francoismathieu.substack.com/subscribe"):
            with self.assertRaises(ValueError):
                s.canonical(url)
    def test_perfectio_graph_integrity(self):
        import substack_perfectio as p
        nodes=[{"id":"a"},{"id":"b"}]
        p.validate_graph(nodes,[{"from":"a","to":"b"}],"from","to")
        with self.assertRaises(ValueError):
            p.validate_graph(nodes,[{"from":"a","to":"missing"}],"from","to")
        with self.assertRaises(ValueError):
            p.validate_graph(nodes+nodes,[],"from","to")
    def test_plain_archive_roundtrip(self):
        import json
        a=s.record(s.SOURCE+"/p/formula","x < y &amp; z","Literal <tag> &copy;", "2026-01-01",already_plain=True)
        self.assertEqual(s.parse_archive(json.dumps(s.payload([a]))),[a])
    def test_media_rewrite_local_and_fallback(self):
        import substack_media as m
        source="https://substack-post-media.s3.amazonaws.com/public/images/a.png"
        other="https://substack-post-media.s3.amazonaws.com/public/images/b.png"
        html=f'<img src="{source}"><img src="{other}">'
        self.assertEqual(m.rewrite(html,{source:"substack-media/a.png"},None,lambda d,p:"../../"+p),f'<img src="../../substack-media/a.png"><img src="{other}">')
    def test_archive_roundtrip(self):
        import json
        a = s.record(s.SOURCE+"/p/one", "Title", "Excerpt", "2026-12-06")
        b = s.record(s.SOURCE+"/p/two", "Another", "", "2026-12-05")
        self.assertEqual(s.parse_archive(json.dumps(s.payload([a,b]))), [a,b])
        self.assertEqual(s.merge([b], [a]), [a,b])

if __name__ == "__main__":
    unittest.main()
