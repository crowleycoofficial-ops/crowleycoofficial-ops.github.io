/* OCULUS ANIMA: local GLB, real morph targets and environment reflections.
 * The legacy renderer stays available if WebGL2 or model loading fails. */
import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';

const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
const nameOf=s=>String(s||'').replace(/[\s_]+/g,' ').toLowerCase();
export async function mount(panel){
 const canvas=panel.querySelector('[data-oculus-model]');
 if(!canvas)throw Error('Missing model canvas');
 const renderer=new THREE.WebGLRenderer({canvas,antialias:true,alpha:false,powerPreference:'low-power',preserveDrawingBuffer:panel.hasAttribute('data-anima-test')});
 renderer.setPixelRatio(1);
 renderer.setSize(canvas.width,canvas.height,false);
 renderer.outputColorSpace=THREE.SRGBColorSpace;
 renderer.toneMapping=THREE.ACESFilmicToneMapping;
 renderer.toneMappingExposure=1.05;
 const scene=new THREE.Scene();
 scene.background=new THREE.Color(0x030405);
 const aspect=canvas.width/canvas.height,half=5.5/2;
 const camera=new THREE.OrthographicCamera(-half,half,half/aspect,-half/aspect,.1,30);
 camera.position.set(0,.06,9.6);
 camera.lookAt(0,.06,-.35);
 let ready=false,environment,pmrem,model,last=[0,0,31,0,0,0];
 try{
  pmrem=new THREE.PMREMGenerator(renderer);
  const room=new RoomEnvironment();
  environment=pmrem.fromScene(room,.06);
  room.dispose?.();pmrem.dispose();
  scene.environment=environment.texture;
  scene.environmentIntensity=.22;
  function lamp(rgb,intensity,pos){
   const l=new THREE.DirectionalLight(rgb,intensity);
   l.position.set(...pos);scene.add(l);
  }
  lamp(0xffe2bd,2.8,[-3,5,4]);
  lamp(0x719fce,.22,[4,1,3]);
  lamp(0x93d8ff,2.0,[3,3,-2]);
  const gltf=await new GLTFLoader().loadAsync(new URL('oculus-corpus.glb',import.meta.url).href);
  model=gltf.scene;scene.add(model);
  const named=n=>{
   let match=null;model.traverse(o=>{if(nameOf(o.name)===nameOf(n))match=o;});
   if(!match)throw Error('Missing GLB node: '+n);return match;
  };
  const pivot=named('OPTICAL_PIVOT'),cyber=named('BIONIC_ASSEMBLY');
  const upper=named('Upper lid'),lower=named('Lower lid'),globe=named('Organic globe'),pupil=named('PUPIL_APERTURE');
  const apertures=[];pupil.traverse(o=>{if(o.isMesh&&o.morphTargetInfluences?.length)apertures.push({o,idx:o.morphTargetDictionary?.Dilate??0});});
  if(!apertures.length)throw Error('Pupil dilation morph missing');
  const morphs=[upper,lower].flatMap(root=>{
   const out=[];root.traverse(o=>{
    if(o.isMesh&&o.morphTargetInfluences?.length){
     const idx=o.morphTargetDictionary?.Close??0;out.push({o,idx});
    }
   });if(!out.length)throw Error('Lid morph missing');return out;
  });
  const changing=[],emitters=new Set();
  const ease=(a,b,t)=>THREE.MathUtils.smoothstep(t,a,b);
  for(const root of [upper,lower,globe])root.traverse(o=>{
   if(!o.isMesh)return;
   const mats=Array.isArray(o.material)?o.material:[o.material];
   const copies=mats.map(material=>{
    const m=material.clone();
    if(m.isMeshStandardMaterial)changing.push({m,base:m.color.clone(),rough:m.roughness,metal:m.metalness,globe:root===globe});
    return m;
   });
   o.material=Array.isArray(o.material)?copies:copies[0];
  });
  cyber.traverse(o=>{
   if(o.isMesh)for(const m of Array.isArray(o.material)?o.material:[o.material]){
    if(m.emissive&&m.emissive.getHex()!==0)emitters.add(m);
   }
  });
  const from=new THREE.Vector3(0,0,1),target=new THREE.Vector3();
  const metal=new THREE.Color(0x647787),darkMetal=new THREE.Color(0x455b70);
  const draw=(x,y,r,m,b=0,v=0)=>{
   last=[x,y,r,m,b,v];
   if(!ready||renderer.getContext().isContextLost())return false;
   m=clamp(m,0,1);b=clamp(b,0,1);v=clamp(v,0,1);
   const dx=clamp(x/227,-.5,.5),dy=clamp(-y/227,-.5,.5);
   target.set(dx,dy,Math.sqrt(Math.max(.01,1-dx*dx-dy*dy))).normalize();
   pivot.quaternion.setFromUnitVectors(from,target);
   for(const {o,idx} of morphs)o.morphTargetInfluences[idx]=b;
   for(const {o,idx} of apertures)o.morphTargetInfluences[idx]=clamp((r-23)/30,0,1);
   // Retract protruding optical parts during lid closure to avoid clipping.
   const exposed=1-b;
   cyber.visible=exposed>.015;
   cyber.scale.setScalar(Math.max(.001,exposed));
   for(const {m:mat,base,rough,metal:initial,globe:eye} of changing){
    const phase=0; // Preserve the material separation; never blend the sclera into metal.
    mat.color.copy(base).lerp(eye?darkMetal:metal,phase);
    mat.metalness=THREE.MathUtils.lerp(initial,eye?.68:.88,phase);
    mat.roughness=THREE.MathUtils.lerp(rough,eye?.21:.28,phase);
   }
   for(const mat of emitters)mat.emissiveIntensity=.9+m*1.6+v*2.7;
   renderer.render(scene,camera);
   return true;
  };
  ready=true;
  draw(0,0,31,0);
  panel.classList.add('oculus-model-ready');
  canvas.addEventListener('webglcontextlost',event=>{
   event.preventDefault();ready=false;panel.classList.remove('oculus-model-ready');
  });
  // Recovery uses the legacy renderer until reload; no misleading frozen scene.
  return {draw,isReady:()=>ready};
 }catch(error){
  ready=false;panel.classList.remove('oculus-model-ready');
  environment?.dispose();renderer.dispose();
  throw error;
 }
}
