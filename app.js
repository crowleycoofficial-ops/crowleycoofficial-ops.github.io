'use strict';
const filter=document.querySelector('[data-filter]');
if(filter){const cards=[...document.querySelectorAll('.section .card')];filter.addEventListener('input',()=>{const q=filter.value.toLocaleLowerCase().trim();for(const card of cards){card.hidden=!card.textContent.toLocaleLowerCase().includes(q);}});}

const normalize = text => text
 .normalize('NFD')
 .replace(/[\u0300-\u036f]/g, '')
 .toLocaleLowerCase()
 .replace(/œ/g, 'oe')
 .replace(/æ/g, 'ae')
 .trim();
for(const scope of document.querySelectorAll('[data-book-catalogue]')){
 const controls=scope.querySelector('[data-book-controls]'),input=scope.querySelector('[data-book-query]'),reset=scope.querySelector('[data-book-reset]'),count=scope.querySelector('[data-book-count]');
 if(!controls||!input||!reset||!count)continue;
 const fr=document.documentElement.lang==='fr';
 const rows=[...scope.querySelectorAll('.book-card')].map(e=>[e,normalize(e.textContent)]);
 const update=()=>{const terms=normalize(input.value).split(/\s+/).filter(Boolean);let n=0;
  for(const [e,t] of rows){e.hidden=!terms.every(w=>t.includes(w));if(!e.hidden)n++;}
  count.textContent=n===0?(fr?'Aucun ouvrage correspondant.':'No matching books.'):(fr?n+' ouvrage(s) affiché(s)':n+' book(s) displayed');
 };
 input.addEventListener('input',update);reset.addEventListener('click',()=>{input.value='';update();input.focus();});
 controls.hidden=false;update();
}
for(const scope of document.querySelectorAll('[data-discovery]')){
 const q=scope.querySelector('[data-query]'),t=scope.querySelector('[data-trade-filter]'),r=scope.querySelector('[data-region-filter]'),count=scope.querySelector('[data-count]');
 const rows=[...scope.querySelectorAll('.discovery-record')], indexed=rows.map(el=>[el,normalize(el.textContent)]);
 const update=()=>{const terms=normalize(q.value).split(/\s+/).filter(Boolean);let n=0;for(const [el,body] of indexed){el.hidden=!(terms.every(term=>body.includes(term))&&(!t.value||el.dataset.trade===t.value)&&(!r||!r.value||el.dataset.region===r.value));if(!el.hidden)n++;}count.textContent=n+(document.documentElement.lang==='fr'?' résultats':' results'); for(const marker of document.querySelectorAll('.atlas-points [data-place]')){const target=document.getElementById(marker.dataset.place);marker.hidden=Boolean(target&&target.hidden);}};
 scope.addEventListener('input',update);scope.addEventListener('change',update);
 const reset=scope.querySelector('[data-reset]');if(reset)reset.addEventListener('click',()=>{q.value='';t.value='';if(r)r.value='';update();q.focus();});
 for(const a of document.querySelectorAll('.atlas-points a'))a.addEventListener('click',()=>{q.value='';t.value='';if(r)r.value='';update();});
 update();
}

for (const scope of document.querySelectorAll('[data-email-contact]')) {
 const address = scope.querySelector('[data-email-address]');
 const button = scope.querySelector('[data-email-copy]');
 const status = scope.querySelector('[data-email-copy-status]');
 if (!navigator.clipboard?.writeText || !address || !button || !status) continue;
 const fr = document.documentElement.lang === 'fr';
 button.hidden = false;
 button.addEventListener('click', async () => {
  status.textContent = '';
  try {
   await navigator.clipboard.writeText(address.textContent.trim());
   status.textContent = fr ? 'Adresse copiée.' : 'Email address copied.';
  } catch {
   status.textContent = fr ? 'Sélectionnez l’adresse pour la copier.' : 'Select the email address to copy it.';
  }
 });
}

for (const scope of document.querySelectorAll('[data-resource-search]')) {
 const query = scope.querySelector('[data-resource-query]');
 const kind = scope.querySelector('[data-resource-kind]');
 const count = scope.querySelector('[data-resource-count]');
 const controls = scope.querySelector('[data-resource-controls]');
 const pagination = scope.querySelector('[data-resource-pagination]');
 const previous = scope.querySelector('[data-resource-prev]');
 const next = scope.querySelector('[data-resource-next]');
 const reset = scope.querySelector('[data-resource-reset]');
 const results = scope.querySelector('[data-resource-results]');
 const rows = [...results.querySelectorAll('.discovery-record')].map(element => ({
  element, text: normalize(element.textContent)
 }));
 const pageSize = 24;
 const fr = document.documentElement.lang === 'fr';
 let page = 0;
 const update = () => {
  const words = normalize(query.value).split(/\s+/).filter(Boolean);
  const matches = rows.filter(({element, text}) =>
   (!kind.value || element.dataset.kind === kind.value) && words.every(word => text.includes(word))
  );
  const pages = Math.ceil(matches.length / pageSize);
  const first = page * pageSize;
  results.replaceChildren(...matches.slice(first, first + pageSize).map(({element}) => element));
  pagination.hidden = pages <= 1;
  previous.disabled = page === 0;
  next.disabled = page >= pages - 1;
  count.textContent = pages > 1
   ? (fr ? `Résultats ${first + 1} à ${Math.min(first + pageSize, matches.length)} sur ${matches.length}` : `Results ${first + 1} to ${Math.min(first + pageSize, matches.length)} of ${matches.length}`)
   : (fr ? `${matches.length} résultat(s)` : `${matches.length} result(s)`);
 };
 const filter = () => { page = 0; update(); };
 const turn = step => {
  page += step;
  update();
  count.focus();
 };
 const revealAnchor = () => {
  const id = location.hash.slice(1);
  const index = rows.findIndex(({element}) => element.id === id);
  if (!id || index < 0) return;
  query.value = '';
  kind.value = '';
  page = Math.floor(index / pageSize);
  update();
  rows[index].element.scrollIntoView();
 };
 query.addEventListener('input', filter);
 kind.addEventListener('change', filter);
 reset.addEventListener('click', () => {
  query.value = '';
  kind.value = '';
  filter();
  query.focus();
 });
 previous.addEventListener('click', () => turn(-1));
 next.addEventListener('click', () => turn(1));
 window.addEventListener('hashchange', revealAnchor);
 controls.hidden = false;
 update();
 revealAnchor();
}

for(const scope of document.querySelectorAll('[data-artisan-directory]')){
 const q=scope.querySelector('[data-artisan-query]'),country=scope.querySelector('[data-artisan-country]'),status=scope.querySelector('[data-artisan-status]'),count=scope.querySelector('[data-artisan-count]');
 if(!q||!country||!status||!count)continue;
 const rows=[...scope.querySelectorAll('[data-artisan-record]')].map(e=>[e,normalize(e.textContent)]);
 const update=()=>{let n=0;const words=normalize(q.value).split(/\s+/).filter(Boolean);
 for(const [e,body] of rows){e.hidden=!((!country.value||e.dataset.country===country.value)&&(!status.value||e.dataset.status===status.value)&&words.every(w=>body.includes(w)));if(!e.hidden)n++;}
 count.textContent=n+(document.documentElement.lang==='fr'?' fiches':' records');};
 scope.addEventListener('input',update);scope.addEventListener('change',update);update();
}

for(const scope of document.querySelectorAll('[data-portfolio]')){
 const controls=scope.querySelector('[data-portfolio-controls]');
 if(!controls)continue;
 const input=controls.querySelector('[data-portfolio-query]');
 const count=controls.querySelector('[data-portfolio-count]');
 const pagers=[...scope.querySelectorAll('[data-portfolio-pager]')].map(element=>({
  element,previous:element.querySelector('[data-portfolio-prev]'),next:element.querySelector('[data-portfolio-next]')
 }));
 const records=[...scope.querySelectorAll('[data-portfolio-record]')].map(element=>[element,normalize(element.textContent)]);
 const fr=document.documentElement.lang==='fr';
 const photo=scope.dataset.portfolio==='photos';
 const singular=photo?(fr?'photographie':'photograph'):(fr?'fiche':'record');
 const plural=photo?(fr?'photographies':'photographs'):(fr?'fiches':'records');
 const pageSize=24;
 let page=0;
 const update=()=>{
  const words=normalize(input.value).split(/\s+/).filter(Boolean);
  const matching=records.filter(([,caption])=>words.every(word=>caption.includes(word)));
  const last=Math.max(0,Math.ceil(matching.length/pageSize)-1);
  page=Math.min(page,last);
  const visible=new Set(matching.slice(page*pageSize,(page+1)*pageSize));
  for(const record of records)record[0].hidden=!visible.has(record);
  for(const {element,previous,next} of pagers){
   previous.disabled=page===0;
   next.disabled=page===last;
   element.hidden=last===0;
  }
  count.textContent=matching.length+' '+(matching.length===1?singular:plural);
  if(last>0)count.textContent+=` · Page ${page+1} / ${last+1}`;
 };
 const revealAnchor=()=>{
  // The fragment URL is also the no-script fallback. Keep it even on later pages.
  const index=records.findIndex(([element])=>element.id&&'#'+element.id===location.hash);
  if(index<0)return false;
  input.value='';
  page=Math.floor(index/pageSize);
  update();
  requestAnimationFrame(()=>records[index][0].scrollIntoView());
  return true;
 };
 input.addEventListener('input',()=>{page=0;update();});
 for(const {element,previous,next} of pagers){
  const turn=(step,button,opposite)=>{
   page+=step;
   update();
   if(!controls.contains(element))count.focus();
   else if(button.disabled)opposite.focus();
  };
  previous.addEventListener('click',()=>turn(-1,previous,next));
  next.addEventListener('click',()=>turn(1,next,previous));
 }
 window.addEventListener('hashchange',revealAnchor);
 controls.hidden=false;
 if(!revealAnchor())update();
}


// MUSEUM: progressive enhancement. The href remains a working fallback.
// Only explicitly mounted documentary art images are included.
{
 const triggers=[...document.querySelectorAll('a[data-museum-image]')];
 if(triggers.length && typeof HTMLDialogElement!=='undefined' && typeof HTMLDialogElement.prototype.showModal==='function'){
  const fr=document.documentElement.lang==='fr';
  const dialog=document.createElement('dialog');
  dialog.className='museum-lightbox';
  dialog.setAttribute('aria-label',fr?'Photographie agrandie':'Enlarged photograph');
  const controls=document.createElement('div');controls.className='museum-lightbox-controls';
  const original=document.createElement('a');original.className='button ghost';original.textContent=fr?'Ouvrir le fichier':'Open image file';
  const close=document.createElement('button');close.type='button';close.className='button ghost';close.textContent=fr?'Fermer':'Close';
  controls.append(original,close);
  const image=document.createElement('img');image.className='museum-lightbox-image';
  const caption=document.createElement('p');caption.className='museum-lightbox-caption';
  dialog.append(controls,image,caption);document.body.append(dialog);
  let opener=null;
  for(const a of triggers){
   a.addEventListener('click',event=>{
    if(event.defaultPrevented||event.button!==0||event.ctrlKey||event.metaKey||event.shiftKey||event.altKey)return;
    const source=a.querySelector('img');if(!source)return;
    image.src=a.href;image.alt=source.alt;
    caption.textContent=source.alt;
    original.href=a.href;
    try{dialog.showModal();}catch{return;}
    event.preventDefault();opener=a;close.focus();
   });
  }
  close.addEventListener('click',()=>dialog.close());
  dialog.addEventListener('click',event=>{if(event.target===dialog)dialog.close();});
  dialog.addEventListener('close',()=>{image.removeAttribute('src');if(opener)opener.focus();opener=null;});
 }
}


// OCULUS VI: shared 3D scene, optical axis, mechanical blink and optional speech.
// MOTUS: elapsed-time interpolation, independent of display refresh rate.
function oculusApproach(current,target,elapsed,tau){
 return current+(target-current)*(-Math.expm1(-Math.max(0,elapsed)/tau));
}
// QUIESCENTIA: power state is a property of the optical viewport, not
// the larger dialogue panel. Keep the loaded model resident on wake.
function oculusPowerState(ready,visible,hidden,suspended,scheduled){
 if(hidden||suspended)return 'HIBERNATIO';
 if(!visible)return 'QUIESCENTIA';
 if(!ready)return 'INITIALISATIO';
 return scheduled?'ACTIVUS':'VIGILIA';
}
// PALPEBRAE VIVENS: fast closure, brief hold, slower reopening.
function oculusBlinkAt(ms){
 const ease=t=>t*t*(3-2*t);
 if(ms<=0||ms>=230)return 0;
 if(ms<85)return ease(ms/85);
 if(ms<105)return 1;
 return 1-ease((ms-105)/125);
}
for(const panel of document.querySelectorAll('[data-oculus]')){
 const svg=panel.querySelector('svg'),toggle=panel.querySelector('[data-oculus-toggle]');
 const media=panel.querySelector('[data-oculus-media]');
 const preview=panel.querySelector('[data-oculus-preview]');
 let canvas=panel.querySelector('[data-oculus-model]');
 const activate=panel.querySelector('[data-oculus-activate]');
 const label=panel.querySelector('[data-oculus-render-status]'),loading=panel.querySelector('[data-oculus-loading-text]');
 if(!svg||!canvas||!toggle||!activate||!svg.createSVGPoint)continue;
 const motion=window.matchMedia('(prefers-reduced-motion: reduce)'),fine=window.matchMedia('(hover: hover) and (pointer: fine)');
 const initialCanvas=canvas.cloneNode(false),activateLabel=activate.textContent;
 if(preview&&media)media.addEventListener('toggle',()=>{if(media.open&&!preview.hasAttribute('href'))preview.setAttribute('href',preview.dataset.oculusPreview);});
 let meshEngine=null,mountController=null,generation=0,attached=false,observer=null,stopVoice=()=>{};
 const fr=document.documentElement.lang==='fr';
 const inView=()=>{const b=svg.getBoundingClientRect();return b.width>0&&b.height>0&&b.bottom>0&&b.right>0&&b.top<window.innerHeight&&b.left<window.innerWidth;};
 let suspended=false,started=false,requested=false,paused=false,visible=inView(),frame=0,last=0,x=0,y=0,r=31,m=0,tx=0,ty=0,tr=31,tm=0,speaking=false,voicePulse=0,voiceLevel=()=>0;
 let blink=0,blinkStart=null,blinkTimer=null,blinkGap=null,blinkRepeat=0;
 let idleTimer=null,lastPointerAt=0;
 const blinkAllowed=()=>!!meshEngine?.isReady()&&!paused&&!motion.matches&&visible&&!document.hidden&&!suspended;
 const power=()=>{panel.dataset.oculusPower=oculusPowerState(!!meshEngine?.isReady(),visible,document.hidden,suspended,!!frame);};
 const gazeActive=()=>!!meshEngine?.isReady()&&!paused&&!motion.matches&&fine.matches&&visible&&!document.hidden&&!suspended;
 const active=()=>!!meshEngine?.isReady()&&!motion.matches&&visible&&!document.hidden&&!suspended&&(gazeActive()||speaking||blinkStart!==null);
 const state=(kind,text)=>{
  panel.dataset.oculusRenderer=kind;
  if(label)label.textContent=text;
  if(loading)loading.textContent=text;
 };
 const failed=()=>{
  cleanup();
  panel.classList.remove('oculus-model-ready');
  state('unavailable',fr?'Sculpture 3D indisponible. Vous pouvez réessayer ou garder l’aperçu.':'3D sculpture unavailable. Try again or keep the preview.');
  toggle.hidden=true;activate.hidden=false;activate.disabled=false;activate.textContent=fr?'Réessayer la 3D':'Retry 3D';power();
 };
 let lastDraw=null;
 const cpuSamples=[],frameSamples=[];
 function sample(list,value){list.push(value);if(list.length>120)list.shift();}
 function stats(list){if(!list.length)return null;const sorted=[...list].sort((a,b)=>a-b);return {samples:list.length,median:sorted[Math.floor(sorted.length/2)],p95:sorted[Math.ceil(sorted.length*.95)-1]};}
 let draws=0,skipped=0;
 panel.oculusMotionStats=()=>({cpuMs:stats(cpuSamples),frameIntervalMs:stats(frameSamples),draws,skipped,power:panel.dataset.oculusPower});
 const draw=()=>{
  if(!meshEngine?.isReady()||!visible||document.hidden||suspended)return;
  const now=performance.now(),vibration=speaking?voicePulse:0;
  // Subtle vocal motion keeps the sculpture alive without changing the optical target.
  const values=[x+Math.sin(now*.0061)*vibration*2.2,y+Math.sin(now*.0083+1.4)*vibration*1.35,r+Math.sin(now*.0047)*vibration*.45,m,blink,voicePulse];
  if(lastDraw&&values.every((v,i)=>v===lastDraw[i])){skipped++;return;}
  const start=performance.now();
  if(meshEngine.draw(...values)!==false){lastDraw=values;draws++;sample(cpuSamples,performance.now()-start);}
 };
 const cancel=()=>{if(frame)cancelAnimationFrame(frame);frame=0;last=0;power();};
 const reset=()=>{cancel();x=y=tx=ty=m=tm=voicePulse=0;r=tr=31;draw();};
 function stopBlink(){if(blinkTimer!==null)clearTimeout(blinkTimer);if(blinkGap!==null)clearTimeout(blinkGap);blinkTimer=blinkGap=null;blinkStart=null;blinkRepeat=0;blink=0;}
 function stopIdle(){if(idleTimer!==null)clearTimeout(idleTimer);idleTimer=null;}
 function armBlink(){
  if(!blinkAllowed()){stopBlink();return;}
  if(blinkTimer!==null||blinkStart!==null)return;
  blinkTimer=setTimeout(()=>{blinkTimer=null;if(blinkAllowed()){blinkRepeat=Math.random()<.22?2:1;blinkStart=performance.now();kick();}},2600+Math.random()*4200);
 }
 function armIdle(){
  stopIdle();
  if(!gazeActive())return;
  idleTimer=setTimeout(()=>{
   idleTimer=null;
   if(!gazeActive()||performance.now()-lastPointerAt<1600){armIdle();return;}
   // Small, bounded saccades simulate visual sampling while the pointer is still.
   const angle=Math.random()*Math.PI*2,distance=5+Math.random()*11;
   tx=Math.cos(angle)*distance;ty=Math.sin(angle)*distance*.62;tr=30.5+Math.random()*1.5;tm=0;
   kick();armIdle();
  },2200+Math.random()*2600);
 }
 const settled=()=>Math.abs(tx-x)+Math.abs(ty-y)+Math.abs(tr-r)+Math.abs(tm-m)*20<.07;
 const kick=()=>{if(!frame&&active()){if(!speaking&&blinkStart===null&&settled()){x=tx;y=ty;r=tr;m=tm;draw();power();return;}last=performance.now();frame=requestAnimationFrame(paint);power();}};
 function paint(t){
  if(!active()){stopBlink();reset();return;}
  if(blinkStart!==null){blink=oculusBlinkAt(t-blinkStart);if(t-blinkStart>=230){
   blinkStart=null;blink=0;blinkRepeat--;
   if(blinkRepeat>0)blinkGap=setTimeout(()=>{blinkGap=null;if(blinkAllowed()){blinkStart=performance.now();kick();}else stopBlink();},105+Math.random()*55);
   else armBlink();
  }}
  const elapsed=Math.max(0,t-last);last=t;
  const delta=Math.min(elapsed,100);
  if(elapsed>0)sample(frameSamples,elapsed);
  x=oculusApproach(x,tx,delta,72);y=oculusApproach(y,ty,delta,72);
  r=oculusApproach(r,tr,delta,105);m=oculusApproach(m,tm,delta,280);
  voicePulse=speaking?oculusApproach(voicePulse,voiceLevel(),delta,37):0;
  if(!speaking&&blinkStart===null&&settled()){x=tx;y=ty;r=tr;m=tm;frame=0;last=0;draw();power();return;}
  draw();frame=requestAnimationFrame(paint);
 }
 const sync=()=>{const enabled=!!meshEngine?.isReady()&&!motion.matches&&fine.matches;toggle.hidden=!enabled;toggle.setAttribute('aria-pressed',String(paused));toggle.textContent=paused?(fr?'Animer le regard':'Animate gaze'):(fr?'Immobiliser le regard':'Freeze gaze');if(!blinkAllowed())stopBlink();if(!active())reset();else if(!gazeActive()&&blinkStart===null){reset();kick();}else{draw();if(speaking||blinkStart!==null)kick();}armBlink();armIdle();power();ensureMaster();};
 toggle.addEventListener('click',()=>{paused=!paused;sync();});
 const move=e=>{
  if(!gazeActive()||e.pointerType!=='mouse')return;
  lastPointerAt=performance.now();armIdle();
  const matrix=svg.getScreenCTM();if(!matrix)return;
  const p=svg.createSVGPoint();p.x=e.clientX;p.y=e.clientY;
  let q;try{q=p.matrixTransform(matrix.inverse());}catch{return;}
  const dx=q.x-360,dy=q.y-241,dist=Math.hypot(dx,dy);
  const scale=Math.min(1,234/(dist||1)),X=dx*scale,Y=dy*scale,L=Math.hypot(X,Y,650);
  tx=227*X/L;ty=227*Y/L;
  tr=31+4*Math.max(0,1-dist/220);tm=speaking?1:Math.max(0,Math.min(1,(190-dist)/125));kick();
 };
 const center=()=>{lastPointerAt=0;tx=ty=0;tm=speaking?1:0;tr=31;kick();armIdle();};
 function check(){const next=inView();if(next!==visible){visible=next;sync();}}
 function visibilityChanged(){if(document.hidden)stopVoice();else lastDraw=null;sync();}
 function contextLost(event){event.preventDefault();failed();}
 function pageShown(){suspended=false;visible=inView();attach();sync();}
 function pageHidden(event){
  suspended=true;cleanup();
  state('preview',fr?'Aperçu fixe · 3D sur demande':'Static preview · 3D on request');
  activate.hidden=false;activate.disabled=false;activate.textContent=activateLabel;toggle.hidden=true;
  // A BFCache restore needs one lifecycle hook, not a resident renderer.
  if(event.persisted)window.addEventListener('pageshow',pageShown,{once:true});
 }
 function attach(){
  if(attached)return;
  attached=true;
  window.addEventListener('pointermove',move,{passive:true});
  document.documentElement.addEventListener('pointerleave',center);
  window.addEventListener('blur',center);
  document.addEventListener('visibilitychange',visibilityChanged);
  // Observe the actual eye, not the dialogue beneath it.
  if(typeof IntersectionObserver!=='undefined'){
   observer=new IntersectionObserver(entries=>{
    if(!attached)return;
    const entry=entries[entries.length-1],next=entry.isIntersecting&&entry.intersectionRatio>=.01;
    if(next!==visible){visible=next;sync();}
   },{threshold:.01});observer.observe(svg);
  }else{
   window.addEventListener('scroll',check,{passive:true});
   window.addEventListener('resize',check,{passive:true});
  }
  window.addEventListener('pagehide',pageHidden);
  if(motion.addEventListener){motion.addEventListener('change',sync);fine.addEventListener('change',sync);}
  canvas.addEventListener('webglcontextlost',contextLost);
 }
 function cleanup(){
  attached=false;
  window.removeEventListener('pointermove',move);
  document.documentElement.removeEventListener('pointerleave',center);
  window.removeEventListener('blur',center);
  document.removeEventListener('visibilitychange',visibilityChanged);
  window.removeEventListener('scroll',check);
  window.removeEventListener('resize',check);
  window.removeEventListener('pagehide',pageHidden);
  window.removeEventListener('pageshow',pageShown);
  if(motion.removeEventListener){motion.removeEventListener('change',sync);fine.removeEventListener('change',sync);}
  observer?.disconnect();observer=null;
  canvas.removeEventListener('webglcontextlost',contextLost);
  ++generation;
  const replace=started||!!meshEngine||!!mountController;
  const engine=meshEngine;meshEngine=null;
  started=false;requested=false;
  cancel();stopBlink();stopIdle();stopVoice();
  const controller=mountController;mountController=null;
  try{controller?.abort();}catch(e){console.warn('OCULUS mount cancellation',e);}
  try{engine?.dispose?.();}catch(e){console.warn('OCULUS resource cleanup',e);}
  // A lost context belongs to its canvas. Retry on a fresh canvas, preserving
  // the original attributes and the on-demand preview.
  if(replace){const next=initialCanvas.cloneNode(false);canvas.replaceWith(next);canvas=next;}
  lastDraw=null;x=y=tx=ty=m=tm=voicePulse=0;r=tr=31;paused=false;
  panel.classList.remove('oculus-model-ready');power();
 }
 // ABYSS SIREN: prerecorded local audio, no browser TTS.
 const speakButton=panel.querySelector('[data-oculus-speak]'),status=panel.querySelector('[data-oculus-voice-status]');
 if(speakButton&&status&&typeof Audio==='function'){
  const lang=fr?'fr':'en',idleLabel=speakButton.textContent.trim();
  const base=new URL('../vox/',location.href),audio=new Audio();
  audio.preload='none';
  let clips=new Map(),current=null,context=null,analyser=null,signal=null,epoch=0;
  const show=message=>{status.hidden=false;status.textContent=message;};
  const finish=message=>{
   speaking=false;current=null;tm=0;voicePulse=0;speakButton.textContent=idleLabel;show(message);if(active())kick();else reset();
  };
  const stop=()=>{++epoch;if(current){current=null;audio.pause();audio.removeAttribute('src');audio.load();finish(fr?'Lecture arrêtée.':'Playback stopped.');}};
  voiceLevel=()=>{
   if(!analyser||!signal)return 0;
   analyser.getByteTimeDomainData(signal);
   let sum=0;for(const value of signal){const a=(value-128)/128;sum+=a*a;}
   return Math.min(1,Math.sqrt(sum/signal.length)*3.1);
  };
  const play=async(name,text)=>{
   if(!clips.has(name)||clips.get(name)!==text)return;
   attach();stop();const token=++epoch;
   if(!context){
    try{
     const AC=window.AudioContext||window.webkitAudioContext;
     if(AC){
      context=new AC();analyser=context.createAnalyser();analyser.fftSize=512;
      signal=new Uint8Array(analyser.fftSize);
      const source=context.createMediaElementSource(audio);source.connect(analyser);analyser.connect(context.destination);
     }
    }catch{analyser=null;signal=null;}
   }
   if(context&&context.state==='suspended')try{await context.resume();}catch{}
   if(token!==epoch||document.hidden)return;
   current=name;audio.src=new URL(name,base).href;
   show(text);speakButton.textContent=fr?'Arrêter la voix':'Stop voice';
   try{await audio.play();}catch{if(token===epoch)finish(fr?'Clip vocal indisponible.':'Voice clip unavailable.');}
  };
  audio.addEventListener('playing',()=>{if(current){speaking=true;tm=1;kick();}});
  audio.addEventListener('pause',()=>{speaking=false;tm=0;voicePulse=0;if(active())kick();else reset();});
  audio.addEventListener('ended',()=>{if(current)finish(clips.get(current)||'');});
  audio.addEventListener('error',()=>{if(current)finish(fr?'Clip vocal indisponible.':'Voice clip unavailable.');});
  speakButton.addEventListener('click',()=>{if(current)stop();else{const name=lang+'-greeting-01.mp3';play(name,clips.get(name));}});
  panel.addEventListener('oculus-read',e=>{const d=e.detail;if(d&&typeof d.clip==='string'&&typeof d.text==='string')play(d.clip,d.text);});
  stopVoice=stop;
  async function loadVoice(){
   try{
    const response=await fetch(new URL('manifest.json',base),{credentials:'same-origin'});
    if(!response.ok)throw Error('voice manifest');
    const data=await response.json(),bank=window.OculusGuide.voiceBank()[lang];
    if(data.voice!=='ABYSS SIREN'||!Array.isArray(data.records))throw Error('voice schema');
    for(const entry of data.records){
     if(entry.lang!==lang)continue;
     const pool=bank[entry.kind];
     const expected=lang+'-'+entry.kind+'-'+String(entry.index+1).padStart(2,'0')+'.mp3';
     if(!Array.isArray(pool)||!Number.isInteger(entry.index)||entry.text!==pool[entry.index]||entry.file!==expected||!(/^[a-z]+-[a-z]+-\d{2}\.mp3$/).test(entry.file)||clips.has(entry.file))throw Error('voice mismatch');
     clips.set(entry.file,entry.text);
    }
    if(clips.size!==Object.values(bank).reduce((n,p)=>n+p.length,0))throw Error('incomplete voice bank');
    panel.dataset.oculusVoiceReady='true';speakButton.hidden=false;
    panel.dispatchEvent(new CustomEvent('oculus-voice-ready'));
   }catch{clips.clear();show(fr?'La voix enregistrée est indisponible. Vous pouvez utiliser le guide par écrit.':'The recorded voice is unavailable. You can still use the text guide.');}
  }
  if(media&&!media.open){
   const open=()=>{if(!media.open)return;media.removeEventListener('toggle',open);loadVoice();};
   media.addEventListener('toggle',open);
  }else loadVoice();
 }
 state('preview',fr?'Aperçu fixe · 3D sur demande':'Static preview · 3D on request');
 activate.hidden=false;
 activate.addEventListener('click',()=>{
  if(started)return;
  attach();requested=true;visible=inView();activate.disabled=true;
  state('loading',fr?'Chargement de la sculpture 3D…':'Loading the 3D sculpture…');
  ensureMaster();
 });
 function ensureMaster(){
  if(started||!requested||!visible||document.hidden||suspended)return;
  started=true;
  const token=++generation,controller=new AbortController();mountController=controller;
  import(new URL('../master/oculus-master.js',location.href).href).then(api=>{
   if(token!==generation)return null;
   return api.mount(panel,{signal:controller.signal});
  }).then(result=>{
   if(token!==generation){result?.dispose?.();return;}
   meshEngine=result;
   if(!result?.isReady())throw Error('Master not ready');
   const hadFocus=document.activeElement===activate;
   activate.hidden=true;activate.disabled=false;
   state('master',fr?'Sculpture 3D active':'3D sculpture active');
   if(hadFocus)label?.focus();
   sync();draw();
  }).catch(()=>{if(token===generation)failed();});
 }
 attach();sync();
}

const portalSearch=document.querySelector('.portal-search');
if(portalSearch){
 portalSearch.addEventListener('keydown',event=>{
  if(event.key!=='Escape'||!portalSearch.open)return;
  event.preventDefault();
  portalSearch.open=false;
  portalSearch.querySelector('summary').focus();
 });
 document.addEventListener('pointerdown',event=>{
  if(portalSearch.open&&!portalSearch.contains(event.target))portalSearch.open=false;
 });
}

/* NAVIGATIO progressive enhancement: without JS all five entries remain visible. */
(() => {
 const nav=document.querySelector('#lf-primary-navigation');
 const toggle=document.querySelector('.lf-nav-toggle');
 if(!nav||!toggle)return;
 const media=window.matchMedia('(max-width:760px)');
 const groups=[...nav.querySelectorAll('.lf-nav-group')];
 function closeGroups(){for(const g of groups)g.open=false;}
 function setMenu(open){nav.hidden=!open;toggle.setAttribute('aria-expanded',String(open));if(!open)closeGroups();}
 function sync(){const focused=nav.contains(document.activeElement);const onToggle=document.activeElement===toggle;toggle.hidden=!media.matches;setMenu(!media.matches);if(media.matches&&focused)toggle.focus();else if(!media.matches&&onToggle)nav.querySelector('a')?.focus();}
 toggle.addEventListener('click',()=>setMenu(nav.hidden));
 for(const g of groups)g.addEventListener('toggle',()=>{if(g.open)for(const other of groups)if(other!==g)other.open=false;});
 document.addEventListener('keydown',e=>{
  if(e.key!=='Escape')return;
  const g=groups.find(x=>x.open&&x.contains(document.activeElement));
  if(g){e.preventDefault();g.open=false;g.querySelector('summary').focus();return;}
  if(media.matches&&!nav.hidden&&(nav.contains(document.activeElement)||document.activeElement===toggle)){e.preventDefault();setMenu(false);toggle.focus();}
 });
 document.addEventListener('pointerdown',e=>{if(!nav.contains(e.target)&&!toggle.contains(e.target))closeGroups();});
 if(media.addEventListener)media.addEventListener('change',sync);else media.addListener(sync);
 sync();
})();
