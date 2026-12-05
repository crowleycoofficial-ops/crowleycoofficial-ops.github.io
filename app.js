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


// OCULUS II: damped local gaze, no storage, telemetry or camera.
for(const panel of document.querySelectorAll('[data-oculus]')){
 const svg=panel.querySelector('svg'),iris=panel.querySelector('[data-oculus-iris]'),pupil=panel.querySelector('[data-oculus-pupil]'),toggle=panel.querySelector('[data-oculus-toggle]');
 if(!svg||!iris||!pupil||!toggle||!svg.createSVGPoint)continue;
 const motion=window.matchMedia('(prefers-reduced-motion: reduce)');
 const fine=window.matchMedia('(hover: hover) and (pointer: fine)');
 const fr=document.documentElement.lang==='fr';
 let paused=false,frame=0,last=0,x=0,y=0,r=31,tx=0,ty=0,tr=31;
 const draw=()=>{iris.setAttribute('transform','translate('+x.toFixed(2)+' '+y.toFixed(2)+')');pupil.setAttribute('r',r.toFixed(2));};
 const reset=()=>{if(frame)cancelAnimationFrame(frame);frame=0;last=0;x=y=tx=ty=0;r=tr=31;draw();};
 const paint=t=>{
  const delta=last?Math.min(t-last,50):16;last=t;
  const gain=1-Math.exp(-delta/72);
  x+=(tx-x)*gain;y+=(ty-y)*gain;r+=(tr-r)*gain*.72;
  if(Math.abs(tx-x)+Math.abs(ty-y)+Math.abs(tr-r)<.07){x=tx;y=ty;r=tr;frame=0;last=0;draw();return;}
  draw();frame=requestAnimationFrame(paint);
 };
 const sync=()=>{const enabled=!motion.matches&&fine.matches;toggle.hidden=!enabled;toggle.setAttribute('aria-pressed',String(paused));toggle.textContent=paused?(fr?'Animer le regard':'Animate gaze'):(fr?'Immobiliser le regard':'Freeze gaze');if(!enabled||paused)reset();};
 toggle.addEventListener('click',()=>{paused=!paused;sync();});
 const move=e=>{
  if(paused||motion.matches||!fine.matches||e.pointerType!=='mouse'||document.hidden)return;
  const matrix=svg.getScreenCTM();if(!matrix)return;
  const p=svg.createSVGPoint();p.x=e.clientX;p.y=e.clientY;
  let q;try{q=p.matrixTransform(matrix.inverse());}catch{return;}
  const dx=q.x-360,dy=q.y-241,dist=Math.hypot(dx,dy);
  const amplitude=Math.min(53,dist*.19);
  tx=dist?dx/dist*amplitude:0;ty=dist?dy/dist*amplitude*.47:0;
  // Symbolic focus response, not a sensor or actual light measurement.
  tr=31+4*Math.max(0,1-dist/220);
  if(!frame)frame=requestAnimationFrame(paint);
 };
 window.addEventListener('pointermove',move,{passive:true});
 document.documentElement.addEventListener('pointerleave',reset);
 window.addEventListener('blur',reset);
 document.addEventListener('visibilitychange',()=>{if(document.hidden)reset();});
 if(motion.addEventListener){motion.addEventListener('change',sync);fine.addEventListener('change',sync);}
 sync();
}
