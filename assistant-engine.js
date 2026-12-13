/* RETRIEVALIS: local inverted lexical + sparse cosine retrieval, RRF; no remote requests. */
(function(root){
'use strict';
const stop=new Set('a au aux avec ce ces cet cette dans de des du elle en est et eux il ils je la le les leur lui ma mais me mes mon ne nos notre nous on ou par pas pour qu que quel quelle quels quelles qui sa se ses si son sur ta te tes ton tu un une vos votre vous y d l s c n m t j plus ca comment pourquoi quand quoi combien savoir peux peut faut fait entre comme dont quelles what which when where why how who is are was were do does did have has had can could would should the of to in on at for from by as and or an it its be been this that those these their they we you your about tell me explain know much many'.split(' '));
function norm(s){return String(s||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/œ/g,'oe').replace(/æ/g,'ae');}
function rawTokens(s){return norm(s).match(/[a-z0-9]+/g)||[];}
function tokens(s){return rawTokens(s).filter(t=>(t.length>1||/^\d$/.test(t))&&!stop.has(t));}
const aliases=[['fouet','fouets','whip','whips','whipmaking'],['forge','forgeron','forgerons','forging','blacksmith','blacksmiths'],['taillanderie','taillandier','edge-tool','toolmaking'],['cuir','leather','maroquinerie','leatherwork','leather goods'],['sellerie','saddle','saddlery','selles','selle','harnachement','horse tack'],['joaillerie','jewellery','jewelry','orfèvrerie','goldsmithing'],['gravure','engraving','printmaking'],['sculpture','sculptures'],['verrerie','glassmaking','glassworking','verre','glass'],['céramique','ceramique','ceramics','ceramic','poterie','pottery'],['réfractaire','refractaire','refractory','refractories'],['thermodynamique','thermodynamics'],['borne','bound'],['diamant','diamond'],['conservation','preservation'],['intelligence','intelligence'],['daemon','dæmon'],['créateur','createur','auteur','author','creator','fondateur','founder'],['parcours','carrière','carriere','career','biographie','biography'],['projet','projets','project','projects'],['source','sources','référence','références','reference','references']];
// Generic bilingual vocabulary, independent of benchmark question wording.
aliases.push(['formation','education','training','qualification'],['diplome','degree','diploma'],['archive','archives','records'],['mesure','measurement','measurements'],['incertitude','uncertainty'],['donnees','data'],['manquant','manquante','manquantes','missing','absent','absence'],['moyenne','mean','average'],['mediane','median'],['valeur atypique','outlier','valeur extreme'],['signature','signatures'],['preuve','evidence','proof'],['reproductibilite','reproducibility','replication'],['simulation','simulations','numerical experiment','experience numerique'],['metrologie','metrology'],['patrimoine','heritage'],['inventaire','inventory','accession'],['calcul','calculation','computation'],['provenance','provenance'],['publication','publications','publishing'],['texte integral','full text','full-text'],['conservation','preservation'],['cryptographie','cryptography']);
const aliasMap=new Map(),phrases=[];
for(const group of aliases){
 const variants=[...new Set(group.map(x=>rawTokens(x).join(' ')))];
 // Merge overlapping groups rather than silently overwrite earlier aliases.
 const merged=new Set(variants);
 for(const t of variants)for(const x of aliasMap.get(t)||[])merged.add(x);
 for(const t of merged)aliasMap.set(t,merged);
}
for(const t of aliasMap.keys())if(t.includes(' '))phrases.push(t.split(' '));
phrases.sort((a,b)=>b.length-a.length||a.join(' ').localeCompare(b.join(' ')));
function concepts(s){
 const raw=rawTokens(s),out=[];
 for(let i=0;i<raw.length;i++){
  const phrase=phrases.find(p=>p.every((t,j)=>raw[i+j]===t));
  if(phrase){out.push(phrase.join(' '));i+=phrase.length-1;continue;}
  const t=raw[i];if((t.length>1||/^\d$/.test(t))&&!stop.has(t))out.push(t);
 }
 return out;
}
function variants(t){
 const set=new Set([t,...(aliasMap.get(t)||[])]);
 if(!t.includes(' ')&&t.length>4&&t.endsWith('s'))set.add(t.slice(0,-1));
 if(!t.includes(' ')&&t.length>3&&!/\d/.test(t))set.add(t+'s');
 return [...set];
}
function sentenceUnits(s,lang,segmenter){
 const parts=segmenter?[...segmenter.segment(s)].map(x=>({text:x.segment,start:x.index})):null;
 const units=[];
 if(parts){for(const p of parts){const text=p.text.trim();if(text){const start=p.start+p.text.indexOf(text);units.push({text,start,end:start+text.length,terms:counts(concepts(text))});}}}
 else {let cursor=0;for(const part of s.split(/(?<=[.!?])\s+(?=[A-ZÀ-Ö])/u)){const text=part.trim(),at=s.indexOf(part,cursor);cursor=at+part.length;if(text){const start=at+part.indexOf(text);units.push({text,start,end:start+text.length,terms:counts(concepts(text))});}}}
 return units;
}
function counts(list){const m=new Map();for(const t of list)m.set(t,(m.get(t)||0)+1);return m;}
function occurrences(map,group){let n=0;for(const t of group)n+=map.get(t)||0;return n;}
function makeIndex(payload,lang='fr'){
 if(payload.schema_version!=='1.0'||payload.mode!=='extractive'||!Array.isArray(payload.passages)||!['fr','en'].includes(lang))throw Error('Invalid corpus');
 const other=lang==='fr'?'en':'fr',postings=new Map(),seen=new Set();
 const segmenter=typeof Intl.Segmenter==='function'?new Intl.Segmenter(lang,{granularity:'sentence'}):null;
 const docs=payload.passages.map((p,i)=>{
  const title=p.title[lang],body=p.text[lang],context=p.context?.[lang]||'';
  if(typeof p.id!=='string'||seen.has(p.id)||typeof title!=='string'||typeof body!=='string'||!title||!body||!/^[a-z0-9/-]+$/.test(p.route)||!/^[a-z0-9-]*$/.test(p.anchor)||!Array.isArray(p.sources)||p.sources.some(s=>!/^https:\/\//.test(s.url)))throw Error('Invalid passage');
  seen.add(p.id);
  const titleTokens=concepts(title),bodyTokens=concepts(body),contextTokens=concepts(context);
  const primary={title:counts(titleTokens),body:counts(bodyTokens),context:counts(contextTokens),id:counts(concepts(p.id))};
  const secondary={title:counts(p.title[other]===title?[]:concepts(p.title[other])),body:counts(p.text[other]===body?[]:concepts(p.text[other])),context:counts(p.context?.[other]===context?[]:concepts(p.context?.[other]))};
  const terms=new Set([...Object.values(primary),...Object.values(secondary)].flatMap(m=>[...m.keys()]));
  for(const t of terms){let set=postings.get(t);if(!set)postings.set(t,set=new Set());set.add(i);}
  const units=sentenceUnits(body,lang,segmenter);
  return {p,title,body,context,head:tokens(title+' '+context),bodyTokens,sentences:units.map(u=>u.text),units,primary,secondary,terms};
 });
 const avg=docs.reduce((n,d)=>n+d.bodyTokens.length,0)/Math.max(1,docs.length);
 const weight=t=>Math.log(1+(docs.length-(postings.get(t)?.size||0)+.5)/((postings.get(t)?.size||0)+.5));
 // Sparse vector: weighted term presence. Store norm once rather than scan the corpus per query.
 for(const d of docs){
  d.vectorNorm=Math.sqrt([...d.terms].reduce((n,t)=>n+weight(t)**2,0))||1;
 }
 return {docs,avg,lang,postings,weight};
}
const requestWords=new Set('explique expliquer expliquez presenter presente presentez parle parlez documente documenter organise organisee organisees organises organised organized organisation description decrire tell describe explain really reellement quelle quel quelles quels what which indique mentionne rapporte reported listed corpus question document article'.split(' '));
function searchFlat(index,question,kind='',limit=4,options={}){
 const {docs,avg,postings,weight}=index;
 const query=[...new Set(concepts(question).filter(t=>!options.focused||!requestWords.has(t)))].slice(0,32);
 if(!query.length)return {status:'empty',results:[],terms:query};
 const entries=query.map(term=>{
  const group=variants(term),hits=new Set();
  for(const t of group)for(const i of postings.get(t)||[])hits.add(i);
  return {term,group,hits,idf:Math.log(1+(docs.length-hits.size+.5)/(hits.size+.5))};
 });
 const active=entries.filter(x=>x.hits.size),ignored=entries.filter(x=>!x.hits.size).map(x=>x.term);
 const fail=()=>({status:'no-match',results:[],terms:query,ignored});
 if(!active.length)return fail();
 // A stated fictional or nonexistent referent is not evidence that it is covered.
 // Known fictional subjects remain searchable; unknown distinguishing words require abstention.
 const fictional=/\b(?:ficti(?:f|fs|ve|ves|onal|tious)|imaginaire?s?|imaginary|inexistant(?:e|es|s)?|nonexistent|invent(?:ed|e|ee|es|ees))\b/;
 const qualifiers=new Set(['fictif','fictifs','fictive','fictives','fictional','fictitious','imaginaire','imaginaires','imaginary','inexistant','inexistante','inexistants','inexistantes','nonexistent','invented','invente','inventee','inventes','inventees']);
 if(options.focused&&fictional.test(norm(question))&&ignored.some(t=>!qualifiers.has(t)))return fail();
 // Explicit numeric references cannot be silently ignored. Protect multi-part identifiers.
 const numeric=entries.filter(e=>/^\d+$/.test(e.term));
 if(options.focused&&numeric.some(e=>!e.hits.size))return fail();
 const anchors=options.focused?[...numeric]:[];
 if(options.focused){
  for(const e of numeric){
   const prev=entries[entries.indexOf(e)-1];
   // A proper named or conventional identifier adjacent to a number is not interchangeable.
   if(prev&&!/^\d+$/.test(prev.term)&&(/^(carter|rfc|fips|met|lf|lab|not)$/.test(prev.term)||new RegExp('\\b'+prev.term.replace(/[^a-z0-9 ]/g,'')+'\\s+'+e.term+'\\b','i').test(question)&&prev.hits.size<=Math.max(5,docs.length*.05))){
    if(!prev.hits.size)return fail();anchors.push(prev);
   }
  }
  // Rare capitalized proper-name anchors prevent unrelated places from dominating.
  const proper=active.filter(e=>/^[a-z][a-z]+$/.test(e.term)&&e.hits.size<=Math.max(3,docs.length*.05)&&new RegExp('\\b'+e.term[0].toUpperCase()+e.term.slice(1)+'\\b').test(String(question).normalize('NFD').replace(/[\u0300-\u036f]/g,'')));
  if(proper.length===1&&active.length>1)anchors.push(proper[0]);
 }
 const candidates=new Set();for(const e of active)for(const i of e.hits)candidates.add(i);
 const ranked=[];
 const qNorm=Math.sqrt(entries.reduce((n,e)=>n+e.idf**2,0))||1;
 for(const i of candidates){
  const d=docs[i];if(kind&&d.p.kind!==kind||anchors.some(e=>!e.hits.has(i)))continue;
  let score=0,matched=0,headHits=0,dot=0,bodyHits=0;
  for(const e of active){
   if(!e.hits.has(i))continue;
   matched++;
   const a=occurrences(d.primary.title,e.group),b=occurrences(d.primary.body,e.group),c=occurrences(d.primary.context,e.group),id=occurrences(d.primary.id,e.group);
   const aa=occurrences(d.secondary.title,e.group),bb=occurrences(d.secondary.body,e.group),cc=occurrences(d.secondary.context,e.group);
   const tf=b+2.6*a+.18*c+1.5*id+.7*bb+1.7*aa+.12*cc;
   if(a||aa)headHits++;if(b||bb||a||aa||id)bodyHits++;
   score+=e.idf*(tf*2.2)/(tf+1.2*(.35+.65*d.bodyTokens.length/Math.max(1,avg)));
   const best=Math.max(...e.group.filter(t=>d.terms.has(t)).map(t=>weight(t)),0);
   dot+=e.idf*best;
  }
  const coverage=matched/query.length;
  // Coverage includes absent query terms. One generic shared context alone is insufficient.
  if(!bodyHits||coverage<(query.length>=4?.25:.5)||score<.8)continue;
  if(query.length>=3&&matched<2)continue;
  ranked.push({d,score:score*(.5+coverage)+headHits*.4,vector:dot/(qNorm*d.vectorNorm),matched,coverage});
 }
 const order=(key)=>(a,b)=>b[key]-a[key]||a.d.p.id.localeCompare(b.d.p.id);
 ranked.sort(order('score'));
 if(!ranked.length)return fail();
 const top=ranked[0].score,eligible=ranked.filter(x=>x.score>=top*.35);
 const vr=[...eligible].sort(order('vector')),lr=new Map(eligible.map((x,i)=>[x.d.p.id,i+1])),sr=new Map(vr.map((x,i)=>[x.d.p.id,i+1]));
 for(const x of eligible)x.fused=1/(30+lr.get(x.d.p.id))+.65/(30+sr.get(x.d.p.id));
 eligible.sort(options.lexicalOnly?order('score'):order('fused'));
 // Search indexed sentence units within ranked parents; never synthesize or align languages by guess.
 // The best child is a locator, not an independent document or proof.
 const evidenceSeen=new Set(),results=[];
 for(const x of eligible){
  const key=x.d.p.evidence_key||x.d.p.id;
  if(evidenceSeen.has(key))continue;
  const sentenceScores=x.d.units.map((u,i)=>({i,score:active.reduce((n,e)=>n+(occurrences(u.terms,e.group)>0?e.idf:0),0)}));
  const best=sentenceScores.reduce((a,b)=>b.score>a.score?b:a,{i:0,score:-1});
  // Return a bounded, contiguous window from the actual parent, with exact offsets.
  // If only title/other language matched, do not claim a precise supporting sentence.
  const units=x.d.units;
  const start=Math.max(0,best.i-1),end=Math.min(units.length-1,best.i+1);
  // A short editorial correction is atomic: its qualification may be in the last sentence.
  const completeCorrection=x.d.p.kind==='note'&&x.d.p.anchor?.startsWith('erratum-')&&x.d.body.length<=900;
  const from=completeCorrection?0:(units[start]?.start??0);
  const to=completeCorrection?x.d.body.length:(units[end]?.end??x.d.body.length);
  const excerpt=x.d.body.slice(from,to);
  const focus=best.score>0?{start:units[best.i].start,end:units[best.i].end}:null;
  results.push({p:x.d.p,excerpt,span:{start:from,end:to,focus},score:x.score,vectorScore:x.vector,rrfScore:x.fused,matched:x.matched,coverage:x.coverage});
  evidenceSeen.add(key);
  if(results.length>=Math.min(8,Math.max(1,limit)))break;
 }
 return {status:results[0].coverage<.65?'partial':'matched',results,terms:query,ignored};
}
// Maintain independent corpus statistics for heterogeneous catalogue metadata.
// Existing documentary passages and museum notices remain one public corpus and one API.
function createIndex(payload,lang='fr'){
 if(payload.schema_version!=='1.0'||payload.mode!=='extractive'||!Array.isArray(payload.passages)||!['fr','en'].includes(lang))throw Error('Invalid corpus');
 if(new Set(payload.passages.map(p=>p.id)).size!==payload.passages.length)throw Error('Duplicate passage identity');
 const core=makeIndex({...payload,passages:payload.passages.filter(p=>p.kind!=='museum')},lang);
 const museum=makeIndex({...payload,passages:payload.passages.filter(p=>p.kind==='museum')},lang);
 return {...core,docs:[...core.docs,...museum.docs],core,museum};
}
function accessionHits(index,question){
 const q=' '+rawTokens(question).join(' ')+' ';
 return index.docs.filter(d=>{
  const id=rawTokens(d.p.inventory||'').join(' ');
  // Short plain integers alone are too ambiguous for accession detection.
  return id.length>=4&&/\d/.test(id)&&(/\D/.test(id)||q.trim()===id||/\b(inventaire|inventory|accession)\b/.test(norm(question)))&&q.includes(' '+id+' ');
 });
}
function search(index,question,kind='',limit=4,options={}){
 if(!index.core||!index.museum)return searchFlat(index,question,kind,limit,options);
 if(kind==='museum')return searchFlat(index.museum,question,kind,limit,options);
 const core=searchFlat(index.core,question,kind,limit,options);
 if(kind||!index.museum.docs.length)return core;
 const metadataIntent=/\b(notice(?:s)? museale(?:s)?|fiche(?:s)? de collection|catalogue museal|museum (?:record|catalogue|catalog|object|accession)|(?:numero d )?inventaire|inventory|accession)\b/.test(norm(question).replace(/[^a-z0-9]+/g,' '));
 const exact=accessionHits(index.museum,question);
 if(!metadataIntent&&!exact.length)return core;
 // Do not turn a speculative or invented subject into evidence by broadening the lane.
 if(/\b(?:ficti(?:f|fs|ve|ves|onal|tious)|imaginaire?s?|imaginary|inexistant(?:e|es|s)?|nonexistent|invent(?:ed|e|ee|es|ees))\b/.test(norm(question)))return core;
 let extra=searchFlat(index.museum,question,'museum',limit,options);
 if(exact.length){
  const found=[];
  for(const d of exact){
   const r=searchFlat(index.museum,d.p.inventory,'museum',8,options);
   const item=r.results.find(x=>x.p.id===d.p.id);
   if(item)found.push(item);
  }
  if(found.length)extra={status:core.status==='matched'?'matched':'partial',results:found,terms:core.terms,ignored:core.ignored};
 }else extra={...extra,results:extra.results.filter(r=>r.coverage>=.65)};
 if(!extra.results.length)return core;
 const max=Math.min(8,Math.max(1,limit));
 // Retain the leading historical passage, then show the explicitly requested catalogue evidence.
 const results=core.results.length?[core.results[0],...extra.results,...core.results.slice(1)].slice(0,max):extra.results.slice(0,max);
 return {...core,status:core.results.length?core.status:'partial',results};
}
const api={norm,tokens,createIndex,search};
if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.LFDocumentary=api;
})(typeof globalThis!=='undefined'?globalThis:this);
