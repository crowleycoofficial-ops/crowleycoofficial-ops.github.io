"""MEMORIA PERPETUA: daily civil-science bibliography archives, review only.
No arbitrary searches, full texts, person dossiers, automatic publication or external integrations.
"""
import argparse,datetime as dt,json,re,sys
from pathlib import Path
from observatorium_acquisitio import TOPICS,SOURCES,run
from observatorium_verificatio import validated,replay,digest,require,notice
from observatorium_perennitas import json_bytes

SCHEMA="observatorium.memoria.v1"
SEED_HASH="7de81f9cca675b6053ac19767048f41e1f93ca25c581e2f635d213a298942b97"
MAX_DAYS=366
MAX_ARCHIVE=2_000_000

def date_of(s):
    require(isinstance(s,str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}",s),"archive day")
    return dt.date.fromisoformat(s)
def load(p):
    require(p.is_file() and not p.is_symlink() and p.stat().st_size<=MAX_ARCHIVE,"archive size/type")
    return json.loads(p.read_text(encoding="utf-8"))
def seal(payload):return {**payload,"sha256":digest(payload)}
def validate_seed(seed,expected=SEED_HASH):
    require(seed["topic"]=="metrology" and replay([seed])["ledger_sha256"]==expected,"seed mismatch")
    return seed
def daily(day,batches,previous):
    date_of(day)
    require(isinstance(batches,list) and len(batches)==len(TOPICS),"one batch per topic")
    require({b["topic"] for b in batches}==set(TOPICS),"topic coverage")
    for b in batches:
        require({r["source"] for r in b["reports"]}==set(SOURCES),"source coverage")
        list(validated(b))
    return seal({"schema":SCHEMA,"day":day,"previous_sha256":previous,
                 "batches":sorted(batches,key=lambda b:b["topic"]),"publication_state":"not_reviewed"})
def rebuild(seed,archives,expected=SEED_HASH):
    validate_seed(seed,expected)
    require(len(archives)<=MAX_DAYS,"archive capacity; migrate before continuing")
    tip=digest(seed);last=None;docs={};aliases={}
    def ingest(b,day):
        for r,p in validated(b):
            alias=r["source"]+":"+r["source_record_id"]
            key="doi:"+r["doi"] if r["doi"] else "source:"+alias
            d=docs.setdefault(key,{"id":key,"first_archive":day,"last_archive":day,"topics":set(),"catalogues":set(),"notice_flags":set()})
            d["last_archive"]=day;d["topics"].add(r["topic"]);d["catalogues"].add(r["source"])
            f=notice(r["kind"])
            if f!="not_assessed":d["notice_flags"].add(f)
            if r["doi"]:aliases.setdefault(alias,set()).add(r["doi"])
    ingest(seed,"seed")
    for a in archives:
        day=a["day"];current=date_of(day)
        require(last is None or current>last,"duplicate or out-of-order day")
        require(a==daily(day,a["batches"],tip),"archive digest or chain mismatch")
        for b in a["batches"]:ingest(b,day)
        tip=a["sha256"];last=current
    rows=[]
    for key in sorted(docs):
        d=docs[key];rows.append({**d,"topics":sorted(d["topics"]),"catalogues":sorted(d["catalogues"]),
                               "notice_flags":sorted(d["notice_flags"]),"review_state":"requires_review",
                               "independent_evidence_count":None})
    payload={"schema":SCHEMA,"days":len(archives),"last_day":last.isoformat() if last else None,
             "tip_sha256":tip,"documents":rows,
             "identity_conflicts":sorted(k for k,v in aliases.items() if len(v)>1),
             "publication_state":"not_reviewed"}
    return seal(payload)
def summary(old,new,archive):
    previous={r["id"]:r for r in old["documents"]}
    review=[]
    for r in new["documents"]:
        before=previous.get(r["id"])
        reasons=[]
        if before is None:reasons.append("new_to_registry")
        if r["notice_flags"] and (before is None or before["notice_flags"]!=r["notice_flags"]):reasons.append("notice_flags")
        if reasons:review.append({"id":r["id"],"reasons":reasons,"review_state":"requires_review"})
    reports=[{"topic":b["topic"],"source":r["source"],"status":r["status"],"records":r["records"]} for b in archive["batches"] for r in b["reports"]]
    return {"schema":SCHEMA,"day":archive["day"],"status":"ok" if all(r["status"]=="ok" and r["records"]>0 for r in reports) else "degraded",
            "records":sum(r["records"] for r in reports),"document_ids":len(new["documents"]),
            "days":new["days"],"capacity_days":MAX_DAYS,"index_sha256":new["sha256"],
            "identity_conflicts":new["identity_conflicts"],"review_queue":review,"reports":reports,
            "publication_state":"not_reviewed"}
def read_memory(root):
    seed=load(root/"seed.json")
    files=sorted((root/"daily").glob("*.json"))
    require(len(files)<=MAX_DAYS,"archive capacity")
    archives=[]
    for f in files:
        a=load(f);require(f.name==a["day"]+".json","archive filename");archives.append(a)
    current=rebuild(seed,archives)
    require((root/"index.json").is_file(),"missing index")
    stored=json.loads((root/"index.json").read_text(encoding="utf-8"))
    require(stored==current,"persisted index replay mismatch")
    return seed,archives,current
def write(p,x):
    data=json_bytes(x);tmp=p.with_suffix(".tmp");tmp.write_bytes(data);tmp.replace(p)
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--memory",type=Path,required=True)
    p.add_argument("--seed",type=Path);p.add_argument("--verify-only",action="store_true");a=p.parse_args()
    root=a.memory
    try:
        if a.seed:
            require(not (root/"seed.json").exists() and not (root/"index.json").exists() and not (root/"daily").exists(),"refuse reset")
            seed=validate_seed(load(a.seed));archives=[];old=rebuild(seed,archives)
            root.mkdir(parents=True,exist_ok=True);(root/"daily").mkdir()
            write(root/"seed.json",seed);write(root/"index.json",old)
        else:seed,archives,old=read_memory(root)
        if a.verify_only:print("PASS: archive replay",old["sha256"]);return 0
        today=dt.datetime.now(dt.timezone.utc).date().isoformat()
        if old["last_day"]==today:
            print("Daily archive already present; no additional requests.");return 0
        require(old["last_day"] is None or old["last_day"]<today,"clock regression")
        require(len(archives)<MAX_DAYS,"archive capacity; migrate before collecting")
        batches=[run(t) for t in TOPICS]
        arc=daily(today,batches,old["tip_sha256"])
        new=rebuild(seed,archives+[arc])
        status=summary(old,new,arc)
        require(len(json_bytes(arc))<=MAX_ARCHIVE,"daily archive too large")
        write(root/"daily"/(today+".json"),arc);write(root/"index.json",new);write(root/"latest.json",status)
        read_memory(root)
        print(json.dumps({k:v for k,v in status.items() if k not in {"review_queue","identity_conflicts"}},ensure_ascii=False))
        if status["status"]!="ok":print("::warning::Degraded acquisition; failure reports retained.")
        return 0
    except (ValueError,TypeError,KeyError,OSError,AttributeError) as e:
        print("MEMORIA: "+str(e),file=sys.stderr);return 1
if __name__=="__main__":sys.exit(main())
