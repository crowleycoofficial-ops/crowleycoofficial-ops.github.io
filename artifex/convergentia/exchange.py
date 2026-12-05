"""CONVERGENTIA I — deterministic, read-only exchange of public aggregate metadata.
No network access, no publication body, no promotion of metadata to knowledge.
"""
import hashlib,json,re
from datetime import datetime
from pathlib import Path
import sys

UPSTREAM="crowleycoofficial-ops/Lux-Ferox-MINERS"
SOURCE_PATH="observatory/latest.json"
COMMIT="8ac27a70a70f23e0bede10a5849353b856046a8b"
BLOB="45c53eb74b664752c0af328b6a31af28058e8627"
HERE=Path(__file__).resolve().parent
SOURCES=frozenset("crossref openalex zenodo arxiv hal europepmc github internetarchive softwareheritage nasa".split())

def require(ok, message):
    if not ok: raise ValueError(message)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def git_blob(data):
    return hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()

def canonical(data):
    return (json.dumps(data,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()

def parse(raw):
    def pairs(xs):
        result={}
        for k,v in xs:
            require(k not in result,"duplicate JSON key")
            result[k]=v
        return result
    require(len(raw)<=65536,"report exceeds bound")
    return json.loads(raw.decode("utf-8"),object_pairs_hook=pairs,parse_constant=lambda x: (_ for _ in ()).throw(ValueError("nonfinite JSON")))

def count(x):
    return type(x) is int and 0<=x<=10**12

def timestamp(x):
    require(isinstance(x,str),"timestamp")
    try:
        dt=datetime.fromisoformat(x.replace("Z","+00:00"))
        require(dt.tzinfo is not None,"timezone required")
    except (ValueError,TypeError):
        raise ValueError("invalid timestamp")
    return dt

def normalize(raw,commit,blob):
    require(isinstance(commit,str) and re.fullmatch(r"[a-f0-9]{40}",commit),"commit SHA")
    require(isinstance(blob,str) and re.fullmatch(r"[a-f0-9]{40}",blob),"blob SHA")
    require(git_blob(raw)==blob,"upstream Git blob mismatch")
    d=parse(raw)
    require(isinstance(d,dict) and set(d)=={"schema","collected_at","run_id","sources","total"},"upstream report shape")
    require(type(d["schema"]) is int and d["schema"]==1,"unsupported upstream schema")
    timestamp(d["collected_at"])
    require(isinstance(d["run_id"],str) and re.fullmatch(r"[0-9]{1,20}",d["run_id"]),"run ID")
    require(count(d["total"]) and isinstance(d["sources"],list) and len(d["sources"])==len(SOURCES),"source count")
    rows=[];seen=set()
    for s in d["sources"]:
        require(isinstance(s,dict),"source row")
        name=s.get("source")
        require(isinstance(name,str) and name in SOURCES and name not in seen,"unknown or duplicate source")
        seen.add(name)
        total,added,received,http,status=(s.get(k) for k in ("total","added","received","http","status"))
        require(count(total) and count(added) and added<=total,"source counts")
        require(received is None or count(received),"received count")
        require(http is None or (type(http) is int and 100<=http<=599),"HTTP status")
        require(isinstance(status,str) and re.fullmatch(r"[A-Za-z][A-Za-z0-9_. -]{0,63}",status),"status")
        if status=="ok":
            require(http==200 and received is not None and added<=received,"successful response inconsistent")
            require(isinstance(s.get("sha256"),str) and re.fullmatch(r"[a-f0-9]{64}",s["sha256"]),"response digest missing")
        else:
            require(added==0,"failed response added records")
        # No query strings, locators, full texts, abstracts or code are exported.
        rows.append({"source":name,"status":status,"total":total,"added":added,"received":received,"http":http,
                     "response_sha256":s["sha256"] if status=="ok" else None})
    require(seen==SOURCES and sum(r["total"] for r in rows)==d["total"],"aggregate mismatch")
    return {"schema":"oculus.convergentia.v1","record_kind":"aggregate-metadata",
        "epistemic_status":"metadata-only","promotion":"not-evidence-or-training",
        "source":{"repository":UPSTREAM,"path":SOURCE_PATH,"commit":commit,"git_blob_sha1":blob,
                  "raw_sha256":sha(raw),"url":f"https://github.com/{UPSTREAM}/blob/{commit}/{SOURCE_PATH}"},
        "collected_at":d["collected_at"],"run_id":d["run_id"],"total":d["total"],
        "successful_sources":sum(r["status"]=="ok" for r in rows),
        "sources":sorted(rows,key=lambda r:r["source"]),
        "scope":"Source-local counts; not cross-source deduplicated publications or validated results."}

def compare(previous,current):
    """Report a change without treating a count decrease as a deletion or a failure as zero."""
    require(previous["schema"]==current["schema"]=="oculus.convergentia.v1","exchange schema")
    require(previous["record_kind"]==current["record_kind"]=="aggregate-metadata","kind")
    t0,t1=timestamp(previous["collected_at"]),timestamp(current["collected_at"])
    require(t1>=t0,"older snapshot")
    if t1==t0:
        require(canonical(previous)==canonical(current),"conflicting same-time snapshot")
        return {"state":"unchanged","delta":0}
    return {"state":"newer","delta":current["total"]-previous["total"]}

def build(out):
    raw=(HERE/"fixtures"/"miners-47529083764.json").read_bytes()
    item=normalize(raw,COMMIT,BLOB)
    data=canonical(item)
    out.mkdir(parents=True,exist_ok=True)
    (out/"exchange.json").write_bytes(data)
    manifest={"schema":"oculus.convergentia.manifest.v1","sha256":sha(data),"bytes":len(data),
              "upstream_commit":COMMIT,"upstream_git_blob_sha1":BLOB,"upstream_raw_sha256":sha(raw),
              "record_kind":"aggregate-metadata"}
    (out/"manifest.json").write_bytes(canonical(manifest))
    print("CONVERGENTIA_PASS",json.dumps({"total":item["total"],"successful_sources":item["successful_sources"],"sha256":manifest["sha256"]}))
    return item

if __name__=="__main__":
    build(Path(sys.argv[1]))
