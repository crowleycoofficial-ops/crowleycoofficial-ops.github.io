"""ACQUISITIO: bounded, manual scholarly metadata pilot. No article publication."""
import argparse, datetime as dt, hashlib, json, os, re, sys, time
from pathlib import Path
from urllib.parse import urlencode, quote
from urllib.request import Request, build_opener, HTTPRedirectHandler
from urllib.error import HTTPError, URLError

SOURCES = ("crossref","zenodo","europe-pmc")
TOPICS = {
    "materials": ("materials science","industry"),
    "energy": ("renewable energy","energy-space"),
    "metrology": ("measurement uncertainty","science"),
    "civil-robotics": ("robotics manufacturing","robotics"),
    "biomedical": ("public health epidemiology","science"),
}
LIMIT = 10
MAX_BYTES = 2_000_000
TIMEOUT = 15
ATTEMPTS = 3
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None

def now():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
def url_for(source, topic):
    query = TOPICS[topic][0]
    if source == "crossref":
        p={"query.bibliographic":query,"rows":LIMIT,"select":"DOI,title,published,type","sort":"published","order":"desc"}
        return "https://api.crossref.org/works?"+urlencode(p)
    if source == "zenodo":
        return "https://zenodo.org/api/records?"+urlencode({"q":query,"size":LIMIT,"sort":"mostrecent"})
    if source == "europe-pmc":
        return "https://www.ebi.ac.uk/europepmc/webservices/rest/search?"+urlencode({"query":query,"format":"json","pageSize":LIMIT,"resultType":"lite"})
    raise ValueError("unknown source")

def fetch(url, opener=None, sleep=time.sleep):
    opener=opener or build_opener(NoRedirect())
    for attempt in range(ATTEMPTS):
        try:
            with opener.open(Request(url,headers={"User-Agent":"LuxFeroxObservatorium/0.3 (bounded scholarly metadata pilot)","Accept":"application/json"}),timeout=TIMEOUT) as response:
                data=response.read(MAX_BYTES+1)
                if len(data)>MAX_BYTES: raise ValueError("response exceeds limit")
                return data
        except HTTPError as exc:
            if exc.code not in {429,500,502,503,504} or attempt==ATTEMPTS-1: raise
            delay=exc.headers.get("Retry-After","") if exc.headers else ""
            # Do not retry early when a server asks for a long or date-based wait.
            if delay and (not delay.isdigit() or int(delay)>30): raise
            sleep(max(2**(attempt+1),int(delay or 0)))
        except (URLError,TimeoutError):
            if attempt==ATTEMPTS-1: raise
            sleep(2**(attempt+1))
    raise RuntimeError("unreachable")

def doi_of(value):
    if not isinstance(value,str): return None
    d=value.strip().lower()
    return d if re.fullmatch(r"10\.\d{4,9}/[^\s<>]+",d) else None

def normalize(source, topic, payload, retrieved_at):
    if source=="crossref": rows=payload["message"]["items"]
    elif source=="zenodo": rows=payload["hits"]["hits"]
    elif source=="europe-pmc": rows=payload["resultList"]["result"]
    else: raise ValueError("unknown source")
    if not isinstance(rows,list): raise ValueError("invalid results array")
    result=[]; skipped=0
    for row in rows[:LIMIT]:
        try:
            if source=="crossref":
                doi=doi_of(row.get("DOI")); title=(row.get("title") or [""])[0]
                parts=(row.get("published",{}).get("date-parts") or [[]])[0]
                published="-".join(str(p).zfill(2) for p in parts) if parts else None
                ident=doi; kind=row.get("type","unknown")
            elif source=="zenodo":
                m=row["metadata"]; doi=doi_of(m.get("doi") or row.get("doi")); title=m.get("title")
                ident=str(row["id"]); published=m.get("publication_date"); kind=m.get("resource_type",{}).get("type","unknown")
                if not ident.isdigit(): raise ValueError("invalid record id")
            else:
                doi=doi_of(row.get("doi")); title=row.get("title"); ident=str(row["source"])+":"+str(row["id"])
                published=row.get("firstPublicationDate") or row.get("pubYear"); kind=row.get("pubType","unknown")
                if not re.fullmatch(r"[A-Z]{2,12}:[A-Za-z0-9._-]+",ident): raise ValueError("invalid record id")
            if not ident or not isinstance(title,str) or not title.strip(): raise ValueError("missing identity")
            link=("https://doi.org/"+quote(doi,safe="/") if doi else
                  "https://zenodo.org/records/"+ident if source=="zenodo" else
                  "https://europepmc.org/article/"+ident.replace(":","/"))
            result.append({"source":source,"source_record_id":ident,"doi":doi,"title":title.strip()[:1000],
                "published":published if isinstance(published,str) and re.fullmatch(r"\d{4}(?:-\d{2}){0,2}",published) else None,
                "kind":str(kind)[:100],"url":link,"topic":topic,"category":TOPICS[topic][1],
                "retrieved_at":retrieved_at,"state":"unreviewed"})
        except (KeyError,TypeError,ValueError,AttributeError,IndexError):
            skipped+=1
    return result,skipped

def run(topic, sources=SOURCES, fetcher=fetch, sleep=time.sleep):
    records=[]; reports=[]
    for source in sources:
        stamp=now()
        try:
            body=fetcher(url_for(source,topic))
            items,skipped=normalize(source,topic,json.loads(body),stamp)
            records.extend(items)
            reports.append({"source":source,"status":"ok" if not skipped else "partial","retrieved_at":stamp,
                            "response_sha256":hashlib.sha256(body).hexdigest(),"records":len(items),"skipped":skipped})
        except (HTTPError,URLError,TimeoutError,ValueError,KeyError,TypeError,OSError) as exc:
            reports.append({"source":source,"status":"error","retrieved_at":stamp,"error_type":type(exc).__name__,
                            "http_status":exc.code if isinstance(exc,HTTPError) else None,"records":0})
        sleep(1)
    return {"schema_version":"0.3","topic":topic,"status":"ok" if all(r["status"]=="ok" for r in reports) else "degraded",
            "reports":reports,"records":records,"publication_state":"not_reviewed"}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--topic",choices=TOPICS,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    batch=run(args.topic)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    tmp=args.output.with_suffix(args.output.suffix+".tmp")
    tmp.write_text(json.dumps(batch,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    os.replace(tmp,args.output)
    print(json.dumps({"status":batch["status"],"records":len(batch["records"]),"reports":batch["reports"]}))
    return 0 if batch["status"]=="ok" else 2
if __name__=="__main__":
    sys.exit(main())
