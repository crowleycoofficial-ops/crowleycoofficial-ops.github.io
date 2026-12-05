"""REDACTIO: reproducible review packets from existing civil-science metadata.
No network, inference from titles, automatic translation or publication.
"""
import argparse,json,sys
from pathlib import Path
from observatorium_memoria import read_memory,rebuild,SEED_HASH
from observatorium_verificatio import replay,digest,require
from observatorium_analytica import build
from observatorium_perennitas import json_bytes,write_new_tree,raw_sha

SCHEMA="observatorium.redactio.v1"
LIMIT=5
LABELS={
    "materials":{"fr":"Sciences des matériaux","en":"Materials science"},
    "energy":{"fr":"Énergies renouvelables","en":"Renewable energy"},
    "metrology":{"fr":"Métrologie","en":"Metrology"},
    "civil-robotics":{"fr":"Robotique industrielle civile","en":"Civil manufacturing robotics"},
    "biomedical":{"fr":"Épidémiologie","en":"Epidemiology"}
}
CHECKLIST={
    "fr":["Lire la publication et vérifier la référence.","Contrôler méthodes, résultats et limites.","Vérifier corrections, rétractations et droits.","Documenter les affirmations et leurs références.","Rédiger et relire les deux versions linguistiques."],
    "en":["Read the publication and confirm the reference.","Check methods, results and limitations.","Check corrections, retractions and rights.","Document claims and precise references.","Write and review both language versions."]
}
def prepare(seed,archives,index,expected=SEED_HASH):
    require(rebuild(seed,archives,expected)==index,"memory replay mismatch")
    require(bool(archives),"no daily archive")
    current=archives[-1];previous=rebuild(seed,archives[:-1],expected)
    before={r["id"]:r for r in previous["documents"]}
    after={r["id"]:r for r in index["documents"]}
    conflicts=set(index["identity_conflicts"])
    files={};reports=[]
    for batch in sorted(current["batches"],key=lambda b:b["topic"]):
        topic=batch["topic"];ledger=replay([batch])
        candidates=[];excluded=0
        for d in ledger["documents"]:
            key=d["document_id"]
            if not d["doi"] or key not in after or d["identity_conflict"] or any(
                o["record"]["source"]+":"+o["record"]["source_record_id"] in conflicts for o in d["observations"]
            ):
                excluded+=1;continue
            old=before.get(key);new=after[key]
            reasons=[]
            if old is None:reasons.append("new_registry_identity")
            if new["notice_flags"] and (old is None or old["notice_flags"]!=new["notice_flags"]):
                reasons.append("changed_notice_flags")
            if reasons:candidates.append((key,reasons,d))
        candidates.sort(key=lambda c:("changed_notice_flags" not in c[1],c[0]))
        selected=candidates[:LIMIT];claims=[];cards=[]
        for i,(key,reasons,d) in enumerate(selected,1):
            observations=d["observations"]
            refs=[{"document_id":key,"observation_id":o["observation_id"],"role":"context",
                   "locator":"Catalogue metadata only; full text not inspected."} for o in observations[:12]]
            cid=f"review-{i:02d}"
            claims.append({"claim_id":cid,"class":"INCERTITUDO",
                "statement":"The methods, results and applicability of this publication remain unevaluated in this packet.",
                "limitations":"Only acquired bibliographic metadata is available; no full-text review, independent reproduction or correction search has been performed.",
                "test_condition":None,"references":refs})
            cards.append({"claim_id":cid,"document_id":key,"reasons":reasons,
                          "observations":[{"observation_id":o["observation_id"],"catalogue":o["record"]["source"],
                                           "response_sha256":o["response_sha256"]} for o in observations],
                          "notice_flags":after[key]["notice_flags"],"review_state":"requires_review"})
        report={"topic":topic,"source_status":batch["status"],"eligible":len(candidates),"selected":len(selected),
                "deferred":len(candidates)-len(selected),"identity_excluded":excluded}
        reports.append(report)
        packet={"schema":SCHEMA,"topic":topic,"labels":LABELS[topic],"archive_day":current["day"],
                "archive_sha256":current["sha256"],"memory_index_sha256":index["sha256"],
                "checklist":CHECKLIST,"candidates":[{"document_id":k,"reasons":why} for k,why,_ in candidates],
                "selected":cards,"publication_state":"not_reviewed","report":report}
        files[f"{topic}/packet.json"]=json_bytes(packet)
        if claims:
            draft={"schema_version":"0.5-draft","topic":topic,"title":"Documentary reading packet: "+topic,
                   "claims":claims}
            dossier=build(ledger,draft)
            files[f"{topic}/ledger.json"]=json_bytes(ledger)
            files[f"{topic}/draft.json"]=json_bytes(draft)
            files[f"{topic}/dossier.json"]=json_bytes(dossier)
    manifest={"schema":SCHEMA,"archive_day":current["day"],"archive_sha256":current["sha256"],
              "memory_index_sha256":index["sha256"],"topics":reports,
              "files":{p:raw_sha(v) for p,v in sorted(files.items())},"publication_state":"not_reviewed"}
    manifest["manifest_sha256"]=digest(manifest)
    files["manifest.json"]=json_bytes(manifest)
    return files,manifest
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--memory",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    try:
        seed,archives,index=read_memory(a.memory)
        files,manifest=prepare(seed,archives,index)
        write_new_tree(a.output,files)
        print(json.dumps({k:v for k,v in manifest.items() if k!="files"},ensure_ascii=False))
        return 0
    except (ValueError,TypeError,KeyError,OSError,AttributeError) as e:
        print("REDACTIO: "+str(e),file=sys.stderr);return 1
if __name__=="__main__":sys.exit(main())
