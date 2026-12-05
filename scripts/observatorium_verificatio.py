"""VERIFICATIO: offline scholarly metadata replay and integrity checks.
No network access; no publication or claims of independent corroboration.
"""
import argparse, datetime as dt, hashlib, json, os, re, sys
from pathlib import Path
from observatorium_acquisitio import SOURCES, TOPICS, LIMIT, doi_of

MAX_BATCHES=100
MAX_FILE=4_000_000
FIELDS={"source","source_record_id","doi","title","published","kind","url","topic","category","retrieved_at","state"}

def require(ok, message):
    if not ok: raise ValueError(message)

def digest(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode("utf-8")).hexdigest()

def timestamp(s):
    require(isinstance(s,str), "timestamp type")
    d=dt.datetime.fromisoformat(s)
    require(d.tzinfo is not None, "timestamp without timezone")
    return d.astimezone(dt.timezone.utc)

def check_date(value):
    if value is None: return
    require(isinstance(value,str) and re.fullmatch(r"\d{4}(?:-\d{2}){0,2}",value), "publication date")
    dt.date.fromisoformat(value + ("-01-01" if len(value)==4 else "-01" if len(value)==7 else ""))

def notice(kind):
    # Explicit labels only, not title-based inference or a live retraction lookup.
    values={v.strip().lower().replace("-"," ") for v in re.split(r"[;,|]",kind)}
    if "retracted publication" in values: return "source_labels_work_retracted"
    if values & {"retraction of publication","retraction","retraction notice"}: return "retraction_notice_candidate"
    if values & {"published erratum","erratum","correction","corrigendum"}: return "correction_notice_candidate"
    if "expression of concern" in values: return "expression_of_concern_candidate"
    return "not_assessed"

def validated(batch):
    require(batch["schema_version"]=="0.3" and batch["publication_state"]=="not_reviewed", "batch contract")
    topic=batch["topic"]; require(topic in TOPICS, "topic")
    reports=batch["reports"]; records=batch["records"]
    require(isinstance(reports,list) and 1<=len(reports)<=len(SOURCES), "reports")
    require(isinstance(records,list) and len(records)<=LIMIT*len(reports), "record limit")
    index={}
    for p in reports:
        s=p["source"]; require(s in SOURCES and s not in index, "source report")
        require(p["status"] in {"ok","partial","error"}, "report status")
        timestamp(p["retrieved_at"])
        n=p["records"]; require(type(n) is int and 0<=n<=LIMIT, "report record count")
        if p["status"]=="error":
            require(n==0 and "response_sha256" not in p, "failed response cannot substantiate records")
        else:
            require(isinstance(p["response_sha256"],str) and re.fullmatch(r"[a-f0-9]{64}",p["response_sha256"]), "response hash")
            skipped=p["skipped"]; require(type(skipped) is int and 0<=skipped<=LIMIT and n+skipped<=LIMIT, "skipped count")
            require((p["status"]=="ok")==(skipped==0), "partial status")
        index[s]=p
    require(batch["status"]==("ok" if all(p["status"]=="ok" for p in reports) else "degraded"), "batch status")
    counts={s:0 for s in index}
    for r in records:
        require(set(r)==FIELDS, "record fields")
        s=r["source"]; require(s in index and index[s]["status"]!="error", "missing successful report")
        p=index[s]; counts[s]+=1
        require(r["retrieved_at"]==p["retrieved_at"], "report timestamp mismatch")
        require(r["topic"]==topic and r["category"]==TOPICS[topic][1] and r["state"]=="unreviewed", "record state")
        ident=r["source_record_id"]; d=r["doi"]
        require(isinstance(ident,str) and 0<len(ident)<=512, "source record id")
        require(d is None or (isinstance(d,str) and doi_of(d)==d), "DOI not normalized")
        if s=="crossref": require(d is not None and ident==d, "crossref id")
        elif s=="zenodo": require(ident.isascii() and ident.isdigit(), "zenodo id")
        else: require(re.fullmatch(r"[A-Z]{2,12}:[A-Za-z0-9._-]+",ident), "Europe PMC id")
        for k,size in (("title",1000),("kind",100),("url",2048)):
            require(isinstance(r[k],str) and 0<len(r[k].strip())<=size,"record "+k)
        check_date(r["published"])
        yield r,p
    require(all(counts[s]==p["records"] for s,p in index.items()), "report counts mismatch")

def replay(batches):
    require(1<=len(batches)<=MAX_BATCHES,"batch count")
    observed={}; aliases={}; batch_ids=set(); reports={}
    for b in batches:
        bid=digest(b); batch_ids.add(bid)
        for r,p in validated(b):
            alias=(r["source"],r["source_record_id"])
            if r["doi"]: aliases.setdefault(alias,set()).add(r["doi"])
            else: aliases.setdefault(alias,set())
            payload={"record":r,"response_sha256":p["response_sha256"]}
            oid=digest(payload)
            entry=observed.setdefault(oid,{"observation_id":oid,**payload,"batch_ids":set()})
            entry["batch_ids"].add(bid)
        reports[bid]={"batch_id":bid,"status":b["status"],"reports":b["reports"]}
    docs={}
    for oid,o in observed.items():
        r=o["record"]; alias=(r["source"],r["source_record_id"]); ds=aliases[alias]
        conflict=len(ds)>1
        # A conflicting alias is not used to merge DOI-less observations.
        doi=r["doi"] or (next(iter(ds)) if len(ds)==1 else None)
        key="doi:"+doi if doi else "source:"+":".join(alias)
        doc=docs.setdefault(key,{"document_id":key,"doi":doi,"observations":[],"identity_conflict":False})
        o["batch_ids"]=sorted(o["batch_ids"])
        o["notice_status"]=notice(r["kind"])
        doc["observations"].append(o)
        doc["identity_conflict"]|=conflict
    for doc in docs.values():
        obs=sorted(doc["observations"],key=lambda o:(timestamp(o["record"]["retrieved_at"]),o["observation_id"]))
        doc["observations"]=obs
        doc["catalogues"]=sorted({o["record"]["source"] for o in obs})
        doc["catalogue_count"]=len(doc["catalogues"])
        doc["independent_evidence_count"]=None
        doc["first_observed_at"]=obs[0]["record"]["retrieved_at"]
        doc["last_observed_at"]=obs[-1]["record"]["retrieved_at"]
        doc["metadata_disagreements"]=[k for k in ("title","published","kind") if len({o["record"][k] for o in obs if o["record"][k] is not None})>1]
        doc["notice_flags"]=sorted({o["notice_status"] for o in obs if o["notice_status"]!="not_assessed"})
        doc["retraction_status"]="unverified"
        doc["review_state"]="requires_review"
    ledger={"schema_version":"0.4","batch_ids":sorted(batch_ids),"batch_reports":[reports[k] for k in sorted(reports)],
            "documents":[docs[k] for k in sorted(docs)],"publication_state":"not_reviewed"}
    return {**ledger,"ledger_sha256":digest(ledger)}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("batches",type=Path,nargs="+")
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    try:
        require(len(a.batches)<=MAX_BATCHES,"batch count")
        require(all(a.output.resolve()!=f.resolve() for f in a.batches),"output overlaps input")
        data=[]
        for f in a.batches:
            require(f.stat().st_size<=MAX_FILE,"input size")
            data.append(json.loads(f.read_text(encoding="utf-8")))
        ledger=replay(data)
        a.output.parent.mkdir(parents=True,exist_ok=True)
        tmp=a.output.with_suffix(a.output.suffix+".tmp")
        tmp.write_text(json.dumps(ledger,ensure_ascii=False,sort_keys=True,indent=2)+"\n",encoding="utf-8")
        os.replace(tmp,a.output)
        print(json.dumps({"documents":len(ledger["documents"]),"batches":len(ledger["batch_ids"]),"ledger_sha256":ledger["ledger_sha256"]}))
        return 0
    except (ValueError,TypeError,KeyError,OSError,AttributeError) as e:
        print("VERIFICATIO: "+str(e),file=sys.stderr)
        return 1
if __name__=="__main__":
    sys.exit(main())
