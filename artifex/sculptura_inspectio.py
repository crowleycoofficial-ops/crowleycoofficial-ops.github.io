"""SCULPTURA prototype: actual high-to-low normal bake for articulated lids.
Builds a review-only candidate, never the deployed asset. Algorithmic relief
sculpture, not a manually authored model or a reconstruction of Lilith.
"""
import bpy,math,sys,json,hashlib
from pathlib import Path
from mathutils import Vector
import struct
import numpy as np
args=sys.argv[sys.argv.index("--")+1:]
source,out=map(lambda x:Path(x).resolve(),args)
out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(source))
scene=bpy.context.scene
scene.render.engine="CYCLES"
scene.cycles.device="CPU"
scene.cycles.samples=16
scene.render.bake.margin=8
scene.render.bake.use_clear=True
scene.render.bake.use_selected_to_active=True
scene.render.bake.cage_extrusion=.045
scene.render.bake.max_ray_distance=.10
scene.render.bake.normal_space="TANGENT"
records=[]
high_collection=bpy.data.collections.new("SCULPTURA HIGH RESOLUTION")
scene.collection.children.link(high_collection)

def bake_lid(name):
    low=bpy.data.objects[name]
    assert low.data.shape_keys and "Close" in low.data.shape_keys.key_blocks
    low.data.shape_keys.key_blocks["Close"].value=0
    low.data.materials[0]=low.data.materials[0].copy()
    mat=low.data.materials[0]
    dg=bpy.context.evaluated_depsgraph_get()
    highmesh=bpy.data.meshes.new_from_object(low.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg)
    high=bpy.data.objects.new(name+" HIGH",highmesh)
    high_collection.objects.link(high)
    high.matrix_world=low.matrix_world.copy()
    bpy.ops.object.select_all(action="DESELECT")
    high.select_set(True);bpy.context.view_layer.objects.active=high
    sub=high.modifiers.new("Dense relief surface","SUBSURF")
    sub.subdivision_type="SIMPLE";sub.levels=3
    bpy.ops.object.modifier_apply(modifier=sub.name)
    mesh=high.data
    uv=mesh.uv_layers.active
    assert uv is not None
    coords=np.zeros((len(mesh.vertices),2),dtype=np.float64)
    counts=np.zeros(len(mesh.vertices),dtype=np.int32)
    for loop in mesh.loops:
        idx=loop.vertex_index
        coords[idx]+=uv.data[loop.index].uv
        counts[idx]+=1
    assert (counts>0).all()
    coords/=counts[:,None]
    u,v=coords.T
    envelope=np.maximum(0,np.sin(np.pi*np.clip(u,0,1)))**1.35
    # Deliberately shaped rim + two asymmetric creases. No tiled wood pattern.
    rim=.017*np.exp(-((v-.065)/.038)**2)
    crease1=-.010*np.exp(-((v-(.22+.045*np.sin(4*u+1.1)))/.025)**2)
    crease2=-.007*np.exp(-((v-(.47-.06*np.cos(5*u+.7)))/.035)**2)
    corner=.010*np.exp(-((u-.17)/.14)**2-((v-.20)/.18)**2)
    relief=(rim+crease1+crease2+corner)*envelope*np.minimum(1,8*v)*np.minimum(1,8*(1-v))
    assert np.max(np.abs(relief))<.035
    for vert,d in zip(mesh.vertices,relief):
        vert.co+=vert.normal*float(d)
    mesh.update()
    high.data.materials.clear()
    highmat=bpy.data.materials.new(name+" source relief");highmat.diffuse_color=(.5,.4,.32,1)
    high.data.materials.append(highmat)
    nodes=mat.node_tree.nodes;links=mat.node_tree.links
    p=nodes.get("Principled BSDF")
    for link in list(p.inputs["Normal"].links):links.remove(link)
    img=bpy.data.images.new(name+" baked tangent normals",width=1024,height=512,alpha=True)
    img.colorspace_settings.name="Non-Color"
    tex=nodes.new("ShaderNodeTexImage");tex.image=img
    for node in nodes:node.select=False
    tex.select=True;nodes.active=tex
    low.select_set(True);bpy.context.view_layer.objects.active=low
    bpy.ops.object.bake(type="NORMAL")
    pixels=np.empty(len(img.pixels),dtype=np.float32);img.pixels.foreach_get(pixels)
    rgb=pixels.reshape(-1,4)[:,:3]
    assert np.isfinite(rgb).all()
    # Ignore unbaked black margin; require a nontrivial set of normal variations.
    valid=rgb[:,2]>.5
    assert valid.sum()>20000 and float(np.std(rgb[valid,0]))>.001,"empty/flat normal bake"
    img.filepath_raw=str(out/(name.lower().replace(" ","-")+"-normal.png"));img.file_format="PNG"
    img.save();img.pack()
    nm=nodes.new("ShaderNodeNormalMap")
    nm.inputs["Strength"].default_value=1
    links.new(tex.outputs["Color"],nm.inputs["Color"])
    links.new(nm.outputs["Normal"],p.inputs["Normal"])
    high.select_set(False);high.hide_render=True;high.hide_set(True)
    records.append({"part":name,"low_vertices":len(low.data.vertices),"high_vertices":len(high.data.vertices),"normal_pixels":int(valid.sum()),"normal_x_std":float(np.std(rgb[valid,0]))})

for name in ("Upper lid","Lower lid"):bake_lid(name)
# Local implant pivot in iris plane, nested under gaze pivot. Preserve mesh world transforms.
cyber=bpy.data.objects["BIONIC_ASSEMBLY"]
bpy.context.view_layer.update()
worlds=[(child,child.matrix_world.copy()) for child in cyber.children]
cyber.location=(0,-1,0);cyber.scale=(1,1,1)
bpy.context.view_layer.update()
for child,world in worlds:child.matrix_world=world
bpy.context.view_layer.update()
assert all((child.matrix_world.translation-world.translation).length<1e-5 for child,world in worlds)
# Preserve source scene and high-poly geometry for review; GLB export excludes high meshes.
bpy.ops.wm.save_as_mainfile(filepath=str(out/"sculptura-candidate.blend"))
bpy.ops.object.select_all(action="DESELECT")
for o in scene.objects:
    if o.type in {"MESH","CURVE","EMPTY"} and o not in list(high_collection.objects):
        o.hide_set(False);o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(out/"sculptura-candidate.glb"),export_format="GLB",
    use_selection=True,export_cameras=False,export_lights=False,export_animations=False)
# Inspect the actual exported GLB, not the high-poly source. Fresh scene.
raw=(out/"sculptura-candidate.glb").read_bytes()
magic,version,length=struct.unpack_from("<4sII",raw,0)
assert magic==b"glTF" and version==2 and length==len(raw)<15_000_000
n,kind=struct.unpack_from("<I4s",raw,12)
assert kind==b"JSON"
doc=json.loads(raw[20:20+n])
named={o.get("name"):o for o in doc["nodes"]}
for name in ("Upper lid","Lower lid","PUPIL_APERTURE"):
    mesh=doc["meshes"][named[name]["mesh"]]
    assert any(p.get("targets") for p in mesh["primitives"]),name
assert all("HIGH" not in name for name in named if name)
assert "Mechanical iris half shell" in named
assert all("uri" not in buf for buf in doc["buffers"])
bpy.ops.object.select_all(action="DESELECT")
for o in list(scene.objects):bpy.data.objects.remove(o,do_unlink=True)
bpy.ops.import_scene.gltf(filepath=str(out/"sculptura-candidate.glb"))
assert bpy.data.objects.get("BIONIC_ASSEMBLY") is not None
assert not any(" HIGH" in o.name for o in scene.objects)
def aim(o,target):o.rotation_euler=(Vector(target)-o.location).to_track_quat("-Z","Y").to_euler()
bpy.ops.object.camera_add()
cam=bpy.context.object;cam.data.type="ORTHO";scene.camera=cam
for name,loc,energy,size,color in [
 ("Key",(-3,-4,5),700,3.0,(1,.80,.62)),
 ("Fill",(4,-2,1),90,3.0,(.45,.65,1)),
 ("Rim",(3,2,3),650,2.4,(.46,.75,1))]:
    bpy.ops.object.light_add(type="AREA",location=loc)
    l=bpy.context.object;l.name=name;l.data.energy=energy;l.data.size=size;l.data.color=color;aim(l,(0,0,0))
scene.world.use_nodes=True
bg=scene.world.node_tree.nodes.get("Background")
bg.inputs["Color"].default_value=(.025,.028,.034,1);bg.inputs["Strength"].default_value=.16
scene.cycles.samples=24;scene.cycles.use_denoising=True
scene.render.resolution_x=960;scene.render.resolution_y=720;scene.render.resolution_percentage=100
scene.render.image_settings.file_format="PNG"
views=[
 ("01-face",(0,-9.6,.06),(0,.35,.06),5.45),
 ("02-three-quarter",(5.8,-8,2.4),(0,.35,.06),5.45),
 ("03-profile",(9.6,-.6,.1),(0,.35,.06),5.45),
 ("04-iris",(0,-7,0),(0,-.96,0),1.25),
 ("05-pyramid",(0,-8,-.25),(1.05,.72,-.70),2.6)]
for name,loc,target,scale in views:
    cam.location=loc;cam.data.ortho_scale=scale;aim(cam,target)
    scene.render.filepath=str(out/(name+".png"))
    bpy.ops.render.render(write_still=True)
result={"scope":"Algorithmic high-to-low tangent normal transfer on two existing lid meshes only. Five views of exported candidate. No manual sculpt, AO/curvature bake or full anatomical redesign yet.",
 "parts":records,"views":[v[0]+".png" for v in views],"files":[]}
for file in sorted(out.iterdir()):
    if file.is_file():result["files"].append({"name":file.name,"bytes":file.stat().st_size,"sha256":hashlib.sha256(file.read_bytes()).hexdigest()})
(out/"inspectio.json").write_text(json.dumps(result,indent=2))
print("SCULPTURA_INSPECTIO_PASS",json.dumps(records))
