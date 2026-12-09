"""Verify generated image landing pages and XML associations without claiming Google indexation."""
import json
import hashlib
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit
import xml.etree.ElementTree as ET

NS={"s":"http://www.sitemaps.org/schemas/sitemap/0.9","i":"http://www.google.com/schemas/sitemap-image/1.1"}

class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.img={}
        self.links=[]
        self.canonical=[]
        self.robots=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=="img" and a.get("src"):
            self.img[a["src"]]=a.get("alt","")
        if tag=="a" and a.get("href"):
            self.links.append(a["href"])
        if tag=="link" and a.get("rel")=="canonical":
            self.canonical.append(a.get("href"))
        if tag=="meta" and a.get("name")=="robots":
            self.robots.append(a.get("content",""))

def audit(out,base,heritage,galleries,records):
    tree=ET.parse(out/"sitemap.xml")
    observed={}
    for entry in tree.findall("s:url",NS):
        loc=entry.findtext("s:loc",namespaces=NS)
        images=[x.text for x in entry.findall("i:image/i:loc",NS)]
        if images:
            assert loc not in observed and len(images)==len(set(images)),loc
            observed[loc]=set(images)
    expected={u:set(imgs) for u,imgs in {**galleries,**records}.items()}
    assert observed==expected,"Image sitemap mismatch"
    unique={a["path"] for r in heritage["records"] for a in r["photos"]}
    assert len(unique)==sum(len(r["photos"]) for r in heritage["records"])
    for r in heritage["records"]:
        for a in r["photos"]:
            assert hashlib.sha256((out/"assets/portfolio"/a["file"]).read_bytes()).hexdigest()==a["source_sha256"]
            img=out/a["path"]
            assert img.is_file() and img.stat().st_size>0
            raw=img.read_bytes()[:12]
            assert raw[:4]==b"RIFF" and raw[8:12]==b"WEBP"
    for u,images in expected.items():
        relative=urlsplit(u).path.lstrip("/")
        p=Page()
        p.feed((out/relative/"index.html").read_text(encoding="utf-8"))
        assert p.canonical==[u],u
        assert not any("noindex" in x or "noimageindex" in x for x in p.robots),u
        found={urljoin(u,k):v for k,v in p.img.items()}
        for img in images:
            assert found.get(img,"").strip(),(u,img,"missing image or alt")
        assert all(x.startswith(base) for x in images),u
    for r in heritage["records"]:
        for l in ("fr","en"):
            u=base+l+"/craft/gallery/"+r["category"]+"/"
            p=Page()
            p.feed((out/l/"craft/gallery"/r["category"]/"index.html").read_text(encoding="utf-8"))
            assert base+l+"/"+r["route"]+"/" in {urljoin(u,x) for x in p.links},r["route"]
    report={"scope":"generated artifact only; no Google indexation or live image crawl claims",
            "unique_images":len(unique),"image_sha256":{path:hashlib.sha256((out/path).read_bytes()).hexdigest() for path in sorted(unique)},"caption_groups":len(heritage["records"]),
            "gallery_pages":len(galleries),"record_pages":len(records),
            "image_associations":sum(map(len,expected.values())),
            "categories":sorted({r["category"] for r in heritage["records"]}),
            "findings":[]}
    (out/"patrimonium-report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("PATRIMONIUM_PASS",json.dumps(report,ensure_ascii=False))
