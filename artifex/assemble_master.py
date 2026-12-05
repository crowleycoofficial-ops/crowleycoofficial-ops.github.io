"""Assemble the supplied OCULUS animation without modifying any bytes."""
import hashlib,struct,json,sys
from pathlib import Path
root=Path(sys.argv[1]);out=Path(sys.argv[2])
expected=[
(23068672,"91a9e0e05ba3fde8e412cd5b615c16c982f5dc36a091c6d2ebddec8420846560"),
(23068672,"25cee7b719ffada198ea4ce2f3961efd69f557df4a830f95c7b019f158423cca"),
(23068672,"2fff599d35febd1ab6dcc88f527a4b3e996ba3d9d8b736ce7ddfed76fe283419"),
(15779032,"4243960a956a322e8a186493b37bed96cf1b53dc46a994730be4ef9afc8f604d")]
out.mkdir(parents=True,exist_ok=True)
data=[]
for i,(size,digest) in enumerate(expected,1):
    b=(root/f"oculus-master.part{i:02d}").read_bytes()
    assert len(b)==size and hashlib.sha256(b).hexdigest()==digest,f"part {i}"
    data.append(b)
raw=b"".join(data)
assert len(raw)==84985048
assert hashlib.sha256(raw).hexdigest()=="89d3a28bb9c06821005eb084ff6df34a06dcb905a35f9c08684db19c5a77e068"
magic,version,length=struct.unpack_from("<4sII",raw)
assert magic==b"glTF" and version==2 and length==len(raw)
n,k=struct.unpack_from("<I4s",raw,12);assert k==b"JSON"
doc=json.loads(raw[20:20+n])
assert not any("uri" in b for b in doc["buffers"])
assert all("bufferView" in i for i in doc["images"])
mesh=doc["meshes"][0];p=mesh["primitives"][0]
assert mesh["extras"]["targetNames"]==["Pupille","Micro_regard_X","Micro_regard_Y"]
assert len(p["targets"])==3
assert doc["accessors"][p["attributes"]["POSITION"]]["count"]==1423618
assert doc["accessors"][p["indices"]]["count"]==1990932*3
(out/"oculus-master.glb").write_bytes(raw)
print("MASTER_PASS",len(raw),"1423618 vertices, 1990932 triangles, 3 morph targets")
