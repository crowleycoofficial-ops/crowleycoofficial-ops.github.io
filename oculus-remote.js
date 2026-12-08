/* PERFECTIO — opt-in, local-first experimental synthesis. Public values only. */
(function(root){
'use strict';
const WORKER='https://lux-ferox-oculus-core.crowleycoofficial.workers.dev';
const SITE_KEY='0x4AAAAAAGjB3C_M5yEM1Mhe';
const LEGACY_SITE='https://crowleycoofficial-ops.github.io';
const TARGET_SITE='https://luxferox.eu';
const WWW_SITE='https://www.luxferox.eu';
const SITE_ORIGINS=Object.freeze([LEGACY_SITE,TARGET_SITE,WWW_SITE]);
const SITE=SITE_ORIGINS.includes(root.location?.origin)?root.location.origin:LEGACY_SITE;
const CANDIDATE='groq-gpt-oss';
const approved=Object.freeze({"lf-not-009-1":{"path":"notes/entropie-information/#part-1","version":"1.0"},"lf-not-009-2":{"path":"notes/entropie-information/#part-2","version":"1.0"},"lf-not-009-3":{"path":"notes/entropie-information/#part-3","version":"1.0"},"lf-not-013-1":{"path":"notes/metrologie-incertitudes/#part-1","version":"1.0"},"lf-not-013-2":{"path":"notes/metrologie-incertitudes/#part-2","version":"1.0"},"lf-not-013-3":{"path":"notes/metrologie-incertitudes/#part-3","version":"1.0"},"lf-not-014-1":{"path":"notes/echantillonnage-repliement/#part-1","version":"1.0"},"lf-not-014-2":{"path":"notes/echantillonnage-repliement/#part-2","version":"1.0"},"lf-not-014-3":{"path":"notes/echantillonnage-repliement/#part-3","version":"1.0"},"lf-not-017-1":{"path":"notes/vecteurs-tests-reproductibilite/#part-1","version":"1.0"},"lf-not-017-2":{"path":"notes/vecteurs-tests-reproductibilite/#part-2","version":"1.0"},"lf-not-017-3":{"path":"notes/vecteurs-tests-reproductibilite/#part-3","version":"1.0"},"lf-not-018-1":{"path":"notes/verification-formelle-distribuee/#part-1","version":"1.0"},"lf-not-018-2":{"path":"notes/verification-formelle-distribuee/#part-2","version":"1.0"},"lf-not-018-3":{"path":"notes/verification-formelle-distribuee/#part-3","version":"1.0"},"lf-not-019-1":{"path":"notes/archives-analyse-quantitative/#part-1","version":"1.0"},"lf-not-019-2":{"path":"notes/archives-analyse-quantitative/#part-2","version":"1.0"},"lf-not-019-3":{"path":"notes/archives-analyse-quantitative/#part-3","version":"1.0"},"lf-not-020-1":{"path":"notes/chronologies-graphes-institutionnels/#part-1","version":"1.0"},"lf-not-020-2":{"path":"notes/chronologies-graphes-institutionnels/#part-2","version":"1.0"},"lf-not-020-3":{"path":"notes/chronologies-graphes-institutionnels/#part-3","version":"1.0"},"lf-not-021-1":{"path":"notes/optique-resolution-instrumentale/#part-1","version":"1.0"},"lf-not-021-2":{"path":"notes/optique-resolution-instrumentale/#part-2","version":"1.0"},"lf-not-021-3":{"path":"notes/optique-resolution-instrumentale/#part-3","version":"1.0"},"lf-not-022-1":{"path":"notes/statistiques-hypotheses-refutabilite/#part-1","version":"1.0"},"lf-not-022-2":{"path":"notes/statistiques-hypotheses-refutabilite/#part-2","version":"1.0"},"lf-not-022-3":{"path":"notes/statistiques-hypotheses-refutabilite/#part-3","version":"1.0"},"lf-not-023-1":{"path":"notes/microscopie-conservation/#part-1","version":"1.0"},"lf-not-023-2":{"path":"notes/microscopie-conservation/#part-2","version":"1.0"},"lf-not-023-3":{"path":"notes/microscopie-conservation/#part-3","version":"1.0"},"lf-not-024-1":{"path":"notes/viscoelasticite-vieillissement/#part-1","version":"1.0"},"lf-not-024-2":{"path":"notes/viscoelasticite-vieillissement/#part-2","version":"1.0"},"lf-not-024-3":{"path":"notes/viscoelasticite-vieillissement/#part-3","version":"1.0"},"lf-not-025-1":{"path":"notes/thermodynamique-information-landauer/#part-1","version":"1.0"},"lf-not-025-2":{"path":"notes/thermodynamique-information-landauer/#part-2","version":"1.0"},"lf-not-025-3":{"path":"notes/thermodynamique-information-landauer/#part-3","version":"1.0"},"lf-not-026-1":{"path":"notes/complexite-energie-calcul/#part-1","version":"1.0"},"lf-not-026-2":{"path":"notes/complexite-energie-calcul/#part-2","version":"1.0"},"lf-not-026-3":{"path":"notes/complexite-energie-calcul/#part-3","version":"1.0"},"lf-not-028-1":{"path":"notes/economie-recherche-industrie/#part-1","version":"1.0"},"lf-not-028-2":{"path":"notes/economie-recherche-industrie/#part-2","version":"1.0"},"lf-not-028-3":{"path":"notes/economie-recherche-industrie/#part-3","version":"1.0"},"lf-not-033-1":{"path":"notes/graphes-systemes-distribues/#part-1","version":"1.0"},"lf-not-033-2":{"path":"notes/graphes-systemes-distribues/#part-2","version":"1.0"},"lf-not-033-3":{"path":"notes/graphes-systemes-distribues/#part-3","version":"1.0"},"lf-not-034-1":{"path":"notes/automates-cellulaires-dynamique/#part-1","version":"1.0"},"lf-not-034-2":{"path":"notes/automates-cellulaires-dynamique/#part-2","version":"1.0"},"lf-not-034-3":{"path":"notes/automates-cellulaires-dynamique/#part-3","version":"1.0"},"lf-not-035-1":{"path":"notes/diffusion-technologique-logistique/#part-1","version":"1.0"},"lf-not-035-2":{"path":"notes/diffusion-technologique-logistique/#part-2","version":"1.0"},"lf-not-035-3":{"path":"notes/diffusion-technologique-logistique/#part-3","version":"1.0"},"lf-not-037-1":{"path":"notes/simulation-optique-refraction/#part-1","version":"1.0"},"lf-not-037-2":{"path":"notes/simulation-optique-refraction/#part-2","version":"1.0"},"lf-not-037-3":{"path":"notes/simulation-optique-refraction/#part-3","version":"1.0"},"lf-not-038-1":{"path":"notes/donnees-synthetiques-validation/#part-1","version":"1.0"},"lf-not-038-2":{"path":"notes/donnees-synthetiques-validation/#part-2","version":"1.0"},"lf-not-038-3":{"path":"notes/donnees-synthetiques-validation/#part-3","version":"1.0"},"lf-not-040-1":{"path":"notes/patrimoine-numerisation-3d/#part-1","version":"1.0"},"lf-not-040-2":{"path":"notes/patrimoine-numerisation-3d/#part-2","version":"1.0"},"lf-not-040-3":{"path":"notes/patrimoine-numerisation-3d/#part-3","version":"1.0"},"lf-not-041-1":{"path":"notes/banc-essai-integrite/#part-1","version":"1.0"},"lf-not-041-2":{"path":"notes/banc-essai-integrite/#part-2","version":"1.0"},"lf-not-041-3":{"path":"notes/banc-essai-integrite/#part-3","version":"1.0"},"lf-not-042-1":{"path":"notes/artefacts-reproductibles/#part-1","version":"1.0"},"lf-not-042-2":{"path":"notes/artefacts-reproductibles/#part-2","version":"1.0"},"lf-not-042-3":{"path":"notes/artefacts-reproductibles/#part-3","version":"1.0"},"lf-not-043-1":{"path":"notes/bibliometrie-distributions/#part-1","version":"1.0"},"lf-not-043-2":{"path":"notes/bibliometrie-distributions/#part-2","version":"1.0"},"lf-not-043-3":{"path":"notes/bibliometrie-distributions/#part-3","version":"1.0"},"lf-not-044-1":{"path":"notes/scientometrie-identifiants/#part-1","version":"1.0"},"lf-not-044-2":{"path":"notes/scientometrie-identifiants/#part-2","version":"1.0"},"lf-not-044-3":{"path":"notes/scientometrie-identifiants/#part-3","version":"1.0"},"lf-not-045-1":{"path":"notes/incertitude-covariance/#part-1","version":"1.0"},"lf-not-045-2":{"path":"notes/incertitude-covariance/#part-2","version":"1.0"},"lf-not-045-3":{"path":"notes/incertitude-covariance/#part-3","version":"1.0"},"lf-not-046-1":{"path":"notes/residus-comparaison-modeles/#part-1","version":"1.0"},"lf-not-046-2":{"path":"notes/residus-comparaison-modeles/#part-2","version":"1.0"},"lf-not-046-3":{"path":"notes/residus-comparaison-modeles/#part-3","version":"1.0"},"lf-not-047-1":{"path":"notes/metrologie-patrimoniale-echelle/#part-1","version":"1.0"},"lf-not-047-2":{"path":"notes/metrologie-patrimoniale-echelle/#part-2","version":"1.0"},"lf-not-047-3":{"path":"notes/metrologie-patrimoniale-echelle/#part-3","version":"1.0"},"lf-not-048-1":{"path":"notes/jumeaux-numeriques-conservation/#part-1","version":"1.0"},"lf-not-048-2":{"path":"notes/jumeaux-numeriques-conservation/#part-2","version":"1.0"},"lf-not-048-3":{"path":"notes/jumeaux-numeriques-conservation/#part-3","version":"1.0"},"lf-not-049-1":{"path":"notes/profilage-comptage-operations/#part-1","version":"1.0"},"lf-not-049-2":{"path":"notes/profilage-comptage-operations/#part-2","version":"1.0"},"lf-not-049-3":{"path":"notes/profilage-comptage-operations/#part-3","version":"1.0"},"lf-not-050-1":{"path":"notes/validation-arithmetique-exacte/#part-1","version":"1.0"},"lf-not-050-2":{"path":"notes/validation-arithmetique-exacte/#part-2","version":"1.0"},"lf-not-050-3":{"path":"notes/validation-arithmetique-exacte/#part-3","version":"1.0"},"lf-not-051-1":{"path":"notes/series-temporelles-publications/#part-1","version":"1.0"},"lf-not-051-2":{"path":"notes/series-temporelles-publications/#part-2","version":"1.0"},"lf-not-051-3":{"path":"notes/series-temporelles-publications/#part-3","version":"1.0"},"lf-not-052-1":{"path":"notes/flux-citations-documentaires/#part-1","version":"1.0"},"lf-not-052-2":{"path":"notes/flux-citations-documentaires/#part-2","version":"1.0"},"lf-not-052-3":{"path":"notes/flux-citations-documentaires/#part-3","version":"1.0"},"lf-not-053-1":{"path":"notes/spectre-discret-son-synthetique/#part-1","version":"1.0"},"lf-not-053-2":{"path":"notes/spectre-discret-son-synthetique/#part-2","version":"1.0"},"lf-not-053-3":{"path":"notes/spectre-discret-son-synthetique/#part-3","version":"1.0"},"lf-not-054-1":{"path":"notes/parseval-validation-spectrale/#part-1","version":"1.0"},"lf-not-054-2":{"path":"notes/parseval-validation-spectrale/#part-2","version":"1.0"},"lf-not-054-3":{"path":"notes/parseval-validation-spectrale/#part-3","version":"1.0"},"lf-not-055-1":{"path":"notes/calibration-virtuelle-mire/#part-1","version":"1.0"},"lf-not-055-2":{"path":"notes/calibration-virtuelle-mire/#part-2","version":"1.0"},"lf-not-055-3":{"path":"notes/calibration-virtuelle-mire/#part-3","version":"1.0"},"lf-not-056-1":{"path":"notes/serie-climatique-conservation/#part-1","version":"1.0"},"lf-not-056-2":{"path":"notes/serie-climatique-conservation/#part-2","version":"1.0"},"lf-not-056-3":{"path":"notes/serie-climatique-conservation/#part-3","version":"1.0"},"lf-not-057-1":{"path":"notes/validation-croisee-regression/#part-1","version":"1.0"},"lf-not-057-2":{"path":"notes/validation-croisee-regression/#part-2","version":"1.0"},"lf-not-057-3":{"path":"notes/validation-croisee-regression/#part-3","version":"1.0"},"lf-not-058-1":{"path":"notes/tracabilite-calcul-artefacts/#part-1","version":"1.0"},"lf-not-058-2":{"path":"notes/tracabilite-calcul-artefacts/#part-2","version":"1.0"},"lf-not-058-3":{"path":"notes/tracabilite-calcul-artefacts/#part-3","version":"1.0"},"lf-not-059-1":{"path":"notes/synthese-bibliometrique-couverture/#part-1","version":"1.0"},"lf-not-059-2":{"path":"notes/synthese-bibliometrique-couverture/#part-2","version":"1.0"},"lf-not-059-3":{"path":"notes/synthese-bibliometrique-couverture/#part-3","version":"1.0"},"lf-not-060-1":{"path":"notes/provenance-relations-documentaires/#part-1","version":"1.0"},"lf-not-060-2":{"path":"notes/provenance-relations-documentaires/#part-2","version":"1.0"},"lf-not-060-3":{"path":"notes/provenance-relations-documentaires/#part-3","version":"1.0"},"lf-not-061-1":{"path":"notes/robustesse-statistique-mediane/#part-1","version":"1.0"},"lf-not-061-2":{"path":"notes/robustesse-statistique-mediane/#part-2","version":"1.0"},"lf-not-061-3":{"path":"notes/robustesse-statistique-mediane/#part-3","version":"1.0"},"lf-not-062-1":{"path":"notes/biais-donnees-manquantes/#part-1","version":"1.0"},"lf-not-062-2":{"path":"notes/biais-donnees-manquantes/#part-2","version":"1.0"},"lf-not-062-3":{"path":"notes/biais-donnees-manquantes/#part-3","version":"1.0"},"lf-not-063-1":{"path":"notes/conservation-integrite-numerique/#part-1","version":"1.0"},"lf-not-063-2":{"path":"notes/conservation-integrite-numerique/#part-2","version":"1.0"},"lf-not-063-3":{"path":"notes/conservation-integrite-numerique/#part-3","version":"1.0"},"lf-not-064-1":{"path":"notes/archivage-scientifique-versions/#part-1","version":"1.0"},"lf-not-064-2":{"path":"notes/archivage-scientifique-versions/#part-2","version":"1.0"},"lf-not-064-3":{"path":"notes/archivage-scientifique-versions/#part-3","version":"1.0"}});
const own=(o,k)=>typeof k==='string'&&Object.hasOwn(o,k);
// Explicit neural mode depends on the displayed raw question, never on local ranking.
 // The Worker alone selects approved evidence and may abstain without contacting Groq.
function eligible(question){
 return typeof question==='string'&&question.trim().length>0&&question.length<=1200;
}
function healthOK(h,mode='documentary'){
 if(mode==='auto')return h?.contract===1&&Array.isArray(h.features)&&h.features.includes('ask-v1')&&h.features.includes('history-v1')&&healthOK(h,'documentary')&&healthOK(h,'general');
 if(h?.service!=='oculus-nexus'||h.remoteConfigured!==true||h.gatewayReady!==true||h.availability!=='configuration-only'||!Array.isArray(h.candidates)||!h.candidates.some(c=>c.id===CANDIDATE&&c.model==='openai/gpt-oss-120b'&&c.state==='configured-unverified'))return false;
 const modes=Array.isArray(h.modes)&&h.modes.every(m=>typeof m==='string')?h.modes:null;
 if(h.contract!==undefined)return h.contract===1&&!!modes&&modes.includes(mode);
 return h.version==='0.6.0'&&mode==='documentary'||h.version==='0.7.0'&&!!modes&&modes.includes(mode);
}
function draftOK(d,lang,site=SITE){
 if(!SITE_ORIGINS.includes(site))return false;
 if(!['fr','en'].includes(lang)||d?.mode!=='draft'||d.status!=='unverified-draft'||d.displayAsVerified!==false||d.candidate!==CANDIDATE||d.audit?.semanticVerification!==false||!Array.isArray(d.sources)||!d.sources.length||d.sources.length>6||!Array.isArray(d.claims)||!d.claims.length||d.claims.length>12)return false;
 const ids=new Set();
 for(const s of d.sources){
  if(!s||!own(approved,s.id)||ids.has(s.id)||s.url!==site+'/'+lang+'/'+approved[s.id].path||s.version!==approved[s.id].version||s.status!=='editorial-synthesis'||typeof s.limits!=='string'||!s.limits.trim()||s.limits.length>700||typeof s.title!=='string'||!s.title.trim()||s.title.length>200)return false;
  ids.add(s.id);
 }
 return d.claims.every(c=>c&&typeof c.text==='string'&&c.text.trim()&&c.text.length<=1000&&Array.isArray(c.citations)&&c.citations.length>0&&c.citations.length<=6&&c.citations.every(id=>ids.has(id)));
}
function generalOK(d){
 return d?.mode==='general'&&d.status==='model-generated'&&d.displayAsVerified===false&&d.candidate===CANDIDATE&&typeof d.answer==='string'&&d.answer.trim().length>0&&d.answer.length<=14000&&typeof d.truncated==='boolean'&&!Object.hasOwn(d,'sources')&&!Object.hasOwn(d,'claims');
}
async function boundedJSON(res,max){
 if(!res.body)throw Error('response');
 const reader=res.body.getReader(), chunks=[];let n=0;
 try{for(;;){const {done,value}=await reader.read();if(done)break;n+=value.length;if(n>max)throw Error('oversize');chunks.push(value);}}
 finally{try{await reader.cancel();}catch{}reader.releaseLock();}
 const buf=new Uint8Array(n);let off=0;for(const x of chunks){buf.set(x,off);off+=x.length;}
 return JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(buf));
}
const knownReasons=new Set(['insufficient-evidence','abstention','quota','disabled','provider-disabled','prompt-budget','upstream-unavailable','challenge','invalid-request','consent-or-model','content-type','unknown-evidence','invalid-evidence','invalid-source','context-too-large','not-found','method','origin','unavailable']);
const diagnosticCodes=new Set(['server-request','server-preparation','server-identity','identity-missing','server-challenge','server-quota','quota-http','quota-format','quota-settlement','provider-cooldown','provider-network','provider-format','provider-model','provider-references','turnstile-missing-input-secret','turnstile-invalid-input-secret','turnstile-missing-input-response','turnstile-invalid-input-response','turnstile-bad-request','turnstile-timeout-or-duplicate','turnstile-internal-error','turnstile-rejected','turnstile-hostname-mismatch','turnstile-action-mismatch']);
function failure(reason,stage,http){
 return {mode:'local',reason,stage,...(Number.isInteger(http)&&http>=100&&http<=599?{http}:{})};
}
// Session memory stays in RAM, and is transmitted only after explicit opt-in.
function rememberHistory(history,question,answer){
 const q=String(question??'').trim().slice(0,140),a=String(answer??'').trim().slice(0,160);
 return q&&a?[...history,{question:q,answer:a}].slice(-2):history;
}
function validHistory(history){
 return Array.isArray(history)&&history.length<=2&&history.every(t=>t&&typeof t==='object'&&Object.keys(t).length===2&&typeof t.question==='string'&&t.question.trim()&&typeof t.answer==='string'&&t.answer.trim())&&history.reduce((n,t)=>n+t.question.length+t.answer.length,0)<=600;
}
function literalMatch(d,i){
 const a=Array.isArray(d?.audit?.claims)?d.audit.claims.find(x=>x?.index===i):null;
 return a?.allReferencesPresent===true&&a.verbatim===true;
}
// A disposable signal composition for browsers without AbortSignal.any/timeout.
function deadline(signal,ms){
 const ctrl=new AbortController();
 const cancel=()=>ctrl.abort(signal?.reason);
 if(signal?.aborted)cancel();else signal?.addEventListener('abort',cancel,{once:true});
 const timer=setTimeout(()=>ctrl.abort(new DOMException('Deadline exceeded','TimeoutError')),ms);
 return {signal:ctrl.signal,dispose(){clearTimeout(timer);signal?.removeEventListener('abort',cancel);}};
}
async function withDeadline(signal,ms,work){
 const d=deadline(signal,ms);
 try{return await work(d.signal);}finally{d.dispose();}
}
// Deliberately limited Markdown: text and DOM nodes only, no raw HTML, URLs or images.
// Recognize tables only with a valid header and delimiter row, bounded dimensions.
function renderMarkdown(target,text){
 const doc=target.ownerDocument;
 const addInline=(el,line,breaks=false)=>{
  const pattern=breaks?/(?:\\?<br\s*\/?>|`[^`\n]+`|\*\*[^*\n]+\*\*|\*[^*\n]+\*)/gi:/(`[^`\n]+`|\*\*[^*\n]+\*\*|\*[^*\n]+\*)/g;
  let start=0;
  for(const m of line.matchAll(pattern)){
   el.append(doc.createTextNode(line.slice(start,m.index)));
   const v=m[0];
   if(breaks&&/^\\?<br\s*\/?>$/i.test(v)){el.append(doc.createElement('br'));start=m.index+v.length;continue;}
   const tag=v.startsWith('`')?'code':v.startsWith('**')?'strong':'em',n=doc.createElement(tag),cut=tag==='strong'?2:1;
   n.textContent=v.slice(cut,-cut);el.append(n);start=m.index+v.length;
  }
  el.append(doc.createTextNode(line.slice(start)));
 };
 const cells=line=>{
  const s=line.trim().replace(/^\\\|/,'|');
  if(!s.startsWith('|'))return null;
  let part='',lastDelimiter=false;const out=[];
  for(let i=1;i<s.length;i++){
   const ch=s[i];
   if(ch==='\\'&&s[i+1]==='|'){part+='|';i++;lastDelimiter=false;}
   else if(ch==='|'){out.push(part.trim());part='';lastDelimiter=true;}
   else{part+=ch;lastDelimiter=false;}
  }
  if(!lastDelimiter)out.push(part.trim());
  return out.length>=2&&out.length<=8?out:null;
 };
 const lines=String(text).replace(/\r\n?/g,'\n').split('\n');
 let list=null,code=null,paragraph=null;
 for(let i=0;i<lines.length;i++){
  const line=lines[i];
  if(/^\s*```/.test(line)){
   if(code){code=null;}else{const pre=doc.createElement('pre');code=doc.createElement('code');pre.append(code);target.append(pre);}
   list=paragraph=null;continue;
  }
  if(code){code.append(doc.createTextNode(line+'\n'));continue;}
  if(!line.trim()){list=paragraph=null;continue;}
  const head=cells(line),sep=head&&i+1<lines.length?cells(lines[i+1]):null;
  if(head&&sep&&sep.length===head.length&&sep.every(s=>/^:?-{3,}:?$/.test(s))){
   const wrap=doc.createElement('div'),table=doc.createElement('table'),thead=doc.createElement('thead'),tbody=doc.createElement('tbody');
   wrap.className='oculus-table-scroll';table.className='oculus-answer-table';
   const row=(parent,values,header)=>{
    const tr=doc.createElement('tr');
    values.forEach((v,j)=>{const cell=doc.createElement(header?'th':'td');if(header)cell.scope='col';
     const a=sep[j];if(a.startsWith(':')&&a.endsWith(':'))cell.className='oculus-table-center';else if(a.endsWith(':'))cell.className='oculus-table-right';
     addInline(cell,v,true);tr.append(cell);
    });parent.append(tr);
   };
   row(thead,head,true);i++;
   for(let count=0;count<40&&i+1<lines.length;count++){
    const next=cells(lines[i+1]);if(!next||next.length!==head.length)break;
    i++;row(tbody,next,false);
   }
   table.append(thead,tbody);wrap.append(table);target.append(wrap);list=paragraph=null;continue;
  }
  const heading=line.match(/^#{1,6}\s+(.+)$/);
  const bullet=line.match(/^\s*(?:([-*+])|(\d{1,4})\.)\s+(.+)$/);
  if(heading){const h=doc.createElement('h4');addInline(h,heading[1]);target.append(h);list=paragraph=null;continue;}
  if(bullet){const tag=bullet[2]?'ol':'ul';if(!list||list.localName!==tag){list=doc.createElement(tag);target.append(list);}const li=doc.createElement('li');addInline(li,bullet[3]);list.append(li);paragraph=null;continue;}
  list=null;
  if(!paragraph){paragraph=doc.createElement('p');target.append(paragraph);}else paragraph.append(doc.createTextNode('\n'));
  addInline(paragraph,line);
 }
}
async function requestDraft(question,lang,{signal=new AbortController().signal,fetcher=fetch,challenge,progress=()=>{},mode='documentary',history=[]}={}){
 if(!['documentary','general','auto'].includes(mode)||!validHistory(history)||mode!=='auto'&&history.length||!eligible(question)||!['fr','en'].includes(lang)||typeof challenge!=='function')return failure('invalid-request','input');
 const opts={credentials:'omit',cache:'no-store',redirect:'error',referrerPolicy:'no-referrer'};
 let stage='health',http;
 const advance=value=>{stage=value;http=undefined;progress(value);};
 try{
  advance('health');
  const h=await withDeadline(signal,5000,async sig=>{
   const res=await fetcher(WORKER+'/health',{...opts,signal:sig});
   http=res.status;if(!res.ok)return {error:'health-http'};
   try{return {data:await boundedJSON(res,8192)};}catch(e){if(sig.aborted)throw sig.reason;return {error:'health-format'};}
  });
  if(h.error)return failure(h.error,stage,http);
  const health=h.data;
  if(['general','auto'].includes(mode)&&healthOK(health,'documentary')&&!healthOK(health,mode))return failure('mode-unavailable',stage,http);
  if(!healthOK(health,mode))return failure('inactive',stage,http);
  if(signal.aborted)return failure('cancelled',stage);
  advance('challenge');
  let token;try{token=await challenge(signal);}catch(e){
   const reason=signal.aborted?'cancelled':['turnstile-load','turnstile-load-timeout','turnstile-error','turnstile-timeout','turnstile-expired','turnstile-unsupported','turnstile-render'].includes(e?.challengeReason)?e.challengeReason:'challenge';
   const code=typeof e?.challengeCode==='string'&&/^\d{6}$/.test(e.challengeCode)?e.challengeCode:null;
   return {...failure(reason,stage),...(code?{code}:{})};
  }
  if(signal.aborted)return failure('cancelled',stage);
  if(typeof token!=='string'||!token.length||token.length>2048)return failure('challenge',stage);
  advance(mode==='auto'?'ask':mode==='general'?'general':'draft');
  const received=await withDeadline(signal,20000,async sig=>{
   const response=await fetcher(WORKER+(mode==='auto'?'/v1/ask':mode==='general'?'/v1/general':'/v1/draft'),{...opts,method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({question,lang,consent:true,candidate:CANDIDATE,turnstile:token,...(mode==='auto'&&history.length?{history}:{})}),signal:sig});
   http=response.status;
   try{return {ok:response.ok,data:await boundedJSON(response,65536)};}
   catch(e){if(sig.aborted)throw sig.reason;return {error:response.ok?'draft-format':'draft-http'};}
  });
  if(received.error)return failure(received.error,stage,http);
  const data=received.data;
  if(data?.mode==='local'&&knownReasons.has(data.reason)){
   const code=typeof data.diagnostic==='string'&&(diagnosticCodes.has(data.diagnostic)||/^(provider|turnstile)-http-[1-5][0-9]{2}$/.test(data.diagnostic))?data.diagnostic:null;
   return {...failure(data.reason,stage,http),...(code?{diagnostic:code}:{})};
  }
  if(!received.ok)return failure('draft-http',stage,http);
  if(!(mode==='auto'?(generalOK(data)||draftOK(data,lang)):mode==='general'?generalOK(data):draftOK(data,lang)))return failure(['draft','general'].includes(data?.mode)?'draft-rejected':'unavailable',stage,http);
  advance('received');
  return data;
 }catch(e){return failure(signal?.aborted?'cancelled':e?.name==='TimeoutError'?'timeout':'network',stage,http);}
}
const api={eligible,healthOK,draftOK,generalOK,rememberHistory,validHistory,literalMatch,renderMarkdown,deadline,requestDraft,WORKER,SITE_KEY};
if(typeof module!=='undefined'&&module.exports){module.exports=api;return;}
let loadPromise;
function challengeError(reason,code){
 const e=Error(reason);e.challengeReason=reason;
 if(typeof code==='string'&&/^\d{6}$/.test(code))e.challengeCode=code;
 return e;
}
function loadTurnstile(){
 // Cloudflare ready() throws error 3857 when api.js is loaded async/defer.
 // Use the documented explicit onload callback instead; load only on consent.
 if(root.turnstile?.render)return Promise.resolve(root.turnstile);
 if(!loadPromise)loadPromise=new Promise((resolve,reject)=>{
  let script,settled=false;
  const callback='oculusTurnstileOnload';
  const finish=(ok,value)=>{
   if(settled)return;settled=true;clearTimeout(timer);
   if(root[callback]===onload)delete root[callback];
   if(!ok)script?.remove();
   ok?resolve(value):reject(value);
  };
  const timer=setTimeout(()=>finish(false,challengeError('turnstile-load-timeout')),15000);
  const onload=()=>{if(typeof root.turnstile?.render==='function')finish(true,root.turnstile);else finish(false,challengeError('turnstile-load'));};
  root[callback]=onload;
  script=document.createElement('script');
  script.src='https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit&onload='+callback;
  script.async=true;
  script.onerror=()=>finish(false,challengeError('turnstile-load'));
  document.head.append(script);
 }).catch(e=>{loadPromise=null;throw e;});
 return loadPromise;
}
function mount(el,lang){
 const box=el.querySelector('[data-oculus-remote]');if(!box)return null;
 const fr=lang==='fr',tr=(a,b)=>fr?a:b,btn=box.querySelector('[data-remote-run]'),generalBtn=box.querySelector('[data-remote-general]'),preview=box.querySelector('[data-remote-question]'),status=box.querySelector('[data-remote-status]'),result=box.querySelector('[data-remote-result]'),host=box.querySelector('[data-remote-challenge]');
 const readBtn=box.querySelector('[data-remote-read]'),voiceStatus=box.querySelector('[data-remote-voice-status]');
 let spoken='',utterance=null;
 const stopVoice=()=>{if(utterance){utterance=null;root.speechSynthesis?.cancel();}if(readBtn)readBtn.textContent=tr('Écouter la réponse neuronale','Listen to neural answer');};
 readBtn?.addEventListener('click',()=>{
  if(utterance){stopVoice();return;}
  if(!spoken||!root.speechSynthesis||!root.SpeechSynthesisUtterance)return;
  const voice=root.speechSynthesis.getVoices().find(v=>v.localService===true&&v.lang.toLowerCase().startsWith(lang));
  if(!voice){if(voiceStatus)voiceStatus.textContent=tr('Aucune voix locale compatible. Aucun texte envoyé à un service vocal.','No compatible local voice. No text sent to a voice service.');return;}
  const u=new root.SpeechSynthesisUtterance(spoken);u.voice=voice;u.lang=voice.lang;utterance=u;
  u.onend=u.onerror=()=>{if(utterance===u){utterance=null;readBtn.textContent=tr('Écouter la réponse neuronale','Listen to neural answer');}};
  readBtn.textContent=tr('Arrêter la lecture','Stop reading');root.speechSynthesis.speak(u);
 });
 const autoBtn=box.querySelector('[data-remote-auto]'),memory=box.querySelector('[data-remote-memory]'),memoryPreview=box.querySelector('[data-remote-history-preview]');
 let history=[];
 const updateMemory=()=>{if(memoryPreview){memoryPreview.hidden=!memory?.checked||!history.length;memoryPreview.textContent=history.map(t=>t.question+'\n'+t.answer).join('\n\n');}};
 function clearMemory(){history=[];if(memory)memory.checked=false;updateMemory();}
 memory?.addEventListener('change',()=>{if(!memory.checked)history=[];updateMemory();});
 el.querySelector('[data-oculus-clear]')?.addEventListener('click',clearMemory);
 let question=null,controller=null,widget=null,epoch=0;const attempted=new Set();
 const updateButtons=()=>{btn.disabled=!!controller||attempted.has('documentary');if(generalBtn)generalBtn.disabled=!!controller||attempted.has('general');if(autoBtn)autoBtn.disabled=!!controller||attempted.has('auto');if(memory)memory.disabled=!!controller;};
 const remove=()=>{if(widget!==null){try{root.turnstile?.remove(widget);}catch{}widget=null;}host.replaceChildren();};
 function reset(){const debug=box.querySelector('[data-remote-debug]');if(debug){debug.hidden=true;debug.open=false;debug.querySelector('code').textContent='';}stopVoice();spoken='';if(readBtn)readBtn.hidden=true;if(voiceStatus)voiceStatus.textContent='';epoch++;controller?.abort();controller=null;remove();question=null;box.hidden=true;preview.textContent='';status.textContent='';result.replaceChildren();attempted.clear();updateButtons();}
 function offer(raw){if(raw===question&&!box.hidden)return;reset();if(root.OculusProof?.match(raw)||!eligible(raw))return;question=raw;preview.textContent=raw;box.hidden=false;}
 async function token(signal){
  const turnstile=await loadTurnstile();if(signal.aborted)throw Error('cancelled');
  return new Promise((resolve,reject)=>{
   let settled=false;const finish=(ok,val)=>{if(settled)return;settled=true;clearTimeout(timer);signal.removeEventListener('abort',cancel);ok?resolve(val):reject(val);};
   const cancel=()=>finish(false,Error('cancelled'));
   const fail=(reason,code)=>finish(false,challengeError(reason,code));
   const timer=setTimeout(()=>fail('turnstile-timeout'),90000);
   signal.addEventListener('abort',cancel,{once:true});
   try{
    widget=turnstile.render(host,{sitekey:SITE_KEY,action:'oculus',theme:'auto',appearance:'interaction-only',execution:'render',size:'flexible',language:fr?'fr':'en',retry:'never','refresh-expired':'never','refresh-timeout':'never',
     callback:t=>finish(true,t),
     'error-callback':code=>{fail('turnstile-error',String(code));return true;},
     'expired-callback':()=>fail('turnstile-expired'),
     'timeout-callback':()=>fail('turnstile-timeout'),
     'unsupported-callback':()=>fail('turnstile-unsupported'),
     'before-interactive-callback':()=>{if(!signal.aborted)status.textContent=tr('2/3 · Coche la case Cloudflare ci-dessous.','2/3 · Complete the Cloudflare checkbox below.');}
    });
   }catch{fail('turnstile-render');}
  });
 }
 function render(d){
  spoken=(d.mode==='general'?d.answer:d.claims.map(c=>c.text).join('\n')).slice(0,14000);if(readBtn)readBtn.hidden=!(root.speechSynthesis&&root.SpeechSynthesisUtterance);
  if(d.mode==='general'){
   const label=document.createElement('p');label.textContent=tr('GPT-OSS-120B · connaissances générales','GPT-OSS-120B · general knowledge');result.append(label);
   const body=document.createElement('div');body.className='oculus-general-answer';renderMarkdown(body,d.answer);result.append(body);
   if(d.truncated){const end=document.createElement('p');end.textContent=tr('Réponse limitée par le budget de génération.','Response limited by generation budget.');result.append(end);}return;
  }
  const label=document.createElement('p');label.textContent=tr('Synthèse expérimentale GPT-OSS-120B · références contrôlées, exactitude scientifique non vérifiée.','Experimental GPT-OSS-120B synthesis · references checked, scientific accuracy unverified.');result.append(label);
  const list=document.createElement('ol');for(const [i,c] of d.claims.entries()){const li=document.createElement('li');li.textContent=c.text+' ['+c.citations.join(', ')+']';const note=document.createElement('small');note.textContent=' · '+(literalMatch(d,i)?tr('Correspondance littérale signalée par le serveur','Literal match reported by server'):tr('Correspondance littérale non établie','Literal match not established'));li.append(note);list.append(li);}result.append(list);
  const heading=document.createElement('h4');heading.textContent=tr('Sources et limites','Sources and limitations');result.append(heading);
  for(const s of d.sources){const p=document.createElement('p'),a=document.createElement('a');a.href=s.url;a.textContent=s.id+' · '+s.title+' · v'+s.version;p.append(a,document.createTextNode(' — '+s.limits));result.append(p);}
 }
 async function run(mode){
  if(!question||controller||attempted.has(mode))return;
  attempted.add(mode);const debug=box.querySelector('[data-remote-debug]');if(debug){debug.hidden=true;debug.open=false;debug.querySelector('code').textContent='';}stopVoice();spoken='';if(readBtn)readBtn.hidden=true;if(voiceStatus)voiceStatus.textContent='';
  const id=++epoch,q=question;controller=new AbortController();const signal=controller.signal;updateButtons();result.replaceChildren();status.textContent=tr('Vérification de la passerelle…','Checking gateway…');
  const stages={
   health:tr('1/3 · Vérification de la passerelle…','1/3 · Checking gateway…'),
   challenge:tr('2/3 · Validation Turnstile…','2/3 · Turnstile verification…'),
   draft:tr('3/3 · Synthèse documentaire en cours…','3/3 · Documentary synthesis…'),
   general:tr('3/3 · Interrogation générale de GPT-OSS-120B…','3/3 · GPT-OSS-120B general inference…'),
   ask:tr('3/3 · Sélection des connaissances et réponse…','3/3 · Selecting knowledge and answering…'),
   received:mode!=='documentary'?tr('Réponse reçue.','Response received.'):tr('Réponse reçue et références contrôlées.','Response received and references checked.')
  };
  const data=await requestDraft(q,lang,{signal,mode,history:mode==='auto'&&memory?.checked?history:[],challenge:token,progress:s=>{if(id===epoch)status.textContent=stages[s]||'';}});
  if(id!==epoch||signal.aborted)return;
  remove();controller=null;updateButtons();
  if((data.mode==='draft'||data.mode==='general')&&root.OculusProof?.blocked(data)){status.textContent=tr('Réponse écartée : attribution historique contestée ou référence exclue.','Response withheld: disputed historical attribution or excluded reference.');return;}
  if(data.mode==='draft'||data.mode==='general'){if(mode==='auto'&&memory?.checked){history=rememberHistory(history,q,data.mode==='general'?data.answer:data.claims.map(c=>c.text).join(' '));updateMemory();}render(data);status.textContent=tr('Réponse disponible.','Answer available.');}
  else {
   const messages={
    'insufficient-evidence':tr('Aucune source pertinente pour une synthèse documentaire. Le mode général ne vérifie pas les sources.','No relevant source for a documentary synthesis. General mode does not verify sources.'),
    'mode-unavailable':tr('Ce mode n’est pas encore déployé sur la passerelle.','This mode is not yet deployed on the gateway.'),
    'abstention':tr('Le modèle ne peut pas étayer une synthèse avec les sources disponibles.','The model cannot substantiate a synthesis with the available sources.'),
    'quota':tr('Quota gratuit atteint. Aucun nouvel appel automatique.','Free quota reached. No automatic retry.'),
    'inactive':tr('Passerelle inactive ou politique de gratuité expirée.','Gateway inactive or free-tier policy expired.'),
    'disabled':tr('Passerelle désactivée.','Gateway disabled.'),
    'provider-disabled':tr('Fournisseur non autorisé par la configuration.','Provider not authorized by configuration.'),
    'prompt-budget':tr('Question et sources dépassent le budget autorisé.','Question and sources exceed the allowed budget.'),
    'upstream-unavailable':tr('Fournisseur neuronal indisponible.','Neural provider unavailable.'),
    'challenge':tr('Vérification de sécurité non validée.','Security check not validated.'),
    'turnstile-load':tr('Impossible de charger le script Cloudflare.','Cloudflare script could not load.'),
    'turnstile-load-timeout':tr('Le script Cloudflare ne devient pas prêt.','Cloudflare script did not become ready.'),
    'turnstile-error':tr('Cloudflare a signalé une erreur de validation.','Cloudflare reported a verification error.'),
    'turnstile-timeout':tr('La validation Cloudflare a expiré.','Cloudflare verification timed out.'),
    'turnstile-expired':tr('Le jeton de validation a expiré.','Verification token expired.'),
    'turnstile-unsupported':tr('Navigateur non pris en charge par Cloudflare.','Browser not supported by Cloudflare.'),
    'turnstile-render':tr('Impossible d’afficher le contrôle Cloudflare.','Cloudflare widget could not render.'),
    'health-http':tr('Le diagnostic HTTP de la passerelle est refusé.','Gateway health HTTP request refused.'),
    'health-format':tr('Le diagnostic ne contient pas le JSON attendu.','Gateway health did not return expected JSON.'),
    'draft-http':tr('Le Worker a refusé la requête HTTP.','Worker refused the HTTP request.'),
    'draft-format':tr('La réponse reçue ne contient pas le JSON attendu.','Received response did not contain expected JSON.'),
    'draft-rejected':tr('Une synthèse a été reçue mais rejetée par le contrôle des références.','A synthesis was received but rejected by reference validation.'),
    'network':tr('Échec réseau, CORS ou navigateur.','Network, CORS or browser failure.'),
    'timeout':tr('Délai de réponse dépassé.','Response timed out.')
   };
   const detail={
    'server-request':tr('Requête non lisible par le serveur.','Server could not read the request.'),
    'server-preparation':tr('Erreur de préparation du modèle.','Model preparation error.'),
    'server-identity':tr('Erreur de calcul de l’identifiant de quota.','Quota identity error.'),
    'identity-missing':tr('Identifiant réseau Cloudflare absent.','Cloudflare client IP missing.'),
    'turnstile-invalid-input-secret':tr('Clé secrète Turnstile invalide ou expirée.','Invalid or expired Turnstile secret.'),
    'turnstile-missing-input-secret':tr('Clé secrète Turnstile absente.','Turnstile secret missing.'),
    'turnstile-invalid-input-response':tr('Jeton Turnstile refusé.','Turnstile token rejected.'),
    'turnstile-missing-input-response':tr('Jeton Turnstile absent.','Turnstile token missing.'),
    'turnstile-timeout-or-duplicate':tr('Jeton Turnstile expiré ou déjà utilisé.','Turnstile token expired or already used.'),
    'turnstile-bad-request':tr('Requête Siteverify incorrecte.','Malformed Siteverify request.'),
    'turnstile-internal-error':tr('Erreur interne Siteverify.','Siteverify internal error.'),
    'turnstile-hostname-mismatch':tr('Domaine du jeton Turnstile incorrect.','Turnstile token hostname mismatch.'),
    'turnstile-action-mismatch':tr('Action du jeton Turnstile incorrecte.','Turnstile token action mismatch.'),
    'turnstile-rejected':tr('Jeton refusé sans motif reconnu.','Token refused without a known reason.'),
    'server-challenge':tr('Échec de la vérification Turnstile côté serveur.','Server-side Turnstile verification failed.'),
    'server-quota':tr('Stockage des quotas indisponible.','Quota storage unavailable.'),
    'quota-http':tr('Le service de quotas a refusé la réservation.','Quota service rejected reservation.'),
    'quota-format':tr('Réponse invalide du service de quotas.','Quota service returned invalid response.'),
    'provider-cooldown':tr('Fournisseur temporairement suspendu après un échec.','Provider temporarily paused after failure.'),
    'provider-network':tr('Connexion au fournisseur impossible.','Provider connection failed.'),
    'provider-format':tr('Réponse du fournisseur invalide ou incomplète.','Provider response invalid or incomplete.'),
    'provider-model':tr('Le fournisseur a renvoyé un autre modèle.','Provider returned a different model.'),
    'provider-references':tr('Références neuronales invalides.','Invalid neural references.')
   };
   const diagnosticText=(detail[data.diagnostic]||(data.diagnostic?.startsWith('provider-http-')?tr('Le fournisseur a refusé la requête.','Provider rejected request.'):null)||(data.diagnostic?.startsWith('turnstile-http-')?tr('Siteverify a refusé la requête HTTP.','Siteverify rejected the HTTP request.'):null)||messages[data.reason]||tr('Mode neuronal indisponible.','Neural mode unavailable.'));
   status.textContent=diagnosticText+' '+tr('La recherche documentaire locale reste accessible.','Local documentary search remains available.');
   const debug=box.querySelector('[data-remote-debug]');if(debug){debug.hidden=false;debug.querySelector('code').textContent='['+(data.stage||'unknown')+' / '+data.reason+(data.http?' / HTTP '+data.http:'')+(data.code?' / '+data.code:'')+(data.diagnostic?' / '+data.diagnostic:'')+']';}
  }
  // One explicit attempt per mode and displayed question; no automatic retry.
 }
 btn.addEventListener('click',()=>run('documentary'));
 generalBtn?.addEventListener('click',()=>run('general'));
 autoBtn?.addEventListener('click',()=>run('auto'));
 return {reset,offer};
}
root.OculusRemote={...api,mount};
})(typeof globalThis!=='undefined'?globalThis:this);
