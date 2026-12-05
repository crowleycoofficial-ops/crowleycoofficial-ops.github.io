/* MEMORIA: deterministic local evidence retrieval; no generated assertions. */
(function(root){
'use strict';
const normalize=s=>String(s||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/œ/g,'oe');
const stop=new Set('les des une qui que quel quelle quels quelles est sont dans pour avec sur par aux du de le la un et en ce ces se comment pourquoi peut peux faire savoir the and what which how does are for with from about this that can you is of to in a an on'.split(' '));
const terms=s=>[...new Set((normalize(s).match(/[a-z0-9]+/g)||[]).filter(t=>t.length>=3&&!stop.has(t)))];
function validate(payload){
 const count=payload?.schema==='oculus.memoria.v1'?36:payload?.schema==='oculus.memoria.v2'?54:0;
 if(!count||!Array.isArray(payload.cards)||payload.cards.length!==count)throw Error('Invalid memory schema');
 const ids=new Set();
 for(const c of payload.cards){
  if(!/^LF-NOT-\d{3}-\d{2}$/.test(c.id)||ids.has(c.id)||!/^notes\/[a-z0-9-]+\/#part-[123]$/.test(c.path)||c.status!=='editorial-synthesis'||c.calculation_status!=='reproduced-synthetic')throw Error('Invalid card');
  for(const field of ['title','heading','text','limits','keywords'])for(const lang of ['fr','en'])if(typeof c[field]?.[lang]!=='string'||!c[field][lang].trim())throw Error('Invalid field');
  if(!Array.isArray(c.references)||!c.references.every(r=>typeof r.title==='string'&&typeof r.url==='string'&&r.url.startsWith('https://')))throw Error('Invalid references');
  ids.add(c.id);
 }
 return payload.cards;
}
function search(cards,query,lang='fr',limit=3){
 if(!['fr','en'].includes(lang)||typeof query!=='string'||query.length>240)return [];
 const q=terms(query);if(!q.length)return [];
 const ranked=cards.map(c=>{
  const title=new Set(terms(c.title[lang]+' '+c.heading[lang]+' '+c.keywords[lang])),body=new Set(terms(c.text[lang]));
  let score=0,hits=0;
  for(const t of q){const a=title.has(t),b=body.has(t);if(a||b)hits++;score+=(a?3:0)+(b?1:0);}
  return {c,score,hits};
 }).filter(x=>x.hits>=Math.min(2,q.length)&&x.hits/q.length>=.45).sort((a,b)=>b.score-a.score||b.hits-a.hits||a.c.id.localeCompare(b.c.id));
 return ranked.slice(0,Math.min(5,Math.max(1,limit))).map(x=>x.c);
}
// Prepared index for the fixed, verified educational snapshot and one language.
// No query cache, persistence, expansion of the corpus or ranking changes.
// Rebuild after replacing the snapshot; source objects remain the originals.
function prepare(cards,lang='fr'){
 if(!Array.isArray(cards)||![36,54].includes(cards.length)||!['fr','en'].includes(lang))throw Error('Prepared snapshot');
 const postings=new Map();
 function add(term,i,weight){
  let list=postings.get(term);
  if(!list){list=new Map();postings.set(term,list);}
  list.set(i,(list.get(i)||0)+weight);
 }
 cards.forEach((c,i)=>{
  for(const t of terms(c.title[lang]+' '+c.heading[lang]+' '+c.keywords[lang]))add(t,i,3);
  for(const t of terms(c.text[lang]))add(t,i,1);
 });
 return function preparedSearch(query,limit=3){
  if(typeof query!=='string'||query.length>240)return [];
  const q=terms(query);if(!q.length)return [];
  const hits=new Map();
  for(const t of q)for(const [i,weight] of postings.get(t)||[]){
   let r=hits.get(i);if(!r){r={c:cards[i],score:0,hits:0};hits.set(i,r);}
   r.score+=weight;r.hits++;
  }
  return [...hits.values()].filter(x=>x.hits>=Math.min(2,q.length)&&x.hits/q.length>=.45)
   .sort((a,b)=>b.score-a.score||b.hits-a.hits||a.c.id.localeCompare(b.c.id))
   .slice(0,Math.min(5,Math.max(1,limit))).map(x=>x.c);
 };
}
const api={validate,search,terms,prepare};
if(typeof module!=='undefined'&&module.exports)module.exports=api;
else root.Memoria=api;
})(typeof globalThis!=='undefined'?globalThis:this);