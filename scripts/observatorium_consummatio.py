"""CONSUMMATIO: read-only acceptance of existing civil science archives and public portal."""
import argparse,datetime as dt,json,sys,tempfile
from pathlib import Path
from urllib.request import build_opener,HTTPRedirectHandler,Request
from urllib.error import URLError
from xml.etree import ElementTree as ET
from observatorium_memoria import read_memory,rebuild,summary
from observatorium_speculum import aggregate
from observatorium_persistentia import verify_archive,load_tree,verify
from observatorium_verificatio import digest,require
from observatorium_perennitas import json_bytes,write_new_tree,raw_sha

SCHEMA="observatorium.consummatio.v1"
BASE="https://crowleycoofficial-ops.github.io/"
ANCHOR_COMMIT="157b0aada7cb13f7be97d3737d07912182b13e5b"
ANCHOR_MANIFEST="691a4632fcacfbfb8213b37b12b5d9e98e6f4d889b81920787c33969220c3e27"
ROUTES=tuple(f"{l}/news/{s}" for l in ("fr","en") for s in ("","sources/","methodology/","speculum/","roadmap/","feed.xml"))
MAX_RESPONSE=1_000_000
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):return None
def check_snapshot(actual,expected):
    require(actual.get("snapshot_sha256")==digest({k:v for k,v in actual.items() if k!="snapshot_sha256"}),"SPECULUM digest")
    t=dt.datetime.fromisoformat(actual["generated_at"])
    require(t.tzinfo is not None and t.utcoffset()==dt.timedelta(0),"SPECULUM UTC")
    ignore={"generated_at","snapshot_sha256"}
    require({k:v for k,v in actual.items() if k not in ignore}=={k:v for k,v in expected.items() if k not in ignore},"SPECULUM aggregate mismatch")
def require_anchor(records):
    require({"source_commit":ANCHOR_COMMIT,"manifest_sha256":ANCHOR_MANIFEST} in records,"initial scientific snapshot missing or changed")
def memory_check(root):
    seed,archives,index=read_memory(root)
    require(bool(archives),"no daily archives")
    old=rebuild(seed,archives[:-1])
    latest=json.loads((root/"latest.json").read_text(encoding="utf-8"))
    require(latest==summary(old,index,archives[-1]),"latest summary replay mismatch")
    actual=json.loads((root/"speculum.json").read_text(encoding="utf-8"))
    check_snapshot(actual,aggregate(seed,archives,index))
    dates=[dt.date.fromisoformat(a["day"]) for a in archives]
    gaps=sum((b-a).days-1 for a,b in zip(dates,dates[1:]))
    age=(dt.datetime.now(dt.timezone.utc).date()-dates[-1]).days
    require(age>=0,"future daily archive")
    return {"state":"verified","days":len(archives),"last_day":latest["day"],"records":latest["records"],
            "document_ids":len(index["documents"]),"index_sha256":index["sha256"],
            "acquisition_status":latest["status"],"days_since_last_archive":age,"missing_calendar_days":gaps,
            "freshness":"stale" if age>2 else "within_two_days","publication_state":"not_reviewed"}
def archive_check(root):
    records=verify_archive(root);require_anchor(records)
    return {"state":"verified","snapshots":len(records),"initial_snapshot":ANCHOR_COMMIT,
            "initial_manifest_sha256":ANCHOR_MANIFEST,"records":records}
def static_check(root):
    sys.path.insert(0,str(root))
    from observatorium_pages import publish
    with tempfile.TemporaryDirectory() as tmp:
        out=Path(tmp);urls=publish(root,out,BASE)
        require(len(urls)==36 and len(set(urls))==36,"portal pages")
        for l in ("fr","en"):
            require((out/f"{l}/news/feed.xml").is_file(),"feed")
            require(ET.parse(out/f"{l}/news/feed.xml").getroot().tag=="rss","RSS root")
        return {"state":"verified","html_pages":len(urls),"rss_feeds":2}
def verify_body(route,body):
    require(route in ROUTES,"fixed route")
    require(isinstance(body,bytes) and 0<len(body)<=MAX_RESPONSE,"response size")
    if route.endswith("feed.xml"):
        require(ET.fromstring(body).tag=="rss","RSS root")
    else:
        text=body.decode("utf-8")
        require("<html" in text.lower() and "Lux Ferox" in text and BASE+route in text,"portal markers")
        if route.endswith("speculum/"):require("speculum-status" in text,"SPECULUM marker")
def fetch(route):
    require(route in ROUTES,"fixed route")
    with build_opener(NoRedirect()).open(Request(BASE+route,headers={"User-Agent":"LuxFerox-Observatorium-acceptance/1.0"}),timeout=10) as r:
        require(r.status==200 and r.geturl()==BASE+route,"HTTP status or redirect")
        return r.read(MAX_RESPONSE+1)
def live_check(fetcher=fetch):
    rows=[]
    for route in ROUTES:
        try:
            body=fetcher(route);verify_body(route,body)
            rows.append({"route":route,"state":"verified","response_sha256":raw_sha(body)})
        except (ValueError,TypeError,UnicodeError,URLError,OSError,ET.ParseError) as e:
            rows.append({"route":route,"state":"unverified","error":type(e).__name__})
    return {"state":"verified" if all(r["state"]=="verified" for r in rows) else "unverified","routes":rows}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",type=Path,required=True);p.add_argument("--memory",type=Path,required=True)
    p.add_argument("--science",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    try:
        sections={"memory":memory_check(a.memory),"science":archive_check(a.science/"snapshots"),
                  "static_portal":static_check(a.root.resolve()),"public_http":live_check()}
        state="verified" if all(s["state"]=="verified" for s in sections.values()) and sections["memory"]["freshness"]!="stale" and sections["memory"]["acquisition_status"]=="ok" else "degraded"
        payload={"schema":SCHEMA,"status":state,"sections":sections,"publication_state":"not_reviewed",
                 "scientific_review":"not_performed","scope":"civil_scientific_benchmarks_and_public_portal"}
        report={**payload,"report_sha256":digest(payload)}
        write_new_tree(a.output,{"report.json":json_bytes(report)})
        print(json.dumps(report,ensure_ascii=False))
        return 0 if state=="verified" else 2
    except (ValueError,TypeError,KeyError,OSError,AttributeError,ArithmeticError,AssertionError,ET.ParseError) as e:
        print("CONSUMMATIO: "+str(e),file=sys.stderr);return 1
if __name__=="__main__":sys.exit(main())
