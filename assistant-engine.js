/* Deterministic bilingual lexical retrieval, no model or external requests. */
(function(root){
'use strict';
const stop=new Set('a au aux avec ce ces cet cette dans de des du elle en est et eux il ils je la le les leur lui ma mais me mes mon ne nos notre nous on ou par pas pour qu que quel quelle quels quelles qui sa se ses si son sur ta te tes ton tu un une vos votre vous y d l s c n m t j plus ca comment pourquoi quand quoi combien savoir peux peut faut fait entre comme dont quelles what which when where why how who is are was were do does did have has had can could would should the of to in on at for from by as and or an it its be been this that those these their they we you your about tell me explain know much many'.split(' '));
function norm(s){return String(s||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/œ/g,'oe').replace(/æ/g,'ae');}
function tokens(s){return (norm(s).match(/[a-z0-9]+/g)||[]).filter(t=>t.length>1&&!stop.has(t));}
const aliases=[['fouet','fouets','whip','whips','whipmaking'],['forge','forgeron','forgerons','forging','blacksmith','blacksmiths'],['taillanderie','taillandier','edge-tool','toolmaking'],['cuir','leather','maroquinerie','leatherwork','leather goods'],['sellerie','saddle','saddlery','selles','selle','harnachement','horse tack'],['joaillerie','jewellery','jewelry','orfèvrerie','goldsmithing'],['gravure','engraving','printmaking'],['sculpture','sculptures'],['verrerie','glassmaking','glassworking','verre','glass'],['céramique','ceramique','ceramics','ceramic','poterie','pottery'],['réfractaire','refractaire','refractory','refractories'],['thermodynamique','thermodynamics'],['borne','bound'],['diamant','diamond'],['conservation','preservation'],['intelligence','intelligence'],['daemon','dæmon'],['créateur','createur','auteur','author','creator','fondateur','founder'],['parcours','carrière','carriere','career','biographie','biography'],['projet','projets','project','projects'],['source','sources','référence','références','reference','references']];
const aliasMap=new Map();
for(const group of aliases){const g=group.map(norm);for(const t of g)aliasMap.set(t,g);}
function variants(t){const set=new Set([t,...(aliasMap.get(t)||[])]);if(t.length>4&&t.endsWith('s'))set.add(t.slice(0,-1));return [...set];}
function exactSentences(s,lang){if(typeof Intl.Segmenter==='function'){return [...new Intl.Segmenter(lang,{granularity:'sentence'}).segment(s)].map(x=>x.segment.trim()).filter(Boolean);}return s.split(/(?<=[.!?])\s+(?=[A-ZÀ-Ö])/u).map(x=>x.trim()).filter(Boolean);}
function occurrences(list,group){return list.reduce((n,t)=>n+(group.includes(t)?1:0),0);}
function createIndex(payload,lang='fr'){
 if(payload.schema_version!=='1.0'||payload.mode!=='extractive'||!Array.isArray(payload.passages))throw Error('Invalid corpus');
 const docs=payload.passages.map(p=>{
  const title=p.title[lang],body=p.text[lang],context=p.context?.[lang]||'';
  if(typeof title!=='string'||typeof body!=='string'||!title||!body||!/^[a-z0-9/-]+$/.test(p.route)||!/^[a-z0-9-]*$/.test(p.anchor)||!Array.isArray(p.sources)||p.sources.some(s=>!/^https:\/\//.test(s.url)))throw Error('Invalid passage');
  return {p,title,body,context,head:tokens(title+' '+context),bodyTokens:tokens(body),sentences:exactSentences(body,lang)};
 });
 const avg=docs.reduce((n,d)=>n+d.bodyTokens.length,0)/Math.max(1,docs.length);
 return {docs,avg,lang};
}
function search(index,question,kind='',limit=4,options={}){
 const {docs,avg}=index;
 const requestWords=new Set('explique expliquer expliquez presenter presente presentez parle parlez documente documenter organise organisee organisees organises organised organized organisation description decrire tell describe explain really reellement'.split(' '));
 const query=[...new Set(tokens(question).filter(t=>!options.focused||!requestWords.has(t)))].slice(0,32);
 if(!query.length)return {status:'empty',results:[],terms:query};
 const rawGroups=query.map(variants);
 const rawDf=rawGroups.map(g=>docs.filter(d=>occurrences(d.head,g)+occurrences(d.bodyTokens,g)>0).length);
 // Natural questions often contain a harmless word absent from the corpus. Rank only
 // indexed concepts, while preserving the ignored terms for an auditable result.
 const active=query.map((term,i)=>({term,group:rawGroups[i],df:rawDf[i]})).filter(x=>x.df>0);
 if(!active.length)return {status:'no-match',results:[],terms:query,ignored:query};
 // A numbered subject is not interchangeable with another subject sharing the number.
 if(options.focused&&query.some((term,i)=>/^\d+$/.test(term)&&(rawDf[i]===0||(i>0&&rawDf[i-1]===0))))return {status:'no-match',results:[],terms:query,ignored:query.filter((_,i)=>rawDf[i]===0)};
 const groups=active.map(x=>x.group),df=active.map(x=>x.df),ignored=query.filter((_,i)=>rawDf[i]===0);
 const idf=df.map(n=>Math.log(1+(docs.length-n+.5)/(n+.5)));
 // Focused retrieval retains the rarest indexed subject term and all explicit numeric identifiers.
 // This prevents a generic trade term from admitting dossiers about unrelated places.
 const anchors=[];
 if(options.focused){
  for(let i=0;i<active.length;i++)if(/^\d+$/.test(active[i].term)){
   anchors.push(i);
   const previous=query[query.indexOf(active[i].term)-1];
   const p=active.findIndex(x=>x.term===previous);
   if(p>=0)anchors.push(p);
  }
  const candidates=df.map((n,i)=>({n,i})).filter(x=>!/^\d+$/.test(active[x.i].term)).sort((a,b)=>a.n-b.n||a.i-b.i);
  if(candidates.length>1&&candidates[0].n<=Math.max(3,docs.length*.05))anchors.push(candidates[0].i);
  if(!candidates.length&&!anchors.length)return {status:'no-match',results:[],terms:query};
 }
 const ranked=[];
 for(const d of docs){
  if(kind&&d.p.kind!==kind)continue;
  if(anchors.some(i=>!occurrences(d.head,groups[i])&&!occurrences(d.bodyTokens,groups[i])))continue;
  let score=0,matched=0,headHits=0;
  groups.forEach((g,i)=>{const a=occurrences(d.head,g),b=occurrences(d.bodyTokens,g);if(a||b){matched++;if(a)headHits++;const tf=b+3*a;score+=idf[i]*(tf*2.2)/(tf+1.2*(.35+.65*d.bodyTokens.length/Math.max(1,avg)));}});
  const coverage=matched/active.length;
  if(!matched||coverage<(query.length>=4?.34:query.length===3?.5:.5))continue;
  // Do not return records matched solely by ubiquitous vocabulary.
  if(score<.8)continue;
  ranked.push({d,score:score*(.5+coverage)+headHits*.4,matched,coverage});
 }
 ranked.sort((a,b)=>b.score-a.score||a.d.p.id.localeCompare(b.d.p.id));
 if(!ranked.length)return {status:'no-match',results:[],terms:query};
 const top=ranked[0].score;
 const results=ranked.filter(x=>x.score>=top*.45).slice(0,Math.min(8,Math.max(1,limit))).map(x=>{
  const sentenceScores=x.d.sentences.map((s,i)=>({s,i,score:groups.reduce((n,g,j)=>n+(occurrences(tokens(s),g)>0?idf[j]:0),0)}));
  const best=sentenceScores.reduce((a,b)=>b.score>a.score?b:a,{i:0,score:-1});
  // Return contiguous original sentences; never invent or paraphrase.
  const start=Math.max(0,best.i-1),end=Math.min(x.d.sentences.length,best.i+3);
  const excerpt=x.d.sentences.slice(start,end).join(' ');
  return {p:x.d.p,excerpt,score:x.score,matched:x.matched,coverage:x.coverage};
 });
 return {status:ranked[0].coverage<.65?'partial':'matched',results,terms:query,ignored};
}
const api={norm,tokens,createIndex,search};
if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.LFDocumentary=api;
})(typeof globalThis!=='undefined'?globalThis:this);
