"""CORPUS I. Original, editable ocular sculpture and bounded CPU preview.
Blender background mode. World: X horizontal, Z up, camera on negative Y.
No external asset, texture, model or paid generation endpoint.
"""
import bpy
import math
import sys
import json
import hashlib
from pathlib import Path
from mathutils import Vector
import numpy as np

OUT=Path(sys.argv[sys.argv.index("--")+1]).resolve()
OUT.mkdir(parents=True,exist_ok=True)
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

def material(name,color,metal=0.,rough=.4):
    m=bpy.data.materials.new(name);m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value=(*color,1)
    p.inputs["Metallic"].default_value=metal
    p.inputs["Roughness"].default_value=rough
    return m

def image_material(name,image,metal=0.,rough=.4):
    m=material(name,(.4,.4,.4),metal,rough)
    nodes=m.node_tree.nodes; links=m.node_tree.links
    t=nodes.new("ShaderNodeTexImage");t.image=image
    links.new(t.outputs["Color"],nodes.get("Principled BSDF").inputs["Base Color"])
    return m

def assign(obj,mat):
    obj.data.materials.append(mat);return obj

def mesh(name,verts,faces,mat):
    data=bpy.data.meshes.new(name);data.from_pydata(verts,[],faces);data.update()
    obj=bpy.data.objects.new(name,data);bpy.context.collection.objects.link(obj)
    assign(obj,mat);return obj

def bevel(obj,width=.045,segments=3):
    mod=obj.modifiers.new("Machined radii","BEVEL");mod.width=width;mod.segments=segments
    mod=obj.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
    return obj

def smooth(obj):
    for p in obj.data.polygons:p.use_smooth=True
    return obj

def tube(name,coords,r,mat):
    c=bpy.data.curves.new(name,"CURVE");c.dimensions="3D";c.resolution_u=16
    c.bevel_depth=r;c.bevel_resolution=4
    s=c.splines.new("POLY");s.points.add(len(coords)-1)
    for pt,xyz in zip(s.points,coords):pt.co=(*xyz,1)
    o=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(o);assign(o,mat)
    return o

def box(name,loc,scale,mat):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
    o=bpy.context.object;o.name=name;o.scale=scale
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    return bevel(assign(o,mat),.025)

def ring(name,r,minor,y,mat):
    bpy.ops.mesh.primitive_torus_add(major_segments=112,minor_segments=20,
        location=(0,y,0),rotation=(math.pi/2,0,0),major_radius=r,minor_radius=minor)
    o=bpy.context.object;o.name=name;return smooth(assign(o,mat))

def surface(name,fun,nu,nv,mat,flip=False):
    verts=[fun(i/nu,j/nv) for j in range(nv+1) for i in range(nu+1)]
    faces=[]
    for j in range(nv):
        for i in range(nu):
            k=j*(nu+1)+i;faces.append((k,k+1,k+nu+2,k+nu+1))
    if flip:faces=[tuple(reversed(f)) for f in faces]
    o=mesh(name,verts,faces,mat)
    uv=o.data.uv_layers.new(name="UVMap")
    for p in o.data.polygons:
        for idx in p.loop_indices:
            v=o.data.loops[idx].vertex_index
            uv.data[idx].uv=((v%(nu+1))/nu,(v//(nu+1))/nv)
    return smooth(o)

gun=material("Gunmetal / black ceramic",(.022,.027,.032),.82,.47)
steel=material("Satin titanium",(.095,.105,.112),.86,.46)
dark=material("Carbon recessed seals",(.012,.017,.024),.08,.54)
bronze=material("Warm alloy trace",(.34,.21,.085),.86,.42)
cyan=material("Cold cyan inlay",(.015,.16,.28),.40,.26)
p=cyan.node_tree.nodes.get("Principled BSDF")
p.inputs["Emission Color"].default_value=(.018,.42,.8,1)
p.inputs["Emission Strength"].default_value=1.6
flesh=material("Living eyelid / warm tissue",(.40,.30,.23),.0,.60)
flesh.node_tree.nodes.get("Principled BSDF").inputs["Subsurface Weight"].default_value=.08
wet=material("Lid wet line",(.38,.16,.11),.0,.24)

# Rectangular-based pyramid, viewed obliquely: real planar faces and bevels.
# Rear depth chosen to prevent collision with the rotating eyeball.
v=[(-2.28,.94,-1.62),(2.28,.94,-1.62),(2.28,2.0,-1.62),(-2.28,2.0,-1.62),(0,1.32,2.02)]
base=mesh("Monolithic pyramidal chassis",v,[(3,2,1,0),(1,4,0),(2,4,1),(3,4,2),(0,4,3)],gun)
bevel(base,.105,5)
# Separate inset faceted armor rather than flat brick pattern.
for side in [-1,1]:
    def mirrored(a):return [(side*x,y,z) for x,y,z in a]
    q=mirrored([(.10,.82,1.76),(2.02,.84,-1.47),(.20,.80,-1.47),(.10,.78,-.57)])
    q2=[(x,y+.09,z) for x,y,z in q]
    armor=mesh("Facet armor "+str(side),q+q2,[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],steel)
    bevel(armor,.035,3)
    tube("Machined cyan channel "+str(side),mirrored([(.18,.75,1.43),(1.78,.74,-1.31),(.49,.70,-1.31)]),.018,cyan)
    tube("Raised perimeter "+str(side),mirrored([(.03,.81,1.89),(2.16,.83,-1.54),(.14,.81,-1.54)]),.033,gun)

# Relief on the lower chassis: irregular ivory-like ceramic ribs, oxidised
# metal fittings and recessed black conduits. Entirely synthetic sculpture.
ceramic=material("Weathered ivory ceramic",(.47,.40,.30),.0,.72)
patina=material("Oxidised bronze",(.105,.078,.040),.68,.64)
scratch=material("Abraded metal edge",(.24,.25,.25),.8,.57)
rng_detail=np.random.default_rng(411)
for side in (-1,1):
    for j in range(13):
        z=-1.42+j*.105
        xmax=2.16*(1.9-z)/3.45
        a=.72+j*.015
        if xmax<=a+.12:continue
        coords=[]
        for i in range(15):
            t=i/14
            x=a+(xmax-a-.08)*t
            coords.append((side*x,.68-.035*math.sin(math.pi*t),z+.065*math.sin(t*math.pi*2+j*.81)))
        tube("Lower chassis ceramic rib",coords,.025+.018*(j%3),ceramic if j%3!=1 else patina)
    for j in range(36):
        z=float(rng_detail.uniform(-1.43,1.52))
        maxx=2.10*(1.85-z)/3.45
        x=float(rng_detail.uniform(.12,max(.13,maxx-.11)))
        if x*x+(z*.95)**2<1.32:continue
        length=float(rng_detail.uniform(.025,.12))
        tube("Fine surface abrasion",[(side*x,.781,z),(side*(x+length*.6),.781,z-length)],.003,scratch)
    for j in range(4):
        tube("Exposed return conduit",[(side*(.22+j*.045),.67,1.61-j*.10),(side*(.75+j*.06),.44,.75),(side*(1.39+j*.035),.21,-.19),(side*(1.52+j*.035),.48,-1.34)],.026+.004*j,dark)

# An orbital cassette mounted in front of the chassis, with explicit depth.
for rad,depth,thick,mat in [(1.26,.17,.10,gun),(1.18,.05,.058,steel),(1.10,-.04,.047,dark)]:
    o=ring("Orbital housing %.2f"%rad,rad,thick,depth,mat)
    o.scale.y=.66 # local Y maps to world Z after the torus rotation
for sign in [-1,1]:
    for j in range(3):
        z=-.51+j*.22
        tube("Lateral tendon housing",[(sign*1.04,-.04,z),(sign*1.31,.03,z+.04),(sign*1.51,.34,z+.10)],.053,gun)
        tube("Lateral conductor",[(sign*1.07,-.10,z),(sign*1.33,-.01,z+.04),(sign*1.5,.30,z+.10)],.012,cyan)
    o=box("Canthus actuator "+str(sign),(sign*1.12,-.03,0),(.23,.30,.27),steel)
    # Torus hinge, recessed dark centre; oriented toward the viewer.
    bpy.ops.mesh.primitive_torus_add(major_segments=48,minor_segments=12,
        location=(sign*1.12,-.21,0),rotation=(math.pi/2,0,0),major_radius=.083,minor_radius=.017)
    assign(bpy.context.object,bronze)

# Polar UV: t=0 at optical axis, full rotation moves all anatomical texture.
# Generate a real packed albedo map with radial iris and branching vasculature.
W,H=1536,768
rng=np.random.default_rng(1807)
u=np.linspace(0,2*np.pi,W,dtype=np.float32)[None,:]
theta=np.linspace(0,np.pi,H,dtype=np.float32)[:,None]
noise=rng.random((H,W),dtype=np.float32)
vess=np.exp(-((np.sin(u*11+theta*13+1.4*np.sin(u*5+theta*17)))/.055)**2)
vess*=np.clip((theta-.40)*2.8,0,1)
scl=np.zeros((H,W,3),dtype=np.float32)
for k,c in enumerate([.91,.86,.81]):scl[:,:,k]=c-(.17+.08*k)*vess-.035*noise
t=np.clip(theta/.37,0,1)
fib=.48+.20*np.sin(u*147+theta*34+2.6*np.sin(u*21+theta*70))+.17*np.sin(u*51-theta*88)+.12*(noise-.5)
collar=np.exp(-((t-.52-.024*np.sin(u*13))/.028)**2)
limbus=np.clip((t-.82)/.18,0,1)
iris=np.stack([.12+.55*fib,.055+.35*fib,.025+.18*fib],axis=-1)
iris*=((1-.36*collar)*(1-.67*limbus))[:,:,None]
rgb=np.where((theta<.37)[:,:,None],iris,scl)
# Pupil is a separate polar cap with a genuine dilation morph target.
rgb=np.clip(rgb,0,1).astype(np.float32)
im=bpy.data.images.new("OCULUS organic ocular albedo",width=W,height=H,alpha=True)
rgba=np.concatenate([rgb,np.ones((H,W,1),dtype=np.float32)],axis=-1)
im.pixels.foreach_set(rgba.ravel());im.update();im.pack()
eye_mat=image_material("Globe / organic iris and sclera",im,0,.24)
eye_mat.node_tree.nodes.get("Principled BSDF").inputs["Coat Weight"].default_value=.40
eye_mat.node_tree.nodes.get("Principled BSDF").inputs["Coat Roughness"].default_value=.13

pivot=bpy.data.objects.new("OPTICAL_PIVOT",None);bpy.context.collection.objects.link(pivot)
def globe(u,v,r=1.):
    a=2*math.pi*u;t=math.pi*v
    return (r*math.sin(t)*math.cos(a),-r*math.cos(t),r*math.sin(t)*math.sin(a))
o=surface("Organic globe",globe,128,80,eye_mat,flip=True);o.parent=pivot
pupil_mat=material("Pupil / optical absorption",(.003,.004,.006),0.,.16)
def pupil_surface(u,v,max_angle):
    return globe(u,v*max_angle/math.pi,1.003)
pupil=surface("PUPIL_APERTURE",lambda u,v:pupil_surface(u,v,.105),96,16,pupil_mat,flip=True)
pupil.parent=pivot
pupil.shape_key_add(name="Basis")
dilate=pupil.shape_key_add(name="Dilate")
for j in range(17):
    for i in range(97):dilate.data[j*97+i].co=pupil_surface(i/96,j/16,.235)
dilate.value=.23

# Distinct, non-periodic material fields. This is a procedural normal map,
# not a high-to-low-poly sculpt bake. UVs remain stable during the lid morph.
lw,lh=1024,512
U=np.linspace(0,1,lw,dtype=np.float32)[None,:]
V=np.linspace(0,1,lh,dtype=np.float32)[:,None]
def field(nx,ny):
    grid=rng.random((ny,nx),dtype=np.float32)
    xx=np.linspace(0,nx-1,lw);yy=np.linspace(0,ny-1,lh)
    rows=np.stack([np.interp(xx,np.arange(nx),row) for row in grid])
    return np.stack([np.interp(yy,np.arange(ny),row) for row in rows.T],axis=1).astype(np.float32)
cloud=.5*field(9,7)+.3*field(35,21)+.2*field(140,90)
pores=np.maximum(0,(field(310,180)-.78)/.22)
grain=field(650,320)
# Local crease near the lid margin, not repeated parallel rings over the entire cap.
crease=np.exp(-((V-.105-.013*field(13,5))/.023)**2)
height=.46*cloud-.17*pores-.19*crease+.045*grain
tone=.82+.17*cloud-.09*pores-.08*crease
skin=np.stack([.65*tone,.52*tone,.44*tone,np.ones_like(tone)],axis=-1).astype(np.float32)
lid_image=bpy.data.images.new("OCULUS eyelid albedo",width=lw,height=lh,alpha=True)
lid_image.pixels.foreach_set(np.clip(skin,0,1).ravel());lid_image.update();lid_image.pack()
flesh=image_material("Living eyelid / nonperiodic surface",lid_image,0,.57)
p=flesh.node_tree.nodes.get("Principled BSDF")
p.inputs["Subsurface Weight"].default_value=.06
# Tangent-space normal texture derived from the height field. glTF exports
# the normal-map node and packed image; no renderer-only noise shader.
dy,dx=np.gradient(height[::2,::2])
n=np.stack([-dx*2.7,-dy*2.7,np.ones_like(dx)],axis=-1)
n/=np.linalg.norm(n,axis=-1,keepdims=True)
normal=np.concatenate([n*.5+.5,np.ones((*n.shape[:2],1),dtype=np.float32)],axis=-1).astype(np.float32)
normal_image=bpy.data.images.new("OCULUS eyelid tangent normals",width=lw//2,height=lh//2,alpha=True)
normal_image.colorspace_settings.name="Non-Color"
normal_image.pixels.foreach_set(normal.ravel());normal_image.update();normal_image.pack()
nodes=flesh.node_tree.nodes;links=flesh.node_tree.links
nt=nodes.new("ShaderNodeTexImage");nt.image=normal_image
nm=nodes.new("ShaderNodeNormalMap");nm.inputs["Strength"].default_value=.65
links.new(nt.outputs["Color"],nm.inputs["Color"]);links.new(nm.outputs["Normal"],p.inputs["Normal"])

# Secondary bionic assembly: separate optical geometry, not an overlay decal.
cyber=bpy.data.objects.new("BIONIC_ASSEMBLY",None);bpy.context.collection.objects.link(cyber);cyber.parent=pivot
# Half shell lies just outside the globe instead of scaling into its interior.
# Keep the entire maximum pupil aperture unobstructed.
def mechanical_sector(u,v):
    a=-math.pi/2+math.pi*u
    t=.244+(.378-.244)*v
    rr=1.018
    return rr*math.sin(t)*math.cos(a),-rr*math.cos(t),rr*math.sin(t)*math.sin(a)
shell=surface("Mechanical iris half shell",mechanical_sector,64,16,gun,flip=True)
shell.parent=cyber
for rad,minor,mat in [(.365,.018,bronze),(.313,.012,patina),(.263,.012,bronze)]:
    y=-math.sqrt(1.034**2-rad**2)
    points=[(rad*math.cos(-math.pi/2+math.pi*i/64),y,rad*math.sin(-math.pi/2+math.pi*i/64)) for i in range(65)]
    o=tube("Bionic half optical ring",points,minor,mat);o.parent=cyber
for i in range(13):
    a=-math.pi/2+i*math.pi/12
    coords=[(rad*math.cos(a),-math.sqrt(1.035**2-rad**2),rad*math.sin(a)) for rad in (.285,.333)]
    o=tube("Optical encoder segment",coords,.009,cyan);o.parent=cyber
# A physical border between materials, anchored on the right iris sector.
for side in (-1,1):
    points=[(.002,-math.sqrt(1.039**2-rad**2),side*rad) for rad in np.linspace(.253,.373,17)]
    o=tube("Iris half shell boundary",points,.012,bronze);o.parent=cyber
cyber.scale=(1,1,1)

# Upper/lower lids are curved meshes riding over the globe.
# Each has a named closure morph target; the lower lid moves less.
for upper in (True,False):
    sign=1 if upper else -1
    def lid(u,v,closed=False):
        x=(2*u-1)*.965
        env=max(0.,1-(x/.98)**2)**.64
        edge=(.55 if upper else -.43)*env+.025*x
        if closed:edge=-.045*env+.025*x
        outer=sign*.96*math.sqrt(max(.02,1.055**2-x*x))
        z=edge*(1-v)+outer*v
        radius=1.025+.025*math.sin(math.pi*v)+.009*math.sin(31*u+11*v)*math.sin(math.pi*v)
        y=-math.sqrt(max(.018,radius*radius-x*x-z*z))
        return x,y,z
    o=surface("Upper lid" if upper else "Lower lid",lambda u,v:lid(u,v),96,20,flesh,flip=not upper)
    o.shape_key_add(name="Basis")
    key=o.shape_key_add(name="Close")
    key.value=0.0
    for j in range(21):
        for i in range(97):key.data[j*97+i].co=lid(i/96,j/20,True)
    # Separate metallic flank protectors, leaving the central skin exposed.
    for side in (-1,1):
        a=[]
        for i in range(21):
            x=side*(.70+i*.012);env=max(0.,1-(x/.98)**2)**.64
            z=sign*(.44*env)+.025*x
            a.append((x,-math.sqrt(max(.04,1.10**2-x*x-z*z)),z))
        tube("Orbital flank "+str(sign)+" "+str(side),a,.045,gun)

# Camera and studio lighting. Neither is included in the exported GLB.
scene=bpy.context.scene
def aim(obj,target):
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat("-Z","Y").to_euler()
bpy.ops.object.camera_add(location=(0,-9.6,.06))
cam=bpy.context.object;aim(cam,(0,.35,.06));cam.data.type="ORTHO";cam.data.ortho_scale=5.45;scene.camera=cam
for name,loc,energy,size,color in [
    ("Key",(-3,-4,5),550,4.0,(.78,.88,1.)),
    ("Fill",(4,-2,1.0),220,3.0,(.38,.67,1.)),
    ("Warm rim",(-3,2,3),650,2.8,(1.,.55,.29)),
    ("Top",(.5,1,5),300,2.0,(.69,.81,1.))]:
    bpy.ops.object.light_add(type="AREA",location=loc);l=bpy.context.object;l.name=name;l.data.energy=energy;l.data.shape="DISK";l.data.size=size;l.data.color=color;aim(l,(0,0,0))
scene.world.use_nodes=True
scene.world.node_tree.nodes.get("Background").inputs["Color"].default_value=(.055,.065,.09,1)
scene.world.node_tree.nodes.get("Background").inputs["Strength"].default_value=.23
scene.render.engine="CYCLES";scene.cycles.device="CPU";scene.cycles.samples=48
scene.cycles.use_denoising=True
scene.render.resolution_x=960;scene.render.resolution_y=720;scene.render.resolution_percentage=100
scene.render.image_settings.file_format="PNG"
scene.render.film_transparent=False
scene.render.filepath=str(OUT/"oculus-natural.png")
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"oculus-corpus.blend"))
bpy.ops.export_scene.gltf(filepath=str(OUT/"oculus-corpus.glb"),export_format="GLB",
    export_cameras=False,export_lights=False,export_animations=False)
bpy.ops.render.render(write_still=True)
cyber.scale=(1,1,1)
pivot.rotation_euler.z=.12
scene.render.filepath=str(OUT/"oculus-bionic-optic.png")
bpy.ops.render.render(write_still=True)
# Validate actual binary glTF container and exported named animation controls.
import struct
raw=(OUT/"oculus-corpus.glb").read_bytes()
magic,version,length=struct.unpack_from("<4sII",raw,0)
assert magic==b"glTF" and version==2 and length==len(raw)
n,kind=struct.unpack_from("<I4s",raw,12)
assert kind==b"JSON"
doc=json.loads(raw[20:20+n])
names={node.get("name"):node for node in doc["nodes"]}
for name in ("OPTICAL_PIVOT","BIONIC_ASSEMBLY","Organic globe","PUPIL_APERTURE","Upper lid","Lower lid","Monolithic pyramidal chassis"):
    assert name in names,name
for name in ("Upper lid","Lower lid"):
    m=doc["meshes"][names[name]["mesh"]]
    assert any(p.get("targets") for p in m["primitives"]),name
    assert m.get('weights',[0.0])==[0.0],(name,m.get('weights'))
assert any("normalTexture" in mat for mat in doc.get("materials",[])), "Missing exported tangent normal map"
assert "Mechanical iris half shell" in names
assert len(doc.get("images",[]))>=3 and all("bufferView" in image for image in doc["images"])
assert any(p.get("targets") for p in doc["meshes"][names["PUPIL_APERTURE"]["mesh"]]["primitives"])
records=[]
for path in sorted(OUT.iterdir()):
    if path.is_file() and path.suffix in (".png",".glb",".blend"):
        records.append({"file":path.name,"bytes":path.stat().st_size,"sha256":hashlib.sha256(path.read_bytes()).hexdigest()})
assert len(records)==4
(OUT/"manifest.json").write_text(json.dumps({"generator":"CORPUS V / MATERIALIA","blender":bpy.app.version_string,"records":records,"limitations":["Original procedural concept sculpture, not a scan or photorealism certification.","Asymmetric half shell and exported tangent-space normal map; procedural relief, not a sculpt bake.","Web integration and articulation tests pending."]},indent=2))
print("PASS: CORPUS exported model, editable scene and two studio renders.")
