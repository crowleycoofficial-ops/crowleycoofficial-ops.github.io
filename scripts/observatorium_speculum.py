"""Produce a public aggregate health snapshot from the verified civil-science archive."""
import argparse, datetime as dt, json, sys
from pathlib import Path
from observatorium_memoria import read_memory, write, MAX_DAYS
from observatorium_verificatio import digest, require

SCHEMA="observatorium.speculum.v1"
def key(r):
    return "doi:"+r["doi"] if r["doi"] else "source:"+r["source"]+":"+r["source_record_id"]
def aggregate(seed,archives,index):
    seen={key(r) for r in seed["records"]}
    seed_count=len(seen); history=[]; latest=[]
    for a in archives:
        prior=len(seen); raw=0; latest=[]
        for b in a["batches"]:
            raw+=len(b["records"]);seen.update(key(r) for r in b["records"])
            for p in b["reports"]:
                latest.append({"topic":b["topic"],"source":p["source"],"status":p["status"],"records":p["records"],"retrieved_at":p["retrieved_at"]})
        added=len(seen)-prior
        history.append({"day":a["day"],"records":raw,"new_ids":added,"repeated_notices":raw-added,"cumulative_ids":len(seen),
                        "status":"ok" if all(p["status"]=="ok" and p["records"]>0 for p in latest) else "degraded"})
    require(len(seen)==len(index["documents"]) and len(history)==index["days"],"aggregate/index mismatch")
    require(index["last_day"]==(history[-1]["day"] if history else None),"last day mismatch")
    flags=sum(bool(r["notice_flags"]) for r in index["documents"])
    payload={"schema":SCHEMA,"scope":"civil_scientific_metadata","publication_state":"not_reviewed",
             "generated_at":dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
             "seed_document_ids":seed_count,"archive_days":len(history),"capacity_days":MAX_DAYS,
             "last_day":index["last_day"],"document_ids":len(seen),"references_requiring_review":len(seen),
             "documents_with_notice_flags":flags,"identity_conflict_count":len(index["identity_conflicts"]),
             "index_sha256":index["sha256"],"archive_replay":"passed_at_generation","history":history,"latest_reports":latest}
    return {**payload,"snapshot_sha256":digest(payload)}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--memory",type=Path,required=True);a=p.parse_args()
    try:
        seed,archives,index=read_memory(a.memory)
        snapshot=aggregate(seed,archives,index)
        write(a.memory/"speculum.json",snapshot)
        print(json.dumps({k:v for k,v in snapshot.items() if k not in {"history","latest_reports"}},ensure_ascii=False))
        return 0
    except (ValueError,TypeError,KeyError,OSError,AttributeError) as e:
        print("SPECULUM: "+str(e),file=sys.stderr);return 1
if __name__=="__main__":sys.exit(main())
