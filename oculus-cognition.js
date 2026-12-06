/* Bounded local context, evidence composition and auditable arithmetic. No remote inference. */
(function(root){
'use strict';
const normalize=s=>String(s||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^a-z0-9]+/g,' ').trim();
const entities=[
 ['François Mathieu',/\b(francois mathieu|ton createur|your creator|l auteur|the author)\b/],
 ['MINERS',/\bminers\b/],['SkyWatch',/\bskywatch\b/],['Landauer',/\blandauer\b/],
 ['Carter 333',/\bcarter\s*333\b/],['Sheffield',/\bsheffield\b/],['DÆMON',/\b(daemon|d mon|d aemon)\b/],
 ['OCULUS',/\boculus\b/],['Lux Ferox',/\blux ferox\b/]
];
function create(){return {schema:'oculus.session.v1',subject:null,lastQuestion:null,turns:[],lastCapability:null,lastEvidence:[]};}
function detect(q){const t=normalize(q);return entities.find(e=>e[1].test(t))?.[0]||null;}
function resolve(s,q,lang){
 const t=normalize(q),fr=lang==='fr';
 // Explicit subjects take precedence over conversation context.
 if(detect(q)||!s.subject)return q;
 const personal=/\b(son|ses|sa|lui|il|his|he|him)\b/.test(t);
 const continuation=/^(et |and |what about |qu en est il |a quelle |at |pour |et si |why |pourquoi |comment cela |how so )/.test(t);
 const bareTemperature=/^(?:(?:à|a|at)\s+)?[+\-−.,\d][+\-−.,\deE\s]*\s*(?:kelvins?|K)\s*[?.!]*$/i.test(q.trim());
 if(s.subject==='François Mathieu'&&personal)return q+' François Mathieu';
 if((continuation||bareTemperature)&&t.split(' ').length<=12)return q+' '+s.subject;
 return q;
}
function remember(s,q,res){
 if(!res||['unknown','unavailable','clarification'].includes(res.state))return;
 const explicit=entities.filter(e=>e[1].test(normalize(q)));
 const subj=explicit.length>1?null:detect(q)||(res.links||[]).some(x=>x.path==='about/'||x.path==='craft/profile/')&&'François Mathieu'||null;
 if(subj)s.subject=subj;
 else if(!/^(merci|thanks|thank you|bonjour|salut|hello|hi|encore|again)$/.test(normalize(q)))s.subject=null;
 s.lastQuestion=q;
 s.lastCapability=res.capability||null;s.lastEvidence=(res.evidence||[]).map(x=>({...x}));
 s.turns.push({question:q,subject:s.subject,state:res.state,capability:s.lastCapability});
 if(s.turns.length>6)s.turns.shift();
}
function reset(s){s.subject=null;s.lastQuestion=null;s.turns.length=0;s.lastCapability=null;s.lastEvidence=[];}
function rewrite(q,lang){
 let s=q;const fr=lang==='fr';
 const rules=fr?[
  [/\b(?:co[uû]t|limite|minimal)\s+(?:thermodynamique|énergétique)\s+(?:de\s+)?(?:l['’])?effacement\b/gi,'borne de Landauer'],
  [/\b(?:métiers|compétences)\s+(?:du créateur|de l’auteur)\b/gi,'métiers maîtrise François Mathieu'],
  [/\b(?:biographie|curriculum vitae|cv)\b/gi,'parcours professionnel']
 ]:[
  [/\bminimum energy (?:cost )?(?:of|for) (?:bit )?erasure\b/gi,'Landauer bound'],
  [/\b(?:biography|resume|curriculum vitae)\b/gi,'professional background']
 ];
 for(const [a,b] of rules)s=s.replace(a,b);
 return s;
}
function temperature(q){
 const text=String(q||'');
 const units=/\b(?:kelvins?|k)\b|\dk\b/i;
 if(!units.test(text))return {kind:'absent'};
 const matches=[...text.matchAll(/(?:^|[\s(])([+\-−.\d,][^\s()]*?)\s*(?:kelvins?|K)\b/gi)];
 if(matches.length!==1)return {kind:'invalid'};
 const m=matches[0],prefix=text.slice(0,m.index);
 if(/(?:\d|[+\-−])\s*$/.test(prefix))return {kind:'invalid'};
 const token=m[1].replace(/−/g,'-').replace(',','.');
 if(!/^[+-]?(?:\d+(?:\.\d+)?|\.\d+)(?:e[+-]?\d+)?$/i.test(token))return {kind:'invalid'};
 const value=Number(token),energy=1.380649e-23*value*Math.LN2;
 if(!Number.isFinite(value)||value<=0||value>1e8||!Number.isFinite(energy)||energy<=0)return {kind:'invalid'};
 return {kind:'valid',value};
}
function calculationIntent(q){return /\blandauer\b/.test(normalize(q))&&temperature(q).kind!=='absent';}
function comparisonIntent(q){return /^(?:compare|comparaison|difference|differences|comparez|what is the difference|quelle est la difference|quelles sont les differences)\b/.test(normalize(q));}
function status(lang,state,fr,en){return {state,clip:null,links:[],text:lang==='fr'?fr:en};}
function reasoning(index,q,lang,engine){
 const fr=lang==='fr',t=normalize(q);
 if(!/\blandauer\b/.test(t))return null;
 const parsed=temperature(q);
 if(parsed.kind==='absent')return null;
 if(parsed.kind!=='valid')return status(lang,'clarification','Température ambiguë ou hors du domaine numérique retenu : indique une seule température positive en kelvins.','Ambiguous temperature or outside the numerical scope: provide one positive temperature in kelvin.');
 const T=parsed.value;
 const source=index?.docs?.find(d=>d.p.route==='notes/thermodynamique-information-landauer'&&d.p.anchor==='part-1');
 if(!source||!source.body.includes('1,380649')&&!source.body.includes('1.380649'))return status(lang,'unavailable','La source nécessaire au calcul est indisponible ou non vérifiée.','The required calculation source is unavailable or unverified.');
 const E=1.380649e-23*T*Math.LN2;
 const formula='E = kB × T × ln(2) = 1.380649 × 10⁻²³ × '+T+' × ln(2) = '+E.toExponential(6)+' J';
 return {state:'reasoning',clip:null,links:[],text:fr?'Calcul de la borne idéale de Landauer pour l’effacement d’un bit classique équiprobable : '+formula+'. Ce résultat n’est pas une estimation de la consommation totale d’un ordinateur.':'Calculation of the ideal Landauer bound for erasing one equiprobable classical bit: '+formula+'. This is not an estimate of total computer energy consumption.',documents:[{title:source.p.title[lang],excerpt:source.body,path:source.p.route+'/#'+source.p.anchor,status:source.p.status?.[lang]||'',context:source.p.context?.[lang]||'',sources:source.p.sources}]};
}
function compare(q,lang,lookup){
 const fr=lang==='fr',t=normalize(q);
 if(!/^(?:compare|comparaison|difference|differences|comparez|what is the difference|quelle est la difference|quelles sont les differences)\b/.test(t))return null;
 const match=q.match(/(?:entre\s+|between\s+|compare(?:z)?\s+)(.+?)\s+(?:et|and|avec|with|versus|vs\.?)\s+(.+?)[?.!]*$/i);
 if(!match)return null;
 const a=lookup(match[1]),b=lookup(match[2]);
 if(!a?.documents?.length||!b?.documents?.length)return null;
 const docs=[a.documents[0],b.documents[0]];
 if(docs[0].path===docs[1].path)return null;
 return {state:'comparison',clip:null,links:[],text:fr?'Comparaison documentaire : voici les deux éléments retrouvés séparément. Ces extraits ne prouvent pas à eux seuls une équivalence, une causalité ou une supériorité.':'Documentary comparison: these two items were retrieved separately. The excerpts alone do not establish equivalence, causation or superiority.',documents:docs};
}
// NEXUS: one bounded dispatcher; no autonomous tools, network or model activation.
function prepare(s,raw,lang){return rewrite(resolve(s,rewrite(raw,lang),lang),lang);}
function evidence(res,lang){
 const label=x=>typeof x==='string'?x:(x?.[lang]||'');
 return [
  ...(res.documents||[]).map(x=>({kind:'document-excerpt',path:x.path,status:label(x.status),context:label(x.context)})),
  ...(res.excerpts||[]).map(x=>({kind:'educational-excerpt',path:x.path,status:label(x.status),context:label(x.context)})),
  ...(res.links||[]).map(x=>({kind:'navigation',path:x.path,status:'',context:''}))
 ];
}
const registry=Object.freeze([
 {id:'calculation',async run(c){
  if(!calculationIntent(c.q))return null;
  const parsed=temperature(c.q);
  return reasoning(parsed.kind==='valid'?await c.index():null,c.q,c.lang);
 }},
 {id:'console',run:c=>c.console(c.q)},
 {id:'comparison',async run(c){
  if(!comparisonIntent(c.q))return null;
  const index=await c.index();
  if(!index)return c.unavailable();
  return compare(c.q,c.lang,q=>c.retrieve(index,q))||status(c.lang,'clarification','Je ne dispose pas de deux extraits distincts pour cette comparaison. Précise les deux sujets.','I do not have two distinct excerpts for this comparison. Specify both subjects.');
 }},
 {id:'documentary',async run(c){
  const basic=c.basic();
  if(!['unknown','route','book'].includes(basic.state))return null;
  const index=await c.index();
  return index?c.retrieve(index,c.q):basic.state==='unknown'?c.unavailable():null;
 }},
 {id:'persona',run:c=>c.basic()}
].map(Object.freeze));
async function dispatch({q,lang,console,answer,loadIndex,retrieve,isCurrent=()=>true}){
 let basic,indexPromise;
 const c={q,lang,console,retrieve,basic:()=>basic??(basic=answer(q)),index:()=>indexPromise??(indexPromise=Promise.resolve().then(loadIndex).catch(()=>null)),
 unavailable:()=>status(lang,'unavailable','Le corpus documentaire est indisponible ou non vérifié. Je ne peux pas compléter cette réponse.','The documentary corpus is unavailable or unverified. I cannot complete this answer.')};
 for(const entry of registry){
  if(!isCurrent())return null;
  const result=await entry.run(c);
  if(!isCurrent())return null;
  if(result)return {...result,capability:entry.id,evidence:evidence(result,lang)};
 }
 return null;
}
function capabilities(){return registry.map(x=>x.id);}
const api={create,detect,resolve,remember,reset,rewrite,reasoning,compare,temperature,prepare,dispatch,capabilities};
if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.OculusCognition=api;
})(typeof globalThis!=='undefined'?globalThis:this);
