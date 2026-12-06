/* PERFECTIO — opt-in, local-first experimental synthesis. Public values only. */
(function(root){
'use strict';
const WORKER='https://lux-ferox-oculus-core.crowleycoofficial.workers.dev';
const SITE_KEY='0x4AAAAAAGjB3C_M5yEM1Mhe';
const SITE='https://crowleycoofficial-ops.github.io';
const CANDIDATE='groq-gpt-oss';
const approved=Object.freeze({"lf-not-009-1":{"path":"notes/entropie-information/#part-1","version":"1.0"},"lf-not-009-2":{"path":"notes/entropie-information/#part-2","version":"1.0"},"lf-not-009-3":{"path":"notes/entropie-information/#part-3","version":"1.0"},"lf-not-013-1":{"path":"notes/metrologie-incertitudes/#part-1","version":"1.0"},"lf-not-013-2":{"path":"notes/metrologie-incertitudes/#part-2","version":"1.0"},"lf-not-013-3":{"path":"notes/metrologie-incertitudes/#part-3","version":"1.0"},"lf-not-014-1":{"path":"notes/echantillonnage-repliement/#part-1","version":"1.0"},"lf-not-014-2":{"path":"notes/echantillonnage-repliement/#part-2","version":"1.0"},"lf-not-014-3":{"path":"notes/echantillonnage-repliement/#part-3","version":"1.0"},"lf-not-017-1":{"path":"notes/vecteurs-tests-reproductibilite/#part-1","version":"1.0"},"lf-not-017-2":{"path":"notes/vecteurs-tests-reproductibilite/#part-2","version":"1.0"},"lf-not-017-3":{"path":"notes/vecteurs-tests-reproductibilite/#part-3","version":"1.0"},"lf-not-018-1":{"path":"notes/verification-formelle-distribuee/#part-1","version":"1.0"},"lf-not-018-2":{"path":"notes/verification-formelle-distribuee/#part-2","version":"1.0"},"lf-not-018-3":{"path":"notes/verification-formelle-distribuee/#part-3","version":"1.0"},"lf-not-019-1":{"path":"notes/archives-analyse-quantitative/#part-1","version":"1.0"},"lf-not-019-2":{"path":"notes/archives-analyse-quantitative/#part-2","version":"1.0"},"lf-not-019-3":{"path":"notes/archives-analyse-quantitative/#part-3","version":"1.0"},"lf-not-020-1":{"path":"notes/chronologies-graphes-institutionnels/#part-1","version":"1.0"},"lf-not-020-2":{"path":"notes/chronologies-graphes-institutionnels/#part-2","version":"1.0"},"lf-not-020-3":{"path":"notes/chronologies-graphes-institutionnels/#part-3","version":"1.0"},"lf-not-021-1":{"path":"notes/optique-resolution-instrumentale/#part-1","version":"1.0"},"lf-not-021-2":{"path":"notes/optique-resolution-instrumentale/#part-2","version":"1.0"},"lf-not-021-3":{"path":"notes/optique-resolution-instrumentale/#part-3","version":"1.0"},"lf-not-022-1":{"path":"notes/statistiques-hypotheses-refutabilite/#part-1","version":"1.0"},"lf-not-022-2":{"path":"notes/statistiques-hypotheses-refutabilite/#part-2","version":"1.0"},"lf-not-022-3":{"path":"notes/statistiques-hypotheses-refutabilite/#part-3","version":"1.0"},"lf-not-023-1":{"path":"notes/microscopie-conservation/#part-1","version":"1.0"},"lf-not-023-2":{"path":"notes/microscopie-conservation/#part-2","version":"1.0"},"lf-not-023-3":{"path":"notes/microscopie-conservation/#part-3","version":"1.0"},"lf-not-024-1":{"path":"notes/viscoelasticite-vieillissement/#part-1","version":"1.0"},"lf-not-024-2":{"path":"notes/viscoelasticite-vieillissement/#part-2","version":"1.0"},"lf-not-024-3":{"path":"notes/viscoelasticite-vieillissement/#part-3","version":"1.0"},"lf-not-025-1":{"path":"notes/thermodynamique-information-landauer/#part-1","version":"1.0"},"lf-not-025-2":{"path":"notes/thermodynamique-information-landauer/#part-2","version":"1.0"},"lf-not-025-3":{"path":"notes/thermodynamique-information-landauer/#part-3","version":"1.0"},"lf-not-026-1":{"path":"notes/complexite-energie-calcul/#part-1","version":"1.0"},"lf-not-026-2":{"path":"notes/complexite-energie-calcul/#part-2","version":"1.0"},"lf-not-026-3":{"path":"notes/complexite-energie-calcul/#part-3","version":"1.0"},"lf-not-028-1":{"path":"notes/economie-recherche-industrie/#part-1","version":"1.0"},"lf-not-028-2":{"path":"notes/economie-recherche-industrie/#part-2","version":"1.0"},"lf-not-028-3":{"path":"notes/economie-recherche-industrie/#part-3","version":"1.0"},"lf-not-033-1":{"path":"notes/graphes-systemes-distribues/#part-1","version":"1.0"},"lf-not-033-2":{"path":"notes/graphes-systemes-distribues/#part-2","version":"1.0"},"lf-not-033-3":{"path":"notes/graphes-systemes-distribues/#part-3","version":"1.0"},"lf-not-034-1":{"path":"notes/automates-cellulaires-dynamique/#part-1","version":"1.0"},"lf-not-034-2":{"path":"notes/automates-cellulaires-dynamique/#part-2","version":"1.0"},"lf-not-034-3":{"path":"notes/automates-cellulaires-dynamique/#part-3","version":"1.0"},"lf-not-035-1":{"path":"notes/diffusion-technologique-logistique/#part-1","version":"1.0"},"lf-not-035-2":{"path":"notes/diffusion-technologique-logistique/#part-2","version":"1.0"},"lf-not-035-3":{"path":"notes/diffusion-technologique-logistique/#part-3","version":"1.0"},"lf-not-037-1":{"path":"notes/simulation-optique-refraction/#part-1","version":"1.0"},"lf-not-037-2":{"path":"notes/simulation-optique-refraction/#part-2","version":"1.0"},"lf-not-037-3":{"path":"notes/simulation-optique-refraction/#part-3","version":"1.0"},"lf-not-038-1":{"path":"notes/donnees-synthetiques-validation/#part-1","version":"1.0"},"lf-not-038-2":{"path":"notes/donnees-synthetiques-validation/#part-2","version":"1.0"},"lf-not-038-3":{"path":"notes/donnees-synthetiques-validation/#part-3","version":"1.0"},"lf-not-040-1":{"path":"notes/patrimoine-numerisation-3d/#part-1","version":"1.0"},"lf-not-040-2":{"path":"notes/patrimoine-numerisation-3d/#part-2","version":"1.0"},"lf-not-040-3":{"path":"notes/patrimoine-numerisation-3d/#part-3","version":"1.0"},"lf-not-041-1":{"path":"notes/banc-essai-integrite/#part-1","version":"1.0"},"lf-not-041-2":{"path":"notes/banc-essai-integrite/#part-2","version":"1.0"},"lf-not-041-3":{"path":"notes/banc-essai-integrite/#part-3","version":"1.0"},"lf-not-042-1":{"path":"notes/artefacts-reproductibles/#part-1","version":"1.0"},"lf-not-042-2":{"path":"notes/artefacts-reproductibles/#part-2","version":"1.0"},"lf-not-042-3":{"path":"notes/artefacts-reproductibles/#part-3","version":"1.0"},"lf-not-043-1":{"path":"notes/bibliometrie-distributions/#part-1","version":"1.0"},"lf-not-043-2":{"path":"notes/bibliometrie-distributions/#part-2","version":"1.0"},"lf-not-043-3":{"path":"notes/bibliometrie-distributions/#part-3","version":"1.0"},"lf-not-044-1":{"path":"notes/scientometrie-identifiants/#part-1","version":"1.0"},"lf-not-044-2":{"path":"notes/scientometrie-identifiants/#part-2","version":"1.0"},"lf-not-044-3":{"path":"notes/scientometrie-identifiants/#part-3","version":"1.0"},"lf-not-045-1":{"path":"notes/incertitude-covariance/#part-1","version":"1.0"},"lf-not-045-2":{"path":"notes/incertitude-covariance/#part-2","version":"1.0"},"lf-not-045-3":{"path":"notes/incertitude-covariance/#part-3","version":"1.0"},"lf-not-046-1":{"path":"notes/residus-comparaison-modeles/#part-1","version":"1.0"},"lf-not-046-2":{"path":"notes/residus-comparaison-modeles/#part-2","version":"1.0"},"lf-not-046-3":{"path":"notes/residus-comparaison-modeles/#part-3","version":"1.0"},"lf-not-047-1":{"path":"notes/metrologie-patrimoniale-echelle/#part-1","version":"1.0"},"lf-not-047-2":{"path":"notes/metrologie-patrimoniale-echelle/#part-2","version":"1.0"},"lf-not-047-3":{"path":"notes/metrologie-patrimoniale-echelle/#part-3","version":"1.0"},"lf-not-048-1":{"path":"notes/jumeaux-numeriques-conservation/#part-1","version":"1.0"},"lf-not-048-2":{"path":"notes/jumeaux-numeriques-conservation/#part-2","version":"1.0"},"lf-not-048-3":{"path":"notes/jumeaux-numeriques-conservation/#part-3","version":"1.0"},"lf-not-049-1":{"path":"notes/profilage-comptage-operations/#part-1","version":"1.0"},"lf-not-049-2":{"path":"notes/profilage-comptage-operations/#part-2","version":"1.0"},"lf-not-049-3":{"path":"notes/profilage-comptage-operations/#part-3","version":"1.0"},"lf-not-050-1":{"path":"notes/validation-arithmetique-exacte/#part-1","version":"1.0"},"lf-not-050-2":{"path":"notes/validation-arithmetique-exacte/#part-2","version":"1.0"},"lf-not-050-3":{"path":"notes/validation-arithmetique-exacte/#part-3","version":"1.0"},"lf-not-051-1":{"path":"notes/series-temporelles-publications/#part-1","version":"1.0"},"lf-not-051-2":{"path":"notes/series-temporelles-publications/#part-2","version":"1.0"},"lf-not-051-3":{"path":"notes/series-temporelles-publications/#part-3","version":"1.0"},"lf-not-052-1":{"path":"notes/flux-citations-documentaires/#part-1","version":"1.0"},"lf-not-052-2":{"path":"notes/flux-citations-documentaires/#part-2","version":"1.0"},"lf-not-052-3":{"path":"notes/flux-citations-documentaires/#part-3","version":"1.0"},"lf-not-053-1":{"path":"notes/spectre-discret-son-synthetique/#part-1","version":"1.0"},"lf-not-053-2":{"path":"notes/spectre-discret-son-synthetique/#part-2","version":"1.0"},"lf-not-053-3":{"path":"notes/spectre-discret-son-synthetique/#part-3","version":"1.0"},"lf-not-054-1":{"path":"notes/parseval-validation-spectrale/#part-1","version":"1.0"},"lf-not-054-2":{"path":"notes/parseval-validation-spectrale/#part-2","version":"1.0"},"lf-not-054-3":{"path":"notes/parseval-validation-spectrale/#part-3","version":"1.0"},"lf-not-055-1":{"path":"notes/calibration-virtuelle-mire/#part-1","version":"1.0"},"lf-not-055-2":{"path":"notes/calibration-virtuelle-mire/#part-2","version":"1.0"},"lf-not-055-3":{"path":"notes/calibration-virtuelle-mire/#part-3","version":"1.0"},"lf-not-056-1":{"path":"notes/serie-climatique-conservation/#part-1","version":"1.0"},"lf-not-056-2":{"path":"notes/serie-climatique-conservation/#part-2","version":"1.0"},"lf-not-056-3":{"path":"notes/serie-climatique-conservation/#part-3","version":"1.0"},"lf-not-057-1":{"path":"notes/validation-croisee-regression/#part-1","version":"1.0"},"lf-not-057-2":{"path":"notes/validation-croisee-regression/#part-2","version":"1.0"},"lf-not-057-3":{"path":"notes/validation-croisee-regression/#part-3","version":"1.0"},"lf-not-058-1":{"path":"notes/tracabilite-calcul-artefacts/#part-1","version":"1.0"},"lf-not-058-2":{"path":"notes/tracabilite-calcul-artefacts/#part-2","version":"1.0"},"lf-not-058-3":{"path":"notes/tracabilite-calcul-artefacts/#part-3","version":"1.0"},"lf-not-059-1":{"path":"notes/synthese-bibliometrique-couverture/#part-1","version":"1.0"},"lf-not-059-2":{"path":"notes/synthese-bibliometrique-couverture/#part-2","version":"1.0"},"lf-not-059-3":{"path":"notes/synthese-bibliometrique-couverture/#part-3","version":"1.0"},"lf-not-060-1":{"path":"notes/provenance-relations-documentaires/#part-1","version":"1.0"},"lf-not-060-2":{"path":"notes/provenance-relations-documentaires/#part-2","version":"1.0"},"lf-not-060-3":{"path":"notes/provenance-relations-documentaires/#part-3","version":"1.0"},"lf-not-061-1":{"path":"notes/robustesse-statistique-mediane/#part-1","version":"1.0"},"lf-not-061-2":{"path":"notes/robustesse-statistique-mediane/#part-2","version":"1.0"},"lf-not-061-3":{"path":"notes/robustesse-statistique-mediane/#part-3","version":"1.0"},"lf-not-062-1":{"path":"notes/biais-donnees-manquantes/#part-1","version":"1.0"},"lf-not-062-2":{"path":"notes/biais-donnees-manquantes/#part-2","version":"1.0"},"lf-not-062-3":{"path":"notes/biais-donnees-manquantes/#part-3","version":"1.0"},"lf-not-063-1":{"path":"notes/conservation-integrite-numerique/#part-1","version":"1.0"},"lf-not-063-2":{"path":"notes/conservation-integrite-numerique/#part-2","version":"1.0"},"lf-not-063-3":{"path":"notes/conservation-integrite-numerique/#part-3","version":"1.0"},"lf-not-064-1":{"path":"notes/archivage-scientifique-versions/#part-1","version":"1.0"},"lf-not-064-2":{"path":"notes/archivage-scientifique-versions/#part-2","version":"1.0"},"lf-not-064-3":{"path":"notes/archivage-scientifique-versions/#part-3","version":"1.0"}});
const own=(o,k)=>typeof k==='string'&&Object.hasOwn(o,k);
// Explicit neural mode depends on the displayed raw question, never on local ranking.
 // The Worker alone selects approved evidence and may abstain without contacting Groq.
function eligible(question){
 return typeof question==='string'&&question.trim().length>0&&question.length<=180;
}
function healthOK(h,mode='documentary'){
 return h?.service==='oculus-nexus'&&(h.version==='0.6.0'&&mode==='documentary'||h.version==='0.7.0'&&Array.isArray(h.modes)&&h.modes.includes(mode))&&h.remoteConfigured===true&&h.gatewayReady===true&&h.availability==='configuration-only'&&Array.isArray(h.candidates)&&h.candidates.some(c=>c.id===CANDIDATE&&c.model==='openai/gpt-oss-120b'&&c.state==='configured-unverified');
}
function draftOK(d,lang){
 if(!['fr','en'].includes(lang)||d?.mode!=='draft'||d.status!=='unverified-draft'||d.displayAsVerified!==false||d.candidate!==CANDIDATE||d.audit?.semanticVerification!==false||!Array.isArray(d.sources)||!d.sources.length||d.sources.length>6||!Array.isArray(d.claims)||!d.claims.length||d.claims.length>12)return false;
 const ids=new Set();
 for(const s of d.sources){
  if(!s||!own(approved,s.id)||ids.has(s.id)||s.url!==SITE+'/'+lang+'/'+approved[s.id].path||s.version!==approved[s.id].version||s.status!=='editorial-synthesis'||typeof s.limits!=='string'||!s.limits.trim()||s.limits.length>700||typeof s.title!=='string'||!s.title.trim()||s.title.length>200)return false;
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
const diagnosticCodes=new Set(['server-request','server-preparation','server-identity','identity-missing','server-challenge','server-quota','quota-http','quota-format','provider-cooldown','provider-network','provider-format','provider-model','provider-references','turnstile-missing-input-secret','turnstile-invalid-input-secret','turnstile-missing-input-response','turnstile-invalid-input-response','turnstile-bad-request','turnstile-timeout-or-duplicate','turnstile-internal-error','turnstile-rejected','turnstile-hostname-mismatch','turnstile-action-mismatch']);
function failure(reason,stage,http){
 return {mode:'local',reason,stage,...(Number.isInteger(http)&&http>=100&&http<=599?{http}:{})};
}
async function requestDraft(question,lang,{signal,fetcher=fetch,challenge,progress=()=>{},mode='documentary'}={}){
 if(!['documentary','general'].includes(mode)||!eligible(question)||!['fr','en'].includes(lang)||typeof challenge!=='function')return failure('invalid-request','input');
 const opts={credentials:'omit',cache:'no-store',redirect:'error',referrerPolicy:'no-referrer'};
 let stage='health',http;
 const advance=value=>{stage=value;http=undefined;progress(value);};
 try{
  advance('health');
  const h=await fetcher(WORKER+'/health',{...opts,signal:AbortSignal.any([signal,AbortSignal.timeout(5000)])});
  http=h.status;
  if(!h.ok)return failure('health-http',stage,http);
  let health;try{health=await boundedJSON(h,8192);}catch{return failure('health-format',stage,http);}
  if(mode==='general'&&healthOK(health,'documentary')&&!healthOK(health,'general'))return failure('mode-unavailable',stage,http);
  if(!healthOK(health,mode))return failure('inactive',stage,http);
  if(signal.aborted)return failure('cancelled',stage);
  advance('challenge');
  let token;try{token=await challenge(signal);}catch(e){
   const reason=signal.aborted?'cancelled':['turnstile-load','turnstile-load-timeout','turnstile-api-missing','turnstile-error','turnstile-timeout','turnstile-expired','turnstile-unsupported','turnstile-render'].includes(e?.challengeReason)?e.challengeReason:'challenge';
   const code=typeof e?.challengeCode==='string'&&/^\d{6}$/.test(e.challengeCode)?e.challengeCode:null;
   return {...failure(reason,stage),...(code?{code}:{})};
  }
  if(signal.aborted)return failure('cancelled',stage);
  if(typeof token!=='string'||!token.length||token.length>2048)return failure('challenge',stage);
  advance(mode==='general'?'general':'draft');
  const response=await fetcher(WORKER+(mode==='general'?'/v1/general':'/v1/draft'),{...opts,method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({question,lang,consent:true,candidate:CANDIDATE,turnstile:token}),signal:AbortSignal.any([signal,AbortSignal.timeout(20000)])});
  http=response.status;
  // A non-2xx Worker JSON response (notably challenge HTTP 403) still has
  // a useful fixed reason. Never display arbitrary response bodies.
  let data;
  try{data=await boundedJSON(response,65536);}
  catch{return failure(response.ok?'draft-format':'draft-http',stage,http);}
  if(data?.mode==='local'&&knownReasons.has(data.reason)){
   const code=typeof data.diagnostic==='string'&&(diagnosticCodes.has(data.diagnostic)||/^(provider|turnstile)-http-[1-5][0-9]{2}$/.test(data.diagnostic))?data.diagnostic:null;
   return {...failure(data.reason,stage,http),...(code?{diagnostic:code}:{})};
  }
  if(!response.ok)return failure('draft-http',stage,http);
  if(!(mode==='general'?generalOK(data):draftOK(data,lang)))return failure(['draft','general'].includes(data?.mode)?'draft-rejected':'unavailable',stage,http);
  advance('received');
  return data;
 }catch(e){return failure(signal?.aborted?'cancelled':e?.name==='TimeoutError'?'timeout':'network',stage,http);}
}
// Only failures known to precede inference permit one further explicit click.
function retryableChallenge(d){
 if(d?.mode!=='local')return false;
 if(d.stage==='challenge')return ['challenge','turnstile-load','turnstile-load-timeout','turnstile-api-missing','turnstile-timeout','turnstile-expired','turnstile-render'].includes(d.reason)||d.reason==='turnstile-error'&&['300030','600010','106010'].includes(d.code);
 if(!['general','draft'].includes(d.stage))return false;
 if(d.http===503&&d.reason==='unavailable'&&d.diagnostic==='server-challenge')return true;
 return d.http===403&&d.reason==='challenge'&&['turnstile-invalid-input-response','turnstile-timeout-or-duplicate','turnstile-internal-error'].includes(d.diagnostic);
}
const api={eligible,healthOK,draftOK,generalOK,requestDraft,retryableChallenge,WORKER,SITE_KEY};
if(typeof module!=='undefined'&&module.exports){module.exports=api;return;}
let loadPromise;
function challengeError(reason,code){
 const e=Error(reason);e.challengeReason=reason;
 if(typeof code==='string'&&/^\d{6}$/.test(code))e.challengeCode=code;
 return e;
}
// Connection hints are added only after the visitor explicitly requests inference.
function prepareTurnstileConnection(){
 if(root.turnstile?.render||document.head.querySelector('[data-oculus-turnstile-hint]'))return;
 for(const rel of ['dns-prefetch','preconnect']){
  const link=document.createElement('link');link.rel=rel;link.href='https://challenges.cloudflare.com';link.dataset.oculusTurnstileHint='';
  if(rel==='preconnect')link.crossOrigin='anonymous';document.head.append(link);
 }
}
function loadTurnstile(){
 // Cloudflare ready() throws error 3857 when api.js is loaded async/defer.
 // Use the documented explicit onload callback instead; load only on consent.
 if(root.turnstile?.render)return Promise.resolve(root.turnstile);
 if(!loadPromise)loadPromise=new Promise((resolve,reject)=>{
  let script,settled=false,scriptLoaded=false;
  const callback='oculusTurnstileOnload';
  const finish=(ok,value)=>{
   if(settled)return;settled=true;clearTimeout(timer);
   if(root[callback]===onload)delete root[callback];
   if(!ok)script?.remove();
   ok?resolve(value):reject(value);
  };
  const timer=setTimeout(()=>finish(false,challengeError(scriptLoaded&&typeof root.turnstile?.render!=='function'?'turnstile-api-missing':'turnstile-load-timeout')),25000);
  const onload=()=>{if(typeof root.turnstile?.render==='function')finish(true,root.turnstile);else finish(false,challengeError('turnstile-api-missing'));};
  root[callback]=onload;
  script=document.createElement('script');
  script.src='https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit&onload='+callback;
  script.async=true;
  script.onload=()=>{scriptLoaded=true;};
  script.onerror=()=>finish(false,challengeError('turnstile-load'));
  document.head.append(script);
 }).catch(e=>{loadPromise=null;throw e;});
 return loadPromise;
}
function mount(el,lang){
 const box=el.querySelector('[data-oculus-remote]');if(!box)return null;
 const fr=lang==='fr',tr=(a,b)=>fr?a:b,btn=box.querySelector('[data-remote-run]'),generalBtn=box.querySelector('[data-remote-general]'),preview=box.querySelector('[data-remote-question]'),status=box.querySelector('[data-remote-status]'),result=box.querySelector('[data-remote-result]'),host=box.querySelector('[data-remote-challenge]');
 let question=null,controller=null,widget=null,epoch=0;const attempted=new Set(),retried=new Set();
 const updateButtons=()=>{btn.disabled=!!controller||attempted.has('documentary');if(generalBtn)generalBtn.disabled=!!controller||attempted.has('general');};
 const remove=()=>{if(widget!==null){try{root.turnstile?.remove(widget);}catch{}widget=null;}host.replaceChildren();};
 function reset(){epoch++;controller?.abort();controller=null;remove();question=null;box.hidden=true;preview.textContent='';status.textContent='';result.replaceChildren();attempted.clear();retried.clear();updateButtons();}
 function offer(raw){if(raw===question&&!box.hidden)return;reset();if(!eligible(raw))return;question=raw;preview.textContent=raw;box.hidden=false;}
 async function token(signal){
  const turnstile=await loadTurnstile();if(signal.aborted)throw Error('cancelled');
  return new Promise((resolve,reject)=>{
   let settled=false;const finish=(ok,val)=>{if(settled)return;settled=true;clearTimeout(timer);signal.removeEventListener('abort',cancel);ok?resolve(val):reject(val);};
   const cancel=()=>finish(false,Error('cancelled'));
   const fail=(reason,code)=>finish(false,challengeError(reason,code));
   const timer=setTimeout(()=>fail('turnstile-timeout'),90000);
   signal.addEventListener('abort',cancel,{once:true});
   try{
    widget=turnstile.render(host,{sitekey:SITE_KEY,action:'oculus',theme:'auto',appearance:'always',execution:'render',size:'flexible',language:fr?'fr':'en',retry:'never','refresh-expired':'never','refresh-timeout':'never',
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
  if(d.mode==='general'){
   const label=document.createElement('p');label.textContent=tr('GPT-OSS-120B · connaissances générales','GPT-OSS-120B · general knowledge');result.append(label);
   const body=document.createElement('div');body.className='oculus-general-answer';body.textContent=d.answer;result.append(body);
   if(d.truncated){const end=document.createElement('p');end.textContent=tr('Réponse limitée par le budget de génération.','Response limited by generation budget.');result.append(end);}return;
  }
  const label=document.createElement('p');label.textContent=tr('Synthèse expérimentale GPT-OSS-120B · références contrôlées, exactitude scientifique non vérifiée.','Experimental GPT-OSS-120B synthesis · references checked, scientific accuracy unverified.');result.append(label);
  const list=document.createElement('ol');for(const c of d.claims){const li=document.createElement('li');li.textContent=c.text+' ['+c.citations.join(', ')+']';list.append(li);}result.append(list);
  const heading=document.createElement('h4');heading.textContent=tr('Sources et limites','Sources and limitations');result.append(heading);
  for(const s of d.sources){const p=document.createElement('p'),a=document.createElement('a');a.href=s.url;a.textContent=s.id+' · '+s.title+' · v'+s.version;p.append(a,document.createTextNode(' — '+s.limits));result.append(p);}
 }
 async function run(mode){
  if(!question||controller||attempted.has(mode))return;
  attempted.add(mode);
  prepareTurnstileConnection();
  const id=++epoch,q=question;controller=new AbortController();const signal=controller.signal;updateButtons();result.replaceChildren();status.textContent=tr('Vérification de la passerelle…','Checking gateway…');
  const stages={
   health:tr('1/3 · Vérification de la passerelle…','1/3 · Checking gateway…'),
   challenge:tr('2/3 · Validation Turnstile…','2/3 · Turnstile verification…'),
   draft:tr('3/3 · Synthèse documentaire en cours…','3/3 · Documentary synthesis…'),
   general:tr('3/3 · Interrogation générale de GPT-OSS-120B…','3/3 · GPT-OSS-120B general inference…'),
   received:mode==='general'?tr('Réponse reçue.','Response received.'):tr('Réponse reçue et références contrôlées.','Response received and references checked.')
  };
  const data=await requestDraft(q,lang,{signal,mode,challenge:token,progress:s=>{if(id===epoch)status.textContent=stages[s]||'';}});
  if(id!==epoch||signal.aborted)return;
  remove();controller=null;
  const canRetry=retryableChallenge(data)&&!retried.has(mode);
  if(canRetry){retried.add(mode);attempted.delete(mode);}
  updateButtons();
  if(data.mode==='draft'||data.mode==='general'){render(data);status.textContent=tr('Réponse disponible.','Answer available.');}
  else {
   const messages={
    'insufficient-evidence':tr('Aucune source pertinente. Utilise le mode général.','No relevant source. Use general mode.'),
    'mode-unavailable':tr('Le mode général n’est pas encore déployé sur la passerelle.','General mode is not yet deployed on the gateway.'),
    'abstention':tr('Le modèle ne peut pas étayer une synthèse avec les sources disponibles.','The model cannot substantiate a synthesis with the available sources.'),
    'quota':tr('Quota gratuit atteint. Aucun nouvel appel automatique.','Free quota reached. No automatic retry.'),
    'inactive':tr('Passerelle inactive ou politique de gratuité expirée.','Gateway inactive or free-tier policy expired.'),
    'disabled':tr('Passerelle désactivée.','Gateway disabled.'),
    'provider-disabled':tr('Fournisseur non autorisé par la configuration.','Provider not authorized by configuration.'),
    'prompt-budget':tr('Question et sources dépassent le budget autorisé.','Question and sources exceed the allowed budget.'),
    'upstream-unavailable':tr('Fournisseur neuronal indisponible.','Neural provider unavailable.'),
    'challenge':tr('Vérification de sécurité non validée.','Security check not validated.'),
    'turnstile-api-missing':tr('Script Cloudflare chargé mais API indisponible.','Cloudflare script loaded but API unavailable.'),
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
   status.textContent=(detail[data.diagnostic]||(data.diagnostic?.startsWith('provider-http-')?tr('Le fournisseur a refusé la requête.','Provider rejected request.'):null)||(data.diagnostic?.startsWith('turnstile-http-')?tr('Siteverify a refusé la requête HTTP.','Siteverify rejected the HTTP request.'):null)||messages[data.reason]||tr('Mode neuronal indisponible.','Neural mode unavailable.'))+' ['+(data.stage||'unknown')+' / '+data.reason+(data.http?' / HTTP '+data.http:'')+(data.code?' / '+data.code:'')+(data.diagnostic?' / '+data.diagnostic:'')+'] '+tr('La recherche documentaire locale reste accessible.','Local documentary search remains available.')+(canRetry?' '+tr('Un nouveau clic permet un seul réessai avec un nouveau jeton.','One more click permits a single retry with a new token.'):'');
  }
  // At most one extra explicit attempt after a known pre-inference challenge failure. No automatic retry.
 }
 btn.addEventListener('click',()=>run('documentary'));
 generalBtn?.addEventListener('click',()=>run('general'));
 return {reset,offer};
}
root.OculusRemote={...api,mount};
})(typeof globalThis!=='undefined'?globalThis:this);
