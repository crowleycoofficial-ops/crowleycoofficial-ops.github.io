/* DIAGNOSTICA: read-only measurement; no changes to production code. */
'use strict';
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),os=require('node:os');
const {performance}=require('node:perf_hooks'),{execFileSync}=require('node:child_process');
const root=path.resolve(__dirname,'../..');
const enginePath=process.env.OCULUS_ENGINE?path.resolve(process.env.OCULUS_ENGINE):path.join(root,'assistant-engine.js');
const cognitionPath=process.env.OCULUS_COGNITION?path.resolve(process.env.OCULUS_COGNITION):path.join(root,'oculus-cognition.js');
const guidePath=process.env.OCULUS_GUIDE?path.resolve(process.env.OCULUS_GUIDE):path.join(root,'oculus-guide.js');
const engine=require(enginePath),guide=require(guidePath),cognition=require(cognitionPath),consoleEngine=require(path.join(root,'oculus-console.js'));
const read=p=>JSON.parse(fs.readFileSync(p,'utf8'));
const digest=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const corpusPath=process.argv[2]||path.join(root,'site/assistant-corpus.json'),out=process.argv[3]||'diagnostica-report.json';
const questionsPath=process.env.OCULUS_QUESTIONS?path.resolve(process.env.OCULUS_QUESTIONS):path.join(__dirname,'questions.v1.json');
const payload=read(corpusPath),suite=read(questionsPath),catalogue=read(path.join(root,'catalogue.json'));
const snapshot=process.env.OCULUS_SNAPSHOT?require('./snapshot.cjs').load(process.env.OCULUS_SNAPSHOT):null;
const cases=suite.cases,ids=new Set(payload.passages.map(p=>p.id));
if(ids.size!==payload.passages.length||cases.length!==(suite.schema==='oculus.validatio-realis.v1'?60:120)||new Set(cases.map(c=>c.id)).size!==cases.length)throw Error('Invalid corpus or suite cardinality');
const missing=cases.flatMap(c=>c.expected.filter(id=>!ids.has(id)).map(id=>({case:c.id,id})));
if(missing.length){console.error(JSON.stringify({missing},null,2));throw Error('Missing qrels: review fixture/corpus mismatch; do not silently drop cases');}
const clean=s=>String(s||'').replace(/\s+/g,' ').trim();
const indexes={},init={};
for(const lang of ['fr','en']){const t=performance.now();indexes[lang]=engine.createIndex(payload,lang);init[lang]=performance.now()-t;}
const records=Object.fromEntries(['fr','en'].map(l=>[l,guide.catalogue(catalogue,l)]));
function metric(ranked,expected,k=5){
 const list=[...new Set(ranked)].slice(0,k),gold=new Set(expected);
 const hits=list.filter(x=>gold.has(x)).length;
 const first=list.findIndex(x=>gold.has(x));
 const dcg=list.reduce((s,id,i)=>s+(gold.has(id)?1/Math.log2(i+2):0),0);
 const ideal=Array.from({length:Math.min(k,gold.size)},(_,i)=>1/Math.log2(i+2)).reduce((a,b)=>a+b,0);
 return {hits,precisionLowerBound:hits/k,recallKnown:hits/gold.size,reciprocalRank:first<0?0:1/(first+1),ndcgKnown:dcg/ideal,complete:hits===gold.size};
}
function matchDocs(res,lang){
 const list=[];
 for(const d of res?.documents||[]){
  const matches=payload.passages.filter(p=>p.route+'/'+(p.anchor?'#'+p.anchor:'')===d.path&&p.title[lang]===d.title&&clean(p.text[lang]).includes(clean(d.excerpt))&&clean(d.excerpt));
  if(matches.length===1)list.push(matches[0].id);
 }
 if(snapshot)for(const card of res?.excerpts||[]){
  const matches=payload.passages.filter(p=>p.route+'/'+(p.anchor?'#'+p.anchor:'')===card.path&&p.title[lang]===card.heading?.[lang]&&p.text[lang]===card.text?.[lang]);
  if(matches.length===1)list.push(matches[0].id);
 }
 return [...new Set(list)];
}
const abstainState=new Set(['unknown','clarification','unavailable','empty','no-match']);
const percentile=(a,p)=>{const s=[...a].sort((a,b)=>a-b);return s.length?s[Math.max(0,Math.ceil(s.length*p)-1)]:null;};
const mean=a=>a.length?a.reduce((s,x)=>s+x,0)/a.length:null;
function aggregate(rows){
 const ranked=rows.filter(r=>r.lexical),end=rows.filter(r=>r.expected.length),negative=rows.filter(r=>!r.expected.length);
 return {cases:rows.length,lexicalCases:ranked.length,precisionAt5LowerBound:mean(ranked.map(r=>r.lexical.precisionLowerBound)),recallAt5Known:mean(ranked.map(r=>r.lexical.recallKnown)),mrrAt5:mean(ranked.map(r=>r.lexical.reciprocalRank)),ndcgAt5Known:mean(ranked.map(r=>r.lexical.ndcgKnown)),lexicalP50Ms:percentile(rows.filter(r=>r.lexicalMs!==null).map(r=>r.lexicalMs),.5),lexicalP95Ms:percentile(rows.filter(r=>r.lexicalMs!==null).map(r=>r.lexicalMs),.95),endToEndKnownComplete:mean(end.map(r=>+r.end.complete)),endToEndKnownRecall:mean(end.map(r=>r.end.recallKnown)),positiveAbstentionRate:mean(end.map(r=>+r.abstained)),negativeAbstentionRate:mean(negative.map(r=>+r.abstained)),negativeLexicalAbstentionRate:mean(negative.map(r=>+!r.lexicalIds.length)),dispatchP50Ms:percentile(rows.map(r=>r.dispatchMs),.5),dispatchP95Ms:percentile(rows.map(r=>r.dispatchMs),.95)};
}
async function run(){
 const results=[];
 for(const c of cases){
  const index=indexes[c.lang],session=cognition.create(),persona=guide.createSession();
  let response,plan;
  async function turn(q){
   plan=cognition.analyze(session,q,c.lang);
   response=await cognition.dispatch({q:plan.q,lang:c.lang,plan,console:x=>consoleEngine.respond(x,c.lang,null,[]),answer:x=>guide.answer(records[c.lang],x,c.lang,persona),loadIndex:()=>index,loadSemantic:snapshot?()=>snapshot:null,retrieve:(i,x)=>guide.retrieve(i,x,c.lang,engine)});
   cognition.remember(session,plan.q,response);return response;
  }
  for(const q of c.setup)await turn(q);
  const started=performance.now();await turn(c.question);const dispatchMs=performance.now()-started;
  let lexical=null,lexicalMs=null,lexicalIds=[],lexicalStatus=null;
  // Raw single-query ranking is a different task from multi-turn/comparison orchestration.
  if(!['contexte','comparaison'].includes(c.category)){
   const t=performance.now(),raw=engine.search(index,c.question,'',5,{focused:true});lexicalMs=performance.now()-t;
   lexicalIds=raw.results.map(x=>x.p.id);lexicalStatus=raw.status;
   if(c.expected.length)lexical=metric(lexicalIds,c.expected);
  }
  const found=matchDocs(response,c.lang),abstained=!response||abstainState.has(response.state);
  results.push({...c,resolvedQuestion:plan.q,capability:response?.capability||null,state:response?.state||null,integration:response?.integration||null,abstained,lexical,lexicalIds,lexicalStatus,lexicalMs,dispatchMs,returnedIds:found,unmappedDocumentCount:(response?.documents||[]).filter(d=>!payload.passages.some(p=>p.route+'/'+(p.anchor?'#'+p.anchor:'')===d.path&&p.title[c.lang]===d.title&&clean(p.text[c.lang]).includes(clean(d.excerpt))&&clean(d.excerpt))).length,end:c.expected.length?metric(found,c.expected,Math.max(1,found.length)):null});
 }
 const byCategory=Object.fromEntries([...new Set(cases.map(c=>c.category))].map(k=>[k,aggregate(results.filter(r=>r.category===k))]));
 const coverage={};for(const p of payload.passages)coverage[p.kind]=(coverage[p.kind]||0)+1;
 const report={schema:'oculus.diagnostica.report.v1',sourceCommit:execFileSync('git',['rev-parse','HEAD'],{cwd:root,encoding:'utf8'}).trim(),corpusSha256:digest(corpusPath),questionsSha256:digest(questionsPath),codeSha256:Object.fromEntries(['assistant-engine.js','oculus-guide.js','oculus-cognition.js','oculus-console.js'].map(x=>[x,digest(x==='assistant-engine.js'?enginePath:x==='oculus-cognition.js'?cognitionPath:x==='oculus-guide.js'?guidePath:path.join(root,x))])),runtime:{node:process.version,platform:process.platform,arch:process.arch,cpu:os.cpus()[0]?.model},snapshotDigests:snapshot?.digests||null,suiteSchema:suite.schema,scope:snapshot?'Node; verified EXPANSIO graph and memory; no browser, generative model or live verification':'Node; corpus ranking and dispatcher without semantic snapshot/model/live verification',qrels:'minimum known supporting passages, not exhaustive; precision is a lower bound, recall/nDCG measured against known labels only',coverage,initMs:init,overall:aggregate(results),byCategory,results};
 fs.writeFileSync(out,JSON.stringify(report,null,2)+'\n');
 console.log(JSON.stringify({corpusSha256:report.corpusSha256,coverage,overall:report.overall,byCategory},null,2));
}
run().catch(e=>{console.error(e);process.exitCode=1;});
