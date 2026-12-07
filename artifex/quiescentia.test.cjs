const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');

function fixture({reduced=false}={}){
 const source=fs.readFileSync('app.js','utf8');
 const expr="import(new URL('../master/oculus-master.js',location.href).href)";
 assert.equal(source.split(expr).length,2);
 const events=()=>({
  listeners:new Map(),
  addEventListener(n,f,options){if(!this.listeners.has(n))this.listeners.set(n,new Map());this.listeners.get(n).set(f,options);},
  removeEventListener(n,f){this.listeners.get(n)?.delete(f);},
  fire(n,e={}){for(const [f,options] of [...(this.listeners.get(n)||[])]){if(!this.listeners.get(n)?.has(f))continue;if(options?.once)this.removeEventListener(n,f);f(e);}},
  count(n){return this.listeners.get(n)?.size||0;}
 });
 let onscreen=false,now=0,mounts=0,draws=0,disposes=0,observer,observed,id=0,canvas,engine,failImport=false;
 const queue=new Map(),timers=new Map();let timerId=0;
 const svg={...events(),getBoundingClientRect:()=>({width:720,height:565,left:0,right:720,top:onscreen?0:1000,bottom:onscreen?565:1565}),createSVGPoint:()=>({matrixTransform(){return {x:this.x,y:this.y}}}),getScreenCTM:()=>({inverse:()=>({})})};
 const newCanvas=()=>({...events(),cloneNode(){return newCanvas();},replaceWith(next){assert.equal(canvas,this);canvas=next;}});
 canvas=newCanvas();
 const toggle={...events(),setAttribute(){}},activate={...events(),textContent:'Activer la 3D (environ 63 à 85 Mo)'};
 const panel={...events(),dataset:{},classList:{remove(){}},querySelector(s){return {'svg':svg,'[data-oculus-model]':canvas,'[data-oculus-toggle]':toggle,'[data-oculus-activate]':activate}[s]??null}};
 const doc={...events(),hidden:false,documentElement:{...events(),lang:'fr'},querySelector:()=>null,querySelectorAll:s=>s==='[data-oculus]'?[panel]:[]};
 const motion={...events(),matches:reduced},fine={...events(),matches:true};
 const win={...events(),innerWidth:1000,innerHeight:800,matchMedia:q=>q.includes('pointer')?fine:motion};
 const deterministicMath=Object.create(Math);deterministicMath.random=()=>.5;
 const ctx={Math:deterministicMath,AbortController,console,setTimeout:f=>{timers.set(++timerId,f);return timerId},clearTimeout:i=>timers.delete(i),document:doc,window:win,performance:{now:()=>now},requestAnimationFrame:f=>{queue.set(++id,f);return id},cancelAnimationFrame:i=>queue.delete(i),
  IntersectionObserver:class{constructor(f){this.callback=f;}observe(el){observer=this.callback;observed=el;}disconnect(){observer=null;observed=null;}},
  loadMock:async()=>{if(failImport)throw Error('import failed');return {mount:async(p,{signal})=>{
   assert.equal(p,panel);assert.equal(signal.aborted,false);mounts++;
   let ready=true;engine={canvas,signal,isReady:()=>ready,draw(){assert.ok(ready);draws++;return true;},dispose(){assert.ok(ready,'dispose called twice');ready=false;disposes++;}};
   return engine;
  }};}
 };
 vm.runInNewContext(source.replace(expr,'loadMock()'),ctx);
 return {panel,doc,win,motion,fine,svg,activate,queue,timers,
  get mounts(){return mounts;},get draws(){return draws;},get disposes(){return disposes;},get engine(){return engine;},get canvas(){return canvas;},get observed(){return observed;},
  failImport(v){failImport=v;},flush:()=>new Promise(setImmediate),
  show(v){onscreen=v;observer?.([{isIntersecting:v,intersectionRatio:v?1:0}]);},
  tick(){now+=16.67;const frames=[...queue.values()];queue.clear();for(const f of frames)f(now);}
 };
}

test('lazy mount, idle, offscreen sleep and hibernation on visibilitychange only',async()=>{
 const s=fixture(),{panel,doc,win,svg,activate,queue,timers}=s;
 assert.equal(s.observed,svg);assert.equal(panel.dataset.oculusPower,'QUIESCENTIA');assert.equal(s.mounts,0);
 s.show(true);await s.flush();assert.equal(s.mounts,0);assert.equal(panel.dataset.oculusRenderer,'preview');
 activate.fire('click');await s.flush();assert.equal(s.mounts,1);assert.equal(panel.dataset.oculusPower,'VIGILIA');assert.equal(queue.size,0);
 const idleDraws=s.draws;for(let i=0;i<60;i++)s.tick();assert.equal(s.draws,idleDraws);
 win.fire('pointermove',{pointerType:'mouse',clientX:650,clientY:100});assert.equal(panel.dataset.oculusPower,'ACTIVUS');s.tick();assert.ok(s.draws>idleDraws);
 s.show(false);assert.equal(panel.dataset.oculusPower,'QUIESCENTIA');assert.equal(queue.size,0);const sleepingDraws=s.draws;
 for(let i=0;i<60;i++)s.tick();win.fire('pointermove',{pointerType:'mouse',clientX:500,clientY:100});assert.equal(s.draws,sleepingDraws);assert.equal(queue.size,0);
 s.show(true);await s.flush();assert.equal(s.mounts,1);assert.equal(panel.dataset.oculusPower,'VIGILIA');
 const resident=s.engine;
 doc.hidden=true;doc.fire('visibilitychange');assert.equal(panel.dataset.oculusPower,'HIBERNATIO');assert.equal(queue.size,0);assert.equal(timers.size,0);assert.equal(s.disposes,0);assert.ok(resident.isReady());
 doc.hidden=false;doc.fire('visibilitychange');assert.equal(panel.dataset.oculusPower,'VIGILIA');assert.equal(s.mounts,1);assert.equal(s.engine,resident);
 win.fire('pointermove',{pointerType:'mouse',clientX:650,clientY:100});for(let i=0;i<240;i++)s.tick();
 assert.equal(queue.size,0);assert.equal(panel.dataset.oculusPower,'VIGILIA');
 assert.equal(timers.size,2);
 const [timer,callback]=[...timers.entries()][0];timers.delete(timer);callback();assert.equal(queue.size,1);
 for(let i=0;i<20;i++)s.tick();assert.equal(queue.size,0);assert.equal(timers.size,2);
 s.show(false);assert.equal(timers.size,0);assert.equal(queue.size,0);assert.equal(s.disposes,0);
});

test('pagehide performs full teardown; BFCache restores preview without automatic mount',async()=>{
 const s=fixture(),{panel,doc,win,motion,fine,activate,queue,timers}=s;
 s.show(true);activate.fire('click');await s.flush();
 const oldEngine=s.engine,oldCanvas=s.canvas;
 assert.ok(oldEngine.isReady());assert.equal(s.mounts,1);
 win.fire('pagehide',{persisted:true});
 assert.equal(panel.dataset.oculusPower,'HIBERNATIO');assert.equal(panel.dataset.oculusRenderer,'preview');
 assert.equal(s.disposes,1);assert.equal(oldEngine.isReady(),false);assert.equal(oldEngine.signal.aborted,true);assert.equal(s.mounts,1);
 assert.notEqual(s.canvas,oldCanvas);assert.equal(queue.size,0);assert.equal(timers.size,0);assert.equal(s.observed,null);
 assert.equal(oldCanvas.count('webglcontextlost'),0);assert.equal(win.count('pointermove'),0);assert.equal(win.count('pagehide'),0);
 assert.equal(doc.count('visibilitychange'),0);assert.equal(motion.count('change'),0);assert.equal(fine.count('change'),0);
 assert.equal(win.count('pageshow'),1);assert.equal(activate.hidden,false);assert.equal(activate.disabled,false);
 win.fire('pageshow',{persisted:true});await s.flush();
 assert.equal(panel.dataset.oculusPower,'INITIALISATIO');assert.equal(panel.dataset.oculusRenderer,'preview');assert.equal(s.mounts,1);assert.equal(s.disposes,1);
 assert.equal(oldEngine.isReady(),false);assert.equal(win.count('pageshow'),0);assert.equal(win.count('pointermove'),1);assert.equal(s.observed,s.svg);
 assert.equal(queue.size,0);assert.equal(timers.size,0);
 activate.fire('click');await s.flush();assert.equal(s.mounts,2);assert.equal(s.engine.canvas,s.canvas);assert.ok(s.engine.isReady());
 win.fire('pagehide',{persisted:false});assert.equal(s.disposes,2);assert.equal(s.engine.isReady(),false);assert.equal(win.count('pageshow'),0);
});

test('context loss and import failure allow explicit retry on a new canvas',async()=>{
 const s=fixture(),{panel,win,doc,activate,queue,timers}=s;
 s.show(true);activate.fire('click');await s.flush();
 const oldEngine=s.engine,oldCanvas=s.canvas;let prevented=false;
 oldCanvas.fire('webglcontextlost',{preventDefault(){prevented=true;}});
 assert.ok(prevented);assert.equal(s.disposes,1);assert.equal(oldEngine.isReady(),false);assert.notEqual(s.canvas,oldCanvas);
 assert.equal(oldCanvas.count('webglcontextlost'),0);assert.equal(win.count('pointermove'),0);assert.equal(doc.count('visibilitychange'),0);
 assert.equal(queue.size,0);assert.equal(timers.size,0);assert.equal(s.observed,null);assert.equal(panel.dataset.oculusRenderer,'unavailable');
 assert.equal(activate.hidden,false);assert.equal(activate.disabled,false);assert.match(activate.textContent,/Réessayer/);
 const retryCanvas=s.canvas;s.failImport(true);activate.fire('click');await s.flush();
 assert.equal(s.mounts,1);assert.equal(s.disposes,1);assert.notEqual(s.canvas,retryCanvas);assert.equal(retryCanvas.count('webglcontextlost'),0);
 assert.equal(panel.dataset.oculusRenderer,'unavailable');assert.equal(activate.disabled,false);assert.equal(win.count('pointermove'),0);
 s.failImport(false);activate.fire('click');await s.flush();
 assert.equal(s.mounts,2);assert.equal(panel.dataset.oculusRenderer,'master');assert.equal(s.engine.canvas,s.canvas);assert.ok(s.engine.isReady());
 assert.equal(win.count('pointermove'),1);assert.equal(s.canvas.count('webglcontextlost'),1);
});

test('reduced motion keeps the activated model static without RAF or blink timers',async()=>{
 const s=fixture({reduced:true}),{panel,win,activate,queue,timers}=s;
 s.show(true);activate.fire('click');await s.flush();
 assert.equal(s.mounts,1);assert.equal(panel.dataset.oculusRenderer,'master');assert.ok(s.draws>0);
 const initialDraws=s.draws;win.fire('pointermove',{pointerType:'mouse',clientX:650,clientY:100});
 for(let i=0;i<60;i++)s.tick();
 assert.equal(queue.size,0);assert.equal(timers.size,0);assert.equal(s.draws,initialDraws);
});
