"""PROBATIO: extend the existing release proof only after final asset assembly."""
import hashlib
import json
import sys
from pathlib import Path

EXTRA = (
    "fr/technology/index.html", "en/technology/index.html",
    "fr/privacy/index.html", "en/privacy/index.html",
    "expansio/memory/cards.json", "expansio/memory/manifest.json",
    "expansio/graph/graph.json", "expansio/graph/manifest.json",
    "memoria/engine.js", "semantica/engine.js",
    "master/oculus-master.glb", "master/oculus-master.glb.gz",
    "master/oculus-master.js", "master/oculus-preview.jpg",
    "vox/manifest.json",
)

def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()

def finalize(root):
    path = root / "site-release.json"
    release = json.loads(path.read_text(encoding="utf-8"))
    if release.get("schema") != "lf.site.release.v1" or not release.get("files"):
        raise ValueError("Invalid base release")
    for name, expected in release["files"].items():
        if digest(root / name) != expected:
            raise ValueError("Base release changed: " + name)
    for name in EXTRA:
        release["files"][name] = digest(root / name)
    path.write_text(json.dumps(release, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("PROBATIO_MANIFEST_PASS", release["commit"], len(release["files"]))
    return release

if __name__ == "__main__":
    finalize(Path(sys.argv[1]))
