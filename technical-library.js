/* Independent technical library. No external model requests or browser credentials. */
(async function(){
'use strict';
const el=document.querySelector('[data-technical-library]'); if(!el)return;
const fr=document.documentElement.lang==='fr',tr=(a,b)=>fr?a:b,$=s=>el.querySelector(s);
const root=new URL(el.dataset.root,location.href);
const more=$('[data-library-more]'),status=$('[data-library-status]'), list=$('[data-library-results]'), query=$('#lf-library-query');
const panel=$('[data-document-panel]'), title=$('[data-document-title]'), pageStatus=$('[data-document-status]'), pageQuery=$('#lf-page-query'), pageList=$('[data-page-results]');
const batch=$('#lf-files'),batchList=$('[data-batch-results]'),batchStatus=$('[data-batch-status]'),batchExport=$('[data-batch-export]');
const pageSize=24;
let records=[],selected=null,selection=0,localBatch=[],batchGeneration=0,ready=false,limit=pageSize;
const hex=/^[a-f0-9]{64}$/;
function node(tag,text){const n=document.createElement(tag);if(text!==undefined)n.textContent=text;return n;}
function link(text,url){const a=node('a',text);a.href=url;return a;}
function norm(s){return String(s||'').normalize('NFD').replace(/\p{M}/gu,'').toLowerCase();}
async function digest(buf){return [...new Uint8Array(await crypto.subtle.digest('SHA-256',buf))].map(x=>x.toString(16).padStart(2,'0')).join('');}
async function verified(url,hash){
 const r=await fetch(url,{credentials:'same-origin',cache:'no-cache'});if(!r.ok)throw Error('HTTP');
 const b=await r.arrayBuffer();if(!hex.test(hash)||await digest(b)!==hash)throw Error('SHA-256');
 return JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(b));
}
function pdf(r,p){return new URL(r.sha256+'/original.pdf'+(p?'#page='+p:''),root).href;}
function render(){
 if(!list)return;
 const terms=norm(query.value).trim().split(/\s+/).filter(Boolean);
 const matches=records.filter(r=>r.records.some(m=>terms.every(t=>norm(Object.values(m).join(' ')).includes(t))));
 list.replaceChildren();
 for(const r of matches.slice(0,limit)){
  const a=node('article');a.className='card';a.append(node('h3',r.records[0].title));
  for(const m of r.records){a.append(node('p',[m.title,m.author,m.edition,m.version,m.date,m.language].filter(Boolean).join(' · ')));
   if(m.provenance)a.append(node('p',tr('Provenance : ','Source: ')+m.provenance));
   if(m.license)a.append(node('p',tr('Licence : ','License: ')+m.license));}
  a.append(node('p',(r.page_count??'?')+tr(' pages PDF · ',' PDF pages · ')+(r.bytes/1048576).toFixed(2)+' MiB'));
  const trace=node('details');trace.append(node('summary',tr('Empreinte du PDF','PDF checksum')),node('p','SHA-256: '+r.sha256));trace.style.overflowWrap='anywhere';a.append(trace);
  a.append(link(tr('Ouvrir le PDF original ↗','Open original PDF ↗'),pdf(r)),node('span',' · '));
  const b=node('button',tr('Index des pages','Page index'));b.type='button';b.addEventListener('click',()=>openDoc(r));a.append(b);list.append(a);
 }
 if(!matches.length)list.append(node('p',tr('Aucun PDF correspondant.','No matching PDF.')));
 more.hidden=matches.length<=limit;
}
function renderPages(){
 pageList.replaceChildren();if(!selected)return;
 const q=norm(pageQuery.value).trim();
 const pages=selected.data.pages.filter(p=>!q||norm(p.text).includes(q));
 pageStatus.textContent=pages.length+tr(' pages correspondantes · pagination physique',' matching pages · physical pagination');
 for(const p of pages.slice(0,200)){
  const li=node('li');
  li.append(link('PDF p. '+p.page,pdf(selected.record,p.page)),node('span',' · '+p.method+' · '+p.status));
  pageList.append(li);
 }
 if(pages.length>200)pageStatus.textContent+=tr(' · 200 affichées',' · 200 displayed');
}
async function openDoc(r){
 const id=++selection;selected=null;panel.hidden=false;title.textContent=r.records[0].title;
 pageList.replaceChildren();pageQuery.value='';pageQuery.disabled=true;pageStatus.textContent=tr('Vérification de l’index…','Verifying index…');
 try{
  const data=await verified(new URL(r.sha256+'/pages.json',root),r.pages_sha256);
  if(id!==selection)return;
  if(data.sha256!==r.sha256||data.schema_version!=='1.0'||!Array.isArray(data.pages))throw Error('Invalid index');
  if(data.status!=='indexed'){pageStatus.textContent=tr('Extraction indisponible. Le PDF original reste accessible.','Extraction unavailable. Original PDF remains accessible.');return;}
  if(data.pages.length!==r.page_count||data.pages.some((p,i)=>p.page!==i+1||typeof p.text!=='string'))throw Error('Invalid pages');
  selected={record:r,data};pageQuery.disabled=false;renderPages();
 }catch(e){if(id===selection)pageStatus.textContent=tr('Index indisponible ou intégrité échouée.','Index unavailable or integrity check failed.');}
}
query?.addEventListener('input',()=>{limit=pageSize;render();});
pageQuery?.addEventListener('input',renderPages);
more?.addEventListener('click',()=>{const previous=limit;limit+=pageSize;render();list.children[previous]?.querySelector('a')?.focus();});
batch?.addEventListener('change',async()=>{
 const id=++batchGeneration;localBatch=[];batchExport.disabled=true;batchList.replaceChildren();
 batchStatus.textContent=tr('Calcul local des empreintes…','Computing local hashes…');
 const seen=new Set(records.map(r=>r.sha256));
 const files=[...batch.files];
 for(const f of files){
  if(id!==batchGeneration)return;
  if(!/\.pdf$/i.test(f.name)){batchList.append(node('li',f.name+' — not PDF'));continue;}
  if(f.size>25*1048576){batchList.append(node('li',f.name+' — '+tr('trop volumineux pour GitHub Web','too large for GitHub Web')));continue;}
  try{
   const bytes=await f.arrayBuffer();if(id!==batchGeneration)return;
   if(!new TextDecoder().decode(bytes.slice(0,1024)).includes('%PDF-'))throw Error('PDF');
   const hash=await digest(bytes);if(id!==batchGeneration)return;
   const duplicate=seen.has(hash);seen.add(hash);
   localBatch.push({name:f.name,bytes:f.size,sha256:hash,duplicate});
   batchList.append(node('li',f.name+' · '+hash.slice(0,16)+'… · '+(duplicate?tr('doublon','duplicate'):ready?tr('nouveau','new'):tr('index non vérifié','index unverified'))));
  }catch(e){batchList.append(node('li',f.name+' — '+tr('échec de validation','validation failed')));}
 }
 if(id!==batchGeneration)return;
 batchStatus.textContent=localBatch.length+tr(' PDF vérifiés localement. Aucun fichier envoyé.',' PDFs checked locally. No files uploaded.');
 batchExport.disabled=!localBatch.length;
});
batchExport?.addEventListener('click',()=>{
 const b=new Blob([JSON.stringify({schema_version:'1.0',records:localBatch},null,2)],{type:'application/json'});
 const url=URL.createObjectURL(b),a=node('a');a.href=url;a.download='lux-ferox-batch-manifest.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
});
try{
 const r=await fetch(el.dataset.manifest,{credentials:'same-origin',cache:'no-cache'});if(!r.ok)throw Error('HTTP');
 const manifest=await r.json(),entry=manifest.files.find(x=>x.path==='technical-library/index.json');
 const payload=await verified(new URL('index.json',root),entry.sha256);
 if(payload.schema_version!=='1.0'||!Array.isArray(payload.entries)||payload.entries.some(r=>!hex.test(r.sha256)||!hex.test(r.pages_sha256)||!Array.isArray(r.records)||!r.records.length))throw Error('Schema');
 records=payload.entries;ready=true;if(status)status.textContent=payload.originals+tr(' PDF distincts · ',' distinct PDFs · ')+payload.source_files+tr(' notices · index vérifié',' records · index verified');render();
}catch(e){if(status)status.textContent=tr('Index indisponible ou non vérifié.','Index unavailable or not verified.');if(query)query.disabled=true;}
})();
