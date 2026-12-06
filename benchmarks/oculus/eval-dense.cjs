/* Measured dense and RRF candidate retrieval against known passage labels.
   No candidate is promoted to an answer by this evaluation. */
'use strict';
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),{performance}=require('node:perf_hooks');
const D=require('../../artifex/cognitio/dense-engine.js'),E=require('../../assistant-engine.js'),{loadModel,encode,sha}=require('./build-dense.cjs');
const mean=x=>x.length?x.reduce((a,b)=>a+b,0)/x.length:null;
function metrics(ids,expected,k=5){
 const list=[...new Set(ids)].slice(0,k),gold=new Set(expected),hits=list.filter(x=>gold.has(x)).length;
 const first=list.findIndex(x=>gold.has(x));
 const dcg=list.reduce((s,x,i)=>s+(gold.has(x)?1/Math.log2(i+2):0),0),ideal=Array.from({length:Math.min(gold.size,k)},(_,i)=>1/Math.log2(i+2)).reduce((a,b)=>a+b,0);
 return {recall:hits/gold.size,rr:first<0?0:1/(first+1),ndcg:dcg/ideal};
}
async function run(){
 const corpusPath=process.argv[2]||'diagnostica-corpus/assistant-corpus.json',dir=process.argv[3]||'dense-index',out=process.argv[4]||'intelligentia-dense-report.json';
 const raw=fs.readFileSync(corpusPath),payload=JSON.parse(raw),meta=JSON.parse(fs.readFileSync(path.join(dir,'manifest.json'))),bytes=fs.readFileSync(path.join(dir,'vectors.i8'));
 assert.equal(meta.corpusSha256,sha(raw));assert.equal(meta.sha256,sha(bytes));
 const index=D.prepare(meta,new Int8Array(bytes.buffer,bytes.byteOffset,bytes.byteLength),payload),idx={fr:E.createIndex(payload,'fr'),en:E.createIndex(payload,'en')};
 const suite=fs.readFileSync(process.env.OCULUS_QUESTIONS?path.resolve(process.env.OCULUS_QUESTIONS):path.join(__dirname,'questions.v1.json')),cases=JSON.parse(suite).cases.filter(c=>!['contexte','comparaison'].includes(c.category));
 assert.equal(cases.length,JSON.parse(suite).schema==='oculus.validatio-realis.v1'?48:95);
 const ids=new Set(payload.passages.map(p=>p.id));assert.ok(cases.every(c=>c.expected.every(id=>ids.has(id))));
 const model=await loadModel(),results=[];
 for(let i=0;i<cases.length;i+=8){
  const batch=cases.slice(i,i+8),t=performance.now(),vectors=await encode(model,batch.map(c=>'query: '+c.question));
  const encodeMs=(performance.now()-t)/batch.length;
  for(let j=0;j<batch.length;j++){
   const c=batch[j],start=performance.now(),dense=D.rank(index,vectors[j],20),rankMs=performance.now()-start;
   const lexical=E.search(idx[c.lang],c.question,'',8,{focused:true}),lexicalIds=lexical.results.map(x=>x.p.id),denseIds=dense.map(x=>x.id),hybridIds=D.fuse(lexicalIds,denseIds,5);
   const routes={lexical:lexicalIds,dense:denseIds,rrf:hybridIds},scores=c.expected.length?Object.fromEntries(Object.entries(routes).map(([k,v])=>[k,metrics(v,c.expected)])):null;
   results.push({id:c.id,category:c.category,lang:c.lang,expected:c.expected,question:c.question,lexicalStatus:lexical.status,lexicalIds,dense,hybridIds,scores,encodeMs,rankMs});
  }
 }
 const aggregate=rows=>{
  const positive=rows.filter(r=>r.scores),negative=rows.filter(r=>!r.scores);
  return {positive:positive.length,negative:negative.length,ranking:Object.fromEntries(['lexical','dense','rrf'].map(k=>[k,{recallAt5Known:mean(positive.map(r=>r.scores[k].recall)),mrrAt5:mean(positive.map(r=>r.scores[k].rr)),ndcgAt5Known:mean(positive.map(r=>r.scores[k].ndcg))}])),
   negativeMaxCosine:negative.map(r=>({id:r.id,score:r.dense[0]?.score??null})),positiveMaxCosine:mean(positive.map(r=>r.dense[0].score)),negativeLexicalAbstentions:negative.filter(r=>!r.lexicalIds.length).length,meanEncodeMs:mean(rows.map(r=>r.encodeMs)),meanRankMs:mean(rows.map(r=>r.rankMs))};
 };
 const report={schema:'oculus.intelligentia.dense-report.v1',corpusSha256:sha(raw),questionsSha256:sha(suite),vectorSha256:meta.sha256,model:meta.model,revision:meta.revision,dtype:meta.dtype,scope:'known-label development ranking; dense and RRF are candidates only; no answerability or browser latency claim',overall:aggregate(results),categories:Object.fromEntries([...new Set(results.map(r=>r.category))].map(k=>[k,aggregate(results.filter(r=>r.category===k))])),results};
 fs.writeFileSync(out,JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify({...report,results:undefined},null,2));await model.dispose?.();
}
run().catch(e=>{console.error(e);process.exitCode=1;});
