"""Read-only public image release certification. Never claims Google indexing."""
import concurrent.futures
import hashlib
import json
import re
import sys
import threading
import time
import urllib.request
from urllib.parse import urljoin, urlsplit
from urllib.robotparser import RobotFileParser
import xml.etree.ElementTree as ET
from patrimonium import Page, NS

BASE="https://www.luxferox.eu/"
MAX_BYTES=16*1024*1024
MAX_TARGETS=1500
UA="Lux-Ferox-PATRIMONIUM-public-verification"
lock=threading.Lock()
last_request=0.0

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        return None

def fetch(url,types):
    global last_request
    parsed=urlsplit(url)
    assert parsed.scheme=="https" and parsed.netloc=="www.luxferox.eu" and not parsed.query and not parsed.fragment,url
    with lock:
        time.sleep(max(0,0.25-(time.monotonic()-last_request)))
        last_request=time.monotonic()
    req=urllib.request.Request(url,headers={"User-Agent":UA,"Cache-Control":"no-cache","Accept-Encoding":"identity"})
    with urllib.request.build_opener(NoRedirect()).open(req,timeout=20) as r:
        assert r.status==200 and r.geturl()==url,(url,r.status,r.geturl())
        assert r.headers.get_content_type() in types,(url,r.headers.get_content_type())
        directives=",".join(r.headers.get_all("X-Robots-Tag",[])).lower()
        assert not re.search(r"\b(?:noindex|noimageindex|none)\b",directives),(url,directives)
        data=r.read(MAX_BYTES+1)
        assert 0<len(data)<=MAX_BYTES,url
        return data

def sha(data):
    return hashlib.sha256(data).hexdigest()

def main(revision):
    release=json.loads(fetch(BASE+"site-release.json",{"application/json"}))
    assert release["commit"]==revision,("Public release differs from requested commit",release["commit"],revision)
    report_bytes=fetch(BASE+"patrimonium-report.json",{"application/json"})
    sitemap_bytes=fetch(BASE+"sitemap.xml",{"application/xml","text/xml"})
    for path,body in (("patrimonium-report.json",report_bytes),("sitemap.xml",sitemap_bytes)):
        assert sha(body)==release["files"][path],path
    report=json.loads(report_bytes)
    expected={BASE+p:d for p,d in report["image_sha256"].items()}
    assert len(expected)==report["unique_images"] and expected
    pages={}
    for entry in ET.fromstring(sitemap_bytes).findall("s:url",NS):
        u=entry.findtext("s:loc",namespaces=NS)
        images=[x.text for x in entry.findall("i:image/i:loc",NS)]
        if images:
            assert u not in pages and len(images)==len(set(images)),u
            pages[u]=set(images)
    assert set().union(*pages.values())==set(expected)
    assert sum(map(len,pages.values()))==report["image_associations"]
    assert len(pages)==report["gallery_pages"]+report["record_pages"]
    assert len(pages)+len(expected)<=MAX_TARGETS
    robots=RobotFileParser()
    robots.parse(fetch(BASE+"robots.txt",{"text/plain"}).decode("utf-8").splitlines())
    for u in list(pages)+list(expected):
        assert robots.can_fetch("Googlebot-Image",u) and robots.can_fetch("Googlebot",u),u
    def image_task(url):
        data=fetch(url,{"image/webp"})
        assert data[:4]==b"RIFF" and data[8:12]==b"WEBP" and sha(data)==expected[url],url
    def page_task(url):
        p=Page()
        p.feed(fetch(url,{"text/html"}).decode("utf-8"))
        assert p.canonical==[url],url
        assert not any(re.search(r"\b(?:noindex|noimageindex|none)\b",x.lower()) for x in p.robots),url
        found={urljoin(url,k):v for k,v in p.img.items()}
        for img in pages[url]:
            assert found.get(img,"").strip(),(url,img)
    failures=[]
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        futures={pool.submit(fn,u):u for fn,urls in ((image_task,expected),(page_task,pages)) for u in urls}
        for f in concurrent.futures.as_completed(futures):
            try:
                f.result()
            except Exception as e:
                failures.append({"url":futures[f],"error":str(e)})
    assert json.loads(fetch(BASE+"site-release.json",{"application/json"}))==release,"Public release changed during verification"
    result={"scope":"HTTP checks, local robots parser, byte integrity; not actual Googlebot access or indexation","revision":revision,"image_targets":len(expected),"landing_page_targets":len(pages),"associations":report["image_associations"],"failures":sorted(failures,key=lambda x:x["url"])}
    with open("patrimonium-public.json","w",encoding="utf-8") as f:
        json.dump(result,f,ensure_ascii=False,indent=2)
    print("PATRIMONIUM_PUBLIC",json.dumps(result,ensure_ascii=False))
    if failures:
        sys.exit(1)

if __name__=="__main__":
    main(sys.argv[1])
