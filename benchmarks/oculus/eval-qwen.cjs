/* Actual local Qwen CPU inference: source selection versus deterministic lexical selection. */
'use strict';
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),{performance}=require('node:perf_hooks');
const E=require('../../assistant-engine.js'),G=require('../../oculus-guide.js'),I=require('../../artifex/cognitio/intelligentia.js'),{sha}=require('./build-dense.cjs');
const MODEL='onnx-community/Qwen2.5-0.5B-Instruct',REV='cc5cc01a65cc3ff17bdb73a7de33d879f62599b0';
const root=path.resolve(__dirname,'../..');
const mean=x=>x.length?x.reduce((a,b)=>a+b,0)/x.length:null;
const ids=rows=>[...new Set(rows.map(r=>r.doc))];
function coverage(selected,docs,expected){
 if(!expected.length)return null;
 const found=new Set(ids(selected).map(i=>docs[i-1].id));
 return expected.filter(x=>found.has(x)).length/expected.length;
}
async function run(){
 const raw=fs.readFileSync(process.argv[2]||'diagnostica-corpus/assistant-corpus.json'),payload=JSON.parse(raw),suite=fs.readFileSync(path.join(__dirname,'questions.v1.json'));
 // Fixed stratified sample of development cases, not a held-out test.
 const all=JSON.parse(suite).cases,chosen=all.filter(c=>['factuel','paraphrase','multilingue','multidisciplinaire','identifiant','hors_corpus'].includes(c.category)&&/-0[12]$/.test(c.id));
 assert.equal(chosen.length,12);
 const indexes={fr:E.createIndex(payload,'fr'),en:E.createIndex(payload,'en')};
 const {pipeline,env}=await import(path.join(root,'.cognitio-deps/node_modules/@huggingface/transformers/dist/transformers.node.mjs'));
 env.allowLocalModels=false;env.allowRemoteModels=true;
 const started=performance.now(),generator=await pipeline('text-generation',MODEL,{revision:REV,dtype:'q8',device:'cpu'}),modelLoadMs=performance.now()-started,results=[];
 for(const c of chosen){
  const response=G.retrieve(indexes[c.lang],c.question,c.lang,E);
  const documents=(response?.documents||[]).slice(0,4).map(x=>({id:x.id,title:x.title,excerpt:x.excerpt.slice(0,1600)}));
  const rows=I.candidates(documents,c.lang);
  if(!rows.length){results.push({id:c.id,category:c.category,expected:c.expected,skipped:'no lexical evidence',candidateCoverage:0,neuralCoverage:c.expected.length?0:null,deterministicCoverage:c.expected.length?0:null});continue;}
  const t=performance.now(),result=await generator(I.messages(c.question,rows,c.lang),{max_new_tokens:32,do_sample:false,return_full_text:false}),inferenceMs=performance.now()-t;
  let output=result?.[0]?.generated_text;if(Array.isArray(output))output=output.at(-1)?.content;
  const selected=I.validate(output,rows),verified=selected&&I.verifySelection(selected.map(r=>r.id),documents,c.lang),fallback=I.deterministic(rows,c.question,3);
  assert.ok(!selected||verified);
  const candidateCoverage=coverage(rows,documents,c.expected);
  results.push({id:c.id,category:c.category,expected:c.expected,retrieved:documents.map(x=>x.id),candidateCoverage,selectedIds:verified?verified.map(r=>r.id):[],selectedDocuments:verified?ids(verified).map(i=>documents[i-1].id):[],valid:!!verified,explicitAbstention:typeof output==='string'&&/^\s*\[\s*\]\s*$/.test(output),rawOutputChars:typeof output==='string'?output.length:null,neuralCoverage:coverage(verified||[],documents,c.expected),deterministicCoverage:coverage(fallback,documents,c.expected),inferenceMs});
  console.log(c.id+': '+(verified?'valid selection':'no valid selection')+'; '+Math.round(inferenceMs)+' ms');
 }
 const attempted=results.filter(x=>!x.skipped),positive=results.filter(x=>x.expected.length),negative=results.filter(x=>!x.expected.length);
 const report={schema:'oculus.intelligentia.qwen-report.v1',model:MODEL,revision:REV,dtype:'q8',scope:'fixed 12 development questions, CPU inference, exact substring validation; source coverage is not sentence relevance or factual truth',corpusSha256:sha(raw),questionsSha256:sha(suite),modelLoadMs,attempted:attempted.length,validSelections:attempted.filter(x=>x.valid).length,invalidOrAbstained:attempted.filter(x=>!x.valid).length,meanInferenceMs:mean(attempted.map(x=>x.inferenceMs)),candidateCoverage:mean(positive.map(x=>x.candidateCoverage)),neuralCoverage:mean(positive.map(x=>x.neuralCoverage)),deterministicCoverage:mean(positive.map(x=>x.deterministicCoverage)),negativeCasesWithSelection:negative.filter(x=>x.valid).length,results};
 fs.writeFileSync(process.argv[3]||'intelligentia-qwen-report.json',JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify(report,null,2));await generator.dispose?.();
}
run().catch(e=>{console.error(e);process.exitCode=1;});
