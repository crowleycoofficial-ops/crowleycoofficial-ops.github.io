/* OCULUS INTERLOCUTOR: local bibliographic guide, not a generative model. */
(function(root){
 'use strict';
 const norm=s=>String(s||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/œ/g,'oe').replace(/æ/g,'ae');
 const words=s=>(norm(s).match(/[a-z0-9]+/g)||[]).filter(x=>x.length>2);
 const stop=new Set('quel quels quelle quelles sont est ses les des dans sur une avec peux peut savoir parle parler moi nous vous ouvrage ouvrages livre livres catalogue publications book books title titles disponibles disponible recensés recenses liste list published publies about what which available tell show the and for from are can'.split(' '));
 const routes=[
  {path:'books/',fr:'Catalogue des ouvrages',en:'Book catalogue',terms:'catalogue ouvrages livres books publications editions'},
  {path:'library/',fr:'Bibliothèque',en:'Library',terms:'bibliotheque library archives documentation documents'},
  {path:'craft/',fr:'Ateliers et réalisations',en:'Workshops and portfolio',terms:'artisanat craft atelier ateliers workshop workshops portfolio realisations'},
  {path:'notes/',fr:'Notes éditoriales',en:'Editorial notes',terms:'notes articles editorial'},
  {path:'ai/',fr:'Interface documentaire',en:'Documentary interface',terms:'intelligence artificielle artificial intelligence assistant informatique interface'}
 ];
 function catalogue(payload,lang){
  if(!Array.isArray(payload.books))throw Error('Catalogue invalid');
  return payload.books.map(b=>{
   const title=b.title?.[lang];
   if(typeof title!=='string'||!title||!/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(b.slug))throw Error('Record invalid');
   return {title,path:'books/'+b.slug+'/'};
  });
 }
 function answer(records,q,lang){
  const fr=lang==='fr',t=norm(q),all=words(t),terms=all.filter(x=>!stop.has(x));
  const result=(text,links=[])=>({text,links});
  const found=records.map(b=>({b,n:terms.filter(x=>words(b.title).includes(x)||words(b.path).includes(x)).length})).filter(x=>x.n>0).sort((a,b)=>b.n-a.n);
  if(found.length){
   const links=found.filter(x=>x.n===found[0].n).slice(0,4).map(x=>x.b);
   return result(fr?'Notices bibliographiques correspondantes. Consultez les fiches pour les informations éditoriales.':'Matching bibliographic records. Open the records for publication information.',links);
  }
  if(/\b(livres?|ouvrages?|catalogue|books?|titles?|publications?)\b/.test(t)&&!terms.length)
   return result(fr?'Voici les ouvrages recensés dans le catalogue.':'Here are the books listed in the catalogue.',records);
  const links=routes.filter(r=>all.some(x=>r.terms.split(' ').includes(x))).map(r=>({title:r[lang],path:r.path}));
  if(links.length)return result(fr?'Voici les rubriques correspondantes du portail.':'Here are the matching portal sections.',links);
  return result(fr?'Je ne trouve pas de correspondance dans les titres ou les rubriques. Je suis un guide de navigation, pas un modèle conversationnel.':'No matching title or section found. I am a navigation guide, not a conversational model.');
 }
 const api={catalogue,answer};
 if(typeof module!=='undefined'&&module.exports){module.exports=api;return;}
 root.OculusGuide=api;
 async function mount(el){
  const fr=document.documentElement.lang==='fr',lang=fr?'fr':'en';
  const form=el.querySelector('[data-oculus-form]'),input=form.querySelector('input'),submit=form.querySelector('button'),state=el.querySelector('[data-oculus-guide-state]'),out=el.querySelector('[data-oculus-answer]'),read=el.querySelector('[data-oculus-read-answer]');
  const tr=(a,b)=>fr?a:b;
  let records,last=null;
  try{
   const [c,m]=await Promise.all([fetch(el.dataset.catalogue,{credentials:'same-origin'}),fetch(el.dataset.manifest,{credentials:'same-origin'})]);
   if(!c.ok||!m.ok)throw Error('HTTP');
   const bytes=await c.arrayBuffer(),manifest=await m.json(),record=manifest.files.find(x=>x.path==='catalogue.json');
   if(!record||record.bytes!==bytes.byteLength||!root.crypto?.subtle)throw Error('Integrity unavailable');
   const hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),b=>b.toString(16).padStart(2,'0')).join('');
   if(hash!==record.sha256)throw Error('Integrity mismatch');
   records=catalogue(JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(bytes)),lang);
   state.textContent=tr('Catalogue vérifié · guide local','Catalogue verified · local guide');
   submit.disabled=false;
  }catch{state.textContent=tr('Catalogue indisponible ou intégrité non vérifiée. Les liens directs restent accessibles.','Catalogue unavailable or integrity not verified. Direct links remain available.');return;}
  form.addEventListener('submit',event=>{
   event.preventDefault();const q=input.value.trim();if(!q)return;
   last=answer(records,q,lang);out.replaceChildren();
   const p=document.createElement('p');p.textContent=last.text;out.append(p);
   if(last.links.length){const ul=document.createElement('ul');for(const r of last.links){const li=document.createElement('li'),a=document.createElement('a');a.textContent=r.title;a.href=r.path;li.append(a);ul.append(li);}out.append(ul);}
   read.hidden=typeof root.SpeechSynthesisUtterance!=='function'||!root.speechSynthesis;
  });
  read.addEventListener('click',()=>{
   if(!last)return;
   const panel=el.closest('[data-oculus]');
   panel.dispatchEvent(new CustomEvent('oculus-read',{detail:{text:last.text+' '+last.links.map(x=>x.title).join('. ')}}));
  });
 }
 for(const el of document.querySelectorAll('[data-oculus-dialogue]'))mount(el);
})(typeof globalThis!=='undefined'?globalThis:this);
