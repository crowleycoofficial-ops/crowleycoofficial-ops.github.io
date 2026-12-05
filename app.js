'use strict';
const filter=document.querySelector('[data-filter]');
if(filter){const cards=[...document.querySelectorAll('.section .card')];filter.addEventListener('input',()=>{const q=filter.value.toLocaleLowerCase().trim();for(const card of cards){card.hidden=!card.textContent.toLocaleLowerCase().includes(q);}});}

const normalize=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLocaleLowerCase().trim();
for(const scope of document.querySelectorAll('[data-discovery]')){
 const q=scope.querySelector('[data-query]'),t=scope.querySelector('[data-trade-filter]'),r=scope.querySelector('[data-region-filter]'),count=scope.querySelector('[data-count]');
 const rows=[...scope.querySelectorAll('.discovery-record')], indexed=rows.map(el=>[el,normalize(el.textContent)]);
 const update=()=>{const terms=normalize(q.value).split(/\s+/).filter(Boolean);let n=0;for(const [el,body] of indexed){el.hidden=!(terms.every(term=>body.includes(term))&&(!t.value||el.dataset.trade===t.value)&&(!r||!r.value||el.dataset.region===r.value));if(!el.hidden)n++;}count.textContent=n+(document.documentElement.lang==='fr'?' résultats':' results'); for(const marker of document.querySelectorAll('.atlas-points [data-place]')){const target=document.getElementById(marker.dataset.place);marker.hidden=Boolean(target&&target.hidden);}};
 scope.addEventListener('input',update);scope.addEventListener('change',update);
 const reset=scope.querySelector('[data-reset]');if(reset)reset.addEventListener('click',()=>{q.value='';t.value='';if(r)r.value='';update();q.focus();});
 for(const a of document.querySelectorAll('.atlas-points a'))a.addEventListener('click',()=>{q.value='';t.value='';if(r)r.value='';update();});
 update();
}

for(const scope of document.querySelectorAll('[data-resource-search]')){
 const q=scope.querySelector('[data-resource-query]'),k=scope.querySelector('[data-resource-kind]'),count=scope.querySelector('[data-resource-count]');
 const rows=[...scope.querySelectorAll('.discovery-record')].map(e=>[e,normalize(e.textContent)]);
 const update=()=>{let n=0;const words=normalize(q.value).split(/\s+/).filter(Boolean);for(const [e,t] of rows){e.hidden=!((!k.value||e.dataset.kind===k.value)&&words.every(w=>t.includes(w)));if(!e.hidden)n++;}count.textContent=n+(document.documentElement.lang==='fr'?' résultats':' results');};
 q.addEventListener('input',update);k.addEventListener('change',update);
 scope.querySelector('[data-resource-reset]').addEventListener('click',()=>{q.value='';k.value='';update();q.focus();});update();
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
 const input=scope.querySelector('[data-portfolio-query]'),count=scope.querySelector('[data-portfolio-count]');
 const records=[...scope.querySelectorAll('[data-portfolio-record]')].map(e=>[e,normalize(e.textContent)]);
 const update=()=>{let n=0;const words=normalize(input.value).split(/\s+/).filter(Boolean);for(const [e,t] of records){e.hidden=!words.every(w=>t.includes(w));if(!e.hidden)n++;}count.textContent=n+(document.documentElement.lang==='fr'?' photographies':' photographs');};
 input.addEventListener('input',update);update();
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
for(const panel of document.querySelectorAll('[data-oculus]')){
 const svg=panel.querySelector('svg'),iris=panel.querySelector('[data-oculus-iris]'),pupil=panel.querySelector('[data-oculus-pupil]'),toggle=panel.querySelector('[data-oculus-toggle]');
 const globe=panel.querySelector('[data-oculus-globe]'),upper=panel.querySelector('[data-oculus-upper]'),lower=panel.querySelector('[data-oculus-lower]'),cyber=panel.querySelector('[data-oculus-cyber]');
 if(!svg||!iris||!pupil||!toggle||!globe||!upper||!lower||!cyber||!svg.createSVGPoint)continue;
 const motion=window.matchMedia('(prefers-reduced-motion: reduce)'),fine=window.matchMedia('(hover: hover) and (pointer: fine)');
 const engine=window.Oculus3D?.mount(panel);
 const fr=document.documentElement.lang==='fr';
 let paused=false,visible=true,frame=0,last=0,timer=0,blinkStart=-1,x=0,y=0,r=31,m=0,tx=0,ty=0,tr=31,tm=0,speaking=false,voicePulse=0;
 const active=()=>!paused&&!motion.matches&&fine.matches&&visible&&!document.hidden;
 const draw=(blink=0,micro=0)=>{
  if(engine)engine.draw(x,y,r+micro,m,blink,voicePulse);
  const gx=x*.30,gy=y*.30;
  globe.setAttribute('transform','translate('+gx.toFixed(2)+' '+gy.toFixed(2)+') rotate('+(-x*.095).toFixed(2)+' 360 241)');
  // Foreshortening approximates globe rotation, not a physical 3D model.
  iris.setAttribute('transform','translate('+(x-gx).toFixed(2)+' '+(y-gy).toFixed(2)+') translate(360 241) scale('+(1-Math.abs(x)*.0027).toFixed(3)+' '+(1-Math.abs(y)*.003).toFixed(3)+') translate(-360 -241)');
  pupil.setAttribute('r',(r+micro).toFixed(2));cyber.setAttribute('opacity',m.toFixed(3));
  const top1=125+117*blink,top2=124+118*blink,bot1=342-100*blink,bot2=338-96*blink;
  upper.setAttribute('d','M157 242C248 '+top1.toFixed(2)+' 460 '+top2.toFixed(2)+' 563 242L563 104H157Z');
  lower.setAttribute('d','M157 242C256 '+bot1.toFixed(2)+' 462 '+bot2.toFixed(2)+' 563 242L563 368H157Z');
 };
 const cancel=()=>{if(frame)cancelAnimationFrame(frame);if(timer)clearTimeout(timer);frame=timer=0;last=0;blinkStart=-1;};
 const reset=()=>{cancel();x=y=tx=ty=m=tm=voicePulse=0;r=tr=31;draw();};
 const kick=()=>{if(!frame&&active())frame=requestAnimationFrame(paint);};
 const schedule=()=>{if(timer)clearTimeout(timer);timer=0;if(active())timer=setTimeout(()=>{timer=0;if(active()){blinkStart=performance.now();kick();}},3200+Math.random()*4900);};
 function paint(t){
  if(!active()){reset();return;}
  const delta=last?Math.min(t-last,50):16;last=t;
  const gain=1-Math.exp(-delta/72);
  x+=(tx-x)*gain;y+=(ty-y)*gain;r+=(tr-r)*gain*.72;m+=(tm-m)*gain*.28;
  voicePulse=speaking ? .45+.22*Math.sin(t*.012)+.15*Math.sin(t*.019) : 0;
  let blink=0,micro=0;
  if(blinkStart>=0){
   const elapsed=Math.max(0,t-blinkStart);
   if(elapsed<120)blink=Math.sin(elapsed/120*Math.PI/2);
   else if(elapsed<300)blink=Math.cos((elapsed-120)/180*Math.PI/2);
   if(elapsed<500)micro=-1.25*Math.sin(elapsed/500*Math.PI);
   else{blinkStart=-1;schedule();}
  }
  if(!speaking&&blinkStart<0&&Math.abs(tx-x)+Math.abs(ty-y)+Math.abs(tr-r)+Math.abs(tm-m)*20<.07){x=tx;y=ty;r=tr;m=tm;frame=0;last=0;draw();return;}
  draw(blink,micro);frame=requestAnimationFrame(paint);
 }
 const sync=()=>{const enabled=!motion.matches&&fine.matches;toggle.hidden=!enabled;toggle.setAttribute('aria-pressed',String(paused));toggle.textContent=paused?(fr?'Animer le regard':'Animate gaze'):(fr?'Immobiliser le regard':'Freeze gaze');if(!active())reset();else schedule();};
 toggle.addEventListener('click',()=>{paused=!paused;sync();});
 const move=e=>{
  if(!active()||e.pointerType!=='mouse')return;
  const matrix=svg.getScreenCTM();if(!matrix)return;
  const p=svg.createSVGPoint();p.x=e.clientX;p.y=e.clientY;
  let q;try{q=p.matrixTransform(matrix.inverse());}catch{return;}
  const dx=q.x-360,dy=q.y-241,dist=Math.hypot(dx,dy),amplitude=Math.min(53,dist*.19);
  if(window.Oculus3D){[tx,ty]=window.Oculus3D.aim(dx,dy);}else{tx=dist?dx/dist*amplitude:0;ty=dist?dy/dist*amplitude*.47:0;}
  tr=31+4*Math.max(0,1-dist/220);tm=speaking?1:Math.max(0,Math.min(1,(190-dist)/125));kick();
 };
 const center=()=>{tx=ty=0;tm=speaking?1:0;tr=31;kick();};
 window.addEventListener('pointermove',move,{passive:true});
 document.documentElement.addEventListener('pointerleave',center);
 window.addEventListener('blur',center);
 document.addEventListener('visibilitychange',sync);
 if(typeof IntersectionObserver!=='undefined')new IntersectionObserver(entries=>{visible=entries[0].isIntersecting;sync();},{threshold:.01}).observe(panel);
 if(motion.addEventListener){motion.addEventListener('change',sync);fine.addEventListener('change',sync);}
 // Speech synthesis is opt-in. No microphone, no prompts, no audio capture.
 const speakButton=panel.querySelector('[data-oculus-speak]'),status=panel.querySelector('[data-oculus-voice-status]');
 if(speakButton&&status&&'speechSynthesis' in window&&'SpeechSynthesisUtterance' in window){
  const synth=window.speechSynthesis;
  let utterance=null;
  const idleLabel=fr?'Écouter OCULUS':'Listen to OCULUS';
  const finish=(message)=>{
   speaking=false;utterance=null;tm=0;voicePulse=0;speakButton.textContent=idleLabel;status.hidden=false;status.textContent=message;kick();
  };
  const stop=()=>{if(!utterance)return;const old=utterance;utterance=null;old.onend=null;old.onerror=null;old.onstart=null;synth.cancel();finish(fr?'Lecture arrêtée.':'Speech stopped.');};
  speakButton.hidden=false;
  const welcome=fr?'Bienvenue dans Lux Ferox. Ici convergent les sciences, les arts, la recherche et les techniques. Explorez la bibliothèque, les ateliers et le laboratoire numérique.':'Welcome to Lux Ferox. Science, art, research and craftsmanship converge here. Explore the library, the workshops and the digital laboratory.';
  const speak=message=>{
   if(utterance)stop();
   const lang=fr?'fr-FR':'en-US';
   const u=new SpeechSynthesisUtterance(message);u.lang=lang;u.rate=.88;u.pitch=.86;
   const voices=synth.getVoices().filter(v=>v.lang.toLowerCase().startsWith(lang.slice(0,2)));
   const local=voices.find(v=>v.localService&&v.lang.toLowerCase()===lang.toLowerCase())||voices.find(v=>v.localService);
   if(local)u.voice=local;else if(voices.length)u.voice=voices[0];
   utterance=u;
   status.hidden=false;status.textContent=message;speakButton.textContent=fr?'Arrêter la voix':'Stop voice';
   u.onstart=()=>{if(utterance===u){speaking=true;tm=1;kick();}};
   u.onend=()=>{if(utterance===u)finish(message);};
   u.onerror=()=>{if(utterance===u)finish(fr?'Synthèse vocale indisponible sur cet appareil.':'Speech synthesis unavailable on this device.');};
   try{synth.speak(u);}catch{finish(fr?'Synthèse vocale indisponible.':'Speech synthesis unavailable.');}
  };
  speakButton.addEventListener('click',()=>{if(utterance)stop();else speak(welcome);});
  panel.addEventListener('oculus-read',e=>{if(typeof e.detail?.text==='string'&&e.detail.text.length<=2000)speak(e.detail.text);});
  window.addEventListener('pagehide',stop);
  document.addEventListener('visibilitychange',()=>{if(document.hidden)stop();});
 }
 sync();
}
