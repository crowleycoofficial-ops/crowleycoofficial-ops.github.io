import hashlib, json, time, urllib.request
from urllib.parse import urljoin, urlsplit
from html.parser import HTMLParser
from pathlib import Path
BASE="https://crowleycoofficial-ops.github.io/"
CAT=BASE+"fr/archives/publica/"
NASA="https://www.nasa.gov/wp-content/uploads/2023/09/uap-independent-study-team-final-report-0.pdf"
SHA="b669b056cce3cd7687ea93b1daa6b3fe01555460c92cecd26ff21fc69a0c74ad"
class Links(HTMLParser):
    def __init__(self):
        super().__init__();self.links=[]
    def handle_starttag(self,tag,attrs):
        if tag=="a":
            href=dict(attrs).get("href")
            if href:self.links.append(urljoin(CAT,href))
def fetch(url,cap=30*1024*1024):
    req=urllib.request.Request(url,headers={"User-Agent":"Lux-Ferox public archive verification","Cache-Control":"no-cache"})
    with urllib.request.urlopen(req,timeout=25) as r:
        raw=r.read(cap+1)
        if len(raw)>cap:raise ValueError("size limit")
        return raw,dict(url=url,final_url=r.url,http_status=r.status,bytes=len(raw),content_type=r.headers.get("Content-Type",""))
def verify():
    raw,cat=fetch(CAT,4*1024*1024);html=raw.decode()
    parser=Links();parser.feed(html)
    data,meta=fetch(BASE+"archiva-publica-catalogue.json",1024*1024)
    rows=json.loads(data)["records"]
    assert any(x["id"]=="odni-fy2023" and x["original"] and x["original"]["sha256"]==SHA for x in rows),"ODNI not yet on live site"
    assert NASA in parser.links and "Lien officiel externe" in html and "NASA — UAP Independent Study Team Final Report (2023)" in html,"NASA external card missing"
    hosted=[]
    for row in rows:
        if not row.get("original"):continue
        origin=row["original"];url=urljoin(BASE,origin["path"])
        assert url in parser.links,"Hosted link absent in catalogue"
        pdf,info=fetch(url)
        assert info["http_status"]==200 and pdf.startswith(b"%PDF-")
        assert hashlib.sha256(pdf).hexdigest()==origin["sha256"] and len(pdf)==origin["bytes"]
        hosted.append(dict(id=row["id"],sha256=origin["sha256"],**info))
    assert len(hosted)==3, "Unexpected hosted count"
    assert any(v["id"]=="odni-fy2023" for v in hosted)
    pdf,nasa=fetch(NASA)
    assert nasa["http_status"]==200 and pdf.startswith(b"%PDF-")
    nasa["sha256"]=hashlib.sha256(pdf).hexdigest()
    assert nasa["sha256"]=="52487de0c36317b728c6d4aece9fb82040e4fae2b19bda8d9b9d69c06d5a123c"
    external_pdf_links=sorted(set(x for x in parser.links if urlsplit(x).hostname!=urlsplit(BASE).hostname and urlsplit(x).path.lower().endswith(".pdf")))
    report=dict(catalogue=cat,manifest=meta,published_hosted=len(hosted),hosted=hosted,nasa_external=nasa,new_external_links_verified=1,external_pdf_links_in_html=external_pdf_links)
    Path("archiva-live-proof").mkdir(exist_ok=True)
    Path("archiva-live-proof/catalogue.html").write_bytes(raw)
    Path("archiva-live-proof/report.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report,indent=2))
for attempt in range(10):
    try:
        verify();break
    except Exception as e:
        print("Attempt",attempt+1,repr(e),flush=True)
        if attempt==9:raise
        time.sleep(20)
