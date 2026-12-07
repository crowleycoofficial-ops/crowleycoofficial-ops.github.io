"""Read-only public metadata resolution. No PDFs or authenticated credentials."""
import concurrent.futures
import datetime
import json
import re
import socket
import sys
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

def norm(s):
    return " ".join(re.findall(r"\w+",unicodedata.normalize("NFKC",s or "").casefold()))

def get(url):
    try:
        req=urllib.request.Request(url,headers={"Accept":"application/json","User-Agent":"Lux-Ferox-CONCORDIA/1.0"})
        with urllib.request.urlopen(req,timeout=20) as r:
            raw=r.read(8*1024*1024+1)
            if len(raw)>8*1024*1024:
                return {"state":"size_limit","http":r.status},None
            return {"state":"retrieved","http":r.status,"final_url":r.geturl()},json.loads(raw)
    except urllib.error.HTTPError as e:
        return {"state":"http_error","http":e.code},None
    except urllib.error.URLError as e:
        return {"state":"dns_failure" if isinstance(e.reason,socket.gaierror) else "transport_error","detail":str(e.reason)},None
    except Exception as e:
        return {"state":"transport_or_parse_error","detail":str(e)},None

def candidate(r,p):
    m=r.get("metadata") or {}
    title=m.get("title","")
    authors=[c.get("name","") for c in m.get("creators",[]) if isinstance(c,dict)]
    authors_ok=any(norm(a) in ("françois mathieu","mathieu françois") for a in authors)
    title_ok=norm(title)==norm(p.get("index_title",p["title"]))
    version=str(m.get("version") or "")
    version_ok=bool(version) and norm(version).removeprefix("v")==norm(p["version"]).removeprefix("v")
    date=m.get("publication_date")
    date_ok=date==p["date"]
    return {"record":r.get("id"),"doi":r.get("doi") or m.get("doi"),"concept_doi":r.get("conceptdoi"),"title":title,"authors":authors,"version":version or None,"date":date,"title_match":title_ok,"author_match":authors_ok,"version_match":version_ok,"date_match":date_ok,"decision":"exact_metadata_candidate" if all((title_ok,authors_ok,version_ok,date_ok)) else "candidate_match","promotion":"manual_review_required"}

def search(p):
    q=urllib.parse.urlencode({"q":'title:"'+p.get("index_title",p["title"])+'"',"size":5,"all_versions":"true"})
    u="https://zenodo.org/api/records?"+q
    a,obj=get(u)
    out={"id":p["id"],"request_url":u,**a}
    if obj is not None:
        hits=obj.get("hits",{}).get("hits",[])
        out["candidates"]=[candidate(r,p) for r in hits]
        out["state"]="candidate_match" if hits else "no_match"
    return out

def direct(n):
    u="https://zenodo.org/api/records/"+str(n)
    a,r=get(u)
    out={"record_requested":n,"request_url":u,**a}
    if r is not None:
        m=r.get("metadata",{})
        out["metadata"]={"record":r.get("id"),"doi":r.get("doi"),"concept_doi":r.get("conceptdoi"),"title":m.get("title"),"version":m.get("version"),"date":m.get("publication_date"),"authors":[x.get("name") for x in m.get("creators",[])],"file_count":len(r.get("files",[])), "file_inventory":[{"name":f.get("key"),"size":f.get("size"),"checksum":f.get("checksum")} for f in r.get("files",[]) if isinstance(f,dict)]}
    return out

def orcid():
    u="https://pub.orcid.org/v3.0/0009-0004-1848-870X/person"
    a,r=get(u)
    out={"request_url":u,**a,"sameAs_allowed":False}
    if r is not None:
        n=r.get("name") or {}
        out["public_name"]={"given":(n.get("given-names") or {}).get("value"),"family":(n.get("family-name") or {}).get("value")}
        # retain only exact public project links; no personal email or unrelated profile data
        links=(r.get("researcher-urls") or {}).get("researcher-url",[])
        allowed={"https://crowleycoofficial-ops.github.io/","https://github.com/crowleycoofficial-ops/AGI-Lux-Ferox","https://francoismathieu.substack.com/"}
        out["matching_public_links"]=[x.get("url",{}).get("value") for x in links if x.get("url",{}).get("value") in allowed]
    return out

def selftest():
    p={"title":"Title test","version":"v2","date":"2026-01-01"}
    r={"id":1,"metadata":{"title":"Title Test","version":"2","publication_date":"2026-01-01","creators":[{"name":"Mathieu, François"}]}}
    assert candidate(r,p)["decision"]=="exact_metadata_candidate"
    r["metadata"]["version"]="v3"
    assert candidate(r,p)["decision"]=="candidate_match"
    assert candidate(r,p)["promotion"]=="manual_review_required"

if __name__=="__main__":
    selftest()
    r=json.loads(Path("research.json").read_text())
    refs=[p for p in r["publications"] if p.get("index_path")]+r["index_only_references"]
    assert len(refs)==16 and len({p["id"] for p in refs})==16
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        searches=list(pool.map(search,refs))
        direct_ids={18274411,18226624,18971259,19003298,19075420,19021444,20115398,20358997}
        direct_ids.update(c["record"] for row in searches for c in row.get("candidates",[]) if c["author_match"] and c.get("record"))
        direct_results=list(pool.map(direct,sorted(direct_ids)))
    report={"schema":"lf.concordia.public.v1","captured_at":datetime.datetime.now(datetime.timezone.utc).isoformat(),"searches":searches,"direct":direct_results,"orcid":orcid(),"promotion":"none","scope":"public metadata only; no file integrity, no independent peer review"}
    Path("concordia-report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps(report,ensure_ascii=False,indent=2))
