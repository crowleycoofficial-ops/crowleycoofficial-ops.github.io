/* Adapt the user's master GLB to the existing OCULUS draw interface.
   Only supplied morph targets are animated. No fake blink, no whole-body rotation. */
import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
const clamp=(v,min,max)=>Math.max(min,Math.min(max,v));
// Isolate only triangles incident to a nonzero morph delta. Keep every
// original triangle, material, UV and normal; compact just the moving patch.
function isolateMorphs(mesh){
 const src=mesh.geometry,attrs=src.attributes,targets=src.morphAttributes.position;
 const n=attrs.position.count,idx=src.index.array,active=new Uint8Array(n);
 for(const target of targets)for(let i=0;i<n;i++)if(target.getX(i)!==0||target.getY(i)!==0||target.getZ(i)!==0)active[i]=1;
 const fixed=[],moving=[],remap=new Int32Array(n).fill(-1),ids=[];
 for(let i=0;i<idx.length;i+=3){
  const a=idx[i],b=idx[i+1],c=idx[i+2];
  if(active[a]||active[b]||active[c]){
   for(const v of [a,b,c]){if(remap[v]<0){remap[v]=ids.length;ids.push(v)}moving.push(remap[v]);}
  }else fixed.push(a,b,c);
 }
 if(!moving.length||fixed.length+moving.length!==idx.length)throw Error('Partition mismatch');
 const g=new THREE.BufferGeometry();
 function compact(a){
  const array=new a.array.constructor(ids.length*a.itemSize);
  for(let i=0;i<ids.length;i++)for(let k=0;k<a.itemSize;k++)array[i*a.itemSize+k]=a.array[ids[i]*a.itemSize+k];
  return new THREE.BufferAttribute(array,a.itemSize,a.normalized);
 }
 for(const [key,a] of Object.entries(attrs)){
  if(a.isInterleavedBufferAttribute)throw Error('Unexpected interleaved geometry');
  g.setAttribute(key,compact(a));
 }
 g.setIndex(new THREE.BufferAttribute(new Uint32Array(moving),1));
 g.morphAttributes.position=targets.map(compact);g.morphTargetsRelative=src.morphTargetsRelative;
 const body=new THREE.BufferGeometry();
 for(const [key,a] of Object.entries(attrs))body.setAttribute(key,a);
 body.setIndex(new THREE.BufferAttribute(new Uint32Array(fixed),1));
 body.computeBoundingSphere();g.computeBoundingSphere();
 const staticMesh=new THREE.Mesh(body,mesh.material);
 const eye=new THREE.Mesh(g,mesh.material);
 // Both siblings use the exact source transformation.
 for(const o of [staticMesh,eye]){o.position.copy(mesh.position);o.quaternion.copy(mesh.quaternion);o.scale.copy(mesh.scale);}
 eye.morphTargetDictionary={...mesh.morphTargetDictionary};
 eye.morphTargetInfluences=[...mesh.morphTargetInfluences];
 const parent=mesh.parent;parent.add(staticMesh,eye);parent.remove(mesh);src.dispose();
 return {eye,counts:{sourceTriangles:idx.length/3,staticTriangles:fixed.length/3,movingTriangles:moving.length/3,movingVertices:ids.length}};
}
// Small separate bronze/iron finial; source GLB remains byte-for-byte unchanged.
function apex(){
 const x=-.016,y=.706,top=.771,w=.039,z=.020;
 const g=new THREE.BufferGeometry();
 g.setAttribute('position',new THREE.Float32BufferAttribute([
 x-w,y,-z,x+w,y,-z,x+w,y,z,x-w,y,z,x,top,-.005,x,top,.005
 ],3));
 g.setIndex([0,4,1,1,4,5,1,5,2,2,5,3,3,5,4,3,4,0,0,1,2,0,2,3]);g.computeVertexNormals();
 const group=new THREE.Group(),cap=new THREE.Mesh(g,new THREE.MeshStandardMaterial({color:0x302a23,metalness:.8,roughness:.48,flatShading:true}));
 group.add(cap);
 const edge=new THREE.LineSegments(new THREE.EdgesGeometry(g,22),new THREE.LineBasicMaterial({color:0x806344}));group.add(edge);
 return group;
}

const smooth=(a,b,x)=>{const t=clamp((x-a)/(b-a),0,1);return t*t*(3-2*t);};
function lightMask(mat){
 const source=mat.map;
 if(!source?.image)throw Error('Master albedo missing');
 const c=document.createElement('canvas');c.width=c.height=1024;
 const ctx=c.getContext('2d',{willReadFrequently:true});
 if(!ctx)throw Error('Mask canvas');
 ctx.drawImage(source.image,0,0,c.width,c.height);
 const data=ctx.getImageData(0,0,c.width,c.height),p=data.data;
 let lit=0;
 for(let i=0;i<p.length;i+=4){
  const r=p[i]/255,g=p[i+1]/255,b=p[i+2]/255;
  const strength=smooth(.32,.68,g)*smooth(.035,.18,g-r)*smooth(.06,.22,b-r)*smooth(.82,.98,b/Math.max(.001,g));
  const v=Math.round(255*strength);
  p[i]=p[i+1]=p[i+2]=v;p[i+3]=255;if(v>30)lit++;
 }
 if(lit<20||lit>c.width*c.height*.025)throw Error('Unexpected luminous texture coverage');
 ctx.putImageData(data,0,0);
 const tex=new THREE.CanvasTexture(c);
 tex.flipY=source.flipY;tex.channel=source.channel;tex.wrapS=source.wrapS;tex.wrapT=source.wrapT;
 tex.offset.copy(source.offset);tex.repeat.copy(source.repeat);tex.rotation=source.rotation;tex.center.copy(source.center);
 tex.colorSpace=THREE.NoColorSpace;
 mat.emissiveMap=tex;mat.emissive.set(0x86dfff);mat.emissiveIntensity=.08;mat.needsUpdate=true;
 return lit;
}

export async function mount(panel){
 const canvas=panel.querySelector('[data-oculus-model]');
 const renderer=new THREE.WebGLRenderer({canvas,antialias:false,powerPreference:'low-power',preserveDrawingBuffer:panel.hasAttribute('data-anima-test')});
 renderer.setPixelRatio(1);
 renderer.setSize(canvas.width,canvas.height,false);
 renderer.outputColorSpace=THREE.SRGBColorSpace;
 renderer.toneMapping=THREE.ACESFilmicToneMapping;
 const scene=new THREE.Scene();scene.background=new THREE.Color(0x030405);
 const pmrem=new THREE.PMREMGenerator(renderer),room=new RoomEnvironment();
 const env=pmrem.fromScene(room,.06);room.dispose();pmrem.dispose();
 scene.environment=env.texture;scene.environmentIntensity=.65;
 let ready=false;
 try{
  const asset=await new GLTFLoader().loadAsync(new URL('oculus-master.glb',import.meta.url).href);
  scene.add(asset.scene);
  const parts=[];asset.scene.traverse(o=>{if(o.isMesh&&o.morphTargetDictionary?.Pupille!==undefined)parts.push(o)});
  if(parts.length!==1)throw Error('Master morph mesh missing');
  const source=parts[0],dict=source.morphTargetDictionary;
  for(const name of ['Pupille','Micro_regard_X','Micro_regard_Y'])if(!Number.isInteger(dict[name]))throw Error('Morph missing: '+name);
  const luminousPixels=lightMask(source.material);
  const rig=isolateMorphs(source),mesh=rig.eye;
  asset.scene.add(apex());
  const bounds=new THREE.Box3().setFromObject(asset.scene),center=bounds.getCenter(new THREE.Vector3()),size=bounds.getSize(new THREE.Vector3());
  const aspect=canvas.width/canvas.height,half=Math.max(size.y/2,size.x/(2*aspect))*1.12;
  const camera=new THREE.OrthographicCamera(-half*aspect,half*aspect,half,-half,.01,20);
  camera.position.copy(center).add(new THREE.Vector3(0,0,Math.max(size.length()*2,1)));
  camera.lookAt(center);
  function light(color,power,x,y,z){const l=new THREE.DirectionalLight(color,power);l.position.set(x,y,z);scene.add(l);}
  light(0xffe6d2,2.1,-3,5,4);light(0x9bd5ff,1.3,3,2,-2);
  function draw(x,y,r,m,b=0,v=0){
   if(!ready||renderer.getContext().isContextLost())return false;
   mesh.morphTargetInfluences[dict.Pupille]=clamp((r-31)/12,-1,1);
   mesh.morphTargetInfluences[dict.Micro_regard_X]=clamp(x/53,-1,1);
   mesh.morphTargetInfluences[dict.Micro_regard_Y]=clamp(-y/53,-1,1);
   mesh.material.emissiveIntensity=.08+clamp(v,0,1)*2.1;
   renderer.render(scene,camera);return true;
  }
  ready=true;draw(0,0,31,0);
  panel.classList.add('oculus-model-ready');
  canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();ready=false;panel.classList.remove('oculus-model-ready')});
  return {draw,isReady:()=>ready,inspect:()=>({...rig.counts,luminousPixels,emissiveIntensity:mesh.material.emissiveIntensity})};
 }catch(e){renderer.dispose();env.dispose();throw e}
}
