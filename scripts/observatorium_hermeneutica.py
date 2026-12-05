"""HERMENEUTICA: bind declared scholarly reading notes to ANALYTICA references.
Offline; no retrieval, inferred results, automatic translation or editorial approval.
"""
import argparse,json,re,sys
from pathlib import Path
from observatorium_analytica import build,nonempty,MAX_LEDGER,MAX_DRAFT
from observatorium_verificatio import digest,require,check_date
from observatorium_perennitas import json_bytes,write_new_tree,raw_sha

SCHEMA="observatorium.hermeneutica.v1"
SCOPES={"metadata","abstract","full_text_declared"}
def bilingual(v,limit=4000):
    return isinstance(v,dict) and set(v)=={"fr","en"} and all(nonempty(x,limit) for x in v.values())
def prepare(ledger,draft,reading):
    dossier=build(ledger,draft)
    require(set(reading)=={"schema","dossier_sha256","read_on","title","summary","claims","comparison","reproduction"} and reading["schema"]==SCHEMA,"reading contract")
    require(reading["dossier_sha256"]==dossier["dossier_sha256"],"dossier binding")
    require(isinstance(reading["read_on"],str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}",reading["read_on"]),"date")
    check_date(reading["read_on"])
    require(bilingual(reading["title"],200) and bilingual(reading["summary"],600),"bilingual header")
    originals={c["claim_id"]:c for c in dossier["claims"]}
    require(isinstance(reading["claims"],list) and len(reading["claims"])==len(originals),"claim parity")
    seen=set();notes=[]
    for c in reading["claims"]:
        require(set(c)=={"claim_id","statement","limitations","test_condition","readings"},"reading claim fields")
        cid=c["claim_id"];require(cid in originals and cid not in seen,"claim parity");seen.add(cid)
        o=originals[cid]
        require(bilingual(c["statement"]) and bilingual(c["limitations"]),"bilingual claim")
        require((o["test_condition"] is None and c["test_condition"] is None) or (o["test_condition"] is not None and bilingual(c["test_condition"])),"condition parity")
        refs={(r["document_id"],r["observation_id"],r["role"]) for r in o["references"]}
        require(isinstance(c["readings"],list) and len(c["readings"])==len(refs),"reading reference parity")
        supplied=set()
        for r in c["readings"]:
            require(set(r)=={"document_id","observation_id","role","scope","locator","summary","limits"},"reading reference fields")
            k=(r["document_id"],r["observation_id"],r["role"])
            require(k in refs and k not in supplied,"unresolved reading");supplied.add(k)
            require(r["scope"] in SCOPES and nonempty(r["locator"],300) and bilingual(r["summary"]) and bilingual(r["limits"]),"reading scope or text")
            if r["scope"]=="metadata":require(r["role"]=="context","metadata is context only")
            if r["scope"]!="full_text_declared":require(o["class"] not in {"FACTUM","REPRODUCTIO","CONTRADICTIO"},"limited reading cannot support this class")
        require(supplied==refs,"reading reference coverage")
        if not refs:require(o["class"]=="INCERTITUDO","unsupported claim")
        notes.append({**c,"class":o["class"],"assessment":"unassessed"})
    require(set(reading["comparison"])=={"status","notes"} and reading["comparison"]["status"] in {"not_performed","comparison_declared"} and bilingual(reading["comparison"]["notes"]),"comparison")
    if reading["comparison"]["status"]=="comparison_declared":
        require(len({r["document_id"] for c in reading["claims"] for r in c["readings"] if r["scope"]=="full_text_declared"})>=2,"comparison needs two declared full-text documents")
    require(set(reading["reproduction"])=={"status","plan","limitations"} and reading["reproduction"]["status"]=="not_performed" and bilingual(reading["reproduction"]["plan"]) and bilingual(reading["reproduction"]["limitations"]),"reproduction contract")
    proposal={"schema":SCHEMA,"dossier_sha256":dossier["dossier_sha256"],"reading_sha256":digest(reading),
              "read_on":reading["read_on"],"title":reading["title"],"summary":reading["summary"],"claims":sorted(notes,key=lambda c:c["claim_id"]),
              "comparison":reading["comparison"],"reproduction":reading["reproduction"],"review_state":"requires_human_review",
              "publication_state":"not_reviewed","source_access":"declared_not_machine_verified","independent_evidence_count":None}
    return dossier,{**proposal,"proposal_sha256":digest(proposal)}
def load(p,limit):
    require(p.is_file() and p.stat().st_size<=limit,"input size")
    return json.loads(p.read_text(encoding="utf-8"))
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("ledger","draft","reading","output"):p.add_argument("--"+name,type=Path,required=True)
    a=p.parse_args()
    try:
        d,r=prepare(load(a.ledger,MAX_LEDGER),load(a.draft,MAX_DRAFT),load(a.reading,MAX_DRAFT))
        files={"dossier.json":json_bytes(d),"proposal.json":json_bytes(r)}
        files["manifest.json"]=json_bytes({"schema":SCHEMA,"files":{k:raw_sha(v) for k,v in sorted(files.items())},"publication_state":"not_reviewed"})
        write_new_tree(a.output,files)
        print(json.dumps({"claims":len(r["claims"]),"proposal_sha256":r["proposal_sha256"],"source_access":r["source_access"],"publication_state":r["publication_state"]}))
        return 0
    except (ValueError,TypeError,KeyError,OSError,AttributeError) as e:
        print("HERMENEUTICA: "+str(e),file=sys.stderr);return 1
if __name__=="__main__":sys.exit(main())
