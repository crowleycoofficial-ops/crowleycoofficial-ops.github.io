"""Compare deployed public bytes to the exact build; never infer cache consistency."""
import hashlib
import json
import sys
import time
import urllib.request
from pathlib import Path
from urllib.parse import urljoin

def verify(root, base, attempts=6, opener=urllib.request.urlopen, pause=time.sleep):
    base = base.rstrip("/") + "/"
    release = json.loads((root / "site-release.json").read_text(encoding="utf-8"))
    if release["schema"] != "lf.site.release.v1":
        raise ValueError("Invalid release schema")
    revision = release["commit"]
    def fetch(path):
        req = urllib.request.Request(
            urljoin(base, path) + "?release=" + revision,
            headers={"Cache-Control": "no-cache", "Accept-Encoding": "identity",
                     "User-Agent": "Lux-Ferox-release-verification"},
        )
        return opener(req, timeout=25)
    for attempt in range(attempts):
        try:
            with fetch("site-release.json") as stream:
                if json.load(stream) != release:
                    raise ValueError("Public release mismatch")
            for path, digest in release["files"].items():
                route = path.removesuffix("index.html") if path.endswith("index.html") else path
                with fetch(route) as stream:
                    actual = hashlib.file_digest(stream, "sha256").hexdigest()
                if actual != digest:
                    raise ValueError("Public byte mismatch: " + path)
            print("PUBLIC_RELEASE_PASS", revision, len(release["files"]))
            return release
        except Exception as e:
            print("Public release not yet verified:", type(e).__name__, str(e))
            if attempt == attempts - 1:
                raise
            pause(10)
    raise ValueError("No verification attempt")

if __name__ == "__main__":
    verify(Path(sys.argv[1]), sys.argv[2])
