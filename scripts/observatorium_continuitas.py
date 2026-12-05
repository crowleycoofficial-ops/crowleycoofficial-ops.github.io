"""CONTINUITAS: bounded civil scholarly metadata collection and local review queue.
No automatic articles, individual monitoring, external-system integration, or publication.
"""
import argparse,json,sys
from pathlib import Path
from observatorium_acquisitio import TOPICS, SOURCES, run, now
from observatorium_verificatio import replay, digest, require, MAX_BATCHES, MAX_FILE
from observatorium_perennitas import json_bytes, write_new_tree

SCHEMA="observatorium.continuitas.v1"
MAX_STATE=64_000_000

def state_of(batches):
    require(isinstance(batches,list) and 1<=len(batches)<=MAX_BATCHES,"batch count; archive before continuing")
    require(all(len(json_bytes(b))<=MAX_FILE for b in batches),"batch size")
    unique={digest(b):b for b in batches}
    ordered=[unique[k] for k in sorted(unique)]
    ledger=replay(ordered)
    payload={"schema":SCHEMA,"batches":ordered,"ledger_sha256":ledger["ledger_sha256"],"publication_state":"not_reviewed"}
    return {**payload,"state_sha256":digest(payload)},ledger

def restore_state(state):
    require(isinstance(state,dict) and set(state)=={"schema","batches","ledger_sha256","publication_state","state_sha256"},"state fields")
    expected,ledger=state_of(state["batches"])
    require(expected==state,"state replay mismatch")
    return ledger

def queue(ledger,old):
    prior={d["document_id"]:d for d in old["documents"]} if old else {}
    rows=[]
    for d in ledger["documents"]:
        before=prior.get(d["document_id"])
        topics=sorted({o["record"]["topic"] for o in d["observations"]})
        # New observation timestamps alone do not make a document editorially new.
        reasons=[]
        if before is None:reasons.append("new_to_registry")
        if d["identity_conflict"]:reasons.append("identity_conflict")
        if d["notice_flags"]:reasons.append("publication_notice")
        if d["metadata_disagreements"]:reasons.append("metadata_disagreement")
        if before and d["notice_flags"]!=before["notice_flags"]:reasons.append("notice_flags_changed")
        rows.append({"document_id":d["document_id"],"doi":d["doi"],"topics":topics,
                     "catalogue_count":d["catalogue_count"],"notice_flags":d["notice_flags"],
                     "reasons":reasons,"review_state":"requires_review",
                     "independent_evidence_count":None})
    # Explicit notices and identity conflicts before new entries. No relevance/truth score.
    rows.sort(key=lambda r:(not bool(set(r["reasons"])&{"identity_conflict","publication_notice","notice_flags_changed"}), "new_to_registry" not in r["reasons"],r["document_id"]))
    return rows

def advance(previous,new_batches,seed=None):
    require((previous is None)!=(seed is None),"provide exactly one previous state or initial seed")
    if previous is not None:
        old=restore_state(previous);batches=previous["batches"]
    else:
        require(seed["topic"]=="metrology","unexpected initial seed topic")
        initial,old=state_of([seed]);batches=initial["batches"]
    require(isinstance(new_batches,list) and len(new_batches)==len(TOPICS),"one batch per fixed topic")
    require({b["topic"] for b in new_batches}==set(TOPICS),"topic coverage")
    for b in new_batches:
        require({r["source"] for r in b["reports"]}==set(SOURCES),"source coverage")
    merged=list({digest(b):b for b in batches+new_batches}.values())
    state,ledger=state_of(merged)
    rows=queue(ledger,old)
    reports=[{"topic":b["topic"],"source":r["source"],"status":r["status"],"records":r["records"],"retrieved_at":r["retrieved_at"]} for b in new_batches for r in b["reports"]]
    summary={"schema":"observatorium.continuitas.summary.v1","acquisition_status":"ok" if all(r["status"]=="ok" and r["records"]>0 for r in reports) else "degraded",
             "batches_retained":len(state["batches"]),"capacity_batches":MAX_BATCHES,
             "documents":len(rows),"new_document_ids":sum("new_to_registry" in r["reasons"] for r in rows),
             "records_this_cycle":sum(r["records"] for r in reports),"reports":reports,
             "state_sha256":state["state_sha256"],"publication_state":"not_reviewed"}
    return state,ledger,{"schema":"observatorium.continuitas.queue.v1","items":rows,"publication_state":"not_reviewed"},summary

def load(path):
    require(path.is_file() and path.stat().st_size<=MAX_STATE,"state size")
    return json.loads(path.read_text(encoding="utf-8"))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    g=p.add_mutually_exclusive_group(required=True);g.add_argument("--previous",type=Path);g.add_argument("--seed",type=Path)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    try:
        require(not a.output.exists(),"new output directory required")
        previous=load(a.previous) if a.previous else None;seed=load(a.seed) if a.seed else None
        if previous is not None:restore_state(previous)
        else:state_of([seed])
        require((len(previous["batches"]) if previous else 1)+len(TOPICS)<=MAX_BATCHES,"archive required before acquisition")
        batches=[run(topic) for topic in TOPICS]
        state,ledger,review,summary=advance(previous,batches,seed)
        files={"state.json":json_bytes(state),"ledger.json":json_bytes(ledger),"review-queue.json":json_bytes(review),"summary.json":json_bytes(summary)}
        require(len(files["state.json"])<=MAX_STATE,"state exceeds limit")
        write_new_tree(a.output,files)
        print(json.dumps(summary,ensure_ascii=False))
        if summary["acquisition_status"]!="ok":print("::warning::Acquisition degraded; valid observations and failure reports retained, not scientific success.")
        # Exit 0 means the state was persisted, not that every source succeeded.
        return 0
    except (ValueError,TypeError,KeyError,OSError,AttributeError) as e:
        print("CONTINUITAS: "+str(e),file=sys.stderr);return 1
if __name__=="__main__":sys.exit(main())
