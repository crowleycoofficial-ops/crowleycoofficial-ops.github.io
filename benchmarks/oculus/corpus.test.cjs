'use strict';
const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs');
const E=require('../../assistant-engine.js');
const G=require('../../oculus-guide.js');
const payload=JSON.parse(fs.readFileSync(process.env.OCULUS_CORPUS||'diagnostica-corpus/assistant-corpus.json'));
const legacy=JSON.parse(fs.readFileSync(process.env.OCULUS_LEGACY||'diagnostica-corpus/legacy-corpus.json'));
const craft=JSON.parse(fs.readFileSync('craft.json'));
const byId=new Map(payload.passages.map(p=>[p.id,p]));
test('old citation IDs and bytes remain intact; all museum notices have unique anchors',()=>{
 assert.equal(byId.size,payload.passages.length);
 for(const old of legacy.passages){
  const p=byId.get(old.id);assert.ok(p,old.id);
  for(const k of Object.keys(old))assert.deepEqual(p[k],old[k],old.id+' '+k);
 }
 const museums=payload.passages.filter(p=>p.kind==='museum');
 assert.equal(museums.length,craft.trades.reduce((n,t)=>n+t.heritage.length,0));
 for(const p of museums){assert.equal(p.id,p.anchor);assert.ok(p.sources.length);assert.equal(p.text_scope,'metadata');}
});
test('provenance and duplicate keys preserve the original language, route and metadata scope',()=>{
 const keys=new Map();
 for(const p of payload.passages){
  assert.match(p.evidence_key,/^[a-f0-9]{64}$/);assert.equal(p.document_id,p.route);
  assert.ok(p.language_scope);assert.ok(p.text_scope);
  if(p.kind==='substack'){assert.equal(p.text.fr,p.text.en);assert.equal(p.text_scope,'original-text');}
  const prior=keys.get(p.evidence_key);if(prior)for(const k of ['route','kind','text','sources','status','language_scope','text_scope'])assert.deepEqual(p[k],prior[k]);
  keys.set(p.evidence_key,p);
 }
});
test('museum exact inventory search and source span integrity in both locales',()=>{
 for(const lang of ['fr','en']){
  const index=E.createIndex(payload,lang);
  const candidates=payload.passages.filter(p=>p.kind==='museum'&&/81\.10\.74/.test(p.text[lang]));
  assert.ok(candidates.length);
  const r=E.search(index,'81.10.74','museum',5,{focused:true});
  assert.ok(r.results.some(x=>candidates.some(p=>p.id===x.p.id)));
  for(const q of ['Landauer','Sheffield','81.10.74','moyenne median','DÆMON']){
   const res=E.search(index,q,'',5,{focused:true});const seen=new Set();
   for(const x of res.results){
    const s=x.span;assert.equal(x.p.text[lang].slice(s.start,s.end),x.excerpt);
    if(s.focus){assert.ok(s.focus.start>=s.start&&s.focus.end<=s.end);assert.ok(s.focus.end>s.focus.start);}
    assert.ok(!seen.has(x.p.evidence_key));seen.add(x.p.evidence_key);
   }
  }
  const doc=G.retrieve(index,'Landauer',lang,E);assert.ok(doc.documents.some(x=>x.id&&x.span));
 }
});

test('catalogue enrichment preserves unscoped documentary rankings and exposes accession records',()=>{
 for(const lang of ['fr','en']){
  const old=E.createIndex(legacy,lang),now=E.createIndex(payload,lang);
  for(const q of ['Landauer','Sheffield','moyenne median','DÆMON','scrimshaw','thermodynamique']){
   const ids=index=>E.search(index,q,'',5,{focused:true}).results.map(x=>x.p.id);
   assert.deepEqual(ids(now),ids(old),q);
  }
  const r=E.search(now,'81.10.74','',5,{focused:true});
  assert.ok(r.results.some(x=>x.p.kind==='museum'&&x.p.inventory==='81.10.74'));
 }
});
