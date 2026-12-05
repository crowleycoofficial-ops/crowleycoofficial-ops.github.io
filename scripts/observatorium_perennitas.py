"""PERENNITAS: local replay/backup/restore of scholarly editorial bundles.
No network, publication, scheduling or external system access.
"""
import argparse, hashlib, json, os, shutil, sys, tempfile
from pathlib import Path
from observatorium_verificatio import replay, require, digest, MAX_BATCHES, MAX_FILE
from observatorium_analytica import build, MAX_DRAFT
from observatorium_editoria import render, checked
from observatorium_convergentia import export, validate

MAX_BACKUP=96_000_000
def raw_sha(data): return hashlib.sha256(data).hexdigest()
def json_bytes(obj): return (json.dumps(obj,ensure_ascii=False,sort_keys=True,indent=2,allow_nan=False)+"\n").encode("utf-8")
def pipeline(batches,draft,article,review):
    ledger=replay(batches)
    dossier=build(ledger,draft)
    bundle={"ledger":ledger,"draft":draft,"dossier":dossier,"article":article,"review":review}
    checked(bundle)
    exchange=export(ledger,draft,dossier);validate(exchange)
    files=render([bundle])
    return {"ledger.json":json_bytes(ledger),"dossier.json":json_bytes(dossier),"exchange.json":json_bytes(exchange),
            **{"staged/"+p:v.encode("utf-8") for p,v in files.items()}}
def pack(batches,draft,article,review):
    output=pipeline(batches,draft,article,review)
    payload={"batches":batches,"draft":draft,"article":article,"review":review}
    manifest={"schema":"observatorium.perennitas.backup.v1","payload_sha256":digest(payload),
              "outputs":{p:{"bytes":len(v),"sha256":raw_sha(v)} for p,v in sorted(output.items())},
              "state":"local_review_only"}
    return {"manifest":manifest,"payload":payload,"manifest_sha256":digest(manifest)}
def restore(backup):
    require(set(backup)=={"manifest","payload","manifest_sha256"},"backup fields")
    m=backup["manifest"];p=backup["payload"]
    require(set(m)=={"schema","payload_sha256","outputs","state"} and m["schema"]=="observatorium.perennitas.backup.v1" and m["state"]=="local_review_only","backup contract")
    require(digest(m)==backup["manifest_sha256"],"manifest digest mismatch")
    require(set(p)=={"batches","draft","article","review"} and digest(p)==m["payload_sha256"],"payload digest mismatch")
    require(isinstance(p["batches"],list) and 1<=len(p["batches"])<=MAX_BATCHES,"batch count")
    require(all(len(json_bytes(b))<=MAX_FILE for b in p["batches"]),"batch size")
    require(len(json_bytes(p["draft"]))<=MAX_DRAFT,"draft size")
    result=pipeline(p["batches"],p["draft"],p["article"],p["review"])
    require({k:{"bytes":len(v),"sha256":raw_sha(v)} for k,v in sorted(result.items())}==m["outputs"],"restored output mismatch")
    return result
def load(path,limit):
    require(path.is_file() and path.stat().st_size<=limit,"input size or type")
    return json.loads(path.read_text(encoding="utf-8"))
def write_new_file(path,data):
    require(not path.exists() and not path.is_symlink(),"output must be new")
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as f:f.write(data)
def write_new_tree(path,files):
    require(not path.exists() and not path.is_symlink(),"output must be new")
    path.parent.mkdir(parents=True,exist_ok=True)
    temp=Path(tempfile.mkdtemp(prefix=".perennitas-",dir=path.parent))
    try:
        # Names are derived by the renderer, never from backup manifest paths.
        for name,value in files.items():
            f=temp/name;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(value)
        require(not path.exists() and not path.is_symlink(),"output appeared")
        temp.rename(path)
    finally:
        if temp.exists():shutil.rmtree(temp)
def main():
    p=argparse.ArgumentParser(description=__doc__);s=p.add_subparsers(dest="cmd",required=True)
    a=s.add_parser("backup");a.add_argument("--batch",type=Path,action="append",required=True)
    for name in ("draft","article","review","output"):a.add_argument("--"+name,type=Path,required=True)
    a=s.add_parser("verify");a.add_argument("backup",type=Path)
    a=s.add_parser("restore");a.add_argument("backup",type=Path);a.add_argument("--output",type=Path,required=True)
    args=p.parse_args()
    try:
        if args.cmd=="backup":
            require(len(args.batch)<=MAX_BATCHES,"batch count")
            backup=pack([load(f,MAX_FILE) for f in args.batch],load(args.draft,MAX_DRAFT),load(args.article,MAX_DRAFT),load(args.review,MAX_DRAFT))
            data=json_bytes(backup);require(len(data)<=MAX_BACKUP,"backup size")
            write_new_file(args.output,data)
            print(json.dumps({"state":"local_review_only","manifest_sha256":backup["manifest_sha256"]}))
        else:
            result=restore(load(args.backup,MAX_BACKUP))
            if args.cmd=="restore":write_new_tree(args.output,result)
            print(json.dumps({"state":"replay_matched","files":len(result),"publication_state":"not_published"}))
        return 0
    except (ValueError,TypeError,KeyError,OSError,AttributeError) as e:
        print("PERENNITAS: "+str(e),file=sys.stderr);return 1
if __name__=="__main__":sys.exit(main())
