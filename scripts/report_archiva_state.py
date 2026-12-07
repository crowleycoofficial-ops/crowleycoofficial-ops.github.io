import json, hashlib, urllib.request
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urljoin
BASE="https://crowleycoofficial-ops.github.io/"
def get(url):
    with urllib.request.urlopen(urllib.request.Request(url,headers={"Cache-Control":"no-cache","User-Agent":"Lux Ferox public archive verification"}),timeout=45) as r:
        assert r.status==200
        data=r.read(30*1024*1024+1)
        assert len(data)<=30*1024*1024
        return data
class Links(HTMLParser):
    def __init__(self):super().__init__();self.urls=set()
    def handle_starttag(self,tag,attrs):
        if tag=="a" and dict(attrs).get("href"):self.urls.add(urljoin(BASE+"fr/archives/publica/",dict(attrs)["href"]))
def main():
    state=json.loads(Path("data/archiva-state.json").read_text())
    rows=state["records"]; links=Links();links.feed(get(BASE+"fr/archives/publica/").decode())
    catalogue=json.loads(get(BASE+"archiva-publica-catalogue.json")); hosted=[]; external=[]; errors=[]
    registry={x["id"]:x for x in json.loads(Path("data/archiva-publica-provenance.json").read_text())["records"]}
    for row in catalogue["records"]:
        if not row.get("original"):continue
        x=row["original"]; expected=registry[row["id"]]; url=urljoin(BASE,x["path"])
        assert url.startswith(BASE+"technical-library/") and url in links.urls
        raw=get(url); digest=hashlib.sha256(raw).hexdigest()
        assert raw.startswith(b"%PDF-") and digest==x["sha256"]==expected["sha256"] and len(raw)==x["bytes"]==expected["bytes"]
        hosted.append({"id":row["id"],"http":200,"sha256":digest,"url":url})
    for row in rows:
        if row["status"]!="external-only":continue
        try:
            assert row["url"] in links.urls
            raw=get(row["url"]); assert raw.startswith(b"%PDF-") and hashlib.sha256(raw).hexdigest()==row["sha256"]
            external.append(row["id"])
        except Exception as e:errors.append({"id":row["id"],"error":str(e)})
    counts={"acquired":sum(x["acquired"] for x in rows),"cleared":sum(x["decision"]=="approved" for x in registry.values()),"published-hosted":len(hosted),"external-links":len(external),"blocked-external":sum(x["status"]=="blocked-external" for x in rows),"withheld":sum(x["status"]=="withheld" for x in rows)}
    report={"counts":counts,"hosted":hosted,"external_verified":external,"external_errors":errors,"scope":{"acquired":"tracked candidates excluding legacy NARA","cleared":"all approved ARCHIVA registry editions","external-links":"tracked external-only originals verified by HTTP and hash"},"generated_at":__import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat()}
    Path("report.json").write_text(json.dumps(report,indent=2)+"\n");print(json.dumps(report,indent=2)); assert counts["published-hosted"]>=state["baseline_published_hosted"] and counts["published-hosted"]>=4
if __name__=="__main__":main()
