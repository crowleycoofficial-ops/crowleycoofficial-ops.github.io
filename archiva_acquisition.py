"""Offline reconciliation of approved public administrative PDF editions.

No network requests, document extraction, automatic rights grants, or private
storage access. Only aggregate acquisition states are published.
"""
import json
from collections import Counter
from pathlib import Path
from archiva_provenance import load,official_admission,MAX_BYTES
from technical_library import metadata,sha

STATES=("reference-only","revoked","approved-missing","approved-mismatch","preserved-exact")
def inspect(root):
    records=load(root)
    source=root/"library-input"
    candidates={}
    malformed=0
    for path in sorted(source.rglob("*")):
        if path.suffix.lower()!=".pdf" or not path.is_file():continue
        try:
            if path.is_symlink() or not path.resolve().is_relative_to(source.resolve()):
                raise ValueError("Unsafe PDF path")
            meta=metadata(path,source)
        except (ValueError,OSError):
            malformed+=1;continue
        if meta["rights_class"]!="official-public-record":continue
        key=meta.get("archive_record_id","")
        candidates.setdefault(key,[]).append((path,meta))
    counts=Counter({k:0 for k in STATES});total_bytes=0;states={}
    for key,record in sorted(records.items()):
        if record["decision"]!="approved":
            counts[record["decision"]]+=1;states[key]=record["decision"]
            continue
        files=candidates.get(key,[])
        if not files:counts["approved-missing"]+=1;states[key]="approved-missing";continue
        valid=[]
        for path,meta in files:
            size=path.stat().st_size
            if size!=record["bytes"] or size>MAX_BYTES:continue
            with path.open("rb") as f:
                if not f.read(1024).startswith(b"%PDF-"):continue
            if official_admission(meta,sha(path),size,records):valid.append(path)
        # Multiple files for one record are ambiguous, even if byte-identical.
        if len(files)!=1 or len(valid)!=1:counts["approved-mismatch"]+=1;states[key]="approved-mismatch";continue
        counts["preserved-exact"]+=1;states[key]="preserved-exact";total_bytes+=record["bytes"]
    unmatched=malformed+sum(len(v) for k,v in candidates.items() if k not in records or records[k]["decision"]!="approved")
    return dict(schema="lf.archiva-publica.acquisition.v1",records=len(records),
                counts=dict(counts),preserved_bytes=total_bytes,unadmitted_local_files=unmatched,
                scope="Only approved, exact local editions count as preserved. Reference-only records are not acquisitions. No authenticity or legal determination."),states

def audit(root):
    return inspect(root)[0]

def publish(root,out):
    report=audit(root)
    (out/"archiva-publica-acquisition.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("ACQUISITIO:",report["counts"]["preserved-exact"],"exact originals;",report["counts"]["reference-only"],"reference-only")
    return report
