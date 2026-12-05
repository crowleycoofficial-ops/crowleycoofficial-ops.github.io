"""Verify complete, exact, bounded prerecorded voice bank before publication."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
p=Path(sys.argv[1])
bank=json.loads(subprocess.check_output(["node","-e","console.log(JSON.stringify(require('./oculus-guide.js').voiceBank()))"],text=True))
expected={f"{lang}-{kind}-{i+1:02d}.mp3":(lang,kind,i,line) for lang,kinds in bank.items() for kind,pool in kinds.items() for i,line in enumerate(pool)}
doc=json.loads((p/"manifest.json").read_text(encoding="utf-8"))
assert doc["voice"]=="ABYSS SIREN"
assert len(doc["records"])==len(expected)
seen=set()
for r in doc["records"]:
    name=r["file"]
    assert name in expected and name not in seen
    assert (r["lang"],r["kind"],r["index"],r["text"])==expected[name]
    seen.add(name)
    file=p/name
    assert file.is_file() and not file.is_symlink() and 1000<file.stat().st_size<2_000_000
    assert .4<r["seconds"]<90
    assert hashlib.sha256(file.read_bytes()).hexdigest()==r["sha256"]
assert seen==set(expected)
assert {f.name for f in p.iterdir()}==seen|{"manifest.json","README.txt"}
assert "CC BY 4.0" in (p/"README.txt").read_text()
print(f"PASS: {len(seen)} exact prerecorded SIREN assets with SHA-256.")
