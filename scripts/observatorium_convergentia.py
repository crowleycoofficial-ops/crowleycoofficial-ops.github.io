"""CONVERGENTIA: offline exchange of scholarly DOI references.
No discovery, new acquisition, individual records, claims or automatic evidence admission.
"""
import argparse,json,os,re,sys
from pathlib import Path
from observatorium_analytica import build, MAX_LEDGER, MAX_DRAFT
from observatorium_acquisitio import TOPICS, SOURCES, doi_of
from observatorium_verificatio import digest, require, timestamp

SCHEMA="observatorium.convergentia.v1"
MAX_REFS=600
MAX_FILE=8_000_000
NOTICES={"source_labels_work_retracted","retraction_notice_candidate","correction_notice_candidate","expression_of_concern_candidate"}
HASH=re.compile(r"[a-f0-9]{64}")
def is_hash(v): return isinstance(v,str) and HASH.fullmatch(v) is not None
def envelope(payload): return {**payload,"exchange_sha256":digest(payload)}
def export(ledger,draft,dossier):
    require(build(ledger,draft)==dossier,"dossier replay mismatch")
    docs={d["document_id"]:d for d in ledger["documents"]}
    selected={}; excluded=set()
    for c in dossier["claims"]:
        for r in c["references"]:
            did=r["document_id"];doc=docs[did]
            if doc["identity_conflict"] or not doc["doi"]:
                excluded.add(did);continue
            doi=doc["doi"]
            require(doi_of(doi)==doi and did=="doi:"+doi,"DOI identity")
            # Include only observations for the same fixed scholarly topic.
            obs=[o for o in doc["observations"] if o["record"]["topic"]==dossier["topic"]]
            require(bool(obs),"no topic observations")
            selected[doi]={"doi":doi,"document_id":did,"observations":sorted([
                {"observation_id":o["observation_id"],"catalogue":o["record"]["source"],
                 "retrieved_at":o["record"]["retrieved_at"],"response_sha256":o["response_sha256"],
                 "notice_status":o["notice_status"]} for o in obs],key=lambda o:o["observation_id"]),
                "notice_flags":sorted({o["notice_status"] for o in obs if o["notice_status"]!="not_assessed"}),
                "independent_evidence_count":None,"retraction_status":"unverified","review_state":"requires_review"}
    payload={"schema":SCHEMA,"producer":"OBSERVATORIUM","topic":dossier["topic"],
        "ledger_sha256":ledger["ledger_sha256"],"dossier_sha256":dossier["dossier_sha256"],
        "references":[selected[k] for k in sorted(selected)],"excluded_document_count":len(excluded),
        "admission_state":"references_only_not_evidence"}
    result=envelope(payload);validate(result);return result
def validate(x):
    fields={"schema","producer","topic","ledger_sha256","dossier_sha256","references","excluded_document_count","admission_state","exchange_sha256"}
    require(isinstance(x,dict) and set(x)==fields,"exchange fields")
    require(x["schema"]==SCHEMA and x["producer"]=="OBSERVATORIUM","exchange version/producer")
    require(x["topic"] in TOPICS,"topic")
    require(all(is_hash(x[k]) for k in ("ledger_sha256","dossier_sha256","exchange_sha256")),"hash format")
    require(digest({k:v for k,v in x.items() if k!="exchange_sha256"})==x["exchange_sha256"],"exchange digest")
    require(x["admission_state"]=="references_only_not_evidence","admission state")
    n=x["excluded_document_count"];require(type(n) is int and 0<=n<=MAX_REFS,"excluded count")
    rows=x["references"];require(isinstance(rows,list) and len(rows)+n<=MAX_REFS,"reference count")
    seen=set()
    for r in rows:
        require(set(r)=={"doi","document_id","observations","notice_flags","independent_evidence_count","retraction_status","review_state"},"reference fields")
        d=r["doi"];require(isinstance(d,str) and len(d)<=512 and doi_of(d)==d and r["document_id"]=="doi:"+d and d not in seen,"DOI identity")
        seen.add(d)
        require(r["independent_evidence_count"] is None and r["retraction_status"]=="unverified" and r["review_state"]=="requires_review","evidence promotion")
        obs=r["observations"];require(isinstance(obs,list) and 1<=len(obs)<=3000,"observation count")
        ids=set();flags=set()
        for o in obs:
            require(set(o)=={"observation_id","catalogue","retrieved_at","response_sha256","notice_status"},"observation fields")
            oid=o["observation_id"]
            require(is_hash(oid) and oid not in ids and is_hash(o["response_sha256"]),"observation hashes")
            ids.add(oid);require(o["catalogue"] in SOURCES,"catalogue")
            timestamp(o["retrieved_at"])
            flag=o["notice_status"];require(flag in NOTICES|{"not_assessed"},"notice")
            if flag!="not_assessed": flags.add(flag)
        require(r["notice_flags"]==sorted(flags),"notice flags")
        require([o["observation_id"] for o in obs]==sorted(ids),"observation order")
    require([r["doi"] for r in rows]==sorted(seen),"DOI order")
    return x
def compare(old,new):
    validate(old);validate(new)
    require(old["topic"]==new["topic"],"topic mismatch")
    a={r["doi"]:r for r in old["references"]};b={r["doi"]:r for r in new["references"]}
    changed=[]
    for d in sorted(a.keys()&b.keys()):
        if a[d]==b[d]:continue
        changed.append({"doi":d,"notice_flags_before":a[d]["notice_flags"],"notice_flags_after":b[d]["notice_flags"],
            "observations_added":sorted({o["observation_id"] for o in b[d]["observations"]}-{o["observation_id"] for o in a[d]["observations"]}),
            "observations_missing_from_new_snapshot":sorted({o["observation_id"] for o in a[d]["observations"]}-{o["observation_id"] for o in b[d]["observations"]})})
    return {"schema":"observatorium.convergentia.diff.v1","topic":old["topic"],
            "before":old["exchange_sha256"],"after":new["exchange_sha256"],"added":sorted(b.keys()-a.keys()),
            "missing_from_new_snapshot":sorted(a.keys()-b.keys()),"changed":changed,
            "interpretation":"snapshot_difference_not_retraction_or_evidence"}
def load(p,limit=MAX_FILE):
    require(p.stat().st_size<=limit,"input size")
    return json.loads(p.read_text(encoding="utf-8"))
def main():
    p=argparse.ArgumentParser(description=__doc__);s=p.add_subparsers(dest="cmd",required=True)
    e=s.add_parser("export")
    for key in ("ledger","draft","dossier","output"):e.add_argument("--"+key,type=Path,required=True)
    v=s.add_parser("validate");v.add_argument("input",type=Path)
    c=s.add_parser("compare");c.add_argument("before",type=Path);c.add_argument("after",type=Path);c.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    try:
        if a.cmd=="validate":
            x=validate(load(a.input));print(json.dumps({"schema":x["schema"],"references":len(x["references"]),"admission_state":x["admission_state"]}));return 0
        inputs=[a.ledger,a.draft,a.dossier] if a.cmd=="export" else [a.before,a.after]
        require(a.output.resolve() not in {f.resolve() for f in inputs} and not a.output.exists(),"new output required")
        x=export(load(a.ledger,MAX_LEDGER),load(a.draft,MAX_DRAFT),load(a.dossier)) if a.cmd=="export" else compare(load(a.before),load(a.after))
        data=json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2)+"\n"
        require(len(data.encode("utf-8"))<=MAX_FILE,"output size")
        a.output.parent.mkdir(parents=True,exist_ok=True)
        with a.output.open("x",encoding="utf-8") as f:f.write(data)
        print(json.dumps({"schema":x["schema"],"output":str(a.output)}));return 0
    except (ValueError,TypeError,KeyError,OSError,AttributeError) as e:
        print("CONVERGENTIA: "+str(e),file=sys.stderr);return 1
if __name__=="__main__":sys.exit(main())
