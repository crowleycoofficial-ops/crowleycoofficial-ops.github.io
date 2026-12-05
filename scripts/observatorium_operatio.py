"""Operational acceptance: public civil-science metadata and fixed site pages.
No scheduled collection, no publication, no private system access.
"""
import argparse,json,sys
from pathlib import Path
from urllib.request import Request,build_opener
from urllib.error import HTTPError,URLError
from observatorium_acquisitio import run,NoRedirect,now
from observatorium_verificatio import replay
BASE="https://crowleycoofficial-ops.github.io"
PAGES={
    "/fr/news/":"Lux Ferox Observatory",
    "/en/news/":"Lux Ferox Observatory",
    "/fr/news/sources/":"Registre des sources",
    "/en/news/sources/":"Source registry",
    "/fr/news/roadmap/":"Cahier des charges",
    "/en/news/roadmap/":"Project roadmap",
    "/fr/news/feed.xml":"Lux Ferox Observatory",
    "/en/news/feed.xml":"Lux Ferox Observatory"
}
def check_pages():
    opener=build_opener(NoRedirect())
    result=[]
    for path,marker in PAGES.items():
        try:
            with opener.open(Request(BASE+path,headers={"User-Agent":"LuxFeroxObservatorium/1.0 acceptance"}),timeout=10) as r:
                body=r.read(1_000_001)
                ok=r.status==200 and len(body)<=1_000_000 and marker in body.decode("utf-8")
                result.append({"path":path,"http_status":r.status,"status":"ok" if ok else "unexpected_content"})
        except (HTTPError,URLError,TimeoutError,UnicodeError,OSError) as exc:
            result.append({"path":path,"http_status":exc.code if isinstance(exc,HTTPError) else None,"status":"error","error_type":type(exc).__name__})
    return result
def write(p,obj):
    p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--check",choices=("science","site"),required=True)
    a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=False)
    if a.check=="site":
        pages=check_pages()
        summary={"check":"public_site","checked_at":now(),"pages":pages,"status":"ok" if all(r["status"]=="ok" for r in pages) else "degraded"}
    else:
        batch=run("metrology")
        write(a.output/"batch.json",batch)
        ledger=replay([batch])
        write(a.output/"ledger.json",ledger)
        summary={"check":"live_scientific_metadata","checked_at":now(),"topic":"metrology","acquisition_status":batch["status"],
                 "sources":batch["reports"],"records":len(batch["records"]),"unique_documents":len(ledger["documents"]),
                 "ledger_sha256":ledger["ledger_sha256"],"publication_state":"not_reviewed",
                 "status":"ok" if batch["status"]=="ok" and all(r["records"]>0 for r in batch["reports"]) else "degraded"}
    write(a.output/"summary.json",summary)
    print(json.dumps(summary,ensure_ascii=False))
    return 0 if summary["status"]=="ok" else 2
if __name__=="__main__":sys.exit(main())
