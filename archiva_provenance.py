"""Document-level editorial admission for public administrative archives.

No network, acquisition, legal determination or authentication. A declaration
of public release does not itself permit copying or text extraction.
"""
import json,re
from datetime import date
from urllib.parse import urlsplit
from archive_policy import official_url,admission
from archiva_publica import validate as validate_sources, COMMUNICATION_ONLY, ODNI_2023_PDF, ODNI_2023_SHA, ODNI_2024_PDF, ODNI_2024_SHA

SCHEMA="lf.archiva-publica.provenance.v1"
MAX_BYTES=25*1024*1024
RELEASES={"public-foia-release","public-declassified-release","official-publication"}
DECISIONS={"reference-only","approved","revoked"}
BASES={"public-domain-confirmed","open-license-confirmed","explicit-permission"}
REVIEWS={"cleared","pending","restricted"}

def require(ok,message):
    if not ok:raise ValueError(message)
def text(x):
    return isinstance(x,str) and 0<len(x.strip())<=2000
def day(x):
    require(isinstance(x,str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}",x),"Invalid date")
    return date.fromisoformat(x)
def link(value,host):
    return official_url(value) and urlsplit(value).hostname==host and not urlsplit(value).query
def validate(data,sources):
    require(isinstance(data,dict) and set(data)=={"schema","records"} and data["schema"]==SCHEMA,"Invalid provenance registry")
    require(isinstance(data["records"],list) and len(data["records"])<=500,"Record limit")
    src={x["id"]:x for x in validate_sources(sources)["sources"]}
    ids=set();hashes=set();editions=set()
    for x in data["records"]:
        require(isinstance(x,dict) and set(x)=={"id","source_id","accession","edition","title","document_url","release","release_evidence","release_date","decision","rights","privacy","annexes","scope","sha256","bytes","review_date"},"Unexpected record fields")
        key=x["id"]
        require(isinstance(key,str) and re.fullmatch(r"[a-z0-9-]{1,60}",key) and key not in ids,"Duplicate or invalid ID")
        ids.add(key)
        require(x["source_id"] in src and all(text(x[k]) for k in ("accession","edition","title")),"Missing source or edition")
        require(x["source_id"] not in COMMUNICATION_ONLY,"Communication-only source is not a document intake source")
        if x["source_id"]=="odni-annual-announcement-2023":
            require(x["id"]=="odni-fy2023" and x["document_url"]==ODNI_2023_PDF
                    and x["sha256"]==ODNI_2023_SHA and x["bytes"]==7163334,"ODNI edition mismatch")
        if x["source_id"]=="odni-annual-announcement-2024":
            require(x["id"]=="odni-fy2024" and x["document_url"]==ODNI_2024_PDF
                    and x["sha256"]==ODNI_2024_SHA and x["bytes"]==897041,"ODNI FY2024 edition mismatch")
        host=urlsplit(src[x["source_id"]]["url"]).hostname
        require(link(x["document_url"],host) and link(x["release_evidence"],host),"Require exact registered official host")
        require(x["release"] in RELEASES and x["decision"] in DECISIONS,"Invalid release or decision")
        require(x["scope"]=="historical-administrative","Outside archival scope")
        require(x["privacy"] in REVIEWS and x["annexes"] in REVIEWS,"Invalid review status")
        reviewed=day(x["review_date"])
        if x["release_date"] is not None:require(day(x["release_date"])<=reviewed,"Release after review")
        edition=(x["source_id"],x["accession"],x["edition"])
        require(edition not in editions,"Duplicate edition");editions.add(edition)
        rights=x["rights"]
        require(isinstance(rights,dict) and set(rights)=={"basis","evidence_url","note"},"Invalid rights record")
        require(rights["basis"] in BASES|{"unknown","restricted"} and text(rights["note"]),"Invalid rights basis")
        if rights["evidence_url"] is not None:require(link(rights["evidence_url"],host),"Require official rights evidence")
        if x["sha256"] is not None:
            require(isinstance(x["sha256"],str) and re.fullmatch(r"[a-f0-9]{64}",x["sha256"]) and x["sha256"] not in hashes,"Invalid or duplicate digest")
            hashes.add(x["sha256"])
            require(type(x["bytes"]) is int and 0<x["bytes"]<=MAX_BYTES,"Invalid byte count")
        else:require(x["bytes"] is None,"Unknown digest requires unknown byte count")
        if x["decision"]=="approved":
            # A directly verified official publication may have an unknown original posting date.
            # Keep the date null; the editorial review date records observation, not publication.
            require(x["sha256"] is not None and (x["release_date"] is not None or (x["release"]=="official-publication" and x["release_evidence"]==x["document_url"])),"Exact released edition required")
            require(rights["basis"] in BASES and rights["evidence_url"] is not None,"Rights evidence required")
            require(x["privacy"]=="cleared" and x["annexes"]=="cleared","Privacy and annex review required")
    return {x["id"]:x for x in data["records"]}

def load(root):
    path=root/"data"/"archiva-publica-provenance.json"
    if not path.exists():return {}
    sources=json.loads((root/"data"/"archiva-publica-sources.json").read_text(encoding="utf-8"))
    return validate(json.loads(path.read_text(encoding="utf-8")),sources)

def official_admission(meta,digest,size,registry):
    if admission(meta,digest)!="full-text":return False
    record=registry.get(meta.get("archive_record_id",""))
    return bool(record and record["decision"]=="approved"
                and record["sha256"]==digest and record["bytes"]==size
                and record["document_url"]==meta.get("provenance")
                and record["release"]==meta.get("official_release")
                and record["edition"]==meta.get("edition"))

def publish(root,out):
    records=load(root)
    # Counts only. Pending/revoked dossier identifiers and notes stay out of Pages.
    report=dict(schema="lf.archiva-publica.provenance-summary.v1",
                counts={k:sum(x["decision"]==k for x in records.values()) for k in sorted(DECISIONS)},
                scope="Editorial declarations, not authenticated documents or verified legal rights.")
    (out/"archiva-publica-provenance.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("PROVENIENTIA:",len(records),"declared records;",report["counts"]["approved"],"approved editions")
    return report
