"""ANALYTICA: offline, review-only scholarly analysis dossiers.
Class labels are author annotations, not automatically verified facts.
"""
import argparse, json, os, re, sys, unicodedata
from pathlib import Path
from observatorium_verificatio import digest, require, MAX_BATCHES
from observatorium_acquisitio import TOPICS

CLASSES=("FACTUM","ASSERTIO","HYPOTHESIS","INTERPRETATIO","CONTRADICTIO","INCERTITUDO","REPRODUCTIO","FALSIFICATIO")
ROLES=("supports","challenges","context","method")
MAX_CLAIMS=50
MAX_REFS=12
MAX_LEDGER=64_000_000
MAX_DRAFT=1_000_000

def nonempty(value, limit=4000):
    return isinstance(value,str) and 0<len(value.strip())<=limit and value==unicodedata.normalize("NFC",value)

def index_ledger(ledger):
    require(ledger["schema_version"]=="0.4" and ledger["publication_state"]=="not_reviewed","ledger contract")
    payload={k:v for k,v in ledger.items() if k!="ledger_sha256"}
    require(digest(payload)==ledger["ledger_sha256"],"ledger digest mismatch")
    index={}
    for doc in ledger["documents"]:
        did=doc["document_id"]
        require(did not in index and doc["review_state"]=="requires_review","document identity or state")
        require(doc["independent_evidence_count"] is None,"independence not established")
        obs={}
        for o in doc["observations"]:
            oid=o["observation_id"]
            require(oid not in obs,"duplicate observation")
            require(digest({"record":o["record"],"response_sha256":o["response_sha256"]})==oid,"observation digest mismatch")
            require(o["record"]["state"]=="unreviewed","observation state")
            obs[oid]=o
        require(bool(obs),"empty document")
        index[did]=(doc,obs)
    return index

def build(ledger,draft):
    index=index_ledger(ledger)
    require(set(draft)=={"schema_version","topic","title","claims"} and draft["schema_version"]=="0.5-draft","draft contract")
    topic=draft["topic"]
    require(topic in TOPICS,"scientific topic")
    require(nonempty(draft["title"],200),"dossier title")
    claims=draft["claims"]
    require(isinstance(claims,list) and 1<=len(claims)<=MAX_CLAIMS,"claim count")
    ids=set(); output=[]
    for c in claims:
        require(set(c)=={"claim_id","class","statement","limitations","test_condition","references"},"claim fields")
        cid=c["claim_id"]; kind=c["class"]
        require(isinstance(cid,str) and re.fullmatch(r"[a-z0-9][a-z0-9-]{0,63}",cid) and cid not in ids,"claim id")
        ids.add(cid)
        require(kind in CLASSES,"epistemic class")
        require(nonempty(c["statement"]) and nonempty(c["limitations"]),"statement and limitations required")
        condition=c["test_condition"]
        require(condition is None or nonempty(condition),"test condition")
        if kind in {"HYPOTHESIS","REPRODUCTIO","FALSIFICATIO"}:
            require(nonempty(condition),"test condition required")
        refs=c["references"]
        require(isinstance(refs,list) and len(refs)<=MAX_REFS,"reference count")
        if kind!="INCERTITUDO": require(bool(refs),"reference required")
        seen=set(); resolved=[]; roles={}
        for ref in refs:
            require(set(ref)=={"document_id","observation_id","role","locator"},"reference fields")
            did=ref["document_id"]; oid=ref["observation_id"]; role=ref["role"]
            require(did in index and oid in index[did][1],"unresolved document/observation")
            require(role in ROLES and nonempty(ref["locator"],300),"reference role or locator")
            require((did,oid,role) not in seen,"duplicate reference")
            seen.add((did,oid,role)); roles.setdefault(role,set()).add(did)
            doc,observations=index[did]; o=observations[oid]; r=o["record"]
            require(r["topic"]==topic,"reference topic mismatch")
            resolved.append({**ref,"catalogue":r["source"],"title":r["title"],
                "notice_status":o["notice_status"],"identity_conflict":doc["identity_conflict"],
                "retraction_status":doc["retraction_status"]})
        if kind=="FACTUM": require(bool(roles.get("supports")),"fact candidate needs supporting reference")
        if kind=="CONTRADICTIO":
            require(any(a!=b for a in roles.get("supports",set()) for b in roles.get("challenges",set())),"distinct documents needed for contradiction")
        if kind=="REPRODUCTIO": require(bool(roles.get("method")),"reproduction candidate needs method reference")
        flags=[]
        if any(r["identity_conflict"] for r in resolved): flags.append("identity_conflict")
        if any(r["notice_status"]!="not_assessed" for r in resolved): flags.append("publication_notice")
        if not refs: flags.append("evidence_missing")
        flags.extend(["full_text_not_verified","independence_unknown","human_review_required"])
        # A reference locator is an editorial pointer, not a proof of inspection.
        out={**c,"references":sorted(resolved,key=lambda r:(r["document_id"],r["observation_id"],r["role"],r["locator"])),
             "assessment":"unassessed","review_state":"requires_review","independent_evidence_count":None,
             "flags":sorted(flags)}
        output.append(out)
    result={"schema_version":"0.5","topic":topic,"title":draft["title"],"ledger_sha256":ledger["ledger_sha256"],
            "claims":sorted(output,key=lambda c:c["claim_id"]),"publication_state":"not_reviewed"}
    return {**result,"dossier_sha256":digest(result)}

def load(path,limit):
    require(path.stat().st_size<=limit,"input size")
    return json.loads(path.read_text(encoding="utf-8"))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--ledger",type=Path,required=True)
    p.add_argument("--draft",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    try:
        require(a.output.resolve() not in {a.ledger.resolve(),a.draft.resolve()},"output overlaps input")
        result=build(load(a.ledger,MAX_LEDGER),load(a.draft,MAX_DRAFT))
        a.output.parent.mkdir(parents=True,exist_ok=True)
        tmp=a.output.with_suffix(a.output.suffix+".tmp")
        tmp.write_text(json.dumps(result,ensure_ascii=False,sort_keys=True,indent=2)+"\n",encoding="utf-8")
        os.replace(tmp,a.output)
        print(json.dumps({"claims":len(result["claims"]),"dossier_sha256":result["dossier_sha256"],"publication_state":result["publication_state"]}))
        return 0
    except (ValueError,TypeError,KeyError,OSError,AttributeError) as e:
        print("ANALYTICA: "+str(e),file=sys.stderr)
        return 1

if __name__=="__main__":
    sys.exit(main())
