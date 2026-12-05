/* Adapt the user's master GLB to the existing OCULUS draw interface.
   Only supplied morph targets are animated. No fake blink, no whole-body rotation. */
import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
const clamp=(v,min,max)=>Math.max(min,Math.min(max,v));
// Calibrated to the exact supplied mesh (glTF Y up, positive Z toward camera).
// The source is a continuous front/back relief, not a closed independent globe.
// These weights articulate the visible surface; no cutting or decimation.
const smooth=(a,b,x)=>{const t=clamp((x-a)/(b-a),0,1);return t*t*(3-2*t);};
function surfaceRig(mesh){
 const p=mesh.geometry.attributes.position,weights=new Float32Array(p.count*3);
 if(p.count!==1423618)throw Error('Unexpected master geometry');
 let eye=0,upper=0,lower=0;
 for(let i=0;i<p.count;i++){
  const x=p.getX(i),y=p.getY(i),z=p.getZ(i);
  // Exclude the rear surface and taper before the orbital housing.
  const front=smooth(.018,.056,z);
  const r=Math.hypot((x-.023)/.153,(y-.295)/.094);
  const g=(1-smooth(.55,1,r))*front;
  const u=(x-.012)/.238,span=1-smooth(.62,1,Math.abs(u));
  const arch=Math.sqrt(Math.max(0,1-u*u));
  const top=.295+.087*arch,bottom=.295-.091*arch;
  // Margins of the two visible lids, continuous with the fixed surround.
  const a=span*front*smooth(top-.018,top-.004,y)*(1-smooth(top+.010,top+.070,y));
  const b=span*front*(1-smooth(bottom+.004,bottom+.018,y))*smooth(bottom-.065,bottom-.010,y);
  weights[3*i]=g;weights[3*i+1]=a;weights[3*i+2]=b;
  if(g>.001)eye++;if(a>.001)upper++;if(b>.001)lower++;
 }
 if(!eye||!upper||!lower)throw Error('Empty articulation region');
 mesh.geometry.setAttribute('oculusRig',new THREE.BufferAttribute(weights,3));
 const gaze={value:new THREE.Vector2()},blink={value:0};
 const mat=mesh.material;
 if(!mat?.isMeshStandardMaterial)throw Error('Unsupported master material');
 mat.onBeforeCompile=shader=>{
  shader.uniforms.oculusGaze=gaze;shader.uniforms.oculusBlink=blink;
  shader.vertexShader=shader.vertexShader.replace('#include <common>',[
   '#include <common>',
   'attribute vec3 oculusRig;',
   'uniform vec2 oculusGaze;',
   'uniform float oculusBlink;',
   'vec3 oculusRotate(vec3 p,vec2 a){',
   ' float c=cos(a.x),s=sin(a.x);',
   ' p=vec3(c*p.x+s*p.z,p.y,-s*p.x+c*p.z);',
   ' c=cos(a.y);s=sin(a.y);',
   ' return vec3(p.x,c*p.y-s*p.z,s*p.y+c*p.z);',
   '}'
  ].join('\n')).replace('#include <beginnormal_vertex>',[
   '#include <beginnormal_vertex>',
   'objectNormal=oculusRotate(objectNormal,oculusGaze*oculusRig.x);'
  ].join('\n')).replace('#include <morphtarget_vertex>',[
   '#include <morphtarget_vertex>',
   'vec3 oculusPivot=vec3(.023,.295,-.055);',
   'transformed=oculusPivot+oculusRotate(transformed-oculusPivot,oculusGaze*oculusRig.x);',
   'transformed.y+=oculusBlink*(-.073*oculusRig.y+.064*oculusRig.z);',
   'transformed.z+=oculusBlink*.030*max(oculusRig.y,oculusRig.z);'
  ].join('\n'));
 };
 mat.customProgramCacheKey=()=> 'oculus-master-local-surface-rig-v1';
 mat.needsUpdate=true;
 return {gaze,blink,counts:{eye,upper,lower}};
}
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
 const renderer=new THREE.WebGLRenderer({canvas,antialias:true,powerPreference:'low-power',preserveDrawingBuffer:panel.hasAttribute('data-anima-test')});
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
  const mesh=parts[0],dict=mesh.morphTargetDictionary;
  const rig=surfaceRig(mesh),luminousPixels=lightMask(mesh.material);
  for(const name of ['Pupille','Micro_regard_X','Micro_regard_Y'])if(!Number.isInteger(dict[name]))throw Error('Morph missing: '+name);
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
   mesh.morphTargetInfluences[dict.Micro_regard_X]=0;
   mesh.morphTargetInfluences[dict.Micro_regard_Y]=0;
   rig.gaze.value.set(clamp(x/53,-1,1)*.12,clamp(y/53,-1,1)*.10);
   rig.blink.value=clamp(b,0,1);
   mesh.material.emissiveIntensity=.08+clamp(v,0,1)*2.1;
   renderer.render(scene,camera);return true;
  }
  ready=true;draw(0,0,31,0);
  panel.classList.add('oculus-model-ready');
  canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();ready=false;panel.classList.remove('oculus-model-ready')});
  return {draw,isReady:()=>ready,inspect:()=>({...rig.counts,luminousPixels,vertices:mesh.geometry.attributes.position.count,triangles:mesh.geometry.index.count/3})};
 }catch(e){renderer.dispose();env.dispose();throw e}
}
