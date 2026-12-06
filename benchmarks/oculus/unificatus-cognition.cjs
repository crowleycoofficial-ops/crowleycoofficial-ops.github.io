/* Bounded local context, evidence composition and auditable arithmetic. No remote inference. */
(function(root){
'use strict';
const normalize=s=>String(s||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/œ/g,'oe').replace(/æ/g,'ae').replace(/[^a-z0-9]+/g,' ').trim();
const entities=[
 ['François Mathieu',/\b(francois mathieu|ton createur|your creator|l auteur|the author)\b/],
 ['MINERS',/\bminers\b/],['SkyWatch',/\bskywatch\b/],['Landauer',/\blandauer\b/],
 ['Carter 333',/\bcarter\s*333\b/],['Sheffield',/\bsheffield\b/],['DÆMON',/\b(daemon|d mon|d aemon)\b/],
 ['OCULUS',/\boculus\b/],['Lux Ferox',/\blux ferox\b/],
 ['Observatorium',/\bobservatorium\b/],['Sutra du Diamant',/\b(sutra du diamant|diamond sutra)\b/],['Metylovice',/\bmetylovice\b/],['Graulhet',/\bgraulhet\b/],['forge',/\b(forge|forgeron|forging|blacksmithing)\b/],['sellerie',/\b(sellerie|saddlery)\b/],['joaillerie',/\b(joaillerie|jewellery|jewelry|goldsmithing)\b/]
];
function create(){return {schema:'oculus.session.v1',subject:null,lastQuestion:null,turns:[],lastCapability:null,lastEvidence:[],subjects:[]};}
function detectAll(q){const t=normalize(q);return entities.map(([label,re])=>({label,index:t.search(re)})).filter(e=>e.index>=0).sort((a,b)=>a.index-b.index).map(e=>e.label);}
function detect(q){return detectAll(q)[0]||null;}
function reference(q){
 const t=normalize(q);
 if(/^(?:(?:et|and) )?(?:(?:le|la|the) )?(?:premier|premiere|first)(?: sujet| one)?$/.test(t))return 0;
 if(/^(?:(?:et|and) )?(?:(?:le|la|the) )?(?:second|seconde|deuxieme|second one|l autre|the other)(?: sujet| one)?$/.test(t))return 1;
 return -1;
}
function isPersonal(q){return /\b(son|ses|sa|lui|il|his|he|him)\b/.test(normalize(q))&&/\b(formation|parcours|metiers|competences|diplome|education|career|background|skills|degree)\b/.test(normalize(q));}
function resolve(s,q,lang){
 const t=normalize(q),ref=reference(q);
 if(ref>=0&&s.subjects?.length===2)return s.lastCapability==='semantic'?(lang==='fr'?'Définis ':'Define ')+s.subjects[ref]:s.subjects[ref];
 if(detect(q)||!s.subject)return q;
 const continuation=/^(?:(?:et|and) )?(?:pourquoi|why|comment cela|how so|quelles limites|what limitations|ses limites|its limitations|en quoi|what about that|et ensuite|and then|plus de details|more details)$/.test(t);
 const bareTemperature=/^(?:(?:et|and)\s+)?(?:(?:à|a|at)\s+)?[+\-−.,\d][+\-−.,\deE\s]*\s*(?:kelvins?|K)\s*[?.!]*$/i.test(q.trim());
 if(s.subject==='François Mathieu'&&isPersonal(q))return q+' François Mathieu';
 if(continuation||(s.subject==='Landauer'&&bareTemperature))return q+' '+s.subject;
 return q;
}
function analyze(s,raw,lang){
 const rewritten=rewrite(raw,lang),q=prepare(s,raw,lang);
 const ambiguous=reference(rewritten)>=0&&s.subjects?.length!==2||isPersonal(rewritten)&&!detect(rewritten)&&s.subject!=='François Mathieu';
 return {q,raw,intent:ambiguous?'clarification':q!==rewritten?'contextual':'explicit'};
}
function remember(s,q,res){
 if(!res)return;
 if(['unknown','unavailable','clarification'].includes(res.state)){if(res.state==='unknown'){s.subject=null;s.subjects=[];}return;}
 const explicit=res.subjects?.length?res.subjects:detectAll(q);
 const subj=explicit.length>1?null:explicit[0]||(res.links||[]).some(x=>x.path==='about/'||x.path==='craft/profile/')&&'François Mathieu'||null;
 const social=['greeting','thanks','farewell','repeat'].includes(res.state);
 if(!social)s.subjects=explicit.length===2&&['comparison','semantic'].includes(res.state)?[...explicit]:subj?[subj]:[];
 if(subj)s.subject=subj;
 else if(!social)s.subject=null;
 s.lastQuestion=q;
 s.lastCapability=res.capability||null;s.lastEvidence=(res.evidence||[]).map(x=>({...x}));
 s.turns.push({question:q,subject:s.subject,state:res.state,capability:s.lastCapability});
 if(s.turns.length>6)s.turns.shift();
}
function reset(s){s.subject=null;s.lastQuestion=null;s.turns.length=0;s.lastCapability=null;s.lastEvidence=[];s.subjects=[];}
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
 const n=normalize(s);
 const intents=[
  [/^(?:qui se cache derriere (?:ce site|lux ferox)|qui a concu ce portail|who is behind (?:this site|lux ferox)|who built this portal)$/,'Qui est François Mathieu ?','Who is François Mathieu?'],
  [/^(?:comment (?:puis je |je peux )?joindre (?:l auteur|francois mathieu|lux ferox)|comment prendre contact avec (?:l auteur|francois mathieu)|how (?:can i |do i )?reach (?:the author|francois mathieu|lux ferox))$/,'Comment contacter François Mathieu ?','How can I contact François Mathieu?'],
  [/^(?:a quoi sert cet oeil|que fait cet oeil|que fait l oeil|what does this eye do|what is this eye for)$/,'Que sais-tu réellement faire ?','What are your capabilities?'],
  [/^(?:quels sont les livres de l auteur|quels livres as tu|what books are available here|which books did the author write)$/,'Quels ouvrages sont disponibles ?','Which books are available?']
 ];
 for(const [re,f,e] of intents)if(re.test(n))return fr?f:e;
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
function semanticIntent(q){
 return /^(?:(?:quel(?:s)? lien(?:s)?|quelle relation|relation|what is the relationship|what is the link|relationship|link) (?:entre|between)|(?:definis|definir|definition de|define|definition of))\b/.test(normalize(q));
}
function semanticAnswer(snapshot,q,lang){
 if(!semanticIntent(q))return null;
 const fr=lang==='fr',t=normalize(q);
 const lookup=s=>{
  const term=s.replace(/^(?:le|la|les|l|un|une|des|the|a|an)\s+/,'');
  return snapshot.graph.nodes.filter(n=>[n.label[lang],...n.aliases[lang]].some(x=>normalize(x)===term));
 };
 const card=id=>snapshot.cards.find(c=>c.id===id);
 const pair=t.match(/(?:entre|between)\s+(.+?)\s+(?:et|and)\s+(.+)$/);
 if(pair){
  const a=lookup(pair[1]),b=lookup(pair[2]);
  if(a.length!==1||b.length!==1||a[0].id===b[0].id)return status(lang,'clarification','Précise deux concepts distincts du graphe documentaire.','Specify two distinct concepts from the documentary graph.');
  const edges=snapshot.graph.edges.filter(e=>(e.from===a[0].id&&e.to===b[0].id)||(e.to===a[0].id&&e.from===b[0].id));
  if(!edges.length)return status(lang,'clarification','Aucune relation directe documentée entre ces concepts. Cela ne démontre pas une absence de relation réelle.','No direct documented relation between these concepts. This does not establish absence of a real relationship.');
  return {state:'semantic',clip:null,links:[],subjects:[a[0].label[lang],b[0].label[lang]],text:(fr?'Relation éditoriale documentée (pas une inférence causale) : ':'Documented editorial relation (not causal inference): ')+edges.map(e=>e.statement[lang]).join(' '),excerpts:[...new Set(edges.map(e=>e.evidence))].map(card)};
 }
 const nodes=lookup(t.replace(/^(?:definis|definir|definition de|define|definition of)\s+/,''));
 if(nodes.length!==1)return null;
 const n=nodes[0];
 return {state:'semantic',clip:null,links:[],subjects:[n.label[lang]],text:(fr?'Concept documenté : ':'Documented concept: ')+n.label[lang]+(fr?'. Voici ses passages de référence.':'. Here are its reference excerpts.'),excerpts:n.cards.map(card)};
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
 {id:'semantic',async run(c){
  if(!semanticIntent(c.q)||!c.loadSemantic)return null;
  const snapshot=await Promise.resolve().then(c.loadSemantic).catch(()=>null);
  if(!snapshot)return c.unavailable();
  return semanticAnswer(snapshot,c.q,c.lang);
 }},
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
  if(!index)return basic.state==='unknown'?c.unavailable():null;
  const found=c.retrieve(index,c.q);if(found)return found;
  // Navigation is not an answer to a specific unsupported numerical factual request.
  const q=normalize(c.q),specific=/\b\d+\b/.test(q)&&/\b(?:exact|exacte|exactement|precis|precise|combien|nombre|how many|how much|count|date|edition|numero|number|unpublished|inedit|publie|published)\b/.test(q);
  if(specific&&['route','book'].includes(basic.state))return {...status(c.lang,'unknown','Aucun passage ne confirme cette information précise. Les liens suivants sont des pistes de navigation, pas une réponse documentée.','No passage confirms this specific information. The following links are navigation suggestions, not a documented answer.'),links:basic.links||[]};
  return null;
 }},
 {id:'persona',run:c=>c.basic()}
].map(Object.freeze));
async function dispatch({q,lang,console,answer,loadIndex,retrieve,loadSemantic,plan,isCurrent=()=>true}){
 if(!isCurrent())return null;
 if(plan?.intent==='clarification')return {...status(lang,'clarification','À quel sujet fais-tu référence ?','Which subject are you referring to?'),capability:'context',evidence:[]};
 let basic,indexPromise;
 const c={q,lang,console,retrieve,loadSemantic,basic:()=>basic??(basic=answer(q)),index:()=>indexPromise??(indexPromise=Promise.resolve().then(loadIndex).catch(()=>null)),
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
const api={create,detect,resolve,remember,reset,rewrite,reasoning,compare,temperature,prepare,dispatch,capabilities,analyze,detectAll,semanticAnswer,semanticIntent};
if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.OculusCognition=api;
})(typeof globalThis!=='undefined'?globalThis:this);
