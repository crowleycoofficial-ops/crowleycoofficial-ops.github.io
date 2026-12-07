"""Measure separate repositories of bytes without promoting candidates."""
import hashlib
import json
from pathlib import Path
from statistics import median

def measure(root):
    files=[]
    for folder,status in (("library-input","pre-existing"),("acquired-candidates","acquired-candidate")):
        for path in sorted((root/folder).rglob("*.pdf")):
            if not path.is_file() or path.is_symlink():continue
            with path.open("rb") as stream:digest=hashlib.file_digest(stream,"sha256").hexdigest()
            files.append(dict(path=path.relative_to(root).as_posix(),bytes=path.stat().st_size,sha256=digest,status=status))
    sizes=[f["bytes"] for f in files]
    return dict(files=files,library_input_bytes=sum(f["bytes"] for f in files if f["status"]=="pre-existing"),
                candidates_bytes=sum(f["bytes"] for f in files if f["status"]=="acquired-candidate"),
                projection_150_median_bytes=150*median(sizes) if sizes else None,
                projection_150_nasa_bytes=next((150*f["bytes"] for f in files if f["path"].endswith("nasa-uap-study-2023.pdf")),None))
if __name__=="__main__":
    data=measure(Path("."))
    print(json.dumps(data,indent=2))
    Path("acquired-candidates").mkdir(exist_ok=True)
    Path("acquired-candidates/storage.json").write_text(json.dumps(data,indent=2)+"\n")
