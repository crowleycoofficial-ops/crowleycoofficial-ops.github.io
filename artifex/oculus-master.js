/* Adapt the user's master GLB to the existing OCULUS draw interface.
   Only supplied morph targets are animated. No fake blink, no whole-body rotation. */
import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
const clamp=(v,min,max)=>Math.max(min,Math.min(max,v));
// Isolate only triangles incident to a nonzero morph delta. Keep every
// original triangle, material, UV and normal; compact just the moving patch.
function isolateMorphs(mesh,geometries){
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
 const g=new THREE.BufferGeometry();geometries.add(g);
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
 const body=new THREE.BufferGeometry();geometries.add(body);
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
 return {eye,staticMesh,counts:{sourceTriangles:idx.length/3,staticTriangles:fixed.length/3,movingTriangles:moving.length/3,movingVertices:ids.length}};
}
// Clone the actual lower-right corner, including its atlas UVs and relief.
// Clip source faces against a triangular window; affine-transfer the clipped
// patch to the missing top. The master geometry and PBR textures stay intact.
function texturedApex(source){
 const g=source.geometry,p=g.attributes.position,n=g.attributes.normal,uv=g.attributes.uv,idx=g.index.array;
 // Source window: lower-right brass frame, in the verified master coordinate system.
 const A=[.454,.014],B=[.350,.014],C=[.405,.084];
 const T=[-.016,.776],R=[.028,.704],L=[-.060,.704],zs=.55;
 const sx=B[0]-A[0],sy=C[1]-A[1],cx=C[0]-A[0];
 const a=(R[0]-T[0])/sx,c=(R[1]-T[1])/sx;
 const b=(L[0]-T[0]-a*cx)/sy,d=(L[1]-T[1]-c*cx)/sy;
 const nm=new THREE.Matrix3().set(a,b,0,c,d,0,0,0,zs).invert().transpose();
 const normal=new THREE.Vector3(),position=[],normals=[],tex=[];
 function read(i){
  const y=p.getY(i),v=(y-A[1])/sy,u=(p.getX(i)-A[0]-cx*v)/sx;
  return [u,v,p.getZ(i),uv.getX(i),uv.getY(i),n.getX(i),n.getY(i),n.getZ(i)];
 }
 const planes=[q=>q[0],q=>q[1],q=>1-q[0]-q[1]];
 function clip(poly,fn){
  const out=[];
  for(let i=0;i<poly.length;i++){
   const x=poly[i],y=poly[(i+1)%poly.length],fx=fn(x),fy=fn(y);
   if(fx>=0)out.push(x);
   if((fx>=0)!==(fy>=0)){const t=fx/(fx-fy);out.push(x.map((v,k)=>v+t*(y[k]-v)));}
  }
  return out;
 }
 function emit(q){
  position.push(T[0]+q[0]*(R[0]-T[0])+q[1]*(L[0]-T[0]),
                T[1]+q[0]*(R[1]-T[1])+q[1]*(L[1]-T[1]),q[2]*zs+.004);
  tex.push(q[3],q[4]);
  normal.set(q[5],q[6],q[7]).applyMatrix3(nm).normalize();
  normals.push(normal.x,normal.y,normal.z);
 }
 let copiedFaces=0;
 for(let i=0;i<idx.length;i+=3){
  const x=idx[i],y=idx[i+1],z=idx[i+2];
  const xs=[p.getX(x),p.getX(y),p.getX(z)],ys=[p.getY(x),p.getY(y),p.getY(z)];
  if(Math.max(...xs)<B[0]||Math.min(...xs)>A[0]||Math.max(...ys)<A[1]||Math.min(...ys)>C[1])continue;
  let poly=[read(x),read(y),read(z)];
  for(const fn of planes){poly=clip(poly,fn);if(poly.length<3)break;}
  if(poly.length<3)continue;
  copiedFaces++;
  for(let j=1;j+1<poly.length;j++){emit(poly[0]);emit(poly[j]);emit(poly[j+1]);}
 }
 if(copiedFaces<1000||position.length/9>50000)throw Error('Apex source patch outside expected bounds');
 const cap=new THREE.BufferGeometry();
 cap.setAttribute('position',new THREE.Float32BufferAttribute(position,3));
 cap.setAttribute('normal',new THREE.Float32BufferAttribute(normals,3));
 cap.setAttribute('uv',new THREE.Float32BufferAttribute(tex,2));
 cap.computeBoundingBox();cap.computeBoundingSphere();
 const mesh=new THREE.Mesh(cap,source.material);
 mesh.name='MASTER_APEX_TEXTURE_CLONE';
 mesh.position.copy(source.position);mesh.quaternion.copy(source.quaternion);mesh.scale.copy(source.scale);
 return {mesh,copiedFaces,triangles:position.length/9};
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

// Deliver the exact original bytes through a lossless compressed transport.
// Use the original GLB only when decompression is unavailable or fails.
async function loadMaster(loader,signal){
 const url=new URL('oculus-master.glb',import.meta.url);
 if(typeof DecompressionStream==='function'){
  try{
   const response=await fetch(new URL('oculus-master.glb.gz',import.meta.url),{credentials:'same-origin',signal});
   if(!response.ok||!response.body)throw Error('Compressed transport unavailable');
   const raw=await new Response(response.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
   if(raw.byteLength!==84985048)throw Error('Transport length mismatch');
   signal?.throwIfAborted();
   return {asset:await loader.parseAsync(raw,new URL('./',url).href),transport:'gzip'};
  }catch(e){if(signal?.aborted)throw e;console.warn('OCULUS compressed transport fallback',e);}
 }
 const response=await fetch(url,{credentials:'same-origin',signal});
 if(!response.ok)throw Error('Master transport unavailable');
 const raw=await response.arrayBuffer();
 signal?.throwIfAborted();
 return {asset:await loader.parseAsync(raw,new URL('./',url).href),transport:'raw'};
}
// Camera and chassis are fixed. Cache their HDR colour and depth once at
// each end of the emission range. Animated geometry remains true 3D;
// depth composition preserves occlusion by the fixed frame. No image asset.
function cacheChassis(renderer,scene,camera,canvas,fixed,eye,material){
 if(!renderer.extensions.has('EXT_color_buffer_float'))return null;
 const w=canvas.width,h=canvas.height;
 function target(){
  const t=new THREE.WebGLRenderTarget(w,h,{type:THREE.HalfFloatType,depthBuffer:true,minFilter:THREE.NearestFilter,magFilter:THREE.NearestFilter});
  t.depthTexture=new THREE.DepthTexture(w,h,THREE.UnsignedIntType);
  t.depthTexture.minFilter=t.depthTexture.magFilter=THREE.NearestFilter;
  return t;
 }
 const low=target(),high=target(),moving=target();
 const uniforms={baseColor:{value:low.texture},litColor:{value:high.texture},baseDepth:{value:low.depthTexture},eyeColor:{value:moving.texture},eyeDepth:{value:moving.depthTexture},voice:{value:0}};
 const shader=new THREE.ShaderMaterial({uniforms,depthTest:false,depthWrite:false,toneMapped:true,
  vertexShader:'varying vec2 vUV; void main(){vUV=uv;gl_Position=vec4(position.xy,0.0,1.0);}',
  fragmentShader:[
   'varying vec2 vUV;',
   'uniform sampler2D baseColor,litColor,baseDepth,eyeColor,eyeDepth;',
   'uniform float voice;',
   'void main(){',
   ' float a=texture2D(baseDepth,vUV).r; float b=texture2D(eyeDepth,vUV).r;',
   ' vec3 solid=mix(texture2D(baseColor,vUV).rgb,texture2D(litColor,vUV).rgb,voice);',
   ' vec3 local=texture2D(eyeColor,vUV).rgb;',
   ' gl_FragColor=vec4(b<a?local:solid,1.0);',
   ' if(a<1.0||b<1.0){',
   ' #include <tonemapping_fragment>',
   ' }',
   ' #include <colorspace_fragment>',
   '}'
  ].join('\n')});
 const quad=new THREE.Scene(),screen=new THREE.OrthographicCamera(-1,1,1,-1,0,1);
 quad.add(new THREE.Mesh(new THREE.PlaneGeometry(2,2),shader));
 let staticPasses=0,localTriangles=0;
 function renderTo(t){renderer.setRenderTarget(t);renderer.clear();renderer.render(scene,camera);}
 try{
  eye.visible=false;
  material.emissiveIntensity=.08;renderTo(low);staticPasses++;
  material.emissiveIntensity=2.18;renderTo(high);staticPasses++;
  const gl=renderer.getContext();
  if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)throw Error('Incomplete cache target');
 }catch(e){
  low.dispose();high.dispose();moving.dispose();shader.dispose();quad.children[0].geometry.dispose();throw e;
 }finally{
  renderer.setRenderTarget(null);eye.visible=true;material.emissiveIntensity=.08;
 }
 return {
  draw(v){
   fixed.forEach(o=>o.visible=false);eye.visible=true;
   try{renderTo(moving);localTriangles=renderer.info.render.triangles;}
   finally{renderer.setRenderTarget(null);fixed.forEach(o=>o.visible=true);}
   uniforms.voice.value=clamp(v,0,1);renderer.render(quad,screen);
  },
  dispose(){low.dispose();high.dispose();moving.dispose();shader.dispose();quad.children[0].geometry.dispose();},
  inspect:()=>({staticPasses,localTriangles,compositeTriangles:renderer.info.render.triangles,cacheWidth:w,cacheHeight:h})
 };
}

function buildLid(source,side){
 const g=source.geometry,p=g.attributes.position,n=g.attributes.normal,uv=g.attributes.uv,idx=g.index.array;
 const cx=.005,cy=.295,width=.238,thick=.046;
 const arch=u=>Math.sqrt(Math.max(0,1-u*u));
 const lip=u=>cy+side*(side>0?.093:.097)*arch(u);
 const positions=[],normals=[],tex=[],delta=[];
 function read(i){
  const x=p.getX(i),y=p.getY(i),z=p.getZ(i),u=(x-cx)/width;
  return [u,side*(y-lip(u))/thick,z,uv.getX(i),uv.getY(i),n.getX(i),n.getY(i),n.getZ(i),y];
 }
 const planes=[q=>q[0]+1,q=>1-q[0],q=>q[1],q=>1-q[1],q=>q[2]-(.014+.039*arch(q[0])),q=>q[7]-.02];
 function clip(poly,fn){
  const out=[];
  for(let i=0;i<poly.length;i++){
   const a=poly[i],b=poly[(i+1)%poly.length],fa=fn(a),fb=fn(b);
   if(fa>=0)out.push(a);
   if((fa>=0)!==(fb>=0)){const t=fa/(fa-fb);out.push(a.map((x,j)=>x+(b[j]-x)*t));}
  }
  return out;
 }
 function emit(q){
  const a=arch(q[0]),weight=clamp(1-q[1],0,1),y=lip(q[0])+side*q[1]*thick;
  positions.push(cx+q[0]*width,y,q[2]+.003);
  normals.push(q[5],q[6],q[7]);tex.push(q[3],q[4]);
  delta.push(0,-side*weight*((side>0?.137:.059)*a),.026*weight*a);
 }
 for(let i=0;i<idx.length;i+=3){
  const a=idx[i],b=idx[i+1],c=idx[i+2];
  const ax=p.getX(a),bx=p.getX(b),cx2=p.getX(c);
  if(Math.max(ax,bx,cx2)<cx-width||Math.min(ax,bx,cx2)>cx+width)continue;
  const ay=p.getY(a),by=p.getY(b),cy2=p.getY(c);
  if(side>0?(Math.max(ay,by,cy2)<cy||Math.min(ay,by,cy2)>cy+.15):(Math.min(ay,by,cy2)>cy||Math.max(ay,by,cy2)<cy-.15))continue;
  let poly=[read(a),read(b),read(c)];
  for(const fn of planes){poly=clip(poly,fn);if(poly.length<3)break;}
  if(poly.length<3)continue;
  for(let j=1;j+1<poly.length;j++){emit(poly[0]);emit(poly[j]);emit(poly[j+1]);}
 }
 const count=positions.length/9;
 if(count<1000||count>250000)throw Error('Lid clone unexpected triangle count '+count);
 const geo=new THREE.BufferGeometry();
 geo.setAttribute('position',new THREE.Float32BufferAttribute(positions,3));
 geo.setAttribute('normal',new THREE.Float32BufferAttribute(normals,3));
 geo.setAttribute('uv',new THREE.Float32BufferAttribute(tex,2));
 geo.morphAttributes.position=[new THREE.Float32BufferAttribute(delta,3)];
 geo.morphTargetsRelative=true;geo.computeBoundingSphere();
 const mesh=new THREE.Mesh(geo,source.material);
 mesh.name=side>0?'PALPEBRA_SUPERIOR':'PALPEBRA_INFERIOR';
 mesh.position.copy(source.position);mesh.quaternion.copy(source.quaternion);mesh.scale.copy(source.scale);
 mesh.visible=false;source.parent.add(mesh);
 return {mesh,count};
}

// Each mount owns its GLTF resources. Shared materials, textures and bitmaps
// are released once, including resources from a load that completes after abort.
function disposeGraph(roots,geometries=new Set()){
 const materials=new Set(),textures=new Set(),images=new Set();
 for(const root of roots)root.traverse(o=>{
  if(o.geometry)geometries.add(o.geometry);
  if(o.material)for(const mat of Array.isArray(o.material)?o.material:[o.material])materials.add(mat);
 });
 for(const mat of materials){
  for(const value of Object.values(mat))if(value?.isTexture)textures.add(value);
  mat.dispose();
 }
 for(const tex of textures){
  for(const image of Array.isArray(tex.image)?tex.image:[tex.image])if(typeof image?.close==='function')images.add(image);
  tex.dispose();
 }
 for(const geo of geometries)geo.dispose();
 for(const image of images)image.close();
 geometries.clear();
}

export async function mount(panel,{signal}={}){
 signal?.throwIfAborted();
 const canvas=panel.querySelector('[data-oculus-model]');
 if(!canvas)throw Error('Missing model canvas');
 function measuredSize(){
  const rect=canvas.getBoundingClientRect();
  return rect.width>0&&rect.height>0?[Math.max(1,Math.round(rect.width)),Math.max(1,Math.round(rect.height))]:null;
 }
 let [nativeWidth,nativeHeight]=measuredSize()||[canvas.width,canvas.height];
 const autoAdapt=!panel.hasAttribute('data-anima-test');
 const renderer=new THREE.WebGLRenderer({canvas,antialias:false,powerPreference:'low-power',preserveDrawingBuffer:panel.hasAttribute('data-anima-test')});
 const scene=new THREE.Scene(),geometries=new Set();
 let ready=false,disposed=false,env=null,cache=null,observer=null,resizeHandler=null,assetRoots=[];
 function contextLost(e){e.preventDefault();dispose();}
 function dispose(){
  if(disposed)return;
  disposed=true;ready=false;
  signal?.removeEventListener('abort',dispose);
  canvas.removeEventListener('webglcontextlost',contextLost);
  observer?.disconnect();observer=null;
  if(resizeHandler)window.removeEventListener('resize',resizeHandler);resizeHandler=null;
  panel.classList.remove('oculus-model-ready');
  try{
   cache?.dispose();cache=null;
   disposeGraph([scene,...assetRoots],geometries);assetRoots=[];
   scene.environment=null;scene.clear();
   env?.dispose();env=null;
  }finally{
   renderer.dispose();
   if(!renderer.getContext().isContextLost())renderer.forceContextLoss();
  }
 }
 try{
  canvas.addEventListener('webglcontextlost',contextLost);
  signal?.addEventListener('abort',dispose,{once:true});
  renderer.setPixelRatio(1);
  renderer.setSize(nativeWidth,nativeHeight,false);
  renderer.outputColorSpace=THREE.SRGBColorSpace;
  renderer.toneMapping=THREE.ACESFilmicToneMapping;
  scene.background=new THREE.Color(0x030405);
  const pmrem=new THREE.PMREMGenerator(renderer);
  try{
   const room=new RoomEnvironment();
   try{env=pmrem.fromScene(room,.06);}finally{room.dispose();}
  }finally{pmrem.dispose();}
  scene.environment=env.texture;scene.environmentIntensity=.65;
  const {asset,transport}=await loadMaster(new GLTFLoader(),signal);
  if(disposed){disposeGraph(asset.scenes||[asset.scene]);throw Error('Master mount cancelled');}
  assetRoots=asset.scenes||[asset.scene];
  scene.add(asset.scene);
  const parts=[];asset.scene.traverse(o=>{if(o.isMesh&&o.morphTargetDictionary?.Pupille!==undefined)parts.push(o)});
  if(parts.length!==1)throw Error('Master morph mesh missing');
  const source=parts[0],dict=source.morphTargetDictionary;
  for(const name of ['Pupille','Micro_regard_X','Micro_regard_Y'])if(!Number.isInteger(dict[name]))throw Error('Morph missing: '+name);
  const luminousPixels=lightMask(source.material);
  const apex=texturedApex(source);
  source.parent.add(apex.mesh);
  const lids=[buildLid(source,1),buildLid(source,-1)];
  const rig=isolateMorphs(source,geometries),mesh=rig.eye;
  const bounds=new THREE.Box3().setFromObject(asset.scene),center=bounds.getCenter(new THREE.Vector3()),size=bounds.getSize(new THREE.Vector3());
  const aspect=canvas.width/canvas.height,half=Math.max(size.y/2,size.x/(2*aspect))*1.12;
  const camera=new THREE.OrthographicCamera(-half*aspect,half*aspect,half,-half,.01,20);
  camera.position.copy(center).add(new THREE.Vector3(0,0,Math.max(size.length()*2,1)));
  camera.lookAt(center);
  function light(color,power,x,y,z){const l=new THREE.DirectionalLight(color,power);l.position.set(x,y,z);scene.add(l);}
  light(0xffe6d2,2.1,-3,5,4);light(0x9bd5ff,1.3,3,2,-2);
  try{cache=cacheChassis(renderer,scene,camera,canvas,[rig.staticMesh,apex.mesh],mesh,mesh.material);}catch(e){console.warn('OCULUS cache unavailable; using complete MASTER',e);}
  // ADAPTATIO: retain source geometry and CSS size. Rebuild the fixed
  // colour/depth cache at the same resolution as the animated geometry.
  const scales=[1,.8,.6];
  let quality=0,lastDrawTime=0,lastChange=-Infinity,slow=0,fast=0,transitions=0;
  function configureSize(index){
   renderer.setSize(Math.max(1,Math.round(nativeWidth*scales[index])),Math.max(1,Math.round(nativeHeight*scales[index])),false);
   const aspect=canvas.width/canvas.height,half=Math.max(size.y/2,size.x/(2*aspect))*1.12;
   camera.left=-half*aspect;camera.right=half*aspect;camera.top=half;camera.bottom=-half;
   camera.updateProjectionMatrix();
  }
  function rebuild(index){
   configureSize(index);
   const visibility=lids.map(l=>l.mesh.visible);
   lids.forEach(l=>{l.mesh.visible=false;});
   try{return cacheChassis(renderer,scene,camera,canvas,[rig.staticMesh,apex.mesh],mesh,mesh.material);}
   finally{lids.forEach((l,i)=>{l.mesh.visible=visibility[i];});}
  }
  function resizeIfNeeded(){
   const dimensions=measuredSize();
   if(!dimensions||(dimensions[0]===nativeWidth&&dimensions[1]===nativeHeight))return false;
   [nativeWidth,nativeHeight]=dimensions;
   if(cache){
    cache.dispose();cache=null;
    try{cache=rebuild(quality);}catch(e){console.warn('OCULUS resize cache unavailable; using complete MASTER',e);}
   }else configureSize(quality);
   slow=fast=0;lastDrawTime=0;
   return true;
  }
  let lastValues=[0,0,31,0,0,0];
  function onResize(){
   if(ready&&!document.hidden&&!renderer.getContext().isContextLost()&&resizeIfNeeded())draw(...lastValues);
  }
  function setRenderScale(scale){
   const next=scales.indexOf(scale);
   if(next<0||!cache||!ready||renderer.getContext().isContextLost())return false;
   if(next===quality)return true;
   const previous=quality;
   cache.dispose();cache=null;
   try{cache=rebuild(next);if(!cache)throw Error('Adaptive cache unavailable');quality=next;transitions++;}
   catch(e){
    console.warn('OCULUS adaptive resolution rollback',e);
    try{cache=rebuild(previous);}catch{cache=null;}
    quality=previous;
    return false;
   }finally{slow=fast=0;lastChange=performance.now();}
   return true;
  }
  function adapt(now){
   const dt=now-lastDrawTime;lastDrawTime=now;
   // Draw-call cadence (CPU-side proxy), not GPU execution time.
   // Ignore isolated input events, suspended tabs and idle gaps.
   if(!autoAdapt||!cache||dt<=0||dt>100||now-lastChange<8000){slow=fast=0;return;}
   slow=dt>22?slow+1:0;fast=dt<18?fast+1:0;
   if(slow>=45&&quality<scales.length-1)setRenderScale(scales[quality+1]);
   else if(fast>=120&&quality>0)setRenderScale(scales[quality-1]);
  }
  function draw(x,y,r,m,b=0,v=0){
   if(!ready||renderer.getContext().isContextLost())return false;
   lastValues=[x,y,r,m,b,v];resizeIfNeeded();
   if(b<=.002)adapt(performance.now());
   for(const lid of lids){lid.mesh.visible=b>.002;lid.mesh.morphTargetInfluences[0]=clamp(b,0,1);}
   mesh.morphTargetInfluences[dict.Pupille]=clamp((r-31)/12,-1,1);
   mesh.morphTargetInfluences[dict.Micro_regard_X]=clamp(x/53,-1,1);
   mesh.morphTargetInfluences[dict.Micro_regard_Y]=clamp(-y/53,-1,1);
   mesh.material.emissiveIntensity=.08+clamp(v,0,1)*2.1;
   if(cache)cache.draw(v);else renderer.render(scene,camera);return true;
  }
  ready=true;draw(0,0,31,0);
  panel.classList.add('oculus-model-ready');
  if(typeof ResizeObserver==='function'){observer=new ResizeObserver(onResize);observer.observe(canvas);}
  // SVG foreignObject scaling can change the screen rect without a local layout resize.
  resizeHandler=onResize;window.addEventListener('resize',resizeHandler,{passive:true});
  return {draw,setRenderScale,dispose,isReady:()=>ready,reference:()=>{if(!ready)return false;resizeIfNeeded();renderer.setRenderTarget(null);renderer.render(scene,camera);},inspect:()=>({...rig.counts,lidTriangles:lids.map(l=>l.count),lidClosure:lids.map(l=>l.mesh.morphTargetInfluences[0]),transport,renderScale:scales[quality],renderWidth:canvas.width,renderHeight:canvas.height,adaptiveTransitions:transitions,renderMode:cache?'cached-3d':'full-3d',...(cache?.inspect()||{}),luminousPixels,apexSourceFaces:apex.copiedFaces,apexTriangles:apex.triangles,apexSharesMaterial:apex.mesh.material===mesh.material,emissiveIntensity:mesh.material.emissiveIntensity})};
 }catch(e){dispose();throw e}
}
