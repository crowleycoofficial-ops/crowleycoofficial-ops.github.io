"""PERSISTENTIA: bounded versioned snapshots of the civil scientific benchmark chain.
Offline build, integrity verification and restoration. No ingestion or publication.
"""
import argparse,json,platform,re,sys
from pathlib import Path
from observatorium_epistemologia import reports_for,construct,replay
from observatorium_dialectica import evaluate as dialectica
from observatorium_inventio import evaluate as inventio
from observatorium_experimentatio import evaluate as experimentatio
from observatorium_verificatio import digest,require
from observatorium_perennitas import json_bytes,write_new_tree,raw_sha

SCHEMA="observatorium.persistentia.v1"
MAX_FILE=8_000_000
MAX_TOTAL=24_000_000
MAX_SNAPSHOTS=64
PATHS=("inputs/pontius.json","inputs/norris.json","evidence/empirica.json",
       "evidence/falsificatio.json","evidence/incertitudo.json","journal.json","index.json",
       "reports/dialectica.json","reports/inventio.json","reports/experimentatio.json")
def sha(s):return isinstance(s,str) and re.fullmatch(r"[a-f0-9]{40}",s) is not None
def build(p,n,source_commit):
    require(sha(source_commit),"source commit identifier")
    r=reports_for(p,n);j=construct(r);idx=replay(j,r)
    d=dialectica(j,r);i=inventio(j,r);e=experimentatio(j,r)
    require(all(v["status"]=="pass" for v in (d,i,e)),"upstream failure")
    objects={"inputs/pontius.json":p,"inputs/norris.json":n,
             **{"evidence/"+k+".json":v for k,v in r.items()},
             "journal.json":j,"index.json":idx,
             "reports/dialectica.json":d,"reports/inventio.json":i,"reports/experimentatio.json":e}
    require(set(objects)==set(PATHS),"archive contents")
    files={k:json_bytes(v) for k,v in objects.items()}
    manifest={"schema":SCHEMA,"source_commit":source_commit,"runtime":platform.python_version(),
              "files":{k:{"bytes":len(v),"sha256":raw_sha(v)} for k,v in sorted(files.items())},
              "publication_state":"not_reviewed","scope":"fixed_civil_scientific_benchmarks",
              "journal_tip":j["tip_sha256"],"index_sha256":idx["index_sha256"]}
    files["manifest.json"]=json_bytes({**manifest,"manifest_sha256":digest(manifest)})
    verify(files)
    return files
def verify(files):
    require(set(files)==set(PATHS)|{"manifest.json"},"exact archive paths")
    require(all(isinstance(v,bytes) and 0<len(v)<=MAX_FILE for v in files.values()) and sum(map(len,files.values()))<=MAX_TOTAL,"archive size")
    m=json.loads(files["manifest.json"])
    require(set(m)=={"schema","source_commit","runtime","files","publication_state","scope","journal_tip","index_sha256","manifest_sha256"},"manifest fields")
    require(m["schema"]==SCHEMA and sha(m["source_commit"]) and m["publication_state"]=="not_reviewed" and m["scope"]=="fixed_civil_scientific_benchmarks","manifest contract")
    require(m["manifest_sha256"]==digest({k:v for k,v in m.items() if k!="manifest_sha256"}),"manifest digest")
    require(m["files"]=={k:{"bytes":len(files[k]),"sha256":raw_sha(files[k])} for k in sorted(PATHS)},"file digest mismatch")
    r={k:json.loads(files["evidence/"+k+".json"]) for k in ("empirica","falsificatio","incertitudo")}
    j=json.loads(files["journal.json"]);idx=replay(j,r)
    require(idx==json.loads(files["index.json"]) and idx["index_sha256"]==m["index_sha256"] and j["tip_sha256"]==m["journal_tip"],"journal/index mismatch")
    d,i,e=[json.loads(files["reports/"+k+".json"]) for k in ("dialectica","inventio","experimentatio")]
    for k,v in zip(("dialectica","inventio","experimentatio"),(d,i,e)):
        require(v["schema"]=="observatorium."+k+".v1" and v["report_sha256"]==digest({a:b for a,b in v.items() if a!="report_sha256"}) and v["status"]=="pass" and v["publication_state"]=="not_reviewed" and v["journal_tip"]==j["tip_sha256"],"derived report mismatch")
    require(i["dialectica_sha256"]==d["report_sha256"] and e["inventio_sha256"]==i["report_sha256"],"derived report linkage")
    p,n=[json.loads(files["inputs/"+k+".json"]) for k in ("pontius","norris")]
    require(r["empirica"]["dataset_sha256"]==digest(p) and r["incertitudo"]["dataset_sha256"]=={"Pontius":digest(p),"Norris":digest(n)},"dataset linkage")
    return m
def load_tree(root):
    require(root.is_dir() and not root.is_symlink(),"snapshot directory")
    actual=set()
    for p in root.rglob("*"):
        require(not p.is_symlink(),"symlink forbidden")
        if p.is_file():actual.add(p.relative_to(root).as_posix())
        else:require(p.is_dir(),"unexpected file type")
    require(actual==set(PATHS)|{"manifest.json"},"snapshot inventory")
    require(sum((root/k).stat().st_size for k in actual)<=MAX_TOTAL,"total size")
    files={}
    for k in sorted(actual):
        p=root/k;require(0<p.stat().st_size<=MAX_FILE,"file size")
        files[k]=p.read_bytes()
    return files
def restore(files,destination):
    m=verify(files);write_new_tree(destination,files)
    require(load_tree(destination)==files,"restore byte mismatch")
    return m
def verify_archive(root):
    require(root.is_dir() and not root.is_symlink(),"archive root")
    children=sorted(root.iterdir());require(1<=len(children)<=MAX_SNAPSHOTS,"archive capacity")
    records=[]
    for p in children:
        require(sha(p.name),"archive directory identifier")
        files=load_tree(p);m=verify(files)
        require(m["source_commit"]==p.name,"source commit path mismatch")
        records.append({"source_commit":p.name,"manifest_sha256":m["manifest_sha256"]})
    return records
def main():
    p=argparse.ArgumentParser(description=__doc__);s=p.add_subparsers(dest="cmd",required=True)
    b=s.add_parser("build")
    for k in ("pontius","norris","output"):b.add_argument("--"+k,type=Path,required=True)
    b.add_argument("--source-commit",required=True)
    b=s.add_parser("verify");b.add_argument("snapshot",type=Path);b.add_argument("--recompute",action="store_true")
    b=s.add_parser("restore");b.add_argument("snapshot",type=Path);b.add_argument("--output",type=Path,required=True)
    b=s.add_parser("verify-archive");b.add_argument("archive",type=Path)
    a=p.parse_args()
    try:
        if a.cmd=="verify-archive":
            records=verify_archive(a.archive);print(json.dumps({"snapshots":len(records),"records":records}));return 0
        if a.cmd=="build":
            require(all(q.is_file() and q.stat().st_size<=100000 for q in (a.pontius,a.norris)),"input limit")
            files=build(json.loads(a.pontius.read_text()),json.loads(a.norris.read_text()),a.source_commit)
            m=restore(files,a.output)
        else:
            files=load_tree(a.snapshot);m=verify(files)
            if a.cmd=="restore":restore(files,a.output)
            if a.cmd=="verify" and a.recompute:
                require(m["runtime"]==platform.python_version(),"runtime differs: exact recomputation unavailable")
                fresh=build(json.loads(files["inputs/pontius.json"]),json.loads(files["inputs/norris.json"]),m["source_commit"])
                require(fresh==files,"exact recomputation mismatch")
        print(json.dumps({"state":"verified","files":len(files),"bytes":sum(map(len,files.values())),
                          "source_commit":m["source_commit"],"manifest_sha256":m["manifest_sha256"],
                          "journal_tip":m["journal_tip"],"index_sha256":m["index_sha256"],
                          "publication_state":m["publication_state"]}))
        return 0
    except (ValueError,TypeError,KeyError,OSError,AttributeError,ArithmeticError) as e:
        print("PERSISTENTIA: "+str(e),file=sys.stderr);return 1
if __name__=="__main__":sys.exit(main())
