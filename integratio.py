"""INTEGRATIO: static asset and presentation regression checks."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
from xml.etree import ElementTree as ET
import re

class Page(HTMLParser):
    def __init__(self,text):
        super().__init__(convert_charrefs=True)
        self.ids=[]
        self.indexes=[]
        self.images=[]
        self.in_index=False
        self.feed(text)
        self.close()

    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if a.get("id"):
            self.ids.append(a["id"])
        if tag=="nav" and "codex-index" in a.get("class","").split():
            self.in_index=True
        if tag=="a" and self.in_index:
            self.indexes.append(a.get("href",""))
        if tag=="a" and "data-museum-image" in a:
            self.images.append(a.get("href",""))

    def handle_endtag(self,tag):
        if tag=="nav":
            self.in_index=False

def audit(out):
    out=Path(out)
    css=(out/"style.css").read_text(encoding="utf-8")
    assets=set(re.findall(r'url\(["\x27]?(assets/[^"\x27)]+)',css))
    banners={"assets/home-fr/card-"+name+".webp" for name in ("ateliers","livres","recherche","technologies","archives","a-propos")}
    assert banners <= assets,("Missing section banners",sorted(banners-assets))
    expected={"materia":10,"ornamentum":6,"anatomia":9,"finishes":3}
    size=0
    for family,count in expected.items():
        files=list((out/"assets"/family).glob("*.svg"))
        assert len(files)==count,(family,len(files),count)
        for f in files:
            raw=f.read_bytes()
            assert ET.fromstring(raw).tag=="{http://www.w3.org/2000/svg}svg",f
            size+=len(raw)
    for name in assets:
        assert (out/name).is_file(),name
    assert size<2_000_000,("SVG asset budget",size)
    anchors=images=pages=0
    for f in out.rglob("index.html"):
        content=f.read_text(encoding="utf-8")
        if "codex-index" not in content and "data-museum-image" not in content:
            continue
        page=Page(content)
        pages+=1
        for anchor in page.indexes:
            assert anchor.startswith("#") and page.ids.count(unquote(anchor[1:]))==1,(f,anchor)
            anchors+=1
        for href in page.images:
            u=urlsplit(href)
            assert not u.scheme and not u.netloc and (f.parent/unquote(u.path)).is_file(),(f,href)
            images+=1
    assert anchors>0 and images>0,(anchors,images)
    for l in ("fr","en"):
        lab=(out/l/"notes/lab/index.html").read_text(encoding="utf-8")
        assert lab.count('class="scientia-evidence"')==4,l
        assert 'class="scientia-table"' in lab,l
        for route in ("books","notes","about"):
            page=(out/l/route/"index.html").read_text(encoding="utf-8")
            assert 'class="portal-breadcrumb"' in page,(l,route)
    print(f"PASS: INTEGRATIO {sum(expected.values())} SVG resources, {size} bytes, {len(assets)} CSS references, {anchors} folio anchors, {images} direct image links across {pages} pages.")
    print("PASS: four SCIENTIA visualizations per language; static audit only, not a browser visual test.")
