"""CRITICA I: separate epistemic dimensions, with no universal credibility score.
Only public aggregate metadata and already-reviewed educational cards.
"""
import json,hashlib,sys
from pathlib import Path
from datetime import date

def need(ok,msg):
    if not ok: raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def load(path,file):
    raw=(path/file).read_bytes();m=json.loads((path/"manifest.json").read_text())
    need(sha(raw)==m["sha256"] and len(raw)==m["bytes"],"integrity")
    return json.loads(raw),m
def qualify(record):
    """Classify an explicit record, never infer authority from its host or DOI."""
    need(record["kind"] in {"aggregate-metadata","editorial-synthesis","publication","preprint","simulation","physical-experiment"},"kind")
    need(record["access"] in {"metadata-only","excerpt-examined","full-text-examined"},"access")
    need(record["review"] in {"unknown","not-peer-reviewed","peer-reviewed"},"review")
    need(record["correction"] in {"unknown","none-documented","corrected","retracted","expression-of-concern"},"correction")
    need(record["reproduction"] in {"not-assessed","synthetic-reproduced","independent-reproduction-documented","failed"},"reproduction")
    need(record["contradiction"] in {"not-assessed","documented","none-found-in-defined-review"},"contradiction")
    flags=[]
    if record["access"]=="metadata-only":flags.append("text-not-examined")
    if record["review"]=="unknown":flags.append("review-unknown")
    if record["correction"]=="unknown":flags.append("correction-status-unknown")
    if record["contradiction"]=="not-assessed":flags.append("contradictions-not-assessed")
    if record["kind"]=="preprint":flags.append("preprint-status")
    if record["correction"] in {"retracted","expression-of-concern"}:flags.append("publication-warning")
    if record["reproduction"]=="failed":flags.append("reproduction-failed")
    if record["reproduction"]=="synthetic-reproduced":flags.append("not-physical-evidence")
    if record["kind"]=="aggregate-metadata":
        return {"disposition":"metadata-only","flags":flags}
    if record["correction"] in {"retracted","expression-of-concern"} or record["reproduction"]=="failed":
        return {"disposition":"review-required","flags":flags}
    if record["access"]=="metadata-only":return {"disposition":"metadata-only","flags":flags}
    if record["kind"]=="editorial-synthesis" and record["reproduction"]=="synthetic-reproduced":
        return {"disposition":"educational-reference","flags":flags}
    # This classifier does not admit new scientific evidence or train a model.
    return {"disposition":"review-required","flags":flags}
def build(memory,exchange,out):
    mem,mm=load(memory,"cards.json")
    ex,em=load(exchange,"exchange.json")
    need(mem["schema"]=="oculus.memoria.v2" and len(mem["cards"])==54,"memory schema")
    need(ex["schema"]=="oculus.convergentia.v1" and ex["promotion"]=="not-evidence-or-training","exchange schema")
    docs={}
    for c in mem["cards"]:
        need(c["status"]=="editorial-synthesis" and c["calculation_status"]=="reproduced-synthetic","scope")
        d=docs.setdefault(c["document"],{"id":c["document"],"title":c["title"],"kind":"editorial-synthesis","access":"excerpt-examined","review":"unknown","correction":"unknown","reproduction":"synthetic-reproduced","contradiction":"not-assessed","limits":c["limits"],"date":c["date"],"version":c["version"],"cards":[],"reference_count":0})
        need(d["title"]==c["title"] and d["limits"]==c["limits"],"inconsistent document")
        d["cards"].append(c["id"]);d["reference_count"]+=len(c["references"])
    need(len(docs)==18,"document count")
    for d in docs.values():d.update(qualify(d))
    collectors=[]
    for s in ex["sources"]:
        d={"id":s["source"],"kind":"aggregate-metadata","access":"metadata-only","review":"unknown","correction":"unknown","reproduction":"not-assessed","contradiction":"not-assessed","source_total":s["total"],"collection_status":s["status"]}
        d.update(qualify(d));collectors.append(d)
    need(sum(c["source_total"] for c in collectors)==ex["total"],"count mismatch")
    report={"schema":"oculus.critica.v1","scope":"Classification of existing reviewed educational notes and public collection counters, not a review of external full texts.","inputs":{"memory_sha256":mm["sha256"],"exchange_sha256":em["sha256"]},"documents":sorted(docs.values(),key=lambda d:d["id"]),"collectors":collectors,"counts":{"educational_documents":18,"passages":54,"source_local_metadata":ex["total"],"collectors":len(collectors),"external_publications_reviewed":0,"physical_experiments_verified":0},"promotion":"none"}
    out.mkdir(parents=True,exist_ok=True)
    raw=(json.dumps(report,ensure_ascii=False,sort_keys=True,separators=(",",":"))+"\n").encode()
    (out/"report.json").write_bytes(raw)
    (out/"manifest.json").write_text(json.dumps({"schema":"oculus.critica.manifest.v1","sha256":sha(raw),"bytes":len(raw),"inputs":report["inputs"]},sort_keys=True)+"\n")
    print("CRITICA_PASS",json.dumps(report["counts"]))
if __name__=="__main__":build(*map(Path,sys.argv[1:]))
