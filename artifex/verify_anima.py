"""Verify published model matches the Blender export and bounded glTF contract."""
from pathlib import Path
import hashlib,json,struct,sys
p=Path(sys.argv[1])
raw=(p/"oculus-corpus.glb").read_bytes()
assert 100_000<len(raw)<15_000_000
magic,version,length=struct.unpack_from("<4sII",raw,0)
assert magic==b"glTF" and version==2 and length==len(raw)
n,kind=struct.unpack_from("<I4s",raw,12)
assert kind==b"JSON"
doc=json.loads(raw[20:20+n])
manifest=json.loads((p/"manifest.json").read_text())
record=next(r for r in manifest["records"] if r["file"]=="oculus-corpus.glb")
assert record["bytes"]==len(raw) and record["sha256"]==hashlib.sha256(raw).hexdigest()
nodes={r["name"]:r for r in doc["nodes"] if "name" in r}
assert {"OPTICAL_PIVOT","BIONIC_ASSEMBLY","Organic globe","Upper lid","Lower lid","PUPIL_APERTURE"}<=nodes.keys()
for name in ("Upper lid","Lower lid"):
    mesh=doc["meshes"][nodes[name]["mesh"]]
    assert mesh.get("weights",[0])==[0]
    assert any(q.get("targets") for q in mesh["primitives"])
assert any(q.get("targets") for q in doc["meshes"][nodes["PUPIL_APERTURE"]["mesh"]]["primitives"])
assert len(doc["images"])>=2 and all("bufferView" in im for im in doc["images"])
assert all("uri" not in buf for buf in doc["buffers"])
assert (p/"oculus-anima.js").stat().st_size<2_000_000
assert (p/"THREE-LICENSE.txt").is_file()
print("PASS: GLB, default-open lid morphs, embedded textures, model hash and local renderer.")
