/* Adapt the user's master GLB to the existing OCULUS draw interface.
   Only supplied morph targets are animated. No fake blink, no whole-body rotation. */
import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
const clamp=(v,min,max)=>Math.max(min,Math.min(max,v));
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
   mesh.morphTargetInfluences[dict.Micro_regard_X]=clamp(x/53,-1,1);
   mesh.morphTargetInfluences[dict.Micro_regard_Y]=clamp(-y/53,-1,1);
   renderer.render(scene,camera);return true;
  }
  ready=true;draw(0,0,31,0);
  panel.classList.add('oculus-model-ready');
  canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();ready=false;panel.classList.remove('oculus-model-ready')});
  return {draw,isReady:()=>ready};
 }catch(e){renderer.dispose();env.dispose();throw e}
}
