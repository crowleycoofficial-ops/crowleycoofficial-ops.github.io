'use strict';
const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs');
const O=require('../../oculus-cognition.js'),E=require('../../assistant-engine.js'),G=require('../../oculus-guide.js'),C=require('../../oculus-console.js'),{load}=require('./snapshot.cjs');
const corpus=JSON.parse(fs.readFileSync('diagnostica-corpus/assistant-corpus.json')),snapshot=load('diagnostica-corpus/expansio');
const indexes={fr:E.createIndex(corpus,'fr'),en:E.createIndex(corpus,'en')};
function options(lang,q){
 return {q,lang,console:x=>C.respond(x,lang,null,[]),answer:()=>({state:'unknown',links:[],text:'unknown'}),loadIndex:()=>indexes[lang],retrieve:(i,x)=>G.retrieve(i,x,lang,E),loadSemantic:()=>snapshot};
}
test('every reviewed educational card has identical original corpus evidence in both languages',()=>{
 assert.equal(snapshot.cards.length,54);assert.equal(snapshot.graph.nodes.length,22);assert.equal(snapshot.graph.edges.length,17);
 for(const lang of ['fr','en'])for(const c of snapshot.cards){
  const d=O.cardDocument(c,indexes[lang],lang);
  assert.ok(d,c.id+' '+lang);assert.equal(d.excerpt,c.text[lang]);assert.equal(d.limits,c.limits[lang]);assert.deepEqual(d.sources,c.references);
 }
 const c=snapshot.cards[0];assert.equal(O.cardDocument({...c,text:{...c.text,fr:'changed'}},indexes.fr,'fr'),null);
});
test('real dispatcher integrates curated composition without replacing original evidence',async()=>{
 for(const [lang,q] of [['fr','Explique la médiane'],['en','Explain the median']]){
  const opts=options(lang,q);const raw=await O.dispatch({...opts,loadSemantic:null});
  const result=await O.dispatch(opts);
  assert.ok(result.integration?.memory.length,JSON.stringify(result));
  assert.ok(result.integration.concepts.length);
  assert.ok(result.documents.some(d=>d.limits&&d.educationalCard));
  for(const d of raw.documents||[])assert.ok(result.documents.some(x=>x.id===d.id));
  for(const d of result.documents){const p=corpus.passages.find(p=>p.id===d.id);assert.ok(p);assert.ok(p.text[lang].includes(d.excerpt));}
 }
});
test('semantic graph relations remain reviewed statements with explicit evidence',async()=>{
 for(const [lang,q] of [['fr','Quel lien entre la moyenne et la médiane ?'],['en','What is the relationship between the mean and median?']]){
  const r=await O.dispatch(options(lang,q));assert.equal(r.state,'semantic');assert.ok(r.excerpts.some(c=>c.id==='LF-NOT-061-01'));
 }
 const r=await O.dispatch(options('fr','Quel lien entre moyenne et jumeau numérique ?'));assert.equal(r.state,'clarification');
});
test('unknown or fictional objects cannot be promoted by memory search',async()=>{
 for(const [lang,q] of [['fr','Quelle est la médiane de la planète fictive Xylophrène 987654 ?'],['en','Explain nonexistent Zorblax 987654']]){
  const r=await O.dispatch(options(lang,q));assert.ok(['unknown','clarification'].includes(r.state));assert.ok(!r.documents?.length);
 }
});
test('source recall preserves actual evidence, is local and is invalidated on unknown and reset',async()=>{
 const s=O.create(),opts=options('fr','Explique la médiane');
 const r=await O.dispatch(opts);O.remember(s,opts.q,r);
 const plan=O.analyze(s,'Montre les sources','fr');
 assert.equal(plan.intent,'evidence-recall');
 const recalled=await O.dispatch({q:plan.q,lang:'fr',plan,loadIndex:()=>{throw Error('must not fetch');}});
 assert.equal(recalled.capability,'evidence-recall');assert.deepEqual(recalled.documents,r.documents);
 O.remember(s,'Montre les sources',recalled);O.remember(s,'inconnu',{state:'unknown'});
 assert.equal((await O.dispatch({q:'Tes sources',lang:'fr',plan:O.analyze(s,'Tes sources','fr')})).state,'clarification');
 O.reset(s);assert.equal(s.lastDocumentary,null);
});
test('explicit independent clauses preserve original evidence and bounded composition',()=>{
 const first={id:'a',path:'a/',title:'A'},second={id:'b',path:'b/',title:'B'};
 const base={text:'base',documents:[first]};
 const r=O.composeClauses('Explique la mesure et pourquoi la calibration varie',base,q=>({documents:[q.includes('calibration')?second:first]}),'fr');
 assert.deepEqual(r.documents,[first,second]);assert.equal(r.groups.length,2);
});
test('missing snapshot does not suppress lexical evidence',async()=>{
 const opts=options('en','Explain the median');
 const r=await O.dispatch({...opts,loadSemantic:()=>Promise.reject(Error('offline'))});
 const raw=await O.dispatch({...opts,loadSemantic:null});assert.deepEqual(r,raw);
});
