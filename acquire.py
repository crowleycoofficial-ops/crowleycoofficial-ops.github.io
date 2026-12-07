"""Download exact institutional PDF candidates; never grant publication rights."""
import argparse
import concurrent.futures
import hashlib
import json
import pathlib
import re
import subprocess
import tempfile
from datetime import datetime, timezone
from urllib.parse import urlsplit

MAX_BYTES = 50 * 1024**2
HOSTS = {"www.aaro.mil", "www.dni.gov", "www.nasa.gov", "ntrs.nasa.gov", "www.archives.gov"}
ID = re.compile(r"[a-z0-9][a-z0-9-]{0,59}")

def validate(entry):
    if not isinstance(entry, dict) or not ID.fullmatch(entry.get("id", "")):
        raise ValueError("Invalid id")
    url = entry["url"]
    u = urlsplit(url)
    if (u.scheme != "https" or u.hostname not in HOSTS or u.port not in (None, 443)
            or u.username is not None or u.password is not None or u.fragment
            or not u.path.lower().endswith(".pdf") or "\\" in url
            or any(c.isspace() or ord(c) < 32 for c in url)):
        raise ValueError("Invalid institutional PDF URL")
    if not isinstance(entry.get("title"), str) or not entry["title"].strip():
        raise ValueError("Title required")

def verify(path):
    if path.is_symlink() or not 0 < path.stat().st_size <= MAX_BYTES:
        raise ValueError("Invalid size or symlink")
    with path.open("rb") as f:
        if f.read(5) != b"%PDF-":
            raise ValueError("Not a PDF")
        f.seek(max(0, path.stat().st_size-2048))
        if b"%%EOF" not in f.read():
            raise ValueError("Missing PDF EOF")
    info = subprocess.check_output(["pdfinfo", str(path)], text=True, timeout=30)
    pages = re.search(r"^Pages:\s+([1-9]\d*)\s*$", info, re.M)
    if not pages or not re.search(r"^Encrypted:\s+no\s*$", info, re.M):
        raise ValueError("Invalid or encrypted PDF")
    if subprocess.check_output(["pdfdetach", "-list", str(path)], text=True, timeout=30).strip() != "0 embedded files":
        raise ValueError("Embedded files require review")
    with path.open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    return {"sha256":digest,"bytes":path.stat().st_size,"pages":int(pages[1])}

def acquire(entry, out):
    result = {"id":entry.get("id"),"title":entry.get("title"),"url":entry.get("url")}
    try:
        validate(entry)
        target = out / (entry["id"]+".pdf")
        sidecar = target.with_suffix(".pdf.json")
        if target.exists() and sidecar.is_file():
            old = json.loads(sidecar.read_text())
            if old.get("url")==entry["url"] and all(old.get(k)==v for k,v in verify(target).items()):
                return {**old,"status":"already-acquired"}
            raise ValueError("Existing bytes disagree with manifest")
        if target.exists() or sidecar.exists():
            raise ValueError("Incomplete existing pair")
        with tempfile.TemporaryDirectory(dir=out) as tmp:
            pdf = pathlib.Path(tmp)/"candidate.pdf"
            # No redirects to unreviewed hosts; record redirect as an exception.
            response = subprocess.run(["curl","--fail","--silent","--show-error","--proto","=https",
                "--connect-timeout","15","--max-time","120","--retry","1",
                "--max-filesize",str(MAX_BYTES),"--output",str(pdf),"--write-out","%{http_code}","--",entry["url"]],
                capture_output=True,text=True,timeout=160)
            if response.stdout.strip() != "200" or response.returncode:
                raise ValueError(f"HTTP {response.stdout.strip() or 'unknown'}; curl exit {response.returncode}")
            result.update(verify(pdf),status="acquired",publication_status="review-required",
                rights_basis="not-assessed", rights_status="unreviewed",
                acquired_at=datetime.now(timezone.utc).isoformat())
            (pathlib.Path(tmp)/"metadata.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
            pdf.replace(target)
            (pathlib.Path(tmp)/"metadata.json").replace(sidecar)
        return result
    except Exception as exc:
        return {**result,"status":"failed","error":str(exc)[:500]}

def run(queue, out):
    entries = json.loads(queue.read_text(encoding="utf-8"))["documents"]
    if not isinstance(entries,list) or len(entries)>150:
        raise ValueError("Invalid queue")
    ids = [e.get("id") for e in entries]
    if len(set(ids))!=len(ids):
        raise ValueError("Duplicate queue IDs")
    out.mkdir(parents=True,exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(lambda e:acquire(e,out), entries))
    counts = {s:sum(r["status"]==s for r in results) for s in ("acquired","already-acquired","failed")}
    report = {"counts":counts,"documents":results,"published":0}
    (out/"report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps(counts))
    # An already verified file is a success on retry. Only required pending
    # entries can fail a no-progress run; an entirely failed batch is always red.
    required_pending = any(r["status"]=="failed" and not e.get("allow_failure",False)
                           for e,r in zip(entries,results))
    report["required_pending"] = required_pending
    (out/"report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n")
    return int(bool(entries) and not counts["acquired"] and (required_pending or not counts["already-acquired"]))

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("queue",type=pathlib.Path)
    parser.add_argument("--out",type=pathlib.Path,default=pathlib.Path("acquired-candidates"))
    args=parser.parse_args()
    raise SystemExit(run(args.queue,args.out))
